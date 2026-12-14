import os
import json
import io
from google import genai
from google.genai import types
from PIL import Image

def test_nano_banana():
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
    print(f"Generating image using gemini-3-pro-image with prompt: '{prompt}'...")
    
    try:
        response = client.models.generate_content(
            model='gemini-3-pro-image',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(
                    aspect_ratio="9:16"
                ),
            ),
        )
        
        saved = False
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    image = Image.open(io.BytesIO(part.inline_data.data))
                    image.save("test_nano_banana_pro.png")
                    print("? Success! Saved generated image to test_nano_banana_pro.png")
                    saved = True
                    break
        
        if not saved:
            print("? No inline_data image part found in candidates.")
            print(response)
    except Exception as e:
        print(f"? Error occurred during image generation: {e}")

if __name__ == "__main__":
    test_nano_banana()
