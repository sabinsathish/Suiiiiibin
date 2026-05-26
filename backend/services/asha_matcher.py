from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from database import AshaWorker, ActiveCall, Patient

# Village proximity map for mock rural Karnataka routing
VILLAGE_CLUSTERS = {
    "Kolar": ["Kolar", "Bengaluru Rural", "Srinivaspur"],
    "Hoskote": ["Hoskote", "Whitefield", "Kolar"],
    "Malur": ["Malur", "Kolar", "Hoskote"],
    "Mulbagal": ["Mulbagal", "Kolar", "Srinivaspur", "Malur"],
}

VILLAGE_COORDS = {
    "Kolar": (13.1360, 78.1292),
    "Hoskote": (13.0680, 77.7983),
    "Malur": (13.0030, 77.9370),
    "Mulbagal": (13.1630, 78.3930),
}


def normalize_phone(phone: str) -> str:
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) > 10:
        return digits[-10:]
    return digits


def identify_caller(db: Session, caller_phone: str) -> Tuple[Optional[Patient], str]:
    phone = normalize_phone(caller_phone)
    patient = db.query(Patient).filter(Patient.phone.contains(phone[-10:])).first()
    if patient:
        return patient, patient.village or "Kolar"
    return None, "Kolar"


def get_busy_asha_ids(db: Session) -> List[int]:
    active = db.query(ActiveCall).filter(
        ActiveCall.status.in_(["ringing", "connecting", "in-progress", "bridged"])
    ).all()
    return [a.asha_worker_id for a in active if a.asha_worker_id]


def village_match_score(worker_village: str, caller_village: str) -> int:
    if worker_village.lower() == caller_village.lower():
        return 100
    nearby = VILLAGE_CLUSTERS.get(caller_village, [caller_village])
    if worker_village in nearby:
        return 70
    for cluster, villages in VILLAGE_CLUSTERS.items():
        if caller_village in villages and worker_village in villages:
            return 50
    return 10


def find_nearest_asha(
    db: Session,
    caller_village: str,
    exclude_ids: Optional[List[int]] = None,
) -> Optional[AshaWorker]:
    exclude_ids = exclude_ids or []
    busy_ids = get_busy_asha_ids(db)
    exclude_ids = list(set(exclude_ids + busy_ids))

    query = db.query(AshaWorker).filter(AshaWorker.is_available == True)
    if exclude_ids:
        query = query.filter(~AshaWorker.id.in_(exclude_ids))
    workers = query.all()

    if not workers:
        return None

    scored = []
    for w in workers:
        score = village_match_score(w.village, caller_village)
        scored.append((score, w))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]


def find_asha_with_fallback(
    db: Session,
    caller_village: str,
    max_retries: int = 3,
) -> Tuple[Optional[AshaWorker], List[int]]:
    tried_ids: List[int] = []
    for _ in range(max_retries):
        worker = find_nearest_asha(db, caller_village, exclude_ids=tried_ids)
        if worker:
            return worker, tried_ids
        break
    return None, tried_ids
