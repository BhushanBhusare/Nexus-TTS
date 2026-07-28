import os
import re
import shutil

ROOT_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d"

def run_audit():
    large_files = []
    secrets = []
    remove_candidates = []
    archive_candidates = []
    keep_files = []
    
    # 1. GitHub Community Files
    required_github = ["CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md"]
    missing_github = [f for f in required_github if not os.path.exists(os.path.join(ROOT_DIR, f))]
    
    # Secret Regex (Basic scan)
    secret_patterns = [
        (r"(?i)api[_-]?key\s*=\s*['\"][A-Za-z0-9_-]+['\"]", "API Key"),
        (r"(?i)hf_[A-Za-z0-9]{34}", "Hugging Face Token"),
        (r"(?i)ghp_[A-Za-z0-9]{36}", "GitHub PAT"),
        (r"C:\\Users\\", "Absolute Path (Windows)")
    ]

    for root, dirs, files in os.walk(ROOT_DIR):
        # Ignore irrelevant large dirs like venv
        if "venv_new" in root or ".git" in root:
            continue
            
        for file in files:
            path = os.path.join(root, file)
            rel_path = os.path.relpath(path, ROOT_DIR)
            
            # File size audit
            size_mb = os.path.getsize(path) / (1024 * 1024)
            if size_mb > 10:
                large_files.append((rel_path, size_mb))
                
            # Secrets audit (only on text files)
            if file.endswith(('.py', '.md', '.txt', '.yaml', '.toml')):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        for pattern, desc in secret_patterns:
                            if re.search(pattern, content):
                                secrets.append((rel_path, desc))
                except Exception:
                    pass
            
            # Categorize
            if "docs\\archive" in rel_path:
                keep_files.append(rel_path)
            elif file in ["import_profile.log", "warm_synth.prof"]:
                remove_candidates.append(rel_path)
            elif "__pycache__" in rel_path or ".pytest_cache" in rel_path or ".egg-info" in rel_path:
                remove_candidates.append(rel_path)
            elif file.endswith(('.pyc', '.pyo', '.pyd')):
                remove_candidates.append(rel_path)
            elif "voice_cache\\" in rel_path and not file.endswith('.md'):
                remove_candidates.append(rel_path) # the cache contents
            elif "scripts\\stress_" in rel_path or "scripts\\benchmark_" in rel_path:
                archive_candidates.append(rel_path) # these are dev artifacts
            else:
                keep_files.append(rel_path)
                
    # Report
    print("=== MISSING GITHUB FILES ===")
    for f in missing_github:
        print(f"Missing: {f}")
        
    print("\n=== LARGE FILES (> 10MB) ===")
    for f, size in large_files:
        print(f"{f}: {size:.2f} MB")
        
    print("\n=== SECRETS FOUND ===")
    if not secrets:
        print("None detected.")
    else:
        for f, desc in set(secrets):
            print(f"{f}: {desc}")
            
    print(f"\n=== INVENTORY ===")
    print(f"Files to keep: {len(keep_files)}")
    print(f"Files to remove: {len(remove_candidates)}")
    print(f"Files to archive: {len(archive_candidates)}")
    
    with open("cleanup_plan.txt", "w") as f:
        f.write("REMOVE:\n" + "\n".join(remove_candidates) + "\n\nARCHIVE:\n" + "\n".join(archive_candidates))

if __name__ == '__main__':
    run_audit()
