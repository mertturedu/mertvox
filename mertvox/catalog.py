"""Languages, built-in voices and input checks. Needs no PyTorch, so it loads at once."""
import json
from pathlib import Path

VOICES = Path(__file__).parent / "voices"
# The 12 languages with their own voices, by their own names.
OWN_VOICES = {
    "en": "English", "tr": "Türkçe", "es": "Español", "pt": "Português", "de": "Deutsch", "fr": "Français",
    "it": "Italiano", "ru": "Русский", "ar": "العربية", "ja": "日本語", "zh": "中文", "id": "Bahasa Indonesia",
}
LANGUAGES = [*OWN_VOICES, *"my da nl fi el he hi km ko lo ms no pl sw sv tl th vi".split()]
# Text, reference and speech share the cache, about 100 seconds of speech at most. Characters per second differ by language.
MAX_CHARACTERS, MAX_BY_LANGUAGE = 600, dict.fromkeys(("ar", "he", "hi", "th", "ja", "zh", "ko"), 300)


def voices():
    return json.loads((VOICES / "voices.json").read_text(encoding="utf-8"))


def base_language(lang):
    """'pt_BR' -> 'pt'"""
    return lang.lower().replace("_", "-").split("-")[0]


def default_voice(lang):
    language = base_language(lang)
    return "narrator" if language == "tr" else language if language in voices() else "donor"


def check_input(text, lang="en", voice=None):
    """Raise ValueError for a wrong language, voice or text, before anything is downloaded. Returns the path of the voice."""
    language = base_language(lang)
    if language not in LANGUAGES:
        raise ValueError(f"unknown language '{lang}'; use one of {', '.join(LANGUAGES)}")
    voice = voice or default_voice(language)
    path = VOICES / f"{voice}.wav" if voice in voices() else Path(voice)
    if not path.is_file():
        raise ValueError(f"unknown voice '{voice}'; use one of {', '.join(voices())} or the path of a wav file")
    if not text.strip():
        raise ValueError("the text is empty")
    limit = MAX_BY_LANGUAGE.get(language, MAX_CHARACTERS)
    if len(text) > limit:
        raise ValueError(f"the text has {len(text)} characters, the limit for this language is {limit}: split it at a paragraph")
    return path
