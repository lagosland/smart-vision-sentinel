"""
Training Data Collection Script
================================
Collects images from Google Images search for training Azure Custom Vision models.

WARNING: Scraping Google search results may violate Google's Terms of Service.
Your IP may be temporarily or permanently blocked if detected. Use at your own risk.

NOTE: Images scraped from Google are typically low-resolution thumbnails.
For higher-resolution images, consider using official APIs or manually curated datasets.

Usage:
    python collect_training_data.py

The script will:
1. Search Google Images for "doorstep+boxes"
2. Download up to 200 images
3. Save them to ./doorstep_boxes/ directory
"""

import os
import requests
from bs4 import BeautifulSoup


def download_image(url, output_dir, count):
    """
    Download an image from a URL and save it to the output directory.

    Args:
        url (str): The URL of the image to download
        output_dir (str): Directory where the image will be saved
        count (int): Sequential number for the image filename

    Returns:
        None
    """
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        file_name = f"{output_dir}/image_{count:03d}.jpg"

        with open(file_name, "wb") as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)

        print(f"Downloaded image {count + 1}: {file_name}")

    except requests.exceptions.RequestException as e:
        print(f"Error downloading image {count + 1}: {e}")

def get_image_urls(search_term, start):
    """
    Scrape image URLs from Google Images search results.

    Args:
        search_term (str): The search query (e.g., "doorstep+boxes")
        start (int): Pagination offset for search results

    Returns:
        list: List of image URLs found on the page
    """
    url = f"https://www.google.com/search?q={search_term}&tbm=isch&start={start}"
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    image_elements = soup.find_all("img")
    return [img["src"] for img in image_elements if "src" in img.attrs]

# Define the search term
search_term = "doorstep+boxes"

# Create output directory
output_dir = "doorstep_boxes"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Download and save images
image_count = 0
page_start = 0
while image_count < 200:
    image_urls = get_image_urls(search_term, page_start)

    if not image_urls:
        print("No more images found.")
        break

    for img_url in image_urls:
        if image_count >= 200:
            break
        download_image(img_url, output_dir, image_count)
        image_count += 1

    page_start += 20

print("Finished downloading images.")