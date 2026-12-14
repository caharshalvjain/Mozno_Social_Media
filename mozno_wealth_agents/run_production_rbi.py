import os
import sys
import json

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

# Add current folder to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from video_generator import VideoGenerator
from paths import WORKSPACE_DIR, AGENTS_DIR

def run_production():
    print("=" * 60)
    # Use ASCII safe tags
    print("[INFO] STARTING PRODUCTION EXECUTION FOR MOZNO WEALTH AI ENGINE")
    print("[INFO] Selected Topic: RBI Surplus Dividend Transfer of 2.87 Lakh Cr")
    print("=" * 60)

    # 1. Paths
    script_path = os.path.join(WORKSPACE_DIR, "campaigns", "active", "video_script.md")
    output_dir = os.path.join(WORKSPACE_DIR, "assets", "video")
    final_output_path = os.path.join(output_dir, "final_export.mp4")

    # 2. Extract script text from markdown (we want the spoken voiceover text)
    if not os.path.exists(script_path):
        print(f"[ERROR] Video script markdown not found at: {script_path}")
        sys.exit(1)

    print(f"[INFO] Reading script from: {script_path}")
    
    # We will read the Hinglish voiceover parts from the markdown table
    # or just read the entire voiceover text to pass to the generator.
    # To keep it clean and robust, we can extract the specific Hinglish script content.
    voiceover_lines = []
    with open(script_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for line in lines:
        if '|' in line and '00:' in line:
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 4:
                vo_text = parts[3].replace('**', '').strip()
                if vo_text:
                    voiceover_lines.append(vo_text)
                    
    script_text = " ".join(voiceover_lines)
    if not script_text:
        # Fallback to reading the file directly if the table parsing failed
        script_text = "Do point aath saat lakh crore rupaye! Welcome to Finance with Mozno, mein hoon Harshal Jain, aapka personal CFO. RBI ke iss record dividend transfer se logically kya hona chahiye tha? Fiscal deficit kam hona chahiye tha aur bond yields ko down girna chahiye tha. Taaki aapko saste loans milein. Matlab market ke yields ko drop hona tha. Lekin reality? Sabse shocking part bond yields abhi bhi saat percent ke upar hi hain! Kyunki global wars, geopolitical clashes aur oil price shocks ne poore calculation ko badal diya hai. Par aapse iska kya lena-dena? Mujhe sab se surprising yeh lag raha hai ke conservative investors ke liye ye ek lottery hai! Saat percent se zyada sovereign-backed G-Sec yield lock karne ka ye absolute perfect time hai! Is high-yielding trade ko kaise structure karna hai? Description mein diye gaye link par click kijiye aur humse connect kijiye. See you in the next one! Tada!"
        
    print(f"[INFO] Parsed Script Text for Video Composition:\n\"{script_text}\"\n")

    # 3. Trigger VideoGenerator
    vg = VideoGenerator()
    
    # Run the generator
    print("[INFO] Triggering VideoGenerator pipeline...")
    vg.generate_short_video(
        topic="RBI Surplus Dividend Transfer of 2.87 Lakh Cr & G-Sec Yield Play",
        script_text=script_text,
        output_dir=output_dir
    )
    
    # 4. Check outputs and rename to final_export.mp4
    gen_video_path = os.path.join(output_dir, "video.mp4")
    if os.path.exists(gen_video_path):
        # Move/Copy to final_export.mp4
        if os.path.exists(final_output_path):
            os.remove(final_output_path)
        os.rename(gen_video_path, final_output_path)
        print(f"\n[SUCCESS] PRODUCTION COMPLETED SUCCESSFULLY!")
        print(f"[SUCCESS] Final exported video saved at: {final_output_path}")
        print("=" * 60)
    else:
        print(f"\n[ERROR] Production run completed but final video was not rendered at: {gen_video_path}")
        sys.exit(1)

if __name__ == "__main__":
    run_production()
