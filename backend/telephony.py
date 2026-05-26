"""
Asterisk PBX telephony layer.
Uses AMI for outbound originate when needed; primary routing via dialplan + FastAPI.
"""
import socket
import logging
from typing import Optional
from config import (
    ASTERISK_HOST,
    ASTERISK_AMI_PORT,
    ASTERISK_AMI_USER,
    ASTERISK_AMI_SECRET,
    EMERGENCY_EXTENSION,
)

logger = logging.getLogger(__name__)


def is_telephony_configured() -> bool:
    return True


def get_webhook_base() -> str:
    from config import FASTAPI_URL
    return FASTAPI_URL.rstrip("/")


def ami_send_action(action: str, params: dict) -> bool:
    """Send a simple AMI action (sync). Used for optional outbound originate."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((ASTERISK_HOST, ASTERISK_AMI_PORT))

        def read_line():
            data = b""
            while True:
                ch = sock.recv(1)
                if not ch or ch == b"\n":
                    break
                data += ch
            return data.decode().strip()

        banner = read_line()
        sock.send(f"Action: Login\r\nUsername: {ASTERISK_AMI_USER}\r\nSecret: {ASTERISK_AMI_SECRET}\r\n\r\n".encode())
        read_line()

        lines = [f"Action: {action}"]
        for k, v in params.items():
            lines.append(f"{k}: {v}")
            
        lines.append("")
        sock.send("\r\n".join(lines).encode())

        sock.send(b"Action: Logoff\r\n\r\n")
        sock.close()
        return True
    except Exception as e:
        logger.warning("AMI action failed: %s", e)
        return False


async def originate_to_extension(
    asha_extension: str,
    call_sid: str,
    caller_extension: str = "1001",
) -> Optional[str]:
    """
    Optional AMI Originate – dial ASHA extension into emergency conference.
    Primary routing is handled by dialplan; this is a fallback helper.
    """
    context = "health-seva"
    channel = f"PJSIP/{asha_extension}"
    success = ami_send_action("Originate", {
        "Channel": channel,
        "Context": context,
        "Exten": "bridge",
        "Priority": "1",
        "CallerID": f"HealthSeva <{caller_extension}>",
        "Variable": f"CALL_SID={call_sid}",
        "Async": "true",
    })
    return call_sid if success else None


def get_emergency_dial_string() -> str:
    return EMERGENCY_EXTENSION
