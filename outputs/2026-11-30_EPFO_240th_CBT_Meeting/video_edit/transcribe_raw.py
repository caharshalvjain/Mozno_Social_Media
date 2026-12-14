import json
import os
import sys
from pathlib import Path
from google import genai
from google.genai import types

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


def load_api_key(env_path: Path) -> str:
    if os.getenv("GEMINI_API_KEY"):
        return os.getenv("GEMINI_API_KEY").strip()
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "GEMINI_API_KEY":
                return v.strip().strip('"').strip("'")
    raise RuntimeError("GEMINI_API_KEY not found in environment or .env")


PROMPT = """Transcribe this audio track verbatim from start to finish with exact timestamps to 0.1s precision.

CRITICAL INSTRUCTIONS:
1. Do NOT skip, clean up, or omit any retakes, false starts, stumbles, filler sounds, repetitions, or pauses. Every spoken phrase must be captured.
2. The speaker is speaking in Hinglish (Hindi written in Roman script mixed with English financial terms like Provident Fund, PF, SWP, Government Notification, etc.). Keep Hinglish natural in Roman script.
3. Return STRICTLY a valid JSON array of objects, with no markdown code fences or extra text. Each object must have exactly:
   - "start": float (seconds, e.g., 0.0)
   - "end": float (seconds, e.g., 3.4)
   - "text": string (verbatim spoken words in that segment)
   - "notes": string (brief editorial tag such as "good take", "stumble", "false start", "retake", "pause", "background noise", "breath")
4. Break segments cleanly at natural clause boundaries, retakes, or pauses so we can cut accurately by timestamp.
"""


def transcribe_file(client: genai.Client, mp3_path: Path, models: list[str]) -> tuple[str, list[dict]]:
    audio_bytes = mp3_path.read_bytes()
    last_err = None
    for model_name in models:
        try:
            print(f"[INFO] Transcribing {mp3_path.name} ({len(audio_bytes)/1024:.1f} KB) with {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/mp3"),
                    PROMPT,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
            raw = (response.text or "").strip()
            if not raw:
                raise RuntimeError(f"Empty response from {model_name}")
            segments = json.loads(raw)
            if not isinstance(segments, list):
                raise RuntimeError(f"Expected JSON list from {model_name}, got {type(segments)}")
            print(f"[OK] {mp3_path.name}: {len(segments)} segments via {model_name}")
            return model_name, segments
        except Exception as exc:
            print(f"[WARN] {model_name} failed for {mp3_path.name}: {exc}")
            last_err = exc
    raise RuntimeError(f"All models failed for {mp3_path.name}: {last_err}")


def main() -> None:
    base_dir = Path(r"d:\Antigravity Agent\Social Media Manager V2\outputs\2026-11-30_EPFO_240th_CBT_Meeting\video_edit")
    env_path = Path(r"d:\Antigravity Agent\Social Media Manager V2\.env")

    api_key = load_api_key(env_path)
    client = genai.Client(api_key=api_key)
    models = ["gemini-2.5-flash", "gemini-3.1-flash-lite", "gemini-2.5-pro"]

    files = [
        ("raw_whole_video.mp4", base_dir / "whole_audio.mp3"),
        ("raw_point_no_3.mp4", base_dir / "point3_audio.mp3"),
    ]

    results = {}
    md_lines = ["# Verbatim Audio Transcripts", ""]

    for label, mp3_path in files:
        if not mp3_path.exists():
            raise FileNotFoundError(f"Missing audio file: {mp3_path}")
        model_used, segments = transcribe_file(client, mp3_path, models)
        results[label] = {
            "audio_file": str(mp3_path),
            "model_used": model_used,
            "segments": segments,
        }
        md_lines.append(f"## {label} (model: {model_used})")
        md_lines.append("")
        md_lines.append("| Start | End | Spoken Text | Notes |")
        md_lines.append("| :---: | :---: | :--- | :--- |")
        for seg in segments:
            start = f"{float(seg.get('start', 0)):.1f}s"
            end = f"{float(seg.get('end', 0)):.1f}s"
            text = str(seg.get("text", "")).replace("|", "\\|").replace("\n", " ")
            notes = str(seg.get("notes", "")).replace("|", "\\|").replace("\n", " ")
            md_lines.append(f"| {start} | {end} | {text} | {notes} |")
        md_lines.append("")

    (base_dir / "transcripts.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    (base_dir / "transcripts_readable.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"[DONE] Saved transcripts.json and transcripts_readable.md in {base_dir}")


if __name__ == "__main__":
    main()
