from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LoginRequest(BaseModel):
    phone: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    admin_name: str


class AshaWorkerResponse(BaseModel):
    id: int
    name: str
    phone: str
    sip_extension: Optional[str] = None
    village: str
    is_available: bool

    class Config:
        from_attributes = True


class ToggleAvailabilityRequest(BaseModel):
    worker_id: int
    is_available: bool


class CallLogResponse(BaseModel):
    id: int
    call_sid: str
    caller_phone: str
    asha_worker_name: Optional[str]
    village: Optional[str]
    language: Optional[str] = None
    status: str
    duration_seconds: int
    recording_path: Optional[str]
    is_demo: bool
    started_at: datetime
    ended_at: Optional[datetime]

    class Config:
        from_attributes = True


class SimulateCallRequest(BaseModel):
    caller_phone: Optional[str] = "9876543210"
    village: Optional[str] = "Kolar"
    language: Optional[str] = "english"


class AnalyticsResponse(BaseModel):
    total_calls: int
    active_calls: int
    completed_calls: int
    available_asha: int
    total_asha: int
