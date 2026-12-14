import os
import json
import time
from google import genai
from google.genai import types

def test_veo():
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
    
    # We will test generating a short 5-second video b-roll
    prompt = "A high-end cinematic 3D render of shiny Indian Rupee coins stacking up in a dark background, gold lighting, luxury wealth aesthetic, 9:16 vertical ratio"
    print(f"Generating video with prompt: '{prompt}'...")
    
    try:
        operation = client.models.generate_videos(
            model="veo-2.0-generate-001",
            prompt=prompt,
            config=types.GenerateVideosConfig(
                number_of_videos=1,
                aspect_ratio="9:16",
                duration_seconds=5
            )
        )
        print("Operation started. Polling status...")
        while not operation.done:
            print("Waiting for video generation...", flush=True)
            time.sleep(10)
            operation = client.operations.get(operation)
            
        print("Generation finished! Results:")
        print(operation.result)
        
        # Save generated video
        if operation.result and operation.result.generated_videos:
            video_bytes = operation.result.generated_videos[0].video.video_bytes
            output_path = "test_broll.mp4"
            with open(output_path, "wb") as f:
                f.write(video_bytes)
            print(f"? Success! Saved generated video to {output_path}")
        else:
            print("? No videos returned in operation result.")
    except Exception as e:
        print(f"? Error occurred during video generation: {e}")

if __name__ == "__main__":
    test_veo()
