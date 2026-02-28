"""Управление системой Windows — блокировка, питание, приложения, скриншот."""

import os
import subprocess
import sys

from core.logger import log

# Приложения для запуска (имя команды → путь/аргументы)
# Варианты распознавания (Vosk может слышать иначе) — добавлять новые ключи
APPS = {
    "блокнот": ["notepad"],
    "нотатник": ["notepad"],
    "калькулятор": ["calc"],
    "браузер": ["cmd", "/c", "start", "", "https://google.com"],
    "браузер хром": ["cmd", "/c", "start", "chrome"],
    "хром": ["cmd", "/c", "start", "chrome"],
    "проводник": ["explorer"],
    "диспетчер задач": ["taskmgr"],
    "настройки": ["cmd", "/c", "start", "ms-settings:"],
    "терминал": ["cmd"],
    "cmd": ["cmd"],
    "powershell": ["powershell"],
    "музыка": ["explorer", "shell:My Music"],
    # Spotify — варианты распознавания (спотифай, пути фай, spotify)
    "спотифай": ["cmd", "/c", "start", "spotify:"],
    "spotify": ["cmd", "/c", "start", "spotify:"],
    "пути фай": ["cmd", "/c", "start", "spotify:"],
    "с пути фай": ["cmd", "/c", "start", "spotify:"],
    "спот": ["cmd", "/c", "start", "spotify:"],
    # Другие популярные приложения
    "дискорд": ["cmd", "/c", "start", "discord"],
    "стим": ["cmd", "/c", "start", "steam"],
    "steam": ["cmd", "/c", "start", "steam"],
    "телеграм": ["cmd", "/c", "start", "telegram"],
    "whatsapp": ["cmd", "/c", "start", "whatsapp"],
    "вотсап": ["cmd", "/c", "start", "whatsapp"],
}

# Процессы для закрытия (имя команды → имя процесса)
CLOSE_APPS = {
    "блокнот": "notepad.exe",
    "нотатник": "notepad.exe",
    "калькулятор": "Calculator.exe",
    "calc": "Calculator.exe",
    "браузер": "msedge.exe",
    "хром": "chrome.exe",
    "спотифай": "Spotify.exe",
    "spotify": "Spotify.exe",
    "пути фай": "Spotify.exe",
    "дискорд": "Discord.exe",
    "стим": "steam.exe",
    "steam": "steam.exe",
}

def lock_screen() -> bool:
    """Блокирует экран Windows."""
    try:
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            return True
    except Exception as e:
        log(f"Ошибка блокировки: {e}", "error")
    return False


def shutdown() -> bool:
    """Выключает компьютер."""
    try:
        if sys.platform == "win32":
            subprocess.run(["shutdown", "/s", "/t", "0"], check=True)
            return True
    except Exception as e:
        log(f"Ошибка выключения: {e}", "error")
    return False


def restart() -> bool:
    """Перезагружает компьютер."""
    try:
        if sys.platform == "win32":
            subprocess.run(["shutdown", "/r", "/t", "0"], check=True)
            return True
    except Exception as e:
        log(f"Ошибка перезагрузки: {e}", "error")
    return False


def sleep_pc() -> bool:
    """Переводит ПК в режим сна."""
    try:
        if sys.platform == "win32":
            subprocess.run(
                ["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"],
                check=True,
            )
            return True
    except Exception as e:
        log(f"Ошибка сна: {e}", "error")
    return False


def close_app(text: str) -> bool:
    """Закрывает приложение по имени из текста команды.

    Args:
        text: Текст команды (напр. «закрой блокнот», «закрой калькулятор»)
    """
    text_lower = text.strip().lower()
    for key, proc in CLOSE_APPS.items():
        if key in text_lower:
            try:
                subprocess.run(["taskkill", "/IM", proc, "/F"], capture_output=True)
                return True
            except Exception as e:
                log(f"Ошибка закрытия {key}: {e}", "error")
                return False
    return False


def open_app(text: str) -> bool:
    """Запускает приложение по имени из текста команды.

    Args:
        text: Текст команды (напр. «открой блокнот», «запусти калькулятор»)
    """
    text_lower = text.strip().lower()
    for key, cmd in APPS.items():
        if key in text_lower:
            try:
                subprocess.Popen(cmd)
                return True
            except Exception as e:
                log(f"Ошибка запуска {key}: {e}", "error")
                return False
    return False


def take_screenshot() -> bool:
    """Делает скриншот экрана и сохраняет на рабочий стол."""
    try:
        import mss
        import mss.tools
        from pathlib import Path
        desktop = Path.home() / "Desktop"
        desktop.mkdir(exist_ok=True)
        from datetime import datetime
        name = f"jarvis_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = desktop / name
        with mss.mss() as sct:
            sct.shot(output=str(path))
        log(f"Скриншот сохранён: {path}", "info")
        return True
    except ImportError:
        log("Для скриншота установите: pip install mss", "error")
        return False
    except Exception as e:
        log(f"Ошибка скриншота: {e}", "error")
        return False


def open_url(text: str) -> bool:
    """Открывает URL в браузере (если в тексте есть ссылка или ключевые слова)."""
    import re
    url_match = re.search(r"https?://\S+", text)
    if url_match:
        url = url_match.group(0).rstrip(".,;:")
        try:
            subprocess.Popen(["cmd", "/c", "start", "", url])
            return True
        except Exception as e:
            log(f"Ошибка открытия URL: {e}", "error")
            return False
    # Ключевые слова → сайты
    sites = {
        "ютуб": "https://youtube.com",
        "яндекс": "https://yandex.ru",
        "вконтакте": "https://vk.com",
        "вк": "https://vk.com",
        "гугл": "https://google.com",
    }
    text_lower = text.lower()
    for word, url in sites.items():
        if word in text_lower:
            try:
                subprocess.Popen(["cmd", "/c", "start", url])
                return True
            except Exception as e:
                log(f"Ошибка открытия: {e}", "error")
                return False
    return False
