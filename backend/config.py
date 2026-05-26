import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
RECORDINGS_DIR = BASE_DIR / "recordings"
RECORDINGS_DIR.mkdir(exist_ok=True)

ASTERISK_DIR = BASE_DIR / "docker-asterisk"
ASTERISK_RECORDINGS_DIR = Path(
    os.getenv("ASTERISK_RECORDINGS_DIR", str(RECORDINGS_DIR))
)
ASTERISK_RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'health_seva.db'}")

TELEPHONY_PROVIDER = "asterisk"

ASTERISK_HOST = os.getenv("ASTERISK_HOST", "127.0.0.1")
ASTERISK_AMI_PORT = int(os.getenv("ASTERISK_AMI_PORT", "5038"))
ASTERISK_AMI_USER = os.getenv("ASTERISK_AMI_USER", "healthseva")
ASTERISK_AMI_SECRET = os.getenv("ASTERISK_AMI_SECRET", "healthseva_ami_secret")

FASTAPI_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000")
EMERGENCY_EXTENSION = os.getenv("EMERGENCY_EXTENSION", "5000")
IVR_EXTENSION = EMERGENCY_EXTENSION
ADMIN_SIP_EXTENSION = os.getenv("ADMIN_SIP_EXTENSION", "9001")
VILLAGER_SIP_EXTENSION = os.getenv("VILLAGER_SIP_EXTENSION", "1001")
SIP_PASSWORD = os.getenv("SIP_PASSWORD", "1234")

JWT_SECRET = os.getenv("JWT_SECRET", "health-seva-dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

ADMIN_PHONE = os.getenv("ADMIN_PHONE", "9980878406")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

SIP_VILLAGE_MAP = {
    "1001": "Kolar",
    "1002": "Hoskote",
    "1003": "Malur",
    "1004": "Mulbagal",
}

# IVR language key press → language name
IVR_LANGUAGE_MAP = {
    "1": "english",
    "2": "kannada",
    "3": "hindi",
}
