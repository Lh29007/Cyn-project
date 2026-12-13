# Cyn Project

A minimal cross-platform Python + web voice-assistant prototype: animated Cyn-inspired eyes, OpenRouter chat with a changeable model, Fish Audio TTS with a configurable voice ID, and fully local multilingual microphone transcription through whisper.cpp.

## Features

- Windows, Linux, macOS and Android (Termux) with Python 3.10+.
- FastAPI serves a local web interface.
- Animated eyes: idle, listening, thinking, speaking and blink states.
- OpenRouter chat completions; type a model ID or load model suggestions.
- Fish Audio text-to-speech with the optional reference_id voice model ID.
- Browser microphone recording and local whisper.cpp speech-to-text (multilingual French/English, automatic language detection).
- API keys remain on the Python backend, not in browser JavaScript.

## Requirements

- Python 3.10 or newer.
- OpenRouter API key.
- Fish Audio API key (only needed for TTS).
- whisper.cpp + FFmpeg + a multilingual Whisper model for local speech recognition.
- Modern browser with microphone support. Browser microphone access is available on localhost or HTTPS.

## Install on Windows (PowerShell)

    py -3 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Copy-Item .env.example .env

If PowerShell blocks activation, use the venv interpreter directly:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Install on Android / Termux

The backend runs directly in Termux. No proot, Docker, Node.js or desktop environment is required. Install the precompiled local speech engine and its multilingual Tiny Q5_1 model first. No C/C++ compilation is required. This prebuilt binary requires 64-bit ARM Android (arm64-v8a).

\`\`\`sh
pkg install python git curl ffmpeg
git clone https://github.com/Lh29007/Cyn-project.git
cd Cyn-project
cp .env.example .env
bash scripts/install-whisper-termux.sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
nano .env
python -m uvicorn app:app --host 127.0.0.1 --port 8000
\`\`\`

**Why the Pydantic pin?** Termux may not have a compatible prebuilt wheel for Pydantic v2's Rust-based pydantic-core. This project pins Pydantic v1 and a compatible FastAPI range to avoid that Rust build step. The request models use Pydantic v1-compatible validation.

Open http://127.0.0.1:8000 in the Android browser. Keep the server running in Termux while using the interface. Use Ctrl+C to stop it. The optional Uvicorn performance extras are intentionally not required on Android.

**Termux notes:** use a recent Termux build from F-Droid or GitHub. Grant microphone permission to the browser. The browser records only after you tap Micro. Audio is converted with FFmpeg and transcribed locally by whisper.cpp. No ASR account, API key or internet connection is needed after installation and model download.

## Install on Linux / macOS

Install FFmpeg and a prebuilt whisper.cpp executable for your platform, then download a multilingual model into the models directory. No universal prebuilt Termux binary is supplied for 32-bit ARM. Set WHISPER_CPP_PATH and WHISPER_MODEL_PATH in .env if the defaults do not match your installation.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env

## Configure

Edit .env:

- OPENROUTER_API_KEY: your OpenRouter key.
- OPENROUTER_MODEL: default model ID, default: openrouter/free (or any OpenRouter model ID).
- FISH_API_KEY: your Fish Audio key.
- FISH_VOICE_ID: optional Fish Audio voice model ID. It can also be entered in the web UI.
- FISH_TTS_MODEL: s3-pro-free for prototyping or s3-pro where available.
- WHISPER_CPP_PATH: whisper.cpp executable path (default: whisper-cli).
- WHISPER_MODEL_PATH: multilingual model path (default: models/ggml-tiny-q5_1.bin).

Never commit your real .env file or share API keys.

## Run

    python -m uvicorn app:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000.

To access the interface from another device on a trusted local network, bind to 0.0.0.0. This prototype has no user authentication, so do not expose it to the public internet.

## Notes

- OpenRouter uses its OpenAI-compatible chat completions endpoint. The model can be changed without restarting the server.
- Fish Audio TTS uses POST /v1/tts, the model header and optional reference_id.
- Speech recognition runs locally through whisper.cpp. FFmpeg converts browser audio to 16 kHz mono WAV; whisper.cpp detects the spoken language automatically. Tiny Q5_1 is the lightweight default. A larger multilingual Base model can improve accuracy at the cost of RAM and speed. The included Termux installer downloads a third-party prebuilt ARM64 binary and does not compile source code. It will stop on 32-bit Termux rather than attempting a build.
- Provider usage may incur charges or have free-tier limits. Check provider pricing and limits.
- This is a minimal push-to-talk prototype, not an always-listening or wake-word assistant.
