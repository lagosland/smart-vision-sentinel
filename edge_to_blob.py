import cv2
import os, time
from azure.storage.blob import BlobServiceClient, PublicAccess, BlobType
from azure.storage.queue import QueueServiceClient
from dotenv import load_dotenv

class VideoCaptureToBlob:
    def __init__(self, connection_string, source, time_delay, manual_mode):
        self.connection_string = connection_string
        self.source = source
        self.time_delay = time_delay
        self.manual_mode = manual_mode
        self.blob_service_client = BlobServiceClient.from_connection_string(self.connection_string)
        self.container_name = None 
        self.queue_service = None

    def create_storage(self):
        timestr = time.strftime("%Y%m%d-%H%M%S")
        self.container_name = 'fromcamera' + timestr
        self.blob_service_client.create_container(self.container_name)
        self.container_client = self.blob_service_client.get_container_client(self.container_name)
        self.container_client.set_container_access_policy(signed_identifiers={}, public_access=PublicAccess.Container)
        self.queue_service = QueueServiceClient.from_connection_string(self.connection_string)
        self.queue_service.create_queue('fromcamera' + timestr)

    def capture_and_upload(self):
        if self.source is not None:
            if self.source == 'usb':
                cap = cv2.VideoCapture(0)
            else:
                cap = cv2.VideoCapture(self.source)
        else:
            print("Please set the valuse of SOURCE variable in .env file")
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
                ret, frame = cap.read()
                i+=1
                self.upload_frame(frame, i)
                time.sleep(self.time_delay)
        cap.release()
        print('Released stream')

    def capture_and_predict(self):
        if self.source is not None:
            if self.source == 'usb':
                cap = cv2.VideoCapture(0)
            else:
                cap = cv2.VideoCapture(self.source)
        else:
            print("Please set the valuse of SOURCE variable in .env file")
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
                    result = self.predict_frame(frame, i)
            else:    
                ret, frame = cap.read()
                i+=1
                result = self.predict_frame(frame, i)
                time.sleep(self.time_delay)
        # Mahesh: step 1: if result contains box and probablity > 90% and then store the image.
        # Michalis: Send an sms code (look for python); find a function that sends sms (input number and send sms)
        # Mahesh: Get the url of the storage location to see the image.
        
        cap.release()
        print('Released stream')

    def upload_frame(self, frame, i):
        print("frame capture function returned :: " +  str(frame is not None) + " storing to container :: " + self.container_name)
        image_jpg = cv2.imencode('.jpg',frame)[1].tobytes()
        blob_name='image' + str(i) +'.jpg'
        blob_client = self.container_client.get_blob_client(blob_name)
        blob_client.upload_blob(image_jpg, blob_type=BlobType.BlockBlob)
        print("Total files stored :: " + str(i))


if __name__ == "__main__":
    load_dotenv()
    CONNECTION_STRING = os.getenv('CONNECTION_STRING').strip()
    SOURCE = os.getenv('SOURCE')
    TIME_DELAY = int(os.getenv('TIME_DELAY'))
    MANUAL_MODE = int(os.getenv('MANUAL_MODE'))

    video_capture = VideoCaptureToBlob(CONNECTION_STRING, SOURCE, TIME_DELAY, MANUAL_MODE)
    video_capture.create_storage()
    video_capture.capture_and_upload()

