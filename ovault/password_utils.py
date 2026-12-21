

from .deps import Tuple, datetime, math, re, secrets, string
from .ui import COMMON_WORDS, CY, DM, GR, OR, PK, RD, YL

# ═══════════════════════════════════════════════════════════════
#  PASSWORD UTILITIES
# ═══════════════════════════════════════════════════════════════

class PwUtil:

    # Common patterns that reduce score
    _PATTERNS = [
        re.compile(r"(.)\1{2,}"),           # repeated chars
        re.compile(r"(012|123|234|345|456|567|678|789|890)"),
        re.compile(r"(abc|bcd|cde|def|efg|fgh|ghi|hij|ijk|jkl|klm|lmn|mno|nop|opq|pqr|qrs|rst|stu|tuv|uvw|vwx|wxy|xyz)", re.I),
        re.compile(r"(qwerty|asdf|zxcv)", re.I),
    ]

    @staticmethod
    def strength(pw: str) -> Tuple[int, str, str]:
        if not pw:
            return 0, "—", DM
        cs = (26 * bool(re.search(r"[a-z]", pw)) +
              26 * bool(re.search(r"[A-Z]", pw)) +
              10 * bool(re.search(r"\d",    pw)) +
              32 * bool(re.search(r"[^A-Za-z0-9]", pw)))
        entropy = len(pw) * math.log2(max(cs, 1))
        # Penalty for patterns
        penalty = sum(5 for p in PwUtil._PATTERNS if p.search(pw))
        # Penalty for common passwords
        if pw.lower() in COMMON_WORDS:
            penalty += 30
        score = max(0, min(100, int(entropy * 1.4) - penalty))
        if score < 20:  return score, "Terrible",    RD
        if score < 40:  return score, "Very Weak",   PK
        if score < 55:  return score, "Weak",         OR
        if score < 70:  return score, "Fair",         YL
        if score < 85:  return score, "Strong",       GR
        return score,           "Very Strong",  CY

    @staticmethod
    def generate(length: int = 20, upper: bool = True, lower: bool = True,
                 digits: bool = True, symbols: bool = True,
                 exclude: str = "", passphrase: bool = False,
                 words: int = 5) -> str:
        if passphrase:
            # EFF-style passphrase from built-in word list
            wl = [
                "apple","brave","cloud","delta","eagle","flame","ghost","happy",
                "ivory","jolly","kite","lemon","maple","night","ocean","piano",
                "quiet","river","storm","tiger","ultra","valor","whisky","xenon",
                "yacht","zebra","amber","bloom","cedar","dawn","ember","frost",
                "grace","haven","iris","jade","knack","lunar","mocha","noble",
                "olive","pearl","quest","raven","slate","thorn","umbra","viper",
                "waltz","xray","yield","zonal","axiom","blaze","crisp","dusk",
            ]
            return "-".join(secrets.choice(wl) for _ in range(words))
        pool = ""
        required = []
        if lower:
            pool += string.ascii_lowercase
            required.append(secrets.choice(string.ascii_lowercase))
        if upper:
            pool += string.ascii_uppercase
            required.append(secrets.choice(string.ascii_uppercase))
        if digits:
            pool += string.digits
            required.append(secrets.choice(string.digits))
        if symbols:
            sym = "!@#$%^&*()-_=+[]{}|;:,.<>?"
            pool += sym
            required.append(secrets.choice(sym))
        pool = "".join(c for c in pool if c not in exclude)
        if not pool:
            pool = string.ascii_letters + string.digits
        fill = [secrets.choice(pool) for _ in range(max(0, length - len(required)))]
        pw_list = required + fill
        secrets.SystemRandom().shuffle(pw_list)
        return "".join(pw_list)

    @staticmethod
    def is_weak(pw: str) -> bool:
        return PwUtil.strength(pw)[0] < 50

    @staticmethod
    def is_old(date_str: str, days: int = 90) -> bool:
        try:
            return (datetime.now() - datetime.fromisoformat(date_str)).days > days
        except Exception:
            return False

    @staticmethod
    def entropy_bits(pw: str) -> float:
        if not pw:
            return 0.0
        cs = (26 * bool(re.search(r"[a-z]", pw)) +
              26 * bool(re.search(r"[A-Z]", pw)) +
              10 * bool(re.search(r"\d",    pw)) +
              32 * bool(re.search(r"[^A-Za-z0-9]", pw)))
        return round(len(pw) * math.log2(max(cs, 1)), 1)
