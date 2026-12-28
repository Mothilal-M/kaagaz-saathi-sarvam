"""Models, languages and voices used by Kaagaz Saathi.

Every Sarvam model id lives here so it is easy to see which products the app uses.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Sarvam products used by the app
CHAT_MODEL = "sarvam-105b"  # Q&A agent (10xGraph) and the summary card
STT_MODEL = "saaras:v4"  # voice questions, any Indian language, auto-detect
TTS_MODEL = "bulbul:v4-flash"  # spoken answers
TTS_FALLBACK_MODEL = "bulbul:v3"  # used if a v4 persona is refused
TTS_FALLBACK_SPEAKER = "kavya"
TRANSLATE_MODEL = "mayura:v1"  # summary card in the user's language
VISION_MODEL = "sarvam-vision-v1"  # Document AI parse (reads the photo or PDF)

SARVAM_CHAT_BASE_URL = "https://api.sarvam.ai/v2"


@dataclass(frozen=True)
class Language:
    code: str
    name: str  # English name, used in prompts
    native: str  # shown in the UI
    speaker: str  # bulbul:v4-flash persona


# The 11 languages that speech, translation and text-to-speech all support.
LANGUAGES: dict[str, Language] = {
    lang.code: lang
    for lang in [
        Language("hi-IN", "Hindi", "हिन्दी", "ritu_hi_conversation"),
        Language("te-IN", "Telugu", "తెలుగు", "kavitha_te_conversation"),
        Language("ta-IN", "Tamil", "தமிழ்", "vijay_ta_narration"),
        Language("kn-IN", "Kannada", "ಕನ್ನಡ", "chaitra_kn_conversation"),
        Language("ml-IN", "Malayalam", "മലയാളം", "ishita_enhi_companion"),
        Language("bn-IN", "Bengali", "বাংলা", "roopa_bn_conversational"),
        Language("mr-IN", "Marathi", "मराठी", "ishita_mr_conversational"),
        Language("gu-IN", "Gujarati", "ગુજરાતી", "pooja_gu_conversational"),
        Language("pa-IN", "Punjabi", "ਪੰਜਾਬੀ", "anand_pa_conversation"),
        Language("od-IN", "Odia", "ଓଡ଼ିଆ", "ishita_enhi_companion"),
        Language("en-IN", "English", "English", "simran_en_conversation"),
    ]
}

DEFAULT_LANGUAGE = "hi-IN"


def get_language(code: str | None) -> Language:
    """Return a supported language, falling back to the default."""
    if code and code in LANGUAGES:
        return LANGUAGES[code]
    return LANGUAGES[DEFAULT_LANGUAGE]


def api_key() -> str | None:
    """The Sarvam key comes only from the environment, never from code or the UI."""
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    return key or None


def tts_model() -> str:
    """Bulbul model for spoken answers. KAAGAZ_TTS_MODEL can switch it, for example to a
    preview model you have early access to, without writing its name into the code."""
    return os.environ.get("KAAGAZ_TTS_MODEL", "").strip() or TTS_MODEL


def tts_speaker(language: Language) -> str:
    """Voice for a language. KAAGAZ_TTS_SPEAKER sets one voice for every language."""
    return os.environ.get("KAAGAZ_TTS_SPEAKER", "").strip() or language.speaker


def translate_mode() -> str:
    """Mayura style. classic-colloquial keeps everyday words in the user's own language;
    KAAGAZ_TRANSLATE_MODE can pick formal, modern-colloquial or code-mixed instead."""
    mode = os.environ.get("KAAGAZ_TRANSLATE_MODE", "").strip()
    return mode if mode in TRANSLATE_MODES else "classic-colloquial"


TRANSLATE_MODES = {"formal", "modern-colloquial", "classic-colloquial", "code-mixed"}


def demo_mode() -> bool:
    return os.environ.get("KAAGAZ_DEMO_MODE", "0").strip() in {"1", "true", "yes"}
