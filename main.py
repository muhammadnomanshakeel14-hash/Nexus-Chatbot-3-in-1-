"""
NEXUS (Nexus Chatbot)
--------------
Entry point. Run with:  python main.py
"""

from dotenv import load_dotenv

load_dotenv()  # loads GROQ_API_KEY from .env before anything else touches it

from app import run

if __name__ == "__main__":
    run()
