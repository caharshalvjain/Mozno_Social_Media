import os
import sys
import json
from dotenv import load_dotenv

# Load local environment files if present
load_dotenv()

# Load workspace root .env if present (safest, single source of truth)
root_dotenv = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(root_dotenv):
    load_dotenv(root_dotenv, override=True)

# Ensure the project runs within a hermes-agent environment
try:
    import run_agent
    import hermes_cli
    import acp_adapter
except ImportError as e:
    print(f"? CRITICAL ERROR: This project must always run within a hermes-agent environment! Missing module: {e}", file=sys.stderr)
    sys.exit(1)

import threading
import shutil
from datetime import datetime
from flask import Flask, jsonify, request, render_template, send_from_directory

# Add paths
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from orchestrator import MoznoOrchestrator
from quota_manager import QuotaManager
from paths import WORKSPACE_DIR, AGENTS_DIR

# Global Paths for approval and memory distillation
MEMORY_PATH = os.path.join(WORKSPACE_DIR, "memories", "MEMORY.md")
COMPLETED_CAMPAIGNS_DIR = os.path.join(WORKSPACE_DIR, "campaigns", "completed")

app = Flask(__name__, template_folder='templates', static_folder='static')

class AgentState:
    def __init__(self):
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        with self.lock:
            self.status = "idle"  # idle, running, error, finished
            self.step = "scout"   # scout, topic_selection, research_review, recording_pause, campaign_complete
            
            # Scouting results
            self.trends = []
            self.creator_trends = []
            self.grok_trends = []
            self.creators_status = []
            self.selected_topic = ""
            self.selected_niche = ""
            self.format_recommendation = ""
            self.strategic_rationale = ""
            self.research_report = ""
            
            # Generated content
            self.video_script = ""
            self.linkedin_post = ""
            self.twitter_post = ""
            self.reddit_post = ""
            self.blog_post = ""
            self.carousel_design = ""
            self.compliance_report = ""
            
            # Asset files
            self.video_file = ""
            self.video_cover = ""
            self.written_cover = ""
            self.carousel_slides = []
            
            # User overrides
            self.raw_video_path = ""
            self.user_insights = ""
            
            # Own Performance Scrape data
            self.own_channels = {}
            self.own_posts = []
            
            # Logging & Errors
            self.logs = []
            self.error = None
            self.output_dir = os.path.join(WORKSPACE_DIR, "campaigns", "active")

    def add_log(self, text):
        with self.lock:
            if text:
                if isinstance(text, bytes):
                    try:
                        text = text.decode('utf-8', errors='replace')
                    except Exception:
                        text = str(text)
                clean_text = str(text).replace('\r', '')
                if clean_text:
                    for line in clean_text.split('\n'):
                        if line.strip():
                            self.logs.append({
                                "timestamp": datetime.now().strftime("%H:%M:%S"),
                                "message": line.strip()
                            })
                    if len(self.logs) > 1000:
                        self.logs = self.logs[-1000:]

    def to_dict(self):
        with self.lock:
            return {
                "status": self.status,
                "step": self.step,
                "trends": self.trends,
                "creator_trends": self.creator_trends,
                "grok_trends": self.grok_trends,
                "creators_status": self.creators_status,
                "selected_topic": self.selected_topic,
                "selected_niche": self.selected_niche,
                "format_recommendation": self.format_recommendation,
                "strategic_rationale": self.strategic_rationale,
                "research_report": self.research_report,
                "video_script": self.video_script,
                "linkedin_post": self.linkedin_post,
                "twitter_post": self.twitter_post,
                "reddit_post": self.reddit_post,
                "blog_post": self.blog_post,
                "carousel_design": self.carousel_design,
                "compliance_report": self.compliance_report,
                "video_file": self.video_file,
                "video_cover": self.video_cover,
                "written_cover": self.written_cover,
                "carousel_slides": self.carousel_slides,
                "raw_video_path": self.raw_video_path,
                "user_insights": self.user_insights,
                "own_channels": self.own_channels,
                "own_posts": self.own_posts,
                "logs": self.logs,
                "error": self.error
            }

agent_state = AgentState()

def sync_performance_metrics():
    try:
        db_path = os.path.join(AGENTS_DIR, "config", "scraped_performance_db.json")
        if os.path.exists(db_path):
            with open(db_path, 'r', encoding='utf-8') as f:
                db = json.load(f)
                with agent_state.lock:
                    agent_state.own_channels = db.get("channels", {})
                    agent_state.own_posts = db.get("posts", [])
    except Exception as e:
        print(f"?? Failed to sync own performance metrics: {e}")

def sync_state_from_file():
    try:
        orch = MoznoOrchestrator()
        state = orch._read_state()
        if state:
            with agent_state.lock:
                agent_state.step = state.get("step", "scout")
                agent_state.selected_topic = state.get("selected_topic", "")
                agent_state.selected_niche = state.get("selected_niche", "")
                agent_state.format_recommendation = state.get("format_recommendation", "")
                agent_state.strategic_rationale = state.get("strategic_rationale", "")
                agent_state.research_report = state.get("research_report", "")
                agent_state.trends = state.get("trends", [])
                agent_state.creator_trends = state.get("creator_trends", [])
                agent_state.grok_trends = state.get("grok_trends", [])
                agent_state.creators_status = state.get("creators_status", [])
                
                drafts = state.get("drafts", {})
                agent_state.video_script = drafts.get("video_script", "")
                agent_state.carousel_design = drafts.get("carousel_design", "")
                agent_state.linkedin_post = drafts.get("linkedin_post", "")
                agent_state.twitter_post = drafts.get("twitter_post", "")
                agent_state.reddit_post = drafts.get("reddit_post", "")
                agent_state.blog_post = drafts.get("blog_post", "")

                # Disk fallback checks if empty
                if not agent_state.twitter_post:
                    tw_path = os.path.join(agent_state.output_dir, "twitter", "twitter_post.md")
                    if os.path.exists(tw_path):
                        try:
                            with open(tw_path, 'r', encoding='utf-8') as f:
                                agent_state.twitter_post = f.read().strip()
                        except Exception:
                            pass

                if not agent_state.reddit_post:
                    rd_path = os.path.join(agent_state.output_dir, "reddit", "reddit_post.md")
                    if os.path.exists(rd_path):
                        try:
                            with open(rd_path, 'r', encoding='utf-8') as f:
                                agent_state.reddit_post = f.read().strip()
                        except Exception:
                            pass
                
                comp = state.get("compliance_report", {})
                agent_state.compliance_report = comp.get("violations", "")
                
                saved_output_dir = state.get("output_folder")
                if saved_output_dir and not os.path.isabs(saved_output_dir):
                    saved_output_dir = os.path.join(WORKSPACE_DIR, saved_output_dir)
                if saved_output_dir and os.path.isdir(saved_output_dir):
                    agent_state.output_dir = saved_output_dir
                agent_state.user_insights = state.get("user_insights", "")
                print("? Synced backend agent_state with campaign_state.json!")
        sync_performance_metrics()
    except Exception as e:
        print(f"?? Failed to sync state on startup: {e}")

sync_state_from_file()

# Redirect stdout to capture logs in Web UI
class WebStdoutRedirector:
    def __init__(self, state_container, original_stdout):
        self.state_container = state_container
        self.original_stdout = original_stdout

    def write(self, string):
        try:
            self.original_stdout.write(string)
        except Exception:
            pass
        self.state_container.add_log(string)

    def flush(self):
        try:
            self.original_stdout.flush()
        except Exception:
            pass

sys.stdout = WebStdoutRedirector(agent_state, sys.stdout)

# Lazy Orchestrator
def get_orchestrator():
    return MoznoOrchestrator()

# --- BACKEND THREAD EXECUTION FUNCS ---

def run_scout_thread(grok_paste=None, force_scrape=False, force_own_scrape=False):
    agent_state.set_property = lambda name, val: setattr(agent_state, name, val)
    
    with agent_state.lock:
        agent_state.status = "running"
        agent_state.logs = []
        
    try:
        orch = get_orchestrator()
        
        if grok_paste:
            print("? Ingesting and parsing direct Grok clipboard paste...")
            trends = orch.scouter.parse_grok_paste(grok_paste)
            
            scout_res = {
                "step": "topic_selection",
                "selected_topic": trends[0]["title"] if trends else "Grok Scouted Topic",
                "selected_niche": trends[0]["niche"] if trends else "Wealth Management",
                "format_recommendation": "Video",
                "strategic_rationale": trends[0]["why_trending"] if trends else "Direct Grok trends parsed successfully.",
                "trends": trends,
                "grok_trends": trends,
                "creator_trends": [],
                "creators_status": []
            }
            # Save parsed state
            orch._write_state(scout_res)
        else:
            # Delete old manual paste file to start fresh
            parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            grok_raw_output_path = os.path.join(parent_dir, 'grok_raw_output.txt')
            if os.path.exists(grok_raw_output_path):
                try:
                    os.remove(grok_raw_output_path)
                    print("[SERVER] Removed old grok_raw_output.txt to start fresh.")
                except Exception as e:
                    print(f"[WARNING] Failed to remove old grok_raw_output.txt: {e}")
            scout_res = orch.run_scout_phase(force_scrape=force_scrape, force_own_scrape=force_own_scrape)
        
        with agent_state.lock:
            agent_state.trends = scout_res.get("trends", [])
            agent_state.creator_trends = scout_res.get("creator_trends", [])
            agent_state.grok_trends = scout_res.get("grok_trends", [])
            agent_state.creators_status = scout_res.get("creators_status", [])
            agent_state.selected_topic = scout_res.get("selected_topic", "")
            agent_state.selected_niche = scout_res.get("selected_niche", "")
            agent_state.format_recommendation = scout_res.get("format_recommendation", "")
            agent_state.strategic_rationale = scout_res.get("strategic_rationale", "")
            agent_state.step = "topic_selection"
            agent_state.status = "idle"
        sync_performance_metrics()
            
    except Exception as e:
        with agent_state.lock:
            agent_state.error = str(e)
            agent_state.status = "error"
        print(f"? Scouting run failed: {e}")

def run_own_audit_thread(force_scrape=False):
    with agent_state.lock:
        agent_state.status = "running"
        agent_state.logs.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "message": "[AUDITOR] Initiating manual performance audit..."
        })
        
    try:
        from performance_auditor import PerformanceAuditor
        auditor = PerformanceAuditor()
        auditor.audit_social_performance(force_scrape=force_scrape)
        sync_performance_metrics()
        
        with agent_state.lock:
            agent_state.status = "idle"
            agent_state.logs.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "message": "[AUDITOR] Manual performance audit completed successfully."
            })
    except Exception as e:
        print(f"?? Manual performance audit failed: {e}")
        with agent_state.lock:
            agent_state.status = "error"
            agent_state.error = str(e)
            agent_state.logs.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "message": f"[AUDITOR] Manual performance audit failed: {e}"
            })

def run_research_thread(topic, choice_format, user_insights):
    with agent_state.lock:
        agent_state.status = "running"
        agent_state.selected_topic = topic
        agent_state.format_recommendation = choice_format
        agent_state.user_insights = user_insights
        agent_state.logs = []
        
    try:
        orch = get_orchestrator()
        print(f"? Initiating Deep Research Analyst phase for: '{topic}'...")
        research_report = orch.run_research_phase(topic, choice_format, user_insights)
        
        with agent_state.lock:
            agent_state.research_report = research_report
            agent_state.step = "research_review"
            agent_state.status = "idle"
            
    except Exception as e:
        with agent_state.lock:
            agent_state.error = str(e)
            agent_state.status = "error"
        print(f"? Research compilation failed: {e}")

def run_drafts_thread(topic, choice_format, user_insights, research_report):
    with agent_state.lock:
        agent_state.status = "running"
        agent_state.selected_topic = topic
        agent_state.format_recommendation = choice_format
        agent_state.user_insights = user_insights
        agent_state.research_report = research_report
        
    try:
        orch = get_orchestrator()
        # Save state parameters
        state_data = orch._read_state()
        state_data.update({
            "selected_topic": topic,
            "format_recommendation": choice_format,
            "user_insights": user_insights,
            "research_report": research_report
        })
        orch._write_state(state_data)
        
        active_path = agent_state.output_dir
        
        if choice_format == "Carousel":
            print(f"? Generating slide draft and compliance audits for Carousel...")
            orch.run_carousel_branch(topic, active_path, research_report, user_insights)
            
            # Read back generated drafts
            with agent_state.lock:
                drafts = orch._read_state().get("drafts", {})
                agent_state.carousel_design = drafts.get("carousel_design", "")
                agent_state.video_script = drafts.get("video_script", "")
                agent_state.linkedin_post = drafts.get("linkedin_post", "")
                agent_state.twitter_post = drafts.get("twitter_post", "")
                agent_state.reddit_post = drafts.get("reddit_post", "")
                agent_state.blog_post = drafts.get("blog_post", "")
                agent_state.compliance_report = orch._read_state().get("compliance_report", {}).get("violations", "")
                agent_state.step = "campaign_complete"
                agent_state.status = "idle"
        else:
            print(f"? Generating video script and compliance audits...")
            orch.run_video_branch_part1(topic, active_path, research_report, user_insights)
            
            with agent_state.lock:
                drafts = orch._read_state().get("drafts", {})
                agent_state.video_script = drafts.get("video_script", "")
                agent_state.linkedin_post = drafts.get("linkedin_post", "")
                agent_state.twitter_post = drafts.get("twitter_post", "")
                agent_state.reddit_post = drafts.get("reddit_post", "")
                agent_state.blog_post = drafts.get("blog_post", "")
                agent_state.compliance_report = orch._read_state().get("compliance_report", {}).get("violations", "")
                agent_state.step = "recording_pause"
                agent_state.status = "idle"
                
    except Exception as e:
        with agent_state.lock:
            agent_state.error = str(e)
            agent_state.status = "error"
        print(f"? Draft generation failed: {e}")

def run_compile_thread(raw_video_path):
    with agent_state.lock:
        agent_state.status = "running"
        agent_state.raw_video_path = raw_video_path
        
    try:
        orch = get_orchestrator()
        topic = agent_state.selected_topic
        active_path = agent_state.output_dir
        
        print("?? Launching transcription & Hyperframes compilation pipeline...")
        orch.run_video_branch_part2(topic, active_path, raw_video_path)
        
        # Read back compiled assets
        with agent_state.lock:
            agent_state.video_file = "video/final_export.mp4"
            agent_state.video_cover = "video_cover.png"
            agent_state.step = "campaign_complete"
            agent_state.status = "idle"
            
    except Exception as e:
        with agent_state.lock:
            agent_state.error = str(e)
            agent_state.status = "error"
        print(f"? Asset compilation failed: {e}")


# --- FLASK ENDPOINTS ---

@app.after_request
def add_header(r):
    r.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    r.headers["Pragma"] = "no-cache"
    r.headers["Expires"] = "0"
    return r

@app.route('/')
def home():
    return render_template(
        'index.html',
        default_raw_video_path=os.path.join(WORKSPACE_DIR, "assets", "video", "raw_video.mp4"),
    )

@app.route('/api/status', methods=['GET'])
def get_status():
    sync_performance_metrics()
    # Live scan active folder files if on campaign_complete step
    if agent_state.step == "campaign_complete":
        active_path = agent_state.output_dir
        
        # Carousel images check
        carousel_path = os.path.join(active_path, "carousel")
        if os.path.exists(carousel_path):
            with agent_state.lock:
                agent_state.carousel_slides = sorted([f for f in os.listdir(carousel_path) if f.startswith("slide_") and f.endswith(".png")])
                
        # Written cover check
        if os.path.exists(os.path.join(active_path, "written_cover.png")):
            with agent_state.lock:
                agent_state.written_cover = "written_cover.png"
                
        # Video final check
        if os.path.exists(os.path.join(active_path, "video", "final_export.mp4")):
            with agent_state.lock:
                agent_state.video_file = "video/final_export.mp4"
                
        # Video cover check
        if os.path.exists(os.path.join(active_path, "video_cover.png")):
            with agent_state.lock:
                agent_state.video_cover = "video_cover.png"

    return jsonify(agent_state.to_dict())

@app.route('/api/scout', methods=['POST'])
def scout_run():
    data = request.json or {}
    grok_paste = data.get("grok_paste", "").strip()
    force_scrape = data.get("force_scrape", False)
    force_own_scrape = data.get("force_own_scrape", False)
    
    if agent_state.status == "running":
        if grok_paste:
            try:
                # Write to grok_raw_output.txt to unblock the polling scouter thread
                parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                grok_raw_output_path = os.path.join(parent_dir, 'grok_raw_output.txt')
                with open(grok_raw_output_path, 'w', encoding='utf-8') as f:
                    f.write(grok_paste)
                print("[SERVER] Injected Grok clipboard paste into grok_raw_output.txt to unblock scouter.")
                return jsonify({"status": "success", "message": "Grok paste ingested to unblock running pipeline."})
            except Exception as e:
                return jsonify({"status": "error", "message": f"Failed to write grok_raw_output.txt: {e}"}), 500
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
    
    thread = threading.Thread(target=run_scout_thread, args=(grok_paste, force_scrape, force_own_scrape))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Scouting phase triggered."})

@app.route('/api/audit_performance', methods=['POST'])
def audit_performance():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    force_scrape = data.get("force_scrape", False)
    
    thread = threading.Thread(target=run_own_audit_thread, args=(force_scrape,))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Manual performance audit triggered."})

@app.route('/api/select_topic', methods=['POST'])
def select_topic():
    data = request.json or {}
    topic = data.get("topic", "").strip()
    choice_format = data.get("format", "Video").strip()
    insights = data.get("insights", "").strip()
    
    if not topic:
        return jsonify({"status": "error", "message": "Topic title is required"}), 400
        
    thread = threading.Thread(target=run_research_thread, args=(topic, choice_format, insights))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Deep research phase triggered."})

@app.route('/api/generate_drafts', methods=['POST'])
def generate_drafts():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    topic = data.get("topic", "").strip()
    choice_format = data.get("format", "Video").strip()
    insights = data.get("insights", "").strip()
    research_report = data.get("research_report", "").strip()
    
    if not topic:
        return jsonify({"status": "error", "message": "Topic title is required"}), 400
        
    with agent_state.lock:
        agent_state.research_report = research_report
        
    thread = threading.Thread(target=run_drafts_thread, args=(topic, choice_format, insights, research_report))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Creative drafting phase triggered."})

@app.route('/api/set_step', methods=['POST'])
def set_step():
    data = request.json or {}
    new_step = data.get("step", "").strip()
    valid_steps = ["scout", "topic_selection", "research_review", "recording_pause", "campaign_complete"]
    if new_step not in valid_steps:
        return jsonify({"status": "error", "message": f"Invalid step: {new_step}"}), 400
    
    with agent_state.lock:
        agent_state.step = new_step
    if new_step == "scout":
        agent_state.reset()
    
    orch = get_orchestrator()
    state_data = orch._read_state()
    state_data["step"] = new_step
    if new_step == "scout":
        state_data = {}
    orch._write_state(state_data)
    
    print(f"? Jumped system step to: {new_step}")
    return jsonify({"status": "success", "message": f"Jumped step to {new_step}."})

@app.route('/api/set_format', methods=['POST'])
def set_format():
    data = request.json or {}
    new_format = data.get("format", "Video").strip()
    if new_format not in ["Video", "Carousel"]:
        new_format = "Video"
    with agent_state.lock:
        agent_state.format_recommendation = new_format
    try:
        orch = get_orchestrator()
        state_data = orch._read_state()
        state_data["format_recommendation"] = new_format
        orch._write_state(state_data)
    except Exception as e:
        print(f"[SERVER] Failed to persist format recommendation: {e}")
    print(f"? Campaign placement format toggled to: {new_format}")
    return jsonify({"status": "success", "format": new_format})

@app.route('/api/rerun_compliance', methods=['POST'])
def rerun_compliance():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    draft_type = data.get("type", "Script").strip()  # "Script", "Carousel", "Twitter", "Reddit", "LinkedIn", "Blog"
    content = data.get("content", "").strip()
    
    if not content:
        return jsonify({"status": "error", "message": "Content to audit is required"}), 400
        
    def run_compliance_thread_direct(d_type, d_content):
        with agent_state.lock:
            agent_state.status = "running"
            agent_state.logs = []
        try:
            orch = get_orchestrator()
            print(f"?? Initiating SEBI Compliance Re-audit on edited {d_type} copy...")
            report = orch.compliance.audit_content(d_type, d_content)
            
            with agent_state.lock:
                agent_state.compliance_report = report
                if d_type == "Script":
                    agent_state.video_script = d_content
                elif d_type == "Carousel":
                    agent_state.carousel_design = d_content
                elif d_type in ["Twitter", "Thread"]:
                    agent_state.twitter_post = d_content
                elif d_type == "Reddit":
                    agent_state.reddit_post = d_content
                elif d_type in ["LinkedIn", "B2B"]:
                    agent_state.linkedin_post = d_content
                elif d_type == "Blog":
                    agent_state.blog_post = d_content
                agent_state.status = "idle"
                
            state_data = orch._read_state()
            state_data.setdefault("drafts", {})
            if d_type == "Script":
                state_data["drafts"]["video_script"] = d_content
            elif d_type == "Carousel":
                state_data["drafts"]["carousel_design"] = d_content
            elif d_type in ["Twitter", "Thread"]:
                state_data["drafts"]["twitter_post"] = d_content
            elif d_type == "Reddit":
                state_data["drafts"]["reddit_post"] = d_content
            elif d_type in ["LinkedIn", "B2B"]:
                state_data["drafts"]["linkedin_post"] = d_content
            elif d_type == "Blog":
                state_data["drafts"]["blog_post"] = d_content

            state_data["compliance_report"] = {
                "rating": "PASSED" if "PASS" in report.upper() else "REVIEW REQUIRED",
                "violations": report
            }
            orch._write_state(state_data)
            print("? SEBI Compliance Re-audit completed successfully!")
        except Exception as e:
            with agent_state.lock:
                agent_state.error = str(e)
                agent_state.status = "error"
            print(f"? Compliance audit rerun failed: {e}")
            
    thread = threading.Thread(target=run_compliance_thread_direct, args=(draft_type, content))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Compliance re-audit triggered."})

@app.route('/api/save_draft_edits', methods=['POST'])
def save_draft_edits():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    video_script = data.get("video_script", "").strip()
    carousel_design = data.get("carousel_design", "").strip()
    linkedin_post = data.get("linkedin_post", "").strip()
    twitter_post = data.get("twitter_post", "").strip()
    reddit_post = data.get("reddit_post", "").strip()
    blog_post = data.get("blog_post", "").strip()
    
    with agent_state.lock:
        if video_script:
            agent_state.video_script = video_script
        if carousel_design:
            agent_state.carousel_design = carousel_design
        if linkedin_post:
            agent_state.linkedin_post = linkedin_post
        if twitter_post:
            agent_state.twitter_post = twitter_post
        if reddit_post:
            agent_state.reddit_post = reddit_post
        if blog_post:
            agent_state.blog_post = blog_post
            
    try:
        orch = get_orchestrator()
        state_data = orch._read_state()
        state_data.setdefault("drafts", {})
        if video_script:
            state_data["drafts"]["video_script"] = video_script
            video_folder = os.path.join(agent_state.output_dir, "video")
            os.makedirs(video_folder, exist_ok=True)
            comp_report = state_data.get("compliance_report", {}).get("violations", "")
            orch._save_file(os.path.join(video_folder, "video_script.md"), video_script + (f"\n\n--\n### Compliance Audit:\n{comp_report}" if comp_report else ""))
            
        if carousel_design:
            state_data["drafts"]["carousel_design"] = carousel_design
            carousel_folder = os.path.join(agent_state.output_dir, "carousel")
            os.makedirs(carousel_folder, exist_ok=True)
            orch._save_file(os.path.join(carousel_folder, "carousel_designer.md"), carousel_design)
            
        if linkedin_post:
            state_data["drafts"]["linkedin_post"] = linkedin_post
            linkedin_folder = os.path.join(agent_state.output_dir, "linkedin")
            os.makedirs(linkedin_folder, exist_ok=True)
            orch._save_file(os.path.join(linkedin_folder, "linkedin_post.md"), linkedin_post)

        if twitter_post:
            state_data["drafts"]["twitter_post"] = twitter_post
            twitter_folder = os.path.join(agent_state.output_dir, "twitter")
            os.makedirs(twitter_folder, exist_ok=True)
            orch._save_file(os.path.join(twitter_folder, "twitter_post.md"), twitter_post)

        if reddit_post:
            state_data["drafts"]["reddit_post"] = reddit_post
            reddit_folder = os.path.join(agent_state.output_dir, "reddit")
            os.makedirs(reddit_folder, exist_ok=True)
            orch._save_file(os.path.join(reddit_folder, "reddit_post.md"), reddit_post)
            
        if blog_post:
            state_data["drafts"]["blog_post"] = blog_post
            blog_folder = os.path.join(agent_state.output_dir, "blog")
            os.makedirs(blog_folder, exist_ok=True)
            comp_report = state_data.get("compliance_report", {}).get("violations", "")
            orch._save_file(os.path.join(blog_folder, "blog_post.md"), blog_post + (f"\n\n--\n### Compliance Audit Report:\n{comp_report}" if comp_report else ""))
            
        orch._write_state(state_data)
        print("? Draft edits saved to files and campaign_state.json successfully!")
        return jsonify({"status": "success", "message": "Draft edits saved successfully."})
    except Exception as e:
        print(f"? Failed to save draft edits: {e}")
        return jsonify({"status": "error", "message": f"Failed to save edits: {str(e)}"}), 500

@app.route('/api/regenerate_carousel_images', methods=['POST'])
def regenerate_carousel_images():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    carousel_design = data.get("carousel_design", "").strip()
    topic = agent_state.selected_topic
    
    if not topic:
        return jsonify({"status": "error", "message": "No active campaign topic found"}), 400
    if not carousel_design:
        return jsonify({"status": "error", "message": "Carousel design layout is required"}), 400
        
    def run_image_gen_thread(t, design):
        with agent_state.lock:
            agent_state.status = "running"
            agent_state.carousel_design = design
            agent_state.logs = []
        try:
            orch = get_orchestrator()
            
            slides_copy = [t]
            lines = design.split("\n")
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
                
            if len(slides_copy) < 3:
                slides_copy = [t, "Key shift details", "Direct HNI impact", "Call to Action"]
                
            carousel_folder = os.path.join(agent_state.output_dir, "carousel")
            os.makedirs(carousel_folder, exist_ok=True)
            
            print(f"? Regenerating sequential carousel slide images in background...")
            orch.imager.generate_carousel_slides(t, slides_copy[:5], carousel_folder)
            
            with agent_state.lock:
                agent_state.carousel_slides = sorted([f for f in os.listdir(carousel_folder) if f.startswith("slide_") and f.endswith(".png")])
                agent_state.status = "idle"
                
            print("? Slide images regenerated successfully!")
        except Exception as e:
            with agent_state.lock:
                agent_state.error = str(e)
                agent_state.status = "error"
            print(f"? Slide image regeneration failed: {e}")
            
    thread = threading.Thread(target=run_image_gen_thread, args=(topic, carousel_design))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Slide image regeneration triggered."})

@app.route('/api/compile_assets', methods=['POST'])
def compile_assets():
    if agent_state.status == "running":
        return jsonify({"status": "error", "message": "Pipeline already running"}), 400
        
    data = request.json or {}
    raw_video = data.get("raw_video_path", "").strip()
    if raw_video and not os.path.isabs(raw_video):
        raw_video = os.path.join(WORKSPACE_DIR, raw_video)
    
    thread = threading.Thread(target=run_compile_thread, args=(raw_video,))
    thread.daemon = True
    thread.start()
    return jsonify({"status": "success", "message": "Compilation process triggered."})

@app.route('/api/submit_approval', methods=['POST'])
def submit_approval():
    data = request.json or {}
    action = data.get("action", "APPROVE") # APPROVE or REVISE
    comments = data.get("comments", "").strip()
    
    # 1. Update MEMORY.md if comments provided
    if comments:
        os.makedirs(os.path.dirname(MEMORY_PATH), exist_ok=True)
        if not os.path.exists(MEMORY_PATH):
            with open(MEMORY_PATH, 'w', encoding='utf-8') as f:
                f.write("# Hermes Core Memory\n\n## Learned Rules\n\n## Successful Hook Patterns\n")
        try:
            with open(MEMORY_PATH, 'r', encoding='utf-8') as f:
                memory_content = f.read()
                
            target = "## Learned Rules\n"
            if target in memory_content:
                parts = memory_content.split(target, 1)
                new_rule = f"- ({datetime.now().strftime('%Y-%m-%d')}) {comments}\n"
                updated_content = parts[0] + target + "\n" + new_rule + parts[1]
                with open(MEMORY_PATH, 'w', encoding='utf-8') as f_out:
                    f_out.write(updated_content)
                print(f"? Memory successfully updated with distilled comments: {comments}")
        except Exception as e:
            print(f"?? Failed to update memory file: {e}")

    # Helper to append a finalized script/post/blog to style training files
    def append_final_draft(file_path, topic, content):
        if not os.path.exists(file_path):
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f_new:
                f_new.write("")
        try:
            with open(file_path, 'a', encoding='utf-8') as f_app:
                f_app.write(f"\n\n---\nTopic: {topic}\n\n{content}\n")
            print(f"? Appended final content to style training file: {file_path}")
        except Exception as err:
            print(f"?? Failed to append to {file_path}: {err}")

    # 2. Handle Action
    if action == "APPROVE":
        # Save final copies to training scripts before reset
        master_scripts_dir = os.path.join(WORKSPACE_DIR, "transfer_export")
        training_scripts_dir = os.path.join(WORKSPACE_DIR, "training_data", "scripts")
        topic = agent_state.selected_topic or "Completed Topic"
        
        if agent_state.video_script:
            video_file = os.path.join(master_scripts_dir, "02_all_reel_scripts.md")
            append_final_draft(video_file, topic, agent_state.video_script)
            
        if agent_state.linkedin_post:
            linkedin_file = os.path.join(master_scripts_dir, "03_all_linkedin_scripts.md")
            append_final_draft(linkedin_file, topic, agent_state.linkedin_post)
            
        if agent_state.blog_post:
            blog_file = os.path.join(training_scripts_dir, "blog_posts.md")
            append_final_draft(blog_file, topic, agent_state.blog_post)

        # Archive active campaigns directory
        date_str = datetime.now().strftime("%Y-%m-%d")
        safe_topic = "".join([c if c.isalnum() else "_" for c in agent_state.selected_topic[:30]]).strip("_")
        archive_dir = os.path.join(COMPLETED_CAMPAIGNS_DIR, f"{date_str}_{safe_topic}")
        
        os.makedirs(archive_dir, exist_ok=True)
        active_path = agent_state.output_dir
        if os.path.exists(active_path):
            try:
                for file in os.listdir(active_path):
                    src = os.path.join(active_path, file)
                    dst = os.path.join(archive_dir, file)
                    if os.path.isdir(src):
                        shutil.copytree(src, dst, dirs_exist_ok=True)
                    else:
                        shutil.copy2(src, dst)
                # Clean active folder
                shutil.rmtree(active_path)
                os.makedirs(active_path, exist_ok=True)
                print(f"? Campaign successfully archived to: {archive_dir}")
            except Exception as e:
                print(f"?? Archive transfer error: {e}")
                
        # Reset State
        agent_state.reset()
        return jsonify({"status": "success", "message": "Campaign approved and archived. Resetting pipeline."})
    else:
        # Request Revision: Reset back to topic selection step
        with agent_state.lock:
            agent_state.step = "topic_selection"
        return jsonify({"status": "success", "message": "Revision requested. Memory logged. Strategize overrides ready."})

@app.route('/api/usage', methods=['GET'])
def get_usage():
    qm = QuotaManager()
    data = qm.data.copy()
    data["apify_cost_usd"] = data.get("apify_spent", 0.0)
    data["tavily_count"] = data.get("tavily_queries", 0)
    data["gemini_token_cost_usd"] = data.get("gemini_cost_usd", 0.0)
    return jsonify(data)

@app.route('/api/quota', methods=['GET'])
def get_quota():
    return get_usage()

@app.route('/api/memory', methods=['GET'])
def get_memory():
    if os.path.exists(MEMORY_PATH):
        try:
            with open(MEMORY_PATH, 'r', encoding='utf-8') as f:
                return jsonify({"status": "success", "content": f.read()})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "success", "content": "## Learned Rules\nNo memory rules recorded yet."})

# Serve generated active assets dynamically
@app.route('/outputs/<path:filename>')
def serve_output_file(filename):
    active_path = agent_state.output_dir
    return send_from_directory(active_path, filename)

# Creators Roster API Endpoints
@app.route('/api/creators', methods=['GET'])
def get_creators():
    try:
        orch = get_orchestrator()
        creators = orch.scouter.load_creators()
        return jsonify({"status": "success", "creators": creators})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/creators', methods=['POST'])
def add_creator():
    data = request.json or {}
    name = data.get("name", "").strip()
    url = data.get("url", "").strip()
    if not name or not url:
        return jsonify({"status": "error", "message": "Name and URL are required"}), 400
        
    try:
        orch = get_orchestrator()
        creators = orch.scouter.load_creators()
        
        handle = url
        if "youtube.com/" in handle:
            parts = handle.split("youtube.com/")
            if len(parts) > 1:
                sub_parts = parts[1].split("/")
                for p in sub_parts:
                    if p.startswith("@"):
                        handle = p
                        break
        if not handle.startswith("@"):
            handle = "@" + handle.lstrip("@")
            
        exists = any(c.get("handle", "").lower() == handle.lower() for c in creators)
        if exists:
            return jsonify({"status": "error", "message": f"Creator with handle '{handle}' already exists"}), 400
            
        new_creator = {
            "name": name,
            "youtube_url": f"https://www.youtube.com/{handle}",
            "handle": handle,
            "enabled": True,
            "subscribers": None,
            "marginal_growth": None,
            "last_scraped": None,
            "subscribers_history": []
        }
        creators.append(new_creator)
        orch.scouter.save_creators(creators)
        return jsonify({"status": "success", "creators": creators})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/creators/toggle', methods=['POST'])
def toggle_creator():
    data = request.json or {}
    handle = data.get("handle", "").strip()
    if not handle:
        return jsonify({"status": "error", "message": "Handle is required"}), 400
        
    try:
        orch = get_orchestrator()
        creators = orch.scouter.load_creators()
        updated = False
        for c in creators:
            if c.get("handle", "").lower() == handle.lower():
                c["enabled"] = not c.get("enabled", True)
                updated = True
                break
        if updated:
            orch.scouter.save_creators(creators)
            return jsonify({"status": "success", "creators": creators})
        return jsonify({"status": "error", "message": "Creator not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/creators/delete', methods=['POST'])
def delete_creator():
    data = request.json or {}
    handle = data.get("handle", "").strip()
    if not handle:
        return jsonify({"status": "error", "message": "Handle is required"}), 400
        
    try:
        orch = get_orchestrator()
        creators = orch.scouter.load_creators()
        original_len = len(creators)
        creators = [c for c in creators if c.get("handle", "").lower() != handle.lower()]
        if len(creators) < original_len:
            orch.scouter.save_creators(creators)
            return jsonify({"status": "success", "creators": creators})
            
        return jsonify({"status": "error", "message": "Creator not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/scout_matrix', methods=['POST'])
def scout_matrix():
    try:
        data = request.json or {}
        force_scrape = data.get("force_scrape", False)
        orch = get_orchestrator()
        print(f"[SERVER] Running YouTube Scraper & Topic Matrix ranking (force_scrape={force_scrape})...")
        res = orch.scouter.scout_creator_trends(force_scrape=force_scrape)
        
        with agent_state.lock:
            agent_state.trends = [
                {
                    "title": t["topic_title"],
                    "niche": "Wealth Management",
                    "why_trending": t["description"],
                    "virality": 10 - t["total_ranking"] if (10 - t["total_ranking"]) > 1 else 5,
                    "hook": t["description"]
                }
                for t in res.get("topics", [])
            ]
            agent_state.creator_trends = res.get("topics", [])
            agent_state.grok_trends = res.get("grok_trends", [])
            
            # Map creators
            creators_status = []
            for c in res.get("creators", []):
                creators_status.append({
                    "name": c.get("name", "Unknown"),
                    "handle": c.get("handle", c.get("yt", "")),
                    "subscribers": c.get("subscribers", 0),
                    "marginal_growth": c.get("marginal_growth", 0),
                    "last_scraped": c.get("last_scraped", "Never")
                })
            agent_state.creators_status = creators_status
            agent_state.step = "topic_selection"
            
        # Write state to state file as well
        state_data = orch._read_state()
        state_data.update({
            "trends": agent_state.trends,
            "creator_trends": agent_state.creator_trends,
            "grok_trends": agent_state.grok_trends,
            "creators_status": agent_state.creators_status,
            "step": "topic_selection"
        })
        orch._write_state(state_data)
        
        return jsonify({"status": "success", "matrix_data": res})
    except Exception as e:
        print(f"? YouTube creator scouter failed: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/logo.png')
def serve_logo():
    assets_dir = os.path.join(WORKSPACE_DIR, "assets")
    return send_from_directory(assets_dir, 'logo.png')

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    print(f"? Mozno Control Room V2 Backend Server initiating on http://localhost:{port}...")
    app.run(host='0.0.0.0', port=port, debug=False)

