# ============================================================
# config.py - Application Configuration Settings
# ============================================================
# This file stores all the settings (like passwords, model names)
# in one place so you only need to change things here.
# ============================================================

import os

class Config:
    """
    All application settings are stored here.
    Think of this as the 'settings menu' for the chatbot.
    """

    # ----------------------------------------------------------
    # Flask Security Key
    # This is used to keep user sessions secure.
    # In production, change this to a long random string!
    # ----------------------------------------------------------
    SECRET_KEY = os.environ.get('SECRET_KEY', 'kkrgenai-mental-health-bot-secret-2024')

    # ----------------------------------------------------------
    # Database Settings
    # SQLite stores chat history and user data locally.
    # No need for external database servers!
    # ----------------------------------------------------------
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'data', 'chatbot.db')

    # ----------------------------------------------------------
    # AI Model Settings
    # We use Microsoft's DialoGPT - a free, open-source model
    # trained to have human-like conversations.
    #
    # Options:
    #   'microsoft/DialoGPT-small'   → Fast, less memory (recommended for beginners)
    #   'microsoft/DialoGPT-medium'  → Balanced performance
    #   'microsoft/DialoGPT-large'   → Best quality, needs more RAM
    # ----------------------------------------------------------
    MODEL_NAME = os.environ.get('MODEL_NAME', 'microsoft/DialoGPT-medium')

    # Maximum number of previous messages to remember in a conversation
    MAX_HISTORY_LENGTH = 5

    # Maximum length of each AI response (in tokens/words)
    MAX_RESPONSE_LENGTH = 200

    # ----------------------------------------------------------
    # Crisis Detection Settings
    # These keywords trigger the emergency escalation protocol
    # ----------------------------------------------------------
    CRISIS_KEYWORDS = [
        'suicide', 'kill myself', 'end my life', 'want to die',
        'self harm', 'hurt myself', 'no reason to live',
        'cant go on', "can't go on", 'hopeless', 'worthless',
        'overdose', 'cutting myself', 'suicidal'
    ]

    # ----------------------------------------------------------
    # Company / Branding Info
    # ----------------------------------------------------------
    COMPANY_NAME = "KKRGENAI Innovations"
    COMPANY_WEBSITE = "https://kkrgenaiinnovations.com/"
    COMPANY_WHATSAPP = "+1 470-861-6312"
    COMPANY_EMAIL = "info@kkrgenaiinnovations.com"

    SOCIAL_LINKS = {
        "twitter":   "https://x.com/kkr_genai_",
        "facebook":  "https://www.facebook.com/kkrgenaiinnovations",
        "instagram": "https://www.instagram.com/kkrgenaiinnovations/",
        "linkedin":  "https://www.linkedin.com/company/kkr-genai-innovations/about/"
    }

    # ----------------------------------------------------------
    # Emergency Resources
    # ----------------------------------------------------------
    CRISIS_HOTLINE = "988"          # Suicide & Crisis Lifeline (US)
    CRISIS_TEXT_LINE = "HOME to 741741"  # Crisis Text Line

    # Flask debug mode (set to False in production)
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    HOST = '0.0.0.0'
    PORT = int(os.environ.get('PORT', 5000))
