"""
Legacy webhook routes – redirected to Asterisk integration.
Keeps /incoming-call, /connect-call, etc. for backward compatibility.
"""
from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import PlainTextResponse, Response
from sqlalchemy.orm import Session
from database import get_db
from routes.asterisk import (
    asterisk_route_call,
    asterisk_incoming,
    asterisk_call_status,
    asterisk_recording_callback,
)

router = APIRouter(tags=["webhooks"])


@router.post("/incoming-call")
@router.get("/incoming-call")
async def incoming_call(
    request: Request,
    db: Session = Depends(get_db),
    caller: str = Query("1001"),
    uid: str = Query(""),
):
    """Asterisk incoming call – returns SIP extension to dial (plain text)."""
    if request.method == "POST":
        return await asterisk_incoming(request, db)
    return await asterisk_route_call(caller=caller, uid=uid, db=db)


@router.post("/connect-call")
async def connect_call(request: Request, db: Session = Depends(get_db)):
    """ASHA leg connected – acknowledge for Asterisk."""
    form = await request.form()
    uid = form.get("CallSid", form.get("uid", ""))
    if uid:
        from services.call_service import update_call_status
        await update_call_status(db, str(uid), "connecting")
    return PlainTextResponse("OK")


@router.post("/call-status")
@router.get("/call-status")
async def call_status(request: Request, db: Session = Depends(get_db)):
    return await asterisk_call_status(request, db=db)


@router.post("/recording-callback")
@router.get("/recording-callback")
async def recording_callback(request: Request, db: Session = Depends(get_db)):
    return await asterisk_recording_callback(request, db=db)


@router.api_route("/voice", methods=["GET", "POST"])
async def voice_fallback(request: Request, db: Session = Depends(get_db)):
    return await incoming_call(request, db)
