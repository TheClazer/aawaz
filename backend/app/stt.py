"""On-device speech-to-text with faster-whisper (open source, CPU, int8).

Optional: if faster-whisper isn't installed or AAWAZ_WHISPER=off, the frontend
falls back to the browser's own speech recognition.
"""
import os
import tempfile
import threading

_model = None
_lock = threading.Lock()
MODEL_SIZE = os.environ.get("AAWAZ_WHISPER_MODEL", "small")


def available() -> bool:
    if os.environ.get("AAWAZ_WHISPER", "on").lower() == "off":
        return False
    try:
        import faster_whisper  # noqa: F401
        return True
    except ImportError:
        return False


def _load():
    global _model
    with _lock:
        if _model is None:
            from faster_whisper import WhisperModel
            _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    return _model


def transcribe(audio: bytes, lang: str | None = None) -> dict:
    model = _load()
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(audio)
        path = f.name
    try:
        segments, info = model.transcribe(
            path,
            language=lang if lang in ("en", "hi", "kn") else None,
            vad_filter=True,  # Silero VAD, bundled with faster-whisper
            beam_size=1,
        )
        text = " ".join(s.text.strip() for s in segments).strip()
    finally:
        os.unlink(path)
    return {"text": text, "language": info.language, "probability": round(info.language_probability, 2)}
