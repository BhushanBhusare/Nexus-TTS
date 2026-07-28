# Package Usage Guide

Nexus TTS is designed to be easily embedded into larger applications, such as voice assistants, video games, or accessibility tools.

## Adding Nexus as a Dependency

If you are developing a Python project and want to use Nexus TTS, you should add it to your project's `requirements.txt`:

```text
nexus_tts>=0.9.0
```

And install it:
```bash
pip install -r requirements.txt
```

## Recommended Project Layout

When integrating Nexus TTS into a broader application, we recommend keeping your custom voices and configuration separated from your core logic.

```text
MyAssistant/
├── main.py
├── assistant.py
├── requirements.txt
└── assets/
    └── voices/
        ├── jarvis.wav
        └── friday.wav
```

## Integration Example

Here is a complete example of how to wrap Nexus TTS inside an Assistant class.

```python
# assistant.py
import os
from nexus_tts import TTSEngine, TTSConfig

class MyAssistant:
    def __init__(self):
        print("Booting Assistant...")
        
        # Configure Nexus to look for voices in the assets/voices/ directory
        # relative to this script's location.
        base_dir = os.path.dirname(os.path.abspath(__file__))
        voice_dir = os.path.join(base_dir, "assets", "voices")
        
        config = TTSConfig(
            voice_dirs=[voice_dir],
            min_chunk_length=15 # Optimize for rapid streaming
        )
        
        # Initialize the engine
        self.tts = TTSEngine(config=config)
        self.default_voice = "jarvis"

    def respond(self, text: str):
        """Generates a response and speaks it aloud."""
        print(f"Assistant: {text}")
        self.tts.speak(text, profile_name=self.default_voice)

# main.py
if __name__ == "__main__":
    from assistant import MyAssistant
    
    bot = MyAssistant()
    bot.respond("System initialization complete. All systems are online.")
```

## Advanced Configurations

You can inject overrides dynamically without modifying `TTSConfig` at the class level by passing them directly into `engine.speak()`.

```python
# Speak slower
engine.speak("This is very slow.", speed=0.5)

# Bypass pronunciation rules temporarily
engine.speak("Dr. Smith lives on St. John Blvd.", apply_pronunciation_rules=False)
```
