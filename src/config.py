from os import getenv
from pathlib import Path

DEBUG:bool = int(getenv("DEBUG_MODE", "0")) == 1

DATA_DIR = Path("/data/") if not DEBUG else Path(__file__).parent.parent / "data"
LOGS_DIR = DATA_DIR / "logs"

FORWARDED_ALLOW_IPS = getenv("FORWARDED_ALLOW_IPS") or None
CONTACT_NAME = getenv("CONTACT_NAME")
CONTACT_URL = getenv("CONTACT_URL") or None
CONTACT_EMAIL = getenv("CONTACT_EMAIL") or None

CONTACT = {
	"name": CONTACT_NAME
}
if CONTACT_URL:
	CONTACT["url"] = CONTACT_URL
if CONTACT_EMAIL:
	CONTACT["email"] = CONTACT_EMAIL

HOST: str = getenv("HOST", "127.0.0.1") if DEBUG else "0.0.0.0"
PORT: int = int(getenv("PORT", "8000")) if DEBUG else 8000
