"""
ollama_client.py
Handles communication with the local OLLAMA server.
Works fully offline — no internet required.

Key fix for Qwen3:
  Qwen3 has a built-in "thinking mode" that generates long internal reasoning
  before answering. On CPU hardware this can take many minutes and appear
  to hang. We disable it by:
    1. Passing "think": false in the API payload
    2. Appending /no_think to the system prompt (see config.py)
"""

import requests
import json
from config import OLLAMA_BASE_URL, OLLAMA_MODELS_CONFIG, get_system_prompt


def is_ollama_running() -> bool:
    """Check if the OLLAMA server is up and reachable."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        return False


def get_available_models() -> list[str]:
    """Return locally downloaded model names, filtered to known configured models.
    Falls back to ALL downloaded models if none match the config.
    """
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            all_models = [m["name"] for m in data.get("models", [])]

            # Prefer models we have explicit config for (correct order)
            configured = [m for m in OLLAMA_MODELS_CONFIG if m in all_models]

            # Also include any downloaded model not in config (fallback)
            others = [m for m in all_models if m not in OLLAMA_MODELS_CONFIG]

            return configured + others
    except Exception:
        pass
    return []


def get_model_label(model_name: str) -> str:
    """Return a friendly display label for the model."""
    cfg = OLLAMA_MODELS_CONFIG.get(model_name, {})
    return cfg.get("label", model_name)


def is_thinking_model(model_name: str) -> bool:
    """Returns True if this model has think mode ENABLED in config."""
    cfg = OLLAMA_MODELS_CONFIG.get(model_name, {})
    return cfg.get("think", False)


def build_messages(chat_history: list[dict], user_message: str, model: str) -> list[dict]:
    """
    Build the full messages list for the OLLAMA API:
      [system prompt] + [full chat history] + [new user message]
    The system prompt is model-aware (Qwen3 gets /no_think appended).
    """
    system_prompt = get_system_prompt(model)
    messages = [{"role": "system", "content": system_prompt}]
    for entry in chat_history:
        messages.append({"role": entry["role"], "content": entry["content"]})
    messages.append({"role": "user", "content": user_message})
    return messages


def chat(
    user_message: str,
    chat_history: list[dict],
    model: str,
    stream: bool = True,
    temperature: float = 0.7,
    max_tokens: int = 512,
):
    """
    Send a message to OLLAMA and get a response.
    temperature and max_tokens come from the Settings panel in the UI.
    """
    messages = build_messages(chat_history, user_message, model)
    think_enabled = is_thinking_model(model)

    payload = {
        "model": model,
        "messages": messages,
        "stream": stream,
        "think": think_enabled,
        "options": {
            "temperature": temperature,
            "top_p": 0.9,
            "num_predict": max_tokens,
        },
    }

    url = f"{OLLAMA_BASE_URL}/api/chat"

    if stream:
        return _stream_response(url, payload, model)
    else:
        return _full_response(url, payload)


def _stream_response(url: str, payload: dict, model: str):
    """
    Generator that yields visible text tokens from the OLLAMA streaming endpoint.

    For Qwen3 with think=False, the API may still return a 'thinking' field
    in each chunk — we ignore it and only yield the 'content' field.
    """
    try:
        with requests.post(url, json=payload, stream=True, timeout=180) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if line:
                    chunk = json.loads(line)
                    message = chunk.get("message", {})

                    # Only yield the actual answer content, never the thinking tokens
                    token = message.get("content", "")
                    if token:
                        yield token

                    if chunk.get("done"):
                        break

    except requests.exceptions.ConnectionError:
        yield "❌ OLLAMA සේවාදායකයට සම්බන්ධ විය නොහැකිය. කරුණාකර `ollama serve` ධාවනය කරන්න."
    except requests.exceptions.Timeout:
        yield "⏱️ ප්‍රතිචාරය ලැබීමට බොහෝ කාලයක් ගත විය. නැවත උත්සාහ කරන්න."
    except Exception as e:
        yield f"❌ දෝෂයකි: {str(e)}"


def _full_response(url: str, payload: dict) -> str:
    """Return the complete response as a single string (non-streaming)."""
    try:
        response = requests.post(url, json=payload, timeout=180)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "")
    except requests.exceptions.ConnectionError:
        return "❌ OLLAMA සේවාදායකයට සම්බන්ධ විය නොහැකිය."
    except Exception as e:
        return f"❌ දෝෂයකි: {str(e)}"
