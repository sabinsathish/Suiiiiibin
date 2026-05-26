from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from database import get_db, AshaWorker
from models import AshaWorkerResponse, ToggleAvailabilityRequest
from auth import get_current_admin
from websocket_manager import manager

router = APIRouter(tags=["asha"])


@router.get("/asha-workers", response_model=List[AshaWorkerResponse])
def list_asha_workers(
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    workers = db.query(AshaWorker).all()
    return workers


@router.post("/toggle-availability")
async def toggle_availability(
    request: ToggleAvailabilityRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    worker = db.query(AshaWorker).filter(AshaWorker.id == request.worker_id).first()
    if not worker:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="ASHA worker not found")

    worker.is_available = request.is_available
    db.commit()
    db.refresh(worker)

    await manager.send_asha_status({
        "worker_id": worker.id,
        "name": worker.name,
        "village": worker.village,
        "is_available": worker.is_available,
    })

    return {"success": True, "worker": AshaWorkerResponse.model_validate(worker)}
