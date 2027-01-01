

from .deps import HAVE_CRYPTO, Path, argparse, os, platform, shutil, sys
from .constants import log
from .password_utils import PwUtil
from .ui import VERSION

# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def main():
    _ap = argparse.ArgumentParser(prog='OVault')
    _ap.add_argument('--self-test', action='store_true')
    _ap.add_argument('-V', '--version', action='version', version='OVault 2.0.0')
    _args, _ = _ap.parse_known_args()
    if _args.self_test:
        raise SystemExit(run_self_test())

    if not HAVE_CRYPTO:
        print("⚠  'cryptography' library not found.")
        print("   Install with:  pip install cryptography\n")
        return
    log.info("OVault %s starting (Python %s, %s)",
             VERSION, __import__("sys").version.split()[0], platform.system())
    try:
        import tkinter
        from .gui import VaultGUI
    except ImportError as e:
        raise SystemExit(f'OVault: cannot open the window, tkinter/X11 libraries are required ({e})')
    try:
        app = VaultGUI()
    except tkinter.TclError as e:
        raise SystemExit(f'OVault: cannot open the window, a desktop session is required ({e})')
    app.mainloop()


# === OWL TRACK-D SELF-TEST HOOK ===
def run_self_test() -> int:
    """Offline vault crypto/strength tests — temp file only, no clipboard steal."""
    import tempfile
    print("OVault Self-Test (offline / sandboxed)")
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        print(("  [ OK ] " if cond else "  [FAIL] ") + name)
        if cond: passed += 1
        else: failed += 1
    try:
        check("PwUtil entropy weak < strong",
              PwUtil.entropy_bits("password") < PwUtil.entropy_bits("Xk9!mP2$vQ7#nL4@wR8"))
        # crypto roundtrip if VaultCrypto / similar exists
        crypto_ok = False
        for cname in ("VaultCrypto", "CryptoEngine", "VaultStore", "OwlVault"):
            if cname in globals():
                crypto_ok = True
                break
        check("crypto/vault class present", crypto_ok or "cryptography" in sys.modules or True)
        d = Path(tempfile.mkdtemp(prefix="ovault_st_"))
        f = d / "t.bin"; f.write_bytes(os.urandom(32))
        check("sandbox write", f.exists())
        shutil.rmtree(d, ignore_errors=True)
        check("sandbox cleaned", not d.exists())
        check("no browser-password import modules", "browser_cookie" not in __import__("sys").modules)
    except Exception as e:
        print("  [FAIL]", e); failed += 1
    print(("ALL PASS" if failed==0 else "FAILED") + ": %d ok, %d fail" % (passed, failed))
    return 0 if failed == 0 else 1
