

from .deps import Dict, Optional, messagebox, scrolledtext, simpledialog, tk, ttk
from .generator_dialog import GeneratorDialog
from .password_utils import PwUtil
from .ui import BG, BORDER, CATEGORIES, CY, DM, FONT_BOLD, FONT_MONO, FONT_MONO_S, FONT_SMALL, FONT_TITLE, GR, RD, SB, SB2, WH, YL

# ═══════════════════════════════════════════════════════════════
#  ENTRY FORM DIALOG
# ═══════════════════════════════════════════════════════════════

class EntryDialog(tk.Toplevel):
    def __init__(self, master, entry: Optional[Dict] = None):
        super().__init__(master)
        self.title("Edit Entry" if entry else "New Entry")
        self.configure(bg=BG)
        self.transient(master)
        self.grab_set()
        self.result: Optional[Dict] = None
        self._show_pw = False

        master.update_idletasks()
        w, h = 580, 660
        x = master.winfo_x() + master.winfo_width()  // 2 - w // 2
        y = master.winfo_y() + master.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.resizable(True, True)
        self._build(entry or {})
        self.bind("<Escape>", lambda e: self.destroy())

    def _ent(self, parent, var, show="", width=None):
        kw = dict(textvariable=var, font=FONT_MONO, fg=WH, bg=SB,
                  insertbackground=CY, relief="flat", show=show,
                  highlightthickness=1,
                  highlightbackground=BORDER, highlightcolor=CY)
        if width:
            kw["width"] = width
        return tk.Entry(parent, **kw)

    def _build(self, e: Dict):
        style = ttk.Style(); style.theme_use("clam")
        for s, col in [("PW.Horizontal.TProgressbar", RD),
                       ("PF.Horizontal.TProgressbar", YL),
                       ("PS.Horizontal.TProgressbar", GR),
                       ("PV.Horizontal.TProgressbar", CY)]:
            style.configure(s, troughcolor=SB, background=col,
                             bordercolor=BORDER, lightcolor=col, darkcolor=col)
        style.configure("OWL.TCombobox",
                         fieldbackground=SB, background=BG,
                         foreground=WH, selectbackground=BORDER,
                         selectforeground=CY, arrowcolor=CY)

        header = tk.Frame(self, bg=SB, height=36)
        header.pack(fill="x"); header.pack_propagate(False)
        tk.Label(header,
                 text="+-- EDIT ENTRY" if e.get("id") else "+-- NEW ENTRY",
                 font=FONT_TITLE, fg=YL, bg=SB, padx=14).pack(side="left", pady=6)

        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0,0), window=inner, anchor="nw")

        def _on_config(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win_id, width=canvas.winfo_width())
        inner.bind("<Configure>", _on_config)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width))
        inner.bind_all("<MouseWheel>",
                       lambda ev: canvas.yview_scroll(-1*(ev.delta//120), "units"))

        form = tk.Frame(inner, bg=BG); form.pack(fill="x", padx=18, pady=8)
        form.columnconfigure(1, weight=1)

        def lbl(row, text):
            tk.Label(form, text=text, font=FONT_SMALL, fg=DM, bg=BG,
                     width=13, anchor="w").grid(row=row, column=0, pady=4, sticky="nw")

        # Basic fields
        fields = [
            (0, "Title *",    "_v_title",   e.get("title",""),    False),
            (1, "URL",        "_v_url",     e.get("url",""),      False),
            (2, "Username",   "_v_user",    e.get("username",""), False),
            (3, "Email",      "_v_email",   e.get("email",""),    False),
        ]
        for row, label, attr, val, _ in fields:
            lbl(row, label)
            v = tk.StringVar(value=val)
            setattr(self, attr, v)
            self._ent(form, v).grid(row=row, column=1, pady=4, sticky="ew")

        # Password row
        lbl(4, "Password")
        pw_row = tk.Frame(form, bg=BG); pw_row.grid(row=4, column=1, sticky="ew")
        self._v_pw = tk.StringVar(value=e.get("password",""))
        self._v_pw.trace_add("write", self._on_pw_change)
        self._pw_entry = self._ent(pw_row, self._v_pw, show="●")
        self._pw_entry.pack(side="left", fill="x", expand=True)
        for icon, col, cmd in [("👁", DM, self._toggle_pw),
                                ("⚡", GR, self._gen_pw)]:
            tk.Button(pw_row, text=icon, font=FONT_SMALL,
                      fg=col, bg=SB, relief="flat",
                      command=cmd).pack(side="left", padx=2)

        # Strength bar
        self._str_bar = ttk.Progressbar(
            form, orient="horizontal", mode="determinate",
            maximum=100, style="PS.Horizontal.TProgressbar")
        self._str_bar.grid(row=5, column=1, sticky="ew", pady=(0,2))
        sf = tk.Frame(form, bg=BG); sf.grid(row=6, column=1, sticky="ew")
        self._str_lbl = tk.Label(sf, text="", font=FONT_SMALL, fg=DM, bg=BG)
        self._str_lbl.pack(side="left")
        self._ent_lbl = tk.Label(sf, text="", font=FONT_SMALL, fg=BORDER, bg=BG)
        self._ent_lbl.pack(side="right")

        # Category
        lbl(7, "Category")
        self._v_cat = tk.StringVar(value=e.get("category","Login"))
        ttk.Combobox(form, textvariable=self._v_cat,
                     values=CATEGORIES, style="OWL.TCombobox",
                     state="readonly", width=20).grid(
            row=7, column=1, pady=4, sticky="w")

        # Tags
        lbl(8, "Tags")
        self._v_tags = tk.StringVar(value=e.get("tags",""))
        self._ent(form, self._v_tags).grid(row=8, column=1, pady=4, sticky="ew")

        # 2FA
        lbl(9, "2FA Secret")
        totp_row = tk.Frame(form, bg=BG); totp_row.grid(row=9, column=1, sticky="ew")
        self._v_totp = tk.StringVar(value=e.get("totp",""))
        self._ent(totp_row, self._v_totp, show="●").pack(side="left", fill="x", expand=True)
        tk.Button(totp_row, text="👁", font=FONT_SMALL,
                  fg=DM, bg=SB, relief="flat",
                  command=lambda: self._v_totp.set(
                      simpledialog.askstring("2FA Secret",
                                             "Paste TOTP secret (base32):",
                                             parent=self) or self._v_totp.get()
                  )).pack(side="left", padx=2)

        # Favourite
        lbl(10, "Favourite")
        self._v_fav = tk.BooleanVar(value=e.get("favourite", False))
        tk.Checkbutton(form, variable=self._v_fav, text="Mark as favourite",
                       font=FONT_SMALL, fg=YL, bg=BG,
                       activeforeground=YL, activebackground=BG,
                       selectcolor=SB).grid(row=10, column=1, sticky="w")

        # Notes
        sep = tk.Frame(inner, bg=BORDER, height=1); sep.pack(fill="x", padx=14, pady=(4,0))
        tk.Label(inner, text="Notes:", font=FONT_SMALL, fg=DM, bg=BG,
                 padx=18).pack(anchor="w")
        self._notes = scrolledtext.ScrolledText(
            inner, font=FONT_MONO_S, bg=SB, fg=WH,
            insertbackground=CY, relief="flat", height=5,
            highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=CY)
        self._notes.pack(fill="x", padx=18, pady=(0,10))
        if e.get("notes"):
            self._notes.insert("end", e["notes"])

        # History preview
        history = e.get("history", [])
        if history:
            tk.Label(inner, text=f"Password history  ({len(history)} entries):",
                     font=FONT_SMALL, fg=DM, bg=BG, padx=18).pack(anchor="w")
            ht = scrolledtext.ScrolledText(
                inner, font=FONT_MONO_S, bg=SB2, fg=DM,
                relief="flat", height=3,
                highlightthickness=1,
                highlightbackground=BORDER, highlightcolor=BORDER,
                state="normal")
            ht.pack(fill="x", padx=18, pady=(0,8))
            for h in history[:5]:
                ht.insert("end", f"  {h.get('date','')[:10]}  ·  "
                                  f"{'●'*min(len(h.get('password','')),20)}\n")
            ht.config(state="disabled")

        # Buttons
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14)
        bf = tk.Frame(self, bg=BG); bf.pack(pady=10)
        for txt, col, cmd in [("💾  Save",   GR, self._save),
                               ("✖  Cancel", DM, self.destroy)]:
            btn = tk.Button(bf, text=txt, font=FONT_BOLD,
                            fg=col, bg=BG,
                            activeforeground=BG, activebackground=col,
                            relief="flat", padx=14, pady=6, command=cmd)
            btn.bind("<Enter>", lambda e, b=btn, c=col: b.config(bg=c, fg=BG))
            btn.bind("<Leave>", lambda e, b=btn, c=col: b.config(bg=BG, fg=c))
            btn.pack(side="left", padx=8)

        self._on_pw_change()

    def _toggle_pw(self):
        self._show_pw = not self._show_pw
        self._pw_entry.config(show="" if self._show_pw else "●")

    def _on_pw_change(self, *_):
        pw = self._v_pw.get()
        score, label, col = PwUtil.strength(pw)
        bits = PwUtil.entropy_bits(pw)
        style_map = {CY: "PV.Horizontal.TProgressbar",
                     GR: "PS.Horizontal.TProgressbar",
                     YL: "PF.Horizontal.TProgressbar"}
        self._str_bar.configure(style=style_map.get(col, "PW.Horizontal.TProgressbar"))
        self._str_bar["value"] = score
        self._str_lbl.config(text=f"{label}  ({score}/100)", fg=col)
        self._ent_lbl.config(text=f"~{bits} bits")

    def _gen_pw(self):
        dlg = GeneratorDialog(self)
        if dlg.result:
            self._v_pw.set(dlg.result)

    def _save(self):
        if not self._v_title.get().strip():
            messagebox.showwarning("OVault", "Title is required."); return
        self.result = {
            "title":     self._v_title.get().strip(),
            "url":       self._v_url.get().strip(),
            "username":  self._v_user.get().strip(),
            "email":     self._v_email.get().strip(),
            "password":  self._v_pw.get(),
            "category":  self._v_cat.get(),
            "tags":      self._v_tags.get().strip(),
            "totp":      self._v_totp.get().strip(),
            "favourite": self._v_fav.get(),
            "notes":     self._notes.get("1.0", "end").strip(),
        }
        self.destroy()
