# Frequently Asked Questions

**Q: Why does the first synthesis take longer?**
A: ML models (e.g., PyTorch flow models) require lazy-loading into RAM/VRAM on the first generation (Cold Start). Subsequent generations (Warm Starts) are cached.

**Q: Can I use multiple voice directories?**
A: Yes! Use `TTSConfig(voice_dirs=["dir1", "dir2"])`.

**Q: Is `engine.speak()` thread-safe?**
A: Yes, it places jobs onto a thread-safe queue. However, `blocking=True` will wait for *all* jobs in the queue to drain.
