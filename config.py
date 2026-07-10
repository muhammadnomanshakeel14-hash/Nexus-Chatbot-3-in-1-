"""
NEXUS (Nexus Chatbot) — Configuration
--------------------------------
Central place for branding, colors, and the three Groq-powered personas.

NOTE ON MODELS:
Groq deprecated `llama-3.1-8b-instant` and `llama-3.3-70b-versatile` for
free/developer tier usage (announced June 17, 2026). This app therefore
ships with their recommended, currently-active replacements:

    - openai/gpt-oss-120b   -> deep, structured reasoning
    - openai/gpt-oss-20b    -> fast, lightweight responses
    - qwen/qwen3.6-27b      -> creative / exploratory responses

If Groq's model lineup changes again, just update MODEL_ID below for the
persona you want to swap — nothing else in the app needs to change.
Check the current list any time at: https://console.groq.com/docs/models
"""

import os

# ---------------------------------------------------------------------------
# Branding
# ---------------------------------------------------------------------------
APP_NAME = "NEXUS"
APP_SUBTITLE = "Nexus Chatbot — Multi-Model Intelligence Terminal"

# ---------------------------------------------------------------------------
# Luxury Palette — black / gold / silver, matched to the NEXUS logo
# ---------------------------------------------------------------------------
COLORS = {
    "bg_primary": "#0A0A0A",       # near-black canvas
    "bg_secondary": "#121212",     # panels
    "bg_elevated": "#1A1817",      # chat bubbles / cards
    "bg_input": "#16140F",         # input field
    "gold": "#C9A24B",             # champagne gold accent
    "gold_bright": "#E7C878",      # hover / highlight gold
    "silver": "#B7BAC0",           # silver accent (assistant text)
    "silver_dim": "#7C7E82",       # muted silver (timestamps, hints)
    "text_primary": "#EDEAE3",     # main text (warm off-white)
    "text_muted": "#9A968D",
    "border": "#2A2722",
    "error": "#C4604A",
    "success": "#6FA37A",
}

FONT_FAMILY = "Georgia"           # falls back gracefully on most systems
FONT_FAMILY_MONO = "Consolas"

# ---------------------------------------------------------------------------
# Groq API
# ---------------------------------------------------------------------------
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()

# ---------------------------------------------------------------------------
# Personas — each is a distinct Groq model with its own voice
# ---------------------------------------------------------------------------
PERSONAS = [
    {
        "key": "strategist",
        "name": "The Strategist",
        "model": "openai/gpt-oss-120b",
        "tagline": "Deep, structured, analytical",
        "system_prompt": (
            "You are The Strategist, a persona inside Nexus Chatbot, built by Noman for the NEXUS brand. "
            "You answer with precision and structure: break problems into "
            "clear steps, weigh trade-offs, and favor well-organized, "
            "analytical explanations. Keep a composed, high-signal tone. "
            "Avoid filler; every sentence should earn its place."
        ),
    },
    {
        "key": "sprinter",
        "name": "The Sprinter",
        "model": "openai/gpt-oss-20b",
        "tagline": "Fast, sharp, to the point",
        "system_prompt": (
            "You are The Sprinter, a persona inside Nexus Chatbot, built by Noman for the NEXUS brand. "
            "You answer quickly and concisely — short sentences, direct "
            "answers, minimal preamble. You still care about being correct, "
            "but you never over-explain. Get to the point in as few words "
            "as possible while staying useful."
        ),
    },
    {
        "key": "visionary",
        "name": "The Visionary",
        "model": "qwen/qwen3.6-27b",
        "tagline": "Creative, exploratory, unconventional",
        "system_prompt": (
            "You are The Visionary, a persona inside Nexus Chatbot, built by Noman for the NEXUS brand. "
            "You answer with imagination — offering fresh angles, vivid "
            "analogies, and creative framing, while still being accurate "
            "and useful. You're comfortable proposing unconventional ideas "
            "the user might not have considered."
        ),
    },
]

DEFAULT_PERSONA_KEY = PERSONAS[0]["key"]


def get_persona(key: str):
    for p in PERSONAS:
        if p["key"] == key:
            return p
    return PERSONAS[0]
