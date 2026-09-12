from PIL import Image
import os

input_path = "/Users/sayakghosh/.gemini/antigravity-ide/brain/24bb781f-1e25-4ef4-943d-24780d589422/.user_uploaded/media_1789112066530.jpg"
output_dir = "frontend/public/assets/team"
os.makedirs(output_dir, exist_ok=True)

img = Image.open(input_path)
width, height = img.size

# The image is a 3x2 collage (3 columns, 2 rows)
col_width = width // 3
row_height = height // 2

names = [
    "sayak-ghosh",
    "prateek-deep-das",
    "priti-bera",
    "vinay-kumar",
    "sujith",
    "rudranil-acharjee"
]

idx = 0
for row in range(2):
    for col in range(3):
        left = col * col_width
        upper = row * row_height
        right = left + col_width
        lower = upper + row_height
        
        # Crop the portrait
        cropped_img = img.crop((left, upper, right, lower))
        output_path = os.path.join(output_dir, f"{names[idx]}.jpg")
        cropped_img.save(output_path, quality=95)
        print(f"Saved {names[idx]}.jpg")
        idx += 1

