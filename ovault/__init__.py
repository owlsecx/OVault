#!/usr/bin/env python3
# ============================================================
#  Tool      : OVault — Secure Password Manager
#  Category  : OCipher / Cryptography
#  Purpose   : Encrypted local password vault with full
#              credential management and advanced security
#  Developer : khaled.s.haddad
#  Website   : owlsec.org
#  Version   : v2.0.0
#  Year      : 2026
# ============================================================
#
#  Features  : AES-256-GCM encrypted vault (local file)
#              Argon2id master password KDF (fallback: PBKDF2)
#              Add / Edit / Delete / Search / Favourite entries
#              Password generator (configurable, passphrase mode)
#              Password strength meter (zxcvbn-style entropy)
#              Clipboard copy with auto-clear (configurable)
#              TOTP / 2FA live code generation & display
#              Tags & categories (custom + built-in)
#              Vault audit (weak / reused / old / no-2FA)
#              Import / Export (encrypted .ovault)
#              Auto-lock on idle (configurable)
#              Vault backup rotation (keep N backups)
#              Keyboard shortcuts throughout
#              Tray icon integration (optional)
#              Full OWLSec dark theme
#
#  Requires  : pip install cryptography
#  Optional  : pip install pyotp argon2-cffi pystray Pillow
#
# ============================================================

from .entry_point import main
