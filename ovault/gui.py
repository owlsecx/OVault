from __future__ import annotations


from .deps import HAVE_ARGON2, HAVE_CRYPTO, HAVE_PYOTP, Optional, Path, datetime, filedialog, messagebox, platform, scrolledtext, simpledialog, suppress, threading, tk, ttk
from .change_master_dialog import ChangeMasterDialog
from .constants import log
from .entry_form import EntryDialog
from .generator_dialog import GeneratorDialog
from .lock_screen import LockScreen
from .password_utils import PwUtil
from .preferences_dialog import PreferencesDialog
from .store import VaultStore
from .totp import TotpEngine
from .ui import ARGON2_MEM, ARGON2_TIME, ASCII_OWL, BACKUP_DIR, BG, BL, BORDER, BORDER2, CATEGORIES, CLIP_CLEAR_S, CY, DEV, DM, FONT_BOLD, FONT_LABEL, FONT_MONO, FONT_MONO_S, FONT_SMALL, GR, IDLE_LOCK_S, MG, OR, PBKDF2_ITER, RD, SB, SB2, SITE, TOOL_NAME, TOTP_REFRESH, VAULT_FILE, VERSION, WH, YEAR, YL

# ═══════════════════════════════════════════════════════════════
#  MAIN VAULT GUI
# ═══════════════════════════════════════════════════════════════

class VaultGUI(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title(f"{TOOL_NAME}  ·  Secure Password Manager  ·  {SITE}  ·  {VERSION}")
        self.geometry("1340x900")
        self.minsize(1080, 720)
        self.configure(bg=BG)

        # Window icon (simple text-based)
        with suppress(Exception):
            self.wm_iconname(TOOL_NAME)

        if not HAVE_CRYPTO:
            messagebox.showerror("OVault",
                "cryptography library not found.\n\npip install cryptography")

        self._vault        = VaultStore()
        self._clip_timer:  Optional[threading.Timer] = None
        self._idle_timer:  Optional[threading.Timer] = None
        self._totp_timer:  Optional[str]             = None
        self._selected_id: Optional[str]             = None
        self._search_var   = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._refresh_list())
        self._idle_lock_s  = IDLE_LOCK_S
        self._clip_clear_s = CLIP_CLEAR_S
        self._old_days     = 90

        self._build_ui()
        self._show_lock()
        self._setup_bindings()

    # ── Keyboard shortcuts ────────────────────────────────────
    def _setup_bindings(self):
        self.bind("<Control-l>",  lambda e: self._do_lock())
        self.bind("<Control-n>",  lambda e: self._new_entry())
        self.bind("<Control-g>",  lambda e: self._open_generator())
        self.bind("<Control-f>",  lambda e: self._focus_search())
        self.bind("<Control-a>",  lambda e: self._run_audit())
        self.bind("<Delete>",     lambda e: self._delete_entry())
        self.bind("<F5>",         lambda e: self._refresh_list())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _focus_search(self):
        if hasattr(self, "_search_entry"):
            self._search_entry.focus_set()
            self._search_entry.select_range(0, "end")

    def _on_close(self):
        if self._vault.unlocked:
            if not messagebox.askyesno("OVault", "Lock vault and exit?"):
                return
        self._vault.lock()
        if self._clip_timer:  self._clip_timer.cancel()
        if self._idle_timer:  self._idle_timer.cancel()
        log.info("OVault closed")
        self.destroy()

    # ─────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        self._body = tk.Frame(self, bg=BG)
        self._body.pack(fill="both", expand=True)
        self._build_statusbar()

    # ── HEADER ───────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=SB, height=56)
        hdr.pack(fill="x"); hdr.pack_propagate(False)

        lf = tk.Frame(hdr, bg=SB); lf.pack(side="left", padx=18, pady=8)
        tk.Label(lf, text=ASCII_OWL.splitlines()[0],
                 font=("Consolas", 10), fg=CY, bg=SB).pack(side="left")
        tk.Label(lf, text=f"  {TOOL_NAME}",
                 font=("Consolas", 22, "bold"), fg=CY, bg=SB).pack(side="left")
        tk.Label(lf, text=f"  Secure Password Manager  ·  {VERSION}",
                 font=("Consolas", 11), fg=MG, bg=SB).pack(side="left", pady=4)

        rf = tk.Frame(hdr, bg=SB); rf.pack(side="right", padx=18)
        tk.Label(rf, text=f"{DEV}  ·  {SITE}  ·  {YEAR}",
                 font=FONT_SMALL, fg=DM, bg=SB).pack(anchor="e")
        btn_row = tk.Frame(rf, bg=SB); btn_row.pack(anchor="e", pady=(2,0))
        self._lock_btn = tk.Button(
            btn_row, text="🔒  Lock", font=FONT_SMALL,
            fg=OR, bg=SB, relief="flat", cursor="hand2",
            command=self._do_lock)
        self._lock_btn.pack(side="left")
        tk.Label(btn_row, text=" │ ", font=FONT_SMALL, fg=BORDER, bg=SB).pack(side="left")
        tk.Button(btn_row, text="⚙  Settings", font=FONT_SMALL,
                  fg=DM, bg=SB, relief="flat", cursor="hand2",
                  command=self._open_prefs).pack(side="left")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

    # ── STATUS BAR ───────────────────────────────────────────
    def _build_statusbar(self):
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", side="bottom")
        bar = tk.Frame(self, bg=SB, height=24)
        bar.pack(fill="x", side="bottom"); bar.pack_propagate(False)
        self._dot = tk.Label(bar, text="●", font=FONT_SMALL, fg=DM, bg=SB)
        self._dot.pack(side="left", padx=(10,4))
        self._status_lbl = tk.Label(bar, text="Locked",
                                    font=FONT_SMALL, fg=DM, bg=SB)
        self._status_lbl.pack(side="left")
        self._clip_lbl = tk.Label(bar, text="",
                                   font=FONT_SMALL, fg=OR, bg=SB)
        self._clip_lbl.pack(side="right", padx=10)
        kdf = "Argon2id" if HAVE_ARGON2 else "PBKDF2"
        tk.Label(bar, text=f"AES-256-GCM  ·  {kdf}  ·  {TOOL_NAME}  ·  {SITE}",
                 font=FONT_SMALL, fg=BORDER, bg=SB).pack(side="right", padx=10)

    # ── LOCK / UNLOCK ────────────────────────────────────────
    def _show_lock(self):
        for w in self._body.winfo_children():
            w.destroy()
        lock = LockScreen(self._body, self._vault, self._on_unlock)
        lock.pack(fill="both", expand=True)
        self._set_status("Vault locked", DM)

    def _on_unlock(self):
        for w in self._body.winfo_children():
            w.destroy()
        self._build_vault_ui()
        n = len(self._vault.entries)
        self._set_status(f"Vault unlocked  ·  {n} entries", GR)
        self._lock_btn.config(fg=OR)
        self._reset_idle()

    def _do_lock(self):
        self._vault.lock()
        if self._idle_timer:  self._idle_timer.cancel()
        if self._clip_timer:  self._clip_timer.cancel()
        if self._totp_timer:
            self.after_cancel(self._totp_timer)
            self._totp_timer = None
        for w in self._body.winfo_children():
            w.destroy()
        self._show_lock()
        self._lock_btn.config(fg=DM)
        self._set_status("Vault locked", DM)
        log.info("Vault locked")

    def _reset_idle(self, *_):
        if not self._vault.unlocked:
            return
        if self._idle_timer:
            self._idle_timer.cancel()
        self._idle_timer = threading.Timer(self._idle_lock_s, self._idle_lock)
        self._idle_timer.daemon = True
        self._idle_timer.start()

    def _idle_lock(self):
        if self._vault.unlocked:
            log.info("Auto-locked after idle")
            self.after(0, self._do_lock)

    # ── VAULT UI ─────────────────────────────────────────────
    def _build_vault_ui(self):
        self._build_sidebar_vault(self._body)
        tk.Frame(self._body, bg=BORDER, width=1).pack(side="left", fill="y")
        self._build_main_vault(self._body)

    def _build_sidebar_vault(self, parent):
        sb = tk.Frame(parent, bg=SB, width=270)
        sb.pack(side="left", fill="y"); sb.pack_propagate(False)

        # Search
        self._sec(sb, "SEARCH  (Ctrl+F)")
        sf = tk.Frame(sb, bg=SB); sf.pack(fill="x", padx=12, pady=4)
        self._search_entry = tk.Entry(
            sf, textvariable=self._search_var,
            font=FONT_MONO, fg=WH, bg=BG,
            insertbackground=CY, relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=CY)
        self._search_entry.pack(fill="x", pady=2)

        # Category filter
        self._sec(sb, "CATEGORY FILTER")
        ff = tk.Frame(sb, bg=SB); ff.pack(fill="x", padx=12, pady=2)
        self._v_cat_filter = tk.StringVar(value="All")
        style = ttk.Style(); style.theme_use("clam")
        style.configure("OWL.TCombobox",
                         fieldbackground=BG, background=SB,
                         foreground=WH, selectbackground=BORDER,
                         selectforeground=CY, arrowcolor=CY)
        ttk.Combobox(ff, textvariable=self._v_cat_filter,
                     values=["All", "★ Favourites"] + CATEGORIES,
                     style="OWL.TCombobox",
                     state="readonly", width=24).pack(fill="x", pady=2)
        self._v_cat_filter.trace_add("write", lambda *_: self._refresh_list())

        # Actions
        self._sec(sb, "ACTIONS")
        ac = tk.Frame(sb, bg=SB); ac.pack(fill="x", padx=12, pady=4)
        btns = [
            ("➕  New Entry",       GR, self._new_entry),
            ("✏️  Edit Entry",       CY, self._edit_entry),
            ("🗑   Delete Entry",    RD, self._delete_entry),
            ("★   Toggle Favourite",YL, self._toggle_favourite),
            ("📋  Copy Password",   MG, self._copy_pw),
            ("📋  Copy Username",   DM, self._copy_user),
            ("🔗  Open URL",        BL, self._open_url),
            ("⚡  Generator",        YL, self._open_generator),
        ]
        for txt, col, cmd in btns:
            self._make_btn(ac, txt, col, cmd).pack(fill="x", pady=1)

        # Vault management
        self._sec(sb, "VAULT")
        va = tk.Frame(sb, bg=SB); va.pack(fill="x", padx=12, pady=4)
        for txt, col, cmd in [
            ("🔍  Security Audit",       OR, self._show_audit),
            ("📤  Export Encrypted",     DM, self._export_vault),
            ("📥  Import Encrypted",     DM, self._import_vault),
            ("📑  Import CSV",           DM, self._import_csv),
            ("📄  Export CSV (unsafe!)", RD, self._export_csv),
            ("🔑  Change Master PW",     MG, self._change_master),
            ("🔒  Lock Vault",           OR, self._do_lock),
        ]:
            self._make_btn(va, txt, col, cmd).pack(fill="x", pady=1)

        # Stats
        self._sec(sb, "VAULT STATS")
        st = tk.Frame(sb, bg=SB); st.pack(fill="x", padx=12, pady=4)
        self._stats_lbl = tk.Label(st, text="—",
                                   font=FONT_SMALL, fg=DM, bg=SB,
                                   justify="left")
        self._stats_lbl.pack(anchor="w")

    def _build_main_vault(self, parent):
        main = tk.Frame(parent, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        nb = ttk.Notebook(main); nb.pack(fill="both", expand=True)
        style = ttk.Style()
        style.configure("TNotebook",     background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=SB, foreground=DM,
                         font=FONT_BOLD, padding=[14,6], borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", BG)],
                  foreground=[("selected", CY)])

        t1 = tk.Frame(nb, bg=BG); nb.add(t1, text="  ENTRIES  ")
        self._build_entries_tab(t1)

        t2 = tk.Frame(nb, bg=BG); nb.add(t2, text="  DETAIL  ")
        self._build_detail_tab(t2)

        t3 = tk.Frame(nb, bg=BG); nb.add(t3, text="  AUDIT  ")
        self._build_audit_tab(t3)

        t4 = tk.Frame(nb, bg=BG); nb.add(t4, text="  ABOUT  ")
        self._build_about_tab(t4)

        self._nb = nb

    # ── ENTRIES TAB ──────────────────────────────────────────
    def _build_entries_tab(self, parent):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x"); top.pack_propagate(False)
        self._entries_lbl = tk.Label(
            top, text="+-- ENTRIES", font=FONT_BOLD, fg=YL, bg=SB, padx=12)
        self._entries_lbl.pack(side="left", pady=4)

        style = ttk.Style()
        style.configure("Ent.Treeview",
                         background=BG, foreground=WH,
                         fieldbackground=BG, rowheight=26,
                         font=FONT_MONO_S)
        style.configure("Ent.Treeview.Heading",
                         background=SB, foreground=YL,
                         font=FONT_BOLD, relief="flat")
        style.map("Ent.Treeview",
                  background=[("selected", BORDER)],
                  foreground=[("selected", CY)])

        cols = ("fav","cat","title","username","url","strength","modified")
        self._tree = ttk.Treeview(
            parent, columns=cols, show="headings",
            style="Ent.Treeview", selectmode="browse")
        for col, hdr, w in [
            ("fav",      "★",        30),
            ("cat",      "Category", 100),
            ("title",    "Title",    180),
            ("username", "Username", 150),
            ("url",      "URL",      200),
            ("strength", "Strength",  90),
            ("modified", "Modified", 110),
        ]:
            self._tree.heading(col, text=hdr,
                                command=lambda c=col: self._sort_by(c))
            self._tree.column(col, width=w, anchor="w")

        scroll = ttk.Scrollbar(parent, orient="vertical",
                                command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)
        self._tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")

        for tag, fg in [("strong", GR), ("fair", YL), ("weak", OR),
                        ("vweak", RD), ("nopass", DM)]:
            self._tree.tag_configure(tag, foreground=fg)

        self._tree.bind("<<TreeviewSelect>>", self._on_select)
        self._tree.bind("<Double-1>",          self._edit_entry)
        self._tree.bind("<Return>",            self._edit_entry)
        # Right-click context menu
        self._ctx = tk.Menu(self, tearoff=0, bg=SB, fg=WH,
                             activebackground=BORDER, activeforeground=CY,
                             font=FONT_SMALL)
        for lbl, cmd in [
            ("✏️  Edit",           self._edit_entry),
            ("📋  Copy Password",  self._copy_pw),
            ("📋  Copy Username",  self._copy_user),
            ("🔗  Open URL",       self._open_url),
            ("★   Toggle Fav",     self._toggle_favourite),
            ("separator",          None),
            ("🗑  Delete",          self._delete_entry),
        ]:
            if lbl == "separator":
                self._ctx.add_separator()
            else:
                self._ctx.add_command(label=lbl, command=cmd)
        self._tree.bind("<Button-3>", self._on_rclick)
        self._tree.bind("<Button-2>", self._on_rclick)

        self._refresh_list()

    def _on_rclick(self, event):
        iid = self._tree.identify_row(event.y)
        if iid:
            self._tree.selection_set(iid)
            self._selected_id = iid
        self._ctx.tk_popup(event.x_root, event.y_root)

    # ── DETAIL TAB ───────────────────────────────────────────
    def _build_detail_tab(self, parent):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x"); top.pack_propagate(False)
        tk.Label(top, text="+-- ENTRY DETAIL",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        # TOTP bar
        self._totp_frame = tk.Frame(parent, bg=SB2)
        self._totp_frame.pack(fill="x")
        self._totp_code_lbl = tk.Label(
            self._totp_frame, text="", font=("Consolas", 22, "bold"),
            fg=GR, bg=SB2)
        self._totp_code_lbl.pack(side="left", padx=14, pady=6)
        self._totp_bar = ttk.Progressbar(
            self._totp_frame, orient="horizontal", mode="determinate",
            maximum=30, style="S.Horizontal.TProgressbar", length=200)
        self._totp_bar.pack(side="left", padx=8, pady=10)
        self._totp_copy_btn = tk.Button(
            self._totp_frame, text="📋 Copy Code",
            font=FONT_SMALL, fg=CY, bg=SB2, relief="flat",
            command=self._copy_totp)
        self._totp_copy_btn.pack(side="left", padx=8)
        self._totp_frame.pack_forget()

        self._detail_area = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S, bg=BG, fg=WH,
            relief="flat", padx=14, pady=10, state="disabled")
        self._detail_area.pack(fill="both", expand=True)
        for tag, cfg in [
            ("head", {"foreground": YL,  "font": FONT_BOLD}),
            ("key",  {"foreground": CY,  "font": FONT_BOLD}),
            ("val",  {"foreground": WH}),
            ("good", {"foreground": GR,  "font": FONT_BOLD}),
            ("warn", {"foreground": OR}),
            ("bad",  {"foreground": RD,  "font": FONT_BOLD}),
            ("dim",  {"foreground": DM}),
            ("url",  {"foreground": BL,  "underline": True}),
        ]:
            self._detail_area.tag_config(tag, **cfg)

    # ── AUDIT TAB ────────────────────────────────────────────
    def _build_audit_tab(self, parent):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x"); top.pack_propagate(False)
        tk.Label(top, text="+-- VAULT SECURITY AUDIT",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)
        btn_f = tk.Frame(parent, bg=BG)
        btn_f.pack(fill="x", padx=14, pady=8)
        self._make_btn(btn_f, "🔍  Run Audit  (Ctrl+A)", OR,
                       self._run_audit).pack(side="left")

        self._audit_area = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S, bg=BG, fg=WH,
            relief="flat", padx=14, pady=10, state="disabled")
        self._audit_area.pack(fill="both", expand=True)
        for tag, cfg in [
            ("head", {"foreground": YL,  "font": FONT_BOLD}),
            ("ok",   {"foreground": GR,  "font": FONT_BOLD}),
            ("warn", {"foreground": OR}),
            ("bad",  {"foreground": RD,  "font": FONT_BOLD}),
            ("dim",  {"foreground": DM}),
        ]:
            self._audit_area.tag_config(tag, **cfg)

    # ── ABOUT TAB ────────────────────────────────────────────
    def _build_about_tab(self, parent):
        f = tk.Frame(parent, bg=BG); f.pack(expand=True)
        tk.Label(f, text=ASCII_OWL,
                 font=("Consolas", 14), fg=CY, bg=BG,
                 justify="center").pack(pady=20)
        tk.Label(f, text=TOOL_NAME,
                 font=("Consolas", 28, "bold"), fg=CY, bg=BG).pack()
        tk.Label(f, text="Secure Password Manager",
                 font=("Consolas", 13), fg=MG, bg=BG).pack(pady=4)
        kdf_ver = f"Argon2id (t={ARGON2_TIME}, m={ARGON2_MEM})" if HAVE_ARGON2 \
                  else f"PBKDF2-HMAC-SHA256  ({PBKDF2_ITER:,} iters)"
        for label, val in [
            ("Version",      VERSION),
            ("Developer",    DEV),
            ("Website",      SITE),
            ("Year",         YEAR),
            ("Encryption",   "AES-256-GCM"),
            ("KDF",          kdf_ver),
            ("Vault file",   str(VAULT_FILE)),
            ("Backup dir",   str(BACKUP_DIR)),
            ("Auto-lock",    f"{self._idle_lock_s}s idle"),
            ("Clip clear",   f"{self._clip_clear_s}s"),
            ("pyotp",        "✔  installed" if HAVE_PYOTP else "✘  not installed"),
            ("argon2-cffi",  "✔  installed" if HAVE_ARGON2 else "✘  not installed"),
            ("Platform",     platform.system()),
        ]:
            row = tk.Frame(f, bg=BG); row.pack()
            tk.Label(row, text=f"{label}:", font=FONT_BOLD,
                     fg=DM, bg=BG, width=16, anchor="e").pack(side="left")
            tk.Label(row, text=val, font=FONT_LABEL,
                     fg=WH, bg=BG).pack(side="left")
        tk.Label(f, text="\nShortcuts:  Ctrl+N  New  ·  Ctrl+E  Edit  ·  Del  Delete\n"
                          "            Ctrl+C  Copy PW  ·  Ctrl+U  Copy User\n"
                          "            Ctrl+G  Generator  ·  Ctrl+F  Search\n"
                          "            Ctrl+A  Audit  ·  Ctrl+L  Lock  ·  F5  Refresh",
                 font=FONT_SMALL, fg=DM, bg=BG, justify="center").pack(pady=16)

    # ── HELPERS ──────────────────────────────────────────────
    def _sec(self, parent, text):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=10, pady=(8,0))
        tk.Label(parent, text=f"+-- {text}",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=10).pack(anchor="w", pady=(2,1))

    def _make_btn(self, parent, text, colour, cmd) -> tk.Button:
        btn = tk.Button(
            parent, text=text, font=FONT_BOLD,
            fg=colour, bg=SB,
            activeforeground=WH, activebackground=colour,
            relief="flat", cursor="hand2",
            bd=0, highlightthickness=1,
            highlightbackground=BORDER2, highlightcolor=colour,
            padx=8, pady=4, command=cmd, anchor="w")
        btn.bind("<Enter>", lambda e: btn.config(bg=colour, fg=BG))
        btn.bind("<Leave>", lambda e: btn.config(bg=SB,     fg=colour))
        return btn

    def _set_status(self, text, col=DM):
        self._dot.config(fg=col)
        self._status_lbl.config(text=text, fg=col)

    # ── LIST MANAGEMENT ──────────────────────────────────────
    def _refresh_list(self):
        if not self._vault.unlocked:
            return
        for item in self._tree.get_children():
            self._tree.delete(item)

        query  = self._search_var.get()
        cat_f  = self._v_cat_filter.get() if hasattr(self, "_v_cat_filter") else "All"
        entries = self._vault.search(query) if query else self._vault.entries
        if cat_f == "★ Favourites":
            entries = [e for e in entries if e.get("favourite")]
        elif cat_f != "All":
            entries = [e for e in entries if e.get("category") == cat_f]

        total = len(self._vault.entries)
        for e in entries:
            score, label, _ = PwUtil.strength(e.get("password",""))
            tag = ("strong" if score >= 85 else
                   "fair"   if score >= 70 else
                   "weak"   if score >= 50 else
                   "vweak"  if e.get("password") else "nopass")
            mod  = e.get("modified","")[:10]
            fav  = "★" if e.get("favourite") else ""
            self._tree.insert("end", "", iid=e["id"],
                values=(fav, e.get("category",""), e.get("title",""),
                        e.get("username",""), e.get("url",""),
                        f"{label} ({score})", mod),
                tags=(tag,))

        shown = len(entries)
        self._entries_lbl.config(text=f"+-- ENTRIES  ·  {shown}/{total}")
        self._update_stats(total)

    def _update_stats(self, total: int):
        if not hasattr(self, "_stats_lbl"):
            return
        audit = self._vault.audit()
        issues = len(audit["weak"]) + len(audit["reused"])
        fav    = sum(1 for e in self._vault.entries if e.get("favourite"))
        txt = (f"Total    : {total}\n"
               f"Fav      : {fav}\n"
               f"Weak     : {len(audit['weak'])}\n"
               f"Reused   : {len(audit['reused'])}\n"
               f"Old (90d): {len(audit['old'])}\n"
               f"No PW    : {len(audit['no_pw'])}\n"
               f"No 2FA   : {len(audit['no_2fa'])}")
        col = GR if issues == 0 else OR if issues < 3 else RD
        self._stats_lbl.config(text=txt, fg=col)

    def _sort_by(self, col: str):
        items = [(self._tree.set(k, col), k) for k in self._tree.get_children()]
        items.sort()
        for idx, (_, k) in enumerate(items):
            self._tree.move(k, "", idx)

    # ── SELECTION ────────────────────────────────────────────
    def _on_select(self, *_):
        sel = self._tree.selection()
        if not sel:
            return
        self._selected_id = sel[0]
        self._reset_idle()
        self._show_detail(self._selected_id)

    def _show_detail(self, eid: str):
        e = self._vault.get(eid)
        if not e:
            return

        # TOTP bar
        if e.get("totp"):
            self._totp_frame.pack(fill="x", before=self._detail_area)
            self._start_totp_ticker(e["totp"])
        else:
            self._totp_frame.pack_forget()
            if self._totp_timer:
                self.after_cancel(self._totp_timer)
                self._totp_timer = None

        t = self._detail_area
        t.config(state="normal"); t.delete("1.0","end")
        def w(txt, tag="val"): t.insert("end", txt, tag)

        fav_star = "  ★" if e.get("favourite") else ""
        w(f"\n  ╔{'═'*52}╗\n", "head")
        w(f"  ║  {(e.get('title','') + fav_star):<50}  ║\n", "head")
        w(f"  ╚{'═'*52}╝\n\n", "head")

        for label, key in [
            ("Category ",  "category"),
            ("URL      ",  "url"),
            ("Username ",  "username"),
            ("Email    ",  "email"),
            ("Tags     ",  "tags"),
            ("Created  ",  "created"),
            ("Modified ",  "modified"),
        ]:
            val = e.get(key,"")
            if val:
                w(f"  {label}: ", "key")
                if key == "url":
                    w(f"{val}\n", "url")
                else:
                    w(f"{val}\n")

        # Password strength
        pw = e.get("password","")
        if pw:
            score, label, col = PwUtil.strength(pw)
            bits = PwUtil.entropy_bits(pw)
            tag  = "good" if score >= 70 else "warn" if score >= 50 else "bad"
            w(f"\n  Password  : ", "key")
            w("●" * min(len(pw), 40) + f"  [{label}  {score}/100  ~{bits}b]\n", tag)
            bar = "█" * int(score/5) + "░" * (20 - int(score/5))
            w(f"  Strength  : ", "key"); w(f"[{bar}]\n", tag)
            # Check breach / reuse
            all_pws = [x.get("password","") for x in self._vault.entries
                       if x["id"] != eid and x.get("password")]
            if pw in all_pws:
                w(f"  ⚠  WARNING : Password reused across multiple entries!\n", "bad")
            if PwUtil.is_old(e.get("modified",""), self._old_days):
                w(f"  ⚠  WARNING : Password not changed in {self._old_days}+ days\n", "warn")

        # TOTP stored note
        if e.get("totp"):
            w(f"\n  2FA       : ", "key")
            w("TOTP secret stored — live code shown above\n", "dim")

        # Notes
        if e.get("notes"):
            w(f"\n  ┌── Notes {'─'*44}\n", "head")
            for line in e["notes"].splitlines():
                w(f"  │  {line}\n")
            w(f"  └{'─'*52}\n", "head")

        # Password history
        history = e.get("history", [])
        if history:
            w(f"\n  ┌── Password History ({len(history)} entries) {'─'*26}\n", "head")
            for h in history[:5]:
                age = ""
                with suppress(Exception):
                    d = (datetime.now() - datetime.fromisoformat(h["date"])).days
                    age = f"  ({d}d ago)"
                w(f"  │  {h.get('date','')[:10]}{age}\n", "dim")
            if len(history) > 5:
                w(f"  │  … {len(history)-5} more\n", "dim")
            w(f"  └{'─'*52}\n", "head")

        t.config(state="disabled")
        # Auto-switch to detail tab
        if hasattr(self, "_nb"):
            self._nb.select(1)

    # ── TOTP TICKER ──────────────────────────────────────────
    def _start_totp_ticker(self, secret: str):
        def _tick():
            if not self._vault.unlocked:
                return
            code = TotpEngine.now(secret)
            rem  = TotpEngine.remaining()
            self._totp_code_lbl.config(text=f"  {code[:3]} {code[3:]}",
                                        fg=GR if rem > 10 else OR if rem > 5 else RD)
            self._totp_bar["value"] = rem
            self._totp_timer = self.after(TOTP_REFRESH, _tick)
        if self._totp_timer:
            self.after_cancel(self._totp_timer)
        _tick()

    def _copy_totp(self):
        if not self._selected_id:
            return
        e = self._vault.get(self._selected_id)
        if e and e.get("totp"):
            code = TotpEngine.now(e["totp"])
            self._copy_field(code, "TOTP Code")

    # ── CRUD ACTIONS ─────────────────────────────────────────
    def _new_entry(self, *_):
        if not self._vault.unlocked:
            return
        dlg = EntryDialog(self)
        if dlg.result:
            self._vault.add(dlg.result)
            self._refresh_list()
            self._set_status(f"Entry added: {dlg.result['title']}", GR)
        self._reset_idle()

    def _edit_entry(self, *_):
        if not self._selected_id:
            return
        e = self._vault.get(self._selected_id)
        if not e:
            return
        dlg = EntryDialog(self, e)
        if dlg.result:
            self._vault.update(self._selected_id, dlg.result)
            self._refresh_list()
            self._show_detail(self._selected_id)
            self._set_status(f"Entry updated: {dlg.result['title']}", CY)
        self._reset_idle()

    def _delete_entry(self, *_):
        if not self._selected_id:
            return
        e = self._vault.get(self._selected_id)
        if not e:
            return
        if not messagebox.askyesno(
                "OVault", f"Delete '{e['title']}'?\nThis cannot be undone."):
            return
        self._vault.delete(self._selected_id)
        self._selected_id = None
        if self._totp_timer:
            self.after_cancel(self._totp_timer)
            self._totp_timer = None
        self._totp_frame.pack_forget()
        self._refresh_list()
        self._set_status("Entry deleted.", OR)
        self._reset_idle()

    def _toggle_favourite(self, *_):
        if not self._selected_id:
            return
        self._vault.toggle_favourite(self._selected_id)
        self._refresh_list()
        e = self._vault.get(self._selected_id)
        if e:
            state = "added to" if e.get("favourite") else "removed from"
            self._set_status(f"'{e['title']}' {state} favourites.", YL)
        self._reset_idle()

    def _open_url(self, *_):
        if not self._selected_id:
            return
        e = self._vault.get(self._selected_id)
        if not e:
            return
        url = e.get("url","").strip()
        if not url:
            self._set_status("No URL for this entry.", OR); return
        if not url.startswith(("http://","https://")):
            url = "https://" + url
        try:
            import webbrowser
            webbrowser.open(url)
            self._set_status(f"Opened: {url}", BL)
        except Exception as exc:
            self._set_status(f"Could not open URL: {exc}", RD)
        self._reset_idle()

    # ── CLIPBOARD ────────────────────────────────────────────
    def _copy_field(self, value: str, label: str):
        if not value:
            self._set_status(f"No {label} to copy.", OR); return
        self.clipboard_clear(); self.clipboard_append(value)
        if self._clip_timer:
            self._clip_timer.cancel()

        def _clear():
            with suppress(Exception):
                self.clipboard_clear()
                self.clipboard_append("")
                self.after(0, lambda: self._clip_lbl.config(text=""))

        self._clip_timer = threading.Timer(self._clip_clear_s, _clear)
        self._clip_timer.daemon = True
        self._clip_timer.start()

        def _tick(remaining: int):
            if remaining <= 0:
                self._clip_lbl.config(text=""); return
            self._clip_lbl.config(
                text=f"⏱  {label} clears in {remaining}s", fg=OR)
            self.after(1000, lambda: _tick(remaining-1))

        _tick(self._clip_clear_s)
        self._set_status(
            f"✔  {label} copied  ·  auto-clears in {self._clip_clear_s}s", CY)
        self._reset_idle()

    def _copy_pw(self, *_):
        if not self._selected_id: return
        e = self._vault.get(self._selected_id)
        if e: self._copy_field(e.get("password",""), "Password")

    def _copy_user(self, *_):
        if not self._selected_id: return
        e = self._vault.get(self._selected_id)
        if e: self._copy_field(e.get("username",""), "Username")

    # ── GENERATOR ────────────────────────────────────────────
    def _open_generator(self, *_):
        dlg = GeneratorDialog(self)
        if dlg.result:
            self.clipboard_clear()
            self.clipboard_append(dlg.result)
            self._set_status("Generated password copied to clipboard.", GR)
        self._reset_idle()

    # ── AUDIT ─────────────────────────────────────────────────
    def _show_audit(self):
        if hasattr(self, "_nb"):
            self._nb.select(2)
        self._run_audit()

    def _run_audit(self, *_):
        if not self._vault.unlocked: return
        audit = self._vault.audit()
        t = self._audit_area
        t.config(state="normal"); t.delete("1.0","end")

        def w(txt, tag="val"): t.insert("end", txt, tag)

        w(f"\n  ╔{'═'*54}╗\n", "head")
        w(f"  ║  OVault Security Audit  ·  "
          f"{datetime.now().strftime('%Y-%m-%d %H:%M')}{'':24}║\n", "head")
        kdf = "Argon2id" if HAVE_ARGON2 else "PBKDF2-SHA256"
        w(f"  ║  Cipher: AES-256-GCM  ·  KDF: {kdf}{'':19}║\n", "head")
        w(f"  ╚{'═'*54}╝\n\n", "head")
        w(f"  Total entries : ", "head"); w(f"{audit['total']}\n\n")

        sections = [
            ("Weak Passwords",    audit["weak"],   "bad",
             "Score < 50 / 100"),
            ("Reused Passwords",  audit["reused"], "bad",
             "Same password used in multiple entries"),
            ("Old Passwords",     audit["old"],    "warn",
             f"Not changed in {self._old_days}+ days"),
            ("Missing Passwords", audit["no_pw"],  "warn",
             "Entry has no password stored"),
            ("Missing 2FA",       audit["no_2fa"], "warn",
             "Login / Banking entries without TOTP"),
        ]
        for title, items, tag, note in sections:
            count  = len(items)
            marker = "✔  0 issues" if count == 0 else f"⚠  {count} issue(s)"
            col_tag = "ok" if count == 0 else tag
            w(f"  ┌── {title}\n", "head")
            w(f"  │  Note   : {note}\n", "dim")
            w(f"  │  Result : {marker}\n", col_tag)
            for e in items[:20]:
                w(f"  │  ·  {e.get('title',''):<34}  [{e.get('category','')}]\n", tag)
            if len(items) > 20:
                w(f"  │  … and {len(items)-20} more\n", "dim")
            w(f"  └{'─'*56}\n\n", "head")

        # Overall health score
        issues = (len(audit["weak"]) + len(audit["reused"]) +
                  len(audit["old"]) + len(audit["no_2fa"]))
        score  = max(0, 100 - issues * 4)
        tag    = "ok" if score >= 80 else "warn" if score >= 50 else "bad"
        w(f"  Vault Health Score : ", "head")
        bar = "█" * (score//5) + "░" * (20 - score//5)
        w(f"{score}/100  [{bar}]\n\n", tag)

        advice = []
        if audit["weak"]:   advice.append("change weak passwords immediately")
        if audit["reused"]: advice.append("use unique passwords for every entry")
        if audit["old"]:    advice.append("rotate old passwords")
        if audit["no_2fa"]: advice.append("enable 2FA on important accounts")
        if advice:
            w(f"  Recommendations:\n", "head")
            for a in advice:
                w(f"  ·  {a}\n", "warn")

        t.config(state="disabled")
        self._set_status(
            f"Audit complete  ·  Weak={len(audit['weak'])}  "
            f"Reused={len(audit['reused'])}  Old={len(audit['old'])}  "
            f"No2FA={len(audit['no_2fa'])}",
            OR if issues else GR)
        log.info("Audit run — issues: %d", issues)

    # ── IMPORT / EXPORT ──────────────────────────────────────
    def _export_vault(self, *_):
        pw = simpledialog.askstring(
            "OVault Export",
            "Export encryption password (separate from master):",
            show="●", parent=self)
        if not pw: return
        fn = filedialog.asksaveasfilename(
            defaultextension=".ovault",
            filetypes=[("OVault backup","*.ovault"), ("All","*.*")],
            initialfile=f"ovault_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.ovault")
        if not fn: return
        try:
            self._vault.export_encrypted(fn, pw)
            self._set_status(f"✔  Exported → {Path(fn).name}", GR)
        except Exception as exc:
            self._set_status(f"Export error: {exc}", RD)
            log.exception("Export failed")
        self._reset_idle()

    def _import_vault(self, *_):
        fn = filedialog.askopenfilename(
            title="Select OVault backup",
            filetypes=[("OVault backup","*.ovault"), ("All","*.*")])
        if not fn: return
        pw = simpledialog.askstring(
            "OVault Import", "Backup password:", show="●", parent=self)
        if not pw: return
        try:
            added = self._vault.import_encrypted(fn, pw)
            self._refresh_list()
            self._set_status(f"✔  Imported {added} new entries.", GR)
        except Exception as exc:
            self._set_status(f"Import error: {exc}", RD)
            log.exception("Import failed")
        self._reset_idle()

    def _import_csv(self, *_):
        fn = filedialog.askopenfilename(
            title="Import CSV (browser / other password manager export)",
            filetypes=[("CSV files", "*.csv"), ("All", "*.*")])
        if not fn:
            return
        try:
            imported, skipped = self._vault.import_csv(fn)
            self._refresh_list()
            msg = f"✔  Imported {imported} entries"
            if skipped:
                msg += f" ({skipped} skipped)"
            self._set_status(msg, GR)
            if imported:
                messagebox.showinfo(
                    "OVault — CSV Import",
                    f"Imported {imported} entries from {Path(fn).name}.\n"
                    f"{skipped} row(s) skipped.\n\n"
                    "Tip: delete the plain-text CSV now — it holds your passwords.",
                    parent=self)
        except Exception as exc:
            self._set_status(f"CSV import error: {exc}", RD)
            log.exception("CSV import failed")
        self._reset_idle()

    def _export_csv(self, *_):
        if not messagebox.askokcancel(
                "OVault — WARNING",
                "⚠  CSV export is UNENCRYPTED plain text.\n"
                "Anyone with the file can read all passwords.\n\n"
                "Continue only if you understand the risk.",
                icon="warning"):
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV","*.csv"), ("All","*.*")],
            initialfile=f"ovault_export_{datetime.now().strftime('%Y%m%d')}.csv")
        if not fn: return
        try:
            self._vault.export_csv(fn)
            self._set_status(f"⚠  Plain CSV exported → {Path(fn).name}", OR)
        except Exception as exc:
            self._set_status(f"CSV export error: {exc}", RD)

    def _change_master(self, *_):
        dlg = ChangeMasterDialog(self, self._vault)
        if dlg.success:
            self._set_status("Master password changed.", GR)
        self._reset_idle()

    # ── PREFERENCES ──────────────────────────────────────────
    def _open_prefs(self, *_):
        dlg = PreferencesDialog(self)
        self.wait_window(dlg)
        if dlg.result:
            global IDLE_LOCK_S, CLIP_CLEAR_S, MAX_BACKUPS
            self._idle_lock_s  = dlg.result["idle_lock_s"]
            self._clip_clear_s = dlg.result["clip_clear_s"]
            self._old_days     = dlg.result["old_days"]
            IDLE_LOCK_S        = dlg.result["idle_lock_s"]
            CLIP_CLEAR_S       = dlg.result["clip_clear_s"]
            MAX_BACKUPS        = dlg.result["max_backups"]
            self._set_status("Preferences updated.", CY)
            self._reset_idle()
