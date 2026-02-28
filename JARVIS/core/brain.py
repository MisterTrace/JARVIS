"""Обработка команд и намерений JARVIS."""

import re
from datetime import datetime

from core.logger import log
from voice.speaker import speak
from system.volume import (
    volume_up,
    volume_down,
    volume_max,
    volume_mute,
    get_volume,
    set_volume,
)
from system.control import (
    lock_screen,
    shutdown,
    restart,
    sleep_pc,
    open_app,
    close_app,
    take_screenshot,
    open_url,
)
from system.media import media_play, media_pause, media_next, media_prev, spotify_search
from core.conversation import get_response as get_conversation_response, get_fallback_response
from core.ollama import parse_music_intent


# Русские числительные для громкости
_RU_NUMBERS = {
    "ноль": 0, "ноля": 0, "десять": 10, "двадцать": 20, "тридцать": 30,
    "сорок": 40, "пятьдесят": 50, "шестьдесят": 60, "семьдесят": 70,
    "восемьдесят": 80, "девяносто": 90, "сто": 100,
    "пять": 5, "девять": 9, "пятнадцать": 15, "двадцать пять": 25,
    "половину": 50, "половина": 50, "максимум": 100, "максима": 100,
}


def _set_volume_percent(text: str) -> None:
    """Устанавливает громкость по числу из команды («громкость на 30» или «на пятьдесят»)."""
    pct = None
    match = re.search(r"(\d+)", text)
    if match:
        pct = int(match.group(1))
    else:
        text_lower = text.lower()
        for word, val in _RU_NUMBERS.items():
            if word in text_lower:
                pct = val
                break
    if pct is not None:
        pct = min(100, max(0, pct))
        set_volume(pct / 100)
        speak(f"Громкость {pct} процентов")
    else:
        speak("Не указано значение громкости.")


def _tell_time() -> None:
    """Озвучивает текущее время."""
    now = datetime.now()
    h, m = now.hour, now.minute
    text = f"Сейчас {h} часов {m} минут"
    speak(text)


def _tell_volume() -> None:
    """Озвучивает текущую громкость."""
    vol = int(get_volume() * 100)
    speak(f"Громкость {vol} процентов")


def _cmd_ok() -> None:
    """Подтверждение («стоп», «хватит» и т.п.)."""
    speak("Хорошо.")


def _who_are_you() -> None:
    """Ответ на «кто ты», «что ты» и т.п."""
    speak("Я Джарвис, ваш голосовой ассистент.")


def _run(fn, ok_msg: str) -> None:
    """Выполняет функцию и озвучивает результат."""
    if fn():
        speak(ok_msg)
    else:
        speak("Не удалось выполнить команду.")


def _open_app_from_text(text: str) -> None:
    """Запускает приложение из текста команды."""
    if open_app(text):
        speak("Открываю.")
    else:
        speak("Приложение не найдено.")


def _close_app_from_text(text: str) -> None:
    """Закрывает приложение из текста команды."""
    if close_app(text):
        speak("Закрываю.")
    else:
        speak("Не удалось закрыть.")


def _open_site(text: str) -> None:
    """Открывает сайт из текста."""
    if open_url(text):
        speak("Открываю.")
    else:
        speak("Не удалось открыть.")


def _handle_music_intent(text: str) -> bool:
    """Обрабатывает намерение связанное с музыкой (Ollama или паттерны).

    Returns:
        True если обработано, False иначе.
    """
    intent = parse_music_intent(text)
    if not intent:
        return False
    action = intent.get("action")
    query = intent.get("query", "").strip()
    if action == "play":
        media_play()
        speak("Включаю.")
        return True
    if action == "pause":
        media_pause()
        speak("Останавливаю.")
        return True
    if action == "next":
        media_next()
        speak("Следующий трек.")
        return True
    if action == "prev":
        media_prev()
        speak("Предыдущий трек.")
        return True
    if action == "search" and query:
        if spotify_search(query):
            speak(f"Ищу «{query[:30]}{'…' if len(query) > 30 else ''}».")
        else:
            speak("Не удалось выполнить поиск.")
        return True
    return False


# Шаблоны команд → (обработчик, передавать_текст)
COMMANDS = [
    (r"громкость\s+на\s+(\d+|[а-яё]+)|сделай\s+громкость\s+на\s+(\d+|[а-яё]+)|звук\s+на\s+(\d+|[а-яё]+)", (_set_volume_percent, True)),
    (r"включи\s+звук\s+на\s+максимум|звук\s+на\s+максимум|включи\s+на\s+максимум", (volume_max, False)),
    (r"(сделай\s+)?(по)?громче|увеличь\s+громкость|добавь\s+звук", (volume_up, False)),
    (r"(сделай\s+)?(по)?тише|уменьши\s+громкость|убавь\s+звук", (volume_down, False)),
    (r"полная\s+громкость|максимум\s+громкости|на\s+максимум", (volume_max, False)),
    (r"выключи\s+звук|выключи\s+громкость|тишина|мьютить", (volume_mute, False)),
    (r"который\s+час|сколько\s+времени|время", (_tell_time, False)),
    (r"текущая\s+громкость|какая\s+громкость|уровень\s+звука", (_tell_volume, False)),
    (r"стоп|хватит|отмена|отмени", (_cmd_ok, False)),
    # Музыка (включи музыку, найди песню X, следующий трек)
    (r"включи\s+музыку|врубай\s+музыку|запусти\s+музыку|play", (lambda: _run(media_play, "Включаю."), False)),
    (r"выключи\s+музыку|останови\s+музыку|пауза\s+музык|стоп\s+музык", (lambda: _run(media_pause, "Останавливаю."), False)),
    (r"следующая|следующий\s+трек|next", (lambda: _run(media_next, "Следующий трек."), False)),
    (r"предыдущ", (lambda: _run(media_prev, "Предыдущий трек."), False)),
    (r"кто\s+ты|что\s+ты|представься|как\s+тебя\s+зовут", (_who_are_you, False)),
    # Система
    (r"заблокируй|заблокировать|замок|блокировка|запереть\s+экран", (lambda: _run(lock_screen, "Экран заблокирован."), False)),
    (r"выключи\s+компьютер|выключи\s+пк|выключи\s+систему", (lambda: _run(shutdown, "Выключаю систему."), False)),
    (r"перезагрузи|перезагрузка|рестарт|перезапусти", (lambda: _run(restart, "Перезагружаю."), False)),
    (r"сон|спящий\s+режим|усни|засыпай", (lambda: _run(sleep_pc, "Режим сна."), False)),
    (r"скриншот|сделай\s+скриншот|снимок\s+экрана", (lambda: _run(take_screenshot, "Скриншот сохранён."), False)),
    # Сайты (открой ютуб, открой яндекс) — раньше приложений
    (r"открой\s+(ютуб|яндекс|вк|гугл|вконтакте)", (_open_site, True)),
    # Закрыть приложение (закрой блокнот, закрой калькулятор)
    (r"закрой\s+[а-яё\s]+|заверши\s+[а-яё\s]+", (_close_app_from_text, True)),
    # Приложения (открой блокнот, запусти калькулятор, открой музыку)
    (r"открой\s+[а-яё\s]+|запусти\s+[а-яё\s]+|включи\s+[а-яё\s]+", (_open_app_from_text, True)),
]


def _try_music_intent(text: str) -> bool:
    """Пробует обработать как музыкальное намерение (найди песню X, включи исполнителя Y)."""
    return _handle_music_intent(text)


def process(command: str) -> None:
    """Обрабатывает распознанную команду.

    Args:
        command: Текст команды от пользователя.
    """
    if not command or not isinstance(command, str):
        return

    text = command.strip().lower()
    log(f"Обработка команды: {text}", "debug")

    for pattern, (handler, pass_text) in COMMANDS:
        if re.search(pattern, text, re.IGNORECASE):
            try:
                handler(text) if pass_text else handler()
                return
            except Exception as e:
                log(f"Ошибка выполнения команды '{pattern}': {e}", "error")
                speak("Произошла ошибка при выполнении команды.")
                return

    # Музыкальный поиск (найди песню X, включи исполнителя Y) — через Ollama или паттерны
    if _try_music_intent(text):
        return

    # Разговорный ответ (молодец, спасибо, привет и т.п.)
    reply = get_conversation_response(text)
    if reply:
        speak(reply)
    else:
        speak(get_fallback_response())
