import shutil
from typing import Optional
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session
from config import RECORDINGS_DIR, ASTERISK_RECORDINGS_DIR
from database import CallLog


def _resolve_source(path_str: str) -> Optional[Path]:
    """Resolve Asterisk recording path (absolute or relative)."""
    p = Path(path_str)
    if p.exists():
        return p
    # Try asterisk monitor dir
    for base in [ASTERISK_RECORDINGS_DIR, RECORDINGS_DIR]:
        candidate = base / path_str
        if candidate.exists():
            return candidate
        candidate = base / Path(path_str).name
        if candidate.exists():
            return candidate
    return None


async def process_local_recording(
    db: Session,
    call_sid: str,
    source_path: str,
) -> Optional[str]:
    """Copy Asterisk MixMonitor WAV into backend/recordings/."""
    call_log = db.query(CallLog).filter(CallLog.call_sid == call_sid).first()
    if not call_log:
        return None

    source = _resolve_source(source_path)
    if not source:
        call_log.notes = f"Recording not found: {source_path}"
        db.commit()
        return None

    ext = source.suffix or ".wav"
    filename = f"call_{call_sid}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
    dest = RECORDINGS_DIR / filename

    try:
        shutil.copy2(source, dest)
        call_log.recording_path = str(dest)
        call_log.recording_url = f"/recordings/{filename}"
        db.commit()
        return str(dest)
    except Exception as e:
        call_log.notes = f"Recording copy failed: {e}"
        db.commit()
        return None


def save_mock_recording(call_sid: str) -> str:
    """Create placeholder recording for dashboard demo simulation."""
    filename = f"call_{call_sid}_demo.wav"
    filepath = RECORDINGS_DIR / filename
    # Minimal WAV header (44 bytes) + silence
    wav_header = (
        b"RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00"
        b"\x40\x1f\x00\x00\x80\x3e\x00\x00\x02\x00\x10\x00data\x00\x00\x00\x00"
    )
    filepath.write_bytes(wav_header)
    return str(filepath)


async def process_recording_callback(
    db: Session,
    call_sid: str,
    recording_path: str,
) -> Optional[str]:
    """Unified recording handler (local path from Asterisk)."""
    return await process_local_recording(db, call_sid, recording_path)
