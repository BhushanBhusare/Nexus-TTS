# Configuration Reference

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
