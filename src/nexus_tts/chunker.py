# tts/chunker.py
import re
from typing import List, Generator

class TextChunker:
    """
    Hybrid Streaming Chunker for TTS.
    Combines strict sentence integrity with adaptive incremental sizing
    to achieve low Time-To-First-Audio while preserving natural prosody.
    """
    
    def __init__(self):
        # Incremental Configuration
        self.BASE = 50
        self.STEP = 40
        self.MAX = 180
        
        # Primary boundaries: strictly complete sentences
        self.sentence_pattern = r'([\.\?\!])\s+'
        
        # Fallback boundaries: clauses (used only if buffer > MAX)
        self.clause_pattern = r'([\,;:])\s+'
        
    def _get_target_size(self, chunk_index: int) -> int:
        return min(self.BASE + (self.STEP * chunk_index), self.MAX)

    def split(self, text: str) -> List[str]:
        return list(self.stream_split([text]))

    def stream_split(self, text_input) -> Generator[str, None, None]:
        buffer = ""
        chunk_index = 0
        
        iterator = text_input if hasattr(text_input, '__iter__') and not isinstance(text_input, str) else [text_input]

        for segment in iterator:
            if not segment: continue
            buffer += segment
            
            # Continuously process the buffer
            while True:
                buffer = buffer.lstrip()
                if not buffer:
                    break
                    
                target_size = self._get_target_size(chunk_index)
                
                # Case A: Check for completed sentences
                matches = list(re.finditer(self.sentence_pattern, buffer))
                best_match = None
                
                for i, m in enumerate(matches):
                    length = m.end()
                    
                    if length > self.MAX:
                        break # Exceeds MAX, leave for fallback logic
                        
                    # Lookahead Optimization: merge tiny upcoming sentences
                    next_boundary = matches[i+1].end() if (i + 1) < len(matches) else -1
                    if next_boundary != -1:
                        lookahead_size = next_boundary - length
                        if lookahead_size < 40 and next_boundary <= self.MAX:
                            continue # Skip this boundary, merge with the next one
                            
                    # Core Decision Logic: if buffer >= 70% of target, yield immediately
                    if length >= target_size * 0.7:
                        best_match = m
                        break
                        
                if best_match:
                    split_idx = best_match.end()
                    chunk = buffer[:split_idx].strip()
                    yield chunk
                    buffer = buffer[split_idx:]
                    chunk_index += 1
                    continue
                    
                # Case C: Buffer exceeds MAX without finding a valid sentence boundary
                if len(buffer) >= self.MAX:
                    clause_matches = list(re.finditer(self.clause_pattern, buffer))
                    fallback_split = -1
                    
                    # Search backwards for the best clause split
                    for cm in reversed(clause_matches):
                        if cm.end() <= self.MAX and cm.end() > 40:
                            fallback_split = cm.end()
                            break
                            
                    if fallback_split != -1:
                        chunk = buffer[:fallback_split].strip()
                        yield chunk
                        buffer = buffer[fallback_split:]
                        chunk_index += 1
                        continue
                        
                    # Extreme Fallback: Split on words (spaces)
                    space_idx = buffer.rfind(' ', 0, self.MAX)
                    if space_idx != -1:
                        chunk = buffer[:space_idx].strip()
                        yield chunk
                        buffer = buffer[space_idx:]
                        chunk_index += 1
                        continue
                        
                    # Panic Fallback: Hard cut
                    chunk = buffer[:self.MAX].strip()
                    yield chunk
                    buffer = buffer[self.MAX:]
                    chunk_index += 1
                    continue
                    
                # Case B: No sentence boundary met threshold and buffer < MAX
                # Keep buffering, wait for next segment
                break

        # Final flush
        if buffer.strip():
            yield buffer.strip()
