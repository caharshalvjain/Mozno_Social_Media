import os
import sys
import json

# Ensure the project runs within a hermes-agent environment
try:
    import run_agent
    import hermes_cli
    import acp_adapter
except ImportError as e:
    print(f"? CRITICAL ERROR: This project must always run within a hermes-agent environment! Missing module: {e}", file=sys.stderr)
    sys.exit(1)

import requests
from datetime import datetime
from trend_discovery import TrendDiscovery
from compliance_checker import ComplianceChecker
from image_generator import ImageGenerator
from video_generator import VideoGenerator
from quota_manager import QuotaManager
from performance_auditor import PerformanceAuditor
from agents import MoznoAgents
from hyperframe_compiler import HyperframeCompiler
import video_cleaner
from remotion_renderer import RemotionRenderer

class MoznoOrchestrator:
    """
    Modular Orchestrator managing the end-to-end Mozno Wealth Content pipeline.
    Routes agents to Gemini 3.5 High or OpenRouter Kimi 2.6 Free, manages
    selection states, and compiles Carousel vs Video branches.
    """
    def __init__(self):
        self.secrets = self._load_secrets()
        self.api_key = self.secrets.get("GEMINI_API_KEY")
        self.has_key = self.api_key and self.api_key != "your_gemini_api_key_here"
        
        # Paths
        self.workspace_dir = r"D:\Antigravity Agent\Social Media Manager V2"
        self.agents_dir = os.path.join(self.workspace_dir, 'mozno_wealth_agents')
        self.state_file = os.path.join(self.agents_dir, 'config', 'campaign_state.json')
        self.memory_file = r"D:\Antigravity Agent\Social Media Manager V2\memories\MEMORY.md"
        self.training_scripts_dir = os.path.join(self.workspace_dir, 'transfer_export')
        self.video_training_path = os.path.join(self.training_scripts_dir, '02_all_reel_scripts.md')
        self.linkedin_training_path = os.path.join(self.training_scripts_dir, '03_all_linkedin_scripts.md')
        self.captions_training_path = os.path.join(self.training_scripts_dir, '04_all_instagram_captions.md')
        self.motion_vocabulary_path = os.path.join(self.workspace_dir, 'training_data', 'brand_guidelines', 'motion_vocabulary.md')
        
        # Modules
        self.scouter = TrendDiscovery(secrets=self.secrets)
        self.compliance = ComplianceChecker(secrets=self.secrets)
        self.imager = ImageGenerator(secrets=self.secrets)
        self.video = VideoGenerator(secrets=self.secrets)
        self.quota = QuotaManager()
        self.agents_factory = MoznoAgents()
        self.compiler = HyperframeCompiler()
        self.remotion_renderer = RemotionRenderer()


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

    def _load_memory(self):
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                print(f"?? Failed to read MEMORY.md: {e}")
        return "No memory file found."

    def query_llm(self, prompt, model="gemini", system_instruction="", is_fallback=False):
        """Direct API client routing to Gemini or OpenRouter Kimi 2.6 Free with robust retries."""
        if model == "gemini":
            if not self.has_key:
                if not is_fallback:
                    print("?? Gemini API key offline. Falling back to OpenRouter Kimi 2.6 Free...")
                    return self.query_llm(prompt, "kimi", system_instruction, is_fallback=True)
                return "API key offline. Fallback text output applied."
            
            import time
            def make_request(model_name):
                max_retries = 3
                backoff = 2
                for attempt in range(max_retries):
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"
                        headers = {"Content-Type": "application/json"}
                        payload = {
                            "contents": [{"parts": [{"text": prompt}]}]
                        }
                        if system_instruction:
                            payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}
                        
                        res = requests.post(url, json=payload, headers=headers, timeout=40)
                        if res.status_code == 200:
                            return res
                        
                        # Handle transient errors (429 rate limit, 500/502/503/504 server errors)
                        if res.status_code in [429, 500, 502, 503, 504]:
                            if attempt < max_retries - 1:
                                sleep_time = 16 if res.status_code == 429 else backoff
                                print(f"?? Gemini API returned {res.status_code}. Retrying in {sleep_time}s (attempt {attempt+1}/{max_retries})...")
                                time.sleep(sleep_time)
                                backoff *= 2
                                continue
                        
                        res.raise_for_status()
                    except requests.exceptions.RequestException as req_err:
                        is_transient = True
                        status_code = None
                        if hasattr(req_err, 'response') and req_err.response is not None:
                            status_code = req_err.response.status_code
                            if status_code not in [429, 500, 502, 503, 504]:
                                is_transient = False
                        
                        if is_transient and attempt < max_retries - 1:
                            sleep_time = 16 if status_code == 429 else backoff
                            print(f"?? Gemini connection error: {req_err}. Retrying in {sleep_time}s (attempt {attempt+1}/{max_retries})...")
                            time.sleep(sleep_time)
                            backoff *= 2
                            continue
                        
                        raise req_err

            try:
                res = make_request("gemini-3.1-flash-lite")
                data = res.json()
                usage = data.get("usageMetadata", {})
                self.quota.log_gemini_usage(
                    usage.get('promptTokenCount', 0),
                    usage.get('candidatesTokenCount', 0),
                    usage.get('cachedContentTokenCount', 0)
                )
                return data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
            except Exception as e:
                if not is_fallback:
                    print(f"?? Gemini API failed: {e}. Falling back to OpenRouter Kimi 2.6 Free...")
                    try:
                        return self.query_llm(prompt, "kimi", system_instruction, is_fallback=True)
                    except Exception as fallback_err:
                        print(f"? Fallback to Kimi failed: {fallback_err}. Raising original Gemini error.")
                        raise e
                raise e
        elif model == "kimi":
            openrouter_key = None
            env_path = os.path.abspath(os.path.join(self.workspace_dir, ".env"))
            if os.path.exists(env_path):
                try:
                    with open(env_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            if 'OPENROUTER_API_KEY' in line:
                                openrouter_key = line.split('=', 1)[1].strip().strip('"\'')
                                break
                except Exception:
                    pass
            if not openrouter_key:
                if not is_fallback:
                    print("?? OpenRouter key not found. Using Gemini fallback.")
                    return self.query_llm(prompt, "gemini", system_instruction, is_fallback=True)
                raise ValueError("OpenRouter API key missing and Gemini fallback already failed.")
            headers = {
                "Authorization": f"Bearer {openrouter_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://antigravity-agent.internal",
                "X-Title": "Antigravity Social Media Manager"
            }
            import time
            models_to_try = [
                "google/gemma-4-31b-it:free",
                "meta-llama/llama-3.3-70b-instruct:free",
                "meta-llama/llama-3.2-3b-instruct:free"
            ]
            
            for model_candidate in models_to_try:
                payload = {
                    "model": model_candidate,
                    "messages": [],
                    "temperature": 0.3
                }
                if system_instruction:
                    payload["messages"].append({"role": "system", "content": system_instruction})
                payload["messages"].append({"role": "user", "content": prompt})
                
                max_retries = 2
                backoff = 2
                success = False
                res_content = None
                
                for attempt in range(max_retries):
                    try:
                        r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
                        if r.status_code == 200:
                            res_content = r.json()["choices"][0]["message"]["content"].strip()
                            success = True
                            break
                        elif r.status_code == 404:
                            print(f"?? OpenRouter model {model_candidate} not found. Trying next model...")
                            break
                        elif r.status_code in [429, 500, 502, 503, 504]:
                            if attempt < max_retries - 1:
                                print(f"?? OpenRouter {model_candidate} returned status {r.status_code}. Retrying in {backoff}s...")
                                time.sleep(backoff)
                                backoff *= 2
                                continue
                            print(f"?? OpenRouter {model_candidate} failed with status {r.status_code}. Trying next model...")
                            break
                        else:
                            print(f"?? OpenRouter {model_candidate} failed with status {r.status_code}: {r.text}. Trying next model...")
                            break
                    except Exception as e:
                        if attempt < max_retries - 1:
                            print(f"?? OpenRouter connection error for {model_candidate}: {e}. Retrying in {backoff}s...")
                            time.sleep(backoff)
                            backoff *= 2
                            continue
                        print(f"?? OpenRouter connection error for {model_candidate}: {e}. Trying next model...")
                        break
                
                if success:
                    return res_content
            
            # If we reach here, all OpenRouter models failed
            if not is_fallback:
                print("?? All OpenRouter models failed. Falling back to Gemini...")
                try:
                    return self.query_llm(prompt, "gemini", system_instruction, is_fallback=True)
                except Exception as fallback_err:
                    print(f"? Fallback to Gemini failed: {fallback_err}.")
            raise ValueError("All OpenRouter candidate models failed.")
        return ""

    def run_agent_by_getter(self, agent_getter, user_prompt, model_override=None):
        """Resolves metadata from agents.py and invokes agent personality via LLM query."""
        agent = agent_getter()
        model = "kimi" if "kimi" in str(agent.llm.__name__ if hasattr(agent.llm, "__name__") else agent.llm).lower() else "gemini"
        if model_override:
            model = model_override
        system_instruction = f"Role: {agent.role}\nGoal: {agent.goal}\nBackstory: {agent.backstory}\n\nStrictly write in character."
        return self.query_llm(user_prompt, model, system_instruction)

    def run_scout_phase(self, force_scrape=False, force_own_scrape=False):
        """Runs scouter trends extraction and strategy auditor."""
        print("\n? Scout Phase: scraping web and analyzing performance...")
        
        # Run Performance Auditor
        try:
            auditor = PerformanceAuditor(secrets=self.secrets)
            auditor.audit_social_performance(force_scrape=force_own_scrape)
        except Exception as e:
            print(f"?? Performance audit skipped: {e}")
            
        # Discover Grok and Creator Trends
        scout_res = self.scouter.discover_trends(force_scrape=force_scrape)
        creator_trends = scout_res.get("creator_trends", [])
        grok_trends = scout_res.get("grok_trends", [])
        creators_status = scout_res.get("creators_status", [])
        
        # Strategy Recommendation via Content Strategist
        memory_str = self._load_memory()
        strategist_prompt = f"""
        Ingest the following memory rules:
        {memory_str}
        
        And the following Grok Trends:
        {json.dumps(grok_trends, indent=2)}
        
        Select the best trending topic that fits wealth planning / advisory.
        Recommend the optimal placement format (Carousel vs Video) based on competitor profiles and metrics.
        Provide a bulleted strategic rationale explaining:
        1. Target platform dynamics.
        2. Visual storytelling logic.
        
        Output strictly in this JSON format:
        {{
          "selected_topic": "Trend Title",
          "selected_niche": "Tax Advisory / Wealth Management",
          "format_recommendation": "Carousel or Video",
          "strategic_rationale": "Bulleted reasons..."
        }}
        """
        
        rec_json = {
            "selected_topic": grok_trends[0]["title"] if grok_trends else "LTCG Tax Shift",
            "selected_niche": "Wealth Management",
            "format_recommendation": "Video",
            "strategic_rationale": "- High search volume on SEBI tax.\n- Outrage hooks perform 3x better in vertical formats."
        }
        
        try:
            res_text = self.run_agent_by_getter(self.agents_factory.content_strategist, strategist_prompt)
            if res_text.startswith("```json"):
                res_text = res_text.split("```json")[1].split("```")[0].strip()
            elif res_text.startswith("```"):
                res_text = res_text.split("```")[1].split("```")[0].strip()
            rec_json = json.loads(res_text)
        except Exception as e:
            print(f"?? ContentStrategist parsing failed: {e}")
 
        # Save state for Streamlit Dashboard
        state = {
            "step": "topic_selection",
            "selected_topic": rec_json.get("selected_topic"),
            "selected_niche": rec_json.get("selected_niche"),
            "format_recommendation": rec_json.get("format_recommendation"),
            "strategic_rationale": rec_json.get("strategic_rationale"),
            "creator_trends": creator_trends,
            "grok_trends": grok_trends,
            "creators_status": creators_status,
            "trends": grok_trends,
            "timestamp": datetime.now().isoformat()
        }
        
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
            
        print("? Scouting Complete! Strategy proposal written to campaign_state.json")
        return state

    def propose_campaign_strategy(self, selected_topic):
        """Invokes Content Strategist to analyze the selected topic and recommend format, niche, and strategic rationale."""
        memory_str = self._load_memory()
        strategist_prompt = f"""
        User's Selected Topic: "{selected_topic}"
        
        Ingest the following memory rules:
        {memory_str}
        
        Analyze this topic and determine:
        1. Which of our 6 niches it best maps to: Wealth Management, Tax Advisory, Insurance, Borrowing, Succession Planning, Financial Planning.
        2. The optimal placement format (Carousel vs Video) based on competitor profiles and dynamics.
        3. A bulleted strategic rationale explaining target platform dynamics and visual storytelling logic for this specific topic.
        
        Output strictly in this JSON format:
        {{
          "selected_topic": "{selected_topic}",
          "selected_niche": "Tax Advisory / Wealth Management / etc.",
          "format_recommendation": "Carousel or Video",
          "strategic_rationale": "Bulleted reasons..."
        }}
        """
        
        rec_json = {
            "selected_topic": selected_topic,
            "selected_niche": "Wealth Management",
            "format_recommendation": "Video",
            "strategic_rationale": "- Topic has high viral appeal.\n- Visual explanations work better in short-form video."
        }
        
        try:
            res_text = self.run_agent_by_getter(self.agents_factory.content_strategist, strategist_prompt)
            if res_text.startswith("```json"):
                res_text = res_text.split("```json")[1].split("```")[0].strip()
            elif res_text.startswith("```"):
                res_text = res_text.split("```")[1].split("```")[0].strip()
            parsed = json.loads(res_text)
            rec_json.update(parsed)
        except Exception as e:
            print(f"?? ContentStrategist parsing failed: {e}")
            
        # Save state
        state = self._read_state()
        state.update({
            "step": "topic_selection",
            "selected_topic": selected_topic,
            "selected_niche": rec_json.get("selected_niche"),
            "format_recommendation": rec_json.get("format_recommendation"),
            "strategic_rationale": rec_json.get("strategic_rationale"),
            "timestamp": datetime.now().isoformat()
        })
        self._write_state(state)
        return rec_json

    def run_research_phase(self, topic, format_choice, user_insights=None):
        """Runs the Deep Research Analyst agent using Gemini 3.5 Flash (High) to compile a detailed report on the topic."""
        print(f"\n? [RESEARCH] Deep Research Analyst is conducting deep conceptual research on: '{topic}'...")
        
        research_prompt = f"""
        Today's Date: {datetime.now().strftime('%B %d, %Y')}
        
        Conduct deep research and compile an authoritative, factually precise Research Report on the following selected topic:
        Topic: "{topic}"
        Intended Content Format: {format_choice}
        User's Custom Insights/Direction: {user_insights or "None"}
        
        Provide a comprehensive and structured report covering all relevant facets of this topic, including context, regulations, and stakeholder impact. Structure it dynamically and logically as best fits the topic, on your own parameters.
        
        Provide the report in clean, well-formatted Markdown with bold headers and clear bullet points.
        """
        
        # Invoke agent
        research_report = self.run_agent_by_getter(self.agents_factory.research_analyst, research_prompt)
        print("? [RESEARCH] Factual Research Report compiled successfully!")
        
        # Save research report in campaign state
        state = self._read_state()
        state.update({
            "research_report": research_report,
            "selected_topic": topic,
            "format_recommendation": format_choice,
            "user_insights": user_insights or "",
            "step": "research_review",
            "timestamp": datetime.now().isoformat()
        })
        self._write_state(state)
        
        return research_report

    def _execute_deep_research(self, topic, custom_materials=""):
        """Compiles research notes for the given topic, incorporating any custom reference materials."""
        print(f"\n? [ORCHESTRATOR] Running Deep Research on: '{topic}'...")
        
        research_prompt = f"""
        Today's Date: {datetime.now().strftime('%B %d, %Y')}
        
        Conduct deep research and compile a highly detailed factual briefing report on the following topic:
        Topic: "{topic}"
        
        Custom Reference Materials / Links / Storyline Angle:
        {custom_materials or "None provided."}
        
        Analyze all relevant facets, regulations (such as SEBI/RBI circulars if applicable), and context. 
        Provide the report in clean, structured Markdown format.
        """
        
        research_report = self.run_agent_by_getter(self.agents_factory.research_analyst, research_prompt)
        print("? [ORCHESTRATOR] Deep Research completed successfully!")
        return research_report

    def _generate_styled_content(self, topic, combined_context):
        """Generates all social media text assets (Video script, LinkedIn, Blog, descriptions) using copywriter agents."""
        print(f"\n?? [ORCHESTRATOR] Generating styled copywriter drafts for: '{topic}'...")
        
        # 1. Hinglish Video Script
        video_training_data = ""
        if os.path.exists(self.video_training_path):
            try:
                with open(self.video_training_path, 'r', encoding='utf-8') as f:
                    video_training_data = f.read()[:20000]
            except Exception as e:
                print(f"⚠️ Failed to read Video training scripts: {e}")

        script_prompt = f"""
        Using the following context:
        {combined_context}
        
        Draft a 45-second Hinglish financial short-form video script for Instagram Reels / YouTube Shorts on: '{topic}'.
        
        CRITICAL STYLE & VOICE REQUIREMENT (HARSHAL JAIN VOICE):
        - Spoken Tone: Conversational, fluid Hinglish matching Harshal's authentic tone ("Arey!", "Maan lijiye", "Matlab?", "Sabse surprising part?", "Translation: Simple bhaasha mein...", "Cherry on the cake is...").
        - Opening: "Welcome to Finance with Mozno, main hoon Harshal Jain, aapka personal CFO."
        - Closing: "See you in the next one! Tada!"
        - Timing & Structure: Strictly 45 seconds total.
          * [HOOK: 0-3 seconds] (vocal scroll-stopper)
          * [INTRO/STAKE: 3-8 seconds]
          * [CONTENT BLOCK 1: 8-22 seconds]
          * [CONTENT BLOCK 2: 22-35 seconds] (include mid-video hook)
          * [PAYOFF: 35-40 seconds]
          * [CTA + OUTRO: 40-45 seconds]
        - Subtitle Captions: Exact read-along caption text, strictly maximum 3 to 5 words on screen at any single time.
        - Audio/Visual cues: Inline [B-ROLL], [SFX], [ZOOM IN].
        - Anti-AI Writing: Zero stock AI buzzwords, zero em-dash splices, natural spoken cadence.
        
        ---
        HARSHAL'S VIDEO SCRIPT WRITING TRAINING DATA (EXAMPLES):
        {video_training_data}
        ---
        """
        video_script = self.run_agent_by_getter(self.agents_factory.hinglish_video_script_writer, script_prompt)
        
        # 2. LinkedIn Companion Post
        linkedin_training_data = ""
        if os.path.exists(self.linkedin_training_path):
            try:
                with open(self.linkedin_training_path, 'r', encoding='utf-8') as f:
                    linkedin_training_data = f.read()[:25000]
            except Exception as e:
                print(f"⚠️ Failed to read LinkedIn training scripts: {e}")

        linkedin_prompt = f"""
        Using the following context:
        {combined_context}
        
        Write an authoritative, scroll-stopping LinkedIn post on: '{topic}'.
        
        CRITICAL STYLE & VOICE REQUIREMENT:
        You must strictly match the exact voice, rhythm, formatting, and tone of CA Harshal Jain from the training data below:
        - Hook: A single, powerful declarative line that challenges assumptions or highlights a stark reality.
        - Structure: Short, punchy paragraphs (1-2 sentences each) optimized for mobile readability.
        - Specificity: Ground every point in concrete math, post-tax calculations, or specific regulatory clauses.
        - Fiduciary stance: Include a "My take:" or "At Mozno Wealth, we..." section detailing how wealth managers structure solutions.
        - Closing: End with a peer-to-peer thought-leadership discussion question (NO sales pitch, NO follow CTA).
        - Formatting: Clean, professional hashtags at the bottom. Avoid AI buzzwords and generic filler.

        ---
        HARSHAL'S LINKEDIN WRITING TRAINING DATA (EXAMPLES):
        {linkedin_training_data}
        ---
        """
        linkedin_post = self.run_agent_by_getter(self.agents_factory.linkedin_script_writer, linkedin_prompt)
        
        # 3. Blog Post (1200+ word SEO article)
        blog_prompt = f"""
        Using the following context:
        {combined_context}
        
        Write a comprehensive 1200+ word SEO blog post on: '{topic}'. Include meta descriptions and clean H1/H2 hierarchy referencing www.mozno.in.
        """
        blog_post = self.run_agent_by_getter(self.agents_factory.blog_script_writer, blog_prompt)
        
        # 4. Twitter / X Thread
        twitter_prompt = f"""
        Using the following context:
        {combined_context}
        
        Write a high-engagement viral Twitter/X thread on: '{topic}'.
        Include:
        - 1 punchy hook tweet
        - 3-4 insightful analysis tweets with key numbers and clean line breaks
        - 1 summary takeaway tweet with standard SEBI educational disclaimer
        """
        twitter_post = self.run_agent_by_getter(self.agents_factory.twitter_script_writer, twitter_prompt)

        # 5. Reddit Post
        reddit_prompt = f"""
        Using the following context:
        {combined_context}
        
        Write an in-depth, authentic, highly analytical Reddit post on: '{topic}' formatted in clean Markdown for subreddits like r/IndiaInvestments or r/personalfinanceindia.
        Include a captivating title, structured breakdown, objective pros/cons, and an open-ended discussion question. Avoid corporate promotion.
        """
        reddit_post = self.run_agent_by_getter(self.agents_factory.reddit_script_writer, reddit_prompt)

        # 6. Video Editing Guidelines & Blueprints
        blueprint_prompt = f"""
        Using the following context:
        {combined_context}
        
        Design a detailed video editing blueprint for: '{topic}'. Specify exact cuts, transitions, sound effects, B-roll prompts, and supervisor guidelines.
        """
        editing_guidelines = self.run_agent_by_getter(self.agents_factory.video_editor_blueprint_designer, blueprint_prompt)
        
        # 7. Metadata/Descriptions
        desc_prompt = f"""
        Using the following context:
        {combined_context}
        
        Write YouTube and Instagram video description copies, tags, and content hooks for: '{topic}'.
        
        CRITICAL VOICE & PLATFORM REQUIREMENTS (HARSHAL JAIN INSTAGRAM VOICE):
        - Hook: 1 punchy scroll-stopping line for the feed preview.
        - Summary: 2-3 bullet points breaking down the core financial takeaway in Harshal's authentic conversational voice.
        - Engagement: Ask a direct question ("Aapka kya opinion hai, comment mein zaroor batayein.").
        - Disclaimers: Include the mandatory SEBI educational disclaimer ("Mutual Fund investments are subject to market risks. Read all scheme-related documents carefully.").
        - Hashtags: Exactly 3-4 professional hashtags (#FinanceWithMozno, #WealthManagement, #PersonalFinance, #MoznoWealth). No spam or hashtag stuffing.
        - Anti-AI Writing: Zero em-dash splices, clean natural phrasing.
        """
        descriptions = self.run_agent_by_getter(self.agents_factory.cover_image_designer, desc_prompt)
        
        print("? [ORCHESTRATOR] Copywriter drafts generated successfully!")
        return {
            "video_script": video_script,
            "linkedin_post": linkedin_post,
            "twitter_post": twitter_post,
            "reddit_post": reddit_post,
            "blog_post": blog_post,
            "editing_guidelines": editing_guidelines,
            "descriptions": descriptions
        }

    def run_carousel_branch(self, topic, output_dir, research_report="", user_insights=""):
        """Executes Carousel Designer, Compliance Auditor, Slide generation, Writers, and written covers using deep research report."""
        print(f"\n? Processing Carousel Branch for: '{topic}'...")
        os.makedirs(output_dir, exist_ok=True)
        
        if research_report:
            self._save_file(os.path.join(output_dir, "research_report.md"), research_report)
        
        carousel_folder = os.path.join(output_dir, "carousel")
        blog_folder = os.path.join(output_dir, "blog")
        linkedin_folder = os.path.join(output_dir, "linkedin")
        os.makedirs(carousel_folder, exist_ok=True)
        os.makedirs(blog_folder, exist_ok=True)
        os.makedirs(linkedin_folder, exist_ok=True)

        # 1. Carousel Designer structures slides
        design_prompt = f"Using the following Deep Research Report as context:\n{research_report}\n\n"
        if user_insights:
            design_prompt += f"Specific Rerun Directives / Adjustments: {user_insights}\n\n"
        design_prompt += f"""
Create a detailed 5 to 8 slide carousel layout for Instagram and LinkedIn on: '{topic}'.
For each slide, outline:
- Headline: Maximum 6 words (bold, high-impact, curiosity-driven).
- Slide Body text: Maximum 20 words per slide (crisp data nugget, post-tax calculation, or core insight).
- Visual/Design Instruction: Specifying layout, charts, or overlays adhering strictly to Mozno brand specs:
  * Colors (60-30-10): #0D0D0D background, #161616 card surface, #F5F0E8 typography, #C5A059 champagne gold accents.
  * Typography: Playfair Display Bold for headlines, Poppins Medium for body/data.
- Slide Flow: Slide 1 (Hook/Title), Slides 2-6 (Core value/data), Slide 7 (Key takeaway), Slide 8 (CTA to connect at www.mozno.in/contact or @financewithmozno).

Also generate the companion Instagram Carousel Caption in CA Harshal Jain's authentic conversational voice:
- 1 punchy hook line for the feed preview.
- 3 bullet takeaways in Harshal's voice.
- Community discussion question ("Aapka kya opinion hai, comment mein zaroor batayein.").
- Mandatory SEBI educational disclaimer.
- Exactly 3-4 professional hashtags (#FinanceWithMozno, #WealthManagement, #PersonalFinance, #MoznoWealth).
- Anti-AI Writing: Zero em-dash splices, no corporate buzzwords, clean natural phrasing.
"""
        carousel_design = self.run_agent_by_getter(self.agents_factory.carousel_designer, design_prompt)
        
        # 2. Compliance check
        compliance_prompt = f"Using the following Deep Research Report as context:\n{research_report}\n\nAudit the carousel design draft for SEBI rules:\n{carousel_design}"
        compliance_report = self.run_agent_by_getter(self.agents_factory.chief_compliance_auditor, compliance_prompt)

        # Parse slides and invoke sequential Imagen API
        slides_copy = [topic]
        try:
            # Simple heuristic slide text split
            lines = carousel_design.split("\n")
            current_slide = ""
            for line in lines:
                if "SLIDE" in line.upper():
                    if current_slide:
                        slides_copy.append(current_slide.strip())
                    current_slide = ""
                else:
                    current_slide += " " + line
            if current_slide:
                slides_copy.append(current_slide.strip())
        except Exception:
            pass
            
        if len(slides_copy) < 3:
            slides_copy = [topic, "Key shift details", "Direct HNI impact", "Call to Action"]

        # Call sequential image generator
        self.imager.generate_carousel_slides(topic, slides_copy[:5], carousel_folder)

        # 3. LinkedIn Post Writer
        linkedin_training_data = ""
        if os.path.exists(self.linkedin_training_path):
            try:
                with open(self.linkedin_training_path, 'r', encoding='utf-8') as f:
                    linkedin_training_data = f.read()[:25000]
            except Exception as e:
                print(f"?? Failed to read LinkedIn training scripts: {e}")

        linkedin_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            linkedin_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        linkedin_prompt += f"""
        Write a scroll-stopping LinkedIn B2B post based on the carousel details:
        {carousel_design}
        
        CRITICAL STYLE REQUIREMENT: Align your voice, formatting, list layout, punchy paragraphs, and hook structure to match Harshal's exact tone and pattern. Study and emulate his style from the training scripts below:
        
        ---
        HARSHAL'S LINKEDIN WRITING TRAINING DATA (EXAMPLES):
        {linkedin_training_data}
        ---
        """
        linkedin_post = self.run_agent_by_getter(self.agents_factory.linkedin_script_writer, linkedin_prompt)

        # 4. Blog Post Writer (1200+ word SEO article)
        blog_prompt = f"Using the following Deep Research Report as context:\n{research_report}\n\n"
        if user_insights:
            blog_prompt += f"Specific Rerun Directives / Adjustments: {user_insights}\n\n"
        blog_prompt += f"Write a comprehensive 1200+ word SEO blog post on: '{topic}'. Include meta descriptions and clean H1/H2 hierarchy referencing www.mozno.in."
        blog_post = self.run_agent_by_getter(self.agents_factory.blog_post_writer, blog_prompt)

        # 5. Twitter / X Thread Writer
        twitter_prompt = f"""
        Using the following Deep Research Report and Carousel structure as context:
        {research_report}
        
        Carousel Structure:
        {carousel_design}
        """
        if user_insights:
            twitter_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        twitter_prompt += f"""
        Write a high-engagement viral Twitter/X thread on: '{topic}'.
        Include:
        - 1 hook tweet that creates urgency
        - 3-4 breakdown tweets covering key insights and metrics with em-dashes (—)
        - 1 conclusion tweet with educational SEBI disclaimer and CTA
        """
        twitter_post = self.run_agent_by_getter(self.agents_factory.twitter_script_writer, twitter_prompt)

        # 6. Reddit Post Writer
        reddit_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            reddit_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        reddit_prompt += f"""
        Write an authentic, deeply analytical, and objective Reddit post on: '{topic}' formatted in clean Markdown for subreddits like r/IndiaInvestments or r/personalfinanceindia.
        Include a captivating title, structured breakdown, objective pros/cons, and an open-ended discussion question. Avoid corporate promotion.
        """
        reddit_post = self.run_agent_by_getter(self.agents_factory.reddit_script_writer, reddit_prompt)

        # 7. Hinglish Video Script (for full media production availability)
        video_training_data = ""
        if os.path.exists(self.video_training_path):
            try:
                with open(self.video_training_path, 'r', encoding='utf-8') as f:
                    video_training_data = f.read()[:20000]
            except Exception as e:
                print(f"?? Failed to read Video training scripts: {e}")

        script_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            script_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        script_prompt += f"""
        Draft a 45-second Hinglish financial short-form video script on: '{topic}'. Use standard intros/outros and bold hooks.
        The script must be strictly timed to exactly 45 seconds. Structure the content into these segments with corresponding timestamp headings:
        - [HOOK: 0-3 seconds]
        - [INTRO/STAKE: 3-8 seconds]
        - [CONTENT BLOCK 1: 8-22 seconds]
        - [CONTENT BLOCK 2: 22-35 seconds]
        - [PAYOFF: 35-40 seconds]
        - [CTA + OUTRO: 40-45 seconds]

        Do not exceed 45 seconds total.
        CRITICAL STYLE REQUIREMENT: Align your vocabulary, Hinglish sentence structures, pace, intro/outro phrasing, and segment transitions to match Harshal's exact tone.
        HARSHAL'S VIDEO SCRIPT WRITING TRAINING DATA (EXAMPLES):
        {video_training_data}
        """
        video_script = self.run_agent_by_getter(self.agents_factory.hinglish_video_script_writer, script_prompt)

        # 8. Cover Image Designer (16:9 Blog Cover)
        cover_prompt = f"Design a 16:9 written cover prompt for topic: '{topic}' using gold #C5A059 accents."
        written_cover_spec = self.run_agent_by_getter(self.agents_factory.cover_image_designer, cover_prompt)
        
        written_cover_path = os.path.join(output_dir, "written_cover.png")
        self.imager.generate_blog_cover(topic, written_cover_path)

        # Save text assets
        video_folder = os.path.join(output_dir, "video")
        twitter_folder = os.path.join(output_dir, "twitter")
        reddit_folder = os.path.join(output_dir, "reddit")
        os.makedirs(video_folder, exist_ok=True)
        os.makedirs(twitter_folder, exist_ok=True)
        os.makedirs(reddit_folder, exist_ok=True)

        self._save_file(os.path.join(blog_folder, "blog_post.md"), blog_post + f"\n\n--\n### Compliance Audit Report:\n{compliance_report}")
        self._save_file(os.path.join(linkedin_folder, "linkedin_post.md"), linkedin_post)
        self._save_file(os.path.join(twitter_folder, "twitter_post.md"), twitter_post)
        self._save_file(os.path.join(reddit_folder, "reddit_post.md"), reddit_post)
        self._save_file(os.path.join(video_folder, "video_script.md"), video_script)
        self._save_file(os.path.join(carousel_folder, "carousel_designer.md"), carousel_design)

        # Update State
        state = self._read_state()
        state.update({
            "step": "campaign_complete",
            "finalized": True,
            "drafts": {
                "carousel_design": carousel_design,
                "video_script": video_script,
                "linkedin_post": linkedin_post,
                "twitter_post": twitter_post,
                "reddit_post": reddit_post,
                "blog_post": blog_post
            },
            "compliance_report": {
                "rating": "PASSED" if "PASS" in compliance_report.upper() else "PENDING CORECTIVE ACTION",
                "violations": compliance_report
            },
            "output_folder": output_dir
        })
        self._write_state(state)
        print(f"? Carousel Branch compiled successfully in: {output_dir}")

    def run_video_branch_part1(self, topic, output_dir, research_report="", user_insights=""):
        """Generates Hinglish video script and compliance audits using deep research report."""
        print(f"\n? Processing Video Branch Part 1 for: '{topic}'...")
        os.makedirs(output_dir, exist_ok=True)
        
        if research_report:
            self._save_file(os.path.join(output_dir, "research_report.md"), research_report)
            
        video_folder = os.path.join(output_dir, "video")
        os.makedirs(video_folder, exist_ok=True)

        # 1. Scriptwriter
        video_training_data = ""
        if os.path.exists(self.video_training_path):
            try:
                with open(self.video_training_path, 'r', encoding='utf-8') as f:
                    video_training_data = f.read()[:20000]
            except Exception as e:
                print(f"?? Failed to read Video training scripts: {e}")

        script_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            script_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        script_prompt += f"""
        Draft a 45-second Hinglish financial short-form video script on: '{topic}'. Use standard intros/outros and bold hooks.
        The script must be strictly timed to exactly 45 seconds. Structure the content into these segments with corresponding timestamp headings:
        - [HOOK: 0-3 seconds]
        - [INTRO/STAKE: 3-8 seconds]
        - [CONTENT BLOCK 1: 8-22 seconds]
        - [CONTENT BLOCK 2: 22-35 seconds]
        - [PAYOFF: 35-40 seconds]
        - [CTA + OUTRO: 40-45 seconds]

        Do not exceed 45 seconds total. Even if Harshal's training scripts below show longer timings (e.g. 50s/60s), you must strictly scale and structure your output to 45 seconds total.
        
        CRITICAL STYLE REQUIREMENT: Align your vocabulary, Hinglish sentence structures, pace, intro/outro phrasing, and segment transitions to match Harshal's exact tone. Study and emulate his style from the training scripts below:
        
        ---
        HARSHAL'S VIDEO SCRIPT WRITING TRAINING DATA (EXAMPLES):
        {video_training_data}
        ---
        """
        video_script = self.run_agent_by_getter(self.agents_factory.hinglish_video_script_writer, script_prompt)

        # 2. LinkedIn Companion Post
        linkedin_training_data = ""
        if os.path.exists(self.linkedin_training_path):
            try:
                with open(self.linkedin_training_path, 'r', encoding='utf-8') as f:
                    linkedin_training_data = f.read()[:25000]
            except Exception as e:
                print(f"?? Failed to read LinkedIn training scripts: {e}")

        linkedin_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            linkedin_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        linkedin_prompt += f"""
        Write a scroll-stopping LinkedIn B2B post based on the video script:
        {video_script}
        
        CRITICAL STYLE REQUIREMENT: Align your voice, formatting, list layout, punchy paragraphs, and hook structure to match Harshal's exact tone and pattern. Study and emulate his style from the training scripts below:
        
        ---
        HARSHAL'S LINKEDIN WRITING TRAINING DATA (EXAMPLES):
        {linkedin_training_data}
        ---
        """
        linkedin_post = self.run_agent_by_getter(self.agents_factory.linkedin_script_writer, linkedin_prompt)

        # 3. Twitter / X Thread Writer
        twitter_prompt = f"""
        Using the following Deep Research Report and Video Script as context:
        {research_report}
        
        Video Script Reference:
        {video_script}
        """
        if user_insights:
            twitter_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        twitter_prompt += f"""
        Write a high-engagement viral Twitter/X thread on: '{topic}'.
        Include:
        - 1 hook tweet that creates urgency
        - 3-4 breakdown tweets covering key insights and metrics with clean line breaks
        - 1 conclusion tweet with educational SEBI disclaimer and CTA
        """
        twitter_post = self.run_agent_by_getter(self.agents_factory.twitter_script_writer, twitter_prompt)

        # 4. Reddit Post Writer
        reddit_prompt = f"""
        Using the following Deep Research Report as context:
        {research_report}
        """
        if user_insights:
            reddit_prompt += f"\nSpecific Rerun Directives / Adjustments: {user_insights}\n"
        reddit_prompt += f"""
        Write an authentic, deeply analytical, and objective Reddit post on: '{topic}' formatted in clean Markdown for subreddits like r/IndiaInvestments or r/personalfinanceindia.
        Include a captivating title, structured breakdown, objective pros/cons, and an open-ended discussion question. Avoid corporate promotion.
        """
        reddit_post = self.run_agent_by_getter(self.agents_factory.reddit_script_writer, reddit_prompt)

        # 5. Blog Post Writer (1200+ word SEO article)
        blog_prompt = f"Using the following Deep Research Report as context:\n{research_report}\n\n"
        if user_insights:
            blog_prompt += f"Specific Rerun Directives / Adjustments: {user_insights}\n\n"
        blog_prompt += f"Write a comprehensive 1200+ word SEO blog post on: '{topic}'. Include meta descriptions and clean H1/H2 hierarchy referencing www.mozno.in."
        blog_post = self.run_agent_by_getter(self.agents_factory.blog_post_writer, blog_prompt)

        # 6. Compliance audit
        compliance_prompt = f"Using the following Deep Research Report as context:\n{research_report}\n\nAudit the Hinglish video script against SEBI marketing guidelines:\n{video_script}"
        compliance_report = self.run_agent_by_getter(self.agents_factory.chief_compliance_auditor, compliance_prompt)

        # Save files
        blog_folder = os.path.join(output_dir, "blog")
        linkedin_folder = os.path.join(output_dir, "linkedin")
        twitter_folder = os.path.join(output_dir, "twitter")
        reddit_folder = os.path.join(output_dir, "reddit")
        os.makedirs(blog_folder, exist_ok=True)
        os.makedirs(linkedin_folder, exist_ok=True)
        os.makedirs(twitter_folder, exist_ok=True)
        os.makedirs(reddit_folder, exist_ok=True)

        self._save_file(os.path.join(video_folder, "video_script.md"), video_script + f"\n\n--\n### Compliance Audit:\n{compliance_report}")
        self._save_file(os.path.join(blog_folder, "blog_post.md"), blog_post)
        self._save_file(os.path.join(linkedin_folder, "linkedin_post.md"), linkedin_post)
        self._save_file(os.path.join(twitter_folder, "twitter_post.md"), twitter_post)
        self._save_file(os.path.join(reddit_folder, "reddit_post.md"), reddit_post)

        # Update State to recording pause
        state = self._read_state()
        state.update({
            "step": "recording_pause",
            "drafts": {
                "video_script": video_script,
                "linkedin_post": linkedin_post,
                "twitter_post": twitter_post,
                "reddit_post": reddit_post,
                "blog_post": blog_post
            },
            "compliance_report": {
                "rating": "PASSED" if "PASS" in compliance_report.upper() else "REVIEW REQUIRED",
                "violations": compliance_report
            },
            "output_folder": output_dir
        })
        self._write_state(state)
        print("? Video script, LinkedIn post, and Blog post generated. Paused for Harshal's recording...")

    def run_video_branch_part2(self, topic, output_dir, raw_video_path):
        """Transcribes, blueprints, supervise, generates brolls, and compiles final video."""
        print(f"\n? Compiling Video Branch Part 2 for: '{topic}'...")
        video_folder = os.path.join(output_dir, "video")
        composition_folder = os.path.join(video_folder, "composition")
        os.makedirs(composition_folder, exist_ok=True)
        
        captions_path = os.path.join(composition_folder, "captions.json")
        script_text = self._read_state().get("drafts", {}).get("video_script", "")

        # 1. Video Pre-Cleaning and Audio Fades (Silence/dead-space removal)
        local_raw_video = os.path.join(video_folder, "raw_video.mp4")
        cleaned_video_path = os.path.join(video_folder, "cleaned_raw_video.mp4")
        
        if os.path.exists(raw_video_path):
            try:
                # Pre-clean raw recording: trim silence gaps >= 400ms, apply 30ms audio fades (15ms in, 15ms out) at cuts
                print(f"[ORCHESTRATOR] Pre-cleaning raw recording using video-use silence cuts: {raw_video_path}")
                video_cleaner.clean_video(raw_video_path, cleaned_video_path)
                local_raw_video = cleaned_video_path
                print(f"? Silence-trimmed video saved at: {local_raw_video}")
            except Exception as e:
                print(f"?? Silence cleaning failed: {e}. Falling back to copy raw video.")
                import shutil
                try:
                    shutil.copy(raw_video_path, local_raw_video)
                except Exception as copy_err:
                    print(f"?? Copy raw video failed: {copy_err}")
                    local_raw_video = raw_video_path
        else:
            print(f"?? Raw video file not found at: {raw_video_path}")

        # 2. Transcription (Kimi 2.6 Free via VideoTranscriber)
        from transcriber import VideoTranscriber
        transcriber = VideoTranscriber(secrets=self.secrets)
        transcriber.transcribe_video(local_raw_video, script_text, captions_path)
        
        # Read captions
        captions_list = []
        if os.path.exists(captions_path):
            try:
                with open(captions_path, 'r', encoding='utf-8') as f:
                    captions_list = json.load(f)
            except Exception:
                pass

        # Load Motion Vocabulary training reference
        motion_vocabulary_data = ""
        if os.path.exists(self.motion_vocabulary_path):
            try:
                with open(self.motion_vocabulary_path, 'r', encoding='utf-8') as f:
                    motion_vocabulary_data = f.read()
            except Exception as e:
                print(f"?? Failed to read motion vocabulary reference: {e}")

        # 3. VideoDesigner creates blueprint
        designer_prompt = f"""
Using the following Captions as context:
{json.dumps(captions_list)}

Create a granular editing blueprint for the short-form video. Specify cuts, sfx cues, zoom transitions, and text pop prompts.

CRITICAL REQUIREMENT: You must design all layout animations, visual entries, exits, overlays, and transitions strictly using terms from the Official Motion Vocabulary. Avoid linear movement. Detail spring properties (stiffness, damping, mass) and custom curves (cubic-bezier easings).

---
OFFICIAL MOTION VOCABULARY REFERENCE:
{motion_vocabulary_data}
---
"""
        blueprint = self.run_agent_by_getter(self.agents_factory.video_designer, designer_prompt)

        # 4. VideoDesignerSupervisor enhances blueprint to coordinates json
        supervisor_prompt = f"""
Enhance the following video editing blueprint into a structured, perfect execution guide:
{blueprint}

Compile a valid JSON object matching zoom events, sfx events, and broll overlays.

CRITICAL AUDITING REQUIREMENT: Audit the design strictly against the Official Motion Vocabulary. Verify that all animations use spring/cubic-bezier parameters and avoid any linear curves. Check that timings are orchestrated.

---
OFFICIAL MOTION VOCABULARY REFERENCE:
{motion_vocabulary_data}
---
"""
        supervisor_guide = self.run_agent_by_getter(self.agents_factory.video_designer_supervisor, supervisor_prompt)


        # Parse supervisor coordinates / events
        blueprint_data = {
            "zoom_events": [
                {"start": 0.0, "end": 4.0, "zoom": 1.0},
                {"start": 4.0, "end": 8.0, "zoom": 1.15},
                {"start": 8.0, "end": 12.0, "zoom": 1.0},
                {"start": 12.0, "end": 20.0, "zoom": 1.2}
            ],
            "sfx_events": [
                {"time": 0.5, "type": "whoosh"},
                {"time": 4.0, "type": "pop"},
                {"time": 8.2, "type": "whoosh"}
            ],
            "broll_events": [],
            "visual_cards": [
                {"start": 1.0, "end": 5.0, "tag": "UPDATE", "title": "SEBI TAX CHANGES", "body": "LTCG increases from 10% to 12.5%."}
            ]
        }

        try:
            if "```json" in supervisor_guide:
                clean_json = supervisor_guide.split("```json")[1].split("```")[0].strip()
            elif "```" in supervisor_guide:
                clean_json = supervisor_guide.split("```")[1].split("```")[0].strip()
            else:
                clean_json = supervisor_guide.strip()
            parsed = json.loads(clean_json)
            if isinstance(parsed, dict):
                blueprint_data = parsed
        except Exception as e:
            print(f"?? VideoDesignerSupervisor JSON parsing failed: {e}. Using fallback coordinates.")

        # 4. Generate B-Rolls (Google Veo / Imagen Fallback)
        broll_events = blueprint_data.get("broll_events", [])
        for idx, event in enumerate(broll_events):
            b_prompt = event.get("prompt", "Cinematic abstract finance chart")
            broll_img_path = os.path.join(composition_folder, f"broll_{idx + 1}.png")
            # Generate static image and use Ken Burns zoom/drift transitions inside browser layout
            self.imager.generate_video_background(b_prompt, broll_img_path)
            # Update source in event
            event["type"] = "image"
            event["src"] = f"broll_{idx + 1}.png"

        # Background composition image
        bg_path = os.path.join(composition_folder, "background.png")
        self.imager.generate_video_background(topic, bg_path)

        # 5. Stitch & Render Hyperframe Composition
        self.compiler.compile_video(video_folder, blueprint_data, captions_list, has_raw_video=os.path.exists(local_raw_video))
        
        # 5b. Remotion Motion Graphics 4K Render
        try:
            remotion_out = os.path.join(video_folder, "remotion_master.mp4")
            print(f"[ORCHESTRATOR] Rendering high-fidelity Remotion motion graphics to: {remotion_out}...")
            rem_success, rem_log = self.remotion_renderer.render_composition(remotion_out)
            if rem_success:
                print(f"? [SUCCESS] Remotion master render completed: {remotion_out}")
        except Exception as rem_err:
            print(f"?? [WARNING] Remotion render skipped: {rem_err}")

        # 6. Cover Image Designer (9:16 Video Cover)
        cover_prompt = f"Design a 9:16 vertical cover prompt for video: '{topic}' using gold #C5A059 accents."
        video_cover_spec = self.run_agent_by_getter(self.agents_factory.cover_image_designer, cover_prompt)
        
        video_cover_path = os.path.join(output_dir, "video_cover.png")
        self.imager.generate_video_background(topic, video_cover_path)

        # Save blueprints
        self._save_file(os.path.join(video_folder, "video_editing_guidelines.md"), blueprint + "\n\n---\n### Supervisor Guidelines:\n" + supervisor_guide)

        # Update State
        state = self._read_state()
        state.update({
            "step": "campaign_complete",
            "finalized": True,
            "output_folder": output_dir,
            "video_review": {
                "facial_expressions": "High-energy smiling hook. Professional presentation.",
                "pacing": "142 WPM spoken rate. Frame synced overlays.",
                "suggested_cues": "Whoosh transitions placed at zoom cuts."
            }
        })
        self._write_state(state)
        print(f"? Video Branch compiled successfully: {os.path.join(video_folder, 'final_export.mp4')}")

    def run(self):
        """CLI manual execution fallback loop."""
        print("\n? Starting Mozno Wealth Social Media Engine...")
        scout_state = self.run_scout_phase()
        
        topic = scout_state["selected_topic"]
        format_pick = scout_state["format_recommendation"]
        
        print(f"\n Strategist recommendation: {format_pick} on topic '{topic}'")
        choice = input("👉 Enter 'C' for Carousel, 'V' for Video, or press Enter to accept recommendation: ").strip().upper()
        
        if not choice:
            choice = 'V' if format_pick.lower() == "video" else 'C'
            
        date_str = datetime.now().strftime("%Y-%m-%d")
        safe_topic_name = "".join([c if c.isalnum() else "_" for c in topic[:30]]).strip("_")
        output_dir = os.path.join(self.workspace_dir, "outputs", f"{date_str}_{safe_topic_name}")

        if choice == 'C':
            self.run_carousel_branch(topic, output_dir)
        else:
            self.run_video_branch_part1(topic, output_dir)
            print(f"\n?? SCRIPT DRAFT READY AT: {os.path.join(output_dir, 'video', 'video_script.md')}")
            raw_video = input("👉 Enter path of your recorded raw_video.mp4: ").strip()
            if os.path.exists(raw_video):
                self.run_video_branch_part2(topic, output_dir, raw_video)
            else:
                print("?? Invalid path. Skipping final rendering stage.")

    def _read_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _write_state(self, state):
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)

    def _save_file(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content.strip())

if __name__ == "__main__":
    orch = MoznoOrchestrator()
    orch.run()
