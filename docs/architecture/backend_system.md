# 06. Backend Framework

The Backend Adapter Framework (introduced in Phase 6) isolates the Nexus semantic pipeline from proprietary synthesis APIs.

## Concept: PreparedSpeech over BackendRequest
Instead of forcing every backend to accept a strict `BackendRequest` interface, the framework uses `PreparedSpeech`. This is a generic abstraction containing a `payload` of `Any` type. An adapter translates `SpeechRequest` (Nexus tokens) into `PreparedSpeech` containing SSML strings, JSON payloads, or raw Tensors, depending entirely on the physical backend's needs.

## Backend Registry
The `BackendRegistry` (`tts/adapters/registry.py`) centralizes discovery.
Instead of hardcoding a failover array (e.g., `["pocket", "edge"]`), the system evaluates backends based on capabilities and state:
- `BackendState`: `INIT`, `READY`, `UNAVAILABLE`, `FAILED`.
- The registry only routes to `READY` backends. If synthesis fails, the registry marks the backend as `FAILED` and fails over.

## The Adapter Interface (`BaseBackendAdapter`)
Every backend must implement `tts.adapters.base.BaseBackendAdapter`:
- `initialize()`: Establish models and connections.
- `supports(capability: BackendCapability)`: Boolean query.
- `prepare_request(request: SpeechRequest) -> PreparedSpeech`: Where graceful degradation occurs.
- `synthesize(request: PreparedSpeech) -> AudioResult`: Blocking synthesis.
- `stream(request: PreparedSpeech) -> Generator[AudioChunk]`: Streaming synthesis.

## Capability System & Graceful Degradation
Capabilities are strictly typed using the `BackendCapability` enum:
- `STREAMING`, `SSML`, `SPEAKING_RATE`, `PITCH_CONTROL`, `EMPHASIS`, `CUSTOM_PRONUNCIATION`, `MULTILINGUAL`, `VOICE_SWITCHING`.

If the `SpeechRequest` contains a `RenderingPolicy` that sets `speaking_rate=1.2`, but the chosen adapter does not support `SPEAKING_RATE`, the adapter must explicitly strip that policy from its `PreparedSpeech` payload and log a debug warning. It must *never* crash or modify the original `RenderingPolicy`.

## Audio Results and Streaming
- **`AudioResult`**: Represents the completion of a `synthesize()` call. Strongly types the output to `float32 numpy array`, guaranteeing standard output regardless of the backend's native bytes (WAV/MP3).
- **`AudioChunk`**: Represents streaming data. Contains not only the audio array, but also the originating string (`text`) and any metadata to map latency (TTFB).

## Pocket Backend
The current reference implementation is `PocketBackend`. It:
- Preloads a `safetensors` voice embedding via HuggingFace models.
- Generates raw audio tensors (no streaming).
- Degrades `speaking_rate` and `pitch` by ignoring them.
- Returns a converted numpy float32 `AudioResult`.
