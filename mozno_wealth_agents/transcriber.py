import os
import sys
import json
import requests
import base64

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

class VideoTranscriber:
    """
    Leverages Gemini's multimodal capability to transcribe Harshal's recorded raw_video.mp4,
    and calls OpenRouter's Kimi 2.6 Free model to format and parse the final frame-accurate Hinglish captions timeline.
    """
    def __init__(self, secrets=None):
        self.secrets = secrets or self._load_secrets()
        self.api_key = self.secrets.get("GEMINI_API_KEY")
        self.has_key = self.api_key and self.api_key != "your_gemini_api_key_here"
        self.openrouter_key = self.secrets.get("OPENROUTER_API_KEY")
        from quota_manager import QuotaManager
        self.quota = QuotaManager()

    def _load_secrets(self):
        config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        secrets_file = os.path.join(config_dir, 'secrets.json')
        secrets = {}
        if os.path.exists(secrets_file):
            try:
                with open(secrets_file, 'r', encoding='utf-8') as f:
                    secrets = json.load(f)
            except Exception:
                pass
        
        for key in ["GEMINI_API_KEY", "TAVILY_API_KEY", "APIFY_API_KEY", "OPENROUTER_API_KEY", "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID", "HEYGEN_API_KEY"]:
            val = os.getenv(key)
            if val and val != f"your_{key.lower()}_here":
                secrets[key] = val
        return secrets

    def query_aligned_timeline(self, script_text, gemini_raw_transcript):
        """Clean and align timestamps into a JSON captions list using Gemini (first) or OpenRouter (fallback)."""
        system_prompt = (
            "You are an elite video editor and speech transcription alignment model. "
            "You align rough transcripts and timestamps with original video script text, "
            "producing clean, accurate Hinglish subtitles."
        )
        
        user_prompt = f"""
        You are given:
        1. An original script draft:
        {script_text}
        
        2. A rough transcription with timestamp hints extracted from the video:
        {gemini_raw_transcript}
        
        Your task:
        - Clean up the transcription and align it with the original script sentences.
        - Ensure romanized Hindi spellings are authentic (e.g. main, hoon, aapka, tax, circular, badh, dhokha).
        - Format the aligned text with precise start and end timestamps.
        
        Return STRICTLY a valid JSON list of dictionaries. Each dictionary must have 'start' (float), 'end' (float), and 'text' (string) fields:
        [
          {{"start": 0.0, "end": 3.2, "text": "Aapka tax circular ab badh gaya hai."}},
          {{"start": 3.2, "end": 6.8, "text": "Isme koi dhokha nahi hai."}}
        ]
        """

        # 1. Try native Gemini API first (highly preferred, structured JSON response)
        if self.has_key:
            try:
                print("? Querying Gemini for transcription alignment...")
                from google import genai
                client = genai.Client(api_key=self.api_key)
                
                # Use gemini-3.1-flash-lite as it is fast and supports structured JSON response
                response = client.models.generate_content(
                    model='gemini-3.1-flash-lite',
                    contents=user_prompt,
                    config={
                        'system_instruction': system_prompt,
                        'response_mime_type': 'application/json'
                    }
                )
                try:
                    usage = response.usage_metadata
                    self.quota.log_gemini_usage(
                        usage.prompt_token_count or 0,
                        usage.candidates_token_count or 0,
                        usage.cached_content_token_count or 0
                    )
                except Exception as usage_err:
                    print(f"[WARNING] Failed to log transcription alignment usage: {usage_err}")
                if response.text:
                    content = response.text.strip()
                    return json.loads(content)
            except Exception as e:
                print(f"?? Gemini alignment failed: {e}. Falling back to OpenRouter...")

        # 2. OpenRouter fallback
        if self.openrouter_key:
            headers = {
                "Authorization": f"Bearer {self.openrouter_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://antigravity-agent.internal",
                "X-Title": "Antigravity Social Media Manager"
            }
            # Use a robust free model on OpenRouter as moonshotai/kimi-k2.6:free is deprecated
            payload = {
                "model": "meta-llama/llama-3-8b-instruct:free",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.3
            }
            try:
                print("? Querying OpenRouter (Llama 3) for transcription alignment...")
                r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
                if r.status_code == 200:
                    data = r.json()
                    content = data["choices"][0]["message"]["content"].strip()
                    if content.startswith("```json"):
                        content = content.split("```json")[1].split("```")[0].strip()
                    elif content.startswith("```"):
                        content = content.split("```")[1].split("```")[0].strip()
                    return json.loads(content)
                else:
                    print(f"?? OpenRouter alignment failed with code {r.status_code}: {r.text}")
            except Exception as e:
                print(f"?? OpenRouter alignment error: {e}")

        return None

    def transcribe_video(self, video_path, script_text, output_json_path):
        """Transcribes the raw video using Gemini & Kimi 2.6, saving a synced captions JSON file."""
        if not os.path.exists(video_path):
            print("?? Raw video not found. Generating default sentence-based pacing timeline...")
            self._generate_fallback_timeline(script_text, output_json_path)
            return

        if not self.has_key:
            print("?? Gemini API key absent. Generating default sentence-based pacing timeline...")
            self._generate_fallback_timeline(script_text, output_json_path)
            return

        print("?? Uploading raw video to Gemini Multimodal API to extract rough audio transcription...")
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            
            print("   Uploading file to Gemini File Service...")
            video_file = client.files.upload(file=video_path)
            
            import time
            print("   Waiting for file to be processed on Gemini servers...", end="", flush=True)
            while True:
                video_file = client.files.get(name=video_file.name)
                if video_file.state.name == "ACTIVE":
                    print("\n   File is ACTIVE and ready.")
                    break
                elif video_file.state.name == "FAILED":
                    raise RuntimeError("File processing failed on Gemini servers.")
                print(".", end="", flush=True)
                time.sleep(5)
            
            prompt = """
            Listen to this spoken video. Transcribe the spoken text, and output it in a rough sentence-by-sentence format.
            For each sentence, include a timestamp hint in the format [start_seconds -> end_seconds].
            Do not worry about perfect formatting, just output the spoken words and rough timings.
            """
            
            print("   Extracting rough audio transcription from Gemini...")
            import time
            gemini_raw_transcript = None
             for model_name in ['gemini-3.1-flash-lite']:
                success = False
                backoff = 2
                for attempt in range(3):
                    try:
                        response = client.models.generate_content(
                            model=model_name,
                            contents=[video_file, prompt]
                        )
                        try:
                            usage = response.usage_metadata
                            self.quota.log_gemini_usage(
                                usage.prompt_token_count or 0,
                                usage.candidates_token_count or 0,
                                usage.cached_content_token_count or 0
                            )
                        except Exception as usage_err:
                            print(f"[WARNING] Failed to log video transcription usage: {usage_err}")
                        gemini_raw_transcript = response.text.strip()
                        success = True
                        break
                    except Exception as gen_err:
                        print(f"?? Gemini {model_name} transcription attempt {attempt+1} failed: {gen_err}")
                        if attempt < 2:
                            time.sleep(backoff)
                            backoff *= 2
                        else:
                            break
                if success:
                    break
                else:
                    print(f"?? Gemini {model_name} failed completely.")
            
            if not gemini_raw_transcript:
                raise RuntimeError("Gemini 3.1 Flash Lite failed to transcribe.")
            
            print(f"? Gemini rough transcript extracted: {len(gemini_raw_transcript)} chars.")
            
            # Clean up the file from Google's servers
            try:
                client.files.delete(name=video_file.name)
            except Exception:
                pass
            
            # Query Gemini or OpenRouter to perform the final alignment & timestamp parsing
            json_data = self.query_aligned_timeline(script_text, gemini_raw_transcript)
            
            if json_data:
                with open(output_json_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2)
                print(f"? Success! Transcribed & aligned captions saved via Kimi 2.6 at: {output_json_path}")
                return
            else:
                print("?? Kimi 2.6 alignment returned empty/invalid response. Running fallback parser...")
                self._generate_fallback_timeline(script_text, output_json_path)
                
        except Exception as e:
            print(f"?? Multimodal transcription failed: {e}. Generating fallback sentence pacing...")
            self._generate_fallback_timeline(script_text, output_json_path)

    def _generate_fallback_timeline(self, script_text, output_json_path):
        """Generates a default sentence-pacing timeline in case of offline/fallbacks using Kimi if available."""
        if self.openrouter_key:
            try:
                print("? Querying Gemini or OpenRouter for fallback pacing timeline...")
                json_data = self.query_aligned_timeline(script_text, "NO VIDEO FILE PROVIDED (FALLBACK MODE)")
                if json_data:
                    with open(output_json_path, 'w', encoding='utf-8') as f:
                        json.dump(json_data, f, indent=2)
                    print(f"? Fallback timeline saved successfully using Kimi at: {output_json_path}")
                    return
            except Exception as e:
                print(f"?? Kimi fallback pacing failed: {e}")
                
        # Pure local fallback
        sentences = script_text.replace("\n", " ").split(". ")
        timeline = []
        
        start_sec = 0.0
        for sentence in sentences:
            if not sentence.strip():
                continue
            duration = 4.0 # Default pacing framework
            timeline.append({
                "start": round(start_sec, 2),
                "end": round(start_sec + duration, 2),
                "text": sentence.strip()
            })
            start_sec += duration
            
        with open(output_json_path, 'w', encoding='utf-8') as f:
            json.dump(timeline, f, indent=2)
        print(f"? Local fallback timeline saved successfully at: {output_json_path}")

if __name__ == "__main__":
    vt = VideoTranscriber()
    vt.transcribe_video("mock.mp4", "Welcome to Finance. Main hoon Harshal.", "test_captions.json")
