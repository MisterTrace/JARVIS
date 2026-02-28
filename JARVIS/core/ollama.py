"""Интеграция Ollama — понимание намерений (найди песню X, включи исполнителя Y)."""

import json
import re

from core.logger import log

def _get_ollama_url() -> str:
    try:
        import config
        return getattr(config, "OLLAMA_URL", "http://localhost:11434")
    except Exception:
        return "http://localhost:11434"


def _call_ollama(prompt: str, model: str = "llama3.2") -> str | None:
    """Вызывает Ollama API. Требуется запущенный Ollama (ollama run llama3.2)."""
    try:
        import urllib.request
        url = _get_ollama_url()
        data = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
        req = urllib.request.Request(
            f"{url}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            out = json.loads(resp.read().decode())
            return out.get("response", "").strip()
    except Exception as e:
        log(f"Ollama недоступна: {e}", "debug")
        return None


def parse_music_intent(text: str) -> dict | None:
    """Парсит намерение связанное с музыкой.

    Returns:
        {"action": "play"|"pause"|"search", "query": str} или None.
    """
    text = text.strip().lower()
    if not text:
        return None

    # Простые паттерны без Ollama
    if re.search(r"включи\s+музыку|врубай\s+музыку|запусти\s+музыку|play", text):
        return {"action": "play", "query": ""}
    if re.search(r"выключи\s+музыку|останови\s+музыку|пауза|стоп\s+музык", text):
        return {"action": "pause", "query": ""}
    if re.search(r"следующая|следующую|следующий|next", text):
        return {"action": "next", "query": ""}
    if re.search(r"предыдущ|previous", text):
        return {"action": "prev", "query": ""}

    # Поиск: найди песню X, включи исполнителя Y, поставь трек Z
    search_patterns = [
        r"найди\s+песню\s+(.+?)(?:\s+пожалуйста)?$",
        r"найди\s+песн[июя]\s+(.+)",
        r"включи\s+песню\s+(.+?)(?:\s+пожалуйста)?$",
        r"поставь\s+песню\s+(.+)",
        r"поставь\s+(.+)",
        r"найди\s+исполнителя\s+(.+)",
        r"включи\s+исполнителя\s+(.+)",
        r"включи\s+(.+?)(?:\s+пожалуйста)?$",
        r"найди\s+(.+)",
    ]
    for pat in search_patterns:
        m = re.search(pat, text, re.IGNORECASE | re.DOTALL)
        if m:
            query = m.group(1).strip()
            if len(query) > 2:
                return {"action": "search", "query": query}

    # Ollama для сложных фраз («найди что-нибудь под гитару»)
    try:
        import config
        ollama_model = getattr(config, "OLLAMA_MODEL", "llama3.2")
        prompt = f"""Ты парсер команд. Пользователь сказал: "{text}"
Определи намерение: play (включить музыку), pause (остановить), search (найти и включить).
Для search извлеки запрос поиска (песня, исполнитель, жанр).
Ответь ТОЛЬКО JSON: {{"action": "play"|"pause"|"search", "query": "..."}}
Если не про музыку — ответь {{"action": "none"}}."""
        resp = _call_ollama(prompt, ollama_model)
        if resp:
            # Очистить markdown если есть
            resp = re.sub(r"^```\w*\n?", "", resp)
            resp = re.sub(r"\n?```\s*$", "", resp)
            data = json.loads(resp)
            if data.get("action") in ("play", "pause", "search", "next", "prev"):
                return data
    except Exception as e:
        log(f"Ollama parse error: {e}", "debug")

    return None
