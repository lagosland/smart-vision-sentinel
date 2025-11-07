"""
Edge AI Box Detection System
=============================
Real-time package detection using Azure Custom Vision deployed on edge devices.

This script captures video from an RTSP/USB camera, runs AI inference locally,
detects packages/boxes on a doorstep, and sends SMS alerts via Twilio when
a box is detected. Images are stored in Azure Blob Storage for archival.

Features:
- Real-time object detection using Azure Custom Vision
- Perceptual hashing to prevent duplicate alerts
- SMS notifications with image URLs
- Configurable detection thresholds
- Manual or automatic capture modes
- Edge deployment ready (tested on NVIDIA Jetson Nano)

Author: Original project from 2+ years ago
License: MIT
"""

import cv2
import os
import time
from datetime import datetime, timedelta

from imagehash import phash
from PIL import Image
import numpy as np
from azure.storage.blob import BlobServiceClient, PublicAccess, BlobType, generate_blob_sas, BlobSasPermissions
from azure.storage.queue import QueueServiceClient
from dotenv import load_dotenv
import uuid
from azure.cognitiveservices.vision.customvision.prediction import CustomVisionPredictionClient
from azure.cognitiveservices.vision.customvision.training import CustomVisionTrainingClient
from azure.cognitiveservices.vision.customvision.training.models import CustomVisionErrorException
from msrest.authentication import ApiKeyCredentials
from twilio.rest import Client

class VideoCaptureToBlob:
    """
    Real-time video capture and AI inference system for edge deployment.

    This class handles the complete pipeline for package detection:
    - Video capture from RTSP/USB cameras
    - AI inference using Azure Custom Vision
    - Image deduplication using perceptual hashing
    - SMS notifications via Twilio
    - Image storage in Azure Blob Storage

    Attributes:
        account_name (str): Azure Storage account name
        connection_string (str): Azure Storage connection string
        source (str): Camera source ('usb' for USB camera or RTSP URL)
        storage_account_key (str): Azure Storage account key
        time_delay (int): Delay in seconds between captures (automatic mode)
        manual_mode (int): 0 for automatic, 1 for manual (SPACE to capture)
        blob_service_client (BlobServiceClient): Azure Blob Storage client
        container_name (str): Name of the current blob container
        queue_service (QueueServiceClient): Azure Queue Storage client
        prev_hash (ImageHash): Previous image hash for deduplication
        threshold_difference (int): Hash difference threshold (default: 10)
    """

    def __init__(self, connection_string, source, time_delay, manual_mode, storage_account_key, account_name):
        """
        Initialize the video capture and Azure storage clients.

        Args:
            connection_string (str): Azure Storage connection string
            source (str): Camera source - 'usb' for USB camera or RTSP URL
            time_delay (int): Seconds to wait between captures (automatic mode)
            manual_mode (int): 0 for automatic capture, 1 for manual (SPACE key)
            storage_account_key (str): Azure Storage account key for SAS generation
            account_name (str): Azure Storage account name for SAS URLs
        """
        self.account_name = account_name
        self.connection_string = connection_string
        self.source = source
        self.storage_account_key = storage_account_key
        self.time_delay = time_delay
        self.manual_mode = manual_mode
        self.blob_service_client = BlobServiceClient.from_connection_string(self.connection_string)
        self.container_name = None
        self.queue_service = None
        self.prev_hash = None  # Stores previous image hash for deduplication
        self.threshold_difference = 10  # Hash difference threshold (higher = less sensitive)

    def create_storage(self):
        """
        Create Azure Blob Storage container and queue for this session.

        Creates a timestamped container and queue to store captured images
        and messages. Sets container to public access for SAS URL sharing.

        Container naming format: 'fromcamera' + YYYYMMDD-HHMMSS
        Queue naming format: 'fromcamera' + YYYYMMDD-HHMMSS
        """
        timestr = time.strftime("%Y%m%d-%H%M%S")
        self.container_name = 'fromcamera' + timestr
        self.blob_service_client.create_container(self.container_name)
        self.container_client = self.blob_service_client.get_container_client(self.container_name)
        self.container_client.set_container_access_policy(signed_identifiers={}, public_access=PublicAccess.Container)
        self.queue_service = QueueServiceClient.from_connection_string(self.connection_string)
        self.queue_service.create_queue('fromcamera' + timestr)
    
    def calculate_hash(self, frame):
        """
        Calculate perceptual hash of an image frame for deduplication.

        Uses pHash algorithm to generate a hash that's robust to minor image
        variations (brightness, compression) but changes significantly for
        different content. This prevents sending duplicate alerts for the same box.

        Args:
            frame (numpy.ndarray): OpenCV image frame (BGR format)

        Returns:
            ImageHash: Perceptual hash of the image
        """
        image = Image.fromarray(frame)
        return phash(image)

    def hash_difference(self, hash1, hash2):
        """
        Calculate Hamming distance between two perceptual hashes.

        Args:
            hash1 (ImageHash): First perceptual hash
            hash2 (ImageHash): Second perceptual hash

        Returns:
            int: Hamming distance (number of different bits).
                 Lower values indicate more similar images.
                 Typical threshold: 10 (configurable via self.threshold_difference)
        """
        return hash1 - hash2

    def capture_and_inference(self):
        """
        Main processing loop: captures video, runs AI inference, and sends alerts.

        This method implements two modes of operation:

        **Manual Mode (manual_mode=1)**:
        - Displays live video feed
        - User presses SPACE to capture and upload frames
        - Press ESC to quit
        - No AI inference or SMS alerts

        **Automatic Mode (manual_mode=0)**:
        - Continuously captures frames from camera
        - Runs Azure Custom Vision inference on each frame
        - Detects boxes with configurable probability threshold (default: 0.5)
        - Uses perceptual hashing to prevent duplicate alerts
        - Draws bounding boxes on detected objects
        - Uploads images to Azure Blob Storage
        - Sends SMS alerts via Twilio with image URL
        - Waits time_delay seconds between captures

        The loop continues until:
        - ESC key pressed (manual mode)
        - Camera disconnects
        - Error occurs

        Raises:
            Exception: If camera source is invalid or connection fails
        """
        print("Starting video capture and inference...")
        if self.source is not None:
            if self.source == 'usb':
                cap = cv2.VideoCapture(0)
            else:
                cap = cv2.VideoCapture(self.source)
        else:
            print("Please set the values of SOURCE variable in .env file")
            return

        ret = True
        i = 0
        print('Created stream')
        if(self.manual_mode == 1):
            print('Press SPACE to capture or ESC to quit')

        while ret:
            ret, frame = cap.read()
            if(frame is None):
                print("Unable to capture frame from source :" + self.source)
                print("Please check correct SOURCE variable is set in .env file")
                break  

            if(self.manual_mode == 1):
                window_name = "Press SPACE to capture or ESC to quit"
                cv2.namedWindow(window_name,cv2.WINDOW_AUTOSIZE)
                cv2.imshow(window_name, frame)
                
                k = cv2.waitKey(1)
                if k%256 == 27:
                    # ESC pressed
                    print("Escape hit, closing...")
                    cv2.destroyAllWindows()
                    break
                
                elif k%256 == 32:
                    # SPACE pressed
                    i+=1 
                    self.upload_frame(frame, i)
            else:
                i+=1
                results = self.inference(frame)
                probability_threshold = 0.5

                # Initiate flags
                box_detected = False
                something_else_detected = False

                # Iterate over the predictions
                for prediction in results.predictions:
                    print(prediction.probability)
                    if prediction.tag_name == 'Box' and prediction.probability >= probability_threshold:
                        image_hash = self.calculate_hash(frame)
                        if self.prev_hash is None or self.hash_difference(image_hash, self.prev_hash) > self.threshold_difference:
                            self.prev_hash = image_hash
                            box_detected = True
                            url = f'https://{self.account_name}.blob.core.windows.net/{self.container_name}/image{i}.jpg'

                            self.upload_frame(frame, i, '_without_overlay')

                            # Storing bounding_box coordinates as x and y axis
                            x = int(prediction.bounding_box.left * frame.shape[0])
                            y = int(prediction.bounding_box.top * frame.shape[1])

                            width = x + int(prediction.bounding_box.width * frame.shape[0])
                            height = y + int(prediction.bounding_box.height * frame.shape[1])

                            # Adding bounding_box to the frame
                            frame = cv2.rectangle(frame, (x, y), (width, height), (0, 0, 255), 2)
                            # Adding tag_name that we got from prediction in the bounding_box
                            frame = cv2.putText(frame, prediction.tag_name, (x + 5, y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 1, cv2.LINE_AA, False)
                        
                            print("\t" + prediction.tag_name + ": {0:.2f}% bbox.left = {1:.2f}, bbox.top = {2:.2f}, bbox.width = {3:.2f}, bbox.height = {4:.2f}".format(prediction.probability * 100, prediction.bounding_box.left, prediction.bounding_box.top, prediction.bounding_box.width, prediction.bounding_box.height))
                            self.upload_frame(frame, i)
                            self.send_sms()
                            self.save_to_filesystem(frame)
                            time.sleep(self.time_delay)
                        else:
                            print("Box detected but it's the same as the previous box. No SMS sent.")
                    elif prediction.tag_name != 'Box':
                        something_else_detected = True
                    else:
                        continue

                if not box_detected:
                    print("No box detected")
                    time.sleep(self.time_delay)

                if something_else_detected:
                    print("Something else was detected")

        cap.release()
        print('Released stream')


    def send_sms(self):
        """
        Send SMS alert with image URL via Twilio.

        Finds the most recently uploaded image (excluding '_without_overlay' versions),
        generates a Shared Access Signature (SAS) URL with 1-year expiry, and sends
        an SMS containing the image URL to the configured phone number.

        The SMS body format: "{TWILIO_SMS_BODY} {sas_url}"
        Example: "A Box is detected at your door! View the image here: https://..."

        SAS URL expiry: 8760 hours (365 days)

        Requires:
            - ACCOUNT_NAME: Azure Storage account name
            - STORAGE_ACCOUNT_KEY: Azure Storage account key
            - PHONE_NUMBER: Twilio phone number (sender)
            - TO_PHONE_NUMBER: Recipient phone number
            - SMS_BODY: Message body prefix
            - client: Initialized Twilio client (global)
        """
        blob_list = []

        # Get all blobs except the ones without overlay (original images)
        for blob in self.container_client.list_blobs():
            if 'without' in blob.name:
                continue
            blob_list.append(blob)

        # Get the most recent blob (highest creation time)
        sorted_list = sorted(blob_list, key=lambda e: e.creation_time, reverse=True)

        # Generate SAS URL with 1-year expiry for secure image access
        sas_i = generate_blob_sas(
                account_name=ACCOUNT_NAME,
                container_name=self.container_name,
                blob_name=sorted_list[0].name,
                account_key=STORAGE_ACCOUNT_KEY,
                permission=BlobSasPermissions(read=True),
                expiry=datetime.utcnow() + timedelta(hours=8760)  # 1 year expiry
                )

        sas_url = 'https://' + ACCOUNT_NAME + '.blob.core.windows.net/' + self.container_name + '/' + sorted_list[0].name + '?' + sas_i

        # Send SMS via Twilio
        message = client.messages.create(
            body=f'{SMS_BODY} {sas_url}',
            from_=PHONE_NUMBER,
            to=TO_PHONE_NUMBER
        )

       

    def upload_frame(self, frame, i, sufix=''):
        """
        Upload image frame to Azure Blob Storage.

        Encodes the frame as JPEG and uploads it to the current blob container.
        Supports optional filename suffix for storing multiple versions
        (e.g., original without overlay, processed with bounding boxes).

        Args:
            frame (numpy.ndarray): OpenCV image frame (BGR format)
            i (int): Frame/image sequence number
            sufix (str, optional): Filename suffix (e.g., '_without_overlay').
                                   Defaults to empty string.

        Blob naming format:
            - With suffix: 'image{i}{sufix}.jpg' (e.g., 'image1_without_overlay.jpg')
            - Without suffix: 'image{i}.jpg' (e.g., 'image1.jpg')
        """
        print("frame capture function returned :: " + str(frame is not None) + " storing to container :: " + self.container_name)

        # Encode frame as JPEG bytes
        image_jpg = cv2.imencode('.jpg', frame)[1].tobytes()

        # Generate blob name with optional suffix
        blob_name = 'image' + str(i) + sufix + '.jpg' if sufix else 'image' + str(i) + '.jpg'

        # Upload to Azure Blob Storage
        blob_client = self.container_client.get_blob_client(blob_name)
        blob_client.upload_blob(image_jpg, blob_type=BlobType.BlockBlob)

        print("Total files stored :: " + str(i))


    def save_to_filesystem(self, frame):
        """
        Save image frame to local filesystem for debugging and backup.

        Stores the frame as a JPEG file in the 'test/' directory with timestamp
        as filename. Useful for offline analysis and debugging.

        Args:
            frame (numpy.ndarray): OpenCV image frame (BGR format)

        File naming format: 'YYYY-MM-DD HH-MM-SS.jpg'
        Example: '2025-11-07 14-30-25.jpg'

        Location: ./test/ (relative to script directory)
        """
        current_time = time.strftime("%Y-%m-%d %H-%M-%S")
        local_image_location = os.path.join(os.path.join(os.path.dirname(__file__), "test/"))
        cv2.imwrite(f"{local_image_location}/{current_time}.jpg", frame)


    def inference(self, frame):
        """
        Run Azure Custom Vision object detection inference on a frame.

        Encodes the frame as JPEG and sends it to Azure Custom Vision for
        object detection. Uses the published iteration of the trained model
        to detect boxes and other objects with bounding box coordinates
        and confidence scores.

        Args:
            frame (numpy.ndarray): OpenCV image frame (BGR format)

        Returns:
            ImagePrediction: Azure Custom Vision prediction results containing:
                - predictions (list): List of detected objects, each with:
                    - tag_name (str): Object class (e.g., 'Box')
                    - probability (float): Confidence score (0.0-1.0)
                    - bounding_box (BoundingBox): Normalized coordinates
                        - left (float): X coordinate (0.0-1.0)
                        - top (float): Y coordinate (0.0-1.0)
                        - width (float): Box width (0.0-1.0)
                        - height (float): Box height (0.0-1.0)

        Raises:
            StopIteration: If no published model iteration found in Azure.
                          User must publish a trained iteration in the Custom Vision portal.

        Requires:
            - trainer: Global CustomVisionTrainingClient instance
            - predictor: Global CustomVisionPredictionClient instance
            - PROJECT_ID: Azure Custom Vision project ID (from environment)
        """
        # Get the published iteration from Azure Custom Vision
        try:
            iterations = trainer.get_iterations(PROJECT_ID)
            published_iteration = next(iteration for iteration in iterations if iteration.publish_name)
            publish_iteration_name = published_iteration.publish_name
        except StopIteration:
            print("No published iteration found. Please publish an iteration in the Custom Vision portal.")
            exit(1)

        # Encode frame as JPEG and run inference
        image_jpg = cv2.imencode('.jpg', frame)[1].tobytes()
        results = predictor.detect_image(PROJECT_ID, publish_iteration_name, image_jpg)
        return results

if __name__ == "__main__":
    load_dotenv()

    # Load and validate required environment variables
    CONNECTION_STRING = os.getenv('CONNECTION_STRING')
    if not CONNECTION_STRING:
        print("ERROR: CONNECTION_STRING environment variable is not set. Please check your .env file.")
        exit(1)
    CONNECTION_STRING = CONNECTION_STRING.strip()

    SOURCE = os.getenv('SOURCE')
    if not SOURCE:
        print("ERROR: SOURCE environment variable is not set. Please check your .env file.")
        exit(1)

    TIME_DELAY = os.getenv('TIME_DELAY', '10')
    try:
        TIME_DELAY = int(TIME_DELAY)
    except ValueError:
        print(f"ERROR: TIME_DELAY must be a number. Got: {TIME_DELAY}")
        exit(1)

    MANUAL_MODE = os.getenv('MANUAL_MODE', '0')
    try:
        MANUAL_MODE = int(MANUAL_MODE)
    except ValueError:
        print(f"ERROR: MANUAL_MODE must be 0 or 1. Got: {MANUAL_MODE}")
        exit(1)
    ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
    SMS_BODY = os.getenv('TWILIO_SMS_BODY')
    TO_PHONE_NUMBER = os.getenv('TO_PHONE_NUMBER')

    PREDICTION_KEY = os.getenv('PREDICTION_KEY')
    TRAINING_KEY = os.getenv('TRAINING_KEY')
    PROJECT_ID = os.getenv('PROJECT_ID')
    ENDPOINT = "https://southcentralus.api.cognitive.microsoft.com"
    ACCOUNT_NAME = os.getenv('ACCOUNT_NAME')
    STORAGE_ACCOUNT_KEY = os.getenv('STORAGE_ACCOUNT_KEY')

    prediction_credentials = ApiKeyCredentials(in_headers={"Prediction-key": PREDICTION_KEY})
    predictor = CustomVisionPredictionClient(ENDPOINT, prediction_credentials)


    training_credentials = ApiKeyCredentials(in_headers={"Training-key": TRAINING_KEY})
    trainer = CustomVisionTrainingClient(ENDPOINT, training_credentials)

    client = Client(ACCOUNT_SID, AUTH_TOKEN)
    video_capture = VideoCaptureToBlob(CONNECTION_STRING, SOURCE, TIME_DELAY, MANUAL_MODE, STORAGE_ACCOUNT_KEY, ACCOUNT_NAME)
    video_capture.create_storage()
    video_capture.capture_and_inference()