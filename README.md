# Cyn Project

A lightweight cross-platform Python + web voice-assistant prototype: animated Cyn-inspired eyes, OpenRouter chat with a changeable model, and Fish Audio text-to-speech.

## Features

- Windows, Linux, macOS and Android (Termux) with Python 3.10+.
- FastAPI serves the local web interface.
- Animated eyes: idle, listening, thinking, speaking and blink states.
- OpenRouter chat completions; enter a model ID or load model suggestions.
- Fish Audio text-to-speech with a configurable voice ID.
- Optional browser-native speech recognition through the Web Speech API. Recognition support and language availability depend on the browser and may require an internet connection.
- API keys remain outside the repository.

## Requirements

- Python 3.10 or newer.
- OpenRouter API key.
- Fish Audio API key (only needed for TTS).
- A modern browser. Microphone access requires localhost or HTTPS and browser support for the Web Speech API.

## Install on Android / Termux

No proot, Docker, Node.js, FFmpeg, CMake, C/C++ compiler, or local speech model is required.

```sh
pkg install python git
git clone https://github.com/Lh29007/Cyn-project.git
cd Cyn-project
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
nano .env
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 in the Android browser. Keep the server running in Termux. Grant microphone permission to the browser if you use voice input. The microphone uses the browser's built-in speech recognition when available, not a local speech-recognition engine.

## Install on Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## Install on Linux / macOS

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## Configure

Edit `.env`:

- `OPENROUTER_API_KEY`: your OpenRouter key.
- `OPENROUTER_MODEL`: default model ID, default: `openrouter/free`.
- `FISH_API_KEY`: your Fish Audio key.
- `FISH_VOICE_ID`: optional Fish Audio voice model ID.
- `FISH_TTS_MODEL`: TTS model, default: `s3-pro-free`.

Never commit your real `.env` file or share API keys.

## Notes

- OpenRouter uses its OpenAI-compatible chat completions endpoint.
- Fish Audio TTS uses POST `/v1/tts`.
- Voice input uses the browser's Web Speech API. It is not a local/offline speech recognizer; some browsers do not support it, and recognition may send audio to the browser's speech service.
- Provider usage may incur charges or have free-tier limits. Check provider pricing and limits.
- This is a minimal push-to-talk prototype, not an always-listening or wake-word assistant.
