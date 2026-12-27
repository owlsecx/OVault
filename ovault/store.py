

from .deps import Dict, HAVE_ARGON2, List, Optional, Path, base64, datetime, json, os, secrets, shutil
from .constants import log
from .crypto import VaultCrypto
from .password_utils import PwUtil
from .ui import BACKUP_DIR, MAX_BACKUPS, VAULT_FILE

# ═══════════════════════════════════════════════════════════════
#  VAULT STORE
# ═══════════════════════════════════════════════════════════════

class VaultStore:
    """Manages the encrypted vault file with backup rotation."""

    def __init__(self):
        self._key:     Optional[bytes] = None
        self._entries: List[Dict]      = []
        self._salt:    Optional[bytes] = None
        self._kdf_id:  bytes           = VaultCrypto.KDF_ARGON2
        self._dirty    = False

    @property
    def unlocked(self) -> bool:
        return self._key is not None

    @property
    def entries(self) -> List[Dict]:
        return list(self._entries)

    # ── Create / Open ─────────────────────────────────────────
    def create(self, password: str) -> bool:
        try:
            self._kdf_id  = VaultCrypto.KDF_ARGON2 if HAVE_ARGON2 else VaultCrypto.KDF_PBKDF2
            self._salt    = os.urandom(32)
            self._key     = VaultCrypto.derive_key(password, self._salt, self._kdf_id)
            self._entries = []
            self._save()
            log.info("Vault created (KDF=%s)", "argon2id" if HAVE_ARGON2 else "pbkdf2")
            return True
        except Exception as exc:
            log.exception("Vault create failed: %s", exc)
            return False

    def open(self, password: str) -> bool:
        try:
            raw  = VAULT_FILE.read_bytes()
            salt, kdf_id, blob = VaultCrypto.unpack_vault(raw)
            key  = VaultCrypto.derive_key(password, salt, kdf_id)
            data = VaultCrypto.decrypt(blob, key)
            self._entries = json.loads(data.decode())
            self._key     = key
            self._salt    = salt
            self._kdf_id  = kdf_id
            self._dirty   = False
            log.info("Vault opened — %d entries", len(self._entries))
            return True
        except Exception as exc:
            log.warning("Vault open failed: %s", exc)
            return False

    def exists(self) -> bool:
        return VAULT_FILE.exists()

    def change_master(self, new_password: str) -> bool:
        try:
            self._kdf_id = VaultCrypto.KDF_ARGON2 if HAVE_ARGON2 else VaultCrypto.KDF_PBKDF2
            self._salt   = os.urandom(32)
            self._key    = VaultCrypto.derive_key(new_password, self._salt, self._kdf_id)
            self._save()
            log.info("Master password changed")
            return True
        except Exception as exc:
            log.exception("Change master failed: %s", exc)
            return False

    # ── Save + Backup ─────────────────────────────────────────
    def _save(self):
        if self._key is None:
            return
        data = json.dumps(self._entries, ensure_ascii=False).encode()
        blob = VaultCrypto.encrypt(data, self._key)
        raw  = VaultCrypto.pack_vault(self._salt, self._kdf_id, blob)
        VAULT_FILE.write_bytes(raw)
        self._dirty = False
        self._rotate_backups()

    def _rotate_backups(self):
        try:
            BACKUP_DIR.mkdir(exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            dst = BACKUP_DIR / f"ovault_backup_{ts}.db"
            shutil.copy2(VAULT_FILE, dst)
            backups = sorted(BACKUP_DIR.glob("ovault_backup_*.db"))
            for old in backups[:-MAX_BACKUPS]:
                old.unlink(missing_ok=True)
        except Exception:
            pass

    def lock(self):
        self._key     = None
        self._entries = []
        self._salt    = None

    # ── CRUD ──────────────────────────────────────────────────
    def add(self, entry: Dict) -> str:
        eid = secrets.token_hex(8)
        entry["id"]        = eid
        entry["created"]   = datetime.now().isoformat()
        entry["modified"]  = datetime.now().isoformat()
        entry.setdefault("favourite", False)
        entry.setdefault("history",   [])
        self._entries.append(entry)
        self._save()
        log.info("Entry added: %s", entry.get("title"))
        return eid

    def update(self, eid: str, entry: Dict):
        for i, e in enumerate(self._entries):
            if e["id"] == eid:
                # keep password history (last 10)
                old_pw = e.get("password", "")
                new_pw = entry.get("password", "")
                history = list(e.get("history", []))
                if old_pw and old_pw != new_pw:
                    history.insert(0, {"password": old_pw,
                                       "date": e.get("modified", "")})
                    history = history[:10]
                entry["id"]       = eid
                entry["created"]  = e.get("created", datetime.now().isoformat())
                entry["modified"] = datetime.now().isoformat()
                entry["history"]  = history
                entry.setdefault("favourite", e.get("favourite", False))
                self._entries[i]  = entry
                self._save()
                log.info("Entry updated: %s", entry.get("title"))
                return

    def delete(self, eid: str):
        title = next((e.get("title","?") for e in self._entries if e["id"]==eid), "?")
        self._entries = [e for e in self._entries if e["id"] != eid]
        self._save()
        log.info("Entry deleted: %s", title)

    def get(self, eid: str) -> Optional[Dict]:
        for e in self._entries:
            if e["id"] == eid:
                return dict(e)
        return None

    def toggle_favourite(self, eid: str):
        for e in self._entries:
            if e["id"] == eid:
                e["favourite"] = not e.get("favourite", False)
                self._save()
                return

    def search(self, query: str) -> List[Dict]:
        q = query.lower()
        return [e for e in self._entries if
                q in e.get("title",    "").lower() or
                q in e.get("username", "").lower() or
                q in e.get("url",      "").lower() or
                q in e.get("tags",     "").lower() or
                q in e.get("category", "").lower() or
                q in e.get("email",    "").lower() or
                q in e.get("notes",    "").lower()]

    # ── Audit ─────────────────────────────────────────────────
    def audit(self) -> Dict:
        pws      = [e.get("password","") for e in self._entries if e.get("password")]
        pw_count: Dict[str, int] = {}
        for pw in pws:
            pw_count[pw] = pw_count.get(pw, 0) + 1

        weak   = [e for e in self._entries if PwUtil.is_weak(e.get("password","")) and e.get("password")]
        reused = [e for e in self._entries if pw_count.get(e.get("password",""), 0) > 1]
        old    = [e for e in self._entries if PwUtil.is_old(e.get("modified",""), 90)]
        no_pw  = [e for e in self._entries if not e.get("password","")]
        no_2fa = [e for e in self._entries
                  if e.get("category") in ("Login","Email","Banking","Social","Work")
                  and not e.get("totp","")]

        return {"weak": weak, "reused": reused, "old": old,
                "no_pw": no_pw, "no_2fa": no_2fa,
                "total": len(self._entries)}

    # ── Import / Export ───────────────────────────────────────
    def export_encrypted(self, path: str, password: str):
        kdf_id = VaultCrypto.KDF_ARGON2 if HAVE_ARGON2 else VaultCrypto.KDF_PBKDF2
        salt   = os.urandom(32)
        key    = VaultCrypto.derive_key(password, salt, kdf_id)
        data   = json.dumps(self._entries, indent=2, ensure_ascii=False).encode()
        blob   = VaultCrypto.encrypt(data, key)
        payload = {
            "version": "2.0",
            "kdf":     "argon2id" if kdf_id == VaultCrypto.KDF_ARGON2 else "pbkdf2",
            "salt":    salt.hex(),
            "data":    base64.b64encode(blob).decode(),
            "exported": datetime.now().isoformat(),
        }
        Path(path).write_text(json.dumps(payload, indent=2))
        log.info("Vault exported to %s", path)

    def import_encrypted(self, path: str, password: str) -> int:
        payload = json.loads(Path(path).read_text())
        salt    = bytes.fromhex(payload["salt"])
        kdf_s   = payload.get("kdf", "pbkdf2")
        kdf_id  = VaultCrypto.KDF_ARGON2 if kdf_s == "argon2id" else VaultCrypto.KDF_PBKDF2
        key     = VaultCrypto.derive_key(password, salt, kdf_id)
        blob    = base64.b64decode(payload["data"])
        data    = VaultCrypto.decrypt(blob, key)
        new_entries = json.loads(data.decode())
        existing    = {e["id"] for e in self._entries}
        added       = 0
        for e in new_entries:
            if e["id"] not in existing:
                self._entries.append(e)
                added += 1
        if added:
            self._save()
        log.info("Imported %d entries from %s", added, path)
        return added

    def export_csv(self, path: str):
        """Plain-text CSV — warn user before calling."""
        import csv
        fields = ["title","url","username","email","password","category","tags","notes","created","modified"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(self._entries)
        log.warning("Plain-text CSV export to %s", path)

    # Header synonyms for importing CSV exports from other managers / browsers.
    _CSV_FIELD_MAP = {
        "title":    ("title", "name", "account", "account name", "entry", "item"),
        "username": ("username", "login name", "login_username", "user", "login", "user name"),
        "password": ("password", "login_password", "pass", "pwd"),
        "url":      ("url", "urls", "web site", "website", "login_uri", "login uri", "uri", "site"),
        "email":    ("email", "e-mail", "mail"),
        "notes":    ("notes", "comments", "extra", "memo", "comment", "note"),
        "totp":     ("totp", "login_totp", "otpauth", "otp", "one-time password", "2fa"),
        "category": ("category", "grouping", "folder", "group", "type", "tags", "collection"),
    }

    @classmethod
    def _csv_header_index(cls, header: List[str]) -> Dict[str, int]:
        norm = [h.strip().lower() for h in header]
        idx: Dict[str, int] = {}
        for field, names in cls._CSV_FIELD_MAP.items():
            for n in names:
                if n in norm:
                    idx[field] = norm.index(n)
                    break
        return idx

    def import_csv(self, path: str):
        """
        Import entries from a CSV exported by a browser or another password
        manager (Chrome, Firefox, Bitwarden, KeePass, LastPass, 1Password, …).
        Returns (imported, skipped). Requires an unlocked vault.
        """
        if not self.unlocked:
            raise RuntimeError("vault is locked")
        import csv
        with open(path, newline="", encoding="utf-8", errors="ignore") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                return 0, 0
            idx = self._csv_header_index(header)
            if "password" not in idx and "username" not in idx and "title" not in idx:
                raise ValueError("unrecognised CSV header — no title/username/password column found")
            imported = skipped = 0

            def cell(row: List[str], field: str) -> str:
                i = idx.get(field)
                return row[i].strip() if i is not None and i < len(row) else ""

            for row in reader:
                if not row or not any(c.strip() for c in row):
                    continue
                title = cell(row, "title") or cell(row, "url") or cell(row, "username")
                password = cell(row, "password")
                username = cell(row, "username")
                if not (title or password or username):
                    skipped += 1
                    continue
                self.add({
                    "title":    title or "Imported",
                    "username": username,
                    "password": password,
                    "url":      cell(row, "url"),
                    "email":    cell(row, "email"),
                    "notes":    cell(row, "notes"),
                    "totp":     cell(row, "totp"),
                    "category": cell(row, "category") or "Login",
                })
                imported += 1
        log.info("Imported %d entries from CSV %s (%d skipped)", imported, path, skipped)
        return imported, skipped
