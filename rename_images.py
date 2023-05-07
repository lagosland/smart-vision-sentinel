import os
import glob
import re

folder_path = "/Users/michalis.lagos/my-projects/box-detector/doorstep_boxes/Fullsize"
pattern = re.compile(r'testset_bt_full_size_google_\d+\.(jpg|jpeg|png|gif)') # d{3} for exactly 3 digits
custom_name = "testset_bt_full_size_midjourney"
extensions = ('*.jpg', '*.jpeg', '*.png', '*.gif')
counter = 1

os.chdir(folder_path)

for ext in extensions:
    for file in glob.glob(ext):
        if not pattern.match(file): # use if not pattern.match(file)
            file_extension = os.path.splitext(file)[1]
            new_name = f"{custom_name}_{counter}{file_extension}"
            print(f"Renaming: {file} -> {new_name}")
            os.rename(file, new_name)
            counter += 1

print("Execution completed!")