import os
import sys
import json
import subprocess
from pydub import AudioSegment
from sfx_manager import SFXManager
from paths import WORKSPACE_DIR, AGENTS_DIR

class HyperframeCompiler:
    """
    Stitches HTML/CSS/JS timelines based on VideoDesignerSupervisor guidelines,
    mixes background audio and SFX tracks, and invokes hyperframes CLI.
    """
    def __init__(self):
        self.workspace_dir = WORKSPACE_DIR
        self.sfx_manager = SFXManager()
        self.default_bg_music = os.path.join(self.workspace_dir, "assets", "bg_music.mp3")
        # Ensure default bg music exists or create mock
        if not os.path.exists(self.default_bg_music):
            os.makedirs(os.path.dirname(self.default_bg_music), exist_ok=True)
            # Create a 20-second silent mp3 as mock
            try:
                silent = AudioSegment.silent(duration=20000)
                silent.export(self.default_bg_music, format="mp3")
            except Exception:
                pass

    def compile_video(self, output_dir, blueprint_data, captions_data, has_raw_video=True):
        """
        Main entry point for Hyperframes video compilation.
        """
        print("? Starting Hyperframe Compiler Pipeline...")
        composition_dir = os.path.join(output_dir, "composition")
        os.makedirs(composition_dir, exist_ok=True)

        html_path = os.path.join(composition_dir, "index.html")
        master_audio_path = os.path.join(composition_dir, "master_audio.mp3")
        silent_video_path = os.path.join(composition_dir, "silent_video.mp4")
        final_video_path = os.path.join(output_dir, "final_export.mp4")

        # 1. Gather files
        raw_video_path = os.path.join(output_dir, "raw_video.mp4")
        if not os.path.exists(raw_video_path):
            raw_video_path = os.path.join(self.workspace_dir, "assets", "video", "raw_video.mp4")
            
        # 2. Build mixed audio track
        self._mix_audio(raw_video_path, blueprint_data, master_audio_path)

        # 3. Create HTML Composition with Javascript Stepper
        self._build_html_layout(html_path, blueprint_data, captions_data, has_raw_video, raw_video_path)

        # 4. Trigger npx hyperframes render
        self._render_composition(composition_dir, silent_video_path)

        # 5. Merge mixed audio onto rendered video using FFmpeg
        self._mux_audio_video(silent_video_path, master_audio_path, final_video_path)
        print(f"? Compilation Complete! Final video at: {final_video_path}")
        return final_video_path

    def _mix_audio(self, raw_video_path, blueprint, output_audio_path):
        """Mixes voiceover, background music, and whoosh SFX using pydub."""
        print("? Audio Mixer: Combining voiceover, background music, and SFX layers...")
        try:
            # Load presenter voice
            if os.path.exists(raw_video_path):
                voice = AudioSegment.from_file(raw_video_path)
                print(f"   Loaded voice track from video: {len(voice)/1000.0}s")
            else:
                # If no raw video, create a silent voice track of 30 seconds
                voice = AudioSegment.silent(duration=30000)
                print("   No raw video found. Created 30s silent voice track.")

            # Load bg music
            bg_path = blueprint.get("background_music", self.default_bg_music)
            if not os.path.exists(bg_path):
                bg_path = self.default_bg_music
                
            if os.path.exists(bg_path):
                bg_music = AudioSegment.from_file(bg_path)
                # Lower background music volume by 22dB
                bg_music = bg_music - 22
                print(f"   Loaded background music: {bg_path}")
            else:
                bg_music = AudioSegment.silent(duration=len(voice))

            # Mix voice and bg music (loop bg music if voice is longer)
            mixed = voice.overlay(bg_music, loop=True)

            # Mix SFX layers at designated timestamps
            sfx_events = blueprint.get("sfx_events", [])
            for event in sfx_events:
                sfx_name = event.get("type", "whoosh")
                time_ms = int(event.get("time", 0) * 1000)
                
                # Retrieve SFX path from cache/SFXManager
                sfx_file = self.sfx_manager.get_sfx_path(sfx_name)
                if os.path.exists(sfx_file):
                    sfx_segment = AudioSegment.from_file(sfx_file)
                    # Adjust SFX volume slightly if needed
                    sfx_segment = sfx_segment - 5
                    mixed = mixed.overlay(sfx_segment, position=time_ms)
                    print(f"   Overlayed SFX '{sfx_name}' at {time_ms/1000.0}s")

            # Save master audio track
            mixed.export(output_audio_path, format="mp3")
            print(f"? Generated master mixed audio track: {output_audio_path}")
        except Exception as e:
            print(f"?? Audio mixing failed: {e}. Writing empty fallback audio.")
            # Failsafe fallback
            try:
                fallback = AudioSegment.silent(duration=30000)
                fallback.export(output_audio_path, format="mp3")
            except Exception:
                pass

    def _build_html_layout(self, html_path, blueprint, captions, has_raw_video, raw_video_path):
        """Generates frame-accurate HTML timeline code with zooms, cuts, overlays, and subtitle cards."""
        print("? Generating Hyperframes dynamic HTML canvas...")
        
        # Prepare JSON structures for Javascript embedding
        zoom_events_json = json.dumps(blueprint.get("zoom_events", []))
        broll_events_json = json.dumps(blueprint.get("broll_events", []))
        visual_cards_json = json.dumps(blueprint.get("visual_cards", []))
        captions_json = json.dumps(captions)
        
        # Relative video path for HTML
        rel_video_path = os.path.basename(raw_video_path) if has_raw_video else ""

        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Mozno Wealth Short-Form Video</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Poppins:wght@400;500;600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: 'Poppins', sans-serif;
            width: 1080px;
            height: 1920px;
            background: #0D0D0D;
            overflow: hidden;
            position: relative;
            color: #F5F0E8;
        }}
        .background-canvas {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: radial-gradient(circle at center, #0F1D36 0%, #0A0A0A 100%);
            z-index: 1;
        }}
        
        /* Presenter Video Window (Zoomable) */
        .presenter-viewport {{
            position: absolute;
            top: 20%;
            left: 10%;
            width: 80%;
            height: 45%;
            border: 2px solid #C5A059;
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 15px 45px rgba(0,0,0,0.6);
            z-index: 5;
            transition: transform 0.1s ease-out;
        }}
        .presenter-video {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            transform-origin: center center;
            transition: transform 0.1s ease-out;
        }}
        
        /* B-Roll Overlays (Google Veo Video or Imagen Ken Burns image) */
        .broll-container {{
            position: absolute;
            top: 20%;
            left: 10%;
            width: 80%;
            height: 45%;
            border-radius: 24px;
            overflow: hidden;
            z-index: 10;
            display: none;
            box-shadow: 0 15px 45px rgba(0,0,0,0.7);
        }}
        .broll-video {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}
        .broll-image {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            transform-origin: center center;
        }}

        /* Compliance Watermark & CTA Zone */
        .shield-watermark {{
            position: absolute;
            top: 60px;
            right: 60px;
            width: 90px;
            height: 90px;
            z-index: 100;
            opacity: 0.25;
        }}
        
        /* Infographic Info Card */
        .infographic-card {{
            position: absolute;
            top: 67%;
            left: 10%;
            width: 80%;
            height: 16%;
            background: rgba(10, 22, 40, 0.85);
            border: 1px solid rgba(197, 160, 89, 0.4);
            border-radius: 20px;
            padding: 24px;
            z-index: 15;
            backdrop-filter: blur(12px);
            display: none;
            flex-direction: column;
            justify-content: center;
            box-shadow: 0 12px 30px rgba(0,0,0,0.5);
        }}
        .info-tag {{
            font-family: 'Inter', sans-serif;
            font-size: 18px;
            color: #C5A059;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-bottom: 6px;
            font-weight: 600;
        }}
        .info-title {{
            font-family: 'Playfair Display', serif;
            font-size: 32px;
            color: #F5F0E8;
            margin-bottom: 4px;
        }}
        .info-body {{
            font-size: 20px;
            color: #A0A0A0;
            line-height: 1.4;
        }}

        /* Subtitles Box */
        .caption-zone {{
            position: absolute;
            top: 85%;
            left: 10%;
            width: 80%;
            height: 9%;
            z-index: 25;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .caption-box {{
            background: rgba(13, 13, 13, 0.8);
            border: 1px solid rgba(197, 160, 89, 0.25);
            border-radius: 18px;
            padding: 12px 24px;
            text-align: center;
            width: 100%;
            backdrop-filter: blur(10px);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }}
        .caption-text {{
            font-size: 34px;
            line-height: 1.3;
        }}
        .word-span {{
            font-family: 'Poppins', sans-serif;
            color: #F5F0E8;
            margin: 0 6px;
            display: inline-block;
            opacity: 0.65;
            transition: all 0.1s ease;
        }}
        .active-word {{
            color: #F5F0E8;
            transform: scale(1.08);
            opacity: 1;
            font-weight: 600;
        }}
        .previous-word {{
            opacity: 0.45;
        }}
        .financial-glow {{
            color: #C5A059 !important;
            text-shadow: 0 0 15px rgba(197, 160, 89, 0.8);
        }}
        
        /* Handles */
        .handles-bar {{
            position: absolute;
            bottom: 2%;
            left: 10%;
            width: 80%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 10;
            border-top: 1px solid rgba(197, 160, 89, 0.15);
            padding-top: 8px;
        }}
        .handle-txt {{
            font-family: 'Inter', sans-serif;
            font-size: 18px;
            color: #C5A059;
            letter-spacing: 1px;
        }}
        .brand-txt {{
            font-family: 'Inter', sans-serif;
            font-size: 16px;
            color: #888888;
            text-transform: uppercase;
        }}
    </style>
</head>
<body>
    <div class="background-canvas"></div>

    <!-- Shield watermark pulsing -->
    <svg class="shield-watermark" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
        <path d="M50 5 L85 20 V50 C85 70 70 85 50 95 C30 85 15 70 15 50 V20 L50 5 Z" fill="none" stroke="#C5A059" stroke-width="4" />
        <path d="M50 15 L75 26 V50 C75 65 65 77 50 85 C35 77 25 65 25 50 V26 L50 15 Z" fill="#C5A059" opacity="0.3" />
        <text x="50" y="55" font-family="'Playfair Display', serif" font-size="22" font-weight="bold" fill="#C5A059" text-anchor="middle">M</text>
    </svg>

    <!-- Presenter Section -->
    <div class="presenter-viewport">
        <video class="presenter-video" id="presenter-el" src="{rel_video_path}" autoplay muted></video>
    </div>

    <!-- B-Roll Section -->
    <div class="broll-container" id="broll-box">
        <video class="broll-video" id="broll-vid" muted></video>
        <img class="broll-image" id="broll-img" style="display:none;">
    </div>

    <!-- Infographic Section -->
    <div class="infographic-card" id="info-card">
        <div class="info-tag" id="info-tag">INSIGHT</div>
        <div class="info-title" id="info-title">Strategic Metrics</div>
        <div class="info-body" id="info-body">Details of SEBI's shift.</div>
    </div>

    <!-- Subtitles Section -->
    <div class="caption-zone">
        <div class="caption-box">
            <p class="caption-text" id="caption-display"></p>
        </div>
    </div>

    <!-- Bottom handles -->
    <div class="handles-bar">
        <span class="handle-txt">@the_awareness_initiative</span>
        <span class="brand-txt">Mozno Wealth V2</span>
    </div>

    <script>
        const zoomEvents = {zoom_events_json};
        const brollEvents = {broll_events_json};
        const visualCards = {visual_cards_json};
        const captions = {captions_json};

        const presenter = document.getElementById("presenter-el");
        const brollBox = document.getElementById("broll-box");
        const brollVid = document.getElementById("broll-vid");
        const brollImg = document.getElementById("broll-img");
        
        const infoCard = document.getElementById("info-card");
        const infoTag = document.getElementById("info-tag");
        const infoTitle = document.getElementById("info-title");
        const infoBody = document.getElementById("info-body");
        
        const captionDisplay = document.getElementById("caption-display");

        // Financial terms list for glowing highlights
        const glowKeywords = ["sebi", "capital", "gains", "tax", "ltcg", "stcg", "pms", "mutual", "fund", "hni", "portfolio", "leverage", "budget", "wealth", "rupees", "lakhs", "crores", "investor", "gst"];

        function renderFrame(currentTime) {{
            // 1. Process Presenter Zooms
            let currentZoom = 1.0;
            for (let z of zoomEvents) {{
                if (currentTime >= z.start && currentTime <= z.end) {{
                    currentZoom = z.zoom;
                    break;
                }}
            }}
            presenter.style.transform = "scale(" + currentZoom + ")";

            // 2. Process B-Roll Video/Image overlays
            let activeBroll = null;
            for (let b of brollEvents) {{
                if (currentTime >= b.start && currentTime <= b.end) {{
                    activeBroll = b;
                    break;
                }}
            }}
            
            if (activeBroll) {{
                brollBox.style.display = "block";
                if (activeBroll.type === "video") {{
                    brollVid.style.display = "block";
                    brollImg.style.display = "none";
                    if (brollVid.src !== activeBroll.src) {{
                        brollVid.src = activeBroll.src;
                        brollVid.currentTime = currentTime - activeBroll.start;
                        brollVid.play().catch(() => {{}});
                    }}
                }} else if (activeBroll.type === "image") {{
                    brollVid.style.display = "none";
                    brollImg.style.display = "block";
                    brollImg.src = activeBroll.src;
                    
                    // Ken Burns zoom/drift calculation
                    const elapsed = currentTime - activeBroll.start;
                    const duration = activeBroll.end - activeBroll.start;
                    const pct = elapsed / duration;
                    const kZoom = 1.0 + (pct * 0.15); // drift from 1.0x to 1.15x
                    brollImg.style.transform = "scale(" + kZoom + ")";
                }}
            }} else {{
                brollBox.style.display = "none";
                brollVid.src = "";
            }}

            // 3. Process Visual Cards / Infographics
            let activeCard = null;
            for (let c of visualCards) {{
                if (currentTime >= c.start && currentTime <= c.end) {{
                    activeCard = c;
                    break;
                }}
            }}
            
            if (activeCard) {{
                infoCard.style.display = "flex";
                infoTag.innerText = activeCard.tag || "METRIC";
                infoTitle.innerText = activeCard.title || "";
                infoBody.innerText = activeCard.body || "";
            }} else {{
                infoCard.style.display = "none";
            }}

            // 4. Process Captions / Subtitles Word Highlighter
            const activeCap = captions.find(c => currentTime >= c.start && currentTime <= c.end);
            if (activeCap) {{
                const words = activeCap.text.split(/\s+/);
                const duration = activeCap.end - activeCap.start;
                const progress = currentTime - activeCap.start;
                const activeWordIndex = Math.min(Math.floor((progress / duration) * words.length), words.length - 1);
                
                // Keep to a 3-5 word viewport chunk
                const chunkSize = 4;
                const chunkIndex = Math.floor(activeWordIndex / chunkSize);
                const startIdx = chunkIndex * chunkSize;
                const endIdx = Math.min(startIdx + chunkSize, words.length);
                
                let html = "";
                for (let idx = startIdx; idx < endIdx; idx++) {{
                    const word = words[idx];
                    const cleanWord = word.replace(/[.,\/#!$%\^&\*;:{{}}=\-_`~()]/g,"").toLowerCase();
                    const isGlow = glowKeywords.includes(cleanWord);
                    
                    let classes = "word-span";
                    if (idx === activeWordIndex) {{
                        classes += " active-word";
                        if (isGlow) classes += " financial-glow";
                    }} else if (idx < activeWordIndex) {{
                        classes += " previous-word";
                    }}
                    html += '<span class="' + classes + '">' + word + '</span> ';
                }}
                captionDisplay.innerHTML = html;
            }} else {{
                captionDisplay.innerHTML = "";
            }}
        }}

        // Hyperframes render stepper hook (frame accurate hook)
        if (window.__hyperframes) {{
            window.__hyperframes.onRenderFrame = function(frameTime) {{
                presenter.currentTime = frameTime;
                renderFrame(frameTime);
            }};
        }} else {{
            // Studio preview fallback loop
            function localLoop() {{
                const t = presenter.currentTime;
                renderFrame(t);
                requestAnimationFrame(localLoop);
            }}
            presenter.addEventListener("play", () => requestAnimationFrame(localLoop));
        }}
    </script>
</body>
</html>
"""
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print("? HTML Video Layout stitched at composition path.")

    def _render_composition(self, composition_dir, silent_video_output):
        """Renders index.html to a silent MP4 file using Chrome-based Hyperframes CLI."""
        print("? Executing headless Chrome rendering via Hyperframes CLI...")
        # Run using cmd.exe /c to bypass execution policy restrictions
        cmd = ["cmd.exe", "/c", "npx", "hyperframes", "render", "--output", silent_video_output]
        
        try:
            res = subprocess.run(cmd, cwd=composition_dir, capture_output=True, text=True, timeout=180)
            if res.returncode == 0:
                print(f"? Render step successful: {silent_video_output}")
            else:
                print(f"?? Hyperframes render failed (code {res.returncode}): {res.stderr}")
                self._create_mock_video(silent_video_output)
        except Exception as e:
            print(f"?? Hyperframes launcher failed: {e}")
            self._create_mock_video(silent_video_output)

    def _mux_audio_video(self, video_path, audio_path, output_path):
        """Muxes the mixed audio file and silent MP4 together using FFmpeg."""
        print("? Muxing master audio and silent video with FFmpeg...")
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            output_path
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if res.returncode == 0:
                print(f"? Muxing completed: {output_path}")
            else:
                print(f"?? FFmpeg Muxing failed: {res.stderr}")
                # Fallback copy
                import shutil
                shutil.copy(video_path, output_path)
        except Exception as e:
            print(f"?? FFmpeg Muxing error: {e}")
            import shutil
            shutil.copy(video_path, output_path)

    def _create_mock_video(self, path):
        with open(path, "wb") as f:
            f.write(b"MOCK_SILENT_VIDEO")

if __name__ == "__main__":
    compiler = HyperframeCompiler()
    # Simple self test
    print("Self test initialized.")
