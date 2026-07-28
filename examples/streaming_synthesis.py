from nexus_tts.engine import TTSEngine
import time

def text_generator():
    yield "This is the first chunk of text."
    time.sleep(0.5)
    yield "This is the second chunk of text arriving later."
    time.sleep(0.5)
    yield "And this is the final chunk."

def main():
    engine = TTSEngine()
    print("Streaming synthesis started...")
    engine.stream(text_generator())
    engine.wait()
    engine.shutdown()

if __name__ == '__main__':
    main()
