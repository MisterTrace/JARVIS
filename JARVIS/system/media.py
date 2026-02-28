"""Управление медиа — воспроизведение, пауза, следующая, Spotify."""

import subprocess
import sys
import urllib.parse

from core.logger import log


def _send_media_key(vk_code: int) -> bool:
    """Отправляет медиа-клавишу (работает с Spotify, браузером и др.)."""
    try:
        if sys.platform == "win32":
            import ctypes
            KEYEVENTF_EXTENDEDKEY = 0x0001
            KEYEVENTF_KEYUP = 0x0002
            ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)  # key down
            ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)  # key up
            return True
    except Exception as e:
        log(f"Ошибка медиа-клавиши: {e}", "error")
    return False


# Windows virtual key codes для медиа
VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_NEXT = 0xB1
VK_MEDIA_PREV = 0xB0


def media_play() -> bool:
    """Запускает воспроизведение (Play/Pause — переключает)."""
    return _send_media_key(VK_MEDIA_PLAY_PAUSE)


def media_pause() -> bool:
    """Пауза (то же, что Play/Pause)."""
    return _send_media_key(VK_MEDIA_PLAY_PAUSE)


def media_next() -> bool:
    """Следующий трек."""
    return _send_media_key(VK_MEDIA_NEXT)


def media_prev() -> bool:
    """Предыдущий трек."""
    return _send_media_key(VK_MEDIA_PREV)


def spotify_search(query: str) -> bool:
    """Открывает Spotify с поиском (песня, исполнитель).

    Args:
        query: Поисковый запрос.
    """
    if not query or not query.strip():
        return False
    try:
        encoded = urllib.parse.quote(query.strip())
        uri = f"spotify:search:{encoded}"
        subprocess.Popen(["cmd", "/c", "start", "", uri])
        return True
    except Exception as e:
        log(f"Ошибка Spotify search: {e}", "error")
        return False
