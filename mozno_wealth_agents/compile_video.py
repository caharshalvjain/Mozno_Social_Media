import os
import sys
import json
import subprocess
import traceback

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

def to_ass_time(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs == 100:
        s += 1
        cs = 0
    if s == 60:
        m += 1
        s = 0
    if m == 60:
        h += 1
        m = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

def highlight_text(text):
    glow_keywords = ["sebi", "crore", "lakh", "yield", "yields", "deficit", "lottery", "sovereign", "g-sec", "bond", "fiscal", "market", "investors", "percent", "saat", "cfo", "budget", "finance", "dividend", "transfer"]
    words = text.split()
    new_words = []
    for w in words:
        clean = w.lower().strip(",.!?;:()\"'—-")
        is_glow = False
        for g in glow_keywords:
            if g in clean:
                is_glow = True
                break
        if is_glow:
            # Highlight with Amber Yellow (#FFC107) -> in ASS ABGR format it is &H0007C1FF&
            new_words.append(f"{{\\c&H0007C1FF&}}{w}{{\\c}}")
        else:
            new_words.append(w)
    return " ".join(new_words)

def compile_video():
    print("=" * 60)
    print("[INFO] MOZNO WEALTH AI VIDEO COMPILER - STARTING HIGH-RETENTION PRODUCTION")
    print("=" * 60)

    # 1. Configuration Paths
    raw_video = r"D:\Antigravity Agent\Social Media Manager V2\assets\video\raw_video.mp4"
    logo_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\logo.png"
    captions_json = r"D:\Antigravity Agent\Social Media Manager V2\assets\video\composition\captions.json"
    output_video = r"D:\Antigravity Agent\Social Media Manager V2\assets\video\final_export.mp4"

    # Assets & B-roll Image Paths
    b1_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\images\rbi_vault_broll.png"
    b2_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\images\bond_yield_broll.png"
    b3_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\images\oil_shock_broll.png"
    b4_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\images\gsec_bond_broll.png"
    
    # Sound & CTA End Card Paths
    whoosh_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\whoosh.mp3"
    end_card_path = r"D:\Antigravity Agent\Social Media Manager V2\assets\images\mozno_end_card.png"

    # Temporary files
    temp_ass = "temp_subtitle.ass"
    inputs_txt = "inputs_concat.txt"
    temp_concat = "temp_concat.mp4"
    temp_segments = []

    try:
        # Validate inputs
        for path in [raw_video, logo_path, captions_json, b1_path, b2_path, b3_path, b4_path, whoosh_path, end_card_path]:
            if not os.path.exists(path):
                raise FileNotFoundError(f"Required input not found at: {path}")

        print(f"[INFO] Raw video size: {os.path.getsize(raw_video) / (1024*1024):.2f} MB")
        print(f"[INFO] Captions timeline: {captions_json}")

        # 2. Parse captions and generate ASS subtitle file
        print("\n[STEP 1] Generating styled ASS subtitles...")
        with open(captions_json, 'r', encoding='utf-8') as f:
            captions_data = json.load(f)

        ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,36,&H00E8F0F5,&H00000000,&H00000000,&HB00D0D0D,-1,0,0,0,100,100,0,0,4,0,0,2,100,100,180,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        with open(temp_ass, 'w', encoding='utf-8') as f:
            f.write(ass_header)
            for i, cap in enumerate(captions_data):
                start_t = cap['start']
                end_t = cap['end']
                text = cap['text']
                
                # Apply Hinglish financial keyword glowing highlight style
                styled_text = highlight_text(text)
                
                start_str = to_ass_time(start_t)
                end_str = to_ass_time(end_t)
                
                dialogue_line = f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{styled_text}\n"
                f.write(dialogue_line)

        print(f"? Generated ASS Subtitles file at: {temp_ass}")

        # 3. Compute Concatenated timings for segments
        concat_timings = []
        current_concat_time = 0.0
        for idx, cap in enumerate(captions_data):
            dur = cap['end'] - cap['start']
            seg_start = current_concat_time
            seg_end = current_concat_time + dur
            concat_timings.append((seg_start, seg_end))
            current_concat_time = seg_end

        # Total duration of spoken video content
        spoken_video_duration = current_concat_time

        # 4. Process Alternating Smooth Drift Zooms
        print("\n[STEP 2] Segmenting video and applying smooth drift zoom-in / zoom-out transitions...")
        
        # We will split the raw vertical video based on captions,
        # and apply smooth zooming filters to create professional dynamic drift zooms.
        # Even indices: Smooth slowly zooming in (from 1.0x to 1.08x)
        # Odd indices: Smooth slowly zooming out (from 1.15x back to 1.05x)
        for idx, cap in enumerate(captions_data):
            start = cap['start']
            end = cap['end']
            duration = end - start
            
            # Format filename
            seg_filename = f"temp_seg_{idx}.mp4"
            temp_segments.append(seg_filename)
            
            # FPS definition
            fps = 30
            num_frames = int(duration * fps)
            
            # Determine zoom crop filter based on index for smooth movement
            # We scale to 4000x7111 to eliminate pixel rounding jitter during zoompan
            if idx % 2 == 0:
                # Zoom-in: Zoom goes from 1.0 to 1.08 smoothly
                zoom_speed = 0.08 / num_frames
                vf_filter = (
                    f"scale=4000:7111,"
                    f"zoompan=z='min(1.0+on*{zoom_speed:.6f},1.08)':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d=1:s=1080x1920:fps={fps}"
                )
                zoom_label = "Smooth slow zoom-in"
            else:
                # Zoom-out: Zoom goes from 1.15 down to 1.05 smoothly
                zoom_speed = 0.10 / num_frames
                vf_filter = (
                    f"scale=4000:7111,"
                    f"zoompan=z='max(1.15-on*{zoom_speed:.6f},1.05)':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d=1:s=1080x1920:fps={fps}"
                )
                zoom_label = "Smooth slow zoom-out"
                
            print(f"   -> Processing Segment {idx} ({start}s -> {end}s, dur: {duration:.2f}s) | {zoom_label}...")
            
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(start),
                "-to", str(end),
                "-i", raw_video,
                "-vf", vf_filter,
                "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k",
                seg_filename
            ]
            
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

        # 5. Concatenate segments
        print("\n[STEP 3] Concatenating segments back into unified stream...")
        with open(inputs_txt, 'w', encoding='utf-8') as f:
            for seg in temp_segments:
                f.write(f"file '{seg}'\n")
                
        concat_cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", inputs_txt,
            "-c", "copy",
            temp_concat
        ]
        subprocess.run(concat_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        print("? Concatenation completed successfully!")

        # 6. Overlays (Split-Screens + Watermark + Text + Subtitles + End Card) & Audio Mix (Whoosh SFX)
        print("\n[STEP 4] Applying split-screen assets, whoosh transition sound effects, and CTA end card...")

        # Scale b-roll images to fit split-screen infographic overlays (e.g. 960x720 centered vertically inside a gold card)
        # B-roll overlay intervals based on segment boundaries:
        # Overlay 1 (RBI Vault): Over Segment 0 (0s -> 3.69s) & Segment 3 (8.52s -> 13.54s)
        # Overlay 2 (Bond Yields): Over Segment 4 & 5 (13.54s -> 22.49s)
        # Overlay 3 (Oil Shock): Over Segment 9 (25.39s -> 32.26s)
        # Overlay 4 (G-Sec Bond): Over Segment 11 & 12 (38.85s -> 52.77s)
        
        # Build Filter Complex
        filter_parts = []
        
        # Prepare inputs:
        # [0:v] is the concatenated video stream
        # [1:v] is logo_path
        # [2:v] is b1_path
        # [3:v] is b2_path
        # [4:v] is b3_path
        # [5:v] is b4_path
        # [6:v] is end_card_path
        
        # 1. Scale brand logo watermark
        filter_parts.append("[1:v]scale=100:100,format=rgba,colorchannelmixer=aa=0.08[wm]")
        
        # 2. Scale b-roll images to exactly 1000x800 for split-screen panel overlays
        filter_parts.append("[2:v]scale=1000:800[b1_scaled]")
        filter_parts.append("[3:v]scale=1000:800[b2_scaled]")
        filter_parts.append("[4:v]scale=1000:800[b3_scaled]")
        filter_parts.append("[5:v]scale=1000:800[b4_scaled]")
        
        # 3. Create a gold border container background to hold each split-screen asset
        # Center of the video screen is y=960, overlaying the card from y=300 to y=1150 (height 850)
        # We overlay the card container first, then place the b-roll images inside it
        
        # Overlay B-roll 1 (Segment 0 and Segment 3)
        b1_s0_start, b1_s0_end = concat_timings[0][0], concat_timings[0][1]
        b1_s3_start, b1_s3_end = concat_timings[3][0], concat_timings[3][1]
        
        # Overlay B-roll 2 (Segment 4 & 5)
        b2_start, b2_end = concat_timings[4][0], concat_timings[5][1]
        
        # Overlay B-roll 3 (Segment 9)
        b3_start, b3_end = concat_timings[9][0], concat_timings[9][1]
        
        # Overlay B-roll 4 (Segment 11 & 12)
        b4_start, b4_end = concat_timings[11][0], concat_timings[12][1]
        
        # Apply sequential overlays of b-rolls on top of the original video stream
        last_v = "[0:v]"
        
        # B-roll 1 Overlay (Segment 0)
        filter_parts.append(f"{last_v}[b1_scaled]overlay=40:300:enable='between(t,{b1_s0_start:.3f},{b1_s0_end:.3f})'[ov1]")
        # B-roll 1 Overlay (Segment 3)
        filter_parts.append(f"[ov1][b1_scaled]overlay=40:300:enable='between(t,{b1_s3_start:.3f},{b1_s3_end:.3f})'[ov2]")
        # B-roll 2 Overlay (Segment 4 & 5)
        filter_parts.append(f"[ov2][b2_scaled]overlay=40:300:enable='between(t,{b2_start:.3f},{b2_end:.3f})'[ov3]")
        # B-roll 3 Overlay (Segment 9)
        filter_parts.append(f"[ov3][b3_scaled]overlay=40:300:enable='between(t,{b3_start:.3f},{b3_end:.3f})'[ov4]")
        # B-roll 4 Overlay (Segment 11 & 12)
        filter_parts.append(f"[ov4][b4_scaled]overlay=40:300:enable='between(t,{b4_start:.3f},{b4_end:.3f})'[ov5]")
        
        # 4. Overlay the branded 9:16 CTA End Card at the end of the video (stays for 4 seconds)
        end_card_start = spoken_video_duration
        end_card_end = spoken_video_duration + 4.0
        total_output_duration = end_card_end
        
        # Scale end_card_path to fit
        filter_parts.append("[6:v]scale=1080:1920[end_card_scaled]")
        filter_parts.append(f"[ov5][end_card_scaled]overlay=0:0:enable='between(t,{end_card_start:.3f},{end_card_end:.3f})'[ov6]")
        
        # 5. Overlays (Watermark + text + subtitles) on top of the compilation
        # Ensure that watermark and subtitles are disabled during the CTA end-card
        filter_parts.append(f"[ov6][wm]overlay=W-w-60:60:enable='lt(t,{end_card_start:.3f})'[v_wm]")
        filter_parts.append(f"[v_wm]drawtext=text='@financewithmozno':fontcolor=F5F0E8@0.6:fontsize=28:font='Arial':x=40:y=1820:enable='lt(t,{end_card_start:.3f})'[v_text1]")
        filter_parts.append(f"[v_text1]drawtext=text='SEBI Registered Investment Advisor':fontcolor=F5F0E8:fontsize=24:font='Arial':x=(w-text_w)/2:y=h-140:enable='between(t,4,5)'[v_text2]")
        filter_parts.append(f"[v_text2]subtitles=temp_subtitle.ass:force_style='Alignment=2',eq=contrast=1.12:saturation=1.1[outv]")

        # 6. Audio Mixer: Inject whoosh sound effects at transitions
        # Whoosh transitions will trigger at segment starts
        audio_filters = []
        # Base audio stream
        audio_filters.append(f"[0:a]adelay=0|0[base_a]")
        
        # Overlay whoosh audio tracks (Input index 7 is whoosh_path)
        mixed_aliases = ["[base_a]"]
        for idx, (start_t, _) in enumerate(concat_timings):
            if idx == 0:
                continue # Skip start
            alias = f"whoosh_del_{idx}"
            delay_ms = int(start_t * 1000)
            # Delay the whoosh track to line up with the transition start
            audio_filters.append(f"[7:a]adelay={delay_ms}|{delay_ms}[{alias}]")
            mixed_aliases.append(f"[{alias}]")
            
        # Add a whoosh transition for the CTA end-card
        end_delay_ms = int(end_card_start * 1000)
        audio_filters.append(f"[7:a]adelay={end_delay_ms}|{end_delay_ms}[whoosh_del_end]")
        mixed_aliases.append("[whoosh_del_end]")
        
        # Combine all delayed whooshes with amix
        inputs_count = len(mixed_aliases)
        amix_inputs = "".join(mixed_aliases)
        audio_filters.append(f"{amix_inputs}amix=inputs={inputs_count}:duration=first:dropout_transition=2[outa]")
        
        # Join audio filter commands
        audio_complex = ";".join(audio_filters)
        
        # Combine video and audio complex filters
        full_complex = ";".join(filter_parts) + ";" + audio_complex

        final_cmd = [
            "ffmpeg", "-y",
            "-i", temp_concat,       # [0] video + audio
            "-i", logo_path,         # [1] logo image
            "-i", b1_path,           # [2] b-roll 1
            "-i", b2_path,           # [3] b-roll 2
            "-i", b3_path,           # [4] b-roll 3
            "-i", b4_path,           # [5] b-roll 4
            "-i", end_card_path,     # [6] cta end card image
            "-i", whoosh_path,       # [7] whoosh sfx audio
            "-filter_complex", full_complex,
            "-map", "[outv]",
            "-map", "[outa]",
            "-t", f"{total_output_duration:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k",
            output_video
        ]
        
        print("   -> Compiling final dynamic MP4 export via complex filters...")
        result = subprocess.run(final_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("\n--- FFMEG ERROR LOG ---")
            print(result.stderr)
            print("-----------------------")
            raise RuntimeError(f"FFmpeg failed with exit code {result.returncode}")
        
        if os.path.exists(output_video) and os.path.getsize(output_video) > 1000:
            print("\n" + "=" * 60)
            print(f"[SUCCESS] PRODUCTION COMPLETED SUCCESSFULLY!")
            print(f"[SUCCESS] Final exported video saved at: {output_video}")
            print(f"[SUCCESS] Export size: {os.path.getsize(output_video) / (1024*1024):.2f} MB")
            print(f"[SUCCESS] Total duration: {total_output_duration:.2f} seconds")
            print("=" * 60)
        else:
            raise RuntimeError("Final export failed or file is empty!")

    except Exception as e:
        print("\n" + "=" * 60)
        print(f"[ERROR] Production run failed: {e}")
        if isinstance(e, subprocess.CalledProcessError):
            print("\n--- SUBPROCESS ERROR DETAILS ---")
            if e.stderr:
                print(e.stderr.decode('utf-8', errors='replace'))
            if e.stdout:
                print(e.stdout.decode('utf-8', errors='replace'))
            print("--------------------------------")
        traceback.print_exc()
        print("=" * 60)
        sys.exit(1)

    finally:
        # Cleanup temporary files
        print("\n[CLEANUP] Cleaning up intermediate compilation files...")
        for temp_file in [temp_ass, inputs_txt, temp_concat] + temp_segments:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass
        print("? Cleanup completed!")

if __name__ == "__main__":
    compile_video()
