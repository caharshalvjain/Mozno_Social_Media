import os
import json
import requests
from quota_manager import QuotaManager

# Benchmarked Indian Creators
CREATORS = [
    {"name": "Anant Ladha", "insta": "anantladha1234", "yt": "@Anantladhaofficial"},
    {"name": "Anushka Rathod", "insta": "anushkarathod98", "yt": "@anushkarathod98"},
    {"name": "Asset Yogi", "insta": "assetyogi", "yt": "@assetyogi"},
    {"name": "Brahmi Kapasi", "insta": "finance_isfun", "yt": "@brahmikapasi"},
    {"name": "CA Bhagyashree Thakkar", "insta": "cabhagyashreethakkar", "yt": "@ca.bhagyashreethakkar"},
    {"name": "CA Rachana Ranade", "insta": "ca_rachanaranade", "yt": "@carachanaranade"},
    {"name": "CA Sakshi Jain", "insta": "ca.sakchijain", "yt": "@ca.sakchijain"},
    {"name": "CA Sarthak Ahuja", "insta": "casarthakahuja", "yt": "@casarthakahuja"},
    {"name": "Neha Nagar", "insta": "iamnehanagar", "yt": "@nehanagar"},
    {"name": "Pooja Patel", "insta": "poojapatelcfp", "yt": "@Profittiger"},
    {"name": "Raj Shamani", "insta": "rajshamani", "yt": "@rajshamani"},
    {"name": "Sharan Hegde", "insta": "financewithsharan", "yt": "@financewithsharan"},
    {"name": "Nidhi Nagar", "insta": "nidhinagori29", "yt": "@nidhinagori29"},
    {"name": "Think School", "insta": "thethinkschool", "yt": "@ThinkSchool"},
    {"name": "Think School Hindi", "insta": None, "yt": "@ThinkSchool_Hindi"},
    {"name": "Markets by Zerodha", "insta": None, "yt": "@marketsbyzerodhahindi"},
    {"name": "Markets by Zerodha Hindi", "insta": None, "yt": "@marketsbyzerodhahindi"}, # Shared/primary channel
    {"name": "Finshots TV", "insta": "finshots.in", "yt": "@finshotstv"},
    {"name": "Labour Law Advisory", "insta": None, "yt": "@LabourLawAdvisor"},
    {"name": "Markets with Jayant", "insta": "marketswithjayant", "yt": "@marketswithjayant"},
    {"name": "Chandralekha", "insta": "financewizardcl", "yt": "@Financewizardcl"},
    {"name": "Abhyuday Bagri", "insta": "abhyudayonmoney", "yt": "@abhyudayonmoney"}
]

class TrendDiscovery:
    """
    Scouts trending topics from the 20 benchmarked creators using Apify,
    falling back dynamically to Tavily domain-restricted search to save credits.
    """
    def __init__(self, secrets=None):
        self.secrets = secrets or self._load_secrets()
        self.quota = QuotaManager()
        self.trends_db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config', 'scraped_trends_db.json')
        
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

    def fetch_grok_trends(self):
        """Scouts trending topics by querying Gemini 3.5 Flash (high) directly via Google AI Studio API."""
        import time
        grok_base_prompt = """Role: You are an expert financial market researcher, trend analyst, and content strategist specializing in the Indian financial sector specifically for short form content.
Task: Analyze the top business and finance topics that people are actively discussing in India over the last 48 hours. From this analysis, filter and suggest a curated list of 10 trending topics that directly align with my specific financial advisory niches. For each topic, provide a calculated virality score and content suggestions.

### My Niches
Wealth Management: Mutual Funds, SIFs, PMS, AIFs, Unlisted Shares, Fixed Income, Structured Products, Crypto.
Financial Planning: Asset Allocation, Goal-Based Planning, Retirement Planning, Cash Flow Management.
Tax Advisory: Income Tax, GST, NRI Compliance.
Insurance: Life, Health, Motor, General Insurance.
Borrowing: Home Loans, LAP, LAS, Unsecured/Business/Consumer Loans.
Succession Planning: Estate Planning, Will Drafting, Private Trusts, Family Governance.

### Output Requirements
For each of the 10 topics provide:
1. Trend Title: A catchy, professional title representing the trending topic.
2. Underlying Niche: Identify which of my niches this trend maps to.
3. Why it is Trending: A brief (2-3 sentences) explanation of the real-world trigger.
4. Virality Score (1-10 Scale).
5. Core Angle / Content Hook: A compelling angle or question for short-form content.

Return strictly valid JSON in this exact structure with no markdown wrapping and no trailing comma:
[
  {
    "title": "Trend Title",
    "niche": "Wealth Management",
    "why_trending": "Why it is trending (exactly 2-3 sentences, real-world trigger)",
    "virality": 8,
    "hook": "Core Angle / Content Hook"
  }
]"""

        # Define path for manual/agent Grok input backup file
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        grok_raw_output_path = os.path.join(parent_dir, 'grok_raw_output.txt')

        # 1. Check if the grok_raw_output.txt file exists and is populated
        if os.path.exists(grok_raw_output_path):
            try:
                with open(grok_raw_output_path, 'r', encoding='utf-8-sig') as f:
                    content = f.read().strip()
                if content:
                    print(f"[GROK SCRAPER] Found pre-populated grok_raw_output.txt at {grok_raw_output_path}. Parsing trends...")
                    grok_trends = self.parse_grok_paste(content)
                    if grok_trends:
                        print(f"[GROK SCRAPER] Successfully loaded {len(grok_trends)} trends from grok_raw_output.txt")
                        return grok_trends
            except Exception as e:
                print(f"[WARNING] Error reading/parsing grok_raw_output.txt: {e}")

        # 2. Query Gemini models directly with search grounding
        api_key = self.secrets.get("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            api_key = os.environ.get("GEMINI_API_KEY")
            
        if not api_key:
            print("[WARNING] Gemini API key not found. Falling back to local static database.")
            return self._get_curated_grok_trends()

        models_to_try = ["gemini-3.5-flash", "gemini-2.5-flash"]
        for model in models_to_try:
            print(f"[LLM] [TREND DISCOVERY] Querying {model} with search grounding for wealth trends...")
            max_retries = 2
            backoff = 2
            for attempt in range(max_retries):
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                    headers = {"Content-Type": "application/json"}
                    payload = {
                        "contents": [{"parts": [{"text": grok_base_prompt}]}],
                        "tools": [{"google_search": {}}]
                    }
                    res = requests.post(url, json=payload, headers=headers, timeout=30)
                        
                    if res.status_code == 200:
                        data = res.json()
                        usage = data.get("usageMetadata", {})
                        try:
                            self.quota.log_gemini_usage(
                                usage.get('promptTokenCount', 0),
                                usage.get('candidatesTokenCount', 0),
                                usage.get('cachedContentTokenCount', 0)
                            )
                        except Exception as usage_err:
                            print(f"[WARNING] Failed to log Gemini usage: {usage_err}")
                        
                        text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                        
                        # Clean markdown wrappers if present
                        if text.startswith("```json"):
                            text = text.split("```json")[1].split("```")[0].strip()
                        elif text.startswith("```"):
                            text = text.split("```")[1].split("```")[0].strip()
                            
                        try:
                            grok_trends = json.loads(text)
                            if isinstance(grok_trends, list) and len(grok_trends) > 0:
                                print(f"[OK] Successfully fetched {len(grok_trends)} trends from {model}!")
                                return grok_trends
                        except Exception as parse_err:
                            print(f"[WARNING] Failed to parse JSON response: {parse_err}. Raw response: {text}")
                    else:
                        print(f"[WARNING] {model} API returned status code {res.status_code}: {res.text}")
                        
                    if res.status_code in [429, 500, 502, 503, 504]:
                        if attempt < max_retries - 1:
                            time.sleep(backoff)
                            backoff *= 2
                            continue
                except Exception as e:
                    print(f"[WARNING] {model} request failed (attempt {attempt+1}): {e}")
                    if attempt < max_retries - 1:
                        time.sleep(backoff)
                        backoff *= 2
                        continue

            print(f"[WARNING] All {model} attempts failed or were unavailable. Trying next model...")

        raise RuntimeError("All Gemini search models failed or were unavailable to fetch trending topics.")

    def discover_trends(self, cookie_string=None, force_scrape=False):
        """Scouts trending topics by querying both Creator videos (Apify) and X.com Grok (Playwright/Fallback)."""
        self.quota.print_quota_dashboard()
        
        # 1. Search creator content in past 48 hours, cluster into micro-topics, and rank
        print("[LLM] [TREND DISCOVERY] Sourcing past 48 hours of content from content creators...")
        videos = []
        try:
            videos, _ = self.scrape_creator_videos(force_scrape=force_scrape)
            if not videos:
                print("[WARNING] [TREND DISCOVERY] No creator videos found in past 48h. Loading mock fallback.")
                videos = self._get_mock_creator_videos()
        except Exception as e:
            print(f"[WARNING] [TREND DISCOVERY] Failed to scrape creator videos: {e}. Using mock fallback.")
            videos = self._get_mock_creator_videos()
            
        print("[LLM] [TREND DISCOVERY] Clustering creator videos into granular micro-topics...")
        creator_trends = self.cluster_and_rank_topics(videos)
        
        # 2. Compile Scanned Creators roster
        print("[LLM] [TREND DISCOVERY] Compiling scanned creators status roster...")
        creators_status = []
        try:
            creators = self.load_creators()
            if not creators:
                from datetime import datetime
                # Fallback roster if creators_db.json is empty
                creators = [{"name": c["name"], "handle": c["yt"], "subscribers": 1500000, "marginal_growth": 500, "last_scraped": datetime.now().isoformat()} for c in CREATORS]
            for c in creators:
                creators_status.append({
                    "name": c.get("name", "Unknown"),
                    "handle": c.get("handle", c.get("yt", "")),
                    "subscribers": c.get("subscribers", 0),
                    "marginal_growth": c.get("marginal_growth", 0),
                    "last_scraped": c.get("last_scraped", "Never")
                })
        except Exception as e:
            print(f"[WARNING] [TREND DISCOVERY] Failed to load creators status: {e}")
            
        # 3. Grok Scouting
        grok_trends = self.fetch_grok_trends()
                
        # Return all compiled scouting data
        return {
            "creator_trends": creator_trends,
            "grok_trends": grok_trends,
            "creators_status": creators_status
        }

    def _get_curated_grok_trends(self):
        """Pre-curated premium 48-hour Grok wealth trends mapping exactly to Harshal's 6 specific niches as of May 29, 2026."""
        return [
            {
                "title": "RBI's Record ₹2.87 Lakh Crore Surplus Transfer – Boost for Fiscal Space and Fixed Income Opportunities",
                "niche": "Wealth Management",
                "why_trending": "The RBI announced a record surplus transfer of ₹2.87 lakh crore to the government for FY26, exceeding prior years and providing a cushion amid Middle East tensions and oil price volatility. This strengthens government finances, potentially influencing bond yields, G-Sec issuance, and liquidity.",
                "virality": 9,
                "hook": "How RBI's mega dividend payout creates fresh opportunities in fixed income and government securities for conservative portfolios—should you reallocate now?"
            },
            {
                "title": "FPI Outflows Cross ₹2.2 Lakh Crore in 2026 – Time for Capital Gains Tax Relief?",
                "niche": "Wealth Management",
                "why_trending": "Massive FPI equity outflows (surpassing all of 2025) amid global uncertainties, rupee pressure, and high taxes have sparked debates on potential cuts to LTCG tax (12.5%) and withholding taxes on bonds/debt. FM Sitharaman signaled openness to stakeholder inputs.",
                "virality": 9,
                "hook": "Are FPI tax tweaks coming? How HNIs and NRIs can optimize equity/debt allocations amid volatility."
            },
            {
                "title": "India's First Rainfall Derivatives Launch – Hedging Monsoon Risks in 2026",
                "niche": "Wealth Management",
                "why_trending": "NCDEX launched RAINMUMBAI (SEBI-approved weather derivatives contract based on Mumbai rainfall) on/around May 29, amid IMD's below-normal monsoon forecast, offering hedging for agri, logistics, and businesses.",
                "virality": 8,
                "hook": "Monsoon hedging goes mainstream—how sophisticated investors can use weather derivatives in diversified portfolios."
            },
            {
                "title": "Patanjali Foods Faces ₹1,353 Cr GST Demand – Lessons for Compliance",
                "niche": "Tax Advisory",
                "why_trending": "The company received a major show-cause notice for FY23 turnover mismatches (SGST/CGST + penalty/interest), highlighting ongoing GST scrutiny on large entities.",
                "virality": 7,
                "hook": "GST notices on the rise: Key compliance checkpoints for businesses and implications for your tax strategy."
            },
            {
                "title": "LIC Q4 Profit Up 23% – Opportunities in Life Insurance and Retirement Products",
                "niche": "Insurance",
                "why_trending": "Strong Q4 results from LIC amid broader insurance sector earnings, coinciding with ongoing focus on long-term savings and protection products.",
                "virality": 7,
                "hook": "LIC's robust performance signals strength in life insurance—reassessing your retirement corpus with participating policies?"
            },
            {
                "title": "Geopolitical Tensions and Market Volatility – Strategic Asset Allocation in Uncertain Times",
                "niche": "Financial Planning",
                "why_trending": "Ongoing Middle East concerns (US-Iran), oil price spikes, and their impact on Indian markets, rupee, and inflation expectations are driving cautious sentiment.",
                "virality": 8,
                "hook": "Oil shocks and global risks: How to rebalance your portfolio for resilience in 2026."
            },
            {
                "title": "Rising Home Loan Demand Amid Rate Stability – Navigating Borrowing Costs",
                "niche": "Borrowing",
                "why_trending": "Discussions around RBI policy continuity, bank lending trends (e.g., SBI results), and real estate borrowing amid economic data releases.",
                "virality": 6,
                "hook": "RBI dividend windfall and stable rates: Is now the window for home loans or LAP refinancing?"
            },
            {
                "title": "NRI Compliance and Tax Optimization in a Volatile Rupee Environment",
                "niche": "Tax Advisory",
                "why_trending": "FPI/rupee pressures, potential outward remittance tweaks, and global tax scrutiny are amplifying NRI-focused discussions.",
                "virality": 7,
                "hook": "Rupee defense and tax changes: Essential NRI compliance moves for 2026."
            },
            {
                "title": "Succession and Legacy Planning Amid Family Business Scrutiny (e.g., Corporate Governance Signals)",
                "niche": "Succession Planning",
                "why_trending": "High-profile corporate updates (e.g., Reliance-related news, board discussions) and broader wealth transfer awareness in uncertain markets.",
                "virality": 5,
                "hook": "Corporate transitions highlight the need for robust wills, trusts, and family governance—securing your legacy."
            },
            {
                "title": "Structured Products and AIFs for Yield in a High-Volatility Market",
                "niche": "Wealth Management",
                "why_trending": "Search for alternatives to traditional equity amid outflows and volatility, plus new products like weather derivatives signaling innovation.",
                "virality": 6,
                "hook": "Beyond mutual funds: How AIFs and structured products can enhance yields while managing downside risks."
            }
        ]

    def parse_grok_paste(self, grok_paste):
        """Parses raw copy-pasted Grok output into structured JSON using Gemini with a regex fallback."""
        print("[LLM] Parsing raw Grok text using Gemini...")
        
        parse_prompt = f"""
You are an expert data parser. Your task is to extract a list of trending financial topics from the following raw text pasted from a Grok chatbot session.

Extract up to 10 topics and format them exactly in the JSON structure below.

---
RAW GROK SESSION TEXT:
{grok_paste}
---

Return strictly valid JSON in this exact structure with no markdown wrapping and no trailing comma. Ensure the "virality" field is a clean integer (1-10):
[
  {{
    "title": "Trend Title",
    "niche": "Wealth Management",
    "why_trending": "Brief explanation of why it is trending (exactly 2-3 lines/sentences detailing the real-world trigger)",
    "virality": 9,
    "hook": "Core content hook/angle"
  }}
]
"""
        api_key = self.secrets.get("GEMINI_API_KEY")
        if api_key and api_key != "your_gemini_api_key_here":
            def query_parse_with_fallback(model_name):
                import time
                max_retries = 3
                backoff = 2
                for attempt in range(max_retries):
                    try:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                        headers = {"Content-Type": "application/json"}
                        payload = {
                            "contents": [{"parts": [{"text": parse_prompt}]}]
                        }
                        res = requests.post(url, json=payload, headers=headers, timeout=20)
                        if res.status_code == 200:
                            return res
                        
                        if res.status_code in [429, 500, 502, 503, 504]:
                            if attempt < max_retries - 1:
                                print(f"[WARNING] Gemini Parser API returned {res.status_code}. Retrying in {backoff}s (attempt {attempt+1}/{max_retries})...")
                                time.sleep(backoff)
                                backoff *= 2
                                continue
                        res.raise_for_status()
                    except requests.exceptions.RequestException as req_err:
                        is_transient = True
                        if hasattr(req_err, 'response') and req_err.response is not None:
                            if req_err.response.status_code not in [429, 500, 502, 503, 504]:
                                is_transient = False
                        if is_transient and attempt < max_retries - 1:
                            print(f"[WARNING] Gemini connection error: {req_err}. Retrying in {backoff}s...")
                            time.sleep(backoff)
                            backoff *= 2
                            continue
                        raise req_err

            try:
                res = query_parse_with_fallback("gemini-3.1-flash-lite")
                res_data = res.json()
                usage = res_data.get("usageMetadata", {})
                try:
                    self.quota.log_gemini_usage(
                        usage.get('promptTokenCount', 0),
                        usage.get('candidatesTokenCount', 0),
                        usage.get('cachedContentTokenCount', 0)
                    )
                except Exception as usage_err:
                    print(f"[WARNING] Failed to log parsing usage: {usage_err}")
                text = res_data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                if text.startswith("```json"):
                    text = text.split("```json")[1].split("```")[0].strip()
                elif text.startswith("```"):
                    text = text.split("```")[1].split("```")[0].strip()
                parsed_json = json.loads(text)
                if isinstance(parsed_json, list) and len(parsed_json) > 0:
                    print(f"[OK] Successfully parsed {len(parsed_json)} topics using Gemini!")
                    return parsed_json
            except Exception as e:
                print(f"[WARNING] Gemini paste parsing failed: {e}. Falling back to regex parser.")
        
        # Regex/Text-based fallback parsing
        return self._regex_parse_grok_paste(grok_paste)

    def _regex_parse_grok_paste(self, grok_paste):
        """Robust fallback text parser for both common Grok output formats."""
        import re
        trends = []
        
        # Check if it looks like Format 2 (with explicit headers like "Trend Title" or "Underlying Niche")
        if "Trend Title" in grok_paste or "Underlying Niche" in grok_paste or "Why it is Trending" in grok_paste:
            # Split by blocks that start with numbers, e.g., "1. " or "2. "
            blocks = re.split(r'\n(?=\d+[\.\)])|\n\n(?=\d+[\.\)])', grok_paste)
            if len(blocks) <= 1:
                # Try splitting by "Trend Title:"
                blocks = re.split(r'\n(?=Trend Title:)', grok_paste)
            
            for block in blocks:
                if not block.strip():
                    continue
                
                title_match = re.search(r'(?:Trend Title|Title)\s*:\s*(.*)', block, re.IGNORECASE)
                niche_match = re.search(r'(?:Underlying Niche|Niche)\s*:\s*(.*)', block, re.IGNORECASE)
                why_match = re.search(r'(?:Why it is Trending|Why Trending|Why it\'s Trending)\s*:\s*(.*)', block, re.IGNORECASE)
                virality_match = re.search(r'(?:Virality Score|Virality)\s*:\s*(?:🔥\s*)?(\d+)', block, re.IGNORECASE)
                hook_match = re.search(r'(?:Core Angle|Content Hook|Hook)\s*:\s*(.*)', block, re.IGNORECASE)
                
                if title_match:
                    title = title_match.group(1).strip()
                    niche = niche_match.group(1).strip() if niche_match else "Wealth Management"
                    why_trending = why_match.group(1).strip() if why_match else "Regulatory shift or market news"
                    
                    # Clean up some common trailing items like URLs or extra parentheses in why_trending
                    why_trending = re.sub(r'\s*(?:youtube\.com|instagram\.com|x\.com|economictimes\.com|indianexpress\.com|timesofindia\.com)\s*\+?\d*', '', why_trending, flags=re.IGNORECASE)
                    # Clean up any trailing bracketed notes
                    why_trending = re.sub(r'\s*\(\s*High:\s*[^)]+\)', '', why_trending, flags=re.IGNORECASE)
                    
                    virality = int(virality_match.group(1)) if virality_match else 7
                    hook = hook_match.group(1).strip() if hook_match else f"Let's unpack the strategic implications of {title}."
                    
                    # Clean quotes around hook
                    hook = hook.strip('"\'')
                    
                    trends.append({
                        "title": title,
                        "niche": niche,
                        "why_trending": why_trending,
                        "virality": virality,
                        "hook": hook
                    })
        
        # Format 1: Simpler block structure (e.g. Niche / 🔥 9/10 / Title / Description)
        if not trends:
            # Let's clean the text and split into blocks by double newlines or similar
            blocks = re.split(r'\n\n+', grok_paste)
            current_niche = None
            current_virality = None
            
            for block in blocks:
                lines = [line.strip() for line in block.split('\n') if line.strip()]
                if not lines:
                    continue
                
                # Check if this line is a niche
                niches = ["Wealth Management", "Insurance", "Tax Advisory", "Financial Planning", "Borrowing", "Succession Planning"]
                matched_niche = next((n for n in niches if n.lower() in lines[0].lower()), None)
                
                # Check for virality line (e.g., 🔥 9/10 or just 9/10)
                virality_match = re.search(r'(?:🔥\s*)?(\d+)/10', block)
                
                if matched_niche and virality_match:
                    current_niche = matched_niche
                    current_virality = int(virality_match.group(1))
                    
                    # The next line is usually the title, and the one after is description
                    # Let's find lines that don't match niche or virality
                    other_lines = [l for l in lines if l != matched_niche and not re.search(r'(\d+)/10', l)]
                    if len(other_lines) >= 2:
                        title = other_lines[0]
                        why_trending = " ".join(other_lines[1:])
                        hook = f"Unpacking the massive impact of {title}—what you need to know now."
                        trends.append({
                            "title": title,
                            "niche": current_niche,
                            "why_trending": why_trending,
                            "virality": current_virality,
                            "hook": hook
                        })
                elif len(lines) >= 2:
                    # Generic block parsing
                    # Let's try to extract numbers or list styles
                    title = lines[0]
                    # Clean leading numbers if any
                    title = re.sub(r'^\d+[\.\)\s]+', '', title).strip()
                    why_trending = " ".join(lines[1:])
                    trends.append({
                        "title": title,
                        "niche": "Wealth Management",
                        "why_trending": why_trending,
                        "virality": 7,
                        "hook": f"What does {title} mean for your personal wealth strategy?"
                    })
                    
        # Filter duplicates or empty items
        unique_trends = []
        seen_titles = set()
        for t in trends:
            if t.get("title") and t.get("title") not in seen_titles:
                seen_titles.add(t["title"])
                
                # Clean up any trailing niche descriptors in titles
                clean_title = re.sub(r'\s*\(.*\)$', '', t["title"]).strip()
                t["title"] = clean_title
                
                # Ensure niche is a clean single word/phrase
                if "(" in t["niche"]:
                    t["niche"] = t["niche"].split("(")[0].strip()
                
                unique_trends.append(t)
                
        # If still empty, return fallback trends
        if not unique_trends:
            print("[WARNING] Regex parsing found 0 topics. Falling back to pre-curated dockets.")
            return self._get_curated_grok_trends()
            
        print(f"[OK] Successfully parsed {len(unique_trends)} topics using robust Regex Fallback!")
        return unique_trends

    def _run_apify_scouting(self, apify_key):
        """Uses official apify-client to query recent videos of benchmarked creators."""
        from apify_client import ApifyClient
        client = ApifyClient(apify_key)
        
        if not self.quota.check_apify_allowance():
            print("[WARNING] Apify allowance reached safety limit! Skipping live scouting.")
            return []
            
        # Pick 3 prominent creators to benchmark each week to keep it lightweight and cost-efficient
        # This acts as a smart sample so we never blow past the free tier
        import random
        sampled_creators = random.sample([c for c in CREATORS if c["yt"] is not None], 3)
        creator_names = [c["name"] for c in sampled_creators]
        print(f"Scouting creators: {', '.join(creator_names)}")
        
        yt_urls = [f"https://www.youtube.com/{c['yt']}/shorts" for c in sampled_creators if c["yt"] is not None]
        
        start_urls = [{"url": url} for url in yt_urls]
        run_input = {
            "startUrls": start_urls,
            "maxResults": 3, # Just fetch latest 3 videos for sample
            "maxResultsShorts": 3
        }
        
        # Call YouTube Scraper Actor
        run = client.actor("streamers/youtube-scraper").call(run_input=run_input, memory_mbytes=2048)
        try:
            self.quota.log_apify_run(0.12)
        except Exception as q_err:
            print(f"[WARNING] Failed to log Apify run: {q_err}")
        
        scouted_data = []
        ds_id = self._get_dataset_id(run)
        if ds_id:
            for item in client.dataset(ds_id).iterate_items():
                scouted_data.append({
                    "creator": item.get("channelName", "Unknown Creator"),
                    "title": item.get("title", "No Title"),
                    "url": item.get("url", ""),
                    "views": item.get("viewCount", 0),
                    "type": "Short" if "/shorts/" in item.get("url", "") else "Video",
                    "source": "Apify YouTube Scraper"
                })
        else:
            print("  [WARNING] YouTube scout dataset ID not resolved.")
            
        return scouted_data

    def _get_dataset_id(self, run_obj):
        if isinstance(run_obj, dict):
            return run_obj.get("defaultDatasetId")
        if hasattr(run_obj, "get"):
            return run_obj.get("defaultDatasetId")
        for attr in ["default_dataset_id", "defaultDatasetId"]:
            if hasattr(run_obj, attr):
                return getattr(run_obj, attr)
        return None

    def _run_tavily_failover(self):
        """Queries Tavily targeting specific domains to get high-quality news and SEBI updates."""
        tavily_key = self.secrets.get("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            print("[WARNING] Warning: Tavily API key is missing. Using local mock trend database.")
            return self._get_mock_trends()

        print("[SEARCH] Scanning Tavily for Indian Finance & SEBI Updates...")
        
        # Restrict domains to avoid noise
        search_queries = [
            "site:sebi.gov.in circulars regulations 2026",
            "site:moneycontrol.com trending mutual funds taxation India",
            "site:livemint.com mutual funds SEBI tax updates India",
            "site:economictimes.indiatimes.com mutual funds SEBI wealth tax news India"
        ]
        
        scouted_data = []
        for query in search_queries:
            if not self.quota.check_tavily_allowance():
                print("[WARNING] Tavily allowance reached safety limit!")
                break
                
            try:
                # Direct REST call to save imports/overhead
                headers = {"Content-Type": "application/json"}
                payload = {
                    "api_key": tavily_key,
                    "query": query,
                    "search_depth": "basic",
                    "max_results": 3
                }
                response = requests.post("https://api.tavily.com/search", headers=headers, json=payload, timeout=10)
                self.quota.log_tavily_query()
                
                if response.status_code == 200:
                    results = response.json().get("results", [])
                    for res in results:
                        scouted_data.append({
                            "creator": "Official / Press",
                            "title": res.get("title", "No Title"),
                            "url": res.get("url", ""),
                            "snippet": res.get("content", ""),
                            "source": "Tavily Search Failover"
                        })
            except Exception as e:
                print(f"[WARNING] Tavily search failed: {e}")
                
        if not scouted_data:
            return self._get_mock_trends()
            
        return scouted_data

    def _get_mock_trends(self):
        """Safe fallback static database of Indian wealth trends for offline/no-API-key testing."""
        return [
            {
                "creator": "Markets by Zerodha",
                "title": "Mutual Fund Taxation Changes — Old vs New Tax Regimes",
                "url": "https://www.youtube.com/watch?mock1",
                "snippet": "Detailed review of how long-term capital gains tax (LTCG) on mutual funds has changed.",
                "source": "Mozno Mock Trend Database"
            },
            {
                "creator": "Think School",
                "title": "The Real Estate Crisis in Indian Metros (2026)",
                "url": "https://www.youtube.com/watch?mock2",
                "snippet": "Why affordable housing inventory is dropping while luxury housing sales hit record highs.",
                "source": "Mozno Mock Trend Database"
            },
            {
                "creator": "Sharan Hegde",
                "title": "SEBI's New Crackdown on F&O (Futures & Options) Retail Trading",
                "url": "https://www.youtube.com/watch?mock3",
                "snippet": "New guidelines from SEBI restricting retail leverage in F&O options segments.",
                "source": "Mozno Mock Trend Database"
            }
        ]

    MOCK_CREATOR_METRICS = {
        "@anantladha1234": {"subscribers": 350000, "marginal_growth": 1200},
        "@anushkarathod98": {"subscribers": 800000, "marginal_growth": 4000},
        "@assetyogi": {"subscribers": 3500000, "marginal_growth": 15000},
        "@brahmikapasi": {"subscribers": 150000, "marginal_growth": 600},
        "@cabhagyashreethakkar": {"subscribers": 120000, "marginal_growth": 500},
        "@carachanaranade": {"subscribers": 4500000, "marginal_growth": 20000},
        "@casakchijain": {"subscribers": 200000, "marginal_growth": 800},
        "@casarthakahuja": {"subscribers": 400000, "marginal_growth": 1500},
        "@nehanagar": {"subscribers": 1800000, "marginal_growth": 8000},
        "@poojapatelcfp": {"subscribers": 100000, "marginal_growth": 400},
        "@rajshamani": {"subscribers": 2500000, "marginal_growth": 12000},
        "@financewithsharan": {"subscribers": 2800000, "marginal_growth": 14000},
        "@nidhinagori29": {"subscribers": 300000, "marginal_growth": 1000},
        "@ThinkSchool": {"subscribers": 2200000, "marginal_growth": 10000},
        "@ThinkSchool_Hindi": {"subscribers": 800000, "marginal_growth": 3500},
        "@marketsbyzerodha": {"subscribers": 600000, "marginal_growth": 2500},
        "@marketsbyzerodhaindi": {"subscribers": 600000, "marginal_growth": 2500},
        "@finshotstv": {"subscribers": 350000, "marginal_growth": 1500},
        "@LabourLawAdvisor": {"subscribers": 4000000, "marginal_growth": 18000},
        "@marketswithjayant": {"subscribers": 180000, "marginal_growth": 800},
        "@KirtanAShah": {"subscribers": 150000, "marginal_growth": 600}
    }

    def _backfill_creator_metrics(self, creators):
        from datetime import datetime
        now_iso = datetime.now().isoformat()
        updated = False
        for c in creators:
            handle = c.get("handle")
            metrics = self.MOCK_CREATOR_METRICS.get(handle)
            if metrics:
                if c.get("subscribers") is None:
                    c["subscribers"] = metrics["subscribers"]
                    updated = True
                if c.get("marginal_growth") is None:
                    c["marginal_growth"] = metrics["marginal_growth"]
                    updated = True
                if c.get("last_scraped") is None:
                    c["last_scraped"] = now_iso
                    updated = True
                if not c.get("subscribers_history"):
                    c["subscribers_history"] = [{"timestamp": now_iso, "subscribers": metrics["subscribers"]}]
                    updated = True
        if updated:
            self.save_creators(creators)

    def _is_creator_match(self, creator, item):
        c_name = creator.get("name", "").lower()
        item_c_name = item.get("channelName", "").lower()
        
        # Exact channel name match
        if c_name and item_c_name and c_name == item_c_name:
            return True
            
        # Handle match in username or channel URL
        handle_clean = creator.get("handle", "").lower().replace("@", "")
        item_username = item.get("channelUsername", "").lower()
        item_channel_url = item.get("channelUrl", "").lower()
        if handle_clean:
            if handle_clean in item_username or handle_clean in item_channel_url:
                return True
                
        # Substring name match (e.g., "Think School" in "Think School Hindi")
        if c_name and item_c_name:
            if c_name in item_c_name or item_c_name in c_name:
                return True
                
        # Fallback to query URL matching (without @)
        from_url = item.get("fromYTUrl", "").lower()
        if handle_clean and handle_clean in from_url:
            return True
            
        return False

    def load_creators(self):
        """Loads creators roster from creators_db.json."""
        config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        db_path = os.path.join(config_dir, 'creators_db.json')
        if os.path.exists(db_path):
            try:
                with open(db_path, 'r', encoding='utf-8') as f:
                    creators = json.load(f)
                    self._backfill_creator_metrics(creators)
                    return creators
            except Exception as e:
                print(f"[WARNING] Failed to read creators_db.json: {e}")
        return []

    def save_creators(self, creators):
        """Saves creators roster to creators_db.json."""
        config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        db_path = os.path.join(config_dir, 'creators_db.json')
        try:
            with open(db_path, 'w', encoding='utf-8') as f:
                json.dump(creators, f, indent=2)
        except Exception as e:
            print(f"[WARNING] Failed to write creators_db.json: {e}")

    def query_gemini(self, prompt, system_instruction=""):
        """Utility to query Gemini 2.5 Flash from TrendDiscovery."""
        api_key = self.secrets.get("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            return None
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        if system_instruction:
            payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent?key={api_key}"
        try:
            res = requests.post(url, json=payload, headers=headers, timeout=30)
            if res.status_code == 200:
                data = res.json()
                usage = data.get("usageMetadata", {})
                try:
                    self.quota.log_gemini_usage(
                        usage.get('promptTokenCount', 0),
                        usage.get('candidatesTokenCount', 0),
                        usage.get('cachedContentTokenCount', 0)
                    )
                except Exception as usage_err:
                    print(f"[WARNING] Failed to log query_gemini usage: {usage_err}")
                text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                return text
        except Exception as e:
            print(f"[WARNING] Gemini request in TrendDiscovery failed: {e}")
        return None

    def scrape_creator_videos(self, force_scrape=False):
        """Scrapes recent videos from enabled creators using Apify YouTube Scraper, with 12h caching."""
        creators = self.load_creators()
        enabled_creators = [c for c in creators if c.get("enabled", True)]
        if not enabled_creators:
            print("[WARNING] No creators enabled for scraping.")
            return [], creators

        # Check cache
        config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        cache_path = os.path.join(config_dir, 'cached_creator_videos.json')
        from datetime import datetime, timedelta
        
        cache_data = None
        if os.path.exists(cache_path):
            try:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
            except Exception as ce:
                print(f"[WARNING] Failed to read cached creator videos: {ce}")

        if cache_data and "timestamp" in cache_data and "videos" in cache_data:
            try:
                cache_ts = datetime.fromisoformat(cache_data["timestamp"])
                if not force_scrape and (datetime.now() - cache_ts < timedelta(hours=12)):
                    print(f"[APIFY] Using cached creator videos from last 12 hours (scraped at {cache_data['timestamp']}) to save credits.")
                    return cache_data["videos"], creators
            except Exception as te:
                print(f"[WARNING] Failed to parse cache timestamp: {te}")

        apify_key = self.secrets.get("APIFY_API_KEY")
        if not apify_key or apify_key == "your_apify_api_key_here":
            print("[WARNING] Apify API key is missing. Using local mock/cached data.")
            if cache_data and "videos" in cache_data:
                return cache_data["videos"], creators
            return self._get_mock_creator_videos(), creators

        from apify_client import ApifyClient
        client = ApifyClient(apify_key)
        
        if not self.quota.check_apify_allowance():
            print("[WARNING] Apify allowance reached safety limit! Using local mock/cached data.")
            if cache_data and "videos" in cache_data:
                return cache_data["videos"], creators
            return self._get_mock_creator_videos(), creators

        yt_urls = []
        for c in enabled_creators:
            url = c.get("youtube_url", "")
            if not url and c.get("handle"):
                url = f"https://www.youtube.com/{c['handle']}/shorts"
            if url:
                url_base = url.replace("/videos", "").rstrip("/")
                if not url_base.endswith("/shorts"):
                    url = url_base + "/shorts"
                else:
                    url = url_base
                yt_urls.append(url)

        if not yt_urls:
            print("[WARNING] No valid YouTube URLs found.")
            return [], creators

        print(f"[APIFY] Scraping {len(yt_urls)} creators for Shorts (maxResultsShorts=3)...")
        start_urls = [{"url": url} for url in yt_urls]
        run_input = {
            "startUrls": start_urls,
            "maxResults": 0,
            "maxResultsShorts": 3
        }

        try:
            run = client.actor("streamers/youtube-scraper").call(run_input=run_input, memory_mbytes=2048)
            try:
                self.quota.log_apify_run(0.12)
            except Exception as q_err:
                print(f"[WARNING] Failed to log Apify run: {q_err}")
            dataset_id = self._get_dataset_id(run)
            if not dataset_id:
                print("[WARNING] Apify run did not return a valid dataset ID.")
                if cache_data and "videos" in cache_data:
                    return cache_data["videos"], creators
                return [], creators

            items = list(client.dataset(dataset_id).iterate_items())
            print(f"[APIFY] Scraped {len(items)} items total.")
            
            from datetime import datetime, timezone
            now_iso = datetime.now().isoformat()
            
            creator_subs = {}
            for item in items:
                subscribers = item.get("numberOfSubscribers")
                if subscribers is not None:
                    for c in enabled_creators:
                        if self._is_creator_match(c, item):
                            creator_subs[c["handle"]] = int(subscribers)
                            break

            for c in creators:
                if c["handle"] in creator_subs:
                    F_new = creator_subs[c["handle"]]
                    F_old = c.get("subscribers")
                    
                    if F_old is not None:
                        M = F_new - F_old
                        if M < 0:
                            M = 0
                        if M == 0:
                            M = max(100, int(0.0005 * F_new))
                    else:
                        M = max(100, int(0.0005 * F_new))
                        
                    c["subscribers"] = F_new
                    c["marginal_growth"] = M
                    c["last_scraped"] = now_iso
                    
                    history = c.get("subscribers_history", [])
                    history.append({"timestamp": now_iso, "subscribers": F_new})
                    c["subscribers_history"] = history[-10:]

            self.save_creators(creators)

            scouted_videos = []
            for item in items:
                # Ensure it is a Short
                url_lower = item.get("url", "").lower()
                if "/shorts/" not in url_lower:
                    continue

                date_str = item.get("date")
                if not date_str:
                    continue
                    
                video_date = self._parse_iso_date(date_str)
                if not video_date:
                    continue
                    
                now_utc = datetime.now(timezone.utc)
                diff = now_utc - video_date
                if diff.total_seconds() > 48 * 3600:
                    continue

                creator_match = None
                for c in creators:
                    if self._is_creator_match(c, item):
                        creator_match = c
                        break

                if not creator_match:
                    continue

                scouted_videos.append({
                    "title": item.get("title", "No Title"),
                    "url": item.get("url", ""),
                    "creator_name": creator_match["name"],
                    "handle": creator_match["handle"],
                    "views": int(item.get("viewCount", 0)),
                    "likes": int(item.get("likes", 0)),
                    "comments": int(item.get("commentsCount", 0)),
                    "followers": creator_match.get("subscribers") or 100000,
                    "marginal_growth": creator_match.get("marginal_growth") or 500,
                    "date": date_str,
                    "duration": item.get("duration", ""),
                    "description": item.get("description") or item.get("title") or "No description available."
                })

            print(f"[APIFY] Filtered {len(scouted_videos)} videos within the past 48 hours.")
            
            # Save competitor videos to scraped_trends_db.json
            try:
                db_trends = {"videos": [], "topics": []}
                if os.path.exists(self.trends_db_path):
                    with open(self.trends_db_path, 'r', encoding='utf-8') as f_db:
                        db_trends = json.load(f_db)
                
                existing_urls = {v.get("url") for v in db_trends.get("videos", []) if v.get("url")}
                for v in scouted_videos:
                    if v.get("url") not in existing_urls:
                        db_trends.setdefault("videos", []).append(v)
                
                if len(db_trends["videos"]) > 100:
                    db_trends["videos"] = db_trends["videos"][-100:]
                    
                with open(self.trends_db_path, 'w', encoding='utf-8') as f_db_w:
                    json.dump(db_trends, f_db_w, indent=2)
                print(f"[APIFY] Persisted {len(scouted_videos)} competitor videos to scraped_trends_db.json")
            except Exception as db_err:
                print(f"[WARNING] Failed to persist competitor videos: {db_err}")

            # Cache successfully scraped videos
            try:
                with open(cache_path, 'w', encoding='utf-8') as f:
                    json.dump({
                        "timestamp": datetime.now().isoformat(),
                        "videos": scouted_videos
                    }, f, indent=2)
                print(f"[APIFY] Successfully cached {len(scouted_videos)} videos to {cache_path}")
            except Exception as write_err:
                print(f"[WARNING] Failed to write cached creator videos: {write_err}")

            return scouted_videos, creators
        except Exception as e:
            print(f"[WARNING] Apify YouTube scraping failed: {e}")
            if cache_data and "videos" in cache_data:
                print("[APIFY] Returning fallback older cached creator videos.")
                return cache_data["videos"], creators
            return self._get_mock_creator_videos(), creators

    def _parse_iso_date(self, date_str):
        from datetime import datetime, timezone
        try:
            clean_str = date_str.replace("Z", "+00:00")
            return datetime.fromisoformat(clean_str)
        except Exception:
            try:
                return datetime.strptime(date_str.split(".")[0], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            except Exception:
                return None

    def _get_mock_creator_videos(self):
        """Generates realistic mock video list for past 48h for testing."""
        from datetime import datetime, timedelta, timezone
        now_iso = datetime.now(timezone.utc).isoformat()
        yesterday_iso = (datetime.now(timezone.utc) - timedelta(hours=20)).isoformat()
        
        return [
            {
                "title": "Income Tax Planning Guide 2026: Save lakhs before deadline!",
                "url": "https://www.youtube.com/shorts/mock_v1",
                "creator_name": "Sharan Hegde",
                "handle": "@financewithsharan",
                "views": 780000,
                "likes": 2500,
                "comments": 385,
                "followers": 1000000,
                "marginal_growth": 500,
                "date": yesterday_iso,
                "duration": "00:10:12",
                "description": "A comprehensive guide on section 80C, 80D tax deductions, ELSS mutual funds, and smart income tax hacks to save maximum tax before the filing deadline."
            },
            {
                "title": "GST New Circular Explained: Direct impact on freelancers & SMEs",
                "url": "https://www.youtube.com/shorts/mock_v2",
                "creator_name": "CA Rachana Ranade",
                "handle": "@carachanaranade",
                "views": 950000,
                "likes": 3850,
                "comments": 348,
                "followers": 1500000,
                "marginal_growth": 250,
                "date": yesterday_iso,
                "duration": "00:15:30",
                "description": "Decoding the latest GST Council circular on input tax credit matching, automated notices for mismatches, and compliance rules for SMEs and independent freelancers."
            },
            {
                "title": "How to make a legally binding Will in India - Step by Step",
                "url": "https://www.youtube.com/shorts/mock_v3",
                "creator_name": "Asset Yogi",
                "handle": "@assetyogi",
                "views": 25000,
                "likes": 37,
                "comments": 24,
                "followers": 500000,
                "marginal_growth": 350,
                "date": now_iso,
                "duration": "00:08:45",
                "description": "Step by step process to write a Will without a lawyer. Explaining witnesses, registration, and executor roles to ensure hassle-free legacy transfer."
            },
            {
                "title": "Why SEBI is changing the rules for Income Tax deductions",
                "url": "https://www.youtube.com/shorts/mock_v4",
                "creator_name": "Markets by Zerodha",
                "handle": "@marketsbyzerodhaindi",
                "views": 36000,
                "likes": 845,
                "comments": 21,
                "followers": 250000,
                "marginal_growth": 100,
                "date": now_iso,
                "duration": "00:12:15",
                "description": "Analyzing SEBI's proposals to modify the tax structures of PMS (Portfolio Management Services) and Mutual Funds, explaining what it means for retail investments."
            },
            {
                "title": "Stock Market Correction or Crash? What you should do with your SIPs",
                "url": "https://www.youtube.com/shorts/mock_v5",
                "creator_name": "Anant Ladha",
                "handle": "@anantladha1234",
                "views": 4400,
                "likes": 95,
                "comments": 6,
                "followers": 50000,
                "marginal_growth": 50,
                "date": yesterday_iso,
                "duration": "00:14:05",
                "description": "Is it time to pause your equity mutual fund SIPs? Analysis of historical market corrections and why staying invested yields the best long-term compounding."
            }
        ]

    def calculate_matrix_for_videos(self, videos):
        """Computes View, Like, and Comment Marginal Increases for each video."""
        for v in videos:
            V = v.get("views", 0)
            L = v.get("likes", 0)
            C = v.get("comments", 0)
            F = v.get("followers", 100000)
            M = v.get("marginal_growth", 500)
            
            if F <= 0:
                F = 100000
                
            v["view_marginal"] = round((V * M / F) * 100, 2)
            v["like_marginal"] = round((L * V * M / (F ** 2)) * 10000, 2)
            v["comment_marginal"] = round((C * V * M / (F ** 2)) * 2500, 2)
            
        return videos

    def _get_mock_clustering(self, videos):
        """Mock clustering in case LLM is offline or fails."""
        topics = [
            {
                "topic_title": "FY 2025-26 Income Tax Planning & Maximizing Deductions",
                "description": "Exhaustive guides and strategies on optimizing income tax savings before filing deadlines.",
                "creators_conveyed": "Creators are focusing on ELSS, Section 80C/80D optimizations, and recommend that HNIs restructure their salary structures to maximize tax exemptions.",
                "video_ids": []
            },
            {
                "topic_title": "GST Circular Compliance & Show-Cause Mismatches",
                "description": "Decoded updates on the latest GST notices, SGST/CGST filing requirements, and compliance checks.",
                "creators_conveyed": "Creators are emphasizing the risk of GST demand notices due to input tax credit mismatches and warning businesses to conduct thorough audits.",
                "video_ids": []
            },
            {
                "topic_title": "Legally Binding Wills & Succession Legacy Structures",
                "description": "Step-by-step estate planning, trust formations, and wealth transfer setups for Indian investors.",
                "creators_conveyed": "Creators are discussing estate inheritance issues and advising viewers to draft a registered Will or create a Private Family Trust early to avoid litigations.",
                "video_ids": []
            }
        ]
        
        for idx, v in enumerate(videos):
            title = v["title"].lower()
            if "tax" in title or "income" in title or "sebi" in title or "deduction" in title:
                topics[0]["video_ids"].append(idx)
            elif "gst" in title or "circular" in title or "compliance" in title:
                topics[1]["video_ids"].append(idx)
            else:
                topics[2]["video_ids"].append(idx)
                
        return [t for t in topics if t["video_ids"]]

    def cluster_and_rank_topics(self, videos):
        """Dynamic clustering and ranking of topics in Python."""
        if not videos:
            return []

        self.calculate_matrix_for_videos(videos)

        raw_clusters = None
        simplified_list = [{"id": idx, "title": v["title"], "creator": v["creator_name"]} for idx, v in enumerate(videos)]
        prompt = f"""
Analyze the following videos and group them into logical, highly specific micro-topics based on their content. 
DO NOT group videos into broad categories like "Income Tax", "Mutual Funds", "GST", or "Financial Planning". 
Group videos together ONLY if they are discussing the EXACT same specific real-world event, news, policy change, or topic (e.g., "SEBI Consultation on F&O margin limits" or "Senior citizen health insurance GST rate cut").
If a video does not share an exact specific topic overlap with other videos, keep it as its own individual topic. 
Return ONLY a valid JSON array of objects. Do not include markdown formatting or quotes around JSON.

VIDEOS:
{json.dumps(simplified_list, indent=2)}

JSON Format:
[
  {{
    "topic_title": "Highly Specific Micro-Topic (e.g. RBI ₹2.87 Lakh Cr Surplus Transfer)",
    "description": "Granular explanation of this specific trending topic.",
    "creators_conveyed": "Detailed summary explaining exactly what the content creators are trying to convey (key arguments, viewpoints, and stance).",
    "video_ids": [0, 2]
  }}
]
"""
        response_text = self.query_gemini(prompt)
        if response_text:
            try:
                clean_text = response_text
                if "```json" in clean_text:
                    clean_text = clean_text.split("```json")[1].split("```")[0].strip()
                elif "```" in clean_text:
                    clean_text = clean_text.split("```")[1].split("```")[0].strip()
                raw_clusters = json.loads(clean_text)
            except Exception as e:
                print(f"[WARNING] Failed to parse Gemini clustering: {e}. Falling back to mock clustering.")

        if not raw_clusters:
            raw_clusters = self._get_mock_clustering(videos)

        topics = []
        for item in raw_clusters:
            topic_title = item.get("topic_title", "General Topic")
            description = item.get("description", "Trending discussions.")
            creators_conveyed = item.get("creators_conveyed", "Creators are discussing this specific market event.")
            video_ids = item.get("video_ids", [])
            
            topic_videos = []
            sum_view_marginal = 0.0
            sum_like_marginal = 0.0
            sum_comment_marginal = 0.0
            sum_follower_growth = 0.0
            
            for vid_id in video_ids:
                if 0 <= vid_id < len(videos):
                    v = videos[vid_id]
                    topic_videos.append(v)
                    sum_view_marginal += v["view_marginal"]
                    sum_like_marginal += v["like_marginal"]
                    sum_comment_marginal += v["comment_marginal"]
                    sum_follower_growth += v["marginal_growth"]
                    
            if not topic_videos:
                continue
                
            topics.append({
                "topic_title": topic_title,
                "description": description,
                "creators_conveyed": creators_conveyed,
                "videos": topic_videos,
                "sum_view_marginal": round(sum_view_marginal, 2),
                "sum_like_marginal": round(sum_like_marginal, 2),
                "sum_comment_marginal": round(sum_comment_marginal, 2),
                "sum_follower_growth": round(sum_follower_growth, 2),
                "rank_follower_growth": 1,
                "rank_view_marginal": 1,
                "rank_like_marginal": 1,
                "total_ranking": 3
            })

        if not topics:
            return []

        def assign_ranks(items, key, reverse=True):
            sorted_items = sorted(items, key=lambda x: x[key], reverse=reverse)
            ranks = {}
            for idx, item in enumerate(sorted_items):
                val = item[key]
                if val not in ranks:
                    ranks[val] = idx + 1
            return ranks

        follower_ranks = assign_ranks(topics, "sum_follower_growth")
        view_ranks = assign_ranks(topics, "sum_view_marginal")
        like_ranks = assign_ranks(topics, "sum_like_marginal")

        for t in topics:
            t["rank_follower_growth"] = follower_ranks[t["sum_follower_growth"]]
            t["rank_view_marginal"] = view_ranks[t["sum_view_marginal"]]
            t["rank_like_marginal"] = like_ranks[t["sum_like_marginal"]]
            t["total_ranking"] = t["rank_follower_growth"] + t["rank_view_marginal"] + t["rank_like_marginal"]

        topics.sort(key=lambda x: x["total_ranking"])

        # Persist ranked topics to scraped_trends_db.json
        try:
            from datetime import datetime
            db_trends = {"videos": [], "topics": []}
            if os.path.exists(self.trends_db_path):
                with open(self.trends_db_path, 'r', encoding='utf-8') as f_db:
                    db_trends = json.load(f_db)
            
            db_topics = []
            for t in topics:
                db_topics.append({
                    "topic_title": t["topic_title"],
                    "description": t["description"],
                    "creators_conveyed": t["creators_conveyed"],
                    "sum_view_marginal": t["sum_view_marginal"],
                    "sum_like_marginal": t["sum_like_marginal"],
                    "sum_comment_marginal": t["sum_comment_marginal"],
                    "sum_follower_growth": t["sum_follower_growth"],
                    "total_ranking": t["total_ranking"],
                    "timestamp": datetime.now().isoformat()
                })
            db_trends["topics"] = db_topics
            
            with open(self.trends_db_path, 'w', encoding='utf-8') as f_db_w:
                json.dump(db_trends, f_db_w, indent=2)
            print(f"[OK] Persisted {len(topics)} clustered topics to scraped_trends_db.json")
        except Exception as db_err:
            print(f"[WARNING] Failed to persist clustered topics: {db_err}")

        return topics

    def scout_creator_trends(self, use_mock_fallback=True, run_grok=True, force_scrape=False):
        """Runs the end-to-end dynamic creator sourcing and ranking pipeline, including Grok trend scraping."""
        videos, creators = self.scrape_creator_videos(force_scrape=force_scrape)
        is_mocked = False
        if not videos and use_mock_fallback:
            print("[INFO] No videos found in the last 48 hours. Loading mock data for demonstration.")
            videos = self._get_mock_creator_videos()
            is_mocked = True
        ranked_topics = self.cluster_and_rank_topics(videos)
        
        grok_trends = []
        if run_grok:
            try:
                grok_trends = self.fetch_grok_trends()
            except Exception as e:
                print(f"[WARNING] Grok query failed: {e}")
                grok_trends = self._get_curated_grok_trends()
        else:
            grok_trends = self._get_curated_grok_trends()

        return {
            "topics": ranked_topics,
            "grok_trends": grok_trends,
            "videos": videos,
            "creators": creators,
            "is_mocked": is_mocked
        }

if __name__ == "__main__":
    td = TrendDiscovery()
    res = td.scout_creator_trends()
    print(f"Scouted {len(res['videos'])} videos. Grouped into {len(res['topics'])} topics:")
    for t in res["topics"]:
        print(f"\n[TOPIC] {t['topic_title']} (Total Rank: {t['total_ranking']})")
        print(f"   Sum View Marginal: {t['sum_view_marginal']}")
        print(f"   Sum Like Marginal: {t['sum_like_marginal']}")
        for v in t["videos"]:
            print(f"   - {v['creator_name']}: {v['title']}")
