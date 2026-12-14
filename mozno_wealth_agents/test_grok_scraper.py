import sys
import os
from dotenv import load_dotenv

try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

# Load environment variables
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(parent_dir, '.env'))

# Add parent path to import TrendDiscovery
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from trend_discovery import TrendDiscovery

def test_grok_scraper():
    print("=" * 60)
    print("TESTING GEMINI 3.5 FLASH SCOUTER / PIPELINE")
    print("=" * 60)
    
    # 1. Instantiate TrendDiscovery
    td = TrendDiscovery()
    
    # 2. Run discover_trends
    print("\nRunning trend discovery...")
    res = td.discover_trends()
    
    assert isinstance(res, dict), "Result must be a dictionary containing creator/grok trends"
    assert "creator_trends" in res, "Missing creator_trends key"
    assert "grok_trends" in res, "Missing grok_trends key"
    
    print(f"\nCreator trends count: {len(res['creator_trends'])}")
    print(f"Grok trends count: {len(res['grok_trends'])}")
    
    print("\nFirst 2 Creator trends:")
    for t in res['creator_trends'][:2]:
        print(f"- Topic: {t.get('topic')}")
        print(f"  Niche: {t.get('niche')}")
        print(f"  Videos count: {len(t.get('videos', []))}")
        
    print("\nFirst 2 Grok trends:")
    for t in res['grok_trends'][:2]:
        print(f"- Title: {t.get('title')}")
        print(f"  Niche: {t.get('niche')}")
        print(f"  Why:   {t.get('why_trending')}")
        
    print("\nTEST COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    test_grok_scraper()
