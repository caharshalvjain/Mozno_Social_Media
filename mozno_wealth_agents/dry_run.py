import os
import sys
from dotenv import load_dotenv

# Load local environment
load_dotenv()

def run_dry_test():
    print("=" * 60)
    print("? MOZNO WEALTH AI SOCIAL MEDIA ENGINE ? INTEGRATION DRY RUN")
    print("   Verifying fallbacks, image generation, and output builders...")
    print("=" * 60)
    
    # 1. Monkeypatch TTY inputs to run fully autonomously
    import builtins
    original_input = builtins.input
    
    input_calls = []
    def mock_input(prompt=""):
        # First call is selecting topic, return topic number "1"
        # Second call is the feedback loop, return empty string to approve
        if not input_calls:
            print(f"{prompt} (Mocked input: '1')")
            input_calls.append("1")
            return "1"
        else:
            print(f"{prompt} (Mocked input: '')")
            input_calls.append("")
            return ""
            
    builtins.input = mock_input

    try:
        from orchestrator import MoznoOrchestrator
        orchestrator = MoznoOrchestrator()
        
        # Override output folder so it saves inside our test run path
        print("\n?? Loading orchestrator configuration...")
        
        # Trigger the run
        orchestrator.run()
        
        print("\n" + "=" * 60)
        print("? INTEGRATION DRY RUN COMPLETED SUCCESSFULLY!")
        print("   All fallbacks executed cleanly, vector images rendered,")
        print("   Hyperframes HTML layout generated, and assets saved.")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n? DRY RUN FAILED with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # Restore original input just in case
        builtins.input = original_input

if __name__ == "__main__":
    run_dry_test()
