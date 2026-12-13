# Cyn Project

A minimal cross-platform Python + web voice-assistant prototype: animated Cyn-inspired eyes, OpenRouter chat with a changeable model, Fish Audio TTS with a configurable voice ID, and microphone transcription through Fish Audio.

## Features

- Windows, Linux, macOS and Android (Termux) with Python 3.10+.
- FastAPI serves a local web interface.
- Animated eyes: idle, listening, thinking, speaking and blink states.
- OpenRouter chat completions; type a model ID or load model suggestions.
- Fish Audio text-to-speech with the optional reference_id voice model ID.
- Browser microphone recording and Fish Audio speech-to-text.
- API keys remain on the Python backend, not in browser JavaScript.

## Requirements

- Python 3.10 or newer.
- OpenRouter API key.
- Fish Audio API key.
- Modern browser with microphone support. Browser microphone access is available on localhost or HTTPS.

## Install on Windows (PowerShell)

    py -3 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Copy-Item .env.example .env

If PowerShell blocks activation, use the venv interpreter directly:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Install on Android / Termux

The backend runs directly in Termux. No proot, Docker, Node.js or desktop environment is required.

```sh
pkg update && pkg upgrade
pkg install python
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
nano .env
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in the Android browser. Keep the server running in Termux while using the interface. Use `Ctrl+C` to stop it. The optional Uvicorn performance extras are intentionally not required on Android.

**Termux notes:** use a recent Termux build from F-Droid or GitHub. Grant microphone permission to the browser. The browser records only after you tap Micro, and the recording is sent to Fish Audio for transcription. Speech recognition therefore requires an internet connection.

## Install on Linux / macOS

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env

## Configure

Edit .env:

- OPENROUTER_API_KEY: your OpenRouter key.
- OPENROUTER_MODEL: default model ID, e.g. openai/gpt-4o-mini.
- FISH_API_KEY: your Fish Audio key.
- FISH_VOICE_ID: optional Fish Audio voice model ID. It can also be entered in the web UI.
- FISH_TTS_MODEL: s3-pro-free for prototyping or s3-pro where available.
- FISH_ASR_MODEL: defaults to transcribe-2-pro.

Never commit your real .env file or share API keys.

## Run

    python -m uvicorn app:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000.

To access the interface from another device on a trusted local network, bind to 0.0.0.0. This prototype has no user authentication, so do not expose it to the public internet.

## Notes

- OpenRouter uses its OpenAI-compatible chat completions endpoint. The model can be changed without restarting the server.
- Fish Audio TTS uses POST /v1/tts, the model header and optional reference_id.
- Speech recognition uses Fish Audio POST /v1/asr. The browser recording is uploaded after you press Stop.
- Provider usage may incur charges or have free-tier limits. Check provider pricing and limits.
- This is a minimal push-to-talk prototype, not an always-listening or wake-word assistant.
