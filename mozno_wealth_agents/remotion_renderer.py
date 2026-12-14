import os
import json
import subprocess
import shutil

class RemotionRenderer:
    """
    Interfaces with the Mozno Remotion suite to dynamically pass props
    and render vertical high-retention video.
    """
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.remotion_dir = os.path.join(self.base_dir, 'remotion_engine')
        
    def render_composition(self, output_path, props=None, frames=None):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        props_arg = []
        if props:
            props_json = json.dumps(props)
            props_arg = [f"--props={props_json}"]
            
        frames_arg = []
        if frames:
            frames_arg = [f"--frames={frames}"]
            
        cmd = [
            "cmd.exe", "/c",
            "npx", "remotion", "render", "MoznoVideo",
            output_path
        ] + props_arg + frames_arg
        
        print(f"[REMOTION] Executing render to: {output_path}...")
        res = subprocess.run(cmd, cwd=self.remotion_dir, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[REMOTION ERROR] Render failed: {res.stderr}")
            return False, res.stderr
        print(f"[REMOTION SUCCESS] Render finished: {output_path}")
        return True, res.stdout

if __name__ == '__main__':
    renderer = RemotionRenderer()
    print("Remotion renderer initialized successfully.")
