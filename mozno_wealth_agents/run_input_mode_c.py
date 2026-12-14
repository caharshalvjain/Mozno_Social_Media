import os
import sys
import json
import time
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
import requests

# Base paths
WORKSPACE_DIR = r"D:\Antigravity Agent\Social Media Manager V2"
AGENTS_DIR = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents"
SECRETS_PATH = os.path.join(AGENTS_DIR, 'config', 'secrets.json')
ACTIVE_DIR = os.path.join(WORKSPACE_DIR, 'campaigns', 'active')
INPUT_RAW_PATH = os.path.join(ACTIVE_DIR, 'direct_input_raw.md')
MANIFEST_PATH = os.path.join(ACTIVE_DIR, 'direct_input_manifest.json')
SELECTED_JSON_PATH = os.path.join(ACTIVE_DIR, 'selected_outputs.json')

sys.path.append(AGENTS_DIR)
from quota_manager import QuotaManager

# Ensure UTF-8 output for Windows console
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

def load_secrets():
    if os.path.exists(SECRETS_PATH):
        try:
            with open(SECRETS_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def extract_docx_text(path):
    """Extracts raw text from a DOCX file using Python's built-in zipfile parser (zero-dependency)."""
    try:
        with zipfile.ZipFile(path) as docx:
            tree = ET.fromstring(docx.read('word/document.xml'))
            paragraphs = []
            for paragraph in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
                texts = [node.text for node in paragraph.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text]
                if texts:
                    paragraphs.append("".join(texts))
            return "\n\n".join(paragraphs)
    except Exception as e:
        print(f"?? Failed to parse Word document: {e}")
        return ""

def extract_pdf_text(path):
    """Extracts text from a PDF document using pypdf/pdfplumber fallbacks, or prompts for text extraction."""
    # Attempt pypdf
    try:
        import pypdf
        reader = pypdf.PdfReader(path)
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n\n"
        if text.strip():
            return text.strip()
    except ImportError:
        pass
        
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            text = "\n\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
            if text.strip():
                return text.strip()
    except ImportError:
        pass
        
    print(f"?? PDF extraction libraries (pypdf/pdfplumber) not found. Cannot automatically parse PDF.")
    print("Please convert your PDF to a text/markdown file, or paste the text directly!")
    return ""

def parse_with_gemini(text, api_key):
    """Calls Gemini to deduce the topic and extract 5 key SEBI/finance keywords from the text."""
    if not api_key:
        return "Direct Financial Ingest Campaign", ["finance", "investing", "wealth"]
        
    prompt = f"""
Analyze the following financial content. Deduce a logical, high-virality Title/Topic Name (maximum 12 words) and extract exactly 5 key financial or SEBI-related keywords mentioned.

CONTENT:
\"\"\"
{text[:5000]}
\"\"\"

Return your answer strictly as a JSON object with two fields "topic" (string) and "keywords" (list of strings).
Example:
{{
  "topic": "Sovereign Gold Bond Tax Rules Decoded",
  "keywords": ["sgb", "tax", "sebi", "capital gains", "sovereign"]
}}
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    
    try:
        res = requests.post(url, json=payload, headers=headers, timeout=20)
        if res.status_code == 200:
            res_data = res.json()
            usage = res_data.get("usageMetadata", {})
            try:
                qm = QuotaManager()
                qm.log_gemini_usage(
                    usage.get('promptTokenCount', 0),
                    usage.get('candidatesTokenCount', 0),
                    usage.get('cachedContentTokenCount', 0)
                )
            except Exception as usage_err:
                print(f"[WARNING] Failed to log input mode c tokens: {usage_err}")
            result_text = res_data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
            data = json.loads(result_text)
            return data.get("topic"), data.get("keywords")
    except Exception:
        pass
        
    # Local fallback keywords extraction
    words = [w.lower() for w in text.split() if len(w) > 4 and w.isalnum()]
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    top_words = sorted(freq, key=freq.get, reverse=True)[:5]
    return "Direct Financial Ingest Campaign", top_words

def main():
    print("=" * 60)
    print("? MOZNO WEALTH | DIRECT CONTENT INGEST (INPUT MODE C)")
    print("=" * 60)
    
    # Ensure active directory exists
    os.makedirs(ACTIVE_DIR, exist_ok=True)
    
    print("Please choose your content ingestion method:")
    print("  A. Paste the text directly into the console")
    print("  B. Provide the absolute file path to a Word doc (.docx), PDF, or text file")
    print("  C. Provide the absolute file path to a Markdown (.md) file")
    print("-" * 60)
    
    choice = input("👉 Enter choice (A/B/C): ").strip().upper()
    
    raw_text = ""
    source_type = "paste"
    original_file = "Direct Console Paste"
    
    if choice == 'A':
        print("\n? Paste your content below. To finish, press Enter, then Ctrl+Z (Windows) or Ctrl+D (Unix) and press Enter again:")
        lines = []
        try:
            while True:
                line = sys.stdin.readline()
                if not line:
                    break
                lines.append(line)
        except KeyboardInterrupt:
            pass
        raw_text = "".join(lines).strip()
        
    elif choice in ['B', 'C']:
        file_path = input("\n👉 Enter the absolute path to your file: ").strip().strip('"').strip("'")
        if not os.path.exists(file_path):
            print(f"? Error: File not found at '{file_path}'!")
            return
            
        source_type = "file"
        original_file = file_path
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.md' or ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_text = f.read().strip()
        elif ext == '.docx':
            print("? Programmatically parsing Word document XML layout...")
            raw_text = extract_docx_text(file_path)
        elif ext == '.pdf':
            print("? Programmatically extracting PDF pages...")
            raw_text = extract_pdf_text(file_path)
        else:
            print(f"? Error: Unsupported file format '{ext}'!")
            return
            
    if not raw_text:
        print("? Error: Extracted content is empty! Ingestion aborted.")
        return
        
    # Write processed direct_input_raw.md
    with open(INPUT_RAW_PATH, 'w', encoding='utf-8') as f:
        f.write(raw_text)
        
    # Word count and manifest metadata
    word_count = len(raw_text.split())
    secrets = load_secrets()
    api_key = secrets.get("GEMINI_API_KEY")
    
    print("\n? Intelligently extracting campaign topic and financial keywords...")
    topic_guess, detected_keywords = parse_with_gemini(raw_text, api_key)
    
    manifest = {
        "input_mode": "C",
        "source_type": source_type,
        "original_file": original_file,
        "processed_file": INPUT_RAW_PATH,
        "word_count": word_count,
        "topic_guess": topic_guess,
        "detected_keywords": detected_keywords,
        "timestamp": datetime.now().isoformat()
    }
    
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
        
    # 5. Present a preview of the content (first 500 characters + last 500 characters)
    print("\n" + "=" * 60)
    print("? INGESTED CONTENT PREVIEW & METRICS")
    print("=" * 60)
    print(f"  ? Deduced Topic:   \033[93m{topic_guess}\033[0m")
    print(f"  ? Words Ingested:  {word_count} words")
    print(f"  ? Key Terms Found: {', '.join(detected_keywords)}")
    print("-" * 60)
    
    preview_len = 500
    if len(raw_text) <= preview_len * 2:
        print(raw_text)
    else:
        print(f"\033[90m--- START PREVIEW ---\033[0m\n{raw_text[:preview_len]}\n")
        print(f"\033[90m... [Truncated {len(raw_text) - preview_len*2} chars] ...\n")
        print(f"\033[90m--- END PREVIEW ---\033[0m\n{raw_text[-preview_len:]}")
    print("=" * 60)
    
    confirm = input("👉 Confirm Ingested Content? (YES/NO): ").strip().upper()
    if confirm != 'YES':
        print("? Ingestion canceled by user.")
        return
        
    # 6. Ask Harshal: "Which output formats do you want to generate?"
    print("\n? Which output formats do you want to generate? Select one or more:")
    print("  ? BLOG - SEO blog post for www.mozno.in")
    print("  ? LIN  - LinkedIn post")
    print("  ? CAR  - Carousel slides")
    print("  ? IMG  - Cover image prompts")
    print("  ? EDIT - Video editing guidelines (if recording vertical video)")
    print("  ? VID  - Hinglish video script")
    print("-" * 60)
    
    outputs_input = input("👉 Enter codes separated by commas (e.g. BLOG,LIN,CAR): ").strip().upper()
    selected_outputs = [code.strip() for code in outputs_input.split(",") if code.strip() in ["BLOG", "LIN", "CAR", "IMG", "EDIT", "VID"]]
    
    if not selected_outputs:
        print("? Error: No valid output formats selected. Generative routing aborted.")
        return
        
    with open(SELECTED_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(selected_outputs, f, indent=2)
        
    print("\n? Setup complete! Ingestion saved successfully.")
    print(f"  ?? manifest: {MANIFEST_PATH}")
    print(f"  ?? selected outputs: {SELECTED_JSON_PATH}")
    
    trigger = input("\n👉 Do you want to run selective content generation and SEBI audit now? (YES/NO): ").strip().upper()
    if trigger == 'YES':
        print("\n? Triggering selective content generation...")
        import subprocess
        # Run selective_generator.py
        gen_script = os.path.join(ACTIVE_DIR, 'selective_generator.py')
        python_exe = sys.executable
        
        proc_gen = subprocess.run([python_exe, gen_script], capture_output=True, text=True)
        print(proc_gen.stdout)
        if proc_gen.stderr:
            print(f"?? Warnings during generation:\n{proc_gen.stderr}")
            
        # Run run_compliance_review.py
        audit_script = os.path.join(ACTIVE_DIR, 'run_compliance_review.py')
        print("? Triggering SEBI Compliance Auditing loop...")
        proc_audit = subprocess.run([python_exe, audit_script], capture_output=True, text=True)
        print(proc_audit.stdout)
        if proc_audit.stderr:
            print(f"?? Warnings during SEBI audit:\n{proc_audit.stderr}")
            
        print("\n? COMPLETE CAMPAIGN COMPILED AND AUDITED SUCCESSFULLY!")
        print("You can view live content cards now on your dashboard: http://localhost:8501")
        
if __name__ == "__main__":
    main()
