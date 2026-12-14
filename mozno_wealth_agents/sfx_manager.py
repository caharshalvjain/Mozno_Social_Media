import os
import json
import requests
import shutil
from paths import WORKSPACE_DIR, AGENTS_DIR

class SFXManager:
    """
    Downloads and caches sound effects from public-domain sources,
    with a failsafe local fallback to the pre-downloaded whoosh.mp3.
    """
    def __init__(self):
        self.workspace_dir = WORKSPACE_DIR
        self.sfx_dir = os.path.join(self.workspace_dir, "assets", "sfx")
        self.local_whoosh = os.path.join(self.workspace_dir, "assets", "whoosh.mp3")
        os.makedirs(self.sfx_dir, exist_ok=True)
        
        # Predefined stable URLs on archive.org / public repositories
        self.url_map = {
            "whoosh": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3",
            "transition": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3",
            "swoosh": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3",
            "pop": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3", # Fallback to whoosh if pop not found
            "dramatic_hit": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3",
            "riser": "https://archive.org/download/cartoonwhooshsounds/STHOMWHOOSH.mp3"
        }

    def get_sfx_path(self, name):
        """
        Gets the absolute path to the requested sound effect file,
        downloading it if necessary and caching it.
        """
        name_clean = "".join([c if c.isalnum() else "_" for c in name.lower()]).strip("_")
        if not name_clean:
            name_clean = "whoosh"
            
        target_path = os.path.join(self.sfx_dir, f"{name_clean}.mp3")
        
        # If already cached, return it
        if os.path.exists(target_path):
            return target_path
            
        # Try to download if in URL map
        url = self.url_map.get(name_clean)
        if url:
            try:
                print(f"? SFX Manager: Downloading '{name_clean}' from {url}...")
                r = requests.get(url, timeout=10)
                if r.status_code == 200 and len(r.content) > 1000:
                    with open(target_path, "wb") as f:
                        f.write(r.content)
                    print(f"? Cached sound effect at: {target_path}")
                    return target_path
                else:
                    print(f"?? SFX Manager: Download returned status {r.status_code}. Using local whoosh fallback.")
            except Exception as e:
                print(f"?? SFX Manager: Download failed: {e}. Using local whoosh fallback.")
        
        # Failsafe Fallback: Copy the pre-downloaded local whoosh.mp3 to cache
        if os.path.exists(self.local_whoosh):
            try:
                shutil.copy(self.local_whoosh, target_path)
                print(f"? Success (Fallback): Cloned local whoosh to {target_path}")
                return target_path
            except Exception as e:
                print(f"?? Failed to copy local whoosh fallback: {e}")
                return self.local_whoosh
                
        return self.local_whoosh

if __name__ == "__main__":
    manager = SFXManager()
    path = manager.get_sfx_path("whoosh")
    print(f"Resolved path: {path}")
