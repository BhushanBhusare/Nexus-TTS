# Architecture Overview

```mermaid
graph TD;
    App[Application] --> TTSEngine;
    TTSEngine --> Chunker[Text Chunker];
    Chunker --> Pipeline[NLP Pipeline];
    Pipeline --> Registry[Rule Registry];
    Registry --> Worker[Synthesis Worker Queue];
    Worker --> Backend[Backend / Pocket TTS];
    Backend --> Player[Audio Playback];
```

The system streams text chunks from the top layer directly through to audio playback.
