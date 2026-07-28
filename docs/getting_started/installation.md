# Installation Guide

Nexus TTS is distributed as a standard Python package, but because it relies on deep-learning dependencies like PyTorch, there are a few important steps to ensure a smooth setup.

## Prerequisites

- **Python Version**: Python 3.9, 3.10, 3.11, or 3.12. (3.12 is highly recommended)
- **Environment**: A dedicated virtual environment is strongly recommended to prevent dependency conflicts with other ML frameworks.

## Creating a Virtual Environment

It is critical that you install Nexus TTS in a clean virtual environment. 

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / MacOS
python3 -m venv venv
source venv/bin/activate
```

## Standard Installation

To install Nexus TTS and all of its dependencies, simply use pip:

```bash
pip install nexus_tts
```

*Note: This will automatically download and install `torch`, `pocket-tts`, and all audio processing dependencies. Depending on your internet speed, PyTorch may take a few minutes to download.*

## Development (Editable) Installation

If you are developing a project that modifies Nexus TTS itself, you should clone the repository and install it in editable mode:

```bash
git clone https://github.com/your-org/nexus-tts.git
cd nexus-tts

# Create your virtual environment (see above)

# Install the package in editable mode
pip install -e .
```

If you intend to run the test suite or build the package, install the development dependencies as well:

```bash
pip install -r requirements-dev.txt
```

## Running an Example

To verify your installation, you can run the quick start demo.

Create a file named `demo.py`:

```python
from nexus_tts import TTSEngine

def main():
    print("Initializing TTSEngine...")
    engine = TTSEngine()
    
    print("Synthesizing audio...")
    engine.speak("Installation was successful. Nexus TTS is ready.")
    
if __name__ == "__main__":
    main()
```

Run it:
```bash
python demo.py
```

### Expected Output
The very first time you run Nexus TTS, it will automatically download the required Pocket TTS models (approx. 438MB) from HuggingFace. It will also initialize the caching system.

```
INFO:VoiceManager:Initialized VoiceManager. Discovered 8 assets.
INFO:TTS.Pocket:Loading Pocket TTS model...
... (HuggingFace download progress bars) ...
INFO:root:TTS Model loaded successfully. Its size is 438.0 MB
INFO:TTS.Pocket:Model loaded successfully (Sample rate: 24000 Hz)
INFO:NexusTTS:Engine Initialized. Mode: ('pocket',)
```

You should hear the synthesized audio play immediately through your default speakers!

## Common Installation Problems

### PyTorch Missing or Architecture Errors
If `pip install nexus_tts` fails with a PyTorch error (common on Linux/macOS or if you have an incompatible CUDA version), install PyTorch manually *before* installing Nexus TTS:

```bash
# Example for CPU-only (if you don't have a GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Then install Nexus
pip install nexus_tts
```

### SoundDevice "PortAudio Library Not Found"
On Linux, the `sounddevice` library requires the underlying PortAudio system library to play audio. If you see an ALSA or PortAudio error:

```bash
sudo apt-get install libportaudio2
```

### "Access Denied" when generating Cache
Ensure that your user has write permissions to your local AppData or Home directory (where Nexus stores the voice cache) or set a custom cache path via configuration.
