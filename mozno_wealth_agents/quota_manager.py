import os
import json
from datetime import datetime

class QuotaManager:
    """
    Manages API usage metrics locally to guarantee 100% free operation
    by staying within Apify ($5.00/mo) and Tavily (1,000 queries/mo) limits.
    """
    def __init__(self, config_dir=None):
        if config_dir is None:
            # Default to the sibling config directory
            self.config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        else:
            self.config_dir = config_dir
            
        self.stats_file = os.path.join(self.config_dir, 'usage_stats.json')
        self._ensure_stats_file()
        self.data = self._load_stats()
        self._backfill_defaults()
        self._check_month_reset()

    def _ensure_stats_file(self):
        os.makedirs(self.config_dir, exist_ok=True)
        if not os.path.exists(self.stats_file):
            default_data = {
                "current_month": datetime.now().strftime("%Y-%m"),
                "apify_spent": 0.0,
                "tavily_queries": 0,
                "gemini_prompt_tokens": 0,
                "gemini_candidates_tokens": 0,
                "gemini_cached_tokens": 0,
                "gemini_cost_usd": 0.0,
                "gemini_saved_usd": 0.0
            }
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, indent=2)

    def _load_stats(self):
        try:
            with open(self.stats_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {
                "current_month": datetime.now().strftime("%Y-%m"),
                "apify_spent": 0.0,
                "tavily_queries": 0,
                "gemini_prompt_tokens": 0,
                "gemini_candidates_tokens": 0,
                "gemini_cached_tokens": 0,
                "gemini_cost_usd": 0.0,
                "gemini_saved_usd": 0.0
            }

    def _backfill_defaults(self):
        defaults = {
            "apify_spent": 0.0,
            "tavily_queries": 0,
            "gemini_prompt_tokens": 0,
            "gemini_candidates_tokens": 0,
            "gemini_cached_tokens": 0,
            "gemini_cost_usd": 0.0,
            "gemini_saved_usd": 0.0
        }
        updated = False
        for k, v in defaults.items():
            if k not in self.data:
                self.data[k] = v
                updated = True
        if updated:
            self._save_stats()

    def _save_stats(self):
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"[WARNING] Warning: Failed to save usage stats locally: {e}")

    def _check_month_reset(self):
        now_month = datetime.now().strftime("%Y-%m")
        if self.data.get("current_month") != now_month:
            print(f"[RESET] New month detected ({now_month}). Resetting usage quotas.")
            self.data["current_month"] = now_month
            self.data["apify_spent"] = 0.0
            self.data["tavily_queries"] = 0
            self.data["gemini_prompt_tokens"] = 0
            self.data["gemini_candidates_tokens"] = 0
            self.data["gemini_cached_tokens"] = 0
            self.data["gemini_cost_usd"] = 0.0
            self.data["gemini_saved_usd"] = 0.0
            self._save_stats()

    def log_gemini_usage(self, prompt_tokens, candidates_tokens, cached_tokens):
        """
        Logs Gemini token usage metrics and estimates cost savings.
        Calculates pricing using Google's standard Gemini 1.5 Pro pricing:
        - Prompt tokens (excluding cached): $1.25 per 1,000,000 tokens
        - Cached tokens (90% discount): $0.125 per 1,000,000 tokens
        - Candidate output tokens: $5.00 per 1,000,000 tokens
        """
        cost = (prompt_tokens * 1.25 + cached_tokens * 0.125 + candidates_tokens * 5.00) / 1000000.0
        saved = (cached_tokens * 1.125) / 1000000.0
        
        self.data["gemini_prompt_tokens"] = self.data.get("gemini_prompt_tokens", 0) + prompt_tokens
        self.data["gemini_candidates_tokens"] = self.data.get("gemini_candidates_tokens", 0) + candidates_tokens
        self.data["gemini_cached_tokens"] = self.data.get("gemini_cached_tokens", 0) + cached_tokens
        self.data["gemini_cost_usd"] = round(self.data.get("gemini_cost_usd", 0.0) + cost, 6)
        self.data["gemini_saved_usd"] = round(self.data.get("gemini_saved_usd", 0.0) + saved, 6)
        self.data["current_month"] = datetime.now().strftime("%Y-%m")
        self._save_stats()

    def check_apify_allowance(self, safety_threshold=0.16):
        """Returns True if estimated Apify credit usage is under the strict per-run limit."""
        return self.data.get("apify_spent", 0.0) < 4.50 # Protect overall month limit, and we will hard-limit per run

    def check_tavily_allowance(self, safety_threshold=30):
        """Returns True if Tavily query volume is under the strict per-run limit."""
        return self.data.get("tavily_queries", 0) < 900 # Protect overall month limit

    def check_run_limits(self, run_apify_spent, run_tavily_queries):
        """Hard-locks each run to exactly 1/30th of monthly limits ($0.16 Apify / 30 Tavily)"""
        apify_ok = run_apify_spent < 0.16
        tavily_ok = run_tavily_queries < 30
        return apify_ok, tavily_ok

    def log_apify_run(self, cost_estimate=0.12):
        """Increments the estimated Apify monthly credit spend."""
        self.data["apify_spent"] = round(self.data.get("apify_spent", 0.0) + cost_estimate, 4)
        self._save_stats()

    def log_tavily_query(self, count=1):
        """Increments the Tavily monthly query volume."""
        self.data["tavily_queries"] = self.data.get("tavily_queries", 0) + count
        self._save_stats()

    def print_quota_dashboard(self):
        """Prints a highly aesthetic CLI dashboard of remaining API quotas."""
        apify_spent = self.data.get("apify_spent", 0.0)
        tavily_queries = self.data.get("tavily_queries", 0)
        
        apify_pct = min((apify_spent / 5.0) * 100, 100.0)
        tavily_pct = min((tavily_queries / 1000) * 100, 100.0)
        
        apify_status = "[ACTIVE]" if apify_spent < 4.50 else "[FROZEN]"
        tavily_status = "[ACTIVE]" if tavily_queries < 900 else "[FROZEN]"
        
        # Gemini metrics
        g_prompt = self.data.get("gemini_prompt_tokens", 0)
        g_cand = self.data.get("gemini_candidates_tokens", 0)
        g_cached = self.data.get("gemini_cached_tokens", 0)
        g_cost = self.data.get("gemini_cost_usd", 0.0)
        g_saved = self.data.get("gemini_saved_usd", 0.0)
        
        print("\n" + "=" * 55)
        print("[STATS] MOZNO WEALTH CONTENT ENGINE - QUOTA MANAGEMENT")
        print("-" * 55)
        print(f"[*] Current Billing Period: {self.data.get('current_month')}")
        print(f"[API] Apify Scrapers:      ${apify_spent:.2f} / $5.00  ({apify_pct:.1f}%) | {apify_status}")
        print(f"[SEARCH] Tavily Searches:      {tavily_queries} / 1,000  ({tavily_pct:.1f}%) | {tavily_status}")
        print("-" * 55)
        print("[AI] GEMINI AI TOKEN METRICS:")
        print(f"  - Prompt Tokens:      {g_prompt:,}")
        print(f"  - Output Tokens:      {g_cand:,}")
        print(f"  - Cached Tokens:      {g_cached:,} (90% savings!)")
        print(f"  - Estimated Cost:     ${g_cost:.4f} USD")
        print(f"  - Context Savings:    ${g_saved:.4f} USD")
        print("=" * 55 + "\n")

if __name__ == "__main__":
    # Tiny test run
    qm = QuotaManager()
    qm.print_quota_dashboard()
