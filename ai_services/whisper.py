import logging
import os
import re
import shutil
import tempfile
from typing import Optional

from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "large-v3")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
WHISPER_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "ru")
WHISPER_BEAM_SIZE = int(os.getenv("WHISPER_BEAM_SIZE", "1"))
WHISPER_VAD_FILTER = os.getenv("WHISPER_VAD_FILTER", "true").lower() in {"1", "true", "yes"}

SUPPORTED_LANGUAGES = {"ru", "en"}
_MODEL: Optional[WhisperModel] = None


def _extract_model_path(error_text: str) -> str | None:
    match = re.search(r"model '([^']+)'", error_text)
    return match.group(1) if match else None


def get_whisper_model() -> WhisperModel:
    global _MODEL
    if _MODEL is None:
        logger.info(
            "Loading Whisper model: %s (device=%s, compute_type=%s)",
            WHISPER_MODEL,
            WHISPER_DEVICE,
            WHISPER_COMPUTE_TYPE,
        )
        try:
            _MODEL = WhisperModel(
                WHISPER_MODEL,
                device=WHISPER_DEVICE,
                compute_type=WHISPER_COMPUTE_TYPE,
            )
        except RuntimeError as exc:
            msg = str(exc)
            model_path = _extract_model_path(msg)
            if model_path and "model.bin" in msg:
                logger.warning("Corrupted Whisper cache detected. Removing %s", model_path)
                shutil.rmtree(model_path, ignore_errors=True)
                _MODEL = WhisperModel(
                    WHISPER_MODEL,
                    device=WHISPER_DEVICE,
                    compute_type=WHISPER_COMPUTE_TYPE,
                )
            else:
                raise
    return _MODEL


def _normalize_language(language: str | None) -> str:
    if language in SUPPORTED_LANGUAGES:
        return language
    return WHISPER_LANGUAGE if WHISPER_LANGUAGE in SUPPORTED_LANGUAGES else "ru"


def transcribe_audio_file(file_path: str, language: str | None = None) -> str:
    model = get_whisper_model()
    language = _normalize_language(language)
    segments, _info = model.transcribe(
        file_path,
        language=language,
        beam_size=WHISPER_BEAM_SIZE,
        vad_filter=WHISPER_VAD_FILTER,
    )
    text_parts = [seg.text.strip() for seg in segments if seg.text]
    return " ".join(part for part in text_parts if part)


def transcribe_voice_bytes(
    file_bytes: bytes,
    file_suffix: str = ".ogg",
    language: str | None = None,
) -> str:
    with tempfile.NamedTemporaryFile(suffix=file_suffix, delete=True) as tmp:
        tmp.write(file_bytes)
        tmp.flush()
        return transcribe_audio_file(tmp.name, language=language)
