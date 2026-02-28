"""Озвучивание ответов (TTS) — голос в стиле JARVIS (Edge TTS)."""

import asyncio
import os
import tempfile
import time

from core.logger import log

# Голос JARVIS: британский мужской (Paul Bettany style)
VOICE_JARVIS = "en-GB-RyanNeural"
VOICE_RUSSIAN = "ru-RU-DmitryNeural"  # запасной: русский мужской


def _get_voice() -> str:
    """Возвращает ID голоса из конфига или JARVIS по умолчанию."""
    try:
        import config
        return getattr(config, "TTS_VOICE", VOICE_JARVIS)
    except Exception:
        return VOICE_JARVIS


async def _speak_async(text: str) -> None:
    """Озвучивает текст через Edge TTS (async)."""
    import edge_tts
    voice = _get_voice()
    communicate = edge_tts.Communicate(text, voice, rate="+0%", pitch="+0Hz")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp = f.name
    try:
        await communicate.save(tmp)
        # Воспроизведение через pygame (поддержка mp3)
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load(tmp)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.05)
        except ImportError:
            # Fallback: системный плеер (не блокирует)
            if os.name == "nt":
                os.startfile(tmp)
            time.sleep(max(1, len(text) / 10))  # примерная длительность
    finally:
        if tmp and os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass


def speak(text: str) -> None:
    """Озвучивает текст голосом в стиле JARVIS.

    Args:
        text: Текст для озвучивания.
    """
    if not text:
        return
    log(f"TTS: озвучиваю «{text}»", "info")
    try:
        asyncio.run(_speak_async(text))
    except Exception as e:
        log(f"Ошибка TTS: {e}", "error")
        _speak_fallback(text)


def _speak_fallback(text: str) -> None:
    """Запасной TTS (pyttsx3) при недоступности Edge TTS."""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        for v in voices:
            n, i = (v.name or "").lower(), (v.id or "").lower()
            if "russian" in n or "ru" in n or "russian" in i or "ru-" in i:
                engine.setProperty("voice", v.id)
                break
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        log(f"Fallback TTS тоже недоступен: {e}", "error")
        print(f"[JARVIS]: {text}", flush=True)
