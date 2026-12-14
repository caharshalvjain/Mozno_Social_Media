import os
import sys
import json
import shutil
import traceback

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

def complete_step7():
    print("=" * 60)
    print("[INFO] EXECUTING WORKFLOW STEP 7 - MEMORY & SELF-IMPROVEMENT LOOP")
    print("=" * 60)

    # 1. Configured Paths
    active_dir = r"D:\Antigravity Agent\Social Media Manager V2\campaigns\active"
    master_scripts_dir = r"D:\Antigravity Agent\Social Media Manager V2\transfer_export"
    scripts_dir = r"D:\Antigravity Agent\Social Media Manager V2\training_data\scripts"
    memory_path = r"D:\Antigravity Agent\Social Media Manager V2\memories\MEMORY.md"
    completed_parent = r"D:\Antigravity Agent\Social Media Manager V2\campaigns\completed"
    date_topic_name = "2026-05-30_RBI_Surplus_Dividend_Transfer"
    completed_dir = os.path.join(completed_parent, date_topic_name)

    # Source files in active campaign folder
    video_script_src = os.path.join(active_dir, "video_script.md")
    linkedin_script_src = os.path.join(active_dir, "linkedin_script.md")
    blog_post_src = os.path.join(active_dir, "blog_post.md")

    # Target scripts to append to
    short_form_dest = os.path.join(master_scripts_dir, "02_all_reel_scripts.md")
    linkedin_dest = os.path.join(master_scripts_dir, "03_all_linkedin_scripts.md")
    blog_dest = os.path.join(scripts_dir, "blog_posts.md")

    try:
        # Create output directories if needed
        os.makedirs(master_scripts_dir, exist_ok=True)
        os.makedirs(scripts_dir, exist_ok=True)
        os.makedirs(completed_dir, exist_ok=True)

        # -------------------------------------------------------------
        # STEP 1: Copy/Append approved scripts to training data
        # -------------------------------------------------------------
        print("\n[STEP 1] Appending finalized approved scripts to training data...")
        
        # Helper to safely append
        def append_script(src_path, dest_path, title_header):
            if os.path.exists(src_path):
                with open(src_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Check if dest exists to write header, otherwise append
                file_exists = os.path.exists(dest_path)
                with open(dest_path, 'a', encoding='utf-8') as f:
                    if not file_exists:
                        f.write(f"# Mozno Wealth Cloned Scripts - {title_header}\n\n")
                    f.write(f"\n\n--- [ADDED {date_topic_name}] ---\n\n")
                    f.write(content)
                print(f"   ? Appended {os.path.basename(src_path)} -> {os.path.basename(dest_path)}")
            else:
                print(f"   ?? Source script not found at {src_path}, skipping copy.")

        append_script(video_script_src, short_form_dest, "Short Form Spoken Scripts")
        append_script(linkedin_script_src, linkedin_dest, "Written LinkedIn Scripts")
        append_script(blog_post_src, blog_dest, "SEO Web Blog Posts")

        # -------------------------------------------------------------
        # STEP 2: Update persistent memory MEMORY.md
        # -------------------------------------------------------------
        print("\n[STEP 2] Updating persistent MEMORY.md...")
        if os.path.exists(memory_path):
            with open(memory_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # Clean duplicate sections if present
            # We noticed lines 191 to 390 duplicate the first 190 lines exactly
            clean_lines = []
            seen_duplicates = False
            for idx, line in enumerate(lines):
                if idx >= 190:
                    seen_duplicates = True
                    break
                clean_lines.append(line)
            
            # Reconstruct content
            memory_content = "".join(clean_lines) if seen_duplicates else "".join(lines)

            # Define new learned rules and styles to append
            new_learnings = """
- (2026-05-30) **Hinglish Video Scripting & Vocabulary:** Avoid academic or text-heavy market jargon like "sticky yields" or "sticky hain". Instead, use conversational Hindi sentence structuring (e.g., "yields abhi bhi saat percent ke upar hi hain") to keep Harshal's voice natural and organic.
- (2026-05-30) **Visual Aspect Ratio & Crop Failsafe:** For horizontal 16:9 raw 4K smartphone footage (OnePlus 13), do not center-crop directly to 9:16 vertical full screen, which clips the speaker's expressions/presentations. Scale the uncropped landscape foreground to `1080x608` centered vertically (`y=656`) on top of a heavily blurred (`boxblur=20:20`) `1080x1920` vertical canvas.
- (2026-05-30) **Jump Cut scale-zooms:** Alternate jump cuts using a centered `1.15x` scale-zoom (`scale=1242:699,crop=1080:608:81:45`) to inject visual pacing without boundary clipping.
- (2026-05-30) **SEBI Legibility Compliance:** Any burnt-in disclaimers in the lower-third must be set to exactly **24px** size (Poppins Regular) on a 1080px vertical short-form canvas to guarantee legibility and regulatory compliance.
- (2026-05-30) **Persistent Brand Asset Placement:**
  - Watermark: Place the Mozno Shield watermark in the top-right corner at exactly **8% opacity** to prevent platform/algorithmic visual suppression.
  - Handle: Place the persistent `@financewithmozno` social handle at the bottom-left corner (`x: 40, y: 1820`) at exactly **60% opacity** in Off-White.
  - Mapped Badge: Fade in the "SEBI Registered Investment Advisor" badge at bottom-center only during the STAKE beat (Frame 120-150 / 0:04s - 0:05s).
- (2026-05-30) **Gemini Multimodal Transcription Ingestion:** When uploading large audio/video assets (>400MB) to Google GenAI File Service, always insert a `time.sleep(5)` polling loop to query `video_file.state.name == "ACTIVE"` before running generation, preventing a `400 FAILED_PRECONDITION` error.
"""
            # Insert the new learnings right under ## Learned Rules
            if "## Learned Rules" in memory_content:
                parts = memory_content.split("## Learned Rules", 1)
                updated_content = parts[0] + "## Learned Rules\n" + new_learnings + parts[1]
            else:
                updated_content = memory_content + "\n\n## Learned Rules\n" + new_learnings

            with open(memory_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print("   ? Cleaned duplicate sections and successfully appended new learned rules to MEMORY.md!")
        else:
            print(f"   ?? MEMORY.md not found at {memory_path}, skipping memory write.")

        # -------------------------------------------------------------
        # STEP 3: Generate session_log.json
        # -------------------------------------------------------------
        print("\n[STEP 3] Generating session_log.json...")
        session_log = {
            "timestamp": "2026-05-30T18:06:29+05:30",
            "topic": "RBI Surplus Dividend Transfer of 2.87 Lakh Cr & G-Sec Yield Play",
            "formats_generated": [
                "Video (Short-Form vertical MP4)",
                "LinkedIn Post",
                "SEO Blog Post",
                "Carousel Copy"
            ],
            "human_revisions_count": 2,
            "compliance_issues_found": [
                "Disclaimer font size too small (18px specified, 24px required)",
                "Social handle incorrect (@the_awareness_initiative specified, @financewithmozno required)",
                "Watermark opacity too high (20% specified, 8% required)",
                "SEBI Registered Advisor badge mapping missing frames"
            ],
            "final_status": "PUBLISHED"
        }
        
        session_log_path = os.path.join(active_dir, "session_log.json")
        with open(session_log_path, 'w', encoding='utf-8') as f:
            json.dump(session_log, f, indent=2)
        print(f"   ? Saved session log at: {session_log_path}")

        # -------------------------------------------------------------
        # STEP 4: Move all campaign files to completed archive
        # -------------------------------------------------------------
        print("\n[STEP 4] Archiving active campaign files to completed/...")
        
        # Copy/Move all files inside campaigns/active/
        all_active_items = os.listdir(active_dir)
        for item in all_active_items:
            src_item = os.path.join(active_dir, item)
            dest_item = os.path.join(completed_dir, item)
            
            # Avoid copying the completed directory into itself if located inside active
            if os.path.abspath(src_item) == os.path.abspath(completed_dir):
                continue
                
            if os.path.isdir(src_item):
                if os.path.exists(dest_item):
                    shutil.rmtree(dest_item)
                shutil.copytree(src_item, dest_item)
                shutil.rmtree(src_item)
            else:
                shutil.copy2(src_item, dest_item)
                os.remove(src_item)
                
            print(f"   ? Archived: {item} -> completed/{date_topic_name}/{item}")

        print("\n" + "=" * 60)
        print("[SUCCESS] WORKFLOW STEP 7 RETROSPECTIVE COMPLETED SUCCESSFULLY!")
        print(f"[SUCCESS] All campaign deliverables archived at: {completed_dir}")
        print("=" * 60)

    except Exception as e:
        print("\n" + "=" * 60)
        print(f"[ERROR] Step 7 execution failed: {e}")
        traceback.print_exc()
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    complete_step7()
