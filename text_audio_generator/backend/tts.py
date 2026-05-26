import shutil
import subprocess
from pathlib import Path
from typing import Dict, Tuple

from gtts import gTTS


PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_DIR / "output_audio"
ASTERISK_AUDIO_DIR = PROJECT_DIR.parent / "backend" / "docker-asterisk" / "audio"

LANGUAGE_NAMES = {
    "en": "english",
    "hi": "hindi",
    "kn": "kannada",
}

OUTPUT_FILES = {
    "en": "output_en.mp3",
    "hi": "output_hi.mp3",
    "kn": "output_kn.mp3",
}


def generate_speech_files(translations: Dict[str, str]) -> Dict[str, str]:
    """Create MP3 speech files and optional Asterisk-friendly WAV copies."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    generated_files: Dict[str, str] = {}

    for language_code, translated_text in translations.items():
        if language_code not in OUTPUT_FILES:
            continue

        mp3_path = OUTPUT_DIR / OUTPUT_FILES[language_code]

        try:
            tts = gTTS(text=translated_text, lang=language_code, slow=False)
            tts.save(str(mp3_path))
        except Exception as exc:
            raise RuntimeError(f"TTS failed for language '{language_code}'.") from exc

        convert_to_wav_if_ffmpeg_exists(mp3_path)
        generated_files[LANGUAGE_NAMES[language_code]] = relative_path(mp3_path)

    return generated_files


def publish_to_asterisk_audio() -> Tuple[bool, Dict[str, str]]:
    """Copy generated WAV files to Asterisk's mounted custom audio folder."""
    source_to_target = {
        "english": (OUTPUT_DIR / "output_en.wav", ASTERISK_AUDIO_DIR / "message_en.wav"),
        "hindi": (OUTPUT_DIR / "output_hi.wav", ASTERISK_AUDIO_DIR / "message_hi.wav"),
        "kannada": (OUTPUT_DIR / "output_kn.wav", ASTERISK_AUDIO_DIR / "message_kn.wav"),
    }

    ASTERISK_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    published_files: Dict[str, str] = {}

    for language, (source, target) in source_to_target.items():
        if not source.exists():
            return False, published_files

        shutil.copyfile(source, target)
        published_files[language] = target.relative_to(PROJECT_DIR.parent).as_posix()

    return True, published_files


def convert_to_wav_if_ffmpeg_exists(mp3_path: Path) -> bool:
    """Create an 8000Hz mono WAV beside the MP3 when ffmpeg is available."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False

    wav_path = mp3_path.with_suffix(".wav")
    command = [
        ffmpeg,
        "-y",
        "-i",
        str(mp3_path),
        "-ar",
        "8000",
        "-ac",
        "1",
        "-sample_fmt",
        "s16",
        str(wav_path),
    ]

    try:
        subprocess.run(command, check=True, capture_output=True)
    except subprocess.CalledProcessError:
        return False

    return True


def relative_path(path: Path) -> str:
    return path.relative_to(PROJECT_DIR).as_posix()
