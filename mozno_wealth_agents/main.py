import os
import sys
from dotenv import load_dotenv

# Ensure the project runs within a hermes-agent environment
try:
    import run_agent
    import hermes_cli
    import acp_adapter
except ImportError as e:
    print(f"? CRITICAL ERROR: This project must always run within a hermes-agent environment! Missing module: {e}", file=sys.stderr)
    sys.exit(1)

from orchestrator import MoznoOrchestrator

# Load local environment files if present
load_dotenv()

def main():
    print("=" * 60)
    print("? MOZNO WEALTH AI SOCIAL MEDIA ENGINE")
    print("   autonomous, self-improving, and 100% compliant content machine")
    print("=" * 60)
    
    # Initialize the flagship orchestrator wizard
    orchestrator = MoznoOrchestrator()
    
    try:
        orchestrator.run()
    except KeyboardInterrupt:
        print("\n\n? Script execution paused by user. Tata! See you in the next one!")

if __name__ == "__main__":
    main()
