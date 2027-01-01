

from .deps import Path, logging

# ── Logging ───────────────────────────────────────────────
LOG_FILE = Path.home() / ".ovault.log"
try:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
except OSError:
    pass
try:
    _log_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
except OSError:
    _log_handler = logging.NullHandler()
logging.basicConfig(
    handlers=[_log_handler],
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("OVault")
