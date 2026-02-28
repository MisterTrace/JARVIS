"""Распознавание речи (STT) для JARVIS на базе Vosk."""

import json
from pathlib import Path

import sounddevice as sd
from vosk import KaldiRecognizer, Model

import config
from core.logger import log

_model = None
_recognizer = None


def _get_model() -> Model:
    """Возвращает загруженную модель Vosk (lazy init)."""
    global _model
    if _model is None:
        path = Path(config.MODEL_PATH)
        if not path.exists():
            raise FileNotFoundError(
                f"Модель Vosk не найдена: {path}. "
                "Скачайте с https://alphacephei.com/vosk/models и распакуйте."
            )
        log("Загрузка модели Vosk...", "info")
        _model = Model(str(path))
        log("Модель загружена.", "info")
    return _model


def _get_recognizer() -> KaldiRecognizer:
    """Возвращает распознаватель Kaldi (lazy init)."""
    global _recognizer
    if _recognizer is None:
        model = _get_model()
        _recognizer = KaldiRecognizer(model, config.SAMPLE_RATE)
    return _recognizer


def listen(timeout_seconds: float | None = None) -> str:
    """Слушает микрофон и возвращает распознанную речь.

    Args:
        timeout_seconds: Максимальное время ожидания (None = без лимита).

    Returns:
        Распознанный текст или пустая строка при ошибке.

    Raises:
        FileNotFoundError: Если модель Vosk не найдена.
    """
    try:
        recognizer = _get_recognizer()
    except FileNotFoundError:
        raise

    with sd.RawInputStream(
        samplerate=config.SAMPLE_RATE,
        blocksize=config.BLOCK_SIZE,
        dtype="int16",
        channels=config.CHANNELS,
    ) as stream:
        recognizer.Reset()
        elapsed = 0.0
        chunk_duration = config.READ_CHUNK / config.SAMPLE_RATE

        while True:
            try:
                data, overflowed = stream.read(config.READ_CHUNK)
            except Exception as e:
                log(f"Ошибка чтения аудио: {e}", "error")
                return ""

            if overflowed:
                log("Переполнение буфера аудио", "warning")

            # Vosk ожидает bytes, sounddevice возвращает numpy/cffi — конвертируем
            audio_bytes = data.tobytes() if hasattr(data, "tobytes") else bytes(data)

            if recognizer.AcceptWaveform(audio_bytes):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    return text
            else:
                partial = json.loads(recognizer.PartialResult())
                partial_text = partial.get("partial", "").strip()
                if partial_text:
                    # Можно логировать для отладки
                    pass

            if timeout_seconds is not None:
                elapsed += chunk_duration
                if elapsed >= timeout_seconds:
                    return ""
