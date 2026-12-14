import os
import json
from google import genai
from google.genai import types

def test_imagen():
    config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
    secrets_file = os.path.join(config_dir, 'secrets.json')
    if not os.path.exists(secrets_file):
        print("secrets.json not found")
        return
        
    with open(secrets_file, 'r', encoding='utf-8') as f:
        secrets = json.load(f)
        
    api_key = secrets.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in secrets.json")
        return

    print("Initializing GenAI client...")
    client = genai.Client(api_key=api_key)
    
    prompt = "A high-end cinematic 3D render of shiny Indian Rupee coins stacking up in a dark background, gold lighting, luxury wealth aesthetic, 9:16 vertical ratio"
    print(f"Generating image using imagen-4.0-generate-001 with prompt: '{prompt}'...")
    
    try:
        response = client.models.generate_images(
            model='imagen-4.0-generate-001',
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="9:16",
                output_mime_type="image/png"
            )
        )
        if response.generated_images:
            img_bytes = response.generated_images[0].image.image_bytes
            output_path = "test_image.png"
            with open(output_path, "wb") as f:
                f.write(img_bytes)
            print(f"Success! Saved image to {output_path}")
        else:
            print("No images returned in response.")
    except Exception as e:
        print(f"Error occurred during image generation: {e}")

if __name__ == "__main__":
    test_imagen()
