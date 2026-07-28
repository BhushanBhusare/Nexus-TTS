# Quick Start Guide

You can get Nexus TTS up and running in your Python projects in under 5 minutes.

## 1. Basic Synthesis

The core entry point for the package is the `TTSEngine`. Creating an instance automatically loads the models, warms up the pipeline, and prepares for ultra-fast generation.

```python
from nexus_tts import TTSEngine

# Initialize the engine (loads models into memory)
engine = TTSEngine()

# Synthesize and play audio natively
engine.speak("Hello World, Nexus TTS is fully operational.")
```

By default, this will synthesize using the built-in system voice.

## 2. Using Built-in Voices

Nexus TTS ships with several high-quality built-in voices. To use a specific voice, simply pass its profile name to the `speak()` method.

```python
# Speak with a specific voice profile
engine.speak("This is the Jarvis profile.", profile_name="jarvis")

# Speak with another profile
engine.speak("And this is the Alisha profile.", profile_name="alisha")
```

## 3. Real-Time Streaming

One of the defining features of Nexus TTS is **Chunked Streaming Synthesis**. 
By default, the engine breaks large paragraphs into semantic chunks and pipes them instantly to the audio buffer. This means the engine starts playing the first sentence *before* it has even finished generating the third sentence!

You don't have to write any complex asynchronous code—the engine handles it under the hood.

```python
# This long paragraph will begin playing almost instantly. 
# As the first sentence plays, the background thread generates the rest.
text = """
    Welcome to Nexus TTS.
    Our architecture is built heavily around streaming chunk-by-chunk generation.
    Because of this, you will notice incredibly low time-to-first-byte latency.
"""

engine.speak(text, profile_name="jarvis")
```

## 4. Configuration

If you need more control over how the engine behaves—such as changing where it looks for voices or how large the chunking buffers should be—you can pass a `TTSConfig` object during initialization.

```python
from nexus_tts import TTSEngine, TTSConfig

# Create a custom configuration
config = TTSConfig(
    # Add a custom directory where you store your own cloned .wav files
    voice_dirs=["./my_voices", "./downloaded_voices"],
    
    # Adjust streaming chunk sizes (e.g. smaller sizes = faster first-byte latency)
    min_chunk_length=15,
    
    # Adjust the audio player buffer
    pre_buffer_size=1
)

# Initialize the engine with your custom config
engine = TTSEngine(config=config)
engine.speak("I am now running with custom configuration!")
```

## Next Steps

- Want to use your own voice or clone a celebrity? See the [Voice Cloning Guide](../guides/voice_cloning.md).
- Want to integrate Nexus TTS as a backend for a larger app? See [Package Usage](../guides/package_usage.md).
