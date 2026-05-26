from typing import Dict

from googletrans import Translator


TARGET_LANGUAGES = {
    "en": "english",
    "hi": "hindi",
    "kn": "kannada",
}


def translate_texts(text: str) -> Dict[str, str]:
    """Translate input text into all supported target languages."""
    translator = Translator()
    translations: Dict[str, str] = {}

    for language_code in TARGET_LANGUAGES:
        try:
            result = translator.translate(text, dest=language_code)
        except Exception as exc:
            raise RuntimeError(f"Translation failed for language '{language_code}'.") from exc

        translations[language_code] = result.text

    return translations
