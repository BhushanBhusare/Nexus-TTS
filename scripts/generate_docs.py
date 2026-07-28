import os
import shutil

DOCS_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\docs"
EXAMPLES_DIR = r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\examples"

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

ensure_dir(os.path.join(DOCS_DIR, "archive"))
ensure_dir(os.path.join(DOCS_DIR, "api"))
ensure_dir(os.path.join(DOCS_DIR, "architecture"))
ensure_dir(os.path.join(DOCS_DIR, "development"))
ensure_dir(os.path.join(DOCS_DIR, "getting_started"))
ensure_dir(os.path.join(DOCS_DIR, "guides"))
ensure_dir(EXAMPLES_DIR)

# --- Move Obsolete Files ---
if os.path.exists(os.path.join(DOCS_DIR, "voice_cloning.md")):
    shutil.move(os.path.join(DOCS_DIR, "voice_cloning.md"), os.path.join(DOCS_DIR, "archive", "voice_cloning.md"))


# --- 1. README.md ---
readme_content = """# Nexus TTS

Nexus TTS is a highly optimized, modular, and extensible Text-to-Speech engine built for v1.0 production workloads. It features a streaming pipeline, Just-In-Time (JIT) initialization, Voice Cloning, and a robust NLP Text Normalization Engine.

## Features
- **Streaming Audio**: Yields audio chunks as they are generated for minimal Time-To-First-Audio.
- **Voice Cloning**: Automatic inference of voice profiles from raw `.wav` or `.safetensors`.
- **Text Normalization**: Context-aware NLP engine for currencies, dates, measurements, and numbers.
- **Lazy Initialization**: Millisecond-level Engine construction.
- **Extensible Architecture**: Rule Registry for NLP, Backend Registry for ML adapters.

## Quick Start
```bash
pip install -e .
```
See `docs/getting_started/quick_start.md` for basic usage.

## Documentation
- [Installation Guide](docs/getting_started/installation.md)
- [Quick Start](docs/getting_started/quick_start.md)
- [Configuration Reference](docs/getting_started/configuration.md)
- [Public API Reference](docs/api/public_api.md)
- [Voice Cloning Guide](docs/guides/voice_cloning.md)
- [Text Normalization Guide](docs/guides/text_normalization.md)
- [Performance Guide](docs/guides/performance.md)
- [Error Handling Guide](docs/guides/error_handling.md)
- [FAQ](docs/guides/faq.md)

## Roadmap
**v1.1**
- Async synthesis API (`speak_async()`)
- ONNX / C++ optimized runtimes for PyTorch bypass
- Granular LRU caching

**v1.2**
- SSML support
- User lexicons and advanced prosody controls

**v1.3+**
- Multilingual normalization (`es`, `fr`, etc.)
- Enterprise plugin ecosystem

## License
MIT License
"""
with open(r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\README.md", "w", encoding="utf-8") as f:
    f.write(readme_content)


# --- 2. CHANGELOG.md ---
changelog_content = """# Changelog

## [1.0.0] - 2026-07-28
### Added
- **Streaming Pipeline**: `engine.stream()` for real-time audio playback.
- **Voice Cloning**: Automatic profiling from `voice_dirs`.
- **Text Normalization Engine**: Tokenizer, Context Inference, and priority Rule Registry.
- **Performance Optimization**: JIT Lazy loading for < 100ms startup.
- **Robustness**: Bounded memory growth and thread-safe queues.
- **Documentation**: Extensive repository-wide documentation audit and sync.
- **Packaging**: Standardized `pip` wheels and `pyproject.toml`.
"""
with open(r"D:\Project\Project_ Pillars\TTS\tts_engine_v9_d\CHANGELOG.md", "w", encoding="utf-8") as f:
    f.write(changelog_content)


# --- 3. EXAMPLES ---
example_basic = """from nexus_tts.engine import TTSEngine

def main():
    engine = TTSEngine()
    print("Synthesizing basic text...")
    engine.speak("Hello, welcome to Nexus TTS version 1.0.", blocking=True)
    engine.shutdown()

if __name__ == '__main__':
    main()
"""
with open(os.path.join(EXAMPLES_DIR, "basic_synthesis.py"), "w", encoding="utf-8") as f:
    f.write(example_basic)

example_streaming = """from nexus_tts.engine import TTSEngine
import time

def text_generator():
    yield "This is the first chunk of text."
    time.sleep(0.5)
    yield "This is the second chunk of text arriving later."
    time.sleep(0.5)
    yield "And this is the final chunk."

def main():
    engine = TTSEngine()
    print("Streaming synthesis started...")
    engine.stream(text_generator())
    engine.wait()
    engine.shutdown()

if __name__ == '__main__':
    main()
"""
with open(os.path.join(EXAMPLES_DIR, "streaming_synthesis.py"), "w", encoding="utf-8") as f:
    f.write(example_streaming)

example_cloning = """from nexus_tts.engine import TTSEngine
from nexus_tts.config import TTSConfig

def main():
    config = TTSConfig(voice_dirs=["./my_voices"])
    engine = TTSEngine(config)
    
    # Place a 'jarvis.wav' or 'jarvis.safetensors' in ./my_voices/
    # The profile name corresponds to the filename without extension.
    engine.speak("Voice cloning is active.", profile_name="jarvis", blocking=True)
    engine.shutdown()

if __name__ == '__main__':
    main()
"""
with open(os.path.join(EXAMPLES_DIR, "voice_cloning.py"), "w", encoding="utf-8") as f:
    f.write(example_cloning)


# --- 4. API Reference ---
api_ref_content = """# Public API Reference

## `nexus_tts.engine.TTSEngine`
Main facade for Text-to-Speech synthesis.

### `__init__(config: Optional[TTSConfig] = None)`
- **Purpose**: Initializes the TTS pipeline, backend registry, and audio workers. Uses Lazy JIT loading.
- **Parameters**: `config` (TTSConfig) - Configuration settings.
- **Thread-Safety**: Safe to construct on any thread.

### `speak(text: str, profile_name: Optional[str] = None, blocking: bool = True)`
- **Purpose**: Synthesizes a full string.
- **Parameters**:
  - `text` (str): Text to synthesize.
  - `profile_name` (str): Desired voice asset ID.
  - `blocking` (bool): Wait until audio finishes.
- **Exceptions**: Raises `ValueError` if text is empty.
- **Thread-Safety**: Thread-safe queue insertion. `blocking=True` blocks the caller thread until the global queue drains.

### `stream(text_generator: Generator[str, None, None], profile_name: Optional[str] = None)`
- **Purpose**: Consumes a generator of text chunks and streams audio.
- **Parameters**: `text_generator` - An iterable of strings.
- **Thread-Safety**: Safe. Returns immediately (Fire-and-forget). Call `wait()` to block.

## `nexus_tts.config.TTSConfig`
- **Purpose**: Data class holding configuration. (See Configuration Reference).
"""
with open(os.path.join(DOCS_DIR, "api", "public_api.md"), "w", encoding="utf-8") as f:
    f.write(api_ref_content)

# --- 5. Config Reference ---
config_ref_content = """# Configuration Reference

The `TTSConfig` object configures Nexus TTS.

| Parameter | Default | Valid Values | Description |
|-----------|---------|--------------|-------------|
| `backend_priority` | `("pocket",)` | tuple of strings | Backends to attempt. |
| `voice_dir` | `None` | path | Legacy single directory for voices. |
| `voice_dirs` | `[]` | list of paths | Multiple directories to scan for assets. |
| `default_voice_profile` | `"alba"` | string | Fallback voice. |
| `sample_rate` | `24000` | int | Audio output sample rate. |
| `synthesis_queue_size` | `5` | int | Max pending chunks. |

### Example
```python
from nexus_tts.config import TTSConfig
config = TTSConfig(voice_dirs=["./assets", "./custom_voices"], default_voice_profile="jarvis")
```
"""
with open(os.path.join(DOCS_DIR, "getting_started", "configuration.md"), "w", encoding="utf-8") as f:
    f.write(config_ref_content)


# --- 6. Guides ---
faq_content = """# Frequently Asked Questions

**Q: Why does the first synthesis take longer?**
A: ML models (e.g., PyTorch flow models) require lazy-loading into RAM/VRAM on the first generation (Cold Start). Subsequent generations (Warm Starts) are cached.

**Q: Can I use multiple voice directories?**
A: Yes! Use `TTSConfig(voice_dirs=["dir1", "dir2"])`.

**Q: Is `engine.speak()` thread-safe?**
A: Yes, it places jobs onto a thread-safe queue. However, `blocking=True` will wait for *all* jobs in the queue to drain.
"""
with open(os.path.join(DOCS_DIR, "guides", "faq.md"), "w", encoding="utf-8") as f:
    f.write(faq_content)

print("Documentation generated successfully.")
