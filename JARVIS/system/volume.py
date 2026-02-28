"""Управление громкостью системы (Windows)."""

from core.logger import log

_session = None


def _get_session():
    """Возвращает интерфейс громкости pycaw (lazy init)."""
    global _session
    if _session is None:
        try:
            from pycaw.pycaw import AudioUtilities
            device = AudioUtilities.GetSpeakers()
            _session = device.EndpointVolume
        except Exception as e:
            log(f"Ошибка инициализации pycaw: {e}", "error")
            raise
    return _session


def get_volume() -> float:
    """Возвращает текущую громкость (0.0–1.0)."""
    try:
        return _get_session().GetMasterVolumeLevelScalar()
    except Exception as e:
        log(f"Ошибка получения громкости: {e}", "error")
        return 0.0


def set_volume(value: float) -> bool:
    """Устанавливает громкость (0.0–1.0).

    Returns:
        True при успехе.
    """
    value = max(0.0, min(1.0, value))
    try:
        _get_session().SetMasterVolumeLevelScalar(value, None)
        return True
    except Exception as e:
        log(f"Ошибка установки громкости: {e}", "error")
        return False


def volume_up(step: float = 0.1) -> bool:
    """Увеличивает громкость на step."""
    current = get_volume()
    return set_volume(current + step)


def volume_down(step: float = 0.1) -> bool:
    """Уменьшает громкость на step."""
    current = get_volume()
    return set_volume(current - step)


def volume_mute() -> bool:
    """Выключает звук."""
    return set_volume(0.0)


def volume_max() -> bool:
    """Устанавливает максимальную громкость."""
    return set_volume(1.0)
