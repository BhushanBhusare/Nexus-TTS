# 03. Pipeline Reference

The Nexus NLP Pipeline operates strictly on `TTSToken` objects. It is defined in `tts/pipeline.py`.

## 1. RobustnessLayer
- **Purpose**: Cleans raw input.
- **Inputs/Outputs**: `List[TTSToken]`
- **Responsibilities**: Removes unprintable characters, invalid UTF-8 sequences, and normalizes whitespaces.

## 2. TextNormalizationLayer
- **Purpose**: Expands symbols and numbers to spoken word equivalents.
- **Responsibilities**: Normalizes decimals, currencies, scientific notation. (Historically standard regex replacements).

## 3. SpeechIntentDetectionLayer
- **Purpose**: Understands the structural intent of the sentence.
- **Metadata**: Annotates `token.metadata['intent']` (e.g., STATEMENT, QUESTION) and `token.metadata['structures']` (e.g., HEADING).
- **Interactions**: Looks at terminal punctuation (`?`, `!`) without being fooled by abbreviations (e.g., `Dr.`).

## 4. ContextDetectionLayer
- **Purpose**: Detects semantic boundaries using the `RulePriorityEngine`.
- **Responsibilities**: Generates candidates using registered regex rules and resolves conflicts (e.g., overlapping dates and decimals) deterministically.

## 5. EmotionDetectionLayer
- **Purpose**: Identifies emotional states.
- **Responsibilities**: Detects explicit tags `[sad]` or implicit semantic tone. Annotates `token.metadata['emotion']`.

## 6. SemanticExpansionLayer
- **Purpose**: Expands context-detected concepts.
- **Responsibilities**: Once context is known, this layer performs the final string replacement on `TTSToken.text` (e.g., converting "10m" to "ten meters").

## 7. ProsodyEmotionLayer
- **Purpose**: Basic merging of prosody features.
- **Responsibilities**: Prepares tokens for advanced rendering calculation.

## 8. PronunciationResolutionLayer
- **Purpose**: Attaches phonetic overrides.
- **Metadata**: Annotates `token.metadata['pronunciation']` with a `PronunciationMetadata` object.
- **Interactions**: Queries the `PronunciationResolutionEngine`, which cascades through User Dictionaries, Tech Dictionaries, and Regex Resolvers.

## 9. SpeechRenderingPolicyLayer
- **Purpose**: Converts subjective annotations to objective acoustic parameters.
- **Metadata**: Annotates `token.metadata['rendering']` with a `RenderingPolicy` object (e.g., `speaking_rate=1.2`).
- **Interactions**: Queries the `RenderingPolicyEngine`.

## 10. TokenToSpeechMappingLayer
- **Purpose**: Verification and final token assembly.
- **Current Implementation**: Validates token metadata integrity before handing off to the external adapter framework.

## Engine -> Adapter Handoff Pipeline
After the NLP pipeline concludes, the framework handles the remaining execution:

1. **SpeechRequest Creation**: The pipeline's output (`List[TTSToken]`) is encapsulated into a `SpeechRequest` object.
2. **Backend Registry Selection**: The `SynthesisWorker` queries the `BackendRegistry` for a backend.
3. **Backend Adapter Invocation**: The `BaseBackendAdapter.prepare_request()` translates the `SpeechRequest` into `PreparedSpeech`.
4. **Backend Synthesis**: The Adapter synthesizes the text into an `AudioResult` (or streams `AudioChunk` objects).
5. **AudioPlayer Execution**: The `AudioPlayer` thread consumes `AudioChunk`s and streams to hardware.
