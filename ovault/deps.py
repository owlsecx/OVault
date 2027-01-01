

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

import argparse
try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext, filedialog, messagebox, simpledialog
except ImportError:
    tk = None
    ttk = None
    scrolledtext = None
    filedialog = None
    messagebox = None
    simpledialog = None
import sys, os, json, math, hashlib, base64, secrets, string, re
import threading, time, struct, hmac, shutil, logging, platform
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Tuple, Any
from contextlib import suppress

# ── Optional dependencies ─────────────────────────────────
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False
    Cipher = algorithms = modes = default_backend = hashes = PBKDF2HMAC = None

try:
    from argon2.low_level import hash_secret_raw, Type
    HAVE_ARGON2 = True
except ImportError:
    HAVE_ARGON2 = False
    hash_secret_raw = Type = None

try:
    import pyotp
    HAVE_PYOTP = True
except ImportError:
    HAVE_PYOTP = False
    pyotp = None

try:
    import pystray
    from PIL import Image as PILImage, ImageDraw
    HAVE_TRAY = True
except Exception:
    HAVE_TRAY = False
    pystray = PILImage = ImageDraw = None
