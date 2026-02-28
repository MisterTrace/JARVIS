"""Логирование для JARVIS."""

import logging
import sys
from pathlib import Path

import config

# Создаём директорию логов
config.LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("jarvis")
logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))

# Консоль
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_format = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
console_handler.setFormatter(console_format)
logger.addHandler(console_handler)

# Файл
file_handler = logging.FileHandler(
    config.LOG_DIR / "jarvis.log",
    encoding="utf-8",
)
file_handler.setLevel(logging.DEBUG)
file_format = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
file_handler.setFormatter(file_format)
logger.addHandler(file_handler)


def log(message: str, level: str = "info") -> None:
    """Логирует сообщение с указанным уровнем.

    Args:
        message: Текст сообщения.
        level: Уровень (debug, info, warning, error).
    """
    getattr(logger, level.lower(), logger.info)(message)
