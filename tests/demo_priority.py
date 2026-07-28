import sys
import os
import logging
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from nexus_tts.pipeline import TTSPipeline

# Configure logging to capture debug output
logging.basicConfig(level=logging.INFO, format="%(message)s")

pipeline = TTSPipeline(debug=True)

test_strings = [
    "v1.2.3",
    "12:30",
    "5e10",
    "10^6"
]

print("\n--- Priority Engine Conflict Resolution Demonstration ---")
for text in test_strings:
    print(f"\n--- Input: {text} ---")
    pipeline.process(text)
