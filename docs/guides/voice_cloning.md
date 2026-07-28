# Voice Cloning Guide

Nexus TTS features zero-shot voice cloning. This means you do not need to fine-tune a model or write complex training scripts to add a new voice. 

By simply placing a short, clear `.wav` file into a voice directory, the engine will automatically generate an embedding (a mathematical representation of the voice's characteristics) and synthesize speech using that cloned voice.

---

## 1. How to Add a New Voice

### Step A: Prepare the Audio
Find a clean, 3 to 10-second audio clip of the person speaking. 
- It must be in `.wav` format.
- Ensure there is no background noise or music.

### Step B: Place it in a Voice Directory
Create a folder in your project to hold your custom voices. For example, `my_voices/`.
Place the audio file into that folder.

**Project Structure Example:**
```text
MyProject/
├── main.py
└── my_voices/
    ├── assistant.wav
    └── narrator.wav
```

### Step C: Configure the Engine
When you initialize `TTSEngine`, pass a `TTSConfig` that tells Nexus where your voice directory is located.

```python
from nexus_tts import TTSEngine, TTSConfig

# Point the engine to your custom voice folder
config = TTSConfig(
    voice_dirs=["./my_voices"]
)

engine = TTSEngine(config=config)
```

---

## 2. Profile Names (How to Use the Voice)

Nexus automatically maps the **filename** (without the `.wav` extension) to the **profile name**.

| Filename | Profile Name |
| :--- | :--- |
| `assistant.wav` | `profile_name="assistant"` |
| `narrator.wav` | `profile_name="narrator"` |

To use your cloned voice, simply pass that profile name when calling `speak()`:

```python
engine.speak("Hello! I am now speaking in the cloned assistant voice.", profile_name="assistant")
```

---

## 3. Automatic Embedding Generation (Caching)

Generating a voice embedding from a `.wav` file is computationally expensive. To ensure lightning-fast startup times, Nexus TTS uses an automatic caching system.

### First Run
The first time you call `speak()` with a new voice (e.g., `assistant`), the backend reads the `.wav` file, computes the deep-learning embedding, and saves it as a `.safetensors` file.

```text
# Automatic Cache Generation
voice_cache/
└── assistant.safetensors
```

### Subsequent Runs
The next time you use the `assistant` voice, Nexus entirely bypasses the `.wav` file and instantly loads the pre-computed `.safetensors` cache. This reduces initialization latency to virtually zero.

### Deleting / Regenerating Cache
If you update `assistant.wav` with a better, clearer recording, the old cache will still be used. You must **delete the cache** to force the engine to regenerate it.

Depending on your OS, Nexus stores caches in your local AppData folder by default (e.g., `~/.gemini/nexus_tts_cache/`). You can simply delete the `assistant.safetensors` file from that folder. 
The very next time you run `engine.speak()`, it will automatically regenerate the new cache!

---

## 4. Managing Multiple Voice Directories

You can organize your voices across multiple directories. 

```python
config = TTSConfig(
    voice_dirs=[
        "./user_custom_voices", 
        "./downloaded_voices",
        "./company_default_voices"
    ]
)
```

### Priority Rules
When Nexus searches for a profile name (e.g., `"jarvis"`), it searches the directories **in the exact order** you provided in the `voice_dirs` list.
If a `jarvis.wav` exists in both `./user_custom_voices` and `./company_default_voices`, the one in `./user_custom_voices` will take precedence because it is listed first.

*Note: Custom directories always take precedence over the built-in package voices.*

---

## 5. Troubleshooting & FAQ

**Q: I get a `FileNotFoundError` or `ValueError: Unknown profile_name` when trying to use my voice.**
A: Ensure that the `.wav` file is placed exactly in one of the directories specified in your `voice_dirs` list. Ensure the filename matches the `profile_name` exactly (case-sensitive). 

**Q: The synthesized voice sounds robotic or distorted.**
A: Your reference `.wav` file likely contains background noise, echo, or music. The Pocket TTS model is very sensitive to audio quality. Provide a clean, studio-like acapella recording.

**Q: The voice changed but the cache didn't update.**
A: Nexus does not auto-detect changes to the underlying `.wav` file once the `.safetensors` cache is built. You must manually delete the `.safetensors` file from your cache directory to force regeneration.

**Q: Can I rename a voice?**
A: Yes! Simply rename `assistant.wav` to `new_name.wav`. Note that you will need to delete the old `assistant.safetensors` cache and let it generate a `new_name.safetensors` cache.
