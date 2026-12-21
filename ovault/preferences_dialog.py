

from .deps import Dict, Optional, tk, ttk
from .ui import BG, BORDER, CLIP_CLEAR_S, DM, FONT_BOLD, FONT_MONO, FONT_SMALL, FONT_TITLE, GR, IDLE_LOCK_S, MAX_BACKUPS, YL

# ═══════════════════════════════════════════════════════════════
#  PREFERENCES DIALOG
# ═══════════════════════════════════════════════════════════════

class PreferencesDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Preferences")
        self.configure(bg=BG)
        self.transient(master)
        self.grab_set()
        self.result: Optional[Dict] = None

        w, h = 400, 320
        x = master.winfo_x() + master.winfo_width()  // 2 - w // 2
        y = master.winfo_y() + master.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self._build()
        self.bind("<Escape>", lambda e: self.destroy())

    def _build(self):
        tk.Label(self, text="+-- PREFERENCES",
                 font=FONT_TITLE, fg=YL, bg=BG, padx=14).pack(anchor="w", pady=12)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)

        f = tk.Frame(self, bg=BG); f.pack(fill="x", padx=20, pady=14)
        f.columnconfigure(1, weight=1)

        tk.Label(f, text="Auto-lock (seconds):", font=FONT_SMALL,
                 fg=DM, bg=BG, width=22, anchor="w").grid(
            row=0, column=0, pady=6, sticky="w")
        self._v_idle = tk.IntVar(value=IDLE_LOCK_S)
        ttk.Spinbox(f, from_=30, to=3600, textvariable=self._v_idle,
                    font=FONT_MONO, width=8).grid(row=0, column=1, pady=6, sticky="w")

        tk.Label(f, text="Clipboard clear (seconds):", font=FONT_SMALL,
                 fg=DM, bg=BG, width=22, anchor="w").grid(
            row=1, column=0, pady=6, sticky="w")
        self._v_clip = tk.IntVar(value=CLIP_CLEAR_S)
        ttk.Spinbox(f, from_=5, to=300, textvariable=self._v_clip,
                    font=FONT_MONO, width=8).grid(row=1, column=1, pady=6, sticky="w")

        tk.Label(f, text="Max backups:", font=FONT_SMALL,
                 fg=DM, bg=BG, width=22, anchor="w").grid(
            row=2, column=0, pady=6, sticky="w")
        self._v_bak = tk.IntVar(value=MAX_BACKUPS)
        ttk.Spinbox(f, from_=1, to=20, textvariable=self._v_bak,
                    font=FONT_MONO, width=8).grid(row=2, column=1, pady=6, sticky="w")

        tk.Label(f, text="Audit: old after (days):", font=FONT_SMALL,
                 fg=DM, bg=BG, width=22, anchor="w").grid(
            row=3, column=0, pady=6, sticky="w")
        self._v_old = tk.IntVar(value=90)
        ttk.Spinbox(f, from_=30, to=365, textvariable=self._v_old,
                    font=FONT_MONO, width=8).grid(row=3, column=1, pady=6, sticky="w")

        bf = tk.Frame(self, bg=BG); bf.pack(pady=10)
        for txt, col, cmd in [("💾  Apply", GR, self._apply),
                               ("✖  Cancel", DM, self.destroy)]:
            btn = tk.Button(bf, text=txt, font=FONT_BOLD, fg=col, bg=BG,
                            activeforeground=BG, activebackground=col,
                            relief="flat", padx=14, pady=6, command=cmd)
            btn.bind("<Enter>", lambda e, b=btn, c=col: b.config(bg=c, fg=BG))
            btn.bind("<Leave>", lambda e, b=btn, c=col: b.config(bg=BG, fg=c))
            btn.pack(side="left", padx=8)

    def _apply(self):
        self.result = {
            "idle_lock_s":  self._v_idle.get(),
            "clip_clear_s": self._v_clip.get(),
            "max_backups":  self._v_bak.get(),
            "old_days":     self._v_old.get(),
        }
        self.destroy()
