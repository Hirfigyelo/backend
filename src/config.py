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

class _LLMCONF:
	BASE_URL = getenv("LLM_BASE_URL")
	API_KEY = getenv("LLM_API_KEY")
	MODEL = getenv("LLM_MODEL")

LLM_CONFIG = _LLMCONF()
if (LLM_CONFIG.BASE_URL is None) or (LLM_CONFIG.API_KEY is None) or (LLM_CONFIG.MODEL is None):
	raise EnvironmentError("LLM Configuration not set up properly")
