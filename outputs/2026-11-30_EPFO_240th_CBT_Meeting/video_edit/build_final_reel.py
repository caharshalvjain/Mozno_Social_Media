import os
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

BASE_DIR = Path(r"d:\Antigravity Agent\Social Media Manager V2\outputs\2026-11-30_EPFO_240th_CBT_Meeting")
WORK_DIR = BASE_DIR / "video_edit"
ASSETS_DIR = Path(r"d:\Antigravity Agent\Social Media Manager V2\assets")
OUTPUT_VIDEO = BASE_DIR / "EPFO_3_Big_Changes_Final_Reel.mp4"

RAW_WHOLE = WORK_DIR / "raw_whole_video.mp4"
RAW_POINT3 = WORK_DIR / "raw_point_no_3.mp4"
LOGO_PATH = ASSETS_DIR / "logo.png"
WHOOSH_PATH = ASSETS_DIR / "whoosh.mp3"

GOLD = (197, 160, 89)
JADE = (0, 150, 119)
AMBER = (255, 193, 7)
CHARCOAL = (13, 13, 13)
OFF_WHITE = (245, 240, 232)
MUTED_WHITE = (216, 210, 197)


def get_fonts() -> tuple[str, str]:
    fonts_dir = Path(r"C:\Windows\Fonts")
    bold_candidates = ["segoeuib.ttf", "arialbd.ttf"]
    reg_candidates = ["segoeui.ttf", "arial.ttf"]
    bold_path = next((str(fonts_dir / f) for f in bold_candidates if (fonts_dir / f).exists()), "")
    reg_path = next((str(fonts_dir / f) for f in reg_candidates if (fonts_dir / f).exists()), "")
    if not bold_path or not reg_path:
        raise FileNotFoundError("Required Windows fonts (Segoe UI or Arial) not found.")
    return bold_path, reg_path


def fit_font(draw: ImageDraw.ImageDraw, text: str, font_path: str, start_size: int, max_width: int, min_size: int = 20) -> ImageFont.FreeTypeFont:
    size = start_size
    while size >= min_size:
        font = ImageFont.truetype(font_path, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(font_path, min_size)


def create_top_card(out_path: Path, label: str, headline: str, subline: str, accent: tuple[int, int, int], bold_font: str, reg_font: str) -> None:
    w, h = 980, 260
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded card background + accent border
    draw.rounded_rectangle(
        [(0, 0), (w - 1, h - 1)],
        radius=26,
        fill=(*CHARCOAL, 232),
        outline=(*accent, 210),
        width=3,
    )
    # Left accent bar
    draw.rounded_rectangle(
        [(22, 28), (34, h - 28)],
        radius=6,
        fill=(*accent, 255),
    )

    text_x = 58
    max_w = w - text_x - 36

    f_label = fit_font(draw, label, bold_font, 26, max_w)
    f_head = fit_font(draw, headline, bold_font, 50, max_w)
    f_sub = fit_font(draw, subline, reg_font, 30, max_w)

    draw.text((text_x, 34), label, font=f_label, fill=(*accent, 255))
    draw.text((text_x, 82), headline, font=f_head, fill=(*OFF_WHITE, 255))
    draw.text((text_x, 168), subline, font=f_sub, fill=(*MUTED_WHITE, 255))

    img.save(out_path, "PNG")


def create_sebi_badge(out_path: Path, reg_font: str) -> None:
    w, h = 580, 60
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [(0, 0), (w - 1, h - 1)],
        radius=30,
        fill=(*CHARCOAL, 224),
        outline=(*GOLD, 210),
        width=2,
    )
    text = "SEBI Registered Investment Advisor"
    font = fit_font(draw, text, reg_font, 24, w - 40)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((w - tw) / 2, (h - th) / 2 - 4), text, font=font, fill=(*OFF_WHITE, 255))
    img.save(out_path, "PNG")


def create_handle_badge(out_path: Path, reg_font: str) -> None:
    w, h = 360, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(reg_font, 28)
    text = "@financewithmozno"
    draw.text((2, 6), text, font=font, fill=(0, 0, 0, 140))
    draw.text((0, 4), text, font=font, fill=(*OFF_WHITE, 175))
    img.save(out_path, "PNG")


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], []
    for word in words:
        trial = " ".join(cur + [word])
        bbox = draw.textbbox((0, 0), trial, font=font)
        if (bbox[2] - bbox[0]) <= max_width or not cur:
            cur.append(word)
        else:
            lines.append(" ".join(cur))
            cur = [word]
    if cur:
        lines.append(" ".join(cur))
    return lines


def create_end_card(out_path: Path, bold_font: str, reg_font: str) -> None:
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (*CHARCOAL, 255))
    draw = ImageDraw.Draw(img)

    # Subtle outer frame
    draw.rounded_rectangle([(36, 36), (w - 37, h - 37)], radius=32, outline=(*GOLD, 90), width=2)

    # Logo centered
    if LOGO_PATH.exists():
        logo = Image.open(LOGO_PATH).convert("RGBA")
        logo = logo.resize((220, 220), Image.Resampling.LANCZOS)
        img.alpha_composite(logo, ((w - 220) // 2, 340))

    # Brand title
    f_title = ImageFont.truetype(bold_font, 72)
    title = "Mozno Wealth"
    tb = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((w - (tb[2] - tb[0])) / 2, 600), title, font=f_title, fill=(*GOLD, 255))

    # Handle
    f_handle = ImageFont.truetype(reg_font, 36)
    handle = "Follow @financewithmozno"
    hb = draw.textbbox((0, 0), handle, font=f_handle)
    draw.text(((w - (hb[2] - hb[0])) / 2, 700), handle, font=f_handle, fill=(*OFF_WHITE, 255))

    # Jade CTA pill
    pill_w, pill_h = 780, 96
    pill_x, pill_y = (w - pill_w) // 2, 850
    draw.rounded_rectangle([(pill_x, pill_y), (pill_x + pill_w, pill_y + pill_h)], radius=48, fill=(*JADE, 255))
    f_cta = ImageFont.truetype(bold_font, 34)
    cta = "Send to someone near retirement"
    cb = draw.textbbox((0, 0), cta, font=f_cta)
    draw.text(((w - (cb[2] - cb[0])) / 2, pill_y + (pill_h - (cb[3] - cb[1])) / 2 - 4), cta, font=f_cta, fill=(255, 255, 255, 255))

    # Disclaimer footer (24px)
    disclaimer = (
        "Educational purposes only; not personalized financial or tax advice. "
        "EPFO 19 Nov 2026 board approvals await Govt notification & tax amendments. "
        "8.2%–8.25% examples are illustrative. Mozno Wealth is a SEBI-registered investment advisory."
    )
    f_disc = ImageFont.truetype(reg_font, 24)
    lines = wrap_text(draw, disclaimer, f_disc, 920)
    y_cursor = 1600
    for line in lines:
        lb = draw.textbbox((0, 0), line, font=f_disc)
        draw.text(((w - (lb[2] - lb[0])) / 2, y_cursor), line, font=f_disc, fill=(*MUTED_WHITE, 230))
        y_cursor += 34

    img.convert("RGB").save(out_path, "PNG")


def to_ass_time(sec: float) -> str:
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


def highlight_sub_words(text: str) -> str:
    keywords = {
        "provident", "fund", "pf", "25%", "10%", "₹10l", "₹7.5l", "₹9l",
        "12", "2", "months", "swp", "₹40l", "8.25%", "₹3.3l", "₹27,500",
        "principal", "pending", "emergency", "₹1l", "₹3.27l", "15", "4",
        "retirement", "cfo", "mozno", "govt", "notification", "tada!"
    }
    out = []
    for w in text.split():
        cleaned = w.lower().strip(",.!?;:()\"'—-")
        if cleaned in keywords:
            out.append(f"{{\\c&H0007C1FF&}}{w}{{\\c}}")
        else:
            out.append(w)
    return " ".join(out)


def generate_ass(out_path: Path) -> None:
    subtitles = [
        # Segment A (offset -7.00s)
        (0.11, 2.13, "Provident Fund mein 3 naye changes"),
        (2.43, 3.20, "chaliye samajhte hain."),
        (3.52, 4.85, "Welcome to Finance with Mozno,"),
        (5.03, 6.88, "main hoon Harshal Jain, aapka personal CFO."),
        (7.31, 8.05, "Number 1:"),
        (8.09, 10.10, "Minimum PF balance 25% se"),
        (10.10, 11.95, "ghatkar 10% kar diya gaya hai."),
        (12.29, 15.05, "Eligible balance agar ₹10L ka hai,"),
        (15.38, 17.86, "pehle ₹7.5L withdraw kar sakte the,"),
        (18.06, 19.92, "ab ₹9L tak withdraw paoge."),
        (20.25, 21.05, "Number 2:"),
        (21.12, 23.47, "Job loss par final PF settlement"),
        (23.70, 24.75, "ab 12 months nahi,"),
        (25.08, 27.65, "sirf 2 months waiting period hoga."),
        # Segment B (offset +26.03s)
        (27.91, 30.80, "Number 3, sabse bada change"),
        (30.80, 33.11, "retirees ke liye: naya SWP!"),
        (33.50, 37.08, "Retirement par poora paisa ek saath"),
        (37.33, 39.50, "nikalne ke bajay monthly, quarterly"),
        (39.50, 40.30, "ya half-yearly instalments lo."),
        (40.30, 42.20, "For example, PF corpus ₹40L hai."),
        (42.49, 44.22, "8.25% ke hisaab se"),
        (44.53, 46.46, "saal ka interest lagbhag ₹3.3L."),
        (46.70, 49.33, "Matlab lagbhag ₹27,500 monthly."),
        (49.69, 52.43, "Withdrawal sirf interest tak rakho,"),
        (52.43, 54.94, "toh poora ₹40L corpus safe hoga,"),
        (55.21, 57.83, "carry forward aur interest milta rahega."),
        # Segment C (offset -10.40s)
        (58.10, 60.30, "Board mein saare changes approve hain,"),
        (60.30, 62.45, "par Govt Notification pending hai."),
        (62.70, 64.35, "Toh aaj hi claim mat daal dena!"),
        (64.92, 65.70, "Pro tip:"),
        (65.82, 69.57, "Don't consider PF an emergency fund."),
        (69.80, 72.10, "Aaj ₹1L PF nikalte ho toh"),
        (72.10, 74.40, "15 saal mein ₹3.27L kam hoga."),
        (74.85, 77.95, "Description mein aur 4 changes hain."),
        (78.41, 80.10, "Send to someone near retirement."),
        (80.10, 81.35, "See you in the next one! Tada!"),
    ]

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Segoe UI,44,&H00E8F0F5,&H00000000,&HB80D0D0D,&HB80D0D0D,-1,0,0,0,100,100,0,0,3,14,0,2,70,70,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for s, e, txt in subtitles:
        lines.append(f"Dialogue: 0,{to_ass_time(s)},{to_ass_time(e)},Default,,0,0,0,,{highlight_sub_words(txt)}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_ffmpeg(args: list[str], label: str) -> None:
    print(f"[FFMPEG] {label}...")
    res = subprocess.run(["ffmpeg", "-y"] + args, cwd=str(WORK_DIR), capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr[-2500:])
        raise RuntimeError(f"FFmpeg failed during: {label}")


def main() -> None:
    for req in [RAW_WHOLE, RAW_POINT3, LOGO_PATH, WHOOSH_PATH]:
        if not req.exists():
            raise FileNotFoundError(f"Missing required file: {req}")

    bold_font, reg_font = get_fonts()
    print(f"[INFO] Using fonts: {bold_font} / {reg_font}")

    # 1. Generate 8 Top Cards + SEBI Badge + End Card
    cards_spec = [
        ("card_1.png", "EPFO BOARD MEET • 19 NOV", "PF KE 3 BADE CHANGES", "Chaliye Samajhte Hain", GOLD),
        ("card_2.png", "01 • PARTIAL WITHDRAWAL", "₹10L Balance → ₹9L Max", "Min Balance Cut: 25% → 10% (Was ₹7.5L)", GOLD),
        ("card_3.png", "02 • JOB LOSS EXIT", "12 Months → 2 Months", "Final PF Settlement Waiting Period", GOLD),
        ("card_4.png", "03 • NEW RETIREE SWP", "Systematic Withdrawal Plan", "Monthly • Quarterly • Half-Yearly Payouts", JADE),
        ("card_5.png", "SWP MATH (ILLUSTRATIVE)", "~₹27,500/mo • ₹40L Safe", "₹40L @ 8.25% = ₹3.3L/yr Interest", JADE),
        ("card_6.png", "IMPORTANT STATUS CHECK", "Govt Notification Pending", "Board Approved Only — Don't File Claims Yet", AMBER),
        ("card_7.png", "PERSONAL CFO PRO TIP", "₹1L Today = ₹3.27L Lost", "Over 15 Yrs (~8.2%) • Not an Emergency Fund", GOLD),
        ("card_8.png", "4 MORE CHANGES IN CAPTION", "Share With Near-Retirees", "Follow @financewithmozno", JADE),
    ]
    for fname, lbl, head, sub, col in cards_spec:
        create_top_card(WORK_DIR / fname, lbl, head, sub, col, bold_font, reg_font)

    create_sebi_badge(WORK_DIR / "sebi_badge.png", reg_font)
    create_handle_badge(WORK_DIR / "handle_badge.png", reg_font)
    create_end_card(WORK_DIR / "end_card_1080x1920.png", bold_font, reg_font)
    generate_ass(WORK_DIR / "epfo_subtitles.ass")
    print("[OK] Generated all PNG overlays, end card, and ASS subtitles.")

    # 2. Cut & Normalize 12 Beats + End Card Clip (reuse temp_concat.mp4 if already built)
    temp_concat = WORK_DIR / "temp_concat.mp4"
    if not temp_concat.exists():
        beats = [
            # (src_file, start, end, zoom_mode)
            (RAW_WHOLE, 7.00, 10.35, "1.10"),
            (RAW_WHOLE, 10.35, 14.15, "1.00"),
            (RAW_WHOLE, 14.15, 22.20, "1.08"),
            (RAW_WHOLE, 22.20, 27.10, "1.00"),
            (RAW_WHOLE, 27.10, 34.78, "1.10"),
            (RAW_POINT3, 1.75, 9.05, "1.00"),
            (RAW_POINT3, 9.05, 13.65, "1.08"),
            (RAW_POINT3, 13.65, 20.55, "1.00"),
            (RAW_POINT3, 20.55, 31.95, "1.10"),
            (RAW_WHOLE, 68.38, 75.00, "1.00"),
            (RAW_WHOLE, 75.00, 85.00, "1.10"),
            (RAW_WHOLE, 85.00, 91.95, "1.00"),
        ]

        zoom_filters = {
            "1.00": "fps=30,scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=1.06:brightness=0.01",
            "1.08": "fps=30,scale=1166:2074:flags=lanczos,crop=1080:1920:43:65,setsar=1,eq=contrast=1.05:saturation=1.06:brightness=0.01",
            "1.10": "fps=30,scale=1188:2112:flags=lanczos,crop=1080:1920:54:80,setsar=1,eq=contrast=1.05:saturation=1.06:brightness=0.01",
        }

        beat_files = []
        for idx, (src, start, end, z) in enumerate(beats, start=1):
            out_beat = WORK_DIR / f"beat_{idx:02d}.mp4"
            beat_files.append(out_beat)
            dur = end - start
            pre_seek = max(0.0, start - 2.0)
            fine_seek = start - pre_seek
            run_ffmpeg(
                [
                    "-ss", f"{pre_seek:.3f}",
                    "-i", str(src),
                    "-ss", f"{fine_seek:.3f}",
                    "-t", f"{dur:.3f}",
                    "-vf", zoom_filters[z],
                    "-af", "aresample=44100:async=1,aformat=sample_fmts=fltp:channel_layouts=stereo",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k",
                    out_beat.name,
                ],
                f"Beat {idx:02d} ({src.name} {start:.2f}s->{end:.2f}s @ {z}x)",
            )

        # Create 3.0s end card video clip with silent stereo audio
        endcard_clip = WORK_DIR / "beat_endcard.mp4"
        beat_files.append(endcard_clip)
        run_ffmpeg(
            [
                "-loop", "1", "-t", "3.000", "-i", "end_card_1080x1920.png",
                "-f", "lavfi", "-t", "3.000", "-i", "anullsrc=r=44100:cl=stereo",
                "-vf", "fps=30,scale=1080:1920,setsar=1",
                "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k",
                "-shortest", endcard_clip.name,
            ],
            "End card clip (3.0s)",
        )

        # 3. Concatenate all 13 uniform clips using concat filter
        concat_inputs = []
        stream_refs = []
        for i, bf in enumerate(beat_files):
            concat_inputs.extend(["-i", bf.name])
            stream_refs.append(f"[{i}:v][{i}:a]")
        concat_filter = "".join(stream_refs) + f"concat=n={len(beat_files)}:v=1:a=1[cv][ca]"
        run_ffmpeg(
            concat_inputs + [
                "-filter_complex", concat_filter,
                "-map", "[cv]", "-map", "[ca]",
                "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k",
                temp_concat.name,
            ],
            "Concatenate 12 beats + end card",
        )
    else:
        print(f"[INFO] Reusing existing {temp_concat.name}")

    probe_dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(temp_concat)],
        text=True,
    ).strip()
    total_dur = float(probe_dur)
    spoken_end = max(81.0, total_dur - 3.0)
    print(f"[INFO] temp_concat duration: {total_dur:.3f}s (spoken ends at {spoken_end:.3f}s)")

    # 4. Final Composite: Overlays + Watermark + Handle + ASS Subtitles + Normalized Speech + Whoosh SFX
    # Input order:
    # [0] temp_concat.mp4
    # [1..8] card_1.png .. card_8.png
    # [9] sebi_badge.png
    # [10] handle_badge.png
    # [11] logo.png
    # [12] whoosh.mp3
    card_intervals = [
        (0.00, 3.35),        # card 1: Hook
        (7.20, 20.10),       # card 2: Point 1
        (20.10, 27.78),      # card 3: Point 2
        (27.78, 39.85),      # card 4: Point 3 SWP
        (39.85, 57.98),      # card 5: Point 3 Math
        (57.98, 64.60),      # card 6: Notification pending
        (64.60, 74.60),      # card 7: Pro Tip
        (74.60, spoken_end), # card 8: Caption + CTA
    ]

    vf_parts = []
    cur_v = "[0:v]"
    for idx, (s, e) in enumerate(card_intervals, start=1):
        nxt_v = f"[vc{idx}]"
        vf_parts.append(f"{cur_v}[{idx}:v]overlay=50:90:enable='between(t,{s:.2f},{e:.2f})'{nxt_v}")
        cur_v = nxt_v

    # SEBI badge during intro (3.40s - 6.95s)
    vf_parts.append(f"{cur_v}[9:v]overlay=(W-w)/2:1750:enable='between(t,3.40,6.95)'[v_sebi]")
    # Bottom-left handle PNG
    vf_parts.append(f"[v_sebi][10:v]overlay=40:1825:enable='lt(t,{spoken_end:.2f})'[v_handle]")
    # Top-right Mozno Shield watermark (15% opacity)
    vf_parts.append("[11:v]scale=100:100,format=rgba,colorchannelmixer=aa=0.15[wm]")
    vf_parts.append(f"[v_handle][wm]overlay=W-w-50:55:enable='lt(t,{spoken_end:.2f})'[v_wm]")
    # ASS subtitles
    vf_parts.append("[v_wm]subtitles=epfo_subtitles.ass[outv]")

    # Audio: normalize speech ONCE, mix with subtle attenuated whooshes (normalize=0!)
    af_parts = [
        "[0:a]highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100[speech]"
    ]
    whoosh_times_ms = [7150, 20100, 27780, 57980, 64600, int(round(spoken_end * 1000))]
    mix_labels = ["[speech]"]
    for idx, ms in enumerate(whoosh_times_ms, start=1):
        af_parts.append(f"[12:a]aresample=44100,volume=0.18,adelay={ms}|{ms}[w{idx}]")
        mix_labels.append(f"[w{idx}]")
    af_parts.append("".join(mix_labels) + f"amix=inputs={len(mix_labels)}:duration=first:normalize=0[outa]")

    full_complex = ";".join(vf_parts + af_parts)

    comp_inputs = ["-i", temp_concat.name]
    for idx in range(1, 9):
        comp_inputs.extend(["-i", f"card_{idx}.png"])
    comp_inputs.extend(["-i", "sebi_badge.png", "-i", "handle_badge.png", "-i", str(LOGO_PATH), "-i", str(WHOOSH_PATH)])

    run_ffmpeg(
        comp_inputs + [
            "-filter_complex", full_complex,
            "-map", "[outv]", "-map", "[outa]",
            "-t", f"{total_dur:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "192k",
            str(OUTPUT_VIDEO),
        ],
        "Final composite render",
    )

    print(f"[DONE] Final video saved at: {OUTPUT_VIDEO}")
    print(f"[INFO] Size: {OUTPUT_VIDEO.stat().st_size / (1024*1024):.2f} MB")


if __name__ == "__main__":
    main()
