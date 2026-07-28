import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from nexus_tts.pipeline import TTSPipeline
from nexus_tts.chunker import TextChunker

class TestProsodyStreaming(unittest.TestCase):
    def setUp(self):
        self.pipeline = TTSPipeline(debug=False)

    def test_neutral_sentence(self):
        text = "The quick brown fox jumps over the lazy dog."
        processed = self.pipeline.process(text)
        self.assertEqual(processed, text)

    def test_positive_sentence(self):
        text = "The morning sun gently filtered through the large window, casting a warm glow across the quiet room."
        processed = self.pipeline.process(text)
        self.assertTrue(processed.endswith("!"))
        # Should only have one exclamation mark at the end
        self.assertEqual(processed.count("!"), 1)

    def test_negative_sentence(self):
        text = "[sad] The entire coastal village was gone."
        processed = self.pipeline.process(text)
        print("Negative Processed:", processed)
        self.assertTrue(processed.endswith("…"))
        # Should only have one ellipsis at the end
        self.assertEqual(processed.count("…"), 1)

    def test_multi_sentence_paragraph(self):
        text = "Hello world. I am so happy today! This is great."
        processed = self.pipeline.process(text)
        self.assertTrue(processed.endswith("!"))

    def test_reproduction_paragraph(self):
        text = "The morning sun gently filtered through the large window, casting a warm glow across the quiet room. On the wooden desk, a steaming cup of freshly brewed coffee sat right next to an open notebook filled with handwritten ideas. Outside, birds chirped softly from the branches of a tall oak tree, welcoming the start of a brand new day. It was the perfect moment to pause, breathe deeply, and focus on the tasks ahead."
        
        chunker = TextChunker()
        chunks = list(chunker.split(text))
        out_chunks = [self.pipeline.process(c) for c in chunks]
        
        for out in out_chunks:
            words = out.split()
            exclamations = sum(1 for w in words if '!' in w)
            self.assertLessEqual(exclamations, 1)

    def test_number_and_currency_normalization(self):
        text = "I paid $42 for this amazing item."
        processed = self.pipeline.process(text)
        self.assertIn("forty-two dollars", processed.lower())
        self.assertTrue(processed.endswith("!"))

    def test_long_form_text(self):
        text = "We are thrilled to announce our new product line. It features state-of-the-art technology and beautiful design."
        processed = self.pipeline.process(text)
        self.assertGreater(len(processed), 0)

    def test_literal_placeholder_in_input(self):
        text = "The user typed __TOKEN_1234567890abcdef1234567890abcdef__ in the chat."
        processed = self.pipeline.process(text)
        # Should remain unharmed and processed correctly
        self.assertIn("__TOKEN_1234567890abcdef1234567890abcdef__", processed)

    def test_consecutive_and_multiple_locked_tokens(self):
        # The pipeline will convert $42 to forty-two dollars, and $50 to fifty dollars.
        # These are locked tokens. If they are consecutive, we must preserve them.
        text = "I paid $42, $50, and $100."
        processed = self.pipeline.process(text)
        self.assertIn("forty-two dollars", processed.lower())
        self.assertIn("fifty dollars", processed.lower())
        self.assertIn("one hundred dollars", processed.lower())

    def test_urls_and_emails(self):
        text = "Contact me at user@example.com or visit https://nexus.tts for more info."
        processed = self.pipeline.process(text)
        # URLs/Emails might be expanded by the pipeline (e.g. dot com), but should not break
        self.assertIn("user", processed)
        self.assertIn("example", processed)
        self.assertIn("nexus", processed)
        self.assertIn("tts", processed)

    def test_emojis_and_mixed_text(self):
        # Emojis should be stripped by RobustnessLayer
        text = "Hello world! 🚀 This is mixed text 😊 with emojis."
        processed = self.pipeline.process(text)
        self.assertNotIn("🚀", processed)
        self.assertNotIn("😊", processed)
        self.assertTrue("Hello world!" in processed)

    def test_multilingual_text(self):
        text = "El niño está jugando in the park."
        processed = self.pipeline.process(text)
        # Accented characters should be preserved or normalized appropriately
        self.assertIn("niño", processed)

    def test_nested_punctuation(self):
        text = "Wait... what?! You don't mean it (do you)?"
        processed = self.pipeline.process(text)
        # The pipeline reduces '?!' to '?' and '...' to '.'
        self.assertIn("what?", processed)
        
    def test_quoted_dialogue(self):
        text = '"Hello," she said, "how are you today?"'
        processed = self.pipeline.process(text)
        self.assertTrue(processed.endswith('?"') or processed.endswith('? "') or processed.endswith('?'))

if __name__ == '__main__':
    unittest.main()
