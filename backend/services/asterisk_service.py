"""
Asterisk PBX + IVR integration service.
SIP extension mapping, multilingual IVR, ASHA routing.
"""
import re
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from database import AshaWorker, Patient
from services.asha_matcher import find_asha_with_fallback
from config import (
    SIP_VILLAGE_MAP,
    ADMIN_SIP_EXTENSION,
    ADMIN_PHONE,
    IVR_LANGUAGE_MAP,
    SIP_PASSWORD,
)


def normalize_sip_extension(value: str) -> str:
    if not value:
        return ""
    digits = re.sub(r"\D", "", value)
    for ext in ["1001", "1002", "1003", "1004", "2001", "2002", "2003", "2004", "9001", "5000"]:
        if ext in digits:
            return ext
    if len(digits) >= 4:
        return digits[-4:]
    return digits


def parse_language(lang: str) -> str:
    """Convert IVR digit or name to language string."""
    if not lang:
        return "english"
    lang = str(lang).strip().lower()
    if lang in IVR_LANGUAGE_MAP:
        return IVR_LANGUAGE_MAP[lang]
    if lang in ("english", "kannada", "hindi", "en", "kn", "hi"):
        mapping = {"en": "english", "kn": "kannada", "hi": "hindi"}
        return mapping.get(lang, lang)
    return "english"


def identify_caller_by_sip(db: Session, caller: str) -> Tuple[Optional[Patient], str, str]:
    ext = normalize_sip_extension(caller)
    if ext:
        patient = db.query(Patient).filter(Patient.sip_extension == ext).first()
        if patient:
            return patient, patient.village or "Kolar", ext
        if ext in SIP_VILLAGE_MAP:
            return None, SIP_VILLAGE_MAP[ext], ext
    from services.asha_matcher import identify_caller
    patient, village = identify_caller(db, caller)
    return patient, village, ext or caller


def get_asha_sip_extension(worker: AshaWorker) -> str:
    if worker.sip_extension:
        return worker.sip_extension
    mapping = {"Lakshmi": "2001", "Meena": "2002", "Kavya": "2003", "Asha Devi": "2004"}
    return mapping.get(worker.name, ADMIN_SIP_EXTENSION)


def route_emergency_call(db: Session, caller: str, language: str = "english") -> dict:
    """
    ASHA matching after IVR language selection.
    Language is stored for logs; routing uses village proximity.
    """
    patient, village, caller_id = identify_caller_by_sip(db, caller)
    lang = parse_language(language)
    asha_worker, _ = find_asha_with_fallback(db, village)

    if asha_worker:
        asha_ext = get_asha_sip_extension(asha_worker)
        asha_name = asha_worker.name
        asha_phone = asha_worker.phone
    else:
        asha_ext = ADMIN_SIP_EXTENSION
        asha_name = "Emergency Admin"
        asha_phone = ADMIN_PHONE

    return {
        "caller_extension": caller_id,
        "caller_phone": caller_id if caller_id.isdigit() and len(caller_id) <= 4 else caller,
        "village": village,
        "language": lang,
        "asha_extension": asha_ext,
        "asha_name": asha_name,
        "asha_phone": asha_phone,
        "asha_worker_id": asha_worker.id if asha_worker else None,
        "patient_name": patient.name if patient else None,
        "fallback_used": asha_worker is None,
        "dial_string": f"PJSIP/{asha_ext}",
    }


def get_sip_users() -> list:
    pwd = SIP_PASSWORD
    return [
        {"extension": "1001", "role": "Villager", "name": "Ramesh", "village": "Kolar", "password": pwd},
        {"extension": "1002", "role": "Villager", "name": "Savitri", "village": "Hoskote", "password": pwd},
        {"extension": "2001", "role": "ASHA", "name": "Lakshmi", "village": "Kolar", "password": pwd},
        {"extension": "2002", "role": "ASHA", "name": "Meena", "village": "Hoskote", "password": pwd},
        {"extension": "2003", "role": "ASHA", "name": "Kavya", "village": "Malur", "password": pwd},
        {"extension": "2004", "role": "ASHA", "name": "Asha Devi", "village": "Mulbagal", "password": pwd},
        {"extension": "9001", "role": "Admin", "name": "Emergency Admin", "village": "All", "password": pwd},
        {"extension": "5000", "role": "IVR Hotline", "name": "Health Seva IVR", "village": "All", "password": "n/a"},
    ]


def is_asterisk_configured() -> bool:
    return True
