import sys
import os

# Add src to pythonpath so we can import nexus_tts
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from nexus_tts.chunker import TextChunker
from nexus_tts.pipeline import TTSPipeline

def main():
    text = "The morning sun gently filtered through the large window, casting a warm glow across the quiet room. On the wooden desk, a steaming cup of freshly brewed coffee sat right next to an open notebook filled with handwritten ideas. Outside, birds chirped softly from the branches of a tall oak tree, welcoming the start of a brand new day. It was the perfect moment to pause, breathe deeply, and focus on the tasks ahead."

    print("--- Chunker Analysis ---")
    chunker = TextChunker()
    chunks = chunker.split(text)
    
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i}: '{chunk}'")
        
    print("\n--- Pipeline Processing ---")
    pipeline = TTSPipeline(debug=False)
    
    for i, chunk in enumerate(chunks):
        formatted = pipeline.process(chunk)
        print(f"Processed Chunk {i}: '{formatted}'")

if __name__ == '__main__':
    main()
