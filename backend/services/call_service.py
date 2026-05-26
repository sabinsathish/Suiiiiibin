import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from database import CallLog, ActiveCall, AshaWorker
from services.asha_matcher import identify_caller, find_asha_with_fallback, normalize_phone
from websocket_manager import manager


async def create_call_log(
    db: Session,
    call_sid: str,
    caller_phone: str,
    asha_worker: Optional[AshaWorker],
    village: str,
    status: str = "initiated",
    is_demo: bool = False,
    language: Optional[str] = None,
) -> CallLog:
    log = CallLog(
        call_sid=call_sid,
        caller_phone=normalize_phone(caller_phone) if len(str(caller_phone)) > 4 else str(caller_phone),
        asha_worker_id=asha_worker.id if asha_worker else None,
        asha_worker_name=asha_worker.name if asha_worker else None,
        village=village,
        language=language,
        status=status,
        is_demo=is_demo,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


async def create_active_call(
    db: Session,
    call_sid: str,
    caller_phone: str,
    asha_worker: Optional[AshaWorker],
    status: str = "ringing",
    is_demo: bool = False,
) -> ActiveCall:
    active = ActiveCall(
        call_sid=call_sid,
        caller_phone=str(caller_phone),
        asha_worker_id=asha_worker.id if asha_worker else None,
        asha_phone=asha_worker.phone if asha_worker else None,
        status=status,
        is_demo=is_demo,
    )
    db.add(active)
    db.commit()
    db.refresh(active)
    return active


async def update_call_status(
    db: Session,
    call_sid: str,
    status: str,
    duration: int = 0,
) -> Optional[CallLog]:
    active = db.query(ActiveCall).filter(ActiveCall.call_sid == call_sid).first()
    if active:
        active.status = status
        db.commit()

    log = db.query(CallLog).filter(CallLog.call_sid == call_sid).first()
    if log:
        log.status = status
        if duration:
            log.duration_seconds = duration
        if status in ("completed", "failed", "no-answer", "busy"):
            log.ended_at = datetime.utcnow()
            if active:
                db.delete(active)
        db.commit()
        db.refresh(log)

        await manager.send_call_update({
            "call_sid": call_sid,
            "status": status,
            "caller_phone": log.caller_phone,
            "asha_worker_name": log.asha_worker_name,
            "village": log.village,
            "language": log.language,
        })
        return log
    return None


async def broadcast_incoming(
    caller_phone: str,
    village: str,
    asha_name: Optional[str],
    call_sid: str,
    status: str = "incoming",
    language: Optional[str] = None,
):
    await manager.send_incoming_call({
        "call_sid": call_sid,
        "caller_phone": caller_phone,
        "village": village,
        "asha_worker_name": asha_name,
        "language": language,
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
    })


async def broadcast_analytics(db: Session):
    total = db.query(CallLog).count()
    active = db.query(ActiveCall).count()
    completed = db.query(CallLog).filter(CallLog.status == "completed").count()
    available = db.query(AshaWorker).filter(AshaWorker.is_available == True).count()
    total_asha = db.query(AshaWorker).count()

    await manager.send_analytics_refresh({
        "total_calls": total,
        "active_calls": active,
        "completed_calls": completed,
        "available_asha": available,
        "total_asha": total_asha,
    })


def generate_demo_call_sid() -> str:
    return f"DEMO{uuid.uuid4().hex[:12].upper()}"
