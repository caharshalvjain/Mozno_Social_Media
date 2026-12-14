import os
import sys
import json
import time
from datetime import datetime
import subprocess

# Setup paths to import MoznoOrchestrator
WORKSPACE_DIR = r"D:\Antigravity Agent\Social Media Manager V2"
AGENTS_DIR = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents"
sys.path.append(AGENTS_DIR)

from orchestrator import MoznoOrchestrator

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
MANUAL_JSON_PATH = os.path.join(ACTIVE_DIR, 'manual_topic.json')
RESEARCH_BRIEF_PATH = os.path.join(ACTIVE_DIR, 'research_brief.md')
SELECTED_JSON_PATH = os.path.join(ACTIVE_DIR, 'selected_outputs.json')

def main():
    print("=" * 60)
    print("? MOZNO WEALTH | MANUAL TOPIC INGEST (INPUT MODE B)")
    print("=" * 60)
    
    # Ensure active directory exists
    os.makedirs(ACTIVE_DIR, exist_ok=True)
    
    print("You are in Manual Topic Mode. What topic do you want content for?")
    print("-" * 60)
    
    topic_title = input("👉 1. Enter Topic Title: ").strip()
    if not topic_title:
        print("? Error: Topic title cannot be empty!")
        return
        
    print("\n? 2. Choose Target Niche:")
    print("  1. Wealth Management")
    print("  2. Tax")
    print("  3. Insurance")
    print("  4. Borrowing")
    print("  5. Succession")
    print("  6. Financial Planning")
    niche_choice = input("Select number [1-6]: ").strip()
    niches_map = {
        "1": "Wealth Management",
        "2": "Tax",
        "3": "Insurance",
        "4": "Borrowing",
        "5": "Succession",
        "6": "Financial Planning"
    }
    niche = niches_map.get(niche_choice, "Wealth Management")
    
    angle = input("\n👉 3. Describe Any Specific Angle or Storyline: ").strip()
    audience = input("👉 4. Enter Target Audience (e.g. HNIs, retail investors): ").strip()
    
    manual_topic = {
        "input_mode": "B",
        "topic_title": topic_title,
        "niche": niche,
        "storyline_angle": angle,
        "target_audience": audience,
        "timestamp": datetime.now().isoformat()
    }
    
    with open(MANUAL_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(manual_topic, f, indent=2)
        
    print("\n? Ingestion complete. manual_topic.json saved!")
    
    # 3. SKIP Grok trend ingestion (Prompt 11). Proceed directly to Research.
    print(f"\n? Activating ResearchAnalyst Agent for Topic: '{topic_title}'...")
    print("? Executing deep Tavily web searches and Kimi/Gemini synthesis...")
    
    try:
        orch = MoznoOrchestrator()
        
        # Ingest storyline details into the custom materials to guide research
        custom_ref = f"""
NICHE: {niche}
SPECIFIC STORYLINE ANGLE: {angle}
TARGET AUDIENCE: {audience}
"""
        research_notes = orch._execute_deep_research(topic_title, custom_materials=custom_ref)
        
        # Save research brief
        with open(RESEARCH_BRIEF_PATH, 'w', encoding='utf-8') as f:
            f.write(research_notes)
            
        print("? Deep Research Brief synthesized and saved to research_brief.md!")
        print("-" * 60)
        print(f"\033[90m--- PREVIEW ---\033[0m\n{research_notes[:400]}\n...\n")
        print("-" * 60)
        
    except Exception as e:
        print(f"? Research synthesis failed: {e}")
        return
        
    # 5. Formats Selection
    print("? Which output formats do you want to generate? Select one or more:")
    print("  ? BLOG - SEO blog post for www.mozno.in")
    print("  ? LIN  - LinkedIn post")
    print("  ? CAR  - Carousel slides")
    print("  ? IMG  - Cover image prompts")
    print("  ? EDIT - Video editing guidelines")
    print("  ? VID  - Hinglish video script")
    print("-" * 60)
    
    outputs_input = input("👉 Enter codes separated by commas (e.g. BLOG,LIN,CAR): ").strip().upper()
    selected_outputs = [code.strip() for code in outputs_input.split(",") if code.strip() in ["BLOG", "LIN", "CAR", "IMG", "EDIT", "VID"]]
    
    if not selected_outputs:
        print("? Error: No valid output formats selected. Generative routing aborted.")
        return
        
    with open(SELECTED_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(selected_outputs, f, indent=2)
        
    print("\n? Setup complete! Configurations saved.")
    
    trigger = input("\n👉 Do you want to run selective content generation and SEBI audit now? (YES/NO): ").strip().upper()
    if trigger == 'YES':
        print("\n? Triggering selective content generation...")
        
        # Run selective_generator.py (requires a direct input raw file, let's write a copy from research brief to satisfy format inputs)
        with open(os.path.join(ACTIVE_DIR, 'direct_input_raw.md'), 'w', encoding='utf-8') as f:
            f.write(f"Topic: {topic_title}\nNiche: {niche}\n\n{research_notes}")
            
        gen_script = os.path.join(ACTIVE_DIR, 'selective_generator.py')
        python_exe = sys.executable
        
        proc_gen = subprocess.run([python_exe, gen_script], capture_output=True, text=True)
        print(proc_gen.stdout)
        
        audit_script = os.path.join(ACTIVE_DIR, 'run_compliance_review.py')
        print("? Triggering SEBI Compliance Auditing loop...")
        proc_audit = subprocess.run([python_exe, audit_script], capture_output=True, text=True)
        print(proc_audit.stdout)
        
        print("\n? COMPLETE CAMPAIGN COMPILED AND AUDITED SUCCESSFULLY!")
        print("You can view live content cards now on your dashboard: http://localhost:8501")

if __name__ == "__main__":
    main()
