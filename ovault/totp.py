

from .deps import HAVE_PYOTP, base64, hashlib, hmac, pyotp, struct, time

# ═══════════════════════════════════════════════════════════════
#  TOTP ENGINE
# ═══════════════════════════════════════════════════════════════

class TotpEngine:
    """Minimal RFC 6238 TOTP — no extra deps.  pyotp used if available."""

    @staticmethod
    def _hotp(key_b32: str, counter: int) -> str:
        try:
            key = base64.b32decode(key_b32.upper().replace(" ", ""), casefold=True)
        except Exception:
            return "──────"
        msg = struct.pack(">Q", counter)
        mac = hmac.new(key, msg, hashlib.sha1).digest()
        off = mac[-1] & 0x0F
        code = struct.unpack(">I", mac[off:off+4])[0] & 0x7FFFFFFF
        return f"{code % 1_000_000:06d}"

    @staticmethod
    def now(secret: str) -> str:
        if HAVE_PYOTP:
            try:
                return pyotp.TOTP(secret.replace(" ","")).now()
            except Exception:
                pass
        return TotpEngine._hotp(secret, int(time.time()) // 30)

    @staticmethod
    def remaining() -> int:
        return 30 - int(time.time()) % 30
