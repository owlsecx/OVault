

from .deps import HAVE_ARGON2, Optional, time, tk, ttk
from .constants import log
from .password_utils import PwUtil
from .store import VaultStore
from .ui import ASCII_OWL, BG, BORDER, CY, DM, FONT_BOLD, FONT_LABEL, FONT_SMALL, GR, MG, RD, SB, TOOL_NAME, VERSION, WH, YL

# ═══════════════════════════════════════════════════════════════
#  LOCK SCREEN
# ═══════════════════════════════════════════════════════════════

class LockScreen(tk.Frame):
    def __init__(self, parent, vault: VaultStore, on_unlock):
        super().__init__(parent, bg=BG)
        self._vault     = vault
        self._on_unlock = on_unlock
        self._attempts  = 0
        self._locked_until: Optional[float] = None
        self._build()

    def _build(self):
        c = tk.Frame(self, bg=BG)
        c.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(c, text=ASCII_OWL,
                 font=("Consolas", 14), fg=CY, bg=BG,
                 justify="center").pack(pady=10)
        tk.Label(c, text=TOOL_NAME,
                 font=("Consolas", 32, "bold"), fg=CY, bg=BG).pack()
        tk.Label(c, text="Secure Password Manager",
                 font=("Consolas", 13), fg=MG, bg=BG).pack(pady=4)
        kdf_txt = "Argon2id" if HAVE_ARGON2 else "PBKDF2-SHA256"
        tk.Label(c, text=f"AES-256-GCM  ·  {kdf_txt}  ·  {VERSION}",
                 font=FONT_SMALL, fg=BORDER, bg=BG).pack()

        tk.Frame(c, bg=BORDER, height=1, width=360).pack(pady=18)

        exists = self._vault.exists()
        lbl    = "Unlock Vault" if exists else "Create New Vault"
        tk.Label(c, text=lbl, font=FONT_BOLD, fg=YL, bg=BG).pack(pady=(0,8))

        pw_row = tk.Frame(c, bg=BG); pw_row.pack()
        self._v_pw = tk.StringVar()
        self._pw_entry = tk.Entry(
            pw_row, textvariable=self._v_pw,
            font=("Consolas", 14), fg=WH, bg=SB,
            insertbackground=CY, relief="flat", show="●",
            highlightthickness=2,
            highlightbackground=BORDER, highlightcolor=CY,
            width=26)
        self._pw_entry.pack(side="left", padx=(0,4), ipady=6)
        self._show = False
        tk.Button(pw_row, text="👁", font=FONT_LABEL,
                  fg=DM, bg=SB, relief="flat",
                  command=self._toggle_show).pack(side="left")

        if not exists:
            tk.Label(c, text="Confirm password:",
                     font=FONT_SMALL, fg=DM, bg=BG).pack(pady=(10,4))
            self._v_pw2 = tk.StringVar()
            self._pw2_entry = tk.Entry(
                c, textvariable=self._v_pw2,
                font=("Consolas", 14), fg=WH, bg=SB,
                insertbackground=CY, relief="flat", show="●",
                highlightthickness=2,
                highlightbackground=BORDER, highlightcolor=CY,
                width=26)
            self._pw2_entry.pack(ipady=6)
        else:
            self._v_pw2    = None
            self._pw2_entry = None

        if not exists:
            self._v_pw.trace_add("write", self._on_pw_change)
            self._str_bar = ttk.Progressbar(
                c, orient="horizontal", mode="determinate",
                maximum=100, style="S.Horizontal.TProgressbar", length=360)
            self._str_bar.pack(pady=(6,0))
            self._str_lbl = tk.Label(c, text="", font=FONT_SMALL, fg=DM, bg=BG)
            self._str_lbl.pack()
            self._ent_lbl = tk.Label(c, text="", font=FONT_SMALL, fg=DM, bg=BG)
            self._ent_lbl.pack()

        self._err_lbl = tk.Label(c, text="", font=FONT_SMALL, fg=RD, bg=BG)
        self._err_lbl.pack(pady=4)

        self._action_btn = tk.Button(
            c, text=f"🔓  {lbl}",
            font=FONT_BOLD, fg=GR, bg=BG,
            activeforeground=BG, activebackground=GR,
            relief="flat", cursor="hand2",
            bd=0, highlightthickness=1,
            highlightbackground=GR, highlightcolor=GR,
            padx=20, pady=8,
            command=self._on_action)
        self._action_btn.bind("<Enter>", lambda e: self._action_btn.config(bg=GR, fg=BG))
        self._action_btn.bind("<Leave>", lambda e: self._action_btn.config(bg=BG, fg=GR))
        self._action_btn.pack(pady=12)

        self._pw_entry.bind("<Return>", lambda e: self._on_action())
        self._pw_entry.focus_set()

        # Setup styles
        style = ttk.Style(); style.theme_use("clam")
        for s, col in [("S.Horizontal.TProgressbar",  GR),
                       ("SW.Horizontal.TProgressbar", RD),
                       ("SF.Horizontal.TProgressbar", YL),
                       ("SC.Horizontal.TProgressbar", CY)]:
            style.configure(s, troughcolor=SB, background=col,
                             bordercolor=BORDER, lightcolor=col, darkcolor=col)

    def _toggle_show(self):
        self._show = not self._show
        show_char = "" if self._show else "●"
        self._pw_entry.config(show=show_char)
        if self._pw2_entry:
            self._pw2_entry.config(show=show_char)

    def _on_pw_change(self, *_):
        if not hasattr(self, "_str_bar"):
            return
        pw = self._v_pw.get()
        score, label, col = PwUtil.strength(pw)
        bits = PwUtil.entropy_bits(pw)
        style_map = {CY: "SC.Horizontal.TProgressbar",
                     GR: "S.Horizontal.TProgressbar",
                     YL: "SF.Horizontal.TProgressbar"}
        self._str_bar.configure(style=style_map.get(col, "SW.Horizontal.TProgressbar"))
        self._str_bar["value"] = score
        self._str_lbl.config(text=f"{label}  ({score}/100)", fg=col)
        self._ent_lbl.config(text=f"~{bits} bits entropy", fg=DM)

    def _on_action(self):
        if self._locked_until and time.time() < self._locked_until:
            remaining = int(self._locked_until - time.time())
            self._err_lbl.config(
                text=f"Too many attempts. Wait {remaining}s.")
            return
        pw = self._v_pw.get()
        if not pw:
            self._err_lbl.config(text="Password required."); return

        if self._vault.exists():
            if self._vault.open(pw):
                self._attempts = 0
                self._on_unlock()
            else:
                self._attempts += 1
                if self._attempts >= 5:
                    self._locked_until = time.time() + 30
                    self._err_lbl.config(
                        text="5 failed attempts — locked for 30s.")
                    log.warning("5 failed unlock attempts — brute-force lockout")
                else:
                    self._err_lbl.config(
                        text=f"Wrong password.  ({5-self._attempts} attempts left)")
        else:
            if self._v_pw2 and self._v_pw2.get() != pw:
                self._err_lbl.config(text="Passwords do not match."); return
            score, _, _ = PwUtil.strength(pw)
            if score < 50:
                self._err_lbl.config(
                    text="Master password too weak (score < 50)."); return
            if self._vault.create(pw):
                self._on_unlock()
            else:
                self._err_lbl.config(text="Failed to create vault.")
