"""JARVIS — точка входа голосового ассистента."""

import signal
import sys

from core.brain import process
from core.logger import log
from voice.listener import listen
from voice.speaker import speak
from voice.wakeword import is_wake_word, extract_command_after_wake_word

_running = True


def _shutdown(*_):
    """Корректное завершение по Ctrl+C."""
    global _running
    _running = False
    log("Завершение работы...", "info")


def main() -> None:
    """Основной цикл JARVIS."""
    signal.signal(signal.SIGINT, _shutdown)
    if sys.platform == "win32":
        signal.signal(signal.SIGBREAK, _shutdown)

    try:
        speak("Джарвис активирован.")
    except Exception as e:
        log(f"Ошибка TTS при старте: {e}", "error")
        print("[JARVIS]: Джарвис активирован. (озвучивание недоступно)")

    while _running:
        try:
            text = listen()
        except FileNotFoundError as e:
            log(str(e), "error")
            sys.exit(1)
        except KeyboardInterrupt:
            break
        except Exception as e:
            log(f"Ошибка распознавания: {e}", "error")
            continue

        if not _running:
            break

        if not text:
            continue

        log(f"Услышано: {text}", "info")

        # Команда: если есть wake word — берём часть после него, иначе вся фраза
        if is_wake_word(text):
            try:
                speak("Слушаю.")
            except Exception as e:
                log(f"Ошибка TTS: {e}", "error")
            command = extract_command_after_wake_word(text)
            if not command:
                try:
                    command = listen()
                except Exception as e:
                    log(f"Ошибка распознавания команды: {e}", "error")
                    continue
        else:
            # Без wake word — обрабатываем всё услышанное как команду
            command = text

        if not _running:
            break

        if command:
            process(command)

    log("JARVIS остановлен.", "info")


if __name__ == "__main__":
    main()
