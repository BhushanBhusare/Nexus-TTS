# Migration from Legacy TTS to Nexus TTS

In Version 0.9.0, the repository was transformed from an application-centric monolith into the reusable `nexus_tts` package.

If your project was using the older version of the codebase where you imported directly from the `tts` directory, you will notice that the `tts` directory still exists in the repository, but it is empty except for an `__init__.py` file.

## The Compatibility Shim

To ensure that legacy applications do not break, we have implemented a backward compatibility shim using Python's `sys.meta_path`. 

If you have old code that looks like this:
```python
from tts.engine import TTSEngine
from tts.config import TTSConfig
from tts.adapters.types import SpeechRequest
```

It will **still work perfectly**. The shim intercepts the `import tts.*` command at runtime and automatically points it to the equivalent module in `nexus_tts.*`. It guarantees that both `tts` and `nexus_tts` share the exact same objects in memory, ensuring that strict type checks (e.g. `isinstance(req, SpeechRequest)`) do not fail.

## Why You Should Migrate

While the shim works, you should update your codebase to import directly from `nexus_tts`:

```python
from nexus_tts import TTSEngine, TTSConfig
```

**Reasons to migrate:**
1. **IDE Support**: Static analyzers and IDE auto-complete (like Pylance/MyPy) cannot resolve dynamic `sys.meta_path` hooks. Your IDE will likely show "Module not found" warnings for `tts` imports.
2. **Future Proofing**: The `tts/` shim directory will eventually be deprecated and removed in Version 2.0.

## How to Migrate

Simply perform a project-wide find-and-replace:
- Find: `from tts`
- Replace: `from nexus_tts`
- Find: `import tts.`
- Replace: `import nexus_tts.`
