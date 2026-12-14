import os
import re
import sys
import subprocess
import traceback

def get_video_duration(video_path):
    """Retrieves duration of a video file using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(res.stdout.strip())
    except Exception as e:
        print(f"[WARNING] Failed to get video duration via ffprobe: {e}")
        # Fallback parsing via ffmpeg
        cmd_ff = ["ffmpeg", "-i", video_path]
        res_ff = subprocess.run(cmd_ff, capture_output=True, text=True)
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res_ff.stderr)
        if match:
            h, m, s = match.groups()
            return int(h) * 3600 + int(m) * 60 + float(s)
        return 0.0

def detect_silence_intervals(video_path, noise_db=-35, silence_duration=0.4):
    """Detects start and end timestamps of silence intervals using ffmpeg silencedetect."""
    print(f"[CLEANER] Detecting silence (noise < {noise_db}dB, dur >= {silence_duration}s)...")
    cmd = [
        "ffmpeg", "-i", video_path,
        "-af", f"silencedetect=noise={noise_db}dB:d={silence_duration}",
        "-f", "null", "-"
    ]
    
    # ffmpeg outputs silencedetect logs to stderr
    res = subprocess.run(cmd, capture_output=True, text=True)
    logs = res.stderr
    
    silences = []
    current_start = None
    
    for line in logs.splitlines():
        # Look for silence start
        # Example: [silencedetect @ 0000021c3bb54f80] silence_start: 3.24
        start_match = re.search(r"silence_start:\s*(\d+(?:\.\d+)?)", line)
        if start_match:
            current_start = float(start_match.group(1))
            
        # Look for silence end
        # Example: [silencedetect @ 0000021c3bb54f80] silence_end: 4.89 | silence_duration: 1.65
        end_match = re.search(r"silence_end:\s*(\d+(?:\.\d+)?)\s*\|\s*silence_duration:\s*(\d+(?:\.\d+)?)", line)
        if end_match and current_start is not None:
            end_t = float(end_match.group(1))
            silences.append((current_start, end_t))
            current_start = None
            
    print(f"[CLEANER] Found {len(silences)} silent intervals.")
    for idx, (s, e) in enumerate(silences):
        print(f"  - Silence {idx + 1}: {s:.2f}s -> {e:.2f}s (dur: {e-s:.2f}s)")
        
    return silences

def calculate_active_intervals(total_duration, silences):
    """Computes the list of active/vocal intervals by subtracting silences from total duration."""
    if not silences:
        return [(0.0, total_duration)]
        
    active = []
    last_end = 0.0
    
    for start, end in silences:
        # If there's an active gap between last silence end and current silence start
        if start > last_end + 0.05: # ignore active segments less than 50ms
            active.append((last_end, start))
        last_end = end
        
    if total_duration > last_end + 0.05:
        active.append((last_end, total_duration))
        
    return active

def clean_video(input_path, output_path, noise_db=-35, silence_duration=0.4):
    """
    Main entry point: detects silence, cuts active segments, applies audio fades,
    and concatenates them to export a clean, high-retention video track.
    """
    print("=" * 60)
    print(f"[CLEANER] STARTING SILENCE TRIMMING: {input_path}")
    print("=" * 60)
    
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input video not found: {input_path}")
        
    total_dur = get_video_duration(input_path)
    if total_dur <= 0:
        print("[WARNING] Failed to determine video duration. Skipping cleaning and copying original.")
        import shutil
        shutil.copy(input_path, output_path)
        return
        
    print(f"[CLEANER] Total input duration: {total_dur:.2f} seconds")
    
    silences = detect_silence_intervals(input_path, noise_db, silence_duration)
    active_intervals = calculate_active_intervals(total_dur, silences)
    
    if len(active_intervals) <= 1 and (not silences or silences[0][0] == 0.0 and silences[0][1] == total_dur):
        # No silences or entire video is silence/active
        print("[CLEANER] No silence cuts needed. Copying original file.")
        import shutil
        shutil.copy(input_path, output_path)
        return
        
    print(f"[CLEANER] Output will consist of {len(active_intervals)} active segments:")
    for idx, (s, e) in enumerate(active_intervals):
        print(f"  - Segment {idx + 1}: {s:.2f}s -> {e:.2f}s (dur: {e-s:.2f}s)")
        
    temp_segments = []
    inputs_txt = "temp_clean_inputs.txt"
    
    try:
        # Create each active segment with 15ms fade-in/fade-out on audio to prevent pops
        for idx, (start, end) in enumerate(active_intervals):
            dur = end - start
            seg_filename = f"temp_clean_seg_{idx}.mp4"
            temp_segments.append(seg_filename)
            
            # Apply 15ms audio fade-in at beginning and 15ms audio fade-out at end of segment
            # Formula: afade=t=in:st=0:d=0.015,afade=t=out:st={dur-0.015}:d=0.015
            audio_filter = f"afade=t=in:st=0:d=0.015,afade=t=out:st={dur-0.015:.3f}:d=0.015"
            
            print(f"  -> Cutting segment {idx + 1}/{len(active_intervals)} ({start:.2f}s -> {end:.2f}s)...")
            cmd = [
                "ffmpeg", "-y",
                "-ss", f"{start:.3f}",
                "-to", f"{end:.3f}",
                "-i", input_path,
                "-vf", "scale=1080:1920", # Maintain vertical layout format
                "-af", audio_filter,
                "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k",
                seg_filename
            ]
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            
        # Write files list for concat
        with open(inputs_txt, 'w', encoding='utf-8') as f:
            for seg in temp_segments:
                f.write(f"file '{seg}'\n")
                
        # Concat segments
        print("[CLEANER] Concatenating cleaned segments into output stream...")
        concat_cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", inputs_txt,
            "-c", "copy",
            output_path
        ]
        subprocess.run(concat_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        
        cleaned_dur = get_video_duration(output_path)
        reduction = total_dur - cleaned_dur
        print("=" * 60)
        print(f"[SUCCESS] Silence cleaning completed successfully!")
        print(f"[SUCCESS] Cleaned video: {output_path}")
        print(f"[SUCCESS] Duration reduced from {total_dur:.2f}s to {cleaned_dur:.2f}s (trimmed {reduction:.2f}s)")
        print("=" * 60)
        
    except Exception as e:
        print(f"[ERROR] Silence trimming failed: {e}")
        traceback.print_exc()
        raise e
    finally:
        # Cleanup temp segment files
        print("[CLEANER] Cleaning up intermediate segment files...")
        if os.path.exists(inputs_txt):
            try:
                os.remove(inputs_txt)
            except Exception:
                pass
        for seg in temp_segments:
            if os.path.exists(seg):
                try:
                    os.remove(seg)
                except Exception:
                    pass
        print("[INFO] Cleanup completed!")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python video_cleaner.py <input_video> <output_video>")
    else:
        clean_video(sys.argv[1], sys.argv[2])
