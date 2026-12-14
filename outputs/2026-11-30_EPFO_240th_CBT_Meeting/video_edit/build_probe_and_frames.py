import json
import subprocess
from pathlib import Path

d = Path(r"d:\Antigravity Agent\Social Media Manager V2\outputs\2026-11-30_EPFO_240th_CBT_Meeting\video_edit")
report = []

for name, ff_name, sil_name, vid_name, prefix in [
    ("raw_whole_video.mp4", "ffprobe_whole.json", "silence_whole.txt", "raw_whole_video.mp4", "whole"),
    ("raw_point_no_3.mp4", "ffprobe_point3.json", "silence_point3.txt", "raw_point_no_3.mp4", "point3"),
]:
    ff = json.loads((d / ff_name).read_text(encoding="utf-8-sig"))
    fmt = ff.get("format", {})
    streams = ff.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), {})
    dur = float(fmt.get("duration") or v.get("duration") or 0)
    rot = None
    for sd in v.get("side_data_list", []):
        if "rotation" in sd:
            rot = sd["rotation"]

    report.append(f"=== {name} ===")
    report.append(f"Size: {int(fmt.get('size', 0)):,} bytes | Duration: {dur:.3f}s")
    report.append(
        f"Video: {v.get('codec_name')} | {v.get('width')}x{v.get('height')} | "
        f"r_frame_rate={v.get('r_frame_rate')} | avg_frame_rate={v.get('avg_frame_rate')} | "
        f"pix_fmt={v.get('pix_fmt')} | rotation={rot}"
    )
    report.append(
        f"Audio: {a.get('codec_name')} | {a.get('sample_rate')} Hz | "
        f"channels={a.get('channels')} ({a.get('channel_layout')}) | bit_rate={a.get('bit_rate')}"
    )

    raw_bytes = (d / sil_name).read_bytes()
    sil_txt = raw_bytes.decode("utf-16" if raw_bytes.startswith(b"\xff\xfe") else "utf-8", errors="replace")
    vol_lines = [line.strip() for line in sil_txt.splitlines() if "volumedetect" in line and ("mean_volume" in line or "max_volume" in line)]
    sil_lines = [line.strip() for line in sil_txt.splitlines() if "silencedetect" in line]

    report.append("Loudness:")
    report.extend("  " + line for line in vol_lines)
    report.append(f"Silence intervals ({len(sil_lines)} log lines):")
    report.extend("  " + line for line in sil_lines)
    report.append("")

    for idx, frac in enumerate([0.1, 0.35, 0.65, 0.9], start=1):
        ts = dur * frac
        out_jpg = d / f"{prefix}_frame_{idx}.jpg"
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(d / vid_name),
                "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", str(out_jpg),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        print(f"Saved {out_jpg.name} at {ts:.2f}s")

(d / "probe_report.txt").write_text("\n".join(report), encoding="utf-8")
print("Saved probe_report.txt")
