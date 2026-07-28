# Text Normalization Guide

Nexus TTS includes a Context-Aware NLP Engine.

### Supported Rules
- **Numbers**: `1000` -> `one thousand`
- **Currencies**: `$50` -> `fifty dollars`
- **Repetitions**: `111111` -> Prosodic boundaries to prevent hallucinations.
- **Dates & Times**: Supported natively via Regex Rule Registry.

### Locale Support
Default locale is `en-US`. Future releases will support pluggable locales.
