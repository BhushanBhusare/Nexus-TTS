# Nexus TTS

Nexus TTS is a highly optimized, modular, and extensible Text-to-Speech engine built for v1.0 production workloads. It features a streaming pipeline, Just-In-Time (JIT) initialization, Voice Cloning, and a robust NLP Text Normalization Engine.

## Features
- **Streaming Audio**: Yields audio chunks as they are generated for minimal Time-To-First-Audio.
- **Voice Cloning**: Automatic inference of voice profiles from raw `.wav` or `.safetensors`.
- **Text Normalization**: Context-aware NLP engine for currencies, dates, measurements, and numbers.
- **Lazy Initialization**: Millisecond-level Engine construction.
- **Extensible Architecture**: Rule Registry for NLP, Backend Registry for ML adapters.

## Quick Start
```bash
pip install -e .
```
See `docs/getting_started/quick_start.md` for basic usage.

## Documentation
- [Installation Guide](docs/getting_started/installation.md)
- [Quick Start](docs/getting_started/quick_start.md)
- [Configuration Reference](docs/getting_started/configuration.md)
- [Public API Reference](docs/api/public_api.md)
- [Voice Cloning Guide](docs/guides/voice_cloning.md)
- [Text Normalization Guide](docs/guides/text_normalization.md)
- [Performance Guide](docs/guides/performance.md)
- [Error Handling Guide](docs/guides/error_handling.md)
- [FAQ](docs/guides/faq.md)

## Roadmap
**v1.1**
- Async synthesis API (`speak_async()`)
- ONNX / C++ optimized runtimes for PyTorch bypass
- Granular LRU caching

**v1.2**
- SSML support
- User lexicons and advanced prosody controls

**v1.3+**
- Multilingual normalization (`es`, `fr`, etc.)
- Enterprise plugin ecosystem

## License
MIT License
