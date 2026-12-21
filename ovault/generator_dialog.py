

from .deps import Optional, tk, ttk
from .password_utils import PwUtil
from .ui import BG, BORDER, CY, DM, FONT_BOLD, FONT_LABEL, FONT_MONO, FONT_SMALL, FONT_TITLE, GR, RD, SB, WH, YL

# ═══════════════════════════════════════════════════════════════
#  GENERATOR DIALOG
# ═══════════════════════════════════════════════════════════════

class GeneratorDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Password Generator")
        self.configure(bg=BG)
        self.transient(master)
        self.grab_set()
        self.result: Optional[str] = None

        master.update_idletasks()
        w, h = 500, 480
        x = master.winfo_x() + master.winfo_width()  // 2 - w // 2
        y = master.winfo_y() + master.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.resizable(False, False)
        self._build()
        self.bind("<Escape>", lambda e: self.destroy())

    def _build(self):
        style = ttk.Style(); style.theme_use("clam")
        for s, col in [("G.Horizontal.TProgressbar", RD),
                       ("H.Horizontal.TProgressbar", YL),
                       ("I.Horizontal.TProgressbar", GR),
                       ("J.Horizontal.TProgressbar", CY)]:
            style.configure(s, troughcolor=SB, background=col,
                             bordercolor=BORDER, lightcolor=col, darkcolor=col)

        tk.Label(self, text="+-- PASSWORD GENERATOR",
                 font=FONT_TITLE, fg=YL, bg=BG, padx=14).pack(anchor="w", pady=12)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)

        # Mode tabs
        mode_f = tk.Frame(self, bg=BG); mode_f.pack(fill="x", padx=14, pady=6)
        self._v_mode = tk.StringVar(value="random")
        for val, txt in [("random","Random"), ("passphrase","Passphrase")]:
            rb = tk.Radiobutton(mode_f, text=txt, variable=self._v_mode, value=val,
                                font=FONT_SMALL, fg=WH, bg=BG,
                                activeforeground=CY, activebackground=BG,
                                selectcolor=SB, command=self._on_mode_change)
            rb.pack(side="left", padx=10)

        self._rand_frame = tk.Frame(self, bg=BG)
        self._rand_frame.pack(fill="x", padx=18, pady=4)
        self._pp_frame   = tk.Frame(self, bg=BG)

        # ── Random options ────────────────────────────────────
        f = self._rand_frame
        f.columnconfigure(1, weight=1)
        tk.Label(f, text="Length:", font=FONT_LABEL, fg=DM, bg=BG,
                 width=15, anchor="w").grid(row=0, column=0, pady=4)
        self._v_len = tk.IntVar(value=20)
        tk.Frame(f, bg=BG).grid(row=0, column=1, sticky="ew")
        len_row = tk.Frame(f, bg=BG); len_row.grid(row=0, column=1, sticky="w")
        ttk.Spinbox(len_row, from_=8, to=128, textvariable=self._v_len,
                    font=FONT_MONO, width=5,
                    command=self._regen).pack(side="left")
        self._len_slider = ttk.Scale(len_row, from_=8, to=128,
                                     variable=self._v_len,
                                     orient="horizontal", length=200,
                                     command=lambda _: self._regen())
        self._len_slider.pack(side="left", padx=8)

        self._v_upper   = tk.BooleanVar(value=True)
        self._v_lower   = tk.BooleanVar(value=True)
        self._v_digits  = tk.BooleanVar(value=True)
        self._v_symbols = tk.BooleanVar(value=True)
        for row, (label, var) in enumerate([
            ("Uppercase  A-Z", self._v_upper),
            ("Lowercase  a-z", self._v_lower),
            ("Digits     0-9", self._v_digits),
            ("Symbols !@#…",   self._v_symbols),
        ], start=1):
            tk.Checkbutton(f, text=label, variable=var,
                           font=FONT_LABEL, fg=WH, bg=BG,
                           activeforeground=CY, activebackground=BG,
                           selectcolor=SB, command=self._regen).grid(
                row=row, column=0, columnspan=2, pady=2, sticky="w")

        tk.Label(f, text="Exclude chars:", font=FONT_SMALL, fg=DM, bg=BG,
                 anchor="w").grid(row=6, column=0, pady=4, sticky="w")
        self._v_excl = tk.StringVar(value="0Ol1I")
        self._v_excl.trace_add("write", lambda *_: self._regen())
        tk.Entry(f, textvariable=self._v_excl,
                 font=FONT_MONO, fg=WH, bg=SB,
                 insertbackground=CY, relief="flat",
                 highlightthickness=1,
                 highlightbackground=BORDER, highlightcolor=CY,
                 width=22).grid(row=6, column=1, pady=4, sticky="w")

        # ── Passphrase options ────────────────────────────────
        pp = self._pp_frame
        pp.columnconfigure(1, weight=1)
        tk.Label(pp, text="Words:", font=FONT_LABEL, fg=DM, bg=BG,
                 width=15, anchor="w").grid(row=0, column=0, pady=4)
        self._v_words = tk.IntVar(value=5)
        ttk.Spinbox(pp, from_=3, to=10, textvariable=self._v_words,
                    font=FONT_MONO, width=5,
                    command=self._regen).grid(row=0, column=1, pady=4, sticky="w")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14, pady=4)

        # Result area
        res_f = tk.Frame(self, bg=BG); res_f.pack(fill="x", padx=18, pady=4)
        tk.Label(res_f, text="Generated:", font=FONT_SMALL, fg=DM, bg=BG).pack(anchor="w")
        pw_row = tk.Frame(res_f, bg=BG); pw_row.pack(fill="x")
        self._v_result = tk.StringVar()
        tk.Entry(pw_row, textvariable=self._v_result,
                 font=("Consolas", 12), fg=CY, bg=SB,
                 insertbackground=CY, relief="flat",
                 highlightthickness=1,
                 highlightbackground=BORDER, highlightcolor=CY,
                 width=30).pack(side="left", fill="x", expand=True, ipady=5)
        tk.Button(pw_row, text="⟳", font=FONT_BOLD,
                  fg=GR, bg=SB, relief="flat",
                  command=self._regen).pack(side="left", padx=4)

        self._str_bar = ttk.Progressbar(
            res_f, orient="horizontal", mode="determinate",
            maximum=100, style="I.Horizontal.TProgressbar")
        self._str_bar.pack(fill="x", pady=(4,0))
        sf = tk.Frame(res_f, bg=BG); sf.pack(fill="x")
        self._str_lbl = tk.Label(sf, text="", font=FONT_SMALL, fg=DM, bg=BG)
        self._str_lbl.pack(side="left")
        self._ent_lbl = tk.Label(sf, text="", font=FONT_SMALL, fg=BORDER, bg=BG)
        self._ent_lbl.pack(side="right")

        bf = tk.Frame(self, bg=BG); bf.pack(pady=10)
        for txt, col, cmd in [
            ("📋  Copy & Use",  GR,  self._use),
            ("📋  Copy Only",   CY,  self._copy_only),
            ("✖  Close",        DM,  self.destroy),
        ]:
            btn = tk.Button(bf, text=txt, font=FONT_BOLD,
                            fg=col, bg=BG,
                            activeforeground=BG, activebackground=col,
                            relief="flat", padx=10, pady=6, command=cmd)
            btn.bind("<Enter>", lambda e, b=btn, c=col: b.config(bg=c, fg=BG))
            btn.bind("<Leave>", lambda e, b=btn, c=col: b.config(bg=BG, fg=c))
            btn.pack(side="left", padx=6)

        self._regen()

    def _on_mode_change(self):
        if self._v_mode.get() == "random":
            self._pp_frame.pack_forget()
            self._rand_frame.pack(fill="x", padx=18, pady=4)
        else:
            self._rand_frame.pack_forget()
            self._pp_frame.pack(fill="x", padx=18, pady=4)
        self._regen()

    def _regen(self, *_):
        if self._v_mode.get() == "passphrase":
            pw = PwUtil.generate(passphrase=True, words=self._v_words.get())
        else:
            pw = PwUtil.generate(
                length=self._v_len.get(),
                upper=self._v_upper.get(),
                lower=self._v_lower.get(),
                digits=self._v_digits.get(),
                symbols=self._v_symbols.get(),
                exclude=self._v_excl.get())
        self._v_result.set(pw)
        score, label, col = PwUtil.strength(pw)
        bits = PwUtil.entropy_bits(pw)
        style_map = {CY: "J.Horizontal.TProgressbar",
                     GR: "I.Horizontal.TProgressbar",
                     YL: "H.Horizontal.TProgressbar"}
        self._str_bar.configure(style=style_map.get(col, "G.Horizontal.TProgressbar"))
        self._str_bar["value"] = score
        self._str_lbl.config(text=f"{label}  ({score}/100)", fg=col)
        self._ent_lbl.config(text=f"~{bits} bits")

    def _use(self):
        self.result = self._v_result.get()
        self.destroy()

    def _copy_only(self):
        self.clipboard_clear()
        self.clipboard_append(self._v_result.get())
