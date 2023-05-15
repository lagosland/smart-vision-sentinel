import cv2
import numpy as np
import os
import uuid
from azure.cognitiveservices.vision.customvision.prediction import CustomVisionPredictionClient
from azure.cognitiveservices.vision.customvision.training import CustomVisionTrainingClient
from azure.cognitiveservices.vision.customvision.training.models import CustomVisionErrorException
from dotenv import load_dotenv
from msrest.authentication import ApiKeyCredentials

class CustomVisionClient:
    def __init__(self, endpoint, prediction_key, training_key, project_id, base_image_location):
        self.endpoint = endpoint
        self.project_id = project_id
        self.base_image_location = base_image_location

        self.prediction_credentials = ApiKeyCredentials(in_headers={"Prediction-key": prediction_key})
        self.predictor = CustomVisionPredictionClient(self.endpoint, self.prediction_credentials)

        self.training_credentials = ApiKeyCredentials(in_headers={"Training-key": training_key})
        self.trainer = CustomVisionTrainingClient(self.endpoint, self.training_credentials)

        self.publish_iteration_name = self.get_published_iteration_name()

    def get_published_iteration_name(self):
        try:
            iterations = self.trainer.get_iterations(self.project_id)
            published_iteration = next(iteration for iteration in iterations if iteration.publish_name)
            return published_iteration.publish_name
        except StopIteration:
            print("No published iteration found. Please publish an iteration in the Custom Vision portal.")
            exit(1)

    def draw_bounding_boxes(self, image_path, results, probability_threshold=0.8):
        image = cv2.imread(image_path)
        image_height, image_width, _ = image.shape

        for prediction in results.predictions:
            if prediction.probability >= probability_threshold:
                left = int(prediction.bounding_box.left * image_width)
                top = int(prediction.bounding_box.top * image_height)
                width = int(prediction.bounding_box.width * image_width)
                height = int(prediction.bounding_box.height * image_height)

                start_point = (left, top)
                end_point = (left + width, top + height)

                color = (0, 0, 255) # OpenCV uses BGR color format, not RGB. Here, it is red.
                thickness = 2

                image = cv2.rectangle(image, start_point, end_point, color, thickness)

        cv2.imshow('Image with bounding boxes', image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    def predict_from_image(self, image_path, probability_threshold=0.8):
        with open(image_path, mode="rb") as test_data:
            results = self.predictor.detect_image(self.project_id, self.publish_iteration_name, test_data)

        self.draw_bounding_boxes(image_path, results, probability_threshold)

        for prediction in results.predictions:
            if prediction.probability >= probability_threshold:
                print("\t" + prediction.tag_name + 
                      ": {0:.2f}% bbox.left = {1:.2f}, bbox.top = {2:.2f}, bbox.width = {3:.2f}, bbox.height = {4:.2f}".format(
                          prediction.probability * 100, 
                          prediction.bounding_box.left, 
                          prediction.bounding_box.top, 
                          prediction.bounding_box.width, 
                          prediction.bounding_box.height))

if __name__ == "__main__":
    load_dotenv()
    ENDPOINT = os.getenv('ENDPOINT')
    prediction_key = os.getenv('prediction_key')
    training_key = os.getenv('training_key')
    project_id = os.getenv('project_id')

    base_image_location = os.path.join(os.path.dirname(__file__), "Images")
    image_path = os.path.join(base_image_location, "test", "box detector test 1.jpg")

    client = CustomVisionClient(ENDPOINT, prediction_key, training_key, project_id, base_image_location)
    client.predict_from_image(image_path, probability_threshold=0.8)


# End of code. See code snippets below for different use cases.

'''
# Code snippet to test multiple images.

import os
from glob import glob

# ...

base_image_location = os.path.join(os.path.dirname(__file__), "Images")

# Get all the image files with .jpg extension in the 'test' subdirectory of 'Images' folder
image_files = glob(os.path.join(base_image_location, "test", "*.jpg"))

for image_file in image_files:
    with open(image_file, mode="rb") as test_data:
        results = predictor.detect_image(project_id, publish_iteration_name, test_data)

    print(f"Image: {os.path.basename(image_file)}")
    
    # Display the results.
    for prediction in results.predictions:
        if prediction.probability * 100 >= threshold:
            print("\t" + prediction.tag_name + ": {0:.2f}% bbox.left = {1:.2f}, bbox.top = {2:.2f}, bbox.width = {3:.2f}, bbox.height = {4:.2f}".format(prediction.probability * 100, prediction.bounding_box.left, prediction.bounding_box.top, prediction.bounding_box.width, prediction.bounding_box.height))


'''

###################

'''
# Code snippet to test images using URLs.
import requests

# ...

# List of image URLs to test
image_urls = [
    "https://example.com/image1.jpg",
    "https://example.com/image2.jpg",
    # Add more URLs as needed
]

for image_url in image_urls:
    # Download the image data from the URL
    response = requests.get(image_url)
    if response.status_code != 200:
        print(f"Error downloading image from {image_url}: {response.status_code}")
        continue

    image_data = response.content

    results = predictor.detect_image(project_id, publish_iteration_name, image_data)

    print(f"Image: {image_url}")

    # Display the results.
    for prediction in results.predictions:
        if prediction.probability * 100 >= threshold:
            print("\t" + prediction.tag_name + ": {0:.2f}% bbox.left = {1:.2f}, bbox.top = {2:.2f}, bbox.width = {3:.2f}, bbox.height = {4:.2f}".format(prediction.probability * 100, prediction.bounding_box.left, prediction.bounding_box.top, prediction.bounding_box.width, prediction.bounding_box.height))

            '''
