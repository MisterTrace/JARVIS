"""Определение wake word (слова-активатора) для JARVIS."""

import re

import config


def is_wake_word(text: str) -> bool:
    """Проверяет, содержит ли текст wake word.

    Args:
        text: Распознанная речь.

    Returns:
        True, если текст содержит wake word.
    """
    if not text or not isinstance(text, str):
        return False
    normalized = text.strip().lower()
    return any(w in normalized for w in config.WAKE_WORDS)


def extract_command_after_wake_word(text: str) -> str:
    """Если в тексте есть wake word и команда — возвращает команду после wake word.

    Например: «джарвис сделай погромче» → «сделай погромче»
    """
    if not text or not isinstance(text, str):
        return ""
    normalized = text.strip().lower()
    for w in config.WAKE_WORDS:
        if w in normalized:
            parts = normalized.split(w, 1)
            if len(parts) > 1:
                rest = parts[1].strip()
                rest = re.sub(r"\s+", " ", rest)
                return rest
    return ""
