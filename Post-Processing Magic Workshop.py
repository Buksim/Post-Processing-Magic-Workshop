import time
import requests
from PIL import Image, ImageEnhance, ImageFilter
from io import BytesIO
from config import Sammy91_Apikey

MODELS = [
    "ByteDance/SDXL-Lightning",
    "black-forest-labs/FLUX.1-dev",
    "stabilityai/stable-diffusion-xl-base-1.0",
]

HEADERS = {"Authorization": f"Bearer {Sammy91_Apikey}", "Accept": "image/png"}

def Generate_Image_From_Text(Prompt):
    """Prompt -> PIL.Image (or Raises Exception)."""
    PayLoad, Last_Err = {"Inputs": Prompt}, None

    for model in MODELS:
        URL = f"https://router.huggingface.co/hf-inference/models/{MODELS}"
        
        for _ in range(3):
            R = requests.post(URL, headers=HEADERS, json=PayLoad, timeout=120)
            CT = (R.headers.get("content-type") or "").lower()
            
            if R.status_code == 503 and "application/json" in CT:
                try:
                    wait_s = int(R.json().get("estimated_time", 5))
                except Exception:
                    wait_s = 5
                time.sleep(wait_s + 1)
                continue

            if R.status_code == 200 and "application/json" not in CT:
                try:
                    return Image.open(BytesIO(R.content)).convert("RGB")
                except Exception as e:
                    Last_Err = f"Request failed with status code 200: Could not decode image bytes: {e}"
                    break
                
            try:
                Body = R.json() if "application/json" in CT else R.text
            except Exception:
                Body = R.text
            Last_Err = f"Request failed with status code {R.status_code}: {Body}"
            break
        
    raise Exception(Last_Err or "Request failed with status code 500: Unknown error")

def Post_Process_Image(Image):
    """Returns the processed PIL.Image (same I/O as your code)."""
    Image = ImageEnhance.Brightness(Image).enhance(1.2)
    Image = ImageEnhance.Contrast(Image).enhance(1.3)
    return Image.filter(ImageFilter.GaussianBlur(radius=2))

def Main():
    print("Welcome to the Post-Processing Magic Workshop!")
    print("This program generates an image from text and applies post-processing effects.")
    print("Type 'exit' to quit.\n")
    
    while True:
        User_Input = input("Enter a description for the image (or 'exit' to quit):\n")
        if User_Input.lower() == 'exit':
            print("Goodbye!")
            break
        
        try:
            print("\nGenerating image...")
            Image = Generate_Image_From_Text(User_Input)
            print("Applying post-processing effects...\n")
            Processed_Image = Post_Process_Image(Image)
            Processed_Image.show()
            
            Save_Option = input("Do you want to save the processed image? (yes/no): ").strip().lower()
            if Save_Option == 'yes':
                File_Name = input("Enter a name for the image file (without extension): ").strip()
                Processed_Image.save(f"{File_Name}.png")
                print(f"Image saved as {File_Name}.png\n")

            print("-" * 80 + "\n")
        except Exception as e:
            print(f"An error occurred: {e}\n")
            
if __name__ == "__main__":
    Main()