#!/usr/bin/env python3
"""
Health Seva – Multilingual IVR Audio Generator
Generates Asterisk-compatible WAV files (8kHz mono) using gTTS.

Usage:
  cd backend
  python scripts/generate_ivr_audio.py

Output:
  backend/asterisk/sounds/custom/*.wav
  (copy to /var/lib/asterisk/sounds/custom/ on Linux)
"""
import sys
import wave
import struct
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "asterisk" / "sounds" / "custom"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# IVR dialogues
IVR_SCRIPTS = {
    "select_language": {
        "text": (
            "Welcome to Health Seva emergency helpline. "
            "Press 1 for English. Press 2 for Kannada. Press 3 for Hindi."
        ),
        "lang": "en",
    },
    "english_welcome": {
        "text": (
            "Welcome to Health Seva. "
            "Please wait while we connect you to your nearest ASHA health worker."
        ),
        "lang": "en",
    },
    "kannada_welcome": {
        "text": (
            "ಹೆಲ್ತ್ ಸೇವಾಗೆ ಸ್ವಾಗತ. "
            "ದಯವಿಟ್ಟು ನಿರೀಕ್ಷಿಸಿ, ನಾವು ನಿಮ್ಮ ಹತ್ತಿರದ ಅಶಾ ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರಿಗೆ ಸಂಪರ್ಕಿಸುತ್ತೇವೆ."
        ),
        "lang": "kn",
    },
    "hindi_welcome": {
        "text": (
            "हेल्थ सेवा में आपका स्वागत है। "
            "कृपया प्रतीक्षा करें, हम आपको आपके निकटतम आशा स्वास्थ्य कार्यकर्ता से जोड़ रहे हैं।"
        ),
        "lang": "hi",
    },
}


def get_ffmpeg_exe() -> str:
    """Resolve ffmpeg: system PATH, then imageio-ffmpeg bundle."""
    import shutil
    import subprocess

    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
    return "ffmpeg"


def mp3_to_asterisk_wav(mp3_path: Path, wav_path: Path):
    """Convert MP3 to 8kHz mono WAV for Asterisk."""
    ffmpeg = get_ffmpeg_exe()
    import subprocess
    try:
        subprocess.run(
            [
                ffmpeg, "-y", "-i", str(mp3_path),
                "-ar", "8000", "-ac", "1", "-sample_fmt", "s16",
                str(wav_path),
            ],
            check=True,
            capture_output=True,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"  ffmpeg failed: {e}")

    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_mp3(str(mp3_path))
        audio = audio.set_frame_rate(8000).set_channels(1).set_sample_width(2)
        audio.export(str(wav_path), format="wav")
        return True
    except Exception as e:
        print(f"  pydub failed: {e}")

    return False


def generate_with_gtts(name: str, text: str, lang: str) -> bool:
    try:
        from gtts import gTTS
    except ImportError:
        print("Install gTTS: pip install gTTS pydub")
        return False

    mp3_path = OUTPUT_DIR / f"{name}.mp3"
    wav_path = OUTPUT_DIR / f"{name}.wav"

    print(f"Generating: {name} ({lang})...")
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(str(mp3_path))

    if mp3_to_asterisk_wav(mp3_path, wav_path):
        size_kb = wav_path.stat().st_size // 1024
        print(f"  -> {wav_path} ({size_kb} KB)")
        return True

    print(f"  WARNING: WAV conversion failed. MP3 kept at: {mp3_path}")
    return False


def convert_existing_mp3():
    """Convert any MP3 in output dir to Asterisk WAV."""
    converted = 0
    for mp3_path in OUTPUT_DIR.glob("*.mp3"):
        wav_path = mp3_path.with_suffix(".wav")
        print(f"Converting {mp3_path.name}...")
        if mp3_to_asterisk_wav(mp3_path, wav_path):
            size_kb = wav_path.stat().st_size // 1024
            print(f"  -> {wav_path.name} ({size_kb} KB)")
            converted += 1
    return converted


def generate_beep_fallback(name: str, duration_sec: float = 2.0):
    """Generate a simple tone WAV if TTS unavailable."""
    wav_path = OUTPUT_DIR / f"{name}.wav"
    rate = 8000
    n_samples = int(rate * duration_sec)
    with wave.open(str(wav_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        for i in range(n_samples):
            val = int(16000 * (0.3 if (i // 400) % 2 == 0 else -0.3))
            wf.writeframes(struct.pack("<h", val))
    print(f"  Fallback tone: {wav_path}")


def main():
    print("Health Seva IVR Audio Generator")
    print(f"Output: {OUTPUT_DIR}\n")

    gtts_ok = False
    try:
        import gtts  # noqa
        gtts_ok = True
    except ImportError:
        print("gTTS not installed. Run: pip install gTTS pydub")
        print("Generating fallback beep files instead.\n")

    for name, cfg in IVR_SCRIPTS.items():
        if gtts_ok:
            ok = generate_with_gtts(name, cfg["text"], cfg["lang"])
            if not ok:
                generate_beep_fallback(name)
        else:
            generate_beep_fallback(name)

    # Re-convert any MP3 left from partial runs
    convert_existing_mp3()

    print("\nGenerated files:")
    for wav in sorted(OUTPUT_DIR.glob("*.wav")):
        print(f"  {wav.name} ({wav.stat().st_size // 1024} KB)")

    print("\nDone! Copy WAV files to Asterisk:")
    print("  Linux: sudo cp asterisk/sounds/custom/*.wav /var/lib/asterisk/sounds/custom/")
    print("  Then:  asterisk -rx 'dialplan reload'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
