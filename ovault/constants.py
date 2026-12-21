

from .deps import Path, logging

# ── Logging ───────────────────────────────────────────────
LOG_FILE = Path.home() / ".ovault.log"
try:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
except OSError:
    pass
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("OVault")
