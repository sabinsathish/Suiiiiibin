import asyncio
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db, CallLog, ActiveCall, AshaWorker
from models import CallLogResponse, SimulateCallRequest, AnalyticsResponse
from auth import get_current_admin
from services.asha_matcher import identify_caller, find_asha_with_fallback, normalize_phone
from services.call_service import (
    create_call_log,
    create_active_call,
    update_call_status,
    broadcast_incoming,
    broadcast_analytics,
    generate_demo_call_sid,
)
from services.recording_service import save_mock_recording
from websocket_manager import manager
from config import ADMIN_PHONE

router = APIRouter(tags=["calls"])


@router.get("/call-logs", response_model=List[CallLogResponse])
def get_call_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    logs = db.query(CallLog).order_by(CallLog.started_at.desc()).limit(limit).all()
    return logs


@router.get("/active-calls")
def get_active_calls(
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    active = db.query(ActiveCall).all()
    return [
        {
            "call_sid": a.call_sid,
            "caller_phone": a.caller_phone,
            "asha_worker_id": a.asha_worker_id,
            "asha_phone": a.asha_phone,
            "status": a.status,
            "is_demo": a.is_demo,
            "started_at": a.started_at.isoformat() if a.started_at else None,
        }
        for a in active
    ]


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    return AnalyticsResponse(
        total_calls=db.query(CallLog).count(),
        active_calls=db.query(ActiveCall).count(),
        completed_calls=db.query(CallLog).filter(CallLog.status == "completed").count(),
        available_asha=db.query(AshaWorker).filter(AshaWorker.is_available == True).count(),
        total_asha=db.query(AshaWorker).count(),
    )


@router.post("/simulate-call")
async def simulate_incoming_call(
    request: SimulateCallRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    """Demo mode: simulate full incoming call → ASHA assign → bridge → recording."""
    call_sid = generate_demo_call_sid()
    caller_phone = normalize_phone(request.caller_phone or "9876543210")
    village = request.village or "Kolar"

    patient, detected_village = identify_caller(db, caller_phone)
    village = request.village or detected_village

    asha_worker, _ = find_asha_with_fallback(db, village)
    if not asha_worker:
        asha_worker = db.query(AshaWorker).first()

    language = request.language or "english"

    await broadcast_incoming(
        caller_phone=caller_phone,
        village=village,
        asha_name=asha_worker.name if asha_worker else "Unassigned",
        call_sid=call_sid,
        status="incoming",
        language=language,
    )

    await create_call_log(db, call_sid, caller_phone, asha_worker, village, "incoming", is_demo=True, language=language)
    await create_active_call(db, call_sid, caller_phone, asha_worker, "ringing", is_demo=True)

    await manager.send_call_update({
        "call_sid": call_sid,
        "status": "routing",
        "message": f"Routing to {asha_worker.name} ({asha_worker.village})" if asha_worker else "No ASHA available",
    })

    await asyncio.sleep(1.5)

    await update_call_status(db, call_sid, "connecting")
    await manager.send_call_update({
        "call_sid": call_sid,
        "status": "calling_asha",
        "asha_phone": asha_worker.phone if asha_worker else ADMIN_PHONE,
    })

    await asyncio.sleep(2)

    await update_call_status(db, call_sid, "bridged")
    await manager.send_call_update({
        "call_sid": call_sid,
        "status": "bridged",
        "message": "Calls bridged successfully",
    })

    await asyncio.sleep(2)

    recording_path = save_mock_recording(call_sid)
    log = await update_call_status(db, call_sid, "completed", duration=127)
    if log:
        log.recording_path = recording_path
        log.is_demo = True
        db.commit()

    await broadcast_analytics(db)

    return {
        "success": True,
        "call_sid": call_sid,
        "caller_phone": caller_phone,
        "village": village,
        "asha_worker": asha_worker.name if asha_worker else None,
        "language": language,
        "recording_path": recording_path,
        "status": "completed",
    }
