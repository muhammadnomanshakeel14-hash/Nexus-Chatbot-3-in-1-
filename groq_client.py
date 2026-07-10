"""
NEXUS (Nexus Chatbot) — Groq Client
-------------------------------
Thin wrapper around Groq's OpenAI-compatible chat completions endpoint.
Uses `requests` directly (no extra SDK dependency needed).
"""

import requests
from config import GROQ_API_URL, GROQ_API_KEY


class GroqError(Exception):
    """Raised for any Groq API failure, with a user-friendly message."""


def send_chat(model: str, system_prompt: str, history: list, timeout: int = 60) -> str:
    """
    Send a conversation to Groq and return the assistant's reply text.

    Parameters
    ----------
    model : str
        Groq model id, e.g. "openai/gpt-oss-120b"
    system_prompt : str
        The persona's system instruction.
    history : list of {"role": "user"|"assistant", "content": str}
        Prior turns for this persona's conversation (memory vault).
    """
    if not GROQ_API_KEY:
        raise GroqError(
            "No Groq API key found. Create a .env file (see .env.example) "
            "with GROQ_API_KEY=your_key_here, then restart NEXUS."
        )

    messages = [{"role": "system", "content": system_prompt}] + history

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1024,
    }
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=timeout)
    except requests.exceptions.ConnectionError:
        raise GroqError("Couldn't reach Groq's servers. Check your internet connection.")
    except requests.exceptions.Timeout:
        raise GroqError("The request to Groq timed out. Please try again.")

    if resp.status_code == 401:
        raise GroqError("Groq rejected the API key (401). Double-check GROQ_API_KEY in .env.")
    if resp.status_code == 429:
        raise GroqError("Rate limit hit (429). Wait a moment before sending another message.")
    if resp.status_code == 404:
        raise GroqError(
            f"Model '{model}' was not found (404). It may have been deprecated — "
            "check https://console.groq.com/docs/models and update config.py."
        )
    if not resp.ok:
        raise GroqError(f"Groq API error {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError):
        raise GroqError("Unexpected response format from Groq.")
