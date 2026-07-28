# Error Handling & Troubleshooting Guide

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
