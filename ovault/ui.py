

from .deps import Path

# ─── PALETTE ─────────────────────────────────────────────
BG      = "#0d1117"
SB      = "#161b22"
SB2     = "#1c2128"
BORDER  = "#30363d"
BORDER2 = "#21262d"
CY      = "#39c5cf"
MG      = "#c678dd"
GR      = "#3fb950"
RD      = "#f85149"
YL      = "#e3b341"
OR      = "#d29922"
DM      = "#8b949e"
WH      = "#e6edf3"
BL      = "#58a6ff"
PK      = "#ff7b72"

FONT_MONO   = ("Consolas", 10)
FONT_MONO_S = ("Consolas", 9)
FONT_MONO_L = ("Consolas", 12)
FONT_BOLD   = ("Consolas", 10, "bold")
FONT_LABEL  = ("Consolas", 10)
FONT_SMALL  = ("Consolas", 8)
FONT_TITLE  = ("Consolas", 11, "bold")

TOOL_NAME    = "OVault"
VERSION      = "v2.0.0"
DEV          = "khaled.s.haddad"
SITE         = "owlsec.org"
YEAR         = "2026"

# KDF settings
PBKDF2_ITER   = 600_000
ARGON2_TIME   = 3
ARGON2_MEM    = 65536
ARGON2_PAR    = 2
ARGON2_LEN    = 32

# Paths & timings
VAULT_FILE    = Path.home() / ".ovault.db"
BACKUP_DIR    = Path.home() / ".ovault_backups"
MAX_BACKUPS   = 5
CLIP_CLEAR_S  = 30
IDLE_LOCK_S   = 300
TOTP_REFRESH  = 1000   # ms

# Keyboard shortcuts
KB = {
    "new":      "<Control-n>",
    "edit":     "<Control-e>",
    "delete":   "<Delete>",
    "copy_pw":  "<Control-c>",
    "copy_usr": "<Control-u>",
    "search":   "<Control-f>",
    "lock":     "<Control-l>",
    "gen":      "<Control-g>",
    "audit":    "<Control-a>",
    "export":   "<Control-e>",
}

ASCII_OWL = """\
   /\\___/\\
  ( o   o )
  (  =^=  )
   )     (
  (_______)"""

CATEGORIES = [
    "Login", "Email", "Banking", "SSH Key",
    "API Key", "Credit Card", "Note", "2FA / TOTP",
    "Social", "Work", "VPN", "Database", "Other",
]

COMMON_WORDS = [
    "correct","horse","battery","staple","dragon",
    "sunshine","monkey","master","password","letmein",
    "welcome","admin","login","root","toor",
]
