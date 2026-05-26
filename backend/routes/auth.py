from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Admin
from models import LoginRequest, TokenResponse
from auth import verify_password, create_access_token
from config import ADMIN_PHONE

router = APIRouter(tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    phone = request.phone.strip()
    if len(phone) == 10:
        phone = phone

    admin = db.query(Admin).filter(
        (Admin.phone == phone) | (Admin.phone.endswith(phone[-10:]))
    ).first()

    if not admin or not verify_password(request.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid phone or password")

    token = create_access_token(data={"sub": admin.phone})
    return TokenResponse(access_token=token, admin_name=admin.name)
