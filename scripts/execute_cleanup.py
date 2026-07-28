import os
import shutil

ROOT_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d"

with open("cleanup_plan.txt", "r") as f:
    content = f.read()

remove_section, archive_section = content.split("ARCHIVE:\n")
remove_files = remove_section.replace("REMOVE:\n", "").strip().split("\n")
archive_files = archive_section.strip().split("\n")

for f in remove_files:
    if not f: continue
    path = os.path.join(ROOT_DIR, f)
    if os.path.exists(path):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        except Exception as e:
            print(f"Error removing {f}: {e}")

for f in archive_files:
    if not f: continue
    path = os.path.join(ROOT_DIR, f)
    archive_path = os.path.join(ROOT_DIR, "docs", "archive", os.path.basename(f))
    if os.path.exists(path):
        try:
            shutil.move(path, archive_path)
        except Exception as e:
            print(f"Error archiving {f}: {e}")

# Additional mass cleanup of pycache and egg-info and big dirs
for root, dirs, files in os.walk(ROOT_DIR, topdown=False):
    if "venv_new" in root or ".git" in root:
        continue
    for d in dirs:
        if d in ("__pycache__", ".pytest_cache", "voice_cache") or d.endswith(".egg-info"):
            dir_path = os.path.join(root, d)
            try:
                shutil.rmtree(dir_path)
            except:
                pass
                
# Remove dist
dist_dir = os.path.join(ROOT_DIR, "dist")
if os.path.exists(dist_dir):
    shutil.rmtree(dist_dir)

# Create community files
with open(os.path.join(ROOT_DIR, "CODE_OF_CONDUCT.md"), "w") as f:
    f.write("# Code of Conduct\n\nPlease follow standard open source community guidelines.")
    
with open(os.path.join(ROOT_DIR, "SECURITY.md"), "w") as f:
    f.write("# Security Policy\n\nPlease report vulnerabilities via private email.")

# Symlink or copy CONTRIBUTING.md to root
src_contrib = os.path.join(ROOT_DIR, "docs", "development", "contributing.md")
if os.path.exists(src_contrib):
    shutil.copy(src_contrib, os.path.join(ROOT_DIR, "CONTRIBUTING.md"))

print("Cleanup complete.")
