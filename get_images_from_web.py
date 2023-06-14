from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
import urllib
import os, time

driver = webdriver.Chrome()
load_dotenv()
url = os.getenv('IMAGES_URL').strip()
driver.get(url)

#scrolls the page 4 times to bottom and waits for 5 seconds for images to render
for i in range(4):
    driver.execute_script("window.scrollTo(0,document.body.scrollHeight);")
    time.sleep(5)
    
    #clicks show more button in the end of the page to load more images
    # get_show_more = driver.find_elements(By.CLASS_NAME,'mye4qd')
    
    # if get_show_more:
    #     get_show_more.click()

imgResults = driver.find_elements(By.XPATH,"//img[contains(@class,'Q4LuWd')]")

src = []
for img in imgResults:
    img_src = img.get_attribute('src')
    if img_src is None or not (img_src.startswith('http://') or img_src.startswith('https://')):
        img_src = img.get_attribute('data-src')
    if img_src is not None:
        src.append(img_src)

# Tune the range to get more images
for i in range(min(200, len(src))):
    urllib.request.urlretrieve(str(src[i]), "sample_data/box{}.jpg".format(i))

driver.close()
