from nexus_tts.engine import TTSEngine

def main():
    engine = TTSEngine()
    print("Synthesizing basic text...")
    engine.speak("Hello, welcome to Nexus TTS version 1.0.", blocking=True)
    engine.shutdown()

if __name__ == '__main__':
    main()
