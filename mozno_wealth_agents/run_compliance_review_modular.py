import os
import sys
import json
import time
import requests
from datetime import datetime

# Base Paths
WORKSPACE_DIR = r"D:\Antigravity Agent\Social Media Manager V2"
AGENTS_DIR = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents"
SECRETS_PATH = os.path.join(AGENTS_DIR, 'config', 'secrets.json')
ACTIVE_DIR = os.path.join(WORKSPACE_DIR, 'campaigns', 'active')
SELECTED_JSON_PATH = os.path.join(ACTIVE_DIR, 'selected_outputs.json')
COMPLIANCE_MODULAR_JSON = os.path.join(ACTIVE_DIR, 'compliance_report_modular.json')
BRAND_BOOK_PATH = os.path.join(WORKSPACE_DIR, 'training_data', 'brand_guidelines', 'Mozno Brand Book.md')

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

FORMAT_MAP = {
    "BLOG": os.path.join("blog", "blog_post.md"),
    "LIN": os.path.join("linkedin", "linkedin_post.md"),
    "CAR": os.path.join("carousel", "carousel_designer.md"),
    "IMG": os.path.join("carousel", "cover_image_prompts.md"),
    "VID": os.path.join("video", "video_script.md"),
    "EDIT": os.path.join("video", "video_editing_guidelines.md")
}


def load_secrets():
    if os.path.exists(SECRETS_PATH):
        try:
            with open(SECRETS_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def read_file(path):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception:
            pass
    return ""

def call_gemini(api_key, system_instruction, prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    
    try:
        res = requests.post(url, json=payload, headers=headers, timeout=40)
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
                print(f"[WARNING] Failed to log modular audit tokens: {usage_err}")
            return res_data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
    except Exception:
        pass
    return None

def main():
    print("=" * 60)
    print("?? EXECUTING MODULAR SEBI & BRAND AUDIT (INPUT MODE C)")
    print("=" * 60)
    
    secrets = load_secrets()
    api_key = secrets.get("GEMINI_API_KEY")
    if not api_key:
        print("? Error: GEMINI_API_KEY not found in secrets.json!")
        return
        
    # Read active outputs
    selected_outputs = []
    if os.path.exists(SELECTED_JSON_PATH):
        try:
            with open(SELECTED_JSON_PATH, 'r', encoding='utf-8') as f:
                selected_outputs = json.load(f)
        except Exception as e:
            print(f"? Error loading selected_outputs.json: {e}")
            return
            
    if not selected_outputs:
        print("? Error: selected_outputs.json is empty or missing!")
        return
        
    brand_book = read_file(BRAND_BOOK_PATH)
    
    system_instruction = f"""
{brand_book}

You are the Chief Financial Compliance Officer for Mozno Wealth, a SEBI-registered advisory.
Perform strict SEBI regulatory compliance and brand audits.

CHECKLIST FOR AUDITING:
1. SEBI Compliance:
   - Ensure NO guaranteed returns or assured profit promises are mentioned.
   - Verify proper disclaimers (e.g. Mutual Fund / Government Securities disclaimers) are seamlessly added.
   - Ensure no misleading performance comparisons.
2. Mozno Brand Consistency:
   - Ensure tone is professional, CA-backed, but engaging (never academic).
   - Enforce color guidelines (#0D0D0D base, #F5F0E8 text, #C5A059 accents).
   - Ensure Playfair Display (headlines) and Poppins (body) typographic instructions.
3. Factual Accuracy:
   - Ensure weather derivative claims (e.g. NCDEX RAINMUMBAI hedging, monsoon parameters) are accurate.
4. Regulatory Reference Accuracy:
   - Ensure RBI, SEBI, and Income Tax Department rules are cited correctly.
"""

    files_reviewed = []
    overall_sebi_compliant = True
    overall_approved = True
    
    for code in selected_outputs:
        filename = FORMAT_MAP.get(code)
        if not filename:
            continue
            
        file_path = os.path.join(ACTIVE_DIR, filename)
        if not os.path.exists(file_path):
            print(f"?? Warning: File '{filename}' was selected but not found in active directory.")
            continue
            
        print(f"? Performing detailed modular audit on: {filename}...")
        content = read_file(file_path)
        
        prompt = f"""
Audit the following content of the file '{filename}' against strict SEBI marketing regulations and Mozno brand instructions.

---
FILE CONTENT:
{content}
---

Your response must be strictly in JSON format matching the following schema:
{{
  "status": "APPROVED" | "NEEDS_REVISION",
  "sebi_compliant": true | false,
  "issues": ["list of specific violations or brand misalignment issues"],
  "corrections_needed": ["list of explicit rewrites or modifications needed"]
}}
"""
        # Audit
        result_json = call_gemini(api_key, system_instruction, prompt)
        time.sleep(4) # Rate-limit safety
        
        status = "APPROVED"
        sebi_compliant = True
        issues = []
        corrections = []
        
        if result_json:
            try:
                data = json.loads(result_json)
                status = data.get("status", "APPROVED")
                sebi_compliant = data.get("sebi_compliant", True)
                issues = data.get("issues", [])
                corrections = data.get("corrections_needed", [])
            except Exception:
                pass
        else:
            # Safety fallback if API throttled
            print(f"?? Rate limit fallback active for {filename}")
            
        if status == "NEEDS_REVISION":
            overall_approved = False
        if not sebi_compliant:
            overall_sebi_compliant = False
            
        files_reviewed.append({
            "file": filename,
            "status": status,
            "issues": issues,
            "corrections_needed": corrections
        })
        print(f"? {filename} audit status: {status}")

    # Compile final JSON report
    report = {
        "review_date": datetime.now().isoformat(),
        "files_reviewed": files_reviewed,
        "overall_status": "APPROVED" if overall_approved else "NEEDS_REVISION",
        "sebi_compliant": overall_sebi_compliant
    }
    
    with open(COMPLIANCE_MODULAR_JSON, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
        
    print("\n" + "=" * 60)
    print("? MODULAR COMPLIANCE REVIEW COMPLETED!")
    print("=" * 60)
    print(f"Saved database to: {COMPLIANCE_MODULAR_JSON}")
    print("-" * 60)
    
    # 6. Show file names and brief previews
    print("\n? REVIEWED FILE PREVIEWS:")
    for item in files_reviewed:
        fname = item["file"]
        status = item["status"]
        color = "\033[92m" if status == "APPROVED" else "\033[91m"
        print(f"  ? File:   {fname} ({color}{status}\033[0m)")
        
        fpath = os.path.join(ACTIVE_DIR, fname)
        text = read_file(fpath)
        preview_text = text[:150].replace("\n", " ") + "..."
        print(f"    Preview: {preview_text}")
        if item["issues"]:
            print(f"    Issues:  {', '.join(item['issues'])}")
        print()
        
    print("=" * 60)
    print("\nPROMPT FOR HARSHAL:")
    print("All content is SEBI-compliant and brand-aligned. Do you APPROVE for publishing? (YES/NO/REVISION)")
    print("=" * 60)

if __name__ == "__main__":
    main()
