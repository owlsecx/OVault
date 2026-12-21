

from .deps import messagebox, tk, ttk
from .crypto import VaultCrypto
from .password_utils import PwUtil
from .store import VaultStore
from .ui import BG, BORDER, CY, DM, FONT_BOLD, FONT_MONO, FONT_SMALL, FONT_TITLE, GR, RD, SB, VAULT_FILE, WH, YL

# ═══════════════════════════════════════════════════════════════
#  CHANGE MASTER PASSWORD DIALOG
# ═══════════════════════════════════════════════════════════════

class ChangeMasterDialog(tk.Toplevel):
    def __init__(self, master, vault: VaultStore):
        super().__init__(master)
        self.title("Change Master Password")
        self.configure(bg=BG)
        self.transient(master)
        self.grab_set()
        self._vault = vault
        self.success = False

        w, h = 420, 340
        x = master.winfo_x() + master.winfo_width()  // 2 - w // 2
        y = master.winfo_y() + master.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self._build()
        self.bind("<Escape>", lambda e: self.destroy())

    def _build(self):
        tk.Label(self, text="+-- CHANGE MASTER PASSWORD",
                 font=FONT_TITLE, fg=YL, bg=BG, padx=14).pack(anchor="w", pady=12)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)

        f = tk.Frame(self, bg=BG); f.pack(fill="x", padx=20, pady=14)
        f.columnconfigure(1, weight=1)

        for row, (lbl, attr) in enumerate([
            ("Current",    "_v_cur"),
            ("New",        "_v_new"),
            ("Confirm",    "_v_cnf"),
        ]):
            tk.Label(f, text=f"{lbl} password:", font=FONT_SMALL,
                     fg=DM, bg=BG, width=17, anchor="w").grid(
                row=row, column=0, pady=6, sticky="w")
            v = tk.StringVar()
            setattr(self, attr, v)
            e = tk.Entry(f, textvariable=v,
                         font=FONT_MONO, fg=WH, bg=SB,
                         insertbackground=CY, relief="flat", show="●",
                         highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=CY)
            e.grid(row=row, column=1, pady=6, sticky="ew")

        self._v_new.trace_add("write", self._on_pw_change)
        self._str_bar = ttk.Progressbar(
            f, orient="horizontal", mode="determinate",
            maximum=100, style="PS.Horizontal.TProgressbar")
        self._str_bar.grid(row=3, column=1, sticky="ew", pady=(0,2))
        self._str_lbl = tk.Label(f, text="", font=FONT_SMALL, fg=DM, bg=BG)
        self._str_lbl.grid(row=4, column=1, sticky="w")

        self._err_lbl = tk.Label(self, text="", font=FONT_SMALL, fg=RD, bg=BG)
        self._err_lbl.pack()

        bf = tk.Frame(self, bg=BG); bf.pack(pady=10)
        for txt, col, cmd in [("💾  Change", GR, self._do_change),
                               ("✖  Cancel", DM, self.destroy)]:
            btn = tk.Button(bf, text=txt, font=FONT_BOLD, fg=col, bg=BG,
                            activeforeground=BG, activebackground=col,
                            relief="flat", padx=14, pady=6, command=cmd)
            btn.bind("<Enter>", lambda e, b=btn, c=col: b.config(bg=c, fg=BG))
            btn.bind("<Leave>", lambda e, b=btn, c=col: b.config(bg=BG, fg=c))
            btn.pack(side="left", padx=8)

    def _on_pw_change(self, *_):
        pw = self._v_new.get()
        score, label, col = PwUtil.strength(pw)
        self._str_bar["value"] = score
        self._str_lbl.config(text=f"{label}  ({score}/100)", fg=col)

    def _do_change(self):
        cur = self._v_cur.get()
        new = self._v_new.get()
        cnf = self._v_cnf.get()
        # Verify current
        salt, kdf_id, blob = VaultCrypto.unpack_vault(VAULT_FILE.read_bytes())
        try:
            key  = VaultCrypto.derive_key(cur, salt, kdf_id)
            VaultCrypto.decrypt(blob, key)
        except Exception:
            self._err_lbl.config(text="Current password is wrong."); return
        if new != cnf:
            self._err_lbl.config(text="New passwords do not match."); return
        score, _, _ = PwUtil.strength(new)
        if score < 50:
            self._err_lbl.config(text="New password too weak (score < 50)."); return
        if self._vault.change_master(new):
            self.success = True
            messagebox.showinfo("OVault", "Master password changed successfully.")
            self.destroy()
        else:
            self._err_lbl.config(text="Failed to change password.")
