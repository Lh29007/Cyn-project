from __future__ import annotations

import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()
ROOT = Path(__file__).resolve().parent
OPENROUTER_URL = "https://openrouter.ai/api/v1"
FISH_URL = "https://api.fish.audio"
app = FastAPI(title="Cyn Project", version="0.1.0")


class ChatRequest(BaseModel):
    messages: list[dict[str, Any]] = Field(min_length=1)
    model: str | None = None
    temperature: float = Field(default=0.8, ge=0.0, le=2.0)
    openrouter_api_key: str | None = None


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    voice_id: str | None = None
    fish_api_key: str | None = None


def env_key(name: str, supplied: str | None = None) -> str:
    value = (supplied or os.getenv(name, "")).strip()
    if not value:
        raise HTTPException(503, f"{name} is missing. Configure your .env file.")
    return value


@app.get("/api/status")
async def status():
    return {
        "openrouter_ready": bool(os.getenv("OPENROUTER_API_KEY", "").strip()),
        "fish_ready": bool(os.getenv("FISH_API_KEY", "").strip()),
        "default_model": os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
    }


@app.get("/api/models")
async def models(x_openrouter_key: str | None = Header(default=None, alias="X-OpenRouter-Key")):
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"{OPENROUTER_URL}/models",
                headers={"Authorization": f"Bearer {env_key('OPENROUTER_API_KEY', x_openrouter_key)}"},
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"OpenRouter models error: {exc}") from exc


@app.post("/api/chat")
async def chat(body: ChatRequest):
    model = (body.model or os.getenv("OPENROUTER_MODEL") or "openai/gpt-4o-mini").strip()
    headers = {
        "Authorization": f"Bearer {env_key('OPENROUTER_API_KEY', body.openrouter_api_key)}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Cyn Project",
    }
    async with httpx.AsyncClient(timeout=90) as client:
        try:
            response = await client.post(
                f"{OPENROUTER_URL}/chat/completions",
                headers=headers,
                json={"model": model, "messages": body.messages, "temperature": body.temperature},
            )
            if response.is_error:
                raise HTTPException(response.status_code, response.text[:1000])
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
            if isinstance(answer, list):
                answer = "".join(p.get("text", "") for p in answer if isinstance(p, dict))
            return {"reply": str(answer), "model": model}
        except httpx.TimeoutException as exc:
            raise HTTPException(504, "OpenRouter request timed out.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"OpenRouter connection error: {exc}") from exc


@app.post("/api/tts")
async def tts(body: TTSRequest):
    payload: dict[str, Any] = {"text": body.text, "format": "mp3"}
    voice_id = (body.voice_id or os.getenv("FISH_VOICE_ID") or "").strip()
    if voice_id:
        payload["reference_id"] = voice_id
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            response = await client.post(
                f"{FISH_URL}/v1/tts",
                headers={
                    "Authorization": f"Bearer {env_key('FISH_API_KEY', body.fish_api_key)}",
                    "Content-Type": "application/json",
                    "model": os.getenv("FISH_TTS_MODEL", "s3-pro-free"),
                },
                json=payload,
            )
            if response.is_error:
                raise HTTPException(response.status_code, response.text[:1000])
            return Response(response.content, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})
        except httpx.TimeoutException as exc:
            raise HTTPException(504, "Fish Audio TTS timed out.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Fish Audio connection error: {exc}") from exc


@app.get("/api/transcription-status")
async def transcription_status():
    binary_setting = os.getenv("WHISPER_CPP_PATH", "whisper-cli").strip() or "whisper-cli"
    model = Path(os.getenv("WHISPER_MODEL_PATH", str(ROOT / "models" / "ggml-tiny-q5_1.bin"))).expanduser()
    binary = shutil.which(binary_setting) if not Path(binary_setting).is_file() else binary_setting
    return {
        "engine": "whisper.cpp",
        "ready": bool(binary and model.is_file() and shutil.which("ffmpeg")),
        "binary_found": bool(binary),
        "model_found": model.is_file(),
        "ffmpeg_found": bool(shutil.which("ffmpeg")),
        "model": model.name,
        "language": "auto (multilingual)",
    }


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    raw = await audio.read()
    if not raw:
        raise HTTPException(400, "The recording is empty.")
    if len(raw) > 20 * 1024 * 1024:
        raise HTTPException(413, "Recording is too large (20 MB max).")

    binary_setting = os.getenv("WHISPER_CPP_PATH", "whisper-cli").strip() or "whisper-cli"
    binary = shutil.which(binary_setting) if not Path(binary_setting).is_file() else binary_setting
    model = Path(os.getenv("WHISPER_MODEL_PATH", str(ROOT / "models" / "ggml-tiny-q5_1.bin"))).expanduser()
    ffmpeg = shutil.which("ffmpeg")
    if not binary:
        raise HTTPException(503, "whisper.cpp is not installed. Run scripts/install-whisper-termux.sh or configure WHISPER_CPP_PATH.")
    if not model.is_file():
        raise HTTPException(503, f"Whisper model not found: {model}. Download the multilingual tiny model and configure WHISPER_MODEL_PATH.")
    if not ffmpeg:
        raise HTTPException(503, "ffmpeg is required. Install it with: pkg install ffmpeg (Termux) or your system package manager.")

    suffix = Path(audio.filename or "recording.webm").suffix or ".webm"
    with tempfile.TemporaryDirectory(prefix="cyn-asr-") as temp_dir:
        source = Path(temp_dir) / ("input" + suffix)
        wav = Path(temp_dir) / "audio.wav"
        output_prefix = Path(temp_dir) / "transcript"
        source.write_bytes(raw)
        convert = await asyncio.create_subprocess_exec(
            ffmpeg, "-y", "-i", str(source), "-ar", "16000", "-ac", "1",
            "-c:a", "pcm_s16le", str(wav),
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE,
        )
        _, convert_error = await convert.communicate()
        if convert.returncode != 0:
            raise HTTPException(400, "Could not decode microphone audio: " + convert_error.decode(errors="replace")[-700:])

        command = [str(binary), "-m", str(model), "-f", str(wav), "-oj", "-of", str(output_prefix), "-nt", "-np"]
        try:
            process = await asyncio.create_subprocess_exec(*command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=300)
        except asyncio.TimeoutError as exc:
            process.kill()
            await process.wait()
            raise HTTPException(504, "Local Whisper transcription timed out.") from exc
        if process.returncode != 0:
            raise HTTPException(502, "whisper.cpp failed: " + stderr.decode(errors="replace")[-1000:])

        json_path = output_prefix.with_suffix(".json")
        if json_path.is_file():
            try:
                result = json.loads(json_path.read_text(encoding="utf-8"))
                segments = result.get("transcription", [])
                text = " ".join(str(s.get("text", "")).strip() for s in segments if isinstance(s, dict)).strip()
                language = result.get("result", {}).get("language")
            except (OSError, json.JSONDecodeError, AttributeError):
                text, language = stdout.decode(errors="replace").strip(), None
        else:
            text, language = stdout.decode(errors="replace").strip(), None
        return {"text": text, "language": language, "engine": "whisper.cpp", "local": True}

app.mount("/", StaticFiles(directory=ROOT / "static", html=True), name="static")
