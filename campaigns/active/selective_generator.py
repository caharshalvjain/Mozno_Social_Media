import os
import json
import requests
import time
import sys

# Ensure UTF-8 output for Windows console to handle emojis
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())


# Base directories
WORKSPACE_DIR = r"D:\Antigravity Agent\Social Media Manager V2"
AGENTS_DIR = r"D:\Antigravity Agent\Social Media Manager V2\mozno_wealth_agents"
SECRETS_PATH = os.path.join(AGENTS_DIR, 'config', 'secrets.json')
MEMORY_PATH = r"C:\Users\jvhar\AppData\Local\hermes\memories\MEMORY.md"
BRAND_BOOK_PATH = os.path.join(WORKSPACE_DIR, 'training_data', 'brand_guidelines', 'Mozno Brand Book.md')
LINKEDIN_TRAINING_PATH = os.path.join(WORKSPACE_DIR, 'training_data', 'scripts', 'Written linkedin Scripts.md')
SHORT_FORM_TRAINING_PATH = os.path.join(WORKSPACE_DIR, 'training_data', 'scripts', 'Short Form Script.md')

ACTIVE_DIR = os.path.join(WORKSPACE_DIR, 'campaigns', 'active')
INPUT_RAW_PATH = os.path.join(ACTIVE_DIR, 'direct_input_raw.md')
SELECTED_JSON_PATH = os.path.join(ACTIVE_DIR, 'selected_outputs.json')

def load_secrets():
    secrets = {}
    if os.path.exists(SECRETS_PATH):
        try:
            with open(SECRETS_PATH, 'r', encoding='utf-8') as f:
                secrets = json.load(f)
        except Exception as e:
            print(f"⚠️ Failed to load secrets: {e}")
            
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(WORKSPACE_DIR, '.env'))
    except Exception:
        pass

    for key in ["GEMINI_API_KEY", "OPENROUTER_API_KEY", "TAVILY_API_KEY"]:
        if not secrets.get(key) and os.getenv(key):
            secrets[key] = os.getenv(key)
            
    return secrets

def read_file(path):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception:
            pass
    return ""

def call_gemini(api_key, system_instruction, prompt):
    models = ["gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-2.5-flash"]
    headers = {"Content-Type": "application/json"}
    payload = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"parts": [{"text": prompt}]}]
    }
    
    for model_name in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        for attempt in range(3):
            try:
                res = requests.post(url, json=payload, headers=headers, timeout=60)
                if res.status_code == 200:
                    data = res.json()
                    return data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                elif res.status_code in [429, 503]:
                    wait_time = 3 * (attempt + 1)
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"⚠️ {model_name} returned status code {res.status_code}: {res.text}")
                    break
            except Exception as e:
                print(f"⚠️ {model_name} attempt {attempt+1} failed: {e}")
                time.sleep(2)
                
    print("❌ All Gemini models and attempts failed.")
    return None

def main():
    print("=" * 60)
    print("🚀 programmatically routing selective content generation (INPUT MODE C)")
    print("=" * 60)
    
    secrets = load_secrets()
    api_key = secrets.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ Error: GEMINI_API_KEY not found in secrets.json!")
        return
        
    raw_content = read_file(INPUT_RAW_PATH)
    if not raw_content:
        print("❌ Error: campaigns/active/direct_input_raw.md is empty or missing!")
        return
        
    selected_outputs = []
    if os.path.exists(SELECTED_JSON_PATH):
        try:
            with open(SELECTED_JSON_PATH, 'r', encoding='utf-8') as f:
                selected_outputs = json.load(f)
        except Exception as e:
            print(f"❌ Error parsing selected_outputs.json: {e}")
            return
            
    if not selected_outputs:
        print("❌ Error: selected_outputs.json is empty or missing!")
        return
        
    brand_book = read_file(BRAND_BOOK_PATH)
    memory_rules = read_file(MEMORY_PATH)
    
    base_system = f"""
{memory_rules}
{brand_book}

You are ghostwriting as CA Harshal Jain, founder of Mozno Wealth (SEBI-registered wealth management firm).
Target Audience: HNIs, UHNIs, senior professionals, and smart retail builders in India.
Brand Aesthetic & Colors (60-30-10 Rule):
- Base (60%): Deep Charcoal (#0D0D0D)
- Surface (30%): Sleek dark gradients (#161616 / HSL H:0 S:0 L:10)
- Text/Contrast: Off-White (#F5F0E8)
- Accent (10%): Champagne Gold (#C5A059) for high-impact numbers, keywords, and borders.
Typography Rules:
- Headlines: Playfair Display Bold
- Body text & data stats: Poppins Medium/Poppins SemiBold

Tone Instructions:
- Authoritative, professional, but deeply engaging and accessible (never textbook academic).
- Natural Hinglish in spoken scripts, no forced or awkward AI phrases.
- High leverage is a wealth-destroyer. Direct tax or SEBI implications should be clear, concrete, and data-backed.
"""

    generated_files = []
    
    # 1. BLOG
    if "BLOG" in selected_outputs:
        print("\n📝 Format 1: Activating BlogPostWriter Agent...")
        blog_prompt = f"""
You are the BlogPostWriter agent. Read the raw content and convert it into a comprehensive SEO-optimized Blog Post.

---
RAW USER INPUT:
{raw_content}
---

CRITICAL BLOG SPECIFICATIONS:
- Hierarchy: Use a single H1, and appropriate H2 and H3 subheadings.
- Word Count: Ensure a length of 1200-2000 words. Make it detailed, highly structured, and data-rich.
- Metadata: Add a compelling Meta Title (max 60 chars) and Meta Description (max 160 chars) at the top of the file in a structured block.
- URL Slug Suggestion: Suggest a clean, SEO-friendly URL slug.
- Internal Links: Seamlessly integrate 2-3 contextual backlink suggestions to www.mozno.in pages (e.g. www.mozno.in/contact or www.mozno.in/services).
- Featured Image Prompt: Suggest a premium, detailed cover image prompt for Imagen 3 using the Mozno 60-30-10 color scheme and Playfair Display typography notes.
- Disclaimers: Include the mandatory SEBI risk disclaimers at the bottom of the article.
- Style: Match Harshal's CA-centric, HNI wealth advisory voice.

Return ONLY the markdown blog post text.
"""
        result = call_gemini(api_key, base_system, blog_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'blog_post.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ Blog post generated and saved to campaigns/active/blog_post.md")
            generated_files.append(out_path)
            
    # 2. LIN
    if "LIN" in selected_outputs:
        print("\n📊 Format 2: Activating LinkedInScriptWriter Agent...")
        linkedin_training = read_file(LINKEDIN_TRAINING_PATH)[:25000]
        lin_prompt = f"""
You are the LinkedInScriptWriter agent ghostwriting as CA Harshal Jain, founder of Mozno Wealth.
Convert the raw content into an authoritative, scroll-stopping LinkedIn B2B post that strictly mirrors the voice, tone, formatting, and structural rhythm of Harshal's authentic posts from the training data below.

---
RAW USER INPUT:
{raw_content}
---

CRITICAL STYLE & VOICE SPECIFICATIONS (HARSHAL JAIN VOICE):
- Hook: A single, powerful declarative opening line (data-backed, contrarian truth, or macroeconomic challenge) that immediately stops the scroll. No generic greetings or clickbait questions.
- Cadence & Structure: Write in short, punchy paragraphs (strictly 1-2 sentences each). Insert generous line breaks for extreme mobile readability.
- Analytical Rigor: Anchor claims in specific numbers, post-tax computations, exact percentages, or statutory clauses (e.g. Section 115BBH, LTCG vs STCG, basis points).
- Wealth Advisory Stance: Articulate a clear fiduciary view with an authentic "At Mozno Wealth, we..." or "My take:" section showing how structured finance and wealth preservation actually work.
- Thought-Leadership Closing: End with a peer-to-peer discussion question tailored for CFOs, financial planners, and investors. NEVER use hard sales pitches or desperate follow CTAs.
- Hashtags: Exactly 3-4 professional hashtags at the bottom (e.g., #WealthManagement, #TaxPlanning, #MoznoWealth). No inline hashtags or emoji spam (max 1 emoji in hook, max 2-3 overall).
- Anti-AI Writing Rule: Eliminate all stock AI phrases ("fast-paced world", "democratization of speculation", "game-changer", "let's dive in", "it's not X it's Y").

---
HARSHAL'S LINKEDIN WRITING TRAINING DATA (EXAMPLES):
{linkedin_training}
---

Return ONLY the markdown LinkedIn script text.
"""
        result = call_gemini(api_key, base_system, lin_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'linkedin_script.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ LinkedIn post generated and saved to campaigns/active/linkedin_script.md")
            generated_files.append(out_path)
            
    # 3. CAR
    if "CAR" in selected_outputs:
        print("\n🎠 Format 3: Activating CarouselsGenerator Agent...")
        short_form_training = read_file(SHORT_FORM_TRAINING_PATH)[:20000]
        car_prompt = f"""
You are the CarouselsGenerator agent ghostwriting for CA Harshal Jain (Mozno Wealth). Convert the raw content into a slide-by-slide Carousel Master spec sheet for Instagram and LinkedIn, along with an authentic companion Instagram caption.

---
RAW USER INPUT:
{raw_content}
---

CRITICAL CAROUSEL SPECIFICATIONS (MOZNO BRAND & HARSHAL JAIN VOICE):
- Length: Construct exactly 5 to 10 structured slides.
- Slide Content Constraints:
  * Headline: Maximum 6 words (bold, high-impact, curiosity-driven).
  * Body text: Maximum 20 words per slide (crisp data nugget, post-tax figure, or concrete insight).
  * Visual/Design Instruction: Exhaustive instructions specifying composition, layout overlays, or charts for each slide.
- Slide Architecture:
  * Slide 1: High-Retention Title / Hook Slide (e.g. "Yeh kaise dhokha hai bhai!", "590 Crs Gayab...", "Trading Just Got More Expensive").
  * Slides 2-8: Core value details (one concept per slide, e.g. "Rule 1: Tax Slabs", "Rule 2: Post-tax impact").
  * Slide 9: Single golden summary takeaway or statistical benchmark.
  * Slide 10: Clear CTA to connect at www.mozno.in/contact or @financewithmozno.
- Design specs: Specify 1080x1350 (Instagram portrait 4:5 ratio) or 1080x1920 (story/document).
- Colors (Mozno 60-30-10): #0D0D0D background, #161616 card surface, #F5F0E8 typography, #C5A059 champagne gold accents.
- Typography: Playfair Display Bold for headlines, Poppins Medium for body/stats.
- Companion Instagram Post Caption:
  * Open with a punchy hook line.
  * 3-4 bullet takeaways in Harshal's authentic conversational tone.
  * Discussion prompt: "Aapka kya opinion hai, comment mein zaroor batayein."
  * Mandatory SEBI disclaimer: "Mutual Fund investments are subject to market risks. Read all scheme-related documents carefully."
  * Exactly 3-4 professional hashtags (#FinanceWithMozno, #WealthManagement, #PersonalFinance, #MoznoWealth).
- Anti-AI Writing: Zero em-dash splices, no corporate buzzwords, clean natural phrasing.

---
HARSHAL'S AUTHENTIC VOICE & SHORT FORM TRAINING DATA (EXAMPLES):
{short_form_training}
---

Return ONLY the slide spec and companion caption markdown.
"""
        result = call_gemini(api_key, base_system, car_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'carousel_master.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ Carousel master generated and saved to campaigns/active/carousel_master.md")
            generated_files.append(out_path)
            
    # 4. IMG
    if "IMG" in selected_outputs:
        print("\n🎨 Format 4: Activating DesignerConceptualiser Agent for Cover Prompts...")
        img_prompt = f"""
You are the DesignerConceptualiser agent. Read the raw content and create premium cover and thumbnail visual concepts.

---
RAW USER INPUT:
{raw_content}
---

CRITICAL COVER IMAGE SPECIFICATIONS:
- Cover Prompts: Generate exactly 3 premium, highly descriptive image generator prompt variations (for Imagen 3/Nano Banana).
- Prompts Structure: Describe background details, HSL colors (focusing on Charcoal, Off-White, Gold), composition rules, lighting, textures, and typography placements.
- Brand Typography: Explicitly document rules (headlines in Playfair Display Bold, numbers and subtitles in Poppins).
- YouTube Shorts Thumbnail: Design 1 distinct thumbnail concept optimized for short vertical video click-through-rate, describing graphic assets and bold on-screen titles.

Return ONLY the markdown document.
"""
        result = call_gemini(api_key, base_system, img_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'cover_image_prompts.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ Cover images generated and saved to campaigns/active/cover_image_prompts.md")
            generated_files.append(out_path)
            
    # 5. VID
    if "VID" in selected_outputs:
        print("\n🎬 Format 5: Activating HinglishVideoScriptWriter Agent...")
        short_form_training = read_file(SHORT_FORM_TRAINING_PATH)[:20000]
        vid_prompt = f"""
You are the HinglishVideoScriptWriter agent ghostwriting as CA Harshal Jain, founder of Mozno Wealth.
Adapt the raw content into a high-retention 50-second Hinglish short-form spoken script for Instagram Reels / YouTube Shorts, along with the companion Instagram post caption.
Strictly mirror the voice, conversational tone, rhythm, and vocabulary of Harshal's authentic scripts from the training data below.

---
RAW USER INPUT:
{raw_content}
---

CRITICAL STYLE & VOICE SPECIFICATIONS (HARSHAL JAIN SPOKEN VOICE):
- Spoken Tone: Conversational, fluid, everyday Hinglish. Speak to the viewer directly as a trusted personal CFO.
- Authentic Phrasing: Seamlessly use Harshal's natural conversational markers ("Arey!", "Maan lijiye aapne...", "Matlab?", "Sabse surprising part?", "Translation: Simple bhaasha mein...", "Cherry on the cake is...", "Flip side?").
- Voice Markers:
  * Opening: Must open with "Welcome to Finance with Mozno, main hoon Harshal Jain, aapka personal CFO."
  * Outro / Sign-off: Must close with "See you in the next one! Tada!"
- 5-Beat Retention Framework:
  1. Hook (0-3s): Scroll-stopping vocal hook (e.g. "Yeh kaise dhokha hai bhai!", "590 crs gayab ho gaye aur kisiko pata nahi chala!").
  2. Stake (3-8s): Why this matters to the viewer's wallet today.
  3. Insight (8-35s): Core educational breakdown with concrete numbers and tax rules; include mid-video pattern interrupt ("Lekin actual trick...", "Aur sabse badi baat...").
  4. Payoff (35-45s): The bottom-line takeaway or solution.
  5. Loop & CTA (45-50s): Seamless CTA driving to comments/DMs ("Comments mein likho ya DM karo, main personally reply karta hoon.").
- Inline Audio/Visual Cues: Mark specific cues inline: [B-ROLL: ...], [SFX: bass drop], [ZOOM IN 1.2x], [CHART OVERLAY: ...], [PAUSE].
- Subtitle Captions: Extract the exact, read-along caption text.
  * STRICT CAPTION RULE: Maximum of 3 to 5 words on screen at any single time.
- Companion Instagram Reel Caption & Description:
  * Hook line for the feed preview.
  * 2-3 bullet takeaway summary in Harshal's voice.
  * Comment prompt ("Aapka kya opinion hai, comment karke zaroor batayein!").
  * SEBI educational disclaimer.
  * Exactly 3-4 clean hashtags (#FinanceWithMozno, #WealthManagement, #PersonalFinance, #MoznoWealth). No hashtag stuffing.
- Anti-AI Writing Rule: Eliminate all stock AI phrases, corporate hype, and em-dash splices.

---
HARSHAL'S INSTAGRAM REELS & SHORT FORM SCRIPT TRAINING DATA (EXAMPLES):
{short_form_training}
---

Return ONLY the formatted Hinglish video script and companion Instagram caption markdown.
"""
        result = call_gemini(api_key, base_system, vid_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'video_script.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ Video script generated and saved to campaigns/active/video_script.md")
            generated_files.append(out_path)
            
    # 6. EDIT
    if "EDIT" in selected_outputs:
        print("\n🎞️ Format 6: Activating DesignerConceptualiser Agent for Video Editing Guidelines...")
        
        # Load generated video script if present to augment context
        video_script_context = ""
        script_file_path = os.path.join(ACTIVE_DIR, 'video_script.md')
        if os.path.exists(script_file_path):
            video_script_context = read_file(script_file_path)
            
        edit_prompt = f"""
You are the DesignerConceptualiser agent. Read the raw content and the generated Hinglish script, and create comprehensive, frame-accurate vertical video editing guidelines.

---
RAW USER INPUT:
{raw_content}

GENERATED SPOKEN VIDEO SCRIPT:
{video_script_context}
---

CRITICAL VIDEO EDITING SPECIFICATIONS:
- Frame-Accurate Timeline: Break down instructions matching the beats of the script.
- Pattern Interrupts: Specify jump cuts, zooms (1.1x to 1.3x) every 5-7 seconds, B-roll insertions, and text pop-ins.
- Subtitle Rendering Specs: Arial or Poppins font, 24px, gold keyword highlights (#C5A059), styled ASS black translucent capsule behind text.
- Brand Assets Layout:
  * Watermark: Top-right corner, exactly 8% opacity.
  * Social Handle: "@financewithmozno" bottom-left corner at 60% opacity.
  * SEBI Badge: Bottom-center, fade in only during Stake beat.
- Audio specs: Dynamic background music entry timestamps, SFX impact sounds.

Return ONLY the markdown video editing guidelines.
"""
        result = call_gemini(api_key, base_system, edit_prompt)
        if result:
            out_path = os.path.join(ACTIVE_DIR, 'video_editing_guidelines.md')
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print("✅ Editing guidelines generated and saved to campaigns/active/video_editing_guidelines.md")
            generated_files.append(out_path)

    print("\n" + "=" * 60)
    print("🎉 SELECTIVE GENERATION COMPLETE!")
    print("=" * 60)
    print("Generated files:")
    for f in generated_files:
        print(f"  └─ {os.path.abspath(f)}")
        
    print("\nPROMPT TO USER:")
    print("All selected formats generated. Proceed to compliance review? (YES/NO)")
    print("=" * 60)

if __name__ == "__main__":
    main()
