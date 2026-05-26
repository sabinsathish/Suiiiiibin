"""
Asterisk IVR + webhook routes.
Dialplan CURL calls /asterisk/route after language selection.
Supports both JSON POST and query parameter requests.
"""
from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import PlainTextResponse, JSONResponse
from sqlalchemy.orm import Session
from database import get_db, AshaWorker
from services.asterisk_service import route_emergency_call, get_sip_users, parse_language
from services.call_service import (
    create_call_log,
    create_active_call,
    update_call_status,
    broadcast_incoming,
    broadcast_analytics,
)
from services.recording_service import process_local_recording
from config import EMERGENCY_EXTENSION, FASTAPI_URL, IVR_LANGUAGE_MAP
from websocket_manager import manager
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/asterisk", tags=["asterisk"])


async def _process_route(db: Session, caller: str, uid: str, lang: str):
    call_sid = uid or f"AST{abs(hash(caller)) % 10**10}"
    routing = route_emergency_call(db, caller, lang)
    asha_worker = None
    if routing["asha_worker_id"]:
        asha_worker = db.query(AshaWorker).filter(AshaWorker.id == routing["asha_worker_id"]).first()

    await create_call_log(
        db, call_sid, routing["caller_phone"], asha_worker,
        routing["village"], "incoming", is_demo=False, language=routing["language"],
    )
    await create_active_call(db, call_sid, routing["caller_phone"], asha_worker, "ringing")
    await broadcast_incoming(
        caller_phone=routing["caller_phone"],
        village=routing["village"],
        asha_name=routing["asha_name"],
        call_sid=call_sid,
        language=routing["language"],
    )
    await broadcast_analytics(db)
    return call_sid, routing


def parse_request_data(data: dict, form_data: dict = None):
    """Extract caller, uid, lang from either JSON or form data."""
    caller = data.get("caller", form_data.get("caller", "1001") if form_data else "1001")
    uid = data.get("uid", form_data.get("uid", "") if form_data else "")
    lang = data.get("language", data.get("lang", form_data.get("language", form_data.get("lang", "1")) if form_data else "1"))
    return str(caller), str(uid), str(lang)


@router.get("/route")
@router.post("/route")
async def asterisk_route_call(
    request: Request,
    caller: str = Query(None),
    uid: str = Query(None),
    lang: str = Query(None),
    db: Session = Depends(get_db),
):
    """
    Route call to best ASHA worker after language selection.
    Supports: JSON POST, form POST, and query parameters.
    Returns: Plain text extension number for Asterisk dialplan.
    """
    
    # Parse request data from multiple sources
    query_caller = caller
    query_uid = uid
    query_lang = lang
    
    if request.method == "POST":
        content_type = request.headers.get("content-type", "")
        
        if "application/json" in content_type:
            try:
                body = await request.json()
                query_caller = query_caller or body.get("caller", "1001")
                query_uid = query_uid or body.get("uid", "")
                query_lang = query_lang or body.get("language", body.get("lang", "1"))
            except Exception as e:
                logger.warning(f"Failed to parse JSON: {e}")
        elif "form" in content_type:
            try:
                form_data = await request.form()
                query_caller = query_caller or form_data.get("caller", "1001")
                query_uid = query_uid or form_data.get("uid", "")
                query_lang = query_lang or form_data.get("language", form_data.get("lang", "1"))
            except Exception as e:
                logger.warning(f"Failed to parse form: {e}")
    
    # Set defaults
    query_caller = query_caller or "1001"
    query_uid = query_uid or ""
    query_lang = query_lang or "1"
    
    _, routing = await _process_route(db, query_caller, query_uid, query_lang)
    logger.info(f"Route: caller={query_caller}, uid={query_uid}, lang={query_lang} -> extension={routing['asha_extension']}")
    
    return PlainTextResponse(routing["asha_extension"])


@router.get("/route-detail")
@router.post("/route-detail")
async def asterisk_route_detail(
    request: Request,
    caller: str = Query(None),
    uid: str = Query(None),
    lang: str = Query(None),
    db: Session = Depends(get_db),
):
    """Return full routing details as JSON (for debugging/logging)."""
    
    query_caller = caller or "1001"
    query_uid = uid or ""
    query_lang = lang or "1"
    
    if request.method == "POST":
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                body = await request.json()
                query_caller = body.get("caller", query_caller)
                query_uid = body.get("uid", query_uid)
                query_lang = body.get("language", body.get("lang", query_lang))
            except Exception:
                pass
    
    call_sid, routing = await _process_route(db, query_caller, query_uid, query_lang)
    routing["call_sid"] = call_sid
    return routing


@router.post("/ivr-start")
@router.get("/ivr-start")
async def ivr_start(
    request: Request,
    caller: str = Query(None),
    uid: str = Query(None),
    language: str = Query(None),
    db: Session = Depends(get_db),
):
    """Called when IVR answers - logs incoming call before language selection."""
    
    query_caller = caller or "1001"
    query_uid = uid or ""
    query_lang = language or "1"
    
    if request.method == "POST":
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                body = await request.json()
                query_caller = body.get("caller", query_caller)
                query_uid = body.get("uid", query_uid)
                query_lang = body.get("language", query_lang)
            except Exception:
                pass
    
    call_sid = query_uid or f"AST{abs(hash(query_caller)) % 10**10}"
    from services.asterisk_service import identify_caller_by_sip
    patient, village, caller_id = identify_caller_by_sip(db, query_caller)
    
    await broadcast_incoming(
        caller_phone=caller_id,
        village=village,
        asha_name="IVR - selecting language",
        call_sid=call_sid,
        language=parse_language(query_lang),
    )
    
    logger.info(f"IVR Start: caller={caller_id}, uid={call_sid}, village={village}, language={parse_language(query_lang)}")
    
    return {
        "call_sid": call_sid,
        "status": "ivr_started",
        "languages": IVR_LANGUAGE_MAP,
        "caller": caller_id,
        "village": village
    }


@router.post("/incoming")
async def asterisk_incoming(request: Request, db: Session = Depends(get_db)):
    """Generic incoming call webhook."""
    data = {}
    if "json" in request.headers.get("content-type", ""):
        data = await request.json()
    else:
        data = dict(await request.form())

    caller = str(data.get("caller", data.get("CallerIDNum", "1001")))
    uid = str(data.get("uid", data.get("uniqueid", "")))
    lang = str(data.get("lang", data.get("language", "1")))

    call_sid, routing = await _process_route(db, caller, uid, lang)
    return {"call_sid": call_sid, **routing}


@router.post("/call-status")
@router.get("/call-status")
async def asterisk_call_status(
    request: Request,
    uid: str = Query(""),
    status: str = Query("completed"),
    duration: int = Query(0),
    db: Session = Depends(get_db),
):
    """Update call status and duration."""
    req_uid = uid
    req_status = status
    req_duration = duration
    
    if request.method == "POST":
        try:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                body = await request.json()
                req_uid = body.get("uid", req_uid)
                req_status = body.get("status", req_status)
                req_duration = int(body.get("duration", req_duration) or 0)
            else:
                form = await request.form()
                req_uid = form.get("uid", req_uid)
                req_status = form.get("status", req_status)
                req_duration = int(form.get("duration", req_duration) or 0)
        except Exception as e:
            logger.warning(f"Failed to parse call-status request: {e}")

    await update_call_status(db, str(req_uid), str(req_status).lower(), req_duration)
    await broadcast_analytics(db)
    
    logger.info(f"Call Status: uid={req_uid}, status={req_status}, duration={req_duration}s")
    
    return PlainTextResponse("OK")


@router.post("/recording-callback")
@router.get("/recording-callback")
async def asterisk_recording_callback(
    request: Request,
    uid: str = Query(""),
    file: str = Query(""),
    asha_ext: str = Query(""),
    result: str = Query(""),
    db: Session = Depends(get_db),
):
    """Process call completion and recording."""
    req_uid = uid
    req_file = file
    req_asha_ext = asha_ext
    req_result = result
    
    if request.method == "POST":
        try:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                body = await request.json()
                req_uid = body.get("uid", req_uid)
                req_file = body.get("file", req_file)
                req_asha_ext = body.get("asha_ext", req_asha_ext)
                req_result = body.get("result", req_result)
            else:
                form = await request.form()
                req_uid = form.get("uid", req_uid)
                req_file = form.get("file", req_file)
                req_asha_ext = form.get("asha_ext", req_asha_ext)
                req_result = form.get("result", req_result)
        except Exception as e:
            logger.warning(f"Failed to parse recording-callback: {e}")

    if req_file and req_uid:
        local_path = await process_local_recording(db, str(req_uid), str(req_file))
        await manager.send_call_update({
            "call_sid": str(req_uid),
            "status": "recording_saved",
            "recording_path": local_path,
            "asha_extension": req_asha_ext,
        })
        logger.info(f"Recording saved: uid={req_uid}, file={req_file}, path={local_path}")
    
    await broadcast_analytics(db)
    return PlainTextResponse("OK")


@router.get("/sip-users")
def list_sip_users():
    """List all SIP users and extensions."""
    return {
        "server": "127.0.0.1",
        "port": 5060,
        "transport": "UDP",
        "ivr_extension": EMERGENCY_EXTENSION,
        "fastapi_url": FASTAPI_URL,
        "languages": {"1": "english", "2": "kannada", "3": "hindi"},
        "users": get_sip_users(),
    }


@router.get("/health")
def asterisk_health():
    """Health check endpoint."""
    return {
        "provider": "asterisk",
        "configured": True,
        "ivr_extension": EMERGENCY_EXTENSION,
        "integration": ["IVR 5000", "CURL", "Docker Asterisk"],
    }


@router.get("/status")
def asterisk_status(db: Session = Depends(get_db)):
    """Get current Asterisk/IVR system status."""
    from database import ActiveCall
    active_calls = db.query(ActiveCall).filter(ActiveCall.status.in_(["ringing", "connecting", "in-progress", "bridged"])).all()
    return {
        "provider": "asterisk",
        "status": "running",
        "active_calls": len(active_calls),
        "ivr_extension": EMERGENCY_EXTENSION,
        "sip_port": 5060,
        "ami_port": 5038,
    }
