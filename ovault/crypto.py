

from .deps import Cipher, HAVE_ARGON2, PBKDF2HMAC, Tuple, Type, algorithms, default_backend, hash_secret_raw, hashes, modes, os
from .ui import ARGON2_LEN, ARGON2_MEM, ARGON2_PAR, ARGON2_TIME, PBKDF2_ITER

# ═══════════════════════════════════════════════════════════════
#  CRYPTO ENGINE
# ═══════════════════════════════════════════════════════════════

class VaultCrypto:
    """AES-256-GCM encryption with Argon2id / PBKDF2 KDF."""

    KDF_ARGON2 = b"\x01"
    KDF_PBKDF2 = b"\x02"
    FILE_MAGIC  = b"OVLT"
    FILE_VER    = b"\x02"

    @staticmethod
    def derive_key(password: str, salt: bytes, kdf_id: bytes = None) -> bytes:
        if kdf_id is None:
            kdf_id = VaultCrypto.KDF_ARGON2 if HAVE_ARGON2 else VaultCrypto.KDF_PBKDF2
        if kdf_id == VaultCrypto.KDF_ARGON2 and HAVE_ARGON2:
            return hash_secret_raw(
                password.encode(), salt,
                time_cost=ARGON2_TIME, memory_cost=ARGON2_MEM,
                parallelism=ARGON2_PAR, hash_len=ARGON2_LEN,
                type=Type.ID,
            )
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32, salt=salt,
            iterations=PBKDF2_ITER,
        )
        return kdf.derive(password.encode())

    @staticmethod
    def encrypt(plaintext: bytes, key: bytes) -> bytes:
        nonce  = os.urandom(12)
        cipher = Cipher(algorithms.AES(key), modes.GCM(nonce),
                        backend=default_backend())
        enc = cipher.encryptor()
        ct  = enc.update(plaintext) + enc.finalize()
        return nonce + ct + enc.tag   # 12 + len(ct) + 16

    @staticmethod
    def decrypt(blob: bytes, key: bytes) -> bytes:
        nonce = blob[:12]
        tag   = blob[-16:]
        ct    = blob[12:-16]
        cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag),
                        backend=default_backend())
        dec = cipher.decryptor()
        return dec.update(ct) + dec.finalize()

    @staticmethod
    def pack_vault(salt: bytes, kdf_id: bytes, cipherblob: bytes) -> bytes:
        # MAGIC(4) + VER(1) + KDF(1) + SALT(32) + DATA
        return (VaultCrypto.FILE_MAGIC + VaultCrypto.FILE_VER
                + kdf_id + salt + cipherblob)

    @staticmethod
    def unpack_vault(raw: bytes) -> Tuple[bytes, bytes, bytes]:
        """Returns (salt, kdf_id, cipherblob)."""
        if raw[:4] == VaultCrypto.FILE_MAGIC:
            # New format
            kdf_id     = raw[5:6]
            salt       = raw[6:38]
            cipherblob = raw[38:]
        else:
            # Legacy v1 format (no header)
            kdf_id     = VaultCrypto.KDF_PBKDF2
            salt       = raw[:32]
            cipherblob = raw[32:]
        return salt, kdf_id, cipherblob
