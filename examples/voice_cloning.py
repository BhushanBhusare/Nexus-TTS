from nexus_tts.engine import TTSEngine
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
