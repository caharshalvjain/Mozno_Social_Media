import os
import sys
import json
import time


# Setup paths to import ComplianceChecker
WORKSPACE_DIR = r"D:\Antigravity Agent\Social Media Manager V2"
AGENTS_DIR = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents"
sys.path.append(AGENTS_DIR)

from compliance_checker import ComplianceChecker

# Ensure UTF-8 output for Windows console
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

ACTIVE_DIR = os.path.join(WORKSPACE_DIR, 'campaigns', 'active')
COMPLIANCE_JSON_PATH = os.path.join(ACTIVE_DIR, 'compliance_report.json')
COMPLIANCE_MD_PATH = os.path.join(ACTIVE_DIR, 'sebi_compliance_report.md')

FILES_TO_CHECK = [
    "blog_post.md",
    "linkedin_script.md",
    "carousel_master.md",
    "cover_image_prompts.md",
    "video_script.md",
    "video_editing_guidelines.md"
]

def main():
    print("=" * 60)
    print("⚖️ RUNNING SEBI COMPLIANCE & MARKETING AUDIT ON GENTIME ASSETS")
    print("=" * 60)
    
    checker = ComplianceChecker()
    audit_results = []
    markdown_report = "# SEBI Compliance & Regulatory Audit Report\n\n"
    markdown_report += f"**Asset Topic:** India's First Rainfall Derivatives Launch\n"
    markdown_report += f"**Auditor:** Chief Compliance Officer Agent\n\n---\n\n"
    
    for filename in FILES_TO_CHECK:
        file_path = os.path.join(ACTIVE_DIR, filename)
        if not os.path.exists(file_path):
            print(f"⚠️ Warning: {filename} not found in active campaigns, skipping compliance check.")
            continue
            
        print(f"🔍 Auditing {filename}...")
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            
        # Run compliance audit
        raw_report = checker.audit_content(filename.replace("_", " ").title(), content)
        
        # Sleep to avoid rate limits (429)
        time.sleep(4)

        
        # Parse compliance rating and violations
        status = "APPROVED"
        violations = []
        
        # Parse output structure
        lines = raw_report.split("\n")
        in_violations = False
        
        for line in lines:
            if "Rating:" in line or "Compliance Rating:" in line:
                if "MODIFICATIONS REQUIRED" in line.upper() or "FAILED" in line.upper() or "NEEDS" in line.upper():
                    status = "NEEDS_REVISION"
            if "Violations" in line or "Violations Detected:" in line:
                in_violations = True
                cleaned_line = line.split(":", 1)[1].strip() if ":" in line else ""
                if cleaned_line and cleaned_line.upper() != "NONE":
                    violations.append(cleaned_line)
                continue
            if in_violations:
                if line.startswith("3.") or "Edits:" in line or "Recommended" in line:
                    in_violations = False
                elif line.strip() and not line.strip().startswith("-") and line.strip().upper() != "NONE":
                    violations.append(line.strip())
                    
        # Clean violations list
        violations = [v.strip("- ").strip() for v in violations if v.strip() and v.strip().upper() != "NONE"]
        
        audit_results.append({
            "file_checked": filename,
            "status": status,
            "corrections": violations
        })
        
        # Compile markdown report card
        markdown_report += f"### 📄 File: {filename}\n"
        badge = "🔴 NEEDS REVISION" if status == "NEEDS_REVISION" else "🟢 APPROVED"
        markdown_report += f"**Status:** {badge}\n\n"
        
        if violations:
            markdown_report += "**Violations Flagged:**\n"
            for v in violations:
                markdown_report += f"- {v}\n"
            markdown_report += "\n"
        else:
            markdown_report += "**Violations Flagged:** None. Asset adheres fully to marketing regulations.\n\n"
            
        markdown_report += "**Full Auditor Review & Rewrite Log:**\n"
        markdown_report += f"```markdown\n{raw_report}\n```\n\n---\n\n"
        
        print(f"✅ Finished auditing {filename}. Status: {status}")
        
    # Write compiled files
    with open(COMPLIANCE_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(audit_results, f, indent=2)
        
    with open(COMPLIANCE_MD_PATH, 'w', encoding='utf-8') as f:
        f.write(markdown_report)
        
    print("\n" + "=" * 60)
    print("🎉 COMPLIANCE AUDIT SUCCESSFULLY COMPLETED!")
    print("=" * 60)
    print(f"Saved: {COMPLIANCE_JSON_PATH}")
    print(f"Saved: {COMPLIANCE_MD_PATH}")
    print("=" * 60)

if __name__ == "__main__":
    main()
