"""JARVIS - Конфигурация голосового ассистента."""

from pathlib import Path

# Пути
PROJECT_ROOT = Path(__file__).parent.resolve()
MODEL_PATH = PROJECT_ROOT / "models" / "vosk-model-ru"

# Распознавание речи
SAMPLE_RATE = 16000
BLOCK_SIZE = 8000
READ_CHUNK = 4000
CHANNELS = 1

# Wake word (слова-активаторы) — можно не говорить, команды работают и без него
WAKE_WORDS = ("джарвис", "jarvis", "джаравис")

# TTS: ru-RU-DmitryNeural (русский мужской) — en-GB-RyanNeural не озвучивает русский
TTS_VOICE = "ru-RU-DmitryNeural"

# Ollama (для понимания: найди песню X, включи исполнителя Y)
# Установи: ollama run llama3.2
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2"

# Логирование
LOG_DIR = PROJECT_ROOT / "logs"
LOG_LEVEL = "INFO"
