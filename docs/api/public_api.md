# Public API Reference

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
