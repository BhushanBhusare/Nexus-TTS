import os
import shutil

DOCS_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\docs"
EXAMPLES_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\examples"

# --- 7. Error Handling Guide ---
error_ref_content = """# Error Handling & Troubleshooting Guide

Common errors and solutions.

### Missing Voice
**Symptom**: `RuntimeError: Voice profile 'jarvis' not found.`
**Solution**: Verify the profile name exactly matches the `.wav` or `.safetensors` filename. Ensure the `voice_dirs` list in `TTSConfig` points to the correct absolute or relative path.

### Invalid WAV
**Symptom**: `ValueError: Audio is not a valid WAV file.`
**Solution**: Ensure cloned voice files are standard 16-bit PCM WAV files sampled at 24000Hz. Do not use `.mp3` or `.m4a`.

### Cache Rebuild
**Symptom**: Stale voices after replacing a `.wav` file.
**Solution**: Nexus TTS caches embeddings. Delete the `voice_cache/` directory to force a rebuild.
"""
with open(os.path.join(DOCS_DIR, "guides", "error_handling.md"), "w", encoding="utf-8") as f:
    f.write(error_ref_content)

# --- 8. Compatibility Matrix ---
compat_content = """# Compatibility Matrix

| Dependency | Minimum Version | Recommended Version | Supported OS |
|------------|-----------------|---------------------|--------------|
| **Python** | 3.10            | 3.12                | Windows, Linux, macOS |
| **PyTorch**| 2.1.0           | 2.3.0+              | All |
| **NumPy**  | 1.22.0          | 2.0.0               | All |

*Note: For GPU acceleration, install the CUDA variant of PyTorch.*
"""
with open(os.path.join(DOCS_DIR, "getting_started", "compatibility.md"), "w", encoding="utf-8") as f:
    f.write(compat_content)

# --- 9. Architecture Diagram ---
arch_content = """# Architecture Overview

```mermaid
graph TD;
    App[Application] --> TTSEngine;
    TTSEngine --> Chunker[Text Chunker];
    Chunker --> Pipeline[NLP Pipeline];
    Pipeline --> Registry[Rule Registry];
    Registry --> Worker[Synthesis Worker Queue];
    Worker --> Backend[Backend / Pocket TTS];
    Backend --> Player[Audio Playback];
```

The system streams text chunks from the top layer directly through to audio playback.
"""
with open(os.path.join(DOCS_DIR, "architecture", "architecture.md"), "w", encoding="utf-8") as f:
    f.write(arch_content)

# --- 10. Text Normalization ---
norm_content = """# Text Normalization Guide

Nexus TTS includes a Context-Aware NLP Engine.

### Supported Rules
- **Numbers**: `1000` -> `one thousand`
- **Currencies**: `$50` -> `fifty dollars`
- **Repetitions**: `111111` -> Prosodic boundaries to prevent hallucinations.
- **Dates & Times**: Supported natively via Regex Rule Registry.

### Locale Support
Default locale is `en-US`. Future releases will support pluggable locales.
"""
with open(os.path.join(DOCS_DIR, "guides", "text_normalization.md"), "w", encoding="utf-8") as f:
    f.write(norm_content)

# --- 11. Developer Docs ---
dev_content = """# Developer Guide

### Setup
```bash
pip install -r requirements-dev.txt
pip install -e .
```

### Running Tests
```bash
pytest tests/
```

### Pull Request Workflow
1. Fork and branch.
2. Ensure `pytest` passes 100%.
3. Add a benchmark if optimizing performance.
"""
with open(os.path.join(DOCS_DIR, "development", "contributing.md"), "w", encoding="utf-8") as f:
    f.write(dev_content)

print("Additional docs generated.")
