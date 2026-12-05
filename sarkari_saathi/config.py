"""Settings and supported languages. Add a language by adding one line to LANGUAGES."""
import os
from dataclasses import dataclass

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


@dataclass(frozen=True)
class Language:
    code: str      # ISO code, also used by gTTS
    name: str      # English name, used inside prompts
    native: str    # name shown in the UI


LANGUAGES = {
    "mr": Language("mr", "Marathi", "मराठी"),
    "hi": Language("hi", "Hindi", "हिन्दी"),
    "ta": Language("ta", "Tamil", "தமிழ்"),
    "bn": Language("bn", "Bengali", "বাংলা"),
    "en": Language("en", "simple English", "English"),
}
DEFAULT_LANGUAGE = "mr"
MAX_IMAGE_SIDE = 1600
