import os
import sys
import json
import requests

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

def query_kimi_for_video():
    print("=" * 60)
    print("[INFO] QUERYING KIMI 2.6 VIA OPENROUTER FOR CODE-BASED VIDEO EDITING")
    print("=" * 60)

    # 1. Fetch OpenRouter API Key
    # We will read it from the local .env in the project directory
    env_path = r"D:\Antigravity Agent\Social Media Manager V2\.env"
    api_key = None
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if 'OPENROUTER_API_KEY' in line:
                    api_key = line.split('=', 1)[1].strip().strip('"\'')
                    break
                    
    if not api_key:
        print("[ERROR] OPENROUTER_API_KEY not found in .env file!")
        sys.exit(1)

    # 2. Setup the prompt for Kimi 2.6
    # We want Kimi 2.6 to write a robust Python script that uses FFmpeg to compile the final video.
    # It must overlay the subtitles from captions.json (or build an SRT), the logo at assets/logo.png,
    # apply zoom cuts, and add the social handle.
    system_prompt = (
        "You are an elite Python developer and video engineering expert specializing in FFmpeg programmatic video production. "
        "Your task is to write a single, completely standalone, highly robust Python script that edits a vertical short-form video "
        "using the FFmpeg CLI."
    )
    
    user_prompt = """
Write a robust, production-ready Python script named `compile_video.py` that will execute code-based video editing via FFmpeg.

### Specifications:
1. **Inputs:**
   - Raw Video: `D:\\Antigravity Agent\\Social Media Manager V2\\assets\\video\\raw_video.mp4` (vertical video, 1080x1920 or similar).
   - Logo: `D:\\Antigravity Agent\\Social Media Manager V2\\assets\\logo.png`
   - Subtitles/Captions: Parse `D:\\Antigravity Agent\\Social Media Manager V2\\assets\\video\\composition\\captions.json` which has the structure:
     `[{"start": 0.0, "end": 3.5, "text": "Do point aath saat..."}]`
     Convert this JSON programmatically into a temporary SubRip SRT file.
2. **Video Editing Steps using FFmpeg Filters:**
   - **Mozno Shield Watermark:** Overlay the brand logo at `assets\\logo.png` in the **top-right corner** (e.g. 60px padding from top and right, scaled to 100x100px) at **20% opacity**.
   - **Social Handle Text Overlay:** Overlay the text `@the_awareness_initiative` at the **bottom-center** (e.g. 80px from bottom, centered horizontally, using font Poppins or Arial, size 24, Champagne Gold `#C5A059` or off-white).
   - **Captions Overlays:** Burn in the SRT subtitles dynamically centered in the lower-third, styled in Off-White `#F5F0E8` with Poppins or Arial font, size 36, and a semi-transparent black background box.
   - **Alternating Zoom Cuts:** Apply alternating zooms (medium 1.0x to close-up 1.15x) every 4 seconds to eliminate filler pacing and add visual energy. (Hint: Use FFmpeg `zoompan` filter or split-and-concat timing filters, or simpler: apply zoom transitions at specific intervals).
   - **Color Grading:** Apply a premium warm, high-contrast color grade (e.g. using FFmpeg `eq` or `curves` filter to boost saturation and contrast slightly).
3. **Outputs:**
   - Compile the final vertical video to: `D:\\Antigravity Agent\\Social Media Manager V2\\assets\\video\\final_export.mp4`.
4. **Failsafe Rules:**
   - Ensure the script handles Windows backslashes in file paths correctly for FFmpeg (escape them or use forward slashes for the subtitles filter).
   - Output clean logs during execution.
   - If the complex zoom filter fails or is too slow, fall back gracefully to overlays and subtitles on the raw video so that a valid output file is ALWAYS generated.

Return ONLY the Python code block starting with ```python and ending with ```. Do not include extra conversational text.
"""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://antigravity-agent.internal",
        "X-Title": "Antigravity Social Media Manager"
    }
    
    payload = {
        "model": "moonshotai/kimi-k2.6:free",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.3
    }
    
    print("[INFO] Submitting request to OpenRouter API (Kimi K2.6 Free)...")
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        if response.status_code == 200:
            data = response.json()
            code_text = data["choices"][0]["message"]["content"].strip()
            
            # Extract Python code
            if "```python" in code_text:
                code_text = code_text.split("```python")[1].split("```")[0].strip()
            elif "```" in code_text:
                code_text = code_text.split("```")[1].split("```")[0].strip()
                
            output_script_path = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents\compile_video.py"
            with open(output_script_path, 'w', encoding='utf-8') as f:
                f.write(code_text)
                
            print(f"[SUCCESS] Successfully compiled Kimi 2.6 video editing script to: {output_script_path}")
            print("=" * 60)
            print("PREVIEW OF GENERATED CODE:")
            print("\n".join(code_text.splitlines()[:25]))
            print("...")
            print("=" * 60)
        else:
            print(f"[ERROR] OpenRouter returned status code: {response.status_code}")
            print(f"[ERROR] Response: {response.text}")
            sys.exit(1)
    except Exception as e:
        print(f"[ERROR] OpenRouter request failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    query_kimi_for_video()
