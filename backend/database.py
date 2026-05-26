from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(100), default="Admin")
    created_at = Column(DateTime, default=datetime.utcnow)


class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    phone = Column(String(20), unique=True, nullable=False, index=True)
    sip_extension = Column(String(10), unique=True, nullable=True)
    village = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)


class AshaWorker(Base):
    __tablename__ = "asha_workers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    sip_extension = Column(String(10), unique=True, nullable=True)
    village = Column(String(100), nullable=False)
    is_available = Column(Boolean, default=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CallLog(Base):
    __tablename__ = "call_logs"
    id = Column(Integer, primary_key=True, index=True)
    call_sid = Column(String(100), unique=True, index=True)
    caller_phone = Column(String(20), nullable=False)
    asha_worker_id = Column(Integer, ForeignKey("asha_workers.id"), nullable=True)
    asha_worker_name = Column(String(100))
    village = Column(String(100))
    language = Column(String(20), nullable=True)
    status = Column(String(50), default="initiated")
    duration_seconds = Column(Integer, default=0)
    recording_path = Column(String(500))
    recording_url = Column(String(500))
    is_demo = Column(Boolean, default=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    notes = Column(Text)


class ActiveCall(Base):
    __tablename__ = "active_calls"
    id = Column(Integer, primary_key=True, index=True)
    call_sid = Column(String(100), unique=True, index=True)
    caller_phone = Column(String(20), nullable=False)
    asha_worker_id = Column(Integer, ForeignKey("asha_workers.id"), nullable=True)
    asha_phone = Column(String(20))
    status = Column(String(50), default="ringing")
    conference_sid = Column(String(100))
    parent_call_sid = Column(String(100))
    is_demo = Column(Boolean, default=False)
    started_at = Column(DateTime, default=datetime.utcnow)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
