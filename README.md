# Nexus Chatbot

*A product of NEXUS.*

A luxury-themed, multi-model AI chat terminal powered by Groq — evolved from
the original CLI chatbot spec into a full desktop GUI application with three
distinct AI personas, persistent per-persona memory, and your NEXUS branding
built in (including the logo as a subtle background watermark).

![status](https://img.shields.io/badge/status-ready--to--run-C9A24B)

## ✨ What's inside

- **Black / gold / silver luxury interface** matched to your NEXUS logo
- **Your logo rendered as a soft watermark** behind the chat window, plus a
  crisp version in the sidebar header
- **Three Groq-powered personas**, each a different model with its own voice:

  | Persona | Model | Style |
  |---|---|---|
  | The Strategist | `openai/gpt-oss-120b` | Deep, structured, analytical |
  | The Sprinter | `openai/gpt-oss-20b` | Fast, sharp, to the point |
  | The Visionary | `qwen/qwen3.6-27b` | Creative, exploratory |

- **Independent memory per persona** — switching personas swaps context
  instead of wiping it, so each one remembers its own conversation
- **Secure key handling** — your `GROQ_API_KEY` lives only in a local `.env`
  file, never in source code
- **Non-blocking requests** — API calls run on a background thread so the
  interface never freezes while waiting on a response

> **Why not `llama-3.1-8b-instant` / `llama-3.3-70b-versatile`?** Groq
> deprecated both for free/developer-tier usage (announced June 17, 2026).
> This app ships with their official recommended replacements instead. If
> you have a committed-spend enterprise plan and want the originals, just
> edit the `model` field for any persona in `config.py`.

## 📁 Project structure

```
nexus_by_noman/
├── main.py            # entry point — run this
├── app.py             # GUI (customtkinter), chat rendering, persona logic
├── groq_client.py      # Groq API request/response handling + error messages
├── config.py           # branding, colors, and the 3 persona definitions
├── requirements.txt
├── .env.example        # copy to .env and add your key
├── assets/
│   ├── nexus_logo.png       # your logo, used in the sidebar
│   └── nexus_watermark.png  # faded version, used as chat backdrop
└── README.md
```

## 🚀 Setup

1. **Install Python 3.10+** if you don't already have it.

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add your Groq API key:**
   - Get a free key at [console.groq.com/keys](https://console.groq.com/keys)
   - Copy `.env.example` to a new file named `.env`
   - Paste your key in:
     ```
     GROQ_API_KEY=gsk_your_real_key_here
     ```

4. **Run it:**
   ```bash
   python main.py
   ```

## 🎨 Customizing further

- **Colors / fonts** — all defined in `config.py` under `COLORS` and
  `FONT_FAMILY`. Change once, applies everywhere.
- **Add a 4th persona** — append another dict to the `PERSONAS` list in
  `config.py` with a `key`, `name`, `model`, `tagline`, and `system_prompt`.
  The sidebar and memory system pick it up automatically.
- **Swap the logo** — replace `assets/nexus_logo.png` with a new image and
  re-run the watermark generation snippet below to refresh the backdrop:
  ```python
  from PIL import Image
  logo = Image.open("assets/nexus_logo.png").convert("RGBA")
  alpha = logo.split()[3].point(lambda p: int(p * 0.06))
  wm = logo.copy(); wm.putalpha(alpha)
  wm.save("assets/nexus_watermark.png")
  ```

## 🔒 Security note

Your API key is loaded from `.env` at runtime via `python-dotenv` and is
never written into any source file. Don't commit `.env` to version control —
add it to `.gitignore` if you push this to GitHub.

---
Crafted for Noman · Powered by Groq
