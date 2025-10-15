# config.py - central configuration for the Voice Assistant
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Path to Vosk model folder (absolute or relative to BASE_DIR)
VOSK_MODEL_PATH = os.path.join(BASE_DIR, "vosk-model-small-en-us-0.15")

# Hotword phrase (lowercase)
HOTWORD = "hey assistant"

# Voice biometric model files (produced by training)
VOICE_CLF_PATH = os.path.join(BASE_DIR, "voice_clf.joblib")
VOICE_SCALER_PATH = os.path.join(BASE_DIR, "voice_scaler.joblib")
VOICE_DB_DIR = os.path.join(BASE_DIR, "voice_profiles")

# Audio settings
SAMPLE_RATE = 16000
VERIF_DURATION = 2    # seconds for verification sample
CMD_DURATION = 5      # seconds for command recording

# Biometric threshold (probability)
VERIF_THRESHOLD = 0.65

# OpenAI API key (optional). If using environment var OPENAI_API_KEY, leave empty here.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
