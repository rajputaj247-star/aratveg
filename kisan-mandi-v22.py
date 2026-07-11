"""
AMARJEET TRADING COMPANY
Mandi Management System v3.0
Developed by: Aniwyte Software Solutions
Login: admin / 123
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3, hashlib, os, shutil, sys
from datetime import datetime, date

# Detect if running as compiled EXE (PyInstaller or Nuitka)
if getattr(sys, 'frozen', False):
    # PyInstaller
    BASE_DIR = os.path.dirname(sys.executable)
elif hasattr(sys, '_MEIPASS'):
    # PyInstaller onefile (fallback)
    BASE_DIR = os.path.dirname(sys.executable)
elif '__compiled__' in dir():
    # Nuitka
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH   = os.path.join(BASE_DIR, "mandi_data.db")
ICON_PATH    = os.path.join(BASE_DIR, "garlic.png")
LICENSE_PATH = os.path.join(BASE_DIR, "license.dat")
_MASTER_HASH = "90f93399b92aba27334fb6144e40c92dc508a186888740a2e95ef0db8d790ea1"

def _hw_id():
    import uuid, platform
    mac = hex(uuid.getnode())[2:].upper()
    cpu = platform.processor() or platform.machine()
    raw = f"{mac}::{cpu}"
    return hashlib.sha256(raw.encode()).hexdigest()

def _master_ok(pw):
    return hashlib.sha256(pw.encode()).hexdigest() == _MASTER_HASH

def _check_license():
    """Returns True if app is licensed for this PC, False otherwise."""
    if not os.path.exists(LICENSE_PATH):
        return False
    try:
        with open(LICENSE_PATH, "r") as f:
            stored = f.read().strip()
        return stored == _hw_id()
    except:
        return False

def _activate():
    """Write license.dat for current PC."""
    with open(LICENSE_PATH, "w") as f:
        f.write(_hw_id())

def _show_activation_dialog():
    """Show master password dialog. Returns True if activated."""
    root = tk.Tk(); root.withdraw()
    try:
        dlg = tk.Toplevel(root)
        dlg.title("Activation Required")
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        def _on_close():
            dlg.destroy(); root.destroy()
        dlg.protocol("WM_DELETE_WINDOW", _on_close)
        result = [False]

        tk.Label(dlg, text="Software Activation", bg=BG, fg=BLUE,
                 font=("Tahoma", 12, "bold")).pack(pady=(18, 4))
        tk.Label(dlg, text="This software is not activated on this PC.\nEnter master password to activate.",
                 bg=BG, fg=LBL, font=FN, justify="center").pack(pady=(0, 12))
        pv = tk.StringVar()
        pe = tk.Entry(dlg, textvariable=pv, show="*", width=24, font=FN,
                      relief="sunken", bd=1)
        pe.pack(padx=24, pady=(0, 4))
        err = tk.Label(dlg, text="", bg=BG, fg="#e53935", font=FN)
        err.pack()

        def _try():
            if _master_ok(pv.get()):
                _activate()
                result[0] = True
                dlg.destroy()
                root.destroy()
            else:
                err.config(text="Wrong password. Try again.")
                pv.set("")
                pe.focus()

        pe.bind("<Return>", lambda e: _try())
        tk.Button(dlg, text="Activate", command=_try, bg=BLUE, fg=WHITE,
                  font=FN_B, relief="flat", padx=12, pady=4,
                  cursor="hand2").pack(pady=(8, 18))

        def _centre():
            dlg.update_idletasks()
            w, h = dlg.winfo_width(), dlg.winfo_height()
            sw, sh = dlg.winfo_screenwidth(), dlg.winfo_screenheight()
            dlg.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")
            dlg.lift(); dlg.focus_force(); dlg.grab_set(); pe.focus()
        dlg.after(10, _centre)
        root.mainloop()
        return result[0]
    except:
        root.destroy()
        return False

def _set_app_icon(win):
    """Set garlic.png as window icon (works on Windows & Linux)."""
    try:
        img = tk.PhotoImage(file=ICON_PATH)
        win.iconphoto(True, img)
        win._icon_img = img  # prevent garbage collection
    except Exception:
        pass

BG    = "#f0f0f0"
CREAM = "#ffffcc"
WHITE = "#ffffff"
BLUE  = "#003399"
LBL   = "#000080"
SEL   = "#0078d4"
ROW1  = "#ffffff"
ROW2  = "#eef4fb"
BTN   = "#e1e1e1"
RED   = "#cc0000"
GREEN = "#006600"
YELLOW= "#ffffaa"

FN    = ("Tahoma", 9)
FN_B  = ("Tahoma", 9,  "bold")
FN_H  = ("Tahoma", 10, "bold")
FN_T  = ("Tahoma", 12, "bold")

COMP_NAME = "AMARJEET TRADING COMPANY"

# Session date limits — bills outside this range cannot be saved
SESSION_DATE_FROM = "2026-04-01"
SESSION_DATE_TO   = "2028-03-31"
DEV_NAME  = "Aniwyte Software Solutions"


# ── DATABASE ───────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def init_db():
    conn = get_db(); c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
        full_name TEXT DEFAULT \'\', role TEXT DEFAULT \'user\', active INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS company (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL, address TEXT DEFAULT \'\',
        city TEXT DEFAULT \'\', state TEXT DEFAULT \'Uttar Pradesh\',
        phone TEXT DEFAULT \'\', mobile TEXT DEFAULT \'\', gst_no TEXT DEFAULT \'\',
        commission_pct REAL DEFAULT 1.0, cl_rate REAL DEFAULT 11.0,
        net_fact REAL DEFAULT 105.0, year_name TEXT DEFAULT \'2025-26\',
        vyapari_cc_pct REAL DEFAULT 5.0, vyapari_cl_rate REAL DEFAULT 10.0);
    CREATE TABLE IF NOT EXISTS party_groups (
        code TEXT PRIMARY KEY, name TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS villages (
        code TEXT PRIMARY KEY, name TEXT NOT NULL, district TEXT DEFAULT \'\',
        post TEXT DEFAULT \'\', road TEXT DEFAULT \'\', kiraya_rate REAL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS item_groups (
        code TEXT PRIMARY KEY, name TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS items (
        code TEXT PRIMARY KEY, name TEXT NOT NULL,
        group_code TEXT DEFAULT \'\', unit TEXT DEFAULT \'KG\');
    CREATE TABLE IF NOT EXISTS bag_types (
        code TEXT PRIMARY KEY, name TEXT NOT NULL, rate REAL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS parties (
        code TEXT PRIMARY KEY, name TEXT NOT NULL,
        group_code TEXT DEFAULT \'\', address TEXT DEFAULT \'\',
        fname TEXT DEFAULT \'\', village_code TEXT DEFAULT \'\',
        mobile TEXT DEFAULT \'\', bank_ac1 TEXT DEFAULT \'\',
        bank_ac2 TEXT DEFAULT \'\', pan_no TEXT DEFAULT \'\',
        party_type TEXT DEFAULT \'Farmer\', opening_bal REAL DEFAULT 0,
        active INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS kisan_bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trn_no TEXT UNIQUE NOT NULL, trn_date DATE NOT NULL,
        kisan_code TEXT NOT NULL, vyapari_code TEXT NOT NULL,
        item_code TEXT DEFAULT \'\', rate REAL DEFAULT 0,
        total_bags INTEGER DEFAULT 0, total_weight REAL DEFAULT 0,
        less_wg REAL DEFAULT 0, total_wg REAL DEFAULT 0,
        net_fact REAL DEFAULT 105, net_wg REAL DEFAULT 0,
        cc_pct REAL DEFAULT 1, cl_rate REAL DEFAULT 11,
        cc_cl REAL DEFAULT 0, amount REAL DEFAULT 0,
        t_amount REAL DEFAULT 0, old_bal REAL DEFAULT 0,
        advance REAL DEFAULT 0, kiraya REAL DEFAULT 0,
        kiraya_rate REAL DEFAULT 0, freight REAL DEFAULT 0,
        net_amt REAL DEFAULT 0, cl_by_net INTEGER DEFAULT 0,
        created_by TEXT DEFAULT \'admin\',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS kisan_bill_bags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bill_id INTEGER NOT NULL, bag_type TEXT NOT NULL,
        qty REAL DEFAULT 0, bag_rate REAL DEFAULT 0,
        FOREIGN KEY (bill_id) REFERENCES kisan_bills(id));
    CREATE TABLE IF NOT EXISTS vyapari_bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bill_no TEXT UNIQUE NOT NULL, bill_date DATE NOT NULL,
        vyapari_code TEXT NOT NULL,
        total_bags INTEGER DEFAULT 0, bags_return INTEGER DEFAULT 0,
        net_bags INTEGER DEFAULT 0, total_wg REAL DEFAULT 0,
        net_wg REAL DEFAULT 0, net_fact REAL DEFAULT 105,
        amount REAL DEFAULT 0, cc_amt_pct REAL DEFAULT 5,
        cc_amt REAL DEFAULT 0, cl_amt_pct REAL DEFAULT 5,
        cl_amt REAL DEFAULT 0, cl_by_net INTEGER DEFAULT 0,
        vardana REAL DEFAULT 0, mandi_tax REAL DEFAULT 0,
        other_charges REAL DEFAULT 0, total_amt REAL DEFAULT 0,
        less_amt REAL DEFAULT 0, net_amt REAL DEFAULT 0,
        narration TEXT DEFAULT \'\',
        created_by TEXT DEFAULT \'admin\',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS vyapari_bill_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vbill_id INTEGER NOT NULL, kisan_bill_id INTEGER,
        ch_no TEXT DEFAULT \'\', k_trn_no TEXT DEFAULT \'\',
        qty_bags INTEGER DEFAULT 0, total_wg REAL DEFAULT 0, amt REAL DEFAULT 0,
        FOREIGN KEY (vbill_id) REFERENCES vyapari_bills(id));
    CREATE TABLE IF NOT EXISTS receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, vr_no TEXT UNIQUE NOT NULL,
        vr_date DATE NOT NULL, party_code TEXT NOT NULL,
        pay_mode TEXT DEFAULT \'Cash\', amount REAL NOT NULL,
        ch_no TEXT DEFAULT \'\', ch_date TEXT DEFAULT \'\',
        bank TEXT DEFAULT \'\', narration TEXT DEFAULT \'\',
        created_by TEXT DEFAULT \'admin\',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, vr_no TEXT UNIQUE NOT NULL,
        vr_date DATE NOT NULL, party_code TEXT NOT NULL,
        pay_mode TEXT DEFAULT \'Cash\', amount REAL NOT NULL,
        ch_no TEXT DEFAULT \'\', ch_date TEXT DEFAULT \'\',
        bank TEXT DEFAULT \'\', narration TEXT DEFAULT \'\',
        created_by TEXT DEFAULT \'admin\',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
    """)
    c.execute("INSERT OR IGNORE INTO users VALUES (1,\'admin\',?,?,?,1)",
              (hash_pw("123"),"Administrator","admin"))
    # Migrations — run BEFORE inserts so columns exist on old DBs
    try: c.execute("ALTER TABLE vyapari_bills ADD COLUMN jaali_amt REAL DEFAULT 0")
    except: pass
    try: c.execute("ALTER TABLE company ADD COLUMN vyapari_cc_pct REAL DEFAULT 5.0")
    except: pass
    try: c.execute("ALTER TABLE company ADD COLUMN vyapari_cl_rate REAL DEFAULT 10.0")
    except: pass
    try: c.execute("ALTER TABLE kisan_bills ADD COLUMN saved_time TEXT DEFAULT ''")
    except: pass
    try: c.execute("ALTER TABLE vyapari_bills ADD COLUMN saved_time TEXT DEFAULT ''")
    except: pass
    try: c.execute("ALTER TABLE items ADD COLUMN cc_pct REAL DEFAULT 5.0")
    except: pass
    try: c.execute("ALTER TABLE items ADD COLUMN cl_rate REAL DEFAULT 20.0")
    except: pass
    try: c.execute("ALTER TABLE items ADD COLUMN net_fact REAL DEFAULT 105.0")
    except: pass
    # Ensure default "." item has correct cc/cl/net_fact values
    c.execute("UPDATE items SET cc_pct=5.0, cl_rate=20.0, net_fact=105.0 WHERE code='I1'")
    c.execute("INSERT OR IGNORE INTO company (id,name,address,city,state,phone,mobile,gst_no,commission_pct,cl_rate,net_fact,year_name,vyapari_cc_pct,vyapari_cl_rate) VALUES (1,?,'Etah Mandi','Etah','Uttar Pradesh','','','',1.0,11.0,105.0,'2025-26',5.0,10.0)",
              (COMP_NAME,))
    c.execute("INSERT OR IGNORE INTO party_groups VALUES (\'PG001\',\'Farmers Group\')")
    c.execute("INSERT OR IGNORE INTO party_groups VALUES (\'PG002\',\'Merchant Group\')")
    c.execute("INSERT OR IGNORE INTO item_groups VALUES (\'IG001\',\'Vegetables\')")
    c.execute("INSERT OR IGNORE INTO item_groups VALUES (\'IG002\',\'Spices\')")
    c.execute("INSERT OR IGNORE INTO items (code,name,group_code,unit,cc_pct,cl_rate,net_fact) VALUES ('I1','.','',' KG',5.0,20.0,105.0)")
    c.execute("INSERT OR IGNORE INTO bag_types VALUES (\'B1\',\'VYAPARI\',0)")
    c.execute("INSERT OR IGNORE INTO villages VALUES (\'V1\',\'.\',\'\',\'\',\'\',0)")
    c.execute("INSERT OR IGNORE INTO parties (code,name,party_type) VALUES (\'F1\',\'.\',\'Farmer\')")
    c.execute("INSERT OR IGNORE INTO parties (code,name,party_type) VALUES (\'M1\',\'.\',\'Merchant\')")
    # Indexes for performance
    c.execute("CREATE INDEX IF NOT EXISTS idx_kb_date     ON kisan_bills(trn_date)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_kb_kisan    ON kisan_bills(kisan_code)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_kb_vyapari  ON kisan_bills(vyapari_code)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_vb_date     ON vyapari_bills(bill_date)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_vb_vyapari  ON vyapari_bills(vyapari_code)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_parties_type ON parties(party_type)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_parties_name ON parties(name)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_kbb_bill    ON kisan_bill_bags(bill_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_vbi_vbill   ON vyapari_bill_items(vbill_id)")
    conn.commit(); conn.close()

def get_company():
    conn = get_db()
    row = conn.execute("SELECT * FROM company WHERE id=1").fetchone()
    conn.close()
    return dict(row) if row else {}

def next_no(table, col, prefix=""):
    conn = get_db()
    if prefix:
        rows = conn.execute(f"SELECT {col} FROM {table} WHERE {col} LIKE ?", (prefix+"%",)).fetchall()
    else:
        rows = conn.execute(f"SELECT {col} FROM {table}").fetchall()
    nums = []
    for r in rows:
        try: nums.append(int(str(r[0]).replace(prefix,"")))
        except: pass
    n = (max(nums) if nums else 0) + 1
    conn.close()
    return f"{prefix}{n}" if prefix else str(n)

def parse_date(s):
    for fmt in ["%d-%m-%Y","%Y-%m-%d","%d/%m/%Y"]:
        try: return datetime.strptime(s,fmt).strftime("%Y-%m-%d")
        except: pass
    return s

def fmt_date(s):
    try: return datetime.strptime(str(s),"%Y-%m-%d").strftime("%d-%m-%Y")
    except: return str(s)

def _auto_col_widths(cols, rows, char_px=7, pad=14, min_w=32):
    """Return a widths dict sized to the longest content in each column."""
    widths = {}
    for i, col in enumerate(cols):
        max_len = len(str(col))
        for row in rows:
            if i < len(row) and row[i] is not None:
                max_len = max(max_len, len(str(row[i])))
        widths[col] = max(min_w, max_len * char_px + pad)
    return widths

# ── ESC/POS THERMAL PRINTER SUPPORT ──────────────────────────────────────────
_PRINTER_CFG = os.path.join(BASE_DIR, "printer.cfg")

def _escpos_printer_name():
    try:
        with open(_PRINTER_CFG, "r", encoding="utf-8") as f:
            return f.read().strip()
    except:
        return ""

def _escpos_save_printer(name):
    try:
        with open(_PRINTER_CFG, "w", encoding="utf-8") as f:
            f.write(name.strip())
    except:
        pass

def escpos_bytes(text, cut=True):
    """Build ESC/POS raw byte sequence for plain text receipt."""
    ESC, GS = b'\x1b', b'\x1d'
    data  = ESC + b'@'       # initialize printer
    data += ESC + b'M\x00'  # Font A (12x24, ~42 chars on 80mm)
    data += ESC + b'a\x00'  # left align
    for line in text.split('\n'):
        data += line.encode('ascii', errors='replace') + b'\n'
    data += b'\n\n\n\n\n\n'      # feed ~half inch before cut
    if cut:
        data += GS + b'V\x00'  # full cut
    return data

def escpos_send(data, printer_name):
    """Send raw ESC/POS bytes to the named printer. Returns (ok, error_msg)."""
    import sys
    if sys.platform == 'win32':
        # Try win32print (pywin32) first
        try:
            import win32print
            h = win32print.OpenPrinter(printer_name)
            try:
                win32print.StartDocPrinter(h, 1, ("Receipt", None, "RAW"))
                win32print.StartPagePrinter(h)
                win32print.WritePrinter(h, data)
                win32print.EndPagePrinter(h)
                win32print.EndDocPrinter(h)
            finally:
                win32print.ClosePrinter(h)
            return True, None
        except ImportError:
            pass
        # Fallback: direct port write (works for some USB printer setups)
        try:
            with open(rf'\\.\{printer_name}', 'wb') as f:
                f.write(data)
            return True, None
        except Exception as e:
            return False, (
                f"Could not print to '{printer_name}'.\n"
                f"Error: {e}\n\n"
                "Tip: Install 'pywin32' package for full ESC/POS support:\n"
                "  pip install pywin32"
            )
    else:
        # Linux: try common USB printer ports
        for port in ['/dev/usb/lp0', '/dev/lp0', '/dev/usb/lp1']:
            try:
                with open(port, 'wb') as f:
                    f.write(data)
                return True, None
            except:
                pass
        return False, "No printer port found. Tried /dev/usb/lp0, /dev/lp0"

def _ask_printer_name(parent):
    """Show dialog to select/enter ESC/POS printer name. Returns name or None."""
    import sys
    saved = _escpos_printer_name()
    names = []
    if sys.platform == 'win32':
        try:
            import win32print
            names = [p[2] for p in win32print.EnumPrinters(2)]
        except:
            pass

    dlg = tk.Toplevel(parent)
    dlg.title("ESC/POS Printer Setup")
    dlg.configure(bg=BG)
    dlg.grab_set()
    dlg.geometry("420x220")
    dlg.resizable(False, False)

    tk.Label(dlg, text="Thermal Printer Setup (ESC/POS Direct Print)",
             bg=BG, font=FN_B, fg=BLUE).pack(pady=(14, 4))
    tk.Label(dlg, text="Enter exact printer name (same as in Windows 'Printers & scanners'):",
             bg=BG, font=FN).pack()

    pv = tk.StringVar(value=saved)
    if names:
        cb = ttk.Combobox(dlg, textvariable=pv, values=names, width=44)
        cb.pack(padx=16, pady=6)
    else:
        tk.Label(dlg, text="e.g.  EPSON TM-T82X Receipt", bg=BG, fg="#666666",
                 font=("Tahoma", 8)).pack()
        tk.Entry(dlg, textvariable=pv, width=46, font=FN).pack(padx=16, pady=4)

    result = [None]
    def _ok():
        result[0] = pv.get().strip()
        if result[0]:
            _escpos_save_printer(result[0])
        dlg.destroy()

    bf = tk.Frame(dlg, bg=BG); bf.pack(pady=10)
    tk.Button(bf, text="Save & Use", command=_ok,
              bg="#2196F3", fg=WHITE, font=FN_B, padx=14, cursor="hand2").pack(side="left", padx=6)
    tk.Button(bf, text="Cancel", command=dlg.destroy,
              bg=BTN, font=FN, padx=10, cursor="hand2").pack(side="left")
    dlg.wait_window()
    return result[0]

def _do_escpos(parent, bill_text):
    """Common handler: send bill_text to ESC/POS printer."""
    pname = _escpos_printer_name()
    if not pname:
        pname = _ask_printer_name(parent)
    if not pname:
        return
    data = escpos_bytes(bill_text)
    ok, err = escpos_send(data, pname)
    if not ok:
        if messagebox.askyesno("Print Failed",
                f"{err}\n\nWould you like to change printer settings?", parent=parent):
            pname2 = _ask_printer_name(parent)
            if pname2:
                data2 = escpos_bytes(bill_text)
                ok2, err2 = escpos_send(data2, pname2)
                if not ok2:
                    messagebox.showerror("Failed", err2 or "Unknown error", parent=parent)
# ─────────────────────────────────────────────────────────────────────────────

def _html_system_print(text, title="Bill", company=""):
    """Open bill as HTML in default browser with auto-print dialog."""
    import tempfile, webbrowser, html as _html, os, re
    def _convert(t):
        lines = []
        for ln in t.split("\n"):
            if ln.startswith("\x02") and ln.endswith("\x03"):
                lines.append("<b>" + _html.escape(ln[1:-1]) + "</b>")
            else:
                lines.append(_html.escape(ln))
        return "\n".join(lines)
    escaped = _convert(text)
    html_content = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{_html.escape(title)}</title>
<style>
  @media print {{ @page {{ margin: 5mm; }} }}
  body {{ font-family: 'Courier New', monospace; font-size: 10pt; margin: 10px; }}
  pre {{ white-space: pre-wrap; }}
</style></head>
<body><pre>{escaped}</pre>
<script>window.onload=function(){{setTimeout(function(){{window.print();}},400);}}</script>
</body></html>"""
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False,
                                      encoding="utf-8", prefix="bill_print_")
    tmp.write(html_content); tmp.close()
    webbrowser.open("file:///" + tmp.name.replace(os.sep, "/"))

def _print_options_dialog(parent, bill_text, on_direct, on_html):
    """Show print preview + two print buttons: Direct Print and HTML Print."""
    dlg = tk.Toplevel(parent); dlg.title("Print Preview")
    dlg.configure(bg=BG); dlg.resizable(True, True); dlg.grab_set()
    dlg.geometry("480x560")

    # ── toolbar ──
    tf = tk.Frame(dlg, bg=BG, pady=6); tf.pack(fill="x", padx=10)
    def _direct(): dlg.destroy(); on_direct()
    def _html():   dlg.destroy(); on_html()
    b_print = tk.Button(tf, text="🖨  Print", command=_direct,
              font=("Tahoma",10,"bold"), bg="#1565C0", fg="white",
              relief="flat", cursor="hand2", padx=12, pady=5)
    b_print.pack(side="left", padx=(0,8))
    b_html = tk.Button(tf, text="🌐  HTML Print", command=_html,
              font=("Tahoma",10,"bold"), bg="#2E7D32", fg="white",
              relief="flat", cursor="hand2", padx=12, pady=5)
    b_html.pack(side="left", padx=(0,8))
    b_close = tk.Button(tf, text="✖ Close", command=dlg.destroy,
              font=("Tahoma",10), bg="#888888", fg="white",
              relief="flat", cursor="hand2", padx=10, pady=5)
    b_close.pack(side="right")

    buttons = [b_print, b_html, b_close]
    def _arrow_nav(e):
        focused = dlg.focus_get()
        if focused in buttons:
            idx = buttons.index(focused)
            if e.keysym in ("Right", "Down"):
                buttons[(idx + 1) % len(buttons)].focus_set()
            elif e.keysym in ("Left", "Up"):
                buttons[(idx - 1) % len(buttons)].focus_set()
        return "break"
    dlg.bind("<Right>", _arrow_nav); dlg.bind("<Left>",  _arrow_nav)
    dlg.bind("<Down>",  _arrow_nav); dlg.bind("<Up>",    _arrow_nav)
    dlg.bind("<Return>", lambda e: dlg.focus_get().invoke() if dlg.focus_get() in buttons else _direct())
    b_print.focus_set()

    # ── preview text ──
    pf = tk.Frame(dlg, bg="#555555", bd=2, relief="solid"); pf.pack(fill="both", expand=True, padx=8, pady=(0,8))
    sb = tk.Scrollbar(pf, orient="vertical")
    sb.pack(side="right", fill="y")
    txt = tk.Text(pf, font=("Courier New", 9), bg="white", fg="#111111",
                  padx=10, pady=8, relief="flat", wrap="none",
                  yscrollcommand=sb.set, state="normal")
    txt.pack(side="left", fill="both", expand=True)
    sb.config(command=txt.yview)
    hsb = tk.Scrollbar(pf, orient="horizontal", command=txt.xview)
    txt.configure(xscrollcommand=hsb.set)

    preview_text = bill_text.replace("\x02", "").replace("\x03", "")
    txt.insert("1.0", preview_text)
    txt.config(state="disabled")

    dlg.bind("<Escape>", lambda e: dlg.destroy())
    dlg.update_idletasks()
    x = parent.winfo_x() + (parent.winfo_width()  - dlg.winfo_width())  // 2
    y = parent.winfo_y() + (parent.winfo_height() - dlg.winfo_height()) // 2
    dlg.geometry(f"+{x}+{y}")

def _raw_print_text(parent, text, job_name="Bill", big_font=True):
    """Send plain text directly to the default Windows printer via win32print.
    No browser, no margins — bytes go straight to the printer spool.
    big_font=True  → double width+height for data rows (KisanBill/Takpatti)
    big_font=False → normal font throughout (VyapariBill table format)
    """
    import sys
    if sys.platform == "win32":
        def _do_print():
            import importlib
            win32print = importlib.import_module("win32print")
            pname = win32print.GetDefaultPrinter()
            hp = win32print.OpenPrinter(pname)
            try:
                win32print.StartDocPrinter(hp, 1, (job_name, None, "RAW"))
                win32print.StartPagePrinter(hp)

                CENTER   = b"\x1b\x61\x01"
                LEFT     = b"\x1b\x61\x00"
                NORMAL   = b"\x1d\x21\x00"
                BOLD_ON  = b"\x1b\x45\x01"
                BOLD_OFF = b"\x1b\x45\x00"
                CUT      = b"\x1d\x56\x00"

                LEFT_PREFIXES = ("Date ", "Bill No", "Kisan ", "Vyapari ", "Item ", "Trn. No",
                                 "Bags Qty", "NET WG.", "Rate", "Amount", "BHADA", "ADVANCE",
                                 "OLD BAL", "KIRAYA", "Given Bags", "Vardana", "Note:")
                SEP_CHARS = ("─", "═", "-", "=", "|")

                INIT     = b"\x1b\x40"        # ESC @ — full printer reset
                FONT_A   = b"\x1b\x4d\x00"   # Font A: 12×24, ~42 chars on 80mm
                LINE_SP  = b"\x1b\x33\x1c"   # ESC 3 28 — line spacing 28 dots (~15% more than default 24)

                chunks = [INIT, FONT_A, LINE_SP, NORMAL, BOLD_ON]
                for line in (text + "\n\n\n\n\n\n\n\n\n\n\n\n\n\n").split("\n"):
                    is_bold  = (line.startswith("\x02") and line.endswith("\x03"))
                    line     = line.strip("\x02\x03")
                    line     = line.replace("─", "-").replace("═", "=")
                    raw      = line.encode("ascii", errors="replace") + b"\n"
                    chunks  += [LEFT, raw]
                chunks += [BOLD_OFF, NORMAL, LEFT, CUT]
                data = b"".join(chunks)

                win32print.WritePrinter(hp, data)
                win32print.EndPagePrinter(hp)
                win32print.EndDocPrinter(hp)
            finally:
                win32print.ClosePrinter(hp)

        try:
            _do_print()
        except ImportError:
            if messagebox.askyesno("Install Required",
                    "pywin32 is needed for direct printing.\nInstall it now automatically?",
                    parent=parent):
                import subprocess, sys as _sys
                try:
                    subprocess.check_call([_sys.executable, "-m", "pip", "install", "pywin32"])
                    import importlib, site
                    importlib.invalidate_caches()
                    for p in site.getsitepackages():
                        if p not in _sys.path:
                            _sys.path.insert(0, p)
                    _do_print()
                except Exception as ie:
                    messagebox.showerror("Install Failed", str(ie), parent=parent)
        except Exception as e:
            messagebox.showerror("Print Error", str(e), parent=parent)
    else:
        import subprocess, tempfile
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False,
                                          encoding="utf-8", prefix=job_name + "_")
        tmp.write(text); tmp.close()
        subprocess.Popen(["lp", tmp.name])

# ─────────────────────────────────────────────────────────────────────────────

# ── WIDGETS ────────────────────────────────────────────────────────
def lbl(parent, text, **kw):
    return tk.Label(parent, text=text, bg=kw.pop("bg",BG),
                    fg=kw.pop("fg",LBL), font=kw.pop("font",FN), **kw)

def fld(parent, var, w=18, readonly=False, show="", bg=None, **kw):
    state = "readonly" if readonly else "normal"
    if bg is None: bg = "#e8e8e8" if readonly else WHITE
    e = tk.Entry(parent, textvariable=var, width=w, bg=bg,
                 relief="sunken", bd=1, font=FN, state=state, show=show, **kw)
    def _up(ev):
        try: pos=e.index("insert"); e.icursor(max(0,pos-1))
        except: pass
        return "break"
    def _dn(ev):
        try: pos=e.index("insert"); e.icursor(pos+1)
        except: pass
        return "break"
    e.bind("<Up>", _up)
    e.bind("<Down>", _dn)
    return e

def attach_date_segments(e):
    """Segmented date editor for DD-MM-YYYY fields.
    Left/Right arrow navigates between DD, MM, YYYY segments.
    Typing digits replaces the active segment; auto-advances when full."""
    SEGS    = [(0,2),(3,5),(8,10)]   # DD, MM, YY
    MAXVALS = [31,   12,   99  ]     # max allowed value per segment
    seg  = [0]
    buf  = ['']

    def _select(i):
        seg[0] = max(0, min(i, len(SEGS)-1))
        buf[0] = ''
        s,en = SEGS[seg[0]]
        e.after(1, lambda *_: (e.selection_range(s,en), e.icursor(s)))

    def _on_focus_out(ev):
        # Zero-pad every segment that has a space (single digit entered)
        text = e.get()
        if len(text) < 10: return
        new_text = text
        for s,en in SEGS:
            seg_len = en - s
            raw = new_text[s:en]
            if ' ' in raw:
                new_text = new_text[:s] + raw.strip().zfill(seg_len) + new_text[en:]
        if new_text != text:
            was_state = e.cget('state')
            if was_state == 'readonly': e.config(state='normal')
            e.delete(0, 'end'); e.insert(0, new_text)
            if was_state == 'readonly': e.config(state='readonly')

    def _on_focus(ev):
        e.after(10, lambda *_: _select(0))

    def _on_click(ev):
        def _detect(*_):
            pos = e.index(f'@{ev.x}')
            for i,(s,en) in enumerate(SEGS):
                if s <= pos < en:
                    _select(i); return
            _select(0)
        e.after(10, lambda *_: _detect())

    def _normalize_seg():
        """Zero-pad the current segment if it was left with only one digit."""
        s,en = SEGS[seg[0]]; seg_len = en-s
        text = e.get()
        if len(text) < en: return
        raw = text[s:en]
        if ' ' in raw:
            norm = raw.strip().zfill(seg_len)
            new_text = text[:s] + norm + text[en:]
            was_state = e.cget('state')
            if was_state=='readonly': e.config(state='normal')
            e.delete(0,'end'); e.insert(0,new_text)
            if was_state=='readonly': e.config(state='readonly')

    def _on_right(ev):
        _normalize_seg(); _select(seg[0]+1); return 'break'

    def _on_left(ev):
        _normalize_seg(); _select(seg[0]-1); return 'break'

    MINVALS = [1, 1, 0]  # min allowed value per segment

    def _step(delta):
        s,en = SEGS[seg[0]]
        seg_len = en-s
        text = e.get()
        if len(text)<10: text = date.today().strftime("%d-%m-%Y")
        try: cur = int(text[s:en])
        except: cur = MINVALS[seg[0]]
        cur = max(MINVALS[seg[0]], min(cur+delta, MAXVALS[seg[0]]))
        val = str(cur).zfill(seg_len)
        buf[0] = val
        new_text = text[:s] + val + text[en:]
        was_state = e.cget('state')
        if was_state=='readonly': e.config(state='normal')
        e.delete(0,'end'); e.insert(0,new_text)
        if was_state=='readonly': e.config(state='readonly')
        e.config(insertwidth=0, insertontime=0)
        e.selection_range(s,en); e.icursor(s)

    def _on_up(ev):
        if e.focus_get() is not e: return 'break'
        _step(+1); return 'break'
    def _on_down(ev):
        if e.focus_get() is not e: return 'break'
        _step(-1); return 'break'

    def _on_key(ev):
        if ev.keysym in ('Tab', 'ISO_Left_Tab'): _normalize_seg(); return  # normalize then let Tab propagate
        ch = ev.char
        if not ch or not ch.isdigit(): return 'break'
        s,en = SEGS[seg[0]]
        seg_len = en-s
        # Reset buffer when full so next keypress starts fresh
        if len(buf[0]) >= seg_len:
            buf[0] = ''
        buf[0] += ch
        # Show space padding while still typing (no leading zero until 2nd digit)
        if len(buf[0]) < seg_len:
            val = buf[0].rjust(seg_len, ' ')
        else:
            val = buf[0]
        # Clamp to max allowed value for this segment
        try:
            if int(buf[0]) > MAXVALS[seg[0]]:
                # Use only the last typed digit instead of clamping
                buf[0] = ch
                val = ch.rjust(seg_len, ' ')
        except: pass
        # Auto-complete: if single digit can't start a valid 2-digit number, zero-pad and advance
        # e.g. month "6" → max is 12, so 6*10=60 > 12 → must be "06", advance immediately
        # e.g. day "4" → max is 31, so 4*10=40 > 31 → must be "04", advance immediately
        auto_advance = False
        if len(buf[0]) == 1 and seg_len == 2:
            try:
                if int(buf[0]) * 10 > MAXVALS[seg[0]]:
                    val = '0' + buf[0]
                    buf[0] = val
                    auto_advance = True
            except: pass
        text = e.get()
        if len(text)<10: text = date.today().strftime("%d-%m-%Y")
        new_text = text[:s] + val + text[en:]
        was_state = e.cget('state')
        if was_state=='readonly': e.config(state='normal')
        e.delete(0,'end'); e.insert(0,new_text)
        if was_state=='readonly': e.config(state='readonly')
        if auto_advance:
            e.after(1, lambda *_: _select(seg[0]+1))
        else:
            e.selection_range(s,en); e.icursor(s)
        return 'break'

    def _on_global_click(ev):
        if ev.widget is not e and e.focus_get() is e:
            _on_focus_out(ev)
            e.selection_clear()

    e.config(insertwidth=0, insertontime=0)  # hide blinking cursor
    e.bind('<FocusIn>',  _on_focus)
    e.bind('<FocusOut>', _on_focus_out)
    e.bind('<Button-1>', _on_click)
    e.bind('<Right>',    _on_right)
    e.bind('<Left>',     _on_left)
    e.bind('<Up>',       _on_up)
    e.bind('<Down>',     _on_down)
    e.bind('<KeyPress>', _on_key, add=True)
    e.bind('<Return>',   lambda ev: _on_focus_out(ev), add=True)
    e.winfo_toplevel().bind('<Button-1>', _on_global_click, add=True)

def btn(parent, text, cmd, w=9, bg=BTN, fg="black", **kw):
    return tk.Button(parent, text=text, command=cmd, width=w,
                     bg=bg, fg=fg, font=FN, relief="raised", bd=2,
                     cursor="hand2", **kw)

def tbtn(parent, text, cmd, **kw):
    return tk.Button(parent, text=text, command=cmd, font=FN,
                     bg=BG, relief="raised", bd=1, cursor="hand2", padx=4, pady=1, **kw)

def make_combo_clickable(cb):
    """Open dropdown on click. Enter key: first press opens dropdown, second press moves to next field."""
    cb._dropdown_open = False

    def on_click(e):
        cb.event_generate('<Down>')
        cb.selection_clear()
        cb.icursor("end")
        cb._dropdown_open = True
    cb.bind("<Button-1>", on_click)

    def on_selected(e):
        cb.selection_clear()
        cb.icursor("end")
        cb._dropdown_open = False
        cb.tk_focusNext().focus()
    cb.bind("<<ComboboxSelected>>", on_selected)

    def on_enter(e):
        if not cb._dropdown_open:
            # First Enter: open the dropdown
            cb.event_generate('<Down>')
            cb._dropdown_open = True
        else:
            # Second Enter: close dropdown and move to next field
            cb.event_generate('<Escape>')
            cb._dropdown_open = False
            cb.selection_clear()
            cb.icursor("end")
            cb.tk_focusNext().focus()
        return "break"
    cb.bind("<Return>", on_enter)

    def on_escape(e):
        cb._dropdown_open = False
    cb.bind("<Escape>", on_escape)

    return cb

def attach_search_drop(cb, all_items, container, next_widget=None):
    """Add live-search Listbox dropdown to a Combobox, similar to KisanBill search."""
    win=cb.winfo_toplevel()
    drop=tk.Listbox(win,font=FN,bg="#ffffff",
                    selectbackground=SEL,selectforeground="#ffffff",height=6)
    visible=[False]

    def _hide():
        if visible[0]:
            drop.place_forget(); visible[0]=False

    def _show(items):
        if not items: _hide(); return
        drop.delete(0,"end")
        for it in items: drop.insert("end",it)
        drop.selection_clear(0,"end"); drop.selection_set(0); drop.activate(0)
        rx=cb.winfo_rootx(); ry=cb.winfo_rooty()+cb.winfo_height()
        wx=win.winfo_rootx(); wy=win.winfo_rooty()
        w=cb.winfo_width()
        drop.configure(height=min(len(items),6))
        drop.place(x=rx-wx, y=ry-wy, width=w); drop.lift()
        visible[0]=True

    def _select(val):
        cb.set(val); cb["values"]=all_items; _hide()
        cb.selection_clear(); cb.icursor("end")
        if next_widget: next_widget.focus_set()

    def _clear():
        cb.set(''); cb["values"]=all_items; _hide()

    def _filter():
        typed=cb.get()
        if typed:
            filtered=[x for x in all_items if x.lower().startswith(typed.lower())]
            cb["values"]=filtered if filtered else all_items
            _show(filtered)
        else:
            cb["values"]=all_items; _hide()

    def _key(e):
        if e.keysym=="Down":
            if visible[0]:
                cur=drop.curselection(); i=(cur[0]+1) if cur else 0
                if i<drop.size():
                    drop.selection_clear(0,"end"); drop.selection_set(i)
                    drop.activate(i); drop.see(i)
            return "break"
        if e.keysym=="Up":
            if visible[0]:
                cur=drop.curselection(); i=(cur[0]-1) if cur else 0
                if i>=0:
                    drop.selection_clear(0,"end"); drop.selection_set(i)
                    drop.activate(i); drop.see(i)
            return "break"
        if e.keysym in ("Tab","ISO_Left_Tab"):
            _hide(); return
        if e.keysym in ("Escape","Shift_L","Shift_R",
                        "Control_L","Control_R","Left","Right","Return"): return
        cb.after_idle(lambda *_: _filter())

    def _enter(e):
        if visible[0]:
            cur=drop.curselection()
            if cur: _select(drop.get(cur[0])); return "break"
        typed=cb.get().strip()
        if typed:
            match=next((x for x in all_items if x.lower()==typed.lower() or
                        x.lower().startswith(typed.lower())),None)
            if match: _select(match)
            else: _clear()
        return "break"

    def _focus_out(e):
        def _check(*_):
            typed=cb.get().strip()
            if typed and not any(x.lower()==typed.lower() for x in all_items):
                _clear()
            else:
                _hide()
        cb.after(200, _check)

    def _click(e):
        idx=drop.nearest(e.y)
        if idx>=0: _select(drop.get(idx))
        return "break"

    def _on_focus_in(e):
        typed=cb.get()
        items=[x for x in all_items if x.lower().startswith(typed.lower())] if typed else all_items
        cb.after(50, lambda *_: _show(items))

    cb.bind("<FocusIn>",_on_focus_in)
    cb.bind("<Button-1>",lambda e: _on_focus_in(e))
    cb.bind("<KeyRelease>",_key)
    cb.bind("<Return>",_enter)
    cb.bind("<FocusOut>",_focus_out)
    cb.bind("<Escape>",lambda e: _hide())
    drop.bind("<Button-1>",_click)
    drop.bind("<ButtonRelease-1>",_click)

def enter_nav(widgets, on_last=None):
    """Bind Enter key so focus advances through widgets; on_last called after the final widget."""
    def _go(i):
        def _cb(e):
            if i + 1 < len(widgets):
                w = widgets[i + 1]
                w.focus_set()
                if isinstance(w, ttk.Combobox):
                    w.event_generate('<Down>')
                else:
                    try: w.selection_range(0, "end"); w.icursor("end")
                    except: pass
            elif on_last:
                on_last()
            return "break"
        return _cb
    for idx, w in enumerate(widgets):
        w.bind("<Return>", _go(idx))

def combo(parent, var, values, w=18, **kw):
    cb = ttk.Combobox(parent, textvariable=var, values=values, width=w, font=FN, **kw)
    make_combo_clickable(cb)
    return cb

def frow(parent, label, var, row, col=0, w=18, readonly=False, show=""):
    lbl(parent, label+":").grid(row=row, column=col, sticky="e", padx=4, pady=3)
    e = fld(parent, var, w=w, readonly=readonly, show=show)
    e.grid(row=row, column=col+1, sticky="w", padx=4, pady=3)
    return e
    return e

class _TvProxy:
    """Proxy so that external code doing tbl.tv.bind(...) also registers
    the callback on the Canvas widget that handles all rendering."""
    def __init__(self, hidden_tv, canvas):
        object.__setattr__(self, '_tv', hidden_tv)
        object.__setattr__(self, '_cv', canvas)

    def bind(self, seq, fn, add=None):
        object.__getattribute__(self, '_tv').bind(seq, fn, add)
        object.__getattribute__(self, '_cv').bind(seq, fn, add)

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, '_tv'), name)

    def __setattr__(self, name, value):
        setattr(object.__getattribute__(self, '_tv'), name, value)


class Table(tk.Frame):
    _ROW_H   = 24
    _HEAD_H  = 27
    _BORDER  = "#aaaaaa"
    _HEAD_BG = "#c0d8f0"
    _ODD_BG  = "#ffffff"
    _EVEN_BG = "#ddeeff"

    def __init__(self, parent, cols, widths=None, height=14, multiselect=False, center_cols=None, **kw):
        super().__init__(parent, bg="#555555", bd=2, relief="solid", **kw)
        self._cols        = cols
        self._widths      = widths or {}
        self._center_cols = set(center_cols) if center_cols else set()
        self._rows        = []
        self._bold_rows   = set()       # row indices to draw bold
        self._hi_rows     = set()       # row indices: blue bg, white large text
        self._sel_idx     = None        # single-select index
        self._sel_set     = set()       # multi-select indices
        self._last_click  = None        # for Shift+click range
        self._multiselect = multiselect
        self._dbl_cbs     = []
        self._sel_cbs     = []

        inner = tk.Frame(self, bg="#555555")
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        vsb = ttk.Scrollbar(inner, orient="vertical",   command=self._yscroll)
        hsb = ttk.Scrollbar(inner, orient="horizontal", command=self._xscroll)
        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")

        # Fixed header canvas (does not scroll vertically)
        self._hdr_cv = tk.Canvas(inner, bg=WHITE, highlightthickness=0,
                                  width=2, height=self._HEAD_H)
        self._hdr_cv.pack(fill="x", side="top")

        # Scrollable data canvas (no header drawn here)
        ch = height * self._ROW_H
        self._cv = tk.Canvas(inner, bg=WHITE, highlightthickness=0, width=2, height=ch)
        self._cv.pack(fill="both", expand=True)
        self._cv.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self._cv.bind("<Configure>",        lambda e: self._redraw())
        self._hdr_cv.bind("<Configure>",    lambda e: self._redraw())
        self._cv.bind("<Button-1>",         self._click)
        self._cv.bind("<Control-Button-1>", lambda e: (setattr(self,'_ctrl_click',True), self._click(e), setattr(self,'_ctrl_click',False)))
        self._cv.bind("<Shift-Button-1>",   lambda e: (setattr(self,'_shift_click',True), self._click(e), setattr(self,'_shift_click',False)))
        self._cv.bind("<Double-Button-1>",  self._dblclick)
        self._cv.bind("<Button-4>",        lambda e: self._cv.yview_scroll(-1, "units"))
        self._cv.bind("<Button-5>",        lambda e: self._cv.yview_scroll( 1, "units"))
        self._cv.bind("<MouseWheel>",
                      lambda e: self._cv.yview_scroll(int(-e.delta/120), "units"))
        self._hdr_cv.bind("<Button-4>",    lambda e: self._cv.yview_scroll(-1, "units"))
        self._hdr_cv.bind("<Button-5>",    lambda e: self._cv.yview_scroll( 1, "units"))
        self._hdr_cv.bind("<MouseWheel>",  lambda e: self._cv.yview_scroll(int(-e.delta/120), "units"))

        # Zero-size hidden Treeview kept for .tv API compatibility
        _hidden = ttk.Treeview(inner, columns=cols, show="headings", height=0)
        for c in cols:
            _hidden.heading(c, text=c, anchor="w")
            _hidden.column(c, width=self._widths.get(c, 100), minwidth=30, anchor="w")
        _hidden.place(x=0, y=0, width=0, height=0)
        self.tv = _TvProxy(_hidden, self._cv)

    # ── geometry helpers ───────────────────────────────────────────
    def _col_geom(self):
        if not self._cv.winfo_exists() or not self._hdr_cv.winfo_exists(): return []
        base_widths = [self._widths.get(c, 100) for c in self._cols]
        total = sum(base_widths)
        canvas_w = self._cv.winfo_width()
        # Scale columns up to fill canvas; never shrink below base widths
        scale = max(1.0, canvas_w / total) if total > 0 else 1.0
        x, result = 0, []
        for c, bw in zip(self._cols, base_widths):
            w = int(bw * scale)
            result.append((c, x, w))
            x += w
        return result

    # ── scrolling ──────────────────────────────────────────────────
    def _yscroll(self, *a): self._cv.yview(*a)
    def _xscroll(self, *a):
        self._cv.xview(*a)
        # sync header canvas x-scroll to match data canvas
        self._hdr_cv.xview(*a)

    # ── drawing ────────────────────────────────────────────────────
    def _redraw(self):
        if not self._cv.winfo_exists(): return
        cv       = self._cv
        hcv      = self._hdr_cv
        H        = self._HEAD_H
        RH       = self._ROW_H
        B        = self._BORDER
        geom     = self._col_geom()
        if not geom: return
        total_w  = sum(w for _, _, w in geom)
        total_h  = len(self._rows) * RH

        # ── header canvas (fixed, does not scroll vertically) ──
        hcv.delete("all")
        hcv.configure(scrollregion=(0, 0, total_w, H))
        for _, cx, cw in geom:
            hcv.create_rectangle(cx, 0, cx+cw, H, fill=self._HEAD_BG, outline="")
        for col, cx, cw in geom:
            hcv.create_text(cx+6, H//2, text=col, anchor="w", fill=BLUE, font=FN_B)
        hcv.create_line(0, 0, total_w, 0, fill=B)
        hcv.create_line(0, H-1, total_w, H-1, fill=B, width=2)
        for _, cx, cw in geom:
            hcv.create_line(cx, 0, cx, H, fill=B)
            hcv.create_line(cx+cw, 0, cx+cw, H, fill=B)
        # keep header x-scroll in sync with data canvas
        try:
            xv = cv.xview()
            hcv.xview_moveto(xv[0])
        except: pass

        # ── data canvas (scrollable) — rows only, no header ──
        cv.delete("all")
        cv.configure(scrollregion=(0, 0, total_w, total_h))

        # pass 1: row backgrounds
        for i, _ in enumerate(self._rows):
            y   = i * RH
            sel = (i in self._sel_set) if self._multiselect else (i == self._sel_idx)
            if sel:              bg = SEL
            elif i % 2 == 0:    bg = self._ODD_BG
            else:                bg = self._EVEN_BG
            for _, cx, cw in geom:
                cv.create_rectangle(cx, y, cx+cw, y+RH, fill=bg, outline="")

        # pass 2: row text
        HI_FONT = ("Tahoma", 10, "bold")
        for i, row in enumerate(self._rows):
            y    = i * RH
            sel  = (i in self._sel_set) if self._multiselect else (i == self._sel_idx)
            hi   = i in self._hi_rows
            if hi:
                cv.create_rectangle(0, y, total_w, y+RH, fill=BLUE, outline="")
            fg   = WHITE if (sel or hi) else "black"
            bold = i in self._bold_rows or hi
            font = HI_FONT if hi else (FN_B if bold else FN)
            for j, ((col, cx, cw), val) in enumerate(zip(geom, row)):
                text = str(val) if val is not None else ""
                if not text: continue
                centered = hi or (col in self._center_cols)
                if centered:
                    cv.create_text(cx+cw//2, y+RH//2, text=text, anchor="center", fill=fg, font=font)
                else:
                    cv.create_text(cx+6, y+RH//2, text=text, anchor="w", fill=fg, font=font)

        # pass 3: grid borders
        for i in range(len(self._rows) + 1):
            y = i * RH
            if i == 0 or (i - 1) not in self._bold_rows:
                cv.create_line(0, y, total_w, y, fill=B)
        for _, cx, cw in geom:
            for i in range(len(self._rows)):
                if i in self._bold_rows: continue
                y0 = i * RH; y1 = y0 + RH
                cv.create_line(cx, y0, cx, y1, fill=B)
                cv.create_line(cx+cw, y0, cx+cw, y1, fill=B)
        for i in self._bold_rows:
            if 0 <= i < len(self._rows):
                y = (i + 1) * RH
                cv.create_line(0, y-4, total_w, y-4, fill="#333333", width=1)
                cv.create_line(0, y-1, total_w, y-1, fill="#333333", width=1)

    # ── event helpers ──────────────────────────────────────────────
    def _row_at(self, y_widget):
        cy = self._cv.canvasy(y_widget)
        idx = int(cy / self._ROW_H)
        return idx if 0 <= idx < len(self._rows) else None

    def _click(self, event):
        idx = self._row_at(event.y)
        if idx is None:
            return
        if self._multiselect:
            ctrl  = bool(event.state & 0x4) or getattr(self, '_ctrl_click', False)
            shift = bool(event.state & 0x1) or getattr(self, '_shift_click', False)
            if ctrl:
                if idx in self._sel_set: self._sel_set.discard(idx)
                else:                    self._sel_set.add(idx)
            elif shift and self._last_click is not None:
                lo, hi = sorted((self._last_click, idx))
                self._sel_set = set(range(lo, hi + 1))
            else:
                self._sel_set = {idx}
            self._last_click = idx
        else:
            self._sel_idx = idx
        self._cv.focus_set()
        self._redraw()
        for cb in self._sel_cbs:
            self.after(0, lambda *_, f=cb, ev=event: f(ev))

    def _dblclick(self, event):
        idx = self._row_at(event.y)
        if idx is not None:
            self._sel_idx = idx
            self._redraw()
            for cb in self._dbl_cbs:
                self.after(0, lambda *_, f=cb, ev=event: f(ev))

    # ── public API ─────────────────────────────────────────────────
    def load(self, rows, bold_rows=(), highlight_rows=()):
        self._rows       = [list(r) for r in rows]
        self._bold_rows  = set(bold_rows)
        self._hi_rows    = set(highlight_rows)
        self._sel_idx    = None
        self._sel_set    = set()
        self._last_click = None
        self.after(1, lambda *_: self._redraw())

    def selected(self):
        if self._sel_idx is not None and self._sel_idx < len(self._rows):
            return self._rows[self._sel_idx]
        return None

    def selected_index(self):
        return self._sel_idx

    def selected_items(self):
        """Return list of value-lists for all selected rows (multi-select)."""
        return [self._rows[i] for i in sorted(self._sel_set)
                if i < len(self._rows)]

    def on_double(self, fn): self._dbl_cbs.append(fn)
    def on_select(self, fn): self._sel_cbs.append(fn)

# Registry to track open windows by class name (single-window guard)
_OPEN_WINDOWS = {}
_WIN_STACK    = []     # LIFO stack for window focus order
_MINI_BARS    = []     # active mini-bar Toplevels (minimized windows)

def _reposition_mini_bars():
    sw = _MINI_BARS[0].winfo_screenwidth() if _MINI_BARS else 0
    sh = _MINI_BARS[0].winfo_screenheight() if _MINI_BARS else 0
    for i, bar in enumerate(_MINI_BARS):
        if bar.winfo_exists():
            bar.geometry(f"200x28+{10 + i*206}+{sh-70}")

def _restore_win_buttons(win):
    """Re-add minimize/maximize buttons removed by wm_transient on Windows."""
    try:
        import ctypes, sys as _sys
        if _sys.platform != "win32": return
        GWL_STYLE = -16
        WS_MINIMIZEBOX = 0x00020000; WS_MAXIMIZEBOX = 0x00010000
        SWP_FRAMECHANGED = 0x0020
        SWP_FLAGS = 0x0002 | 0x0001 | 0x0004
        u32 = ctypes.windll.user32
        for hwnd in (u32.GetParent(win.winfo_id()), win.winfo_id()):
            if not hwnd: continue
            style = u32.GetWindowLongW(hwnd, GWL_STYLE)
            u32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_MINIMIZEBOX | WS_MAXIMIZEBOX)
            u32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_FLAGS | SWP_FRAMECHANGED)
    except: pass

def _bind_alt_s(win, cmd):
    """Bind Alt+S to cmd on win and every descendant widget."""
    def _apply(w):
        try:
            for seq in ("<Alt-s>", "<Alt-S>", "<Alt_L-s>", "<Alt_R-s>"):
                w.bind(seq, lambda e, _c=cmd: (_c(), "break"))
        except: pass
        for c in w.winfo_children(): _apply(c)
    _apply(win)

def _setup_mini_bar(win, title):
    """Give any Toplevel the minimize-to-floating-bar behaviour."""
    win._mdi_title = title
    win._mini_bar  = None

    def _on_iconify(event):
        if event.widget is not win: return
        if win.state() == "iconic":
            win.after_idle(lambda *_: _show_mini())

    def _show_mini():
        if win._mini_bar and win._mini_bar.winfo_exists(): return
        win.withdraw()
        sw = win.winfo_screenwidth(); sh = win.winfo_screenheight()
        idx = len(_MINI_BARS)
        bar = tk.Toplevel()
        bar.overrideredirect(True)
        bar.attributes('-topmost', True)
        bar.geometry(f"200x28+{10 + idx*206}+{sh-70}")
        bar.configure(bg="#1565C0")
        bar.bind("<Button-1>", lambda e: _restore())
        lbl = tk.Label(bar, text=f"  {title}", bg="#1565C0", fg=WHITE,
                       font=("Tahoma", 9, "bold"), anchor="w", cursor="hand2")
        lbl.pack(side="left", fill="both", expand=True)
        lbl.bind("<Button-1>", lambda e: _restore())
        tk.Button(bar, text="□", bg="#1565C0", fg=WHITE, font=("Tahoma", 9),
                  relief="flat", cursor="hand2", padx=4,
                  command=_restore).pack(side="right")
        tk.Button(bar, text="✕", bg="#1565C0", fg=WHITE, font=("Tahoma", 9),
                  relief="flat", cursor="hand2", padx=4,
                  command=lambda *_: (_close_mini(), win.destroy())).pack(side="right")
        win._mini_bar = bar
        _MINI_BARS.append(bar)

    def _restore():
        _close_mini()
        win.deiconify()
        win.attributes('-topmost', True)
        win.lift(); win.focus_force()
        win.after(150, lambda *_: win.attributes('-topmost', False))

    def _close_mini():
        if win._mini_bar and win._mini_bar.winfo_exists():
            if win._mini_bar in _MINI_BARS:
                _MINI_BARS.remove(win._mini_bar)
            win._mini_bar.destroy()
            win._mini_bar = None
            _reposition_mini_bars()

    win.bind("<Unmap>", _on_iconify)
    # Clean up mini-bar when window is destroyed
    win.bind("<Destroy>", lambda e: _close_mini() if e.widget is win else None)

class Child(tk.Toplevel):
    def __init__(self, master, title, w=820, h=520):
        # Single-window guard: only one window per class (but different
        # instances of same class are allowed when coming from MainWindow
        # toolbars / menus).  We DO allow multitasking across DIFFERENT forms.
        self._child_ready = False
        self._win_key = f"{self.__class__.__name__}:{title}"
        if self._win_key in _OPEN_WINDOWS:
            existing = _OPEN_WINDOWS[self._win_key]
            if existing.winfo_exists():
                existing.lift()
                existing.focus_force()
                return
        _OPEN_WINDOWS[self._win_key] = self
        super().__init__(master)
        self.wm_transient(master)
        self.withdraw()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.title(title)
        self._mdi_title = title
        self._mini_bar  = None
        self.configure(bg=BG)
        self.geometry(f"{w}x{h}")
        self.resizable(True, True)
        self.tb = tk.Frame(self, bg=BG, bd=1, relief="raised")
        self.tb.pack(fill="x", side="top")
        self._active_btn = None
        self.bind("<Unmap>", self._on_iconify)
        # Show and bring to front
        self.deiconify()
        self.lift()
        self.focus_force()
        if self not in _WIN_STACK:
            _WIN_STACK.append(self)
        # wm_transient removes min/max buttons on Windows — restore via ctypes
        self.after(50, lambda *_: self._restore_minmax())
        self._child_ready = True

    def _restore_minmax(self):
        try:
            import ctypes, sys as _sys
            if _sys.platform != "win32": return
            GWL_STYLE = -16
            WS_MINIMIZEBOX = 0x00020000; WS_MAXIMIZEBOX = 0x00010000
            SWP_FRAMECHANGED = 0x0020
            SWP_FLAGS = 0x0002 | 0x0001 | 0x0004  # NOMOVE|NOSIZE|NOZORDER
            u32 = ctypes.windll.user32
            for hwnd in (u32.GetParent(self.winfo_id()), self.winfo_id()):
                if not hwnd: continue
                style = u32.GetWindowLongW(hwnd, GWL_STYLE)
                u32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_MINIMIZEBOX | WS_MAXIMIZEBOX)
                u32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_FLAGS | SWP_FRAMECHANGED)
        except: pass

    def _on_iconify(self, event):
        if event.widget is not self: return
        if self.state() == "iconic":
            self.after_idle(lambda *_: self._show_mini_bar())

    def _show_mini_bar(self):
        if self._mini_bar and self._mini_bar.winfo_exists(): return
        self.withdraw()  # hide OS iconified bar; show our own
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        idx = len(_MINI_BARS)
        bar = tk.Toplevel()
        bar.overrideredirect(True)
        bar.attributes('-topmost', True)
        bar.geometry(f"200x28+{10 + idx*206}+{sh-70}")
        bar.configure(bg="#1565C0")
        bar.bind("<Button-1>", lambda e: self._restore_from_mini())
        lbl = tk.Label(bar, text=f"  {self._mdi_title}", bg="#1565C0", fg=WHITE,
                       font=("Tahoma", 9, "bold"), anchor="w", cursor="hand2")
        lbl.pack(side="left", fill="both", expand=True)
        lbl.bind("<Button-1>", lambda e: self._restore_from_mini())
        tk.Button(bar, text="□", bg="#1565C0", fg=WHITE, font=("Tahoma", 9),
                  relief="flat", cursor="hand2", padx=4,
                  command=self._restore_from_mini).pack(side="right")
        tk.Button(bar, text="✕", bg="#1565C0", fg=WHITE, font=("Tahoma", 9),
                  relief="flat", cursor="hand2", padx=4,
                  command=self._on_close).pack(side="right")
        self._mini_bar = bar
        _MINI_BARS.append(bar)

    def _restore_from_mini(self):
        if self._mini_bar and self._mini_bar.winfo_exists():
            if self._mini_bar in _MINI_BARS:
                _MINI_BARS.remove(self._mini_bar)
            self._mini_bar.destroy()
            self._mini_bar = None
            _reposition_mini_bars()
        self.deiconify()
        self.attributes('-topmost', True)
        self.lift(); self.focus_force()
        self.after(150, lambda *_: self.attributes('-topmost', False))

    def _on_close(self):
        _OPEN_WINDOWS.pop(getattr(self, "_win_key", None), None)
        if self in _WIN_STACK:
            _WIN_STACK.remove(self)
        if self._mini_bar and self._mini_bar.winfo_exists():
            if self._mini_bar in _MINI_BARS:
                _MINI_BARS.remove(self._mini_bar)
            self._mini_bar.destroy()
            _reposition_mini_bars()
        # Find next window to bring forward BEFORE destroying self
        next_win = None
        for w in reversed(_WIN_STACK):
            try:
                if w.winfo_exists():
                    next_win = w; break
            except: pass
        self.destroy()
        if next_win:
            try:
                next_win.attributes('-topmost', True)
                next_win.lift()
                next_win.focus_force()
                next_win.after(150, lambda *_: next_win.attributes('-topmost', False))
            except: pass

    def centre(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        x = (sw - self.winfo_width()) // 2; y = (sh - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        self.minsize(min(self.winfo_width(), sw-40), min(self.winfo_height(), sh-80))

    def add_toolbar_btns(self, buttons):
        tb_btns = []
        _tab_nav = [False]   # True only when Tab navigates within toolbar
        for text, cmd in buttons:
            b = tbtn(self.tb, text, cmd)
            b.pack(side="left", padx=2, pady=2)
            tb_btns.append(b)
            def _make_highlight(btn_ref, orig_cmd):
                def _cb():
                    if self._active_btn and self._active_btn.winfo_exists():
                        self._active_btn.config(bg=BG)
                    btn_ref.config(bg="#1565C0", fg=WHITE)
                    self._active_btn = btn_ref
                    orig_cmd()
                return _cb
            b.config(command=_make_highlight(b, cmd))
        if tb_btns:
            def _make_tab(i):
                def _fwd(e):
                    _tab_nav[0] = True
                    tb_btns[(i + 1) % len(tb_btns)].focus_set()
                    return 'break'
                def _bwd(e):
                    _tab_nav[0] = True
                    tb_btns[(i - 1) % len(tb_btns)].focus_set()
                    return 'break'
                def _on_focus_in(e, b=tb_btns[i]):
                    if _tab_nav[0]:
                        b.config(highlightbackground="#2196F3", highlightcolor="#2196F3", bg="#BBDEFB")
                    _tab_nav[0] = False
                tb_btns[i].bind('<Tab>', _fwd)
                tb_btns[i].bind('<Shift-Tab>', _bwd)
                tb_btns[i].bind('<ISO_Left_Tab>', _bwd)
                tb_btns[i].bind('<Return>', lambda e, b=tb_btns[i]: b.invoke())
                tb_btns[i].config(highlightthickness=2, highlightbackground=BG, highlightcolor=BG)
                tb_btns[i].bind('<FocusIn>',  _on_focus_in)
                tb_btns[i].bind('<FocusOut>', lambda e, b=tb_btns[i]: b.config(
                    highlightbackground=BG, highlightcolor=BG, bg=BG))
            for i in range(len(tb_btns)):
                _make_tab(i)

# ══════════════════════════════════════════════════════════════════
#  MASTER FORMS
# ══════════════════════════════════════════════════════════════════
class CompanyForm(Child):
    def __init__(self, master):
        super().__init__(master,"Company Master",520,480)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Save",self._save),("Cancel",self.destroy)])
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        d = get_company()

        def _fmt(val):
            try:
                f2 = float(val)
                return str(int(f2)) if f2 == int(f2) else str(f2)
            except: return str(val) if val else ""

        tk.Label(self,text="COMPANY MASTER",bg=BG,fg=BLUE,font=FN_T).pack(pady=8)
        f = tk.Frame(self,bg=BG,padx=20,pady=5); f.pack(fill="both",expand=True)
        COMPANY_NAME = "AMARJEET TRADING COMPANY"

        # General fields
        gen_keys   = ["name","address","city","phone","gst_no","year_name"]
        gen_labels = ["Company Name","Address","City","Phone","GST No","Year"]
        gen_widths = [35,35,20,15,20,10]
        gen_readonly = {"name","address","city","phone","gst_no","year_name"}
        # Vyapari Bill fields
        vb_keys    = ["vyapari_cc_pct","vyapari_cl_rate"]
        vb_labels  = ["CC %","CL Rate"]
        vb_widths  = [8,8]

        all_keys = gen_keys + vb_keys
        self.v = {k: tk.StringVar(value=_fmt(d.get(k,""))) for k in all_keys}
        self.v["name"].set(COMPANY_NAME)
        self.v["year_name"].set("2026-2030")

        row = 0
        for label,k,w in zip(gen_labels,gen_keys,gen_widths):
            frow(f,label,self.v[k],row,w=w,readonly=(k in gen_readonly)); row+=1

        # Vyapari Bill section
        tk.Frame(f,bg="#aaaaaa",height=1).grid(row=row,column=0,columnspan=4,sticky="ew",pady=(8,2)); row+=1
        tk.Label(f,text="Vyapari Bill",bg=BG,fg=BLUE,font=FN_B).grid(row=row,column=0,columnspan=2,sticky="w",padx=4); row+=1
        for label,k,w in zip(vb_labels,vb_keys,vb_widths):
            frow(f,label,self.v[k],row,w=w); row+=1
    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        conn=get_db()
        try:
            conn.execute("UPDATE company SET name=?,address=?,city=?,phone=?,gst_no=?,year_name=?,vyapari_cc_pct=?,vyapari_cl_rate=? WHERE id=1",
                         ("AMARJEET TRADING COMPANY",) + tuple(self.v[k].get() for k in ["address","city","phone","gst_no","year_name","vyapari_cc_pct","vyapari_cl_rate"]))
            conn.commit()
            messagebox.showinfo("Saved","Company info saved successfully!",parent=self)
            if hasattr(self.master,"_refresh_title"): self.master._refresh_title()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self)
        finally:
            conn.close()

class PartyMaster(Child):
    def __init__(self, master, ptype="Farmer"):
        self.ptype=ptype; super().__init__(master,"Party Master",900,540)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Add New",self._new),("Edit",self._edit),
                                ("Delete",self._del),("Cancel",self.destroy)])
        tk.Button(self.tb, text="↻", command=self._load,
                  font=("Tahoma",10,"bold"), bg="#4CAF50", fg="white",
                  relief="flat", bd=0, cursor="hand2", padx=4, pady=1).pack(side="left", padx=(4,2), pady=2)
        tf=tk.Frame(self,bg=BG,padx=6,pady=2); tf.pack(fill="x")
        self.ptype_var=tk.StringVar(value=ptype)
        for pt in ["Farmer","Merchant"]:
            tk.Radiobutton(tf,text=pt,variable=self.ptype_var,value=pt,
                           bg=BG,font=FN,command=self._load).pack(side="left",padx=8)
        lbl(tf,"Search:").pack(side="left",padx=(20,4))
        self.sv=tk.StringVar(); self.sv.trace("w",lambda*a:self._load())
        fld(tf,self.sv,w=25).pack(side="left",padx=4)
        cols=("Code","Party Name","F.Name","Mobile","Village","Bank A/c-1","PAN No")
        wids={"Code":80,"Party Name":210,"F.Name":120,"Mobile":100,"Village":110,"Bank A/c-1":110,"PAN No":90}
        self.tbl=Table(self,cols,wids,height=20)
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_double(lambda e:self._edit()); self._load()

    def _load(self):
        pt=self.ptype_var.get(); s=self.sv.get().lower()
        conn=get_db()
        rows=conn.execute("SELECT p.*,v.name as vname FROM parties p LEFT JOIN villages v ON p.village_code=v.code WHERE p.party_type=? AND p.active=1 ORDER BY p.name",(pt,)).fetchall()
        conn.close()
        data=[]
        for r in rows:
            if s and s not in r["name"].lower() and s not in r["code"].lower(): continue
            data.append((r["code"],r["name"],r["fname"] or "-",r["mobile"] or "-",
                          r["vname"] or "-",r["bank_ac1"] or "-",r["pan_no"] or "-"))
        self.tbl.load(data)

    def _new(self): PartyForm(self,None,self.ptype_var.get(),self._load)
    def _edit(self):
        s=self.tbl.selected()
        if not s: messagebox.showinfo("","Select a record.",parent=self); return
        conn=get_db(); r=conn.execute("SELECT * FROM parties WHERE code=?",(s[0],)).fetchone(); conn.close()
        if r: PartyForm(self,dict(r),self.ptype_var.get(),self._load)
    def _del(self):
        s=self.tbl.selected()
        if not s: return
        if messagebox.askyesno("Confirm",f"Delete party '{s[1]}'?",parent=self):
            conn=get_db(); conn.execute("UPDATE parties SET active=0 WHERE code=?",(s[0],)); conn.commit(); conn.close(); self._load()

class PartyForm(tk.Toplevel):
    def __init__(self,master,data,ptype,cb):
        key=f"PartyForm:{data['code'] if data else 'new'}"
        if key in _OPEN_WINDOWS and _OPEN_WINDOWS[key].winfo_exists():
            _OPEN_WINDOWS[key].lift(); _OPEN_WINDOWS[key].focus_force(); return
        super().__init__(master); _OPEN_WINDOWS[key]=self
        self.wm_transient(master)
        self.protocol("WM_DELETE_WINDOW", lambda *_: (_OPEN_WINDOWS.pop(key,None), self.destroy()))
        _setup_mini_bar(self, "Party Master")
        self.after(80, lambda *_: _restore_win_buttons(self))
        self.data=data; self.ptype=ptype; self.cb=cb
        self.title("Party Master"); self.configure(bg=BG); self.geometry("700x420")
        tb=tk.Frame(self,bg=BG,bd=1,relief="raised"); tb.pack(fill="x")
        for text,cmd in [("Save",self._save),("Cancel",self.destroy)]:
            tbtn(tb,text,cmd).pack(side="left",padx=2,pady=2)
        tk.Button(tb, text="↻", command=self._refresh_lists,
                  font=("Tahoma",10,"bold"), bg="#4CAF50", fg="white",
                  relief="flat", bd=0, cursor="hand2", padx=4, pady=1).pack(side="left", padx=(4,2), pady=2)
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        tk.Label(self,text="PARTY MASTER",bg=BG,fg=BLUE,font=FN_T).pack(pady=6)
        f=tk.Frame(self,bg=BG,padx=20,pady=5); f.pack(fill="both",expand=True)
        d=data or {}
        if not data:
            prefix = "M" if ptype=="Merchant" else "F"
            auto_code = next_no("parties","code",prefix)
        else:
            auto_code = d.get("code","")
        self.v={k:tk.StringVar(value=str(d.get(k,""))) for k in
                ["code","group_code","name","address","fname","village_code","mobile","bank_ac1","bank_ac2","pan_no"]}
        self.v["code"].set(auto_code)
        conn=get_db()
        grps=conn.execute("SELECT code,name FROM party_groups ORDER BY name").fetchall()
        vills=conn.execute("SELECT code,name FROM villages ORDER BY name").fetchall()
        conn.close()
        self.grp_map={r["name"]:r["code"] for r in grps}
        self.vill_map={r["name"]:r["code"] for r in vills}

        # Party Code - always readonly (auto generated)
        lbl(f,"Party Code:").grid(row=0,column=0,sticky="e",padx=4,pady=3)
        fld(f,self.v["code"],w=14,readonly=True,bg="#e8e8e8").grid(row=0,column=1,sticky="w",padx=4)

        lbl(f,"Party Group:").grid(row=1,column=0,sticky="e",padx=4,pady=3)
        self.grp_cb=ttk.Combobox(f,textvariable=self.v["group_code"],values=list(self.grp_map),width=25,font=FN)
        make_combo_clickable(self.grp_cb)
        self.grp_cb.grid(row=1,column=1,sticky="w",padx=4)

        lbl(f,"Party Name *:").grid(row=2,column=0,sticky="e",padx=4,pady=3)
        fld(f,self.v["name"],w=40).grid(row=2,column=1,columnspan=3,sticky="w",padx=4)

        lbl(f,"Address:").grid(row=3,column=0,sticky="e",padx=4,pady=3)
        fld(f,self.v["address"],w=55).grid(row=3,column=1,columnspan=3,sticky="w",padx=4)

        lbl(f,"F. Name:").grid(row=4,column=0,sticky="e",padx=4,pady=3)
        fld(f,self.v["fname"],w=25).grid(row=4,column=1,sticky="w",padx=4)
        lbl(f,"Bank A/c-1:").grid(row=4,column=2,sticky="e",padx=4)
        fld(f,self.v["bank_ac1"],w=20).grid(row=4,column=3,sticky="w",padx=4)

        lbl(f,"Village:").grid(row=5,column=0,sticky="e",padx=4,pady=3)
        self.vill_cb=ttk.Combobox(f,textvariable=self.v["village_code"],values=list(self.vill_map),width=25,font=FN,state="readonly")
        make_combo_clickable(self.vill_cb)
        self.vill_cb.grid(row=5,column=1,sticky="w",padx=4)
        lbl(f,"Bank A/c-2:").grid(row=5,column=2,sticky="e",padx=4)
        fld(f,self.v["bank_ac2"],w=20).grid(row=5,column=3,sticky="w",padx=4)

        lbl(f,"Mobile No.:").grid(row=6,column=0,sticky="e",padx=4,pady=3)
        fld(f,self.v["mobile"],w=15).grid(row=6,column=1,sticky="w",padx=4)
        lbl(f,"PAN No.:").grid(row=6,column=2,sticky="e",padx=4)
        fld(f,self.v["pan_no"],w=15).grid(row=6,column=3,sticky="w",padx=4)

        # Pre-fill dropdowns when editing
        if data:
            for k,v in self.grp_map.items():
                if v==d.get("group_code"): self.v["group_code"].set(k); break
            for k,v in self.vill_map.items():
                if v==d.get("village_code"): self.v["village_code"].set(k); break

        # Tab chain: Group → Name → Village → Group (loop)
        e_name = next((w for w in f.winfo_children() if isinstance(w,tk.Entry) and w.cget("textvariable")==str(self.v["name"])),None)
        def _focus(w):
            def _do(e):
                w.focus_set()
                if hasattr(w,'selection_range'): w.selection_range(0,"end")
                return "break"
            return _do
        def _on_grp_selected(e=None):
            grp_name = self.v["group_code"].get()
            if "Merchant" in grp_name:
                self.ptype = "Merchant"
                prefix = "M"
            else:
                self.ptype = "Farmer"
                prefix = "F"
            if not self.data:
                self.v["code"].set(next_no("parties", "code", prefix))
        self.grp_cb.bind("<<ComboboxSelected>>", lambda e: (_on_grp_selected(), _focus(e_name)(e) if e_name else None))
        self.grp_cb.bind("<Tab>",  _focus(e_name) if e_name else lambda e:None)
        if e_name:
            e_name.bind("<Tab>",   _focus(self.vill_cb))
            e_name.bind("<Return>",_focus(self.vill_cb))
        self.vill_cb.bind("<Tab>",             _focus(self.grp_cb))
        self.vill_cb.bind("<Return>",          _focus(self.grp_cb))
        self.vill_cb.bind("<<ComboboxSelected>>", _focus(self.grp_cb))
        self.grp_cb.bind("<Return>",  _focus(e_name) if e_name else lambda e:None)

        # Focus on Party Group and open dropdown
        self.after(100, lambda *_: (self.grp_cb.focus(), self.grp_cb.event_generate('<Down>')))

    def _refresh_lists(self):
        conn=get_db()
        grps=conn.execute("SELECT code,name FROM party_groups ORDER BY name").fetchall()
        vills=conn.execute("SELECT code,name FROM villages ORDER BY name").fetchall()
        conn.close()
        self.grp_map={r["name"]:r["code"] for r in grps}
        self.vill_map={r["name"]:r["code"] for r in vills}
        self.grp_cb.configure(values=list(self.grp_map))
        self.vill_cb.configure(values=list(self.vill_map))
        if not self.data:
            prefix = "M" if self.ptype == "Merchant" else "F"
            self.v["code"].set(next_no("parties", "code", prefix))

    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        code=self.v["code"].get().strip().upper()
        name=self.v["name"].get().strip()
        if not name:
            messagebox.showerror("Error","Party Name is required.",parent=self); return
        grp_name = self.v["group_code"].get()
        if "Merchant" in grp_name:
            self.ptype = "Merchant"
        else:
            self.ptype = "Farmer"
        gc=self.grp_map.get(self.v["group_code"].get(),"")
        vc=self.vill_map.get(self.v["village_code"].get(),"")
        conn=get_db()
        try:
            dup=conn.execute("SELECT code FROM parties WHERE name=? COLLATE NOCASE AND party_type=? AND code!=?",
                             (name, self.ptype, code if self.data else "")).fetchone()
            if dup:
                messagebox.showerror("Duplicate",f"Party '{name}' already exists.",parent=self); conn.close(); return
            if self.data:
                conn.execute("""UPDATE parties SET name=?,group_code=?,address=?,fname=?,
                    village_code=?,mobile=?,bank_ac1=?,bank_ac2=?,pan_no=? WHERE code=?""",
                             (name,gc,self.v["address"].get(),self.v["fname"].get(),vc,
                              self.v["mobile"].get(),self.v["bank_ac1"].get(),
                              self.v["bank_ac2"].get(),self.v["pan_no"].get(),code))
                msg = f"Party '{name}' updated successfully!"
            else:
                conn.execute("""INSERT INTO parties
                    (code,name,party_type,group_code,address,fname,village_code,mobile,bank_ac1,bank_ac2,pan_no)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                             (code,name,self.ptype,gc,self.v["address"].get(),self.v["fname"].get(),vc,
                              self.v["mobile"].get(),self.v["bank_ac1"].get(),
                              self.v["bank_ac2"].get(),self.v["pan_no"].get()))
                msg = f"Party '{name}' added successfully!\nCode: {code}"
            conn.commit()
            messagebox.showinfo("Saved",msg,parent=self)
            self.cb()
            if not self.data:
                # Reset form for next new party
                prefix = "M" if self.ptype=="Merchant" else "F"
                self.v["code"].set(next_no("parties","code",prefix))
                for k in ["group_code","name","address","fname","village_code","mobile","bank_ac1","bank_ac2","pan_no"]:
                    self.v[k].set("")
                self.after(50, lambda: self.grp_cb.focus())
        except sqlite3.IntegrityError:
            messagebox.showerror("Error",f"Party code '{code}' already exists.",parent=self)
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self)
        finally:
            conn.close()

class QuickPartyDialog(tk.Toplevel):
    """Small Party Master popup: Party Name, Party Group, Village, Party Code.
    Used when user types a name in Kisan/Vyapari field that doesn't exist."""
    def __init__(self,master,ptype,init_name,cb):
        super().__init__(master); self.ptype=ptype; self.cb=cb
        self.title("Party Master - Add New"); self.configure(bg=BG)
        self.geometry("420x230"); self.resizable(False,False)
        prefix = "M" if ptype=="Merchant" else "F"
        self.code_var=tk.StringVar(value=next_no("parties","code",prefix))
        self.name_var=tk.StringVar(value=init_name.strip())
        self.grp_var=tk.StringVar(); self.vill_var=tk.StringVar()
        conn=get_db()
        grps=conn.execute("SELECT code,name FROM party_groups ORDER BY name").fetchall()
        vills=conn.execute("SELECT code,name FROM villages ORDER BY name").fetchall()
        conn.close()
        self.grp_map={r["name"]:r["code"] for r in grps}
        self.vill_map={r["name"]:r["code"] for r in vills}

        # Set defaults based on party type
        default_grp="Farmers Group" if ptype=="Farmer" else "Merchant Group"
        if default_grp in self.grp_map:
            self.grp_var.set(default_grp)
        if "." in self.vill_map:
            self.vill_var.set(".")

        f=tk.Frame(self,bg=BG,padx=15,pady=10); f.pack(fill="both",expand=True)
        lbl(f,"Party Name *:").grid(row=0,column=0,sticky="e",padx=4,pady=6)
        self.name_entry=fld(f,self.name_var,w=30)
        self.name_entry.grid(row=0,column=1,sticky="w",padx=4)

        lbl(f,"Party Group:").grid(row=1,column=0,sticky="e",padx=4,pady=6)
        self.grp_cb=ttk.Combobox(f,textvariable=self.grp_var,values=list(self.grp_map),width=27,font=FN,state="readonly")
        make_combo_clickable(self.grp_cb)
        self.grp_cb.grid(row=1,column=1,sticky="w",padx=4)

        lbl(f,"Village:").grid(row=2,column=0,sticky="e",padx=4,pady=6)
        self.vill_cb=ttk.Combobox(f,textvariable=self.vill_var,values=list(self.vill_map),width=27,font=FN,state="readonly")
        make_combo_clickable(self.vill_cb)
        self.vill_cb.grid(row=2,column=1,sticky="w",padx=4)

        lbl(f,"Party Code:").grid(row=3,column=0,sticky="e",padx=4,pady=6)
        fld(f,self.code_var,w=14,readonly=True,bg="#e8e8e8").grid(row=3,column=1,sticky="w",padx=4)

        btnf=tk.Frame(f,bg=BG); btnf.grid(row=4,column=0,columnspan=2,pady=14)
        tk.Button(btnf,text="Save (Enter)",command=self._save,font=FN,bg=BTN,width=12).pack(side="left",padx=6)
        tk.Button(btnf,text="Cancel",command=self.destroy,font=FN,bg=BTN,width=12).pack(side="left",padx=6)

        self.name_entry.bind("<Return>",lambda e:(self.grp_cb.focus(),
                              self.grp_cb.selection_range(0,"end"),"break")[-1])
        self.grp_cb.bind("<Return>",lambda e:(self.vill_cb.focus(),
                         self.vill_cb.selection_range(0,"end"),"break")[-1])
        self.vill_cb.bind("<Return>",lambda e:(self._save(),"break")[-1])

        self.bind("<Escape>",lambda e:self.destroy())
        self.after(100,lambda *_:(self.name_entry.focus(),self.name_entry.icursor("end")))

    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        name=self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error","Party Name is required.",parent=self); return
        conn=get_db()
        try:
            # Uniqueness check (case-insensitive) on active parties of this type
            existing=conn.execute(
                "SELECT code,name FROM parties WHERE party_type=? AND active=1 AND name=? COLLATE NOCASE",
                (self.ptype,name)).fetchone()
            if existing:
                messagebox.showerror("Error",f"Party '{existing['name']}' already exists.",parent=self)
                return
            gc=self.grp_map.get(self.grp_var.get(),"")
            vc=self.vill_map.get(self.vill_var.get(),"")
            code=self.code_var.get().strip().upper()
            conn.execute("""INSERT INTO parties (code,name,party_type,group_code,village_code)
                VALUES (?,?,?,?,?)""",(code,name,self.ptype,gc,vc))
            conn.commit()
            self.cb(name,code)
            self.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error",f"Party code '{code}' already exists.",parent=self)
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self)
        finally:
            conn.close()

class BagTypeMaster(Child):
    def __init__(self,master):
        super().__init__(master,"Bag Type Master",500,420)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Add New",self._new),("Save",self._save),
                                ("Delete",self._del),("Cancel",self.destroy)])
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        tk.Label(self,text="BAG TYPE MASTER",bg=BG,fg=BLUE,font=FN_T).pack(pady=6)

        # Form fields
        f=tk.Frame(self,bg=BG,padx=30,pady=8); f.pack(fill="x")
        self.v={k:tk.StringVar() for k in ["code","name","rate"]}

        lbl(f,"Code:").grid(row=0,column=0,sticky="e",padx=6,pady=6)
        fld(f,self.v["code"],w=14,readonly=True).grid(row=0,column=1,sticky="w",padx=6)

        lbl(f,"Bag Type *:").grid(row=1,column=0,sticky="e",padx=6,pady=6)
        e_name=fld(f,self.v["name"],w=25); e_name.grid(row=1,column=1,sticky="w",padx=6)

        lbl(f,"Rate (Rs):").grid(row=2,column=0,sticky="e",padx=6,pady=6)
        e_rate=fld(f,self.v["rate"],w=12); e_rate.grid(row=2,column=1,sticky="w",padx=6)

        enter_nav([e_name, e_rate], on_last=self._save)

        tk.Frame(self,bg="#aaaaaa",height=1).pack(fill="x",padx=10,pady=4)
        lbl(self,"Existing Bag Types:",fg=BLUE,font=FN_B).pack(anchor="w",padx=10)

        self.tbl=Table(self,("Code","Bag Type","Rate"),
                       {"Code":90,"Bag Type":220,"Rate":90},height=8)
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_select(self._on_select)
        self._editing=None; self._load(); self._new()
        self.after(100, lambda *_: e_name.focus())

    def _load(self):
        conn=get_db()
        rows=conn.execute("SELECT code,name,rate FROM bag_types ORDER BY name").fetchall()
        conn.close()
        self.tbl.load([(r["code"],r["name"],f"Rs.{r['rate']:.0f}") for r in rows])

    def _new(self):
        self.v["code"].set(next_no("bag_types","code","B")); self.v["name"].set(""); self.v["rate"].set("")
        self._editing=None

    def _on_select(self,e=None):
        s=self.tbl.selected()
        if not s: return
        conn=get_db(); r=conn.execute("SELECT * FROM bag_types WHERE code=?",(s[0],)).fetchone(); conn.close()
        if r:
            self.v["code"].set(r["code"]); self.v["name"].set(r["name"])
            self.v["rate"].set(str(r["rate"])); self._editing=r["code"]

    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        code=self.v["code"].get().strip().upper(); name=self.v["name"].get().strip()
        if not name: messagebox.showerror("Error","Bag Type name is required.",parent=self); return
        try: rate=float(self.v["rate"].get() or 0)
        except: rate=0.0
        conn=get_db()
        try:
            dup=conn.execute("SELECT code FROM bag_types WHERE name=? COLLATE NOCASE AND code!=?",
                             (name, self._editing or "")).fetchone()
            if dup:
                messagebox.showerror("Duplicate",f"Bag Type '{name}' already exists.",parent=self); conn.close(); return
            if self._editing:
                conn.execute("UPDATE bag_types SET name=?,rate=? WHERE code=?",(name,rate,self._editing))
                msg=f"Bag Type '{name}' updated successfully!"
            else:
                conn.execute("INSERT INTO bag_types (code,name,rate) VALUES (?,?,?)",(code,name,rate))
                msg=f"Bag Type '{name}' added!\nCode: {code}"
            conn.commit(); conn.close()
            messagebox.showinfo("Saved",msg,parent=self)
            self._load(); self._new()
        except Exception as e:
            conn.close(); messagebox.showerror("Error",str(e),parent=self)

    def _del(self):
        s=self.tbl.selected()
        if not s: messagebox.showinfo("","Select a bag type to delete.",parent=self); return
        if messagebox.askyesno("Confirm",f"Delete bag type '{s[1]}'?",parent=self):
            conn=get_db(); conn.execute("DELETE FROM bag_types WHERE code=?",(s[0],))
            conn.commit(); conn.close(); self._load(); self._new()

    def _load(self):
        conn=get_db(); rows=conn.execute("SELECT code,name,rate FROM bag_types ORDER BY name").fetchall(); conn.close()
        self.tbl.load([(r["code"],r["name"],r["rate"]) for r in rows])
    def _new(self):
        self.v["code"].set(next_no("bag_types","code","B")); self.v["name"].set(""); self.v["rate"].set(""); self._editing=None
    def _on_select(self,e=None):
        s=self.tbl.selected()
        if not s: return
        self.v["code"].set(s[0]); self.v["name"].set(s[1]); self.v["rate"].set(str(s[2])); self._editing=s[0]
    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        code=self.v["code"].get().strip().upper(); name=self.v["name"].get().strip()
        if not name: messagebox.showerror("Error","Bag Type name required.",parent=self); return
        try: rate=float(self.v["rate"].get() or 0)
        except: rate=0
        conn=get_db()
        try:
            if self._editing:
                conn.execute("UPDATE bag_types SET name=?,rate=? WHERE code=?",(name,rate,self._editing))
                msg=f"Bag Type '{name}' updated!"
            else:
                conn.execute("INSERT OR REPLACE INTO bag_types VALUES (?,?,?)",(code,name,rate))
                msg=f"Bag Type '{name}' added!"
            conn.commit(); conn.close()
            messagebox.showinfo("Saved",msg,parent=self)
            self._load(); self._new()
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self)
            conn.close()
    def _del(self):
        s=self.tbl.selected()
        if not s: return
        if messagebox.askyesno("Confirm",f"Delete '{s[1]}'?",parent=self):
            conn=get_db(); conn.execute("DELETE FROM bag_types WHERE code=?",(s[0],)); conn.commit(); conn.close(); self._load()

class ItemMaster(Child):
    def __init__(self,master):
        super().__init__(master,"Item Master",540,420)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Add New",self._new),("Save",self._save),
                                ("Delete",self._del),("Cancel",self.destroy)])
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        tk.Label(self,text="ITEM MASTER",bg=BG,fg=BLUE,font=FN_T).pack(pady=6)
        f=tk.Frame(self,bg=BG,padx=30,pady=8); f.pack(fill="x")  # fill="x" fixes invisible fields
        self.v={k:tk.StringVar() for k in ["code","group_code","name","unit","cc_pct","cl_rate","net_fact"]}
        conn=get_db(); grps=conn.execute("SELECT code,name FROM item_groups ORDER BY name").fetchall(); conn.close()
        self.grp_map={r["name"]:r["code"] for r in grps}

        lbl(f,"Item Code:").grid(row=0,column=0,sticky="e",padx=6,pady=6)
        fld(f,self.v["code"],w=14,readonly=True).grid(row=0,column=1,sticky="w",padx=6)

        lbl(f,"Item Group:").grid(row=1,column=0,sticky="e",padx=6,pady=6)
        grp_cb=ttk.Combobox(f,textvariable=self.v["group_code"],values=list(self.grp_map),width=25,font=FN)
        make_combo_clickable(grp_cb)
        grp_cb.grid(row=1,column=1,sticky="w",padx=6)

        lbl(f,"Item Name *:").grid(row=2,column=0,sticky="e",padx=6,pady=6)
        e_name=fld(f,self.v["name"],w=30); e_name.grid(row=2,column=1,sticky="w",padx=6)

        lbl(f,"Unit Name:").grid(row=3,column=0,sticky="e",padx=6,pady=6)
        unit_cb=ttk.Combobox(f,textvariable=self.v["unit"],values=["KG","Quintal","Ton","Piece"],
                     width=12,font=FN,state="readonly")
        unit_cb.grid(row=3,column=1,sticky="w",padx=6)
        self.v["unit"].set("KG")

        lbl(f,"CC %:").grid(row=4,column=0,sticky="e",padx=6,pady=6)
        e_cc=fld(f,self.v["cc_pct"],w=8); e_cc.grid(row=4,column=1,sticky="w",padx=6)
        self.v["cc_pct"].set("5")

        lbl(f,"CL Rate:").grid(row=5,column=0,sticky="e",padx=6,pady=6)
        e_cl=fld(f,self.v["cl_rate"],w=8); e_cl.grid(row=5,column=1,sticky="w",padx=6)
        self.v["cl_rate"].set("20")

        lbl(f,"Net Fact:").grid(row=6,column=0,sticky="e",padx=6,pady=6)
        e_nf=fld(f,self.v["net_fact"],w=8); e_nf.grid(row=6,column=1,sticky="w",padx=6)
        self.v["net_fact"].set("105")

        enter_nav([grp_cb, e_name, unit_cb, e_cc, e_cl, e_nf], on_last=self._save)

        tk.Frame(self,bg="#aaaaaa",height=1).pack(fill="x",padx=10,pady=4)
        lbl(self,"Existing Items:",fg=BLUE,font=FN_B).pack(anchor="w",padx=10)
        self.tbl=Table(self,("Code","Item Name","Group","Unit"),
                       {"Code":90,"Item Name":210,"Group":110,"Unit":65},height=7)
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_select(self._on_select); self._editing=None; self._load(); self._new()
        self.after(100, lambda *_: e_name.focus())

    def _load(self):
        conn=get_db()
        rows=conn.execute("""SELECT i.code,i.name,COALESCE(g.name,'') as gname,i.unit
            FROM items i LEFT JOIN item_groups g ON i.group_code=g.code
            ORDER BY i.name""").fetchall(); conn.close()
        self.tbl.load([(r["code"],r["name"],r["gname"],r["unit"]) for r in rows])

    def _new(self):
        self.v["code"].set(next_no("items","code","I")); self.v["name"].set("")
        self.v["group_code"].set(""); self.v["unit"].set("KG")
        self.v["cc_pct"].set("5"); self.v["cl_rate"].set("20"); self.v["net_fact"].set("105")
        self._editing=None

    def _on_select(self,e=None):
        s=self.tbl.selected()
        if not s: return
        conn=get_db(); r=conn.execute("SELECT * FROM items WHERE code=?",(s[0],)).fetchone(); conn.close()
        if r:
            self.v["code"].set(r["code"]); self.v["name"].set(r["name"]); self.v["unit"].set(r["unit"])
            for k,v in self.grp_map.items():
                if v==r["group_code"]: self.v["group_code"].set(k); break
            self.v["cc_pct"].set(str(r["cc_pct"] if r["cc_pct"] is not None else 5))
            self.v["cl_rate"].set(str(r["cl_rate"] if r["cl_rate"] is not None else 20))
            self.v["net_fact"].set(str(r["net_fact"] if r["net_fact"] is not None else 105))
            self._editing=r["code"]

    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        name=self.v["name"].get().strip()
        if not name: messagebox.showerror("Error","Item Name is required.",parent=self); return
        gc=self.grp_map.get(self.v["group_code"].get(),"")
        code=self.v["code"].get().strip().upper()
        conn=get_db()
        try:
            dup=conn.execute("SELECT code FROM items WHERE name=? COLLATE NOCASE AND code!=?",
                             (name, self._editing or "")).fetchone()
            if dup:
                messagebox.showerror("Duplicate",f"Item '{name}' already exists.",parent=self); conn.close(); return
            try: cc=float(self.v["cc_pct"].get() or 5)
            except: cc=5.0
            try: cl=float(self.v["cl_rate"].get() or 20)
            except: cl=20.0
            try: nf=float(self.v["net_fact"].get() or 105)
            except: nf=105.0
            if self._editing:
                conn.execute("UPDATE items SET name=?,group_code=?,unit=?,cc_pct=?,cl_rate=?,net_fact=? WHERE code=?",
                             (name,gc,self.v["unit"].get(),cc,cl,nf,self._editing))
                msg=f"Item '{name}' updated successfully!"
            else:
                conn.execute("INSERT INTO items (code,name,group_code,unit,cc_pct,cl_rate,net_fact) VALUES (?,?,?,?,?,?,?)",
                             (code,name,gc,self.v["unit"].get(),cc,cl,nf))
                msg=f"Item '{name}' added!\nCode: {code}"
            conn.commit(); conn.close()
            messagebox.showinfo("Saved",msg,parent=self)
            self._load(); self._new()
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self); conn.close()

    def _del(self):
        s=self.tbl.selected()
        if not s: messagebox.showinfo("","Select an item to delete.",parent=self); return
        if messagebox.askyesno("Confirm",f"Delete item '{s[1]}'?",parent=self):
            conn=get_db(); conn.execute("DELETE FROM items WHERE code=?",(s[0],))
            conn.commit(); conn.close(); self._load(); self._new()

class VillageMaster(Child):
    def __init__(self,master):
        super().__init__(master,"Village Master",580,460)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Add New",self._new),("Save",self._save),
                                ("Delete",self._del),("Cancel",self.destroy)])
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        tk.Label(self,text="VILLAGE MASTER",bg=BG,fg=BLUE,font=FN_T).pack(pady=6)
        f=tk.Frame(self,bg=BG,padx=30,pady=8); f.pack(fill="x")  # fill="x" fixes invisible fields
        self.v={k:tk.StringVar() for k in ["code","name","district","post","road","kiraya_rate"]}

        lbl(f,"Village Code:").grid(row=0,column=0,sticky="e",padx=6,pady=6)
        fld(f,self.v["code"],w=12,readonly=True).grid(row=0,column=1,sticky="w",padx=6)

        lbl(f,"Village Name *:").grid(row=1,column=0,sticky="e",padx=6,pady=6)
        e_vname=fld(f,self.v["name"],w=28); e_vname.grid(row=1,column=1,sticky="w",padx=6)

        lbl(f,"District:").grid(row=2,column=0,sticky="e",padx=6,pady=6)
        e_dist=fld(f,self.v["district"],w=24); e_dist.grid(row=2,column=1,sticky="w",padx=6)

        lbl(f,"Post:").grid(row=3,column=0,sticky="e",padx=6,pady=6)
        e_post=fld(f,self.v["post"],w=24); e_post.grid(row=3,column=1,sticky="w",padx=6)

        lbl(f,"Road:").grid(row=4,column=0,sticky="e",padx=6,pady=6)
        e_road=fld(f,self.v["road"],w=24); e_road.grid(row=4,column=1,sticky="w",padx=6)

        lbl(f,"Rate of Kiraya:").grid(row=5,column=0,sticky="e",padx=6,pady=6)
        e_kiraya=fld(f,self.v["kiraya_rate"],w=12); e_kiraya.grid(row=5,column=1,sticky="w",padx=6)

        enter_nav([e_vname, e_dist, e_post, e_road, e_kiraya], on_last=self._save)

        tk.Frame(self,bg="#aaaaaa",height=1).pack(fill="x",padx=10,pady=4)
        lbl(self,"Existing Villages:",fg=BLUE,font=FN_B).pack(anchor="w",padx=10)
        self.tbl=Table(self,("Code","Village","District","Post","Kiraya Rate"),
                       {"Code":75,"Village":165,"District":115,"Post":100,"Kiraya Rate":85},height=5)
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_select(self._on_select); self._editing=None; self._load(); self._new()
        self.after(100, lambda *_: e_vname.focus())

    def _load(self):
        conn=get_db(); rows=conn.execute("SELECT * FROM villages ORDER BY name").fetchall(); conn.close()
        self.tbl.load([(r["code"],r["name"],r["district"],r["post"],r["kiraya_rate"]) for r in rows])

    def _new(self):
        for k in self.v: self.v[k].set("")
        self.v["code"].set(next_no("villages","code","V")); self._editing=None

    def _on_select(self,e=None):
        s=self.tbl.selected()
        if not s: return
        conn=get_db(); r=conn.execute("SELECT * FROM villages WHERE code=?",(s[0],)).fetchone(); conn.close()
        if r:
            for k in ["code","name","district","post","road"]: self.v[k].set(r[k] or "")
            self.v["kiraya_rate"].set(str(r["kiraya_rate"])); self._editing=r["code"]

    def _save(self):
        if getattr(self,'_saving',False): return
        self._saving=True
        self._save_inner()
        self.after(300, lambda *_: setattr(self,'_saving',False))
    def _save_inner(self):
        name=self.v["name"].get().strip()
        if not name: messagebox.showerror("Error","Village Name is required.",parent=self); return
        try: kr=float(self.v["kiraya_rate"].get() or 0)
        except: kr=0
        code=self.v["code"].get().strip().upper()
        conn=get_db()
        try:
            dup=conn.execute("SELECT code FROM villages WHERE name=? COLLATE NOCASE AND code!=?",
                             (name, self._editing or "")).fetchone()
            if dup:
                messagebox.showerror("Duplicate",f"Village '{name}' already exists.",parent=self); conn.close(); return
            if self._editing:
                conn.execute("UPDATE villages SET name=?,district=?,post=?,road=?,kiraya_rate=? WHERE code=?",
                             (name,self.v["district"].get(),self.v["post"].get(),self.v["road"].get(),kr,self._editing))
                msg=f"Village '{name}' updated successfully!"
            else:
                conn.execute("INSERT INTO villages (code,name,district,post,road,kiraya_rate) VALUES (?,?,?,?,?,?)",
                             (code,name,self.v["district"].get(),self.v["post"].get(),self.v["road"].get(),kr))
                msg=f"Village '{name}' added!\nCode: {code}"
            conn.commit(); conn.close()
            messagebox.showinfo("Saved",msg,parent=self)
            self._load(); self._new()
        except Exception as e:
            messagebox.showerror("Error",str(e),parent=self); conn.close()

    def _del(self):
        s=self.tbl.selected()
        if not s: messagebox.showinfo("","Select a village to delete.",parent=self); return
        if messagebox.askyesno("Confirm",f"Delete village '{s[1]}'?",parent=self):
            conn=get_db(); conn.execute("DELETE FROM villages WHERE code=?",(s[0],))
            conn.commit(); conn.close(); self._load(); self._new()

class UserMaster(Child):
    def __init__(self,master):
        super().__init__(master,"User Master",560,360)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Add New",self._new),("Change Password",self._chpw),("Cancel",self.destroy)])
        self.tbl=Table(self,("Username","Full Name","Role","Status"),
                       {"Username":110,"Full Name":180,"Role":80,"Status":70},height=12)
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4); self._load()
    def _load(self):
        conn=get_db(); rows=conn.execute("SELECT username,full_name,role,active FROM users").fetchall(); conn.close()
        self.tbl.load([(r["username"],r["full_name"] or "-",r["role"],"Active" if r["active"] else "Inactive") for r in rows])
    def _new(self):
        un=simpledialog.askstring("New User","Username:",parent=self)
        if not un: return
        pw=simpledialog.askstring("New User","Password:",parent=self,show="*")
        if not pw: return
        fn=simpledialog.askstring("New User","Full Name:",parent=self) or ""
        conn=get_db()
        try:
            conn.execute("INSERT INTO users (username,password,full_name) VALUES (?,?,?)",(un,hash_pw(pw),fn))
            conn.commit(); messagebox.showinfo("Created",f"User created!",parent=self); self._load()
        except sqlite3.IntegrityError: messagebox.showerror("Error","Username exists!",parent=self)
        finally: conn.close()
    def _chpw(self):
        s=self.tbl.selected()
        if not s: return
        pw=simpledialog.askstring("Change Password",f"New password for '{s[0]}':",parent=self,show="*")
        if not pw: return
        conn=get_db(); conn.execute("UPDATE users SET password=? WHERE username=?",(hash_pw(pw),s[0])); conn.commit(); conn.close()
        messagebox.showinfo("Done","Password changed!",parent=self)

# ══════════════════════════════════════════════════════════════════
#  KISAN BILL
# ══════════════════════════════════════════════════════════════════
class KisanBill(Child):
    # UI colour palette (not used in prints)
    KB_DARK  = "#10367D"   # header bar, borders, labels
    KB_LIGHT = "#EBEBEB"   # main background, field bg
    _sticky_date = None    # persists selected date across new bills in the same session
    _sticky_bag  = None    # persists bag type selection across new bills in the same session
    KB_ACC   = "#A5CE00"   # accent: active buttons, highlights

    def __init__(self,master):
        super().__init__(master,"Kisan Bill",720,440)
        if not self._child_ready: return
        self.centre()
        self.resizable(True,True)
        self.minsize(620,400)
        # Apply colour scheme to window and toolbar
        self.configure(bg=self.KB_LIGHT)
        self.tb.configure(bg=self.KB_DARK)
        self.add_toolbar_btns([("New",self._new),("Save",self._save),
            ("Delete",self._delete),("Cancel",self._new),("Search",self._search),
            ("Edit",self._enter_edit_mode),
            ("Print",self._print),("Print Takpatti",self._print_takpatti)])
        self.bind("<Destroy>", lambda e: (setattr(KisanBill, "_sticky_date", None), setattr(KisanBill, "_sticky_bag", None)) if e.widget is self else None)
        self.after(100, lambda *_: _bind_alt_s(self, self._save))
        # Restyle toolbar buttons — gray background on dark toolbar
        for w in self.tb.winfo_children():
            if isinstance(w, tk.Button):
                w.configure(bg=BG, fg="#000000",
                            activebackground=self.KB_ACC, activeforeground="#000000",
                            relief="raised", bd=1, padx=8, pady=3,
                            font=("Tahoma",9,"bold"), cursor="hand2")
        rb = tk.Button(self.tb, text="↻", command=self._refresh_data,
                       font=("Tahoma",10,"bold"), bg="#4CAF50", fg="white",
                       relief="flat", bd=0, cursor="hand2", padx=4, pady=1)
        rb.pack(side="left", padx=(4,2), pady=2)
        self._refs(); self._build(); self.current_id=None

    def _refs(self):
        conn=get_db()
        kisans=conn.execute("SELECT code,name FROM parties WHERE party_type='Farmer' AND active=1 ORDER BY name").fetchall()
        self.kisan_map={f"{r['name']}, .":r["code"] for r in kisans}
        self.kisan_list=sorted(self.kisan_map)
        vyaparis=conn.execute("SELECT code,name FROM parties WHERE party_type='Merchant' AND active=1 ORDER BY name").fetchall()
        self.vyapari_map={f"{r['name']}, .":r["code"] for r in vyaparis}
        self.vyapari_list=sorted(self.vyapari_map)
        items=conn.execute("SELECT code,name,cc_pct,cl_rate,net_fact FROM items ORDER BY name").fetchall()
        self.item_map={r["name"]:r["code"] for r in items}
        self.item_rates={r["name"]:(float(r["cc_pct"] or 5),float(r["cl_rate"] or 20),float(r["net_fact"] or 105)) for r in items}
        self.item_list=sorted(self.item_map)
        bags=conn.execute("SELECT code,name,rate FROM bag_types ORDER BY name").fetchall()
        self.bag_map={r["name"]:{"code":r["code"],"rate":r["rate"]} for r in bags}
        self.bag_list=sorted(self.bag_map)
        conn.close()
        self.bag_rows=[]

    def _build(self):
        KB   = self.KB_DARK
        KL   = self.KB_LIGHT
        KA   = self.KB_ACC

        def klbl(parent, text, **kw):
            return tk.Label(parent, text=text, bg=KL, fg="#222222",
                            font=FN, **kw)

        def kfld(parent, var, w=12, readonly=False):
            st = "readonly" if readonly else "normal"
            return tk.Entry(parent, textvariable=var, width=w, font=FN,
                            bg="#ffffff", fg="#111111", relief="solid", bd=1,
                            state=st, disabledbackground=KL,
                            readonlybackground="#dde8f0")

        main=tk.Frame(self,bg=KL); main.pack(fill="both",expand=True,padx=6,pady=4)
        main.pack_propagate(False)
        top=tk.Frame(main,bg=KL); top.pack(fill="x",pady=2)
        self.v={k:tk.StringVar() for k in [
            "trn_no","trn_date","item","kisan","vyapari","rate",
            "weight","bag","bag_rate","less_wg","total_wg",
            "net_fact","net_wg","cc_pct","cl_rate",
            "amount","cc_cl","t_amount","old_bal","advance",
            "kiraya","kiraya_rate","freight","net_amt"]}
        self.cl_by_net=tk.IntVar(value=0)

        # Row 0: Trn No, Date, Item
        klbl(top,"Trn. No.").grid(row=0,column=0,sticky="e",padx=3,pady=2)
        fld(top,self.v["trn_no"],w=10,readonly=True).grid(row=0,column=1,sticky="w",padx=2)
        klbl(top,"Trn. Date").grid(row=0,column=2,sticky="e",padx=3)
        _date_e = fld(top,self.v["trn_date"],w=12)
        _date_e.grid(row=0,column=3,sticky="w",padx=2)
        _date_e.bind("<Return>", lambda e: self.kisan_cb.focus())
        attach_date_segments(_date_e)
        self.v["trn_date"].trace_add("write",
            lambda *_: setattr(KisanBill,"_sticky_date",self.v["trn_date"].get()) if self.v["trn_date"].get() and not getattr(self,'_loading',False) else None)
        klbl(top,"Item").grid(row=0,column=4,sticky="e",padx=3)
        self.item_cb=ttk.Combobox(top,textvariable=self.v["item"],values=self.item_list,width=20,font=FN,state="readonly")
        self.item_cb.grid(row=0,column=5,sticky="w",padx=2)
        self._saved_time_lbl=tk.Label(top,text="",bg=KL,fg="#C0000C",font=("Tahoma",8,"bold","italic"))
        self._saved_time_lbl.grid(row=0,column=6,sticky="w",padx=(12,2))
        try: self.item_cb.tk.call(str(self.item_cb) + ".entry", "configure", "-insertwidth", "0")
        except: pass
        self.item_cb.bind("<Button-1>", lambda e: self.item_cb.event_generate('<Down>'))
        def _on_item_select(e):
            self.item_cb.selection_clear(); self.item_cb.icursor("end")
            iname = self.v["item"].get()
            if iname in self.item_rates:
                cc, cl, nf = self.item_rates[iname]
                def _fi(v):
                    v=float(v); return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
                self.v["cc_pct"].set(_fi(cc)); self.v["cl_rate"].set(_fi(cl)); self.v["net_fact"].set(_fi(nf))
                self._calc()
            self.kisan_cb.focus(); self.kisan_cb.selection_range(0,"end")
        self.item_cb.bind("<<ComboboxSelected>>", _on_item_select)
        self.item_cb.bind("<Return>", lambda e: (self.kisan_cb.focus(), self.kisan_cb.selection_range(0,"end")) or "break")
        self.item_cb.bind("<KeyPress>", lambda e: None if e.keysym in ("Down","Up","Return","Tab","Escape") else "break")
        # Row 1: Kisan
        klbl(top,"Kisan").grid(row=1,column=0,sticky="e",padx=3,pady=2)
        _kisan_frame=tk.Frame(top,bg=BG); _kisan_frame.grid(row=1,column=1,columnspan=5,sticky="w",padx=2)
        self.kisan_cb=tk.Entry(_kisan_frame,textvariable=self.v["kisan"],width=42,font=FN)
        self.kisan_cb.pack(side="left")
        _kisan_arrow=tk.Button(_kisan_frame,text="▼",font=("Tahoma",8),relief="flat",bg=BG,cursor="hand2",
                  command=lambda:(_kisan_hide_drop() if self._kisan_drop_visible else (_kisan_show_drop(self.kisan_list),self.kisan_cb.focus())))
        _kisan_arrow.pack(side="left")
        self.kisan_cb.bind("<Button-1>",lambda e: self.after(10, lambda *_: (_kisan_hide_drop() if self._kisan_drop_visible else _kisan_show_drop(self.kisan_list))))

        # --- Custom search dropdown (Listbox+Scrollbar) so typing never loses focus ---
        self._kisan_drop_frame=tk.Frame(self,bd=1,relief="solid",bg="#ffffff")
        self.kisan_drop=tk.Listbox(self._kisan_drop_frame,font=FN,bg="#ffffff",
                                    selectbackground=KB,selectforeground="#ffffff",height=10,
                                    activestyle="none",bd=0,highlightthickness=0)
        _kisan_sb=tk.Scrollbar(self._kisan_drop_frame,orient="vertical",command=self.kisan_drop.yview)
        self.kisan_drop.configure(yscrollcommand=_kisan_sb.set)
        _kisan_sb.pack(side="right",fill="y")
        self.kisan_drop.pack(side="left",fill="both",expand=True)
        self._kisan_drop_visible=False

        def _kisan_hide_drop():
            if self._kisan_drop_visible:
                self._kisan_drop_frame.place_forget()
                self._kisan_drop_visible=False

        def _kisan_show_drop(items):
            if not items:
                _kisan_hide_drop(); return
            self.kisan_drop.delete(0,"end")
            for it in items:
                self.kisan_drop.insert("end",it)
            self.kisan_drop.selection_clear(0,"end")
            self.kisan_drop.selection_set(0)
            self.kisan_drop.activate(0)
            x=_kisan_frame.winfo_x()
            y=_kisan_frame.winfo_y()+_kisan_frame.winfo_height()
            w=_kisan_frame.winfo_width()
            self.kisan_drop.configure(width=0,height=10)
            self._kisan_drop_frame.place(in_=top,x=x,y=y,width=w)
            self._kisan_drop_frame.lift()
            self._kisan_drop_visible=True

        def _kisan_select_value(disp):
            self.v["kisan"].set(disp)
            _kisan_hide_drop()
            self.kisan_cb.selection_clear(); self.kisan_cb.icursor("end")
            self.vyapari_cb.focus()
            self.vyapari_cb.selection_range(0,"end")

        def _kisan_key(e):
            if e.keysym in ("Down","Up"): return "break"
            if e.keysym in ("Return","Escape","Tab","Left","Right",
                            "Shift_L","Shift_R","Control_L","Control_R"): return
            typed=self.kisan_cb.get()
            if typed:
                filtered=[x for x in self.kisan_list if x.lower().startswith(typed.lower())]
                if filtered:
                    _kisan_show_drop(filtered)
                else:
                    _kisan_hide_drop()
            else:
                _kisan_show_drop(self.kisan_list)
        self.kisan_cb.bind("<KeyRelease>",_kisan_key)
        def _kisan_keypress(e):
            if e.keysym=="Down":
                if not self._kisan_drop_visible:
                    _kisan_show_drop(self.kisan_list)
                else:
                    cur=self.kisan_drop.curselection()
                    i=(cur[0]+1) if cur else 0
                    if i<self.kisan_drop.size():
                        self.kisan_drop.selection_clear(0,"end")
                        self.kisan_drop.selection_set(i); self.kisan_drop.activate(i)
                        self.kisan_drop.see(i)
                return "break"
            if e.keysym=="Up":
                if self._kisan_drop_visible:
                    cur=self.kisan_drop.curselection()
                    i=(cur[0]-1) if cur else 0
                    if i>=0:
                        self.kisan_drop.selection_clear(0,"end")
                        self.kisan_drop.selection_set(i); self.kisan_drop.activate(i)
                        self.kisan_drop.see(i)
                return "break"
        self.kisan_cb.bind("<KeyPress>", _kisan_keypress)

        def _kisan_drop_click(e):
            idx=self.kisan_drop.nearest(e.y)
            if idx>=0:
                _kisan_select_value(self.kisan_drop.get(idx))
            return "break"
        self.kisan_drop.bind("<Button-1>",_kisan_drop_click)
        self.kisan_drop.bind("<ButtonRelease-1>",_kisan_drop_click)
        self.kisan_drop.bind("<Return>",lambda e:(
            _kisan_select_value(self.kisan_drop.get(self.kisan_drop.curselection()[0]))
            if self.kisan_drop.curselection() else None,"break")[-1])

        def _kisan_enter(e):
            # If dropdown is open with a highlighted suggestion, pick it
            if self._kisan_drop_visible:
                cur=self.kisan_drop.curselection()
                if cur:
                    _kisan_select_value(self.kisan_drop.get(cur[0]))
                    return "break"
            typed=self.kisan_cb.get().strip()
            # exact match (case-insensitive) wins
            exact=next((x for x in self.kisan_list if x.lower()==typed.lower() or x.split(",")[0].strip().lower()==typed.lower()),None)
            partial=[x for x in self.kisan_list if x.lower().startswith(typed.lower())] if typed else []
            if exact:
                _kisan_select_value(exact)
            elif partial:
                _kisan_select_value(partial[0])
            elif typed:
                _kisan_hide_drop()
                # not found -> open quick party master
                def _added(name,code):
                    disp=f"{name}, ."
                    self._refs()
                    self.v["kisan"].set(disp)
                    self.kisan_cb.selection_clear(); self.kisan_cb.icursor("end")
                    self.vyapari_cb.focus()
                    self.vyapari_cb.selection_range(0,"end")
                QuickPartyDialog(self,"Farmer",typed,_added)
            return "break"
        self.kisan_cb.bind("<Return>",_kisan_enter)
        def _kisan_focusout(e):
            def _check():
                if self.focus_get() in (self.kisan_drop, self._kisan_drop_frame): return
                _kisan_hide_drop()
                typed=self.kisan_cb.get().strip()
                if typed and typed not in self.kisan_list:
                    self.v["kisan"].set("")
            self.after(200, _check)
        self.kisan_cb.bind("<FocusOut>", _kisan_focusout)
        self.kisan_cb.bind("<Escape>",lambda e:(_kisan_hide_drop(),None)[-1])
        tk.Button(top,text="-",command=lambda *_:self.v["kisan"].set(""),width=2,font=FN,bg=KL,fg=KB,relief="flat").grid(row=1,column=5,padx=1)

        # Row 2: Vyapari
        klbl(top,"Vyapari").grid(row=2,column=0,sticky="e",padx=3,pady=2)
        _vyapari_frame=tk.Frame(top,bg=BG); _vyapari_frame.grid(row=2,column=1,columnspan=5,sticky="w",padx=2)
        self.vyapari_cb=tk.Entry(_vyapari_frame,textvariable=self.v["vyapari"],width=42,font=FN)
        self.vyapari_cb.pack(side="left")
        _vyapari_arrow=tk.Button(_vyapari_frame,text="▼",font=("Tahoma",8),relief="flat",bg=BG,cursor="hand2",
                  command=lambda:(_vyapari_hide_drop() if self._vyapari_drop_visible else (_vyapari_show_drop(self.vyapari_list),self.vyapari_cb.focus())))
        _vyapari_arrow.pack(side="left")
        self.vyapari_cb.bind("<Button-1>",lambda e: self.after(10, lambda *_: (_vyapari_hide_drop() if self._vyapari_drop_visible else _vyapari_show_drop(self.vyapari_list))))

        # --- Custom search dropdown (Listbox+Scrollbar) so typing never loses focus ---
        self._vyapari_drop_frame=tk.Frame(self,bd=1,relief="solid",bg="#ffffff")
        self.vyapari_drop=tk.Listbox(self._vyapari_drop_frame,font=FN,bg="#ffffff",
                                     selectbackground="#3399ff",selectforeground="#ffffff",height=10,
                                     activestyle="none",bd=0,highlightthickness=0)
        _vyapari_sb=tk.Scrollbar(self._vyapari_drop_frame,orient="vertical",command=self.vyapari_drop.yview)
        self.vyapari_drop.configure(yscrollcommand=_vyapari_sb.set)
        _vyapari_sb.pack(side="right",fill="y")
        self.vyapari_drop.pack(side="left",fill="both",expand=True)
        self._vyapari_drop_visible=False

        def _vyapari_hide_drop():
            if self._vyapari_drop_visible:
                self._vyapari_drop_frame.place_forget()
                self._vyapari_drop_visible=False

        def _vyapari_show_drop(items):
            if not items:
                _vyapari_hide_drop(); return
            self.vyapari_drop.delete(0,"end")
            for it in items:
                self.vyapari_drop.insert("end",it)
            self.vyapari_drop.selection_clear(0,"end")
            self.vyapari_drop.selection_set(0)
            self.vyapari_drop.activate(0)
            x=_vyapari_frame.winfo_x()
            y=_vyapari_frame.winfo_y()+_vyapari_frame.winfo_height()
            w=_vyapari_frame.winfo_width()
            self.vyapari_drop.configure(width=0,height=10)
            self._vyapari_drop_frame.place(in_=top,x=x,y=y,width=w)
            self._vyapari_drop_frame.lift()
            self._vyapari_drop_visible=True

        def _vyapari_select_value(disp):
            self.v["vyapari"].set(disp)
            _vyapari_hide_drop()
            self.vyapari_cb.selection_clear(); self.vyapari_cb.icursor("end")
            # Check duplicate bill for this vyapari on the current date
            vc = self.vyapari_map.get(disp)
            if vc:
                try:
                    parsed = parse_date(self.v["trn_date"].get().strip())
                    conn = get_db()
                    exists = conn.execute(
                        "SELECT 1 FROM vyapari_bills WHERE vyapari_code=? AND bill_date=? LIMIT 1",
                        (vc, parsed)).fetchone()
                    conn.close()
                    if exists:
                        self.bell()
                        messagebox.showwarning("Already Billed",
                            f"Vyapari bill already created for\n'{disp.rstrip(', .')}'\non {self.v['trn_date'].get()}.",
                            parent=self)
                        self.v["vyapari"].set("")
                        return
                except Exception:
                    pass
            self.rate_entry.focus()
            self.rate_entry.selection_range(0,"end")

        def _vyapari_key(e):
            if e.keysym in ("Down","Up"): return "break"
            if e.keysym in ("Return","Escape","Tab","Left","Right",
                            "Shift_L","Shift_R","Control_L","Control_R"): return
            typed=self.vyapari_cb.get()
            if typed:
                filtered=[x for x in self.vyapari_list if x.lower().startswith(typed.lower())]
                if filtered:
                    _vyapari_show_drop(filtered)
                else:
                    _vyapari_hide_drop()
            else:
                _vyapari_show_drop(self.vyapari_list)
        self.vyapari_cb.bind("<KeyRelease>",_vyapari_key)
        def _vyapari_keypress(e):
            if e.keysym=="Down":
                if not self._vyapari_drop_visible:
                    _vyapari_show_drop(self.vyapari_list)
                else:
                    cur=self.vyapari_drop.curselection()
                    i=(cur[0]+1) if cur else 0
                    if i<self.vyapari_drop.size():
                        self.vyapari_drop.selection_clear(0,"end")
                        self.vyapari_drop.selection_set(i); self.vyapari_drop.activate(i)
                        self.vyapari_drop.see(i)
                return "break"
            if e.keysym=="Up":
                if self._vyapari_drop_visible:
                    cur=self.vyapari_drop.curselection()
                    i=(cur[0]-1) if cur else 0
                    if i>=0:
                        self.vyapari_drop.selection_clear(0,"end")
                        self.vyapari_drop.selection_set(i); self.vyapari_drop.activate(i)
                        self.vyapari_drop.see(i)
                return "break"
        self.vyapari_cb.bind("<KeyPress>", _vyapari_keypress)

        def _vyapari_drop_click(e):
            idx=self.vyapari_drop.nearest(e.y)
            if idx>=0:
                _vyapari_select_value(self.vyapari_drop.get(idx))
            return "break"
        self.vyapari_drop.bind("<Button-1>",_vyapari_drop_click)
        self.vyapari_drop.bind("<Return>",lambda e:(
            _vyapari_select_value(self.vyapari_drop.get(self.vyapari_drop.curselection()[0]))
            if self.vyapari_drop.curselection() else None,"break")[-1])

        def _vyapari_enter(e):
            if self._vyapari_drop_visible:
                cur=self.vyapari_drop.curselection()
                if cur:
                    _vyapari_select_value(self.vyapari_drop.get(cur[0]))
                    return "break"
            typed=self.vyapari_cb.get().strip()
            exact=next((x for x in self.vyapari_list if x.lower()==typed.lower() or x.split(",")[0].strip().lower()==typed.lower()),None)
            partial=[x for x in self.vyapari_list if x.lower().startswith(typed.lower())] if typed else []
            if exact:
                _vyapari_select_value(exact)
            elif partial:
                _vyapari_select_value(partial[0])
            elif typed:
                _vyapari_hide_drop()
                def _added(name,code):
                    disp=f"{name}, ."
                    self._refs()
                    self.v["vyapari"].set(disp)
                    self.vyapari_cb.selection_clear(); self.vyapari_cb.icursor("end")
                    self.rate_entry.focus()
                    self.rate_entry.selection_range(0,"end")
                QuickPartyDialog(self,"Merchant",typed,_added)
            return "break"
        self.vyapari_cb.bind("<Return>",_vyapari_enter)
        def _vyapari_focusout(e):
            def _check():
                if self.focus_get() in (self.vyapari_drop, self._vyapari_drop_frame): return
                _vyapari_hide_drop()
                typed=self.vyapari_cb.get().strip()
                if typed and typed not in self.vyapari_list:
                    self.v["vyapari"].set("")
            self.after(200, _check)
        self.vyapari_cb.bind("<FocusOut>", _vyapari_focusout)
        self.vyapari_cb.bind("<Escape>",lambda e:(_vyapari_hide_drop(),None)[-1])

        def _global_click(e):
            w = e.widget
            kisan_widgets = {self.kisan_cb, self.kisan_drop, self._kisan_drop_frame, _kisan_frame, _kisan_arrow}
            vyapari_widgets = {self.vyapari_cb, self.vyapari_drop, self._vyapari_drop_frame, _vyapari_frame, _vyapari_arrow}
            if w not in kisan_widgets:
                _kisan_hide_drop()
            if w not in vyapari_widgets:
                _vyapari_hide_drop()
        self.bind("<Button-1>", _global_click, add=True)

        tk.Button(top,text="-",command=lambda *_:self.v["vyapari"].set(""),width=2,font=FN,bg=KL,fg=KB,relief="flat").grid(row=2,column=5,padx=1)

        # Row 3: Rate
        klbl(top,"Rate").grid(row=3,column=0,sticky="e",padx=3,pady=2)
        self.rate_entry=fld(top,self.v["rate"],w=12); self.rate_entry.grid(row=3,column=1,sticky="w",padx=2)
        self.rate_entry.bind("<FocusOut>",lambda e:self._calc())
        self.rate_entry.bind("<Return>",lambda e:(self._calc(), self.wt_entry.focus()))
        self.rate_entry.bind("<KeyRelease>",lambda e:self._calc())

        # Bag input row — dark header strip + input row (same frame/grid for alignment)
        bfr_wrap=tk.Frame(main,bg=KB,bd=1,relief="flat"); bfr_wrap.pack(fill="x",pady=(4,2))
        bfr=tk.Frame(bfr_wrap,bg=KL); bfr.pack(fill="x",padx=2,pady=2)

        # Header labels — row 0, blue background like toolbar
        for ci, htxt in enumerate(["Sr.","Weight","Bag Type","Bag Rate"]):
            tk.Label(bfr,text=htxt,bg=BLUE,fg="#ffffff",font=FN_B).grid(row=0,column=ci,sticky="ew",padx=1,pady=(2,0))

        # Sr. counter label
        self.sr_lbl=tk.Label(bfr,text="01",bg=KL,fg=KB,font=FN_B,width=3)
        self.sr_lbl.grid(row=1,column=0,padx=(4,2),sticky="w",pady=(0,2))

        # Weight entry
        self.wt_entry=fld(bfr,self.v["weight"],w=7)
        self.wt_entry.grid(row=1,column=1,sticky="w",padx=4,pady=(0,2))
        self.wt_entry.bind("<Return>",lambda e:self._enter_weight())
        # Bag Type combobox
        self.bag_cb=ttk.Combobox(bfr,textvariable=self.v["bag"],values=self.bag_list,width=14,font=FN,state="readonly")
        self.bag_cb.grid(row=1,column=2,sticky="w",padx=4,pady=(0,2))
        self.bag_cb.bind("<Button-1>",lambda e:self.bag_cb.event_generate('<Down>'))
        def _bag_up(e):
            last=len(self.bag_list)-1
            if last<0: return "break"
            _bag_set_item(last)
            try: self.bag_cb.tk.call('ttk::combobox::Post', self.bag_cb)
            except: pass
            return "break"
        def _bag_down(e):
            if not self.bag_list: return "break"
            _bag_set_item(0)
            try: self.bag_cb.tk.call('ttk::combobox::Post', self.bag_cb)
            except: pass
            return "break"
        self.bag_cb.bind("<Up>", _bag_up)
        self.bag_cb.bind("<Down>", _bag_down)
        self.bag_cb.bind("<<ComboboxSelected>>",lambda e:(
            self.bag_cb.selection_clear(),
            self.bag_cb.icursor("end"),
            self._bag_sel()))
        self.bag_cb.bind("<Return>",lambda e:self._enter_bag())
        # Keypress typeahead: open dropdown, navigate by first letter
        def _bag_set_item(i):
            self.bag_cb.current(i)
            try:
                popdown=self.bag_cb.tk.eval(f'ttk::combobox::PopdownWindow {self.bag_cb}')
                lb=str(popdown)+'.f.l'
                self.bag_cb.tk.call(lb,'selection','clear',0,'end')
                self.bag_cb.tk.call(lb,'selection','set',i)
                self.bag_cb.tk.call(lb,'see',i)
            except: pass
        def _bag_is_open():
            try:
                pw=self.bag_cb.tk.eval(f'ttk::combobox::PopdownWindow {self.bag_cb}')
                return pw and str(self.bag_cb.tk.call('winfo','ismapped',pw))=='1'
            except: return False
        def _bag_noactivate():
            """Prevent the popdown Toplevel from stealing focus on Windows."""
            try:
                import ctypes, sys as _sys
                if _sys.platform!='win32': return
                pw=self.bag_cb.tk.eval(f'ttk::combobox::PopdownWindow {self.bag_cb}')
                if not pw: return
                raw=self.bag_cb.tk.call('winfo','id',pw)
                hwnd=int(str(raw),0) if str(raw).startswith('0x') else int(str(raw))
                parent=ctypes.windll.user32.GetParent(hwnd)
                if parent: hwnd=parent
                GWL_EXSTYLE=-20; WS_EX_NOACTIVATE=0x08000000
                s=ctypes.windll.user32.GetWindowLongW(hwnd,GWL_EXSTYLE)
                ctypes.windll.user32.SetWindowLongW(hwnd,GWL_EXSTYLE,s|WS_EX_NOACTIVATE)
            except: pass
        def _bag_typeahead(ch):
            if not ch or not ch.isprintable(): return
            matches=[i for i,v in enumerate(self.bag_list) if v.upper().startswith(ch.upper())]
            if not matches: return
            cur=self.bag_cb.current()
            nxt=matches[(matches.index(cur)+1)%len(matches)] if cur in matches else matches[0]
            _bag_set_item(nxt)
            if not _bag_is_open():
                try: self.bag_cb.tk.call('ttk::combobox::Post', self.bag_cb)
                except: pass
                _bag_noactivate()
            self.after_idle(lambda *_: self.bag_cb.focus_set())
        def _bag_cb_key(e):
            if e.char and e.char.isprintable():
                _bag_typeahead(e.char); return "break"
        self.bag_cb.bind('<KeyPress>', _bag_cb_key, add=True)
        self.v["bag"].trace_add("write",
            lambda *_: setattr(KisanBill,"_sticky_bag",self.v["bag"].get()) if self.v["bag"].get() and not getattr(self,'_loading',False) else None)

        # Bag Rate — Label (not Entry), so it's truly unclickable, no cursor ever
        self.br_entry=tk.Label(bfr,textvariable=self.v["bag_rate"],width=8,font=FN,
                               bg="#e8e8e8",fg="#111111",relief="sunken",bd=1,anchor="w",padx=4)
        self.br_entry.grid(row=1,column=3,sticky="w",padx=4,pady=(0,2))

        # A and R buttons
        self._btn_add=tk.Button(bfr,text="A",command=self._add_bag,width=3,font=FN_B,
                  bg="#2e7d32",fg="white",cursor="hand2",relief="raised",bd=2); self._btn_add.grid(row=1,column=4,padx=4,pady=(0,2))
        self._btn_rem=tk.Button(bfr,text="R",command=self._remove_bag,width=3,font=FN_B,
                  bg="#c62828",fg="white",cursor="hand2",relief="raised",bd=2); self._btn_rem.grid(row=1,column=5,padx=2,pady=(0,2))

        # Split pane
        split=tk.Frame(main,bg=KL); split.pack(fill="both",expand=True,pady=2)
        split.columnconfigure(0,weight=3)
        split.columnconfigure(1,weight=2)
        split.rowconfigure(0,weight=1)
        left=tk.Frame(split,bg=KL); left.grid(row=0,column=0,sticky="nsew",padx=(0,6))
        right=tk.Frame(split,bg=KL); right.grid(row=0,column=1,sticky="nsew")

        # Bag grid — Sr. | Weight | BagType | Bag Rate
        self.bag_tbl=Table(left,("Sr.","Weight","Bag Type","Bag Rate"),
                           {"Sr.":40,"Weight":110,"Bag Type":160,"Bag Rate":100},height=3)
        self.bag_tbl._ODD_BG = BG
        self.bag_tbl._cv.config(bg=BG)
        self.bag_tbl.pack(fill="both",expand=True)

        # Bottom stats
        bot=tk.Frame(left,bg=KL); bot.pack(fill="x",pady=3)
        klbl(bot,"BAGS :").grid(row=0,column=0,sticky="w",padx=4)
        self.bags_lbl=tk.Label(bot,text="-",bg=KL,fg=KB,font=FN_B); self.bags_lbl.grid(row=0,column=1,sticky="w")
        klbl(bot,"LESS WG.").grid(row=0,column=2,sticky="e",padx=8)
        e_lw=fld(bot,self.v["less_wg"],w=8); e_lw.grid(row=0,column=3,sticky="w",padx=2)
        e_lw.bind("<FocusOut>",lambda e:self._calc())
        e_lw.bind("<KeyRelease>",lambda e:self._calc())
        self.e_lw=e_lw
        klbl(bot,"TOTAL WG.").grid(row=0,column=4,sticky="e",padx=4)
        fld(bot,self.v["total_wg"],w=8,readonly=True).grid(row=0,column=5,sticky="w",padx=2)
        klbl(bot,"WEIGHT :").grid(row=1,column=0,sticky="w",padx=4)
        self.weight_lbl=tk.Label(bot,text="-",bg=KL,fg=KB,font=FN_B); self.weight_lbl.grid(row=1,column=1,sticky="w")

        bot2=tk.Frame(left,bg=KL); bot2.pack(fill="x",pady=2)
        self._bot2_entries={}
        for i,(label,key,ro) in enumerate([("NET FACT.","net_fact",False),("NET WG.","net_wg",True),("C-C%","cc_pct",False),("C-L","cl_rate",False)]):
            klbl(bot2,label).grid(row=0,column=i*2,sticky="w",padx=3)
            e=fld(bot2,self.v[key],w=8,readonly=ro); e.grid(row=1,column=i*2,sticky="w",padx=3)
            if not ro:
                e.bind("<FocusOut>",lambda ev:self._calc())
                e.bind("<KeyRelease>",lambda ev:self._calc())
                self._bot2_entries[key]=e

        # Right amounts
        rf=tk.Frame(right,bg=KL,padx=8,pady=4); rf.pack(fill="both",expand=True)
        self._rf_entries={}
        for i,(label,key,ro) in enumerate([("AMOUNT","amount",True),("CC+CL","cc_cl",True),("T-AMOUNT","t_amount",True)]):
            klbl(rf,label,anchor="w").grid(row=i,column=0,sticky="w",padx=4,pady=2)
            e=fld(rf,self.v[key],w=12,readonly=ro); e.grid(row=i,column=1,sticky="w",padx=4,pady=2)
        tk.Checkbutton(rf,text="C-L\nBY\nNET",variable=self.cl_by_net,bg=KL,fg=KB,font=("Tahoma",7,"bold"),command=self._calc,justify="center").grid(row=1,column=2,sticky="w",padx=2)

        klbl(rf,"BHADA",anchor="w").grid(row=3,column=0,sticky="w",padx=4,pady=2)
        e_fr=fld(rf,self.v["freight"],w=12); e_fr.grid(row=3,column=1,sticky="w",padx=4,pady=2)
        e_fr.bind("<FocusOut>",lambda e:self._calc())
        e_fr.bind("<KeyRelease>",lambda e:self._calc())
        self._rf_entries["freight"]=e_fr
        self.e_fr=e_fr

        for i,(label,key) in enumerate([("ADVANCE","advance"),("OLD BAL.","old_bal")],start=4):
            klbl(rf,label,anchor="w").grid(row=i,column=0,sticky="w",padx=4,pady=2)
            e=fld(rf,self.v[key],w=12); e.grid(row=i,column=1,sticky="w",padx=4,pady=2)
            e.bind("<FocusOut>",lambda ev:self._calc())
            e.bind("<KeyRelease>",lambda ev:self._calc())
            self._rf_entries[key]=e

        klbl(rf,"KIRAYA",anchor="w").grid(row=6,column=0,sticky="w",padx=4,pady=2)
        krow=tk.Frame(rf,bg=KL); krow.grid(row=6,column=1,columnspan=3,sticky="w",pady=2)
        fld(krow,self.v["kiraya"],w=6,readonly=True).pack(side="left",padx=(0,0))
        tk.Label(krow,text="@",bg=KL,fg=KA,font=FN_B).pack(side="left",padx=1)
        e_kr=fld(krow,self.v["kiraya_rate"],w=5); e_kr.pack(side="left",padx=(0,0))
        e_kr.bind("<FocusOut>",lambda e:self._calc())
        e_kr.bind("<Return>",lambda e:self._calc())
        e_kr.bind("<KeyRelease>",lambda e:self._calc())
        self.e_kr=e_kr
        tk.Label(rf,text="NET AMT.",bg=KL,fg="#222222",font=("Tahoma",10,"bold"),padx=6,pady=2).grid(row=7,column=0,sticky="ew",padx=4,pady=4)
        tk.Entry(rf,textvariable=self.v["net_amt"],width=12,font=("Tahoma",10,"bold"),
                 bg=KA,fg="#cc0000",state="readonly",relief="flat").grid(row=7,column=1,sticky="w",padx=4,pady=4)

        # Enter-key navigation chain after bag entry:
        # Less Wg → Net Fact → C-C% → C-L → Bhada → Advance → Old Bal → Kiraya Rate
        _nf = self._bot2_entries.get("net_fact")
        _cc = self._bot2_entries.get("cc_pct")
        _cl = self._bot2_entries.get("cl_rate")
        _adv = self._rf_entries.get("advance")
        _ob  = self._rf_entries.get("old_bal")
        enter_nav([e_lw, _nf, _cc, _cl, e_fr, _adv, _ob, e_kr])
        # Tab-key navigation chain (independent of Enter chain):
        # Weight → Bag Type → A → R → Less Wg → NET FACT → CC% → CL → Bhada → Advance → Old Bal → Kiraya → Item
        _nf  = self._bot2_entries.get("net_fact")
        _cc  = self._bot2_entries.get("cc_pct")
        _cl  = self._bot2_entries.get("cl_rate")
        _adv = self._rf_entries.get("advance")
        _ob  = self._rf_entries.get("old_bal")

        def _tab_focus(w, select=True):
            def _do(e):
                w.focus_set()
                if select and hasattr(w, 'selection_range'):
                    w.selection_range(0, "end")
                return "break"
            return _do

        self.wt_entry.bind("<Tab>",   _tab_focus(self.bag_cb, select=False))
        self.bag_cb.bind("<Tab>",     _tab_focus(self._btn_add, select=False))
        self._btn_add.bind("<Tab>",   _tab_focus(self._btn_rem, select=False))
        self._btn_rem.bind("<Tab>",   _tab_focus(e_lw))
        e_lw.bind("<Tab>",            _tab_focus(_nf))
        _nf.bind("<Tab>",             _tab_focus(_cc))
        _cc.bind("<Tab>",             _tab_focus(_cl))
        _cl.bind("<Tab>",             _tab_focus(e_fr))
        e_fr.bind("<Tab>",            _tab_focus(_adv))
        _adv.bind("<Tab>",            _tab_focus(_ob))
        _ob.bind("<Tab>",             _tab_focus(e_kr))
        e_kr.bind("<Tab>",            _tab_focus(self.item_cb, select=False))
        self.item_cb.bind("<Tab>",    _tab_focus(self.kisan_cb, select=True))
        self.kisan_cb.bind("<Tab>",   _tab_focus(self.vyapari_cb, select=True))
        self.vyapari_cb.bind("<Tab>", _tab_focus(self.rate_entry, select=True))
        self.rate_entry.bind("<Tab>", _tab_focus(self.wt_entry, select=True))

        # Collect ALL user-editable input widgets for view/edit mode toggling
        self._input_widgets=[
            self.item_cb, self.kisan_cb, self.vyapari_cb,
            self.rate_entry, self.wt_entry, self.bag_cb, self.br_entry,
            e_lw, e_kr, e_fr,
        ] + list(self._bot2_entries.values()) + list(self._rf_entries.values())
        self._edit_mode=True
        self._new(focus_kisan=True)

    def _set_view_mode(self):
        """Lock all input fields after loading a bill — read-only view."""
        self._edit_mode=False
        for w in self._input_widgets:
            try:
                if isinstance(w,ttk.Combobox): w.config(state="disabled")
                else: w.config(state="readonly")
            except: pass
        self._btn_add.config(state="disabled")
        self._btn_rem.config(state="disabled")

    def _enter_edit_mode(self):
        """Unlock all input fields for editing."""
        if not self.current_id:
            messagebox.showinfo("","Load a bill first via Search.",parent=self); return
        self._edit_mode=True
        for w in self._input_widgets:
            try:
                if w is self.bag_cb or w is self.item_cb: w.config(state="readonly")
                elif isinstance(w,ttk.Combobox): w.config(state="normal")
                else: w.config(state="normal")
            except: pass
        try: self.wt_entry.config(bg=BG)
        except: pass
        self._btn_add.config(state="normal")
        self._btn_rem.config(state="normal")
        self.rate_entry.focus()

    def _bag_sel(self,e=None,auto_add=True):
        name=self.v["bag"].get()
        if name in self.bag_map:
            r = float(self.bag_map[name]["rate"])
            self.v["bag_rate"].set(str(int(r)) if r == int(r) else str(r))
        # rate is auto-filled; add immediately (only when selected via dropdown/click)
        if auto_add:
            self.after(50, lambda *_: self._add_bag())

    def _enter_weight(self):
        """Enter in weight field → add directly to list if bag type already chosen,
        otherwise move focus to bag type first."""
        if not self.v["weight"].get().strip(): return
        if self.v["bag"].get().strip():
            self._add_bag()
        else:
            self.bag_cb.focus(); self.bag_cb.event_generate('<Down>')

    def _enter_bag(self):
        """Enter in bag combobox → add bag (rate is auto-filled from bag type)."""
        self._add_bag()

    def _add_bag(self):
        wt  = self.v["weight"].get().strip()
        bag = self.v["bag"].get().strip()
        br  = self.v["bag_rate"].get().strip()
        if not wt:
            messagebox.showwarning("","Enter Weight first.",parent=self)
            self.wt_entry.focus(); return
        if not bag:
            messagebox.showwarning("","Select Bag Type.",parent=self)
            self.bag_cb.focus(); return
        try:
            wt_f=float(wt); br_f=float(br or 0)
        except:
            messagebox.showerror("Error","Invalid weight or rate.",parent=self); return
        self.bag_rows.append({"name":bag,"qty":wt_f,"rate":br_f})
        self._refresh_bag_table()
        # Clear weight only, keep bag type + rate for next entry
        self.v["weight"].set("")
        self._calc()
        try:
            import winsound; winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except: pass
        # Update Sr. counter and move focus back to weight
        self.sr_lbl.config(text=f"{len(self.bag_rows)+1:02d}")
        self.wt_entry.focus()

    def _remove_bag(self):
        idx=self.bag_tbl.selected_index()
        if idx is None:
            messagebox.showinfo("","Select a row to remove.",parent=self); return
        if not (0<=idx<len(self.bag_rows)): return
        # Confirmation dialog
        dlg=tk.Toplevel(self); dlg.title("Remove Record")
        dlg.resizable(False,False); dlg.grab_set(); dlg.transient(self)
        dlg.config(bg="#f5f5f5")
        # Header bar
        hdr=tk.Frame(dlg,bg="#c62828",height=6); hdr.pack(fill="x")
        # Icon + message
        mf=tk.Frame(dlg,bg="#f5f5f5",padx=24,pady=18); mf.pack(fill="x")
        tk.Label(mf,text="⚠",font=("Tahoma",22),bg="#f5f5f5",fg="#c62828").pack(side="left",padx=(0,12))
        tf=tk.Frame(mf,bg="#f5f5f5"); tf.pack(side="left")
        tk.Label(tf,text="Remove Record",font=("Tahoma",11,"bold"),bg="#f5f5f5",fg="#222",anchor="w").pack(anchor="w")
        tk.Label(tf,text="Are you sure you want to remove the\nselected record from the list?",
                 font=("Tahoma",10),bg="#f5f5f5",fg="#444",justify="left",anchor="w").pack(anchor="w",pady=(4,0))
        # Separator
        tk.Frame(dlg,bg="#ddd",height=1).pack(fill="x",padx=0)
        # Buttons
        bf=tk.Frame(dlg,bg="#f5f5f5",pady=14,padx=20); bf.pack(fill="x")
        result=[False]
        def _yes(): result[0]=True; dlg.destroy()
        def _no():  dlg.destroy()
        btn_no=tk.Button(bf,text="No  (Keep)",width=12,font=("Tahoma",10,"bold"),
                         bg="#2e7d32",fg="white",relief="flat",bd=0,
                         command=_no,cursor="hand2",padx=6,pady=5)
        btn_no.pack(side="right",padx=(8,0))
        btn_yes=tk.Button(bf,text="Yes  (Remove)",width=14,font=("Tahoma",10,"bold"),
                          bg="#c62828",fg="white",relief="flat",bd=0,
                          command=_yes,cursor="hand2",padx=6,pady=5)
        btn_yes.pack(side="right")
        # Keyboard nav
        btn_yes.bind("<Right>",lambda e: btn_no.focus_set())
        btn_no.bind("<Left>",lambda e: btn_yes.focus_set())
        btn_yes.bind("<Return>",lambda e: _yes())
        btn_no.bind("<Return>",lambda e: _no())
        dlg.bind("<Escape>",lambda e: _no())
        # Center over parent
        self.update_idletasks()
        px=self.winfo_rootx()+self.winfo_width()//2
        py=self.winfo_rooty()+self.winfo_height()//2
        dlg.update_idletasks()
        dlg.geometry(f"+{px-dlg.winfo_width()//2}+{py-dlg.winfo_height()//2}")
        btn_yes.focus_set()
        self.wait_window(dlg)
        if not result[0]: return
        try:
            import winsound; winsound.MessageBeep(winsound.MB_ICONERROR)
        except: pass
        # Delete row, put its weight in entry field
        row=self.bag_rows[idx]
        def fmt(v):
            v=float(v); return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        deleted_wt=fmt(row["qty"])
        del self.bag_rows[idx]
        self._refresh_bag_table(); self._calc()
        self.sr_lbl.config(text=f"{len(self.bag_rows)+1:02d}")
        self.v["weight"].set(deleted_wt)
        # Keep selection at same index; if deleted was last, select previous
        total=len(self.bag_rows)
        if total>0:
            new_sel=idx if idx<total else total-1
            self.bag_tbl._sel_idx=new_sel; self.bag_tbl._redraw()
        self.wt_entry.focus(); self.wt_entry.selection_range(0,"end")

    def _refresh_bag_table(self):
        def fmt(v):
            v = float(v)
            return str(int(v)) if v == int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        rows=[(f"{i+1:02d}", fmt(r["qty"]), r["name"], fmt(r["rate"]))
              for i,r in enumerate(self.bag_rows)]
        self.bag_tbl.load(rows)

    def _calc(self):
        try:
            def fmtv(v):
                v=float(v)
                return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
            total_wt=sum(r["qty"] for r in self.bag_rows); bags=len(self.bag_rows)
            self.bags_lbl.config(text=str(bags)); self.weight_lbl.config(text=fmtv(total_wt))
            less=float(self.v["less_wg"].get() or 0); tot_wg=total_wt-less
            self.v["total_wg"].set(f"{tot_wg:.3f}")
            nf=float(self.v["net_fact"].get() or 100)
            net_wg=(int(tot_wg*100/nf*1000)/1000) if nf else 0
            self.v["net_wg"].set(f"{net_wg:.3f}")
            rate=float(self.v["rate"].get() or 0)
            rate_per_kg=rate/100  # 5000 entered = Rs.50 per kg
            amount=round(tot_wg*rate_per_kg/nf*100,2) if nf else 0; self.v["amount"].set(fmtv(amount))
            cc_pct=float(self.v["cc_pct"].get() or 0)
            cl_r=float(self.v["cl_rate"].get() or 0)
            cc=round(amount*cc_pct/100,2)
            cl_base=net_wg if self.cl_by_net.get() else tot_wg
            cl=round(cl_base*cl_r/100,2)
            # Save cc_pct and cl_rate persistently (change 11)
            self.cc_pct=cc_pct; self.cl_rate=cl_r
            cc_cl=round(cc+cl,2); self.v["cc_cl"].set(fmtv(cc_cl) if cc_cl else "")
            t_amount=round(amount-cc_cl,2); self.v["t_amount"].set(fmtv(t_amount))
            old_bal=float(self.v["old_bal"].get() or 0); advance=float(self.v["advance"].get() or 0)
            kr_rate=float(self.v["kiraya_rate"].get() or 0)
            total_wg=float(self.v["total_wg"].get() or 0)
            kiraya=round(kr_rate / 100 * total_wg, 2)
            self.v["kiraya"].set(fmtv(kiraya))
            freight=float(self.v["freight"].get() or 0)
            net=round(t_amount-old_bal-advance-kiraya-freight,2)
            self.v["net_amt"].set(f"{int(net)}.00")
        except: pass

    def _refresh_data(self):
        """Re-fetch kisan, vyapari, and item lists from DB and update dropdowns."""
        self._refs()
        self.item_cb.configure(values=self.item_list, state="readonly")

    def _new(self, focus_kisan=False):
        _saved_date = KisanBill._sticky_date   # snapshot before bulk-clear wipes it
        _saved_bag  = KisanBill._sticky_bag    # snapshot before bulk-clear wipes it
        self.bag_rows=[]; self._refresh_bag_table()
        for k in self.v: self.v[k].set("")
        self.v["trn_no"].set(next_no("kisan_bills","trn_no"))
        self.v["trn_date"].set(_saved_date or date.today().strftime("%d-%m-%Y"))
        if _saved_bag and _saved_bag in self.bag_list:
            self.v["bag"].set(_saved_bag)
            self._bag_sel(auto_add=False)
        def _fmt_init(v):
            v=float(v)
            return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        _dot_rates = self.item_rates.get(".", (5.0, 20.0, 105.0))
        self.v["net_fact"].set(_fmt_init(_dot_rates[2]))
        self.v["cc_pct"].set(_fmt_init(_dot_rates[0])); self.v["cl_rate"].set(_fmt_init(_dot_rates[1]))
        self.v["total_wg"].set("0.000"); self.v["kiraya_rate"].set("0")
        self.cl_by_net.set(0); self.bags_lbl.config(text="-"); self.weight_lbl.config(text="-")
        self.sr_lbl.config(text="01")
        self.current_id=None
        if hasattr(self,'_saved_time_lbl'): self._saved_time_lbl.config(text="")
        # Unlock all fields for new entry
        if hasattr(self,'_input_widgets'):
            for w in self._input_widgets:
                try:
                    if w is self.bag_cb: w.config(state="readonly")
                    elif isinstance(w,ttk.Combobox): w.config(state="normal")
                    else: w.config(state="normal")
                except: pass
        if hasattr(self,'_btn_add'):
            self._btn_add.config(state="normal"); self._btn_rem.config(state="normal")
        self._edit_mode=True
        # Default item to "."
        if "." in self.item_list:
            self.v["item"].set(".")
        elif self.item_list:
            self.v["item"].set(self.item_list[0])
        # Focus: kisan on initial window open, item field after save→new
        if focus_kisan:
            self.after(50, lambda *_: (self.kisan_cb.focus(), self.kisan_cb.icursor("end")))
        else:
            self.item_cb.focus()

    def _resolve(self,val,mapping):
        if val in mapping: return mapping[val]
        vl=val.lower()
        for k,v in mapping.items():
            if vl in k.lower(): return v
        return None

    def _save(self):
        if getattr(self, '_saving', False): return
        self._saving = True
        self._save_inner()
        self.after(300, lambda *_: setattr(self, '_saving', False))

    def _save_inner(self):
        kc=self.kisan_map.get(self.v["kisan"].get())
        vc=self.vyapari_map.get(self.v["vyapari"].get())
        if not kc: messagebox.showerror("Error","Kisan name is required. Please select a valid Kisan.",parent=self); self.kisan_cb.focus(); return
        if not vc: messagebox.showerror("Error","Vyapari name is required. Please select a valid Vyapari.",parent=self); self.vyapari_cb.focus(); return
        if not self.bag_rows: messagebox.showerror("Error","Add at least one bag entry.",parent=self); return
        try:
            rate=float(self.v["rate"].get() or 0)
            total_wt=sum(r["qty"] for r in self.bag_rows)
            less=float(self.v["less_wg"].get() or 0); tot_wg=total_wt-less
            nf=float(self.v["net_fact"].get() or 100); net_wg=(int(tot_wg*100/nf*1000)/1000) if nf else 0
            cc_pct=float(self.v["cc_pct"].get() or 0); cl_r=float(self.v["cl_rate"].get() or 0)
            rate_per_kg=rate/100  # 5000 entered = Rs.50 per kg
            amount=round(tot_wg*rate_per_kg/nf*100,2) if nf else 0; cc=round(amount*cc_pct/100,2)
            cl_base=net_wg if self.cl_by_net.get() else tot_wg; cl=round(cl_base*cl_r/100,2)
            cc_cl=round(cc+cl,2); t_amount=round(amount-cc_cl,2)
            old_bal=float(self.v["old_bal"].get() or 0); advance=float(self.v["advance"].get() or 0)
            kr_rate=float(self.v["kiraya_rate"].get() or 0)
            kiraya=round(kr_rate / 100 * tot_wg, 2)
            freight=float(self.v["freight"].get() or 0)
            net=round(t_amount-old_bal-advance-kiraya-freight,2)
            ic=self.item_map.get(self.v["item"].get(),"")
            td=parse_date(self.v["trn_date"].get())
        except Exception as e: messagebox.showerror("Error",str(e),parent=self); return
        if not (SESSION_DATE_FROM <= td <= SESSION_DATE_TO):
            messagebox.showerror("Invalid Date","Invalid Date, Contact The Administration , Session Expired",parent=self)
            return
        from datetime import datetime as _dt
        conn=get_db()
        try:
            trn_no=self.v["trn_no"].get()
            if self.current_id:
                conn.execute("""UPDATE kisan_bills SET trn_date=?,kisan_code=?,vyapari_code=?,item_code=?,
                    rate=?,total_bags=?,total_weight=?,less_wg=?,total_wg=?,net_fact=?,net_wg=?,
                    cc_pct=?,cl_rate=?,cc_cl=?,amount=?,t_amount=?,old_bal=?,advance=?,
                    kiraya=?,kiraya_rate=?,freight=?,net_amt=?,cl_by_net=? WHERE id=?""",
                    (td,kc,vc,ic,rate,len(self.bag_rows),total_wt,less,tot_wg,nf,net_wg,
                     cc_pct,cl_r,cc_cl,amount,t_amount,old_bal,advance,kiraya,kr_rate,freight,net,
                     self.cl_by_net.get(),self.current_id))
                conn.execute("DELETE FROM kisan_bill_bags WHERE bill_id=?",(self.current_id,))
                bid=self.current_id
            else:
                _saved_time = _dt.now().strftime("%I:%M:%S %p")
                self._last_saved_time = _saved_time
                cur=conn.execute("""INSERT INTO kisan_bills (trn_no,trn_date,kisan_code,vyapari_code,item_code,
                    rate,total_bags,total_weight,less_wg,total_wg,net_fact,net_wg,cc_pct,cl_rate,cc_cl,
                    amount,t_amount,old_bal,advance,kiraya,kiraya_rate,freight,net_amt,cl_by_net,created_by,saved_time)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (trn_no,td,kc,vc,ic,rate,len(self.bag_rows),total_wt,less,tot_wg,nf,net_wg,
                     cc_pct,cl_r,cc_cl,amount,t_amount,old_bal,advance,kiraya,kr_rate,freight,net,
                     self.cl_by_net.get(),self.master.current_user,_saved_time))
                bid=cur.lastrowid; self.current_id=bid
            for br in self.bag_rows:
                conn.execute("INSERT INTO kisan_bill_bags (bill_id,bag_type,qty,bag_rate) VALUES (?,?,?,?)",
                             (bid,br["name"],br["qty"],br["rate"]))
            conn.commit()
            ans=messagebox.askyesno("Saved",f"Kisan Bill {trn_no} saved!\nNet Amount: Rs.{net:.0f}\n\nPrint bill now?",parent=self)
            if ans:
                _raw_print_text(self, self._build_receipt_text(thermal=False), "KisanBill", big_font=True)
            self._new(focus_kisan=True)
        except Exception as e: messagebox.showerror("Error",str(e),parent=self)
        finally: conn.close()

    def _delete(self):
        if not self.current_id: messagebox.showinfo("","Load a bill first.",parent=self); return
        if messagebox.askyesno("Confirm","Delete this Kisan Bill?",parent=self):
            conn=get_db()
            conn.execute("DELETE FROM kisan_bill_bags WHERE bill_id=?",(self.current_id,))
            conn.execute("DELETE FROM kisan_bills WHERE id=?",(self.current_id,))
            conn.commit(); conn.close(); self._new()

    def _search(self):
        if hasattr(self,"_search_win") and self._search_win.winfo_exists():
            self._search_win.lift(); self._search_win.focus_force(); return
        self._search_win=SearchKisanBill(self,self._load_bill)

    def _build_receipt_for_id(self, bill_id):
        """Build receipt text for a bill by ID without changing UI state."""
        conn=get_db()
        b=conn.execute("""SELECT kb.*,p1.name as kname,p2.name as vname,i.name as iname
            FROM kisan_bills kb
            LEFT JOIN parties p1 ON kb.kisan_code=p1.code
            LEFT JOIN parties p2 ON kb.vyapari_code=p2.code
            LEFT JOIN items i ON kb.item_code=i.code
            WHERE kb.id=?""",(bill_id,)).fetchone()
        bags=conn.execute("SELECT * FROM kisan_bill_bags WHERE bill_id=? ORDER BY id",(bill_id,)).fetchall()
        conn.close()
        if not b: return None
        W=42; SEP="─"*W; SEP2="═"*W; INDENT="   "
        def fmt_n(v):
            try: v=float(v)
            except: return str(v)
            neg=v<0; av=abs(v)
            s=str(int(av)) if av==int(av) else f"{av:.2f}".rstrip("0").rstrip(".")
            return f"-{s}" if neg else s
        def drow(label,val,prefix=""):
            s=prefix+(val if isinstance(val,str) else fmt_n(val))
            lbl_w=max(len(label),9); val_w=W-lbl_w-2
            return f"{label:<{lbl_w}}: {s:>{val_w}}"
        _now=b["saved_time"] if b["saved_time"] else ""
        total_bags=len(bags); total_wt=sum(float(r["qty"] or 0) for r in bags)
        net_wg=float(b["net_wg"] or 0); rate=float(b["rate"] or 0)
        amount=float(b["amount"] or 0); cc_cl=float(b["cc_cl"] or 0)
        net_amt=float(b["net_amt"] or 0); old_bal=float(b["old_bal"] or 0)
        advance=float(b["advance"] or 0); kiraya=float(b["kiraya"] or 0)
        kiraya_rate=float(b["kiraya_rate"] or 0); freight=float(b["freight"] or 0)
        trn_date=fmt_date(b["trn_date"]); trn_no=b["trn_no"]
        kname=(b["kname"] or "").replace(", .","").strip()
        item=b["iname"] or ""
        lines=[SEP,f"Date    : {trn_date}  |  {_now}",f"Bill No.: {trn_no}",
               f"Kisan   : {kname}",f"Item    : {item}",SEP,
               drow("Bags Qty",total_bags),drow("NET WG.",f"{net_wg:.3f}"),
               drow("Rate",rate),drow("Amount",amount)]
        if cc_cl: lines.append(f"{'-'+fmt_n(cc_cl):>{W}}")
        if freight or advance or old_bal or kiraya_rate: lines.append("")
        if freight: lines.append(drow("BHADA",freight,"-"))
        if advance: lines.append(drow("ADVANCE",advance,"-"))
        if old_bal: lines.append(drow("OLD BAL",old_bal,"-"))
        if kiraya_rate: lines.append(drow("KIRAYA",kiraya,"-"))
        lines+=[SEP,drow("Net Amount",f"{int(net_amt)}.00"),SEP2]
        return "\n".join(INDENT+l for l in lines)

    def _print_from_search(self, bill_ids, parent_win):
        """Print multiple bills from the search window."""
        parts=[]
        for bid in bill_ids:
            t=self._build_receipt_for_id(bid)
            if t: parts.append(t)
        if not parts: return
        combined=("\n\n"+"~"*42+"\n\n").join(parts)
        self._do_print_text(combined, parent_win)

    def _do_print_text(self, bill_text, parent=None):
        if parent is None: parent=self
        title="Kisan Bill"
        win=tk.Toplevel(parent); win.title(title)
        win.configure(bg=WHITE); win.geometry("520x520"); win.resizable(True,True)
        hf=tk.Frame(win,bg=BLUE,pady=4); hf.pack(fill="x")
        tk.Label(hf,text=title.upper(),bg=BLUE,fg=WHITE,font=("Courier New",10,"bold")).pack()
        _sf=tk.Frame(win,bg=WHITE); _sf.pack(fill="both",expand=True)
        _sb=tk.Scrollbar(_sf,orient="vertical"); _sb.pack(side="right",fill="y")
        _tx=tk.Text(_sf,font=("Courier New",10),bg=WHITE,padx=10,pady=8,relief="flat",
                    width=46,yscrollcommand=_sb.set,wrap="none")
        _tx.pack(side="left",fill="both",expand=True)
        _sb.config(command=_tx.yview)
        _tx.insert("1.0",bill_text); _tx.config(state="disabled")
        bf=tk.Frame(win,bg="#f0f0f0",pady=6); bf.pack(fill="x")
        tk.Button(bf,text="System Print",command=lambda *_:_html_system_print(bill_text,title,get_company().get("name","")),
                  bg="#00796B",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=8,cursor="hand2").pack(side="left",padx=4)
        tk.Button(bf,text="Direct Print",command=lambda *_:_do_escpos(win,bill_text),
                  bg="#7B1FA2",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(bf,text="🖨 Print",command=lambda *_:_raw_print_text(win,bill_text,title),
                  bg="#2196F3",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(bf,text="✖ Close",command=win.destroy,
                  bg=BTN,fg="black",font=FN,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="right",padx=4)

    def _load_bill(self,bill_id):
        conn=get_db()
        b=conn.execute("SELECT kb.*,p1.name as kname,p2.name as vname FROM kisan_bills kb LEFT JOIN parties p1 ON kb.kisan_code=p1.code LEFT JOIN parties p2 ON kb.vyapari_code=p2.code WHERE kb.id=?",(bill_id,)).fetchone()
        bags=conn.execute("SELECT * FROM kisan_bill_bags WHERE bill_id=?",(bill_id,)).fetchall()
        conn.close()
        if not b: return
        self._loading = True
        self.current_id=b["id"]
        def _fmtv(v):
            try:
                v=float(v)
                return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
            except: return str(v)
        self.v["trn_no"].set(b["trn_no"]); self.v["trn_date"].set(fmt_date(b["trn_date"]))
        self.v["kisan"].set(f"{b['kname']}, ."); self.v["vyapari"].set(f"{b['vname']}, .")
        self.v["rate"].set(_fmtv(b["rate"])); self.v["less_wg"].set(_fmtv(b["less_wg"]))
        self.v["net_fact"].set(_fmtv(b["net_fact"])); self.v["cc_pct"].set(_fmtv(b["cc_pct"]))
        self.v["cl_rate"].set(_fmtv(b["cl_rate"])); self.v["old_bal"].set(_fmtv(b["old_bal"]))
        self.v["advance"].set(_fmtv(b["advance"])); self.v["kiraya_rate"].set(_fmtv(b["kiraya_rate"]))
        self.v["freight"].set(_fmtv(b["freight"])); self.cl_by_net.set(b["cl_by_net"])
        self.bag_rows=[{"name":r["bag_type"],"qty":r["qty"],"rate":r["bag_rate"]} for r in bags]
        self._refresh_bag_table()
        self.sr_lbl.config(text=f"{len(self.bag_rows)+1:02d}")
        self._calc()
        self._loading = False
        self._set_view_mode()
        if hasattr(self,'_saved_time_lbl'):
            st=b["saved_time"] or ""
            self._last_saved_time = st
            self._saved_time_lbl.config(text=f"Saved: {st}" if st else "")

    def _get_bill_data(self):
        comp=get_company()
        kname=self.v["kisan"].get().replace(", .","")
        vname=self.v["vyapari"].get().replace(", .","")
        return comp,kname,vname

    def _print(self):
        bill_text = self._build_receipt_text(thermal=False)
        def _direct(): _raw_print_text(self, bill_text, "KisanBill", big_font=True)
        def _html():   _html_system_print(bill_text, "Kisan Bill", get_company().get("name", COMP_NAME))
        _print_options_dialog(self, bill_text, _direct, _html)
    def _print_takpatti(self):
        bill_text = self._build_receipt_text(thermal=True)
        _raw_print_text(self, bill_text, "Takpatti")

    def _print_takpatti_pdf(self):
        try:
            import tempfile, os, subprocess, sys
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import portrait
            from reportlab.pdfgen import canvas as rl_canvas
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import Table, TableStyle

            comp, kname, vname = self._get_bill_data()
            kname_clean = kname.replace(", .", "").strip()
            trn_no  = self.v["trn_no"].get()
            trn_date = self.v["trn_date"].get()
            net_wg  = float(self.v["net_wg"].get() or 0)
            total_wt = sum(r["qty"] for r in self.bag_rows)

            def fw(v):
                f = float(v)
                s = f"{f:.2f}".rstrip("0").rstrip(".")
                return s

            PAGE_W = 80 * mm
            MARGIN = 4 * mm
            LINE_H = 5 * mm
            FONT   = "Helvetica"
            FONT_B = "Helvetica-Bold"
            FS     = 9

            n_bags = len(self.bag_rows)
            rows_count = 5 + n_bags + 5
            PAGE_H = max(rows_count * LINE_H + 20 * mm, 80 * mm)

            tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False,
                                              prefix=f"Takpatti_{trn_no}_")
            tmp.close()

            c = rl_canvas.Canvas(tmp.name, pagesize=(PAGE_W, PAGE_H))
            y = PAGE_H - MARGIN

            def sep(double=False):
                nonlocal y
                y -= 1*mm
                c.setLineWidth(1.5 if double else 0.5)
                c.line(MARGIN, y, PAGE_W - MARGIN, y)
                if double:
                    c.line(MARGIN, y - 1.5, PAGE_W - MARGIN, y - 1.5)
                    y -= 1.5
                y -= 1*mm

            def row(left, right="", bold=False):
                nonlocal y
                y -= LINE_H
                c.setFont(FONT_B if bold else FONT, FS)
                c.drawString(MARGIN, y, str(left))
                if right:
                    c.drawRightString(PAGE_W - MARGIN, y, str(right))

            sep()
            row(f"Trn. No. : {trn_no}")
            row(f"Kisan    : {kname_clean}")
            row(f"Date     : {trn_date}")
            sep()

            if self.bag_rows:
                y -= LINE_H
                c.setFont(FONT_B, FS)
                c.drawString(MARGIN, y, "Sr.")
                c.drawRightString(PAGE_W - MARGIN, y, "Weight")
                sep()
                for i, r in enumerate(self.bag_rows):
                    y -= LINE_H
                    c.setFont(FONT, FS)
                    c.drawString(MARGIN, y, str(i + 1))
                    c.drawRightString(PAGE_W - MARGIN, y, fw(r["qty"]))
                sep()
                row("Total Weight", fw(total_wt), bold=True)

            row("Net Weight", fw(net_wg), bold=True)
            sep(double=True)

            c.save()

            if sys.platform == "win32":
                os.startfile(tmp.name)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", tmp.name])
            else:
                subprocess.Popen(["xdg-open", tmp.name])

        except Exception as e:
            import traceback
            messagebox.showerror("PDF Error", traceback.format_exc(), parent=self)

    def _build_receipt_text(self, thermal=False):
        """Build receipt text matching the thermal slip in Image 2."""
        comp, kname, vname = self._get_bill_data()
        kname_clean = kname.replace(", .", "").strip()
        vname_clean = vname.replace(", .", "").strip()

        item_name   = self.v["item"].get()
        trn_no      = self.v["trn_no"].get()
        trn_date    = self.v["trn_date"].get()

        def fmt_n(v):
            """Smart number format: remove .0/.00, prefix - for negatives."""
            try:
                v = float(v)
            except:
                return str(v)
            neg = v < 0
            av = abs(v)
            if av == int(av):
                s = str(int(av))
            else:
                s = f"{av:.2f}".rstrip("0").rstrip(".")
            return f"-{s}" if neg else s

        W = 42
        SEP  = "─" * W
        SEP2 = "═" * W

        def rrow(label, val, skip_zero=False):
            n = fmt_n(val)
            if skip_zero and float(val) == 0:
                return None
            pad = W - len(label) - len(n)
            return label + " " * max(pad, 1) + n

        # ── KISAN BILL ────────────────────────────────────────────────
        total_bags  = len(self.bag_rows)
        total_wt    = sum(r["qty"] for r in self.bag_rows)
        net_wg      = float(self.v["net_wg"].get() or 0)
        rate_disp   = float(self.v["rate"].get() or 0)
        amount      = float(self.v["amount"].get() or 0)
        cc_cl       = float(self.v["cc_cl"].get() or 0)
        net_amt     = float(self.v["net_amt"].get() or 0)
        old_bal_p   = float(self.v["old_bal"].get() or 0)
        advance_p   = float(self.v["advance"].get() or 0)
        kiraya_p    = float(self.v["kiraya"].get() or 0)
        kiraya_rate_p = float(self.v["kiraya_rate"].get() or 0)
        freight_p   = float(self.v["freight"].get() or 0)

        def drow(label, val, prefix=""):
            """Right-align value at column W."""
            s = prefix + (val if isinstance(val, str) else fmt_n(val))
            lbl_w = max(len(label), 9)
            val_w = W - lbl_w - 2
            return f"{label:<{lbl_w}}: {s:>{val_w}}"

        _saved_time_ui = getattr(self, "_last_saved_time", "")
        lines = []
        lines.append(SEP)
        lines.append(f"Date    : {trn_date}  |  {_saved_time_ui}")
        lines.append("")
        lines.append(f"Bill No.: {trn_no}")
        lines.append("")
        lines.append(f"Kisan   : {kname_clean}")
        lines.append("")
        lines.append(f"Item    : {item_name}")
        lines.append("")
        lines.append(SEP)
        lines.append(drow("Bags Qty", total_bags))
        lines.append("")
        lines.append(drow("NET WG.", f"{net_wg:.3f}"))
        lines.append("")
        lines.append(drow("Rate", rate_disp))
        lines.append("")
        lines.append(drow("Amount", amount))
        lines.append("")
        if cc_cl:
            lines.append(f"{'-'+fmt_n(cc_cl):>{W}}")
            lines.append("")
        if freight_p:
            lines.append(drow("BHADA", freight_p, "-"))
            lines.append("")
        if advance_p:
            lines.append(drow("ADVANCE", advance_p, "-"))
            lines.append("")
        if old_bal_p:
            lines.append(drow("OLD BAL", old_bal_p, "-"))
            lines.append("")
        if kiraya_rate_p:
            lines.append(drow("KIRAYA", kiraya_p, "-"))
            lines.append("")
        lines.append(SEP)
        lines.append(drow("Net Amount", f"{int(net_amt)}.00"))
        lines.append(SEP2)

        INDENT = "   "   # 3-space left margin centres the 42-char block on 80mm paper
        if not thermal:
            return "\n".join(INDENT + l for l in lines)

        # ── TAKPATTI ──────────────────────────────────────────────────────
        def _wt(v):
            s = f"{float(v):.2f}".rstrip('0').rstrip('.')
            return s

        WT_COL = 12  # weight value right-aligned in this column
        tlines = []
        tlines.append(SEP)
        tlines.append(f"Date    : {trn_date}  |  {_saved_time_ui}")
        tlines.append("")
        tlines.append(f"Trn. No.: {trn_no}")
        tlines.append("")
        tlines.append(f"Kisan   : {kname_clean}")
        tlines.append("")
        tlines.append(f"Item    : {item_name}")
        tlines.append("")
        tlines.append(SEP)
        if self.bag_rows:
            tlines.append(f"{'Sr':^4}{'':>{W - 4 - WT_COL}}{'Weight':>{WT_COL}}")
            tlines.append("")
            tlines.append(SEP)
            for i, r in enumerate(self.bag_rows):
                tlines.append(f"{i+1:^4}{'':>{W - 4 - WT_COL}}{_wt(r['qty']):>{WT_COL}}")
                tlines.append("")
            tlines.append(SEP)
            tlines.append(f"{'Total Weight':<{W - WT_COL}}{_wt(total_wt):>{WT_COL}}")
            tlines.append("")
        tlines.append(f"{'Net Weight':<{W - WT_COL}}{_wt(net_wg):>{WT_COL}}")
        tlines.append(SEP2)
        tlines.append("")
        return "\n".join(INDENT + l for l in tlines)

    def _do_print(self, thermal=False):
        bill_text = self._build_receipt_text(thermal=thermal)
        title = "Kisan Bill - Takpatti" if thermal else "Kisan Bill"

        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=WHITE)
        win.geometry("520x520" if not thermal else "520x560")
        win.resizable(True, True)

        # Header bar
        hf = tk.Frame(win, bg=BLUE, pady=4)
        hf.pack(fill="x")
        tk.Label(hf, text=title.upper(), bg=BLUE, fg=WHITE,
                 font=("Courier New", 10, "bold")).pack()

        # Bill preview — monospaced, looks like thermal slip
        _sf = tk.Frame(win, bg=WHITE); _sf.pack(fill="both", expand=True)
        _sb = tk.Scrollbar(_sf, orient="vertical"); _sb.pack(side="right", fill="y")
        txt = tk.Text(_sf, font=("Courier New", 10), bg=WHITE, fg="black",
                      padx=10, pady=10, relief="flat", width=46,
                      yscrollcommand=_sb.set, wrap="none")
        txt.pack(side="left", fill="both", expand=True)
        _sb.config(command=txt.yview)
        txt.insert("1.0", bill_text)
        txt.config(state="disabled")

        # Buttons row
        bf = tk.Frame(win, bg="#f0f0f0", pady=6)
        bf.pack(fill="x")

        def save_txt():
            from tkinter import filedialog
            fname = filedialog.asksaveasfilename(
                parent=win, title="Save Bill",
                defaultextension=".txt",
                initialfile=f"KisanBill_{self.v['trn_no'].get()}.txt",
                filetypes=[("Text File", "*.txt"), ("All Files", "*.*")]
            )
            if fname:
                with open(fname, "w", encoding="utf-8") as f:
                    f.write(bill_text)
                messagebox.showinfo("Saved", f"Bill saved to:\n{fname}", parent=win)

        def print_bill():
            import tempfile, subprocess, sys
            tmp = tempfile.NamedTemporaryFile(
                mode='w', suffix='.txt', delete=False, encoding='utf-8',
                prefix=f"KisanBill_{self.v['trn_no'].get()}_"
            )
            tmp.write(bill_text); tmp.close()
            try:
                if sys.platform == "win32":
                    os.startfile(tmp.name, "print")
                else:
                    subprocess.Popen(["lp", tmp.name])
            except Exception as e:
                messagebox.showerror("Print Error",
                    f"Could not print.\nFile saved at:\n{tmp.name}\nOpen in Notepad (Ctrl+P to print).",
                    parent=win)

        def open_notepad():
            import tempfile, subprocess, sys
            tmp = tempfile.NamedTemporaryFile(
                mode='w', suffix='.txt', delete=False, encoding='utf-8',
                prefix=f"KisanBill_{self.v['trn_no'].get()}_"
            )
            tmp.write(bill_text); tmp.close()
            try:
                if sys.platform == "win32":
                    subprocess.Popen(["notepad.exe", tmp.name])
                else:
                    subprocess.Popen(["gedit", tmp.name])
            except:
                messagebox.showinfo("File Saved", f"Bill saved at:\n{tmp.name}", parent=win)

        tk.Button(bf, text="System Print",
                  command=lambda *_: _html_system_print(bill_text, title, get_company().get("name","")),
                  bg="#00796B", fg=WHITE, font=FN_B,
                  relief="raised", bd=2, padx=8, cursor="hand2").pack(side="left", padx=4)
        tk.Button(bf, text="Direct Print",
                  command=lambda *_: _do_escpos(win, bill_text),
                  bg="#7B1FA2", fg=WHITE, font=FN_B,
                  relief="raised", bd=2, padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="🖨  Print",
                  command=lambda *_: _raw_print_text(win, bill_text, title),
                  bg="#2196F3", fg=WHITE, font=FN_B,
                  relief="raised", bd=2, padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="💾  Save TXT",
                  command=save_txt,
                  bg="#4CAF50", fg=WHITE, font=FN_B,
                  relief="raised", bd=2, padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="📝  Notepad",
                  command=open_notepad,
                  bg="#FF9800", fg=WHITE, font=FN_B,
                  relief="raised", bd=2, padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="⚙ Printer",
                  command=lambda *_: _ask_printer_name(win),
                  bg="#607D8B", fg=WHITE, font=FN,
                  relief="raised", bd=2, padx=5, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="✖  Close",
                  command=win.destroy,
                  bg=BTN, fg="black", font=FN,
                  relief="raised", bd=2, padx=6, cursor="hand2").pack(side="right", padx=4)

    def _copy(self, win, text):
        win.clipboard_clear(); win.clipboard_append(text)
        messagebox.showinfo("Copied", "Copied! Paste in Notepad to print.", parent=win)


class SearchKisanBill(tk.Toplevel):
    def __init__(self,master,callback):
        self._kisan_win = master   # store KisanBill reference
        app_root = master.master
        super().__init__(app_root); self.callback=callback
        self.wm_transient(app_root)
        self.title("Search - Kisan Bill"); self.configure(bg=BG); self.geometry("800x420")
        master.bind("<Destroy>", lambda e: (self.destroy() if self.winfo_exists() else None) if e.widget is master else None, add=True)
        _setup_mini_bar(self,"Search - Kisan Bill")
        def _restore_minimize_btn(*_):
            try:
                import ctypes
                hwnd=ctypes.windll.user32.GetParent(self.winfo_id()) or self.winfo_id()
                GWL_STYLE=-16; WS_MINIMIZEBOX=0x00020000
                style=ctypes.windll.user32.GetWindowLongW(hwnd,GWL_STYLE)
                ctypes.windll.user32.SetWindowLongW(hwnd,GWL_STYLE,style|WS_MINIMIZEBOX)
                ctypes.windll.user32.SetWindowPos(hwnd,0,0,0,0,0,0x0001|0x0002|0x0004|0x0020)
            except: pass
        self.after(100, lambda *_: _restore_minimize_btn())
        ff=tk.Frame(self,bg=BG,padx=8,pady=4); ff.pack(fill="x")
        lbl(ff,"Date:").pack(side="left")
        self.dv=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        de=fld(ff,self.dv,w=14); de.pack(side="left",padx=4)
        attach_date_segments(de)
        de.bind("<Return>",lambda e:self._load())
        de.bind("<FocusOut>",lambda e:self._load(), add=True)
        btn(ff,"Search",self._load,w=8).pack(side="left",padx=4)
        btn(ff,"All",lambda *_:self._load(True),w=6).pack(side="left",padx=2)
        btn(ff,"Open / Edit",self._edit_selected,w=10,bg="#2196F3",fg=WHITE).pack(side="left",padx=8)
        btn(ff,"Delete",self._delete_selected,w=8,bg="#e53935",fg=WHITE).pack(side="left",padx=4)
        tk.Button(ff,text="↻",command=self._load,font=("Tahoma",10,"bold"),bg="#4CAF50",fg="white",
                  relief="flat",bd=0,cursor="hand2",padx=4,pady=1).pack(side="left",padx=4)
        btn(ff,"Print Selected",self._print_selected,w=13).pack(side="left",padx=4)
        btn(ff,"Print All",self._print_all,w=9).pack(side="left",padx=4)
        cols=("Trn No","Date","Kisan","Vyapari","Bags Qty","Rate","Net Wt","Net Amt")
        wids={"Trn No":72,"Date":85,"Kisan":150,"Vyapari":150,"Bags Qty":70,"Rate":70,"Net Wt":70,"Net Amt":75}
        self.tbl=Table(self,cols,wids,height=14,multiselect=True); self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_double(lambda e:self._edit_selected())
        self.tbl.tv.bind("<Return>",lambda e:self._edit_selected())
        self._rows=[]; self._load()

    def _load(self,all_dates=False):
        conn=get_db()
        if all_dates:
            rows=conn.execute("""SELECT kb.id,kb.trn_no,kb.trn_date,p1.name as kname,p2.name as vname,
                kb.total_bags,kb.rate,kb.net_wg,kb.net_amt
                FROM kisan_bills kb LEFT JOIN parties p1 ON kb.kisan_code=p1.code
                LEFT JOIN parties p2 ON kb.vyapari_code=p2.code ORDER BY kb.id DESC LIMIT 500""").fetchall()
        else:
            rows=conn.execute("""SELECT kb.id,kb.trn_no,kb.trn_date,p1.name as kname,p2.name as vname,
                kb.total_bags,kb.rate,kb.net_wg,kb.net_amt
                FROM kisan_bills kb LEFT JOIN parties p1 ON kb.kisan_code=p1.code
                LEFT JOIN parties p2 ON kb.vyapari_code=p2.code WHERE kb.trn_date=?
                ORDER BY kb.id DESC""",(parse_date(self.dv.get()),)).fetchall()
        conn.close()
        def fn(v): v=float(v); return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        self.tbl.load([(r["trn_no"],fmt_date(r["trn_date"]),r["kname"],r["vname"],
            r["total_bags"] or 0, fn(r['rate'] or 0), fn(r['net_wg']), str(int(round(float(r['net_amt'] or 0))))) for r in rows])
        self._rows=rows

    def _edit_selected(self):
        items=self.tbl.selected_items()
        if not items: messagebox.showinfo("","Select a bill first.",parent=self); return
        s=items[0]
        for r in self._rows:
            if str(r["trn_no"])==str(s[0]):
                self.callback(r["id"])
                # Beep + focus KisanBill
                try:
                    import winsound
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                except: pass
                try:
                    kb=self._kisan_win
                    kb.deiconify(); kb.lift(); kb.focus_force()
                except: pass
                return

    def _select(self):
        self._edit_selected()

    def _delete_selected(self):
        items=self.tbl.selected_items()
        if not items: messagebox.showinfo("","Select a bill to delete.",parent=self); return
        sel_trn_nos={str(s[0]) for s in items}
        ids=[r["id"] for r in self._rows if str(r["trn_no"]) in sel_trn_nos]
        if not ids: return
        label=", ".join(sel_trn_nos) if len(sel_trn_nos)<=3 else f"{len(sel_trn_nos)} bills"
        try: import winsound; winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except: pass
        if not messagebox.askyesno("Confirm Delete",f"Delete {label}?",parent=self): return
        conn=get_db()
        for bid in ids:
            conn.execute("DELETE FROM kisan_bill_bags WHERE bill_id=?",(bid,))
            conn.execute("DELETE FROM kisan_bills WHERE id=?",(bid,))
        conn.commit(); conn.close()
        try: import winsound; winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except: pass
        self._load()

    def _print_selected(self):
        items=self.tbl.selected_items()
        if not items: messagebox.showinfo("","Select at least one bill first.",parent=self); return
        sel_trn_nos={str(s[0]) for s in items}
        ids=[r["id"] for r in self._rows if str(r["trn_no"]) in sel_trn_nos]
        if ids: self._kisan_win._print_from_search(ids, self)

    def _print_all(self):
        if not self._rows: return
        self._kisan_win._print_from_search([r["id"] for r in self._rows], self)


# ══════════════════════════════════════════════════════════════════
#  VYAPARI BILL
# ══════════════════════════════════════════════════════════════════
class VyapariBill(Child):
    _sticky_date = None    # persists selected date across new bills in the same session
    VB_DARK  = "#10367D"   # toolbar colour (same as KisanBill)
    VB_LIGHT = "#EBEBEB"   # window background

    def __init__(self,master):
        super().__init__(master,"Vyapari Bill",920,560)
        if not self._child_ready: return
        self.centre()
        self.resizable(True,True)
        self.minsize(400, 300)
        self.configure(bg=self.VB_LIGHT)
        self.tb.configure(bg=self.VB_DARK)
        self.add_toolbar_btns([("New",self._new),("Save",self._save),
            ("Delete",self._delete),("Cancel",self._new),("Search",self._search),
            ("Edit",self._enter_edit_mode),("Print",self._print)])
        self.bind("<Destroy>", lambda e: setattr(VyapariBill, "_sticky_date", None) if e.widget is self else None)
        rb = tk.Button(self.tb, text="↻", command=self._refresh_data,
                       font=("Tahoma",10,"bold"), bg="#4CAF50", fg="white",
                       relief="flat", bd=0, cursor="hand2", padx=4, pady=1)
        rb.pack(side="left", padx=(4,2), pady=2)
        self._refs(); self._build(); self.current_id=None; self.linked_bills=[]
        self.after(100, lambda *_: _bind_alt_s(self, self._save))

    def _refs(self):
        conn=get_db()
        comp=conn.execute("SELECT * FROM company WHERE id=1").fetchone()
        self.net_fact=float(comp["net_fact"] or 105) if comp else 105
        self.cc_pct=float(comp["vyapari_cc_pct"] or 5.0) if comp else 5.0
        self.cl_rate=float(comp["vyapari_cl_rate"] or 10.0) if comp else 10.0
        # Store all merchants for fallback
        vyaparis=conn.execute("SELECT code,name FROM parties WHERE party_type='Merchant' AND active=1 ORDER BY name").fetchall()
        self.all_vyapari_map={f"{r['name']}, .":r["code"] for r in vyaparis}
        self.vyapari_map=dict(self.all_vyapari_map)
        self.vyapari_list=sorted(self.vyapari_map)
        conn.close()

    def _refresh_vyapari_by_date(self, event=None):
        """Reload vyapari list filtered to those who purchased on bill_date."""
        date_str = self.v["bill_date"].get().strip()
        try:
            parsed = parse_date(date_str)
        except:
            parsed = None
        conn = get_db()
        if parsed:
            rows = conn.execute(
                """SELECT DISTINCT p.code, p.name FROM kisan_bills kb
                   JOIN parties p ON kb.vyapari_code=p.code
                   WHERE kb.trn_date=? AND p.active=1
                   ORDER BY p.name""", (parsed,)).fetchall()
        else:
            rows = []
        conn.close()
        if rows:
            self.vyapari_map = {f"{r['name']}, .": r["code"] for r in rows}
        elif parsed:
            self.vyapari_map = {}
        else:
            self.vyapari_map = dict(self.all_vyapari_map)
        self.vyapari_list = sorted(self.vyapari_map)
        if hasattr(self, 'vcb'):
            self.vcb["values"] = self.vyapari_list

    def _build(self):
        main=tk.Frame(self,bg=BG); main.pack(fill="both",expand=True,padx=4,pady=2)
        main.rowconfigure(1,weight=1); main.columnconfigure(0,weight=1)
        top=tk.Frame(main,bg=BG); top.pack(fill="x",pady=2)
        top.columnconfigure(4,weight=1)  # let vyapari combobox row stretch
        self.v={k:tk.StringVar() for k in [
            "bill_no","bill_date","vyapari",
            "total_bags","bags_return","net_bags","total_wg","net_wg","net_fact",
            "amount","cc_amt_pct","cc_amt","cl_amt_pct","cl_amt",
            "vardana_rate","vardana","mandi_tax","other_charges","total_amt","less_amt","net_amt","narration","jaali_amt"]}
        self.cl_by_net=tk.IntVar(value=0)

        lbl(top,"Bill No.",font=("Tahoma",10)).grid(row=0,column=0,sticky="e",padx=3,pady=2)
        fld(top,self.v["bill_no"],w=10,readonly=True).grid(row=0,column=1,sticky="w",padx=2)
        lbl(top,"Bill Date",font=("Tahoma",10)).grid(row=0,column=2,sticky="e",padx=3)
        self._bill_date_entry = fld(top,self.v["bill_date"],w=12)
        self._bill_date_entry.grid(row=0,column=3,sticky="w",padx=2)
        self._saved_time_lbl=tk.Label(top,text="",bg=BG,fg="#C0000C",font=("Tahoma",8,"bold","italic"))
        self._saved_time_lbl.grid(row=0,column=4,sticky="w",padx=(12,2))
        attach_date_segments(self._bill_date_entry)
        self._bill_date_entry.bind("<FocusOut>", self._refresh_vyapari_by_date, add=True)
        self._bill_date_entry.bind("<Return>", lambda e: (self._refresh_vyapari_by_date(), self.vcb.focus()))
        self.v["bill_date"].trace_add("write",
            lambda *_: setattr(VyapariBill,"_sticky_date",self.v["bill_date"].get()) if self.v["bill_date"].get() and not getattr(self,'_loading',False) else None)
        lbl(top,"Vyapari",font=("Tahoma",10,"bold")).grid(row=1,column=0,sticky="e",padx=3,pady=2)
        self.vcb=ttk.Combobox(top,textvariable=self.v["vyapari"],values=self.vyapari_list,
                               width=36,font=FN,state="readonly",height=25)
        self.vcb.grid(row=1,column=1,columnspan=4,sticky="w",padx=2)
        # Open dropdown: inject ✓ prefix for billed vyaparis then post
        def _open_with_marks():
            billed = self._get_billed_codes()
            marked = ["✓ " + n if self.vyapari_map.get(n) in billed else n
                      for n in self.vyapari_list]
            self.vcb["values"] = marked
            self.tk.call('ttk::combobox::Post', str(self.vcb))
        self.vcb.bind("<Button-1>", lambda e: self.after(10, lambda *_: _open_with_marks()))
        # Restore plain values when dropdown closes
        def _restore_values(*_):
            self.vcb["values"] = self.vyapari_list
        self.vcb.bind("<<ComboboxClosed>>", lambda e: (self.after(10, lambda *_: _restore_values())))
        # Block all keyboard input — list-only selection
        self.vcb.bind("<Key>", lambda e: "break")
        # Cursor only blinks when the widget has keyboard focus — steal focus away immediately
        def _blur(*_):
            try: top.focus_set()
            except Exception: pass
        self.vcb.bind("<FocusIn>", lambda e: self.after(1, _blur))
        self.vcb.bind("<<ComboboxSelected>>", lambda e: (self._on_vyapari_selected(), self.after(10, lambda *_: _blur()), self.after(20, lambda *_: _restore_values())))

        self._refresh_vyapari_by_date()

        # ── Main split: left form | right kisan-detail panel ──────────
        split=tk.Frame(main,bg=BG); split.pack(fill="both",expand=True,pady=2)
        split.columnconfigure(0,weight=0)
        split.columnconfigure(1,weight=1)
        split.rowconfigure(0,weight=1)
        left=tk.Frame(split,bg=BG); left.grid(row=0,column=0,sticky="nws",padx=(40,4))
        right=tk.Frame(split,bg=BG); right.grid(row=0,column=1,sticky="nsew")

        # left uses grid for BOTH kbox (row 0) and form rows (rows 1-8) so that
        # columns are shared — this is the only reliable way to align the form's
        # AMOUNT value field with the table's Amt column above it.
        #
        # Column layout:
        #   col 0 — left field labels  (TOTAL BAGS etc.)
        #   col 1 — left field values
        #   col 2 — right field labels (AMOUNT etc.)
        #   col 3 — right field values ← aligns with kisan table "Amt" column
        #   col 4,5 — extra for CC/CL sub-content and NET AMT span

        VB_FN  = ("Tahoma", 10)
        VB_FNB = ("Tahoma", 10, "bold")
        self._vb_editable=[]

        # ── row 0: kisan bills box spanning all columns ───────────────
        kbox=tk.LabelFrame(left,text=" Kisan Bills ",bg=BG,fg=BLUE,font=FN_B,bd=2,relief="groove")
        kbox.grid(row=0,column=0,columnspan=6,sticky="ew",padx=2,pady=(2,4))
        cols1=("KTrnNo","QtyBags","Total Wg.","Rate","Amt")
        wids1={"KTrnNo":60,"QtyBags":48,"Total Wg.":60,"Rate":60,"Amt":70}
        self.kbill_tbl=Table(kbox,cols1,wids1,height=4,center_cols=set(cols1))
        self.kbill_tbl._ODD_BG=BG; self.kbill_tbl._cv.config(bg=BG)
        self.kbill_tbl.pack(fill="x",expand=False)

        # ── rows 1-8: form fields directly in left grid ───────────────
        # Left column fields (col 0 label, col 1 value) — rows 1-6
        left_fields=[
            ("TOTAL BAGS","total_bags",True),
            ("BAGS RETURN","bags_return",True),
            ("NET BAGS","net_bags",True),
            ("TOTAL WG.","total_wg",True),
            ("NET WG.","net_wg",True),
            ("","_dead_",True),
        ]
        for r,(label,key,ro) in enumerate(left_fields):
            if key == "_dead_":
                continue  # leave row 6 empty — dead placeholder
            lbl(left,label,font=VB_FN).grid(row=r+1,column=0,sticky="e",padx=(4,2),pady=2)
            if key in ("bags_return",):
                e=tk.Label(left,textvariable=self.v[key],width=9,font=VB_FN,
                           bg="#e8e8e8",fg="#111111",relief="sunken",bd=1,anchor="w",padx=4)
                e.grid(row=r+1,column=1,sticky="w",padx=2)
                if key=="bags_return": self.e_bags_return=e
            else:
                e=fld(left,self.v[key],w=9,readonly=ro); e.grid(row=r+1,column=1,sticky="w",padx=2)
                if not ro:
                    e.bind("<FocusOut>",lambda ev:self._calc())
                    e.bind("<KeyRelease>",lambda ev:self._calc())
                    self._vb_editable.append(e)

        lbl(left,"NARRATION",font=VB_FN).grid(row=7,column=0,columnspan=2,sticky="w",padx=(4,2),pady=(4,0))
        e_narr=fld(left,self.v["narration"],w=26); e_narr.grid(row=8,column=0,columnspan=2,sticky="ew",padx=4,pady=(0,4))
        self._vb_editable.append(e_narr)

        # Right column fields (col 2 label, col 3+ value) — rows 1-8
        # VAL_SPAN covers cols 3-5 for full-width fields; CC/CL use a sub-frame at col 3
        VAL_SPAN = 3

        lbl(left,"AMOUNT",font=VB_FN).grid(row=1,column=2,sticky="e",padx=(4,2),pady=2)
        fld(left,self.v["amount"],w=12,readonly=True).grid(row=1,column=3,columnspan=VAL_SPAN,sticky="w",padx=2)

        lbl(left,"CC Amt",font=VB_FN).grid(row=2,column=2,sticky="e",padx=(4,2),pady=2)
        cc_fr=tk.Frame(left,bg=BG); cc_fr.grid(row=2,column=3,columnspan=VAL_SPAN,sticky="w",padx=2)
        e_cc=fld(cc_fr,self.v["cc_amt_pct"],w=4); e_cc.pack(side="left")
        e_cc.bind("<FocusOut>",lambda e:self._calc()); e_cc.bind("<KeyRelease>",lambda e:self._calc())
        tk.Label(cc_fr,text="%",bg=BG,font=VB_FN).pack(side="left",padx=(2,2))
        fld(cc_fr,self.v["cc_amt"],w=10,readonly=True).pack(side="left")
        self._vb_editable.append(e_cc)

        lbl(left,"CL Amt",font=VB_FN).grid(row=3,column=2,sticky="e",padx=(4,2),pady=2)
        cl_fr=tk.Frame(left,bg=BG); cl_fr.grid(row=3,column=3,columnspan=VAL_SPAN,sticky="w",padx=2)
        e_cl=fld(cl_fr,self.v["cl_amt_pct"],w=4); e_cl.pack(side="left")
        e_cl.bind("<FocusOut>",lambda e:self._calc()); e_cl.bind("<KeyRelease>",lambda e:self._calc())
        fld(cl_fr,self.v["cl_amt"],w=7,readonly=True).pack(side="left",padx=(3,0))
        # Stacked text: C-L / BY / NET
        tk.Checkbutton(cl_fr,text="C-L\nBY\nNET",variable=self.cl_by_net,bg=BG,
                       font=("Tahoma",7),justify="left",command=self._calc).pack(side="left",padx=(4,0))
        self._vb_editable.append(e_cl)

        # VARDANA row (readonly, fetched from vardana calc)
        lbl(left,"VARDANA",font=VB_FN).grid(row=4,column=2,sticky="e",padx=(4,2),pady=2)
        fld(left,self.v["vardana"],w=12,readonly=True).grid(row=4,column=3,columnspan=VAL_SPAN,sticky="w",padx=2)

        _right_editable={}
        for i,(label,key,ro) in enumerate([
            ("MANDI TAX","mandi_tax",False),
            ("OTHER CHARGES","other_charges",False),
            ("TOTAL AMT.","total_amt",True),
            ("LESS AMT.","less_amt",False)]):
            lbl(left,label,font=VB_FN).grid(row=5+i,column=2,sticky="e",padx=(4,2),pady=2)
            e=fld(left,self.v[key],w=12,readonly=ro)
            e.grid(row=5+i,column=3,columnspan=VAL_SPAN,sticky="w",padx=2)
            if not ro:
                e.bind("<FocusOut>",lambda ev:self._calc())
                e.bind("<KeyRelease>",lambda ev:self._calc())
                self._vb_editable.append(e)
                _right_editable[key]=e

        lbl(left,"JAALI AMT.",font=VB_FN).grid(row=10,column=0,sticky="e",padx=(4,2),pady=2)
        e_ja=fld(left,self.v["jaali_amt"],w=9); e_ja.grid(row=10,column=1,sticky="w",padx=2)
        e_ja.bind("<FocusOut>",lambda ev:self._calc())
        e_ja.bind("<KeyRelease>",lambda ev:self._calc())
        e_ja.bind("<Return>",lambda ev:self._calc())
        self._vb_editable.append(e_ja)

        # Enter-key chain: Bags Return → CC% → CL% → Mandi Tax → Other Charges → Less Amt → Jaali Amt → Narration
        enter_nav([self.e_bags_return, e_cc, e_cl,
                   _right_editable["mandi_tax"], _right_editable["other_charges"],
                   _right_editable["less_amt"], e_ja, e_narr])
        self._focus_bags_return = lambda *_: self.e_bags_return.focus_set()

        # Tab-key chain: Vyapari → CC% → CL% → Mandi Tax → Other Charges → Less Amt → Vyapari
        # vcb is readonly with <Key>→break and FocusIn→blur. We use a flag to suppress
        # the blur when arriving via Tab, so the combobox visually receives focus.
        # <Tab> on vcb is more specific than <Key>, so it fires first and bypasses the block.
        _tab_to_vcb = [False]  # flag: suppress blur when Tab-navigating to vcb

        def _blur_to_self(*_):
            if _tab_to_vcb[0]:
                _tab_to_vcb[0] = False
                return  # keep focus on vcb when arriving via Tab
            try: self.focus_set()
            except Exception: pass

        self.vcb.bind("<FocusIn>",        lambda e: self.after(1, _blur_to_self), add=False)
        self.vcb.bind("<<ComboboxSelected>>",
            lambda e: (self._on_vyapari_selected(),
                       self.after(10, lambda *_: _blur_to_self()),
                       self.after(20, lambda *_: _restore_values())), add=False)

        def _tab_to(w):
            def _do(e):
                w.focus_set()
                if hasattr(w, 'selection_range'): w.selection_range(0, "end")
                return "break"
            return _do

        def _tab_to_vyapari(e):
            _tab_to_vcb[0] = True
            self.vcb.focus_set()
            return "break"

        # Tab chain bindings (<Tab> is more specific than <Key>, fires first on vcb)
        self.vcb.bind("<Tab>",                            _tab_to(e_cc))
        e_cc.bind("<Tab>",                                _tab_to(e_cl))
        e_cl.bind("<Tab>",                                _tab_to(_right_editable["mandi_tax"]))
        _right_editable["mandi_tax"].bind("<Tab>",        _tab_to(_right_editable["other_charges"]))
        _right_editable["other_charges"].bind("<Tab>",    _tab_to(_right_editable["less_amt"]))
        _right_editable["less_amt"].bind("<Tab>",         _tab_to(e_narr))
        e_narr.bind("<Tab>",                              _tab_to(e_ja))
        e_ja.bind("<Tab>",                                _tab_to_vyapari)
        # Toplevel-level fallback: if focus is on self (e.g. fresh open), Tab → CC%
        self.bind("<Tab>",                                _tab_to(e_cc))

        lbl(left,"NET AMT.",font=VB_FNB).grid(row=10,column=2,sticky="e",padx=(4,2),pady=4)
        tk.Entry(left,textvariable=self.v["net_amt"],width=12,font=("Tahoma",11,"bold"),
                 bg=YELLOW,state="readonly",relief="sunken",fg=RED).grid(
                 row=10,column=3,columnspan=VAL_SPAN,sticky="w",padx=2,pady=4)

        # ── RIGHT: kisan bag detail tables (responsive) ───────────────
        cols_kd=("Weight","BagType","Bag_Rate","KTrnNo","Kisan")
        wids_kd={"Weight":65,"BagType":75,"Bag_Rate":65,"KTrnNo":75,"Kisan":120}
        self.kdetail_tbl=Table(right,cols_kd,wids_kd,height=1)
        self.kdetail_tbl._ODD_BG=BG; self.kdetail_tbl._cv.config(bg=BG)
        self.kdetail_tbl.pack(fill="both",expand=True,padx=2,pady=(2,0))

        self.vardana_lbl=tk.Label(right,text="VARDANA AMT. : 0",bg=BG,fg=LBL,
                                  font=("Tahoma",10),anchor="w")
        self.vardana_lbl.pack(anchor="w",padx=4,pady=0)

        cols_bg=("BagType","BagsQty","BagsAmt","BagsWg")
        wids_bg={"BagType":90,"BagsQty":65,"BagsAmt":80,"BagsWg":70}
        self.bags_sum_tbl=Table(right,cols_bg,wids_bg,height=2)
        self.bags_sum_tbl._ODD_BG=BG; self.bags_sum_tbl._cv.config(bg=BG)
        self.bags_sum_tbl.pack(fill="x",expand=False,padx=2,pady=(0,2))

        self._edit_mode=True
        self._new()
        self.after(150, lambda *_: self.vcb.focus())

    def _calc(self):
        try:
            def fn(v):
                v = float(v)
                return str(int(v)) if v == int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
            total_wg=sum(b.get("total_wg",0) for b in self.linked_bills)
            total_bags=sum(b.get("qty_bags",0) for b in self.linked_bills)
            self.v["total_bags"].set(fn(total_bags)); self.v["total_wg"].set(f"{float(total_wg):.3f}")
            br=int(float(self.v["bags_return"].get() or 0))
            self.v["net_bags"].set(fn(total_bags-br))
            net_wg=round(sum(b.get("net_wg",0) for b in self.linked_bills),3)
            self.v["net_wg"].set(f"{net_wg:.3f}")
            amount=sum(b.get("amt",0) for b in self.linked_bills)
            self.v["amount"].set(fn(amount))
            cc_pct=float(self.v["cc_amt_pct"].get() or 0)
            cl_pct=float(self.v["cl_amt_pct"].get() or 0)
            self.cc_pct=cc_pct; self.cl_rate=cl_pct
            cc=round(amount*cc_pct/100,2)
            cl_base=net_wg if self.cl_by_net.get() else total_wg
            cl=round(cl_base*cl_pct/100,2)
            self.v["cc_amt"].set(fn(cc)); self.v["cl_amt"].set(fn(cl))
            # Vardana = NET BAGS * Bag_Rate (auto from kisan bill bags; fallback to manual rate)
            net_bags_val=total_bags-br
            conn2=get_db()
            total_bag_amt=0.0; total_bag_qty=0
            # VARDANA AMT = sum of BagsAmt = sum of bag_rate per bag entry across all linked bills
            vardana = 0.0
            for b in self.linked_bills:
                if b.get("id"):
                    for bag in conn2.execute("SELECT bag_rate FROM kisan_bill_bags WHERE bill_id=?",(b["id"],)).fetchall():
                        vardana += bag["bag_rate"]
            conn2.close()
            vardana = round(vardana, 2)
            self.v["vardana"].set(fn(vardana))
            mandi=float(self.v["mandi_tax"].get() or 0)
            other=float(self.v["other_charges"].get() or 0)
            # CC & CL ADDED to total_amt in vyapari bill
            total_amt=round(amount+cc+cl+vardana+mandi+other,2)
            self.v["total_amt"].set(fn(total_amt))
            less=float(self.v["less_amt"].get() or 0)
            jaali=float(self.v["jaali_amt"].get() or 0)
            net=round(total_amt-less+jaali,2); self.v["net_amt"].set(str(int(net+0.5)))
            self.vardana_lbl.config(text=f"VARDANA AMT. : {fn(vardana)}")
            self._refresh_right_panel()
        except: pass

    def _refresh_right_panel(self):
        """Populate right-side kisan detail tables from linked_bills."""
        if not self.linked_bills:
            self.kdetail_tbl.load([]); self.bags_sum_tbl.load([]); return
        conn=get_db()
        def fn(v):
            v=float(v)
            return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        # Load bag type weights (rate = weight per bag in kg)
        bt_wt={r["code"]:float(r["rate"]) for r in conn.execute("SELECT code,rate FROM bag_types").fetchall()}
        kd_rows=[]; bg_map={}  # bag_type -> [total_qty, total_amt, total_wg]
        for b in self.linked_bills:
            bid=b.get("id")
            if bid:
                krow=conn.execute(
                    "SELECT kb.*,p.name as kname FROM kisan_bills kb LEFT JOIN parties p ON kb.kisan_code=p.code WHERE kb.id=?",
                    (bid,)).fetchone()
                bags=conn.execute("SELECT * FROM kisan_bill_bags WHERE bill_id=?",(bid,)).fetchall()
                if krow:
                    bill_total_wg=float(krow["total_wg"] or 0)
                    for bag in bags:
                        kd_rows.append((fn(bag["qty"]),bag["bag_type"],fn(bag["bag_rate"]),
                                        krow["trn_no"],krow["kname"] or ""))
                    for bag in bags:
                        bt=bag["bag_type"] or "-"
                        if bt not in bg_map: bg_map[bt]=[0,0.0,0.0]
                        bg_map[bt][0]+=1                     # count of bags
                        bg_map[bt][1]+=bag["bag_rate"]       # sum of rates
                        bg_map[bt][2]+=bag["qty"]            # sum of individual bag weights
            else:
                kd_rows.append((fn(b.get("total_wg",0)),"-","-",b.get("trn_no",""),"-"))
                bt="-"
                if bt not in bg_map: bg_map[bt]=[0.0,0.0,0.0]
                bg_map[bt][0]+=b.get("qty_bags",0)
                bg_map[bt][1]+=b.get("amt",0)
                bg_map[bt][2]+=b.get("total_wg",0)
        conn.close()
        # One row per bag type: BagType | BagsQty | BagsAmt | BagsWg
        bg_rows=[(bt,fn(v[0]),fn(v[1]),fn(v[2])) for bt,v in sorted(bg_map.items())]
        self.kdetail_tbl.load(kd_rows)
        self.bags_sum_tbl.load(bg_rows)

    def _get_billed_codes(self):
        date_str = self.v["bill_date"].get().strip()
        try:
            parsed = parse_date(date_str)
            conn = get_db()
            rows = conn.execute("SELECT vyapari_code FROM vyapari_bills WHERE bill_date=?", (parsed,)).fetchall()
            conn.close()
            return {r["vyapari_code"] for r in rows}
        except Exception:
            return set()

    def _on_vyapari_selected(self):
        # Strip ✓ prefix if present (added by _mark_billed_in_dropdown)
        vs = self.v["vyapari"].get()
        if vs.startswith("✓ "):
            vs = vs[2:]
            self.v["vyapari"].set(vs)
        vs = self.v["vyapari"].get()
        date_str = self.v["bill_date"].get().strip()
        try:
            parsed = parse_date(date_str)
            conn = get_db()
            vc = self.vyapari_map.get(vs)
            already = conn.execute(
                "SELECT 1 FROM vyapari_bills WHERE vyapari_code=? AND bill_date=?",
                (vc, parsed)).fetchone() if vc else None
            conn.close()
        except Exception:
            already = None

        if already:
            # Custom red-bold popup
            dlg = tk.Toplevel(self)
            dlg.title("Bill Exists")
            dlg.resizable(False, False)
            dlg.grab_set()
            dlg.configure(bg="white")
            tk.Label(dlg, text="Already Billed", font=("Tahoma", 16, "bold"),
                     fg="red", bg="white", padx=30, pady=20).pack()
            tk.Button(dlg, text="OK", font=("Tahoma", 10, "bold"),
                      bg="#10367D", fg="white", relief="flat", padx=20, pady=4,
                      command=dlg.destroy).pack(pady=(0, 16))
            dlg.update_idletasks()
            x = self.winfo_x() + (self.winfo_width()  - dlg.winfo_width())  // 2
            y = self.winfo_y() + (self.winfo_height() - dlg.winfo_height()) // 2
            dlg.geometry(f"+{x}+{y}")
            self.v["vyapari"].set("")
            return
        self._auto_load_kisan_bills()
        self.after(80, lambda *_: self._focus_bags_return())

    def _auto_set_bags_return(self):
        """Sum qty of bags whose type name contains 'vyapari' (case-insensitive)
        across all linked kisan bills and put the total in BAGS RETURN."""
        if not self.linked_bills:
            return
        conn = get_db()
        total = 0
        for b in self.linked_bills:
            bid = b.get("id")
            if bid:
                for bag in conn.execute(
                        "SELECT bag_type, qty FROM kisan_bill_bags WHERE bill_id=?", (bid,)).fetchall():
                    if bag["bag_type"] and "vyapari" in bag["bag_type"].lower():
                        total += 1   # each row = one bag
        conn.close()
        self.v["bags_return"].set(str(total) if total else "")

    def _auto_load_kisan_bills(self, event=None):
        """Auto-fetch all kisan bills for selected vyapari on bill_date."""
        self.vcb.selection_clear(); self.vcb.icursor("end")
        vs = self.v["vyapari"].get()
        vc = self.vyapari_map.get(vs)
        if not vc:
            for k,v in self.vyapari_map.items():
                if vs.lower() in k.lower(): vc=v; break
        if not vc: return
        date_str = self.v["bill_date"].get().strip()
        try: parsed = parse_date(date_str)
        except: return
        conn = get_db()
        rows = conn.execute(
            """SELECT kb.id,kb.trn_no,kb.total_bags,kb.total_wg,kb.net_wg,kb.rate,kb.amount
               FROM kisan_bills kb WHERE kb.vyapari_code=? AND kb.trn_date=?
               ORDER BY kb.id""", (vc, parsed)).fetchall()
        conn.close()
        self.linked_bills = [{"id":r["id"],"trn_no":r["trn_no"],"ch_no":"",
                              "qty_bags":r["total_bags"],"total_wg":r["total_wg"],
                              "net_wg":r["net_wg"],"rate":r["rate"],"amt":r["amount"]}
                             for r in rows]
        self._refresh_kbill_table()
        # Auto-fill BAGS RETURN from "vyapari" bag type qty across all linked bills
        self._auto_set_bags_return()
        self._calc()

    def _refresh_data(self):
        """Re-fetch vyapari list for selected date and reload linked kisan bills
        only if a vyapari is already properly selected (exact match)."""
        self._refs()
        self._refresh_vyapari_by_date()
        # If a saved bill is loaded, do NOT recalculate — keep saved values
        if self.current_id:
            return
        vs = self.v["vyapari"].get().strip()
        if vs and vs in self.vyapari_map:
            self._auto_load_kisan_bills()

    def _new(self):
        _saved_date = VyapariBill._sticky_date   # snapshot before bulk-clear wipes it
        self.linked_bills=[]; self.kbill_tbl.load([])
        for k in self.v: self.v[k].set("")
        self.v["bill_no"].set(next_no("vyapari_bills","bill_no"))
        self.v["bill_date"].set(_saved_date or date.today().strftime("%d-%m-%Y"))
        def _fmt_init(v):
            v=float(v)
            return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        self.v["net_fact"].set(_fmt_init(self.net_fact))
        # preserve cc and cl rates until user changes
        self.v["cc_amt_pct"].set(_fmt_init(self.cc_pct)); self.v["cl_amt_pct"].set(_fmt_init(self.cl_rate))
        self.v["vardana_rate"].set("0")
        self.cl_by_net.set(0); self.current_id=None
        if hasattr(self,'_saved_time_lbl'): self._saved_time_lbl.config(text="")
        self._refresh_vyapari_by_date()
        self.kdetail_tbl.load([]); self.bags_sum_tbl.load([])
        self.vardana_lbl.config(text="VARDANA AMT. : 0")
        # Unlock all fields for new entry
        if hasattr(self,'_vb_editable'):
            self.vcb.config(state="normal")
            self._bill_date_entry.config(state="normal")
            for w in self._vb_editable:
                try: w.config(state="normal")
                except: pass
        self._edit_mode=True
        self.after(100, lambda *_: self.vcb.focus())

    def _set_view_mode(self):
        self._edit_mode=False
        try:
            self.vcb.config(state="disabled")
            self._bill_date_entry.config(state="readonly")
        except Exception: return
        for w in self._vb_editable:
            try: w.config(state="readonly")
            except: pass

    def _enter_edit_mode(self):
        if not self.current_id:
            messagebox.showinfo("","Load a bill first via Search.",parent=self); return
        self._edit_mode=True
        try:
            self.vcb.config(state="normal")
            self._bill_date_entry.config(state="normal")
        except Exception: return
        for w in self._vb_editable:
            try: w.config(state="normal")
            except: pass
        self.vcb.focus()

    def _add_kisan(self): AddKisanToBill(self,self._on_kisan_added)

    def _on_kisan_added(self,bill):
        self.linked_bills.append(bill); self._refresh_kbill_table(); self._calc()

    def _refresh_kbill_table(self):
        def fn(v):
            v = float(v)
            return str(int(v)) if v == int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        rows=[(b.get("trn_no",""),b.get("qty_bags",0),f"{float(b.get('total_wg',0)):.3f}",fn(b.get("rate",0)),fn(b.get("amt",0))) for b in self.linked_bills]
        self.kbill_tbl.load(rows)

    def _remove_kisan(self):
        idx=self.kbill_tbl.selected_index()
        if idx is not None and 0<=idx<len(self.linked_bills):
            del self.linked_bills[idx]; self._refresh_kbill_table(); self._calc()

    def _save(self):
        if getattr(self, '_saving', False): return
        self._saving = True
        self._save_inner()
        self.after(300, lambda *_: setattr(self, '_saving', False))

    def _save_inner(self):
        vs=self.v["vyapari"].get(); vc=self.vyapari_map.get(vs)
        if not vc:
            for k,v in self.vyapari_map.items():
                if vs.lower() in k.lower(): vc=v; break
        if not vc: messagebox.showerror("Error","Select valid Vyapari.",parent=self); return
        if not self.linked_bills: messagebox.showerror("Error","Add at least one Kisan Bill.",parent=self); return
        try:
            net=float(self.v["net_amt"].get() or 0)
            td=parse_date(self.v["bill_date"].get())
        except Exception as e: messagebox.showerror("Error",str(e),parent=self); return
        from datetime import datetime as _dt
        conn=get_db()
        try:
            bill_no=self.v["bill_no"].get()
            vals=(td,vc,
                  self.v["total_bags"].get() or 0,self.v["bags_return"].get() or 0,
                  self.v["net_bags"].get() or 0,self.v["total_wg"].get() or 0,
                  self.v["net_wg"].get() or 0,self.v["net_fact"].get() or 105,
                  self.v["amount"].get() or 0,self.v["cc_amt_pct"].get() or 5,
                  self.v["cc_amt"].get() or 0,self.v["cl_amt_pct"].get() or 5,
                  self.v["cl_amt"].get() or 0,self.cl_by_net.get(),
                  self.v["vardana"].get() or 0,self.v["mandi_tax"].get() or 0,
                  self.v["other_charges"].get() or 0,self.v["total_amt"].get() or 0,
                  self.v["less_amt"].get() or 0,net,self.v["narration"].get(),
                  self.v["jaali_amt"].get() or 0)
            if self.current_id:
                conn.execute("""UPDATE vyapari_bills SET bill_date=?,vyapari_code=?,
                    total_bags=?,bags_return=?,net_bags=?,total_wg=?,net_wg=?,net_fact=?,amount=?,
                    cc_amt_pct=?,cc_amt=?,cl_amt_pct=?,cl_amt=?,cl_by_net=?,vardana=?,mandi_tax=?,
                    other_charges=?,total_amt=?,less_amt=?,net_amt=?,narration=?,jaali_amt=?
                    WHERE id=?""", vals+(self.current_id,))
                conn.execute("DELETE FROM vyapari_bill_items WHERE vbill_id=?",(self.current_id,))
                vbid=self.current_id
            else:
                _vb_saved_time = _dt.now().strftime("%I:%M:%S %p")
                cur=conn.execute("""INSERT INTO vyapari_bills (bill_no,bill_date,vyapari_code,
                    total_bags,bags_return,net_bags,total_wg,net_wg,net_fact,amount,
                    cc_amt_pct,cc_amt,cl_amt_pct,cl_amt,cl_by_net,vardana,mandi_tax,
                    other_charges,total_amt,less_amt,net_amt,narration,jaali_amt,saved_time,created_by)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (bill_no,)+vals+(_vb_saved_time,self.master.current_user,))
                vbid=cur.lastrowid
                self.current_id=vbid
            for b in self.linked_bills:
                conn.execute("INSERT INTO vyapari_bill_items (vbill_id,kisan_bill_id,ch_no,k_trn_no,qty_bags,total_wg,amt) VALUES (?,?,?,?,?,?,?)",
                             (vbid,b.get("id"),b.get("ch_no",""),b.get("trn_no",""),b.get("qty_bags",0),b.get("total_wg",0),b.get("amt",0)))
            conn.commit()
            do_print=messagebox.askyesno("Saved",
                f"Vyapari Bill {bill_no} saved!\nNet Amount: Rs.{net:.0f}\n\nDo you want to print the bill?",
                parent=self)
            if do_print:
                bill_text=self._build_bill_text(vbid)
                if bill_text:
                    _raw_print_text(self, bill_text, f"VyapariBill_{bill_no}", big_font=False)
            self._new()
        except Exception as e: messagebox.showerror("Error",str(e),parent=self)
        finally: conn.close()

    def _delete(self):
        if not self.current_id: return
        if messagebox.askyesno("Confirm","Delete this Vyapari Bill?",parent=self):
            conn=get_db()
            conn.execute("DELETE FROM vyapari_bill_items WHERE vbill_id=?",(self.current_id,))
            conn.execute("DELETE FROM vyapari_bills WHERE id=?",(self.current_id,))
            conn.commit(); conn.close(); self._new()

    def _load_bill(self, bill_id):
        conn=get_db()
        b=conn.execute("""SELECT vb.*,p.name as vname FROM vyapari_bills vb
            LEFT JOIN parties p ON vb.vyapari_code=p.code WHERE vb.id=?""",(bill_id,)).fetchone()
        items=conn.execute("""SELECT vbi.*,COALESCE(kb.rate,0) as rate,COALESCE(kb.net_wg,0) as kb_net_wg FROM vyapari_bill_items vbi LEFT JOIN kisan_bills kb ON vbi.kisan_bill_id=kb.id WHERE vbi.vbill_id=?""",(bill_id,)).fetchall()
        conn.close()
        if not b: return
        self._loading = True
        def fn(v):
            try: v=float(v); return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
            except: return str(v or "")
        self.current_id=b["id"]
        self.v["bill_no"].set(b["bill_no"]); self.v["bill_date"].set(fmt_date(b["bill_date"]))
        self.v["vyapari"].set(f"{b['vname']}, .")
        self.v["total_bags"].set(fn(b["total_bags"])); self.v["bags_return"].set(fn(b["bags_return"]))
        self.v["net_bags"].set(fn(b["net_bags"])); self.v["total_wg"].set(f"{float(b['total_wg'] or 0):.3f}")
        self.v["net_wg"].set(fn(b["net_wg"])); self.v["net_fact"].set(fn(b["net_fact"]))
        self.v["amount"].set(fn(b["amount"]))
        self.v["cc_amt_pct"].set(fn(b["cc_amt_pct"])); self.v["cc_amt"].set(fn(b["cc_amt"]))
        self.v["cl_amt_pct"].set(fn(b["cl_amt_pct"])); self.v["cl_amt"].set(fn(b["cl_amt"]))
        self.cl_by_net.set(b["cl_by_net"] or 0)
        self.v["vardana_rate"].set(fn(b["vardana"])); self.v["vardana"].set(fn(b["vardana"]))
        self.v["mandi_tax"].set(fn(b["mandi_tax"])); self.v["other_charges"].set(fn(b["other_charges"]))
        self.v["total_amt"].set(fn(b["total_amt"])); self.v["less_amt"].set(fn(b["less_amt"]))
        self.v["net_amt"].set(str(int(float(b['net_amt'] or 0)+0.5))); self.v["narration"].set(b["narration"] or "")
        self.v["jaali_amt"].set(fn(b["jaali_amt"]) if b["jaali_amt"] else "")
        self.linked_bills=[{"id":r["kisan_bill_id"],"ch_no":r["ch_no"],"trn_no":r["k_trn_no"],
                            "qty_bags":r["qty_bags"],"total_wg":r["total_wg"],
                            "net_wg":r["kb_net_wg"],"rate":r["rate"],"amt":r["amt"]}
                           for r in items]
        self._refresh_kbill_table(); self._refresh_right_panel()
        self._loading = False
        self._set_view_mode()
        if hasattr(self,'_saved_time_lbl'):
            st=b["saved_time"] or ""
            self._vb_original_saved_time = st
            self._saved_time_lbl.config(text=f"Saved: {st}" if st else "")

    def _search(self):
        if hasattr(self,"_search_win") and self._search_win.winfo_exists():
            self._search_win.lift(); self._search_win.focus_force(); return
        app_root=self.master
        win=tk.Toplevel(app_root); win.title("Search - Vyapari Bill"); win.configure(bg=BG); win.geometry("660x380")
        win.wm_transient(app_root); win.lift(); win.focus_force()
        self._search_win=win
        self.bind("<Destroy>", lambda e: (win.destroy() if win.winfo_exists() else None) if e.widget is self else None, add=True)
        _setup_mini_bar(win,"Search - Vyapari Bill")
        def _restore_minimize_btn(*_):
            try:
                import ctypes
                hwnd=ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
                GWL_STYLE=-16; WS_MINIMIZEBOX=0x00020000
                style=ctypes.windll.user32.GetWindowLongW(hwnd,GWL_STYLE)
                ctypes.windll.user32.SetWindowLongW(hwnd,GWL_STYLE,style|WS_MINIMIZEBOX)
                ctypes.windll.user32.SetWindowPos(hwnd,0,0,0,0,0,0x0001|0x0002|0x0004|0x0020)
            except: pass
        win.after(100, lambda *_: _restore_minimize_btn())
        ff=tk.Frame(win,bg=BG,padx=8,pady=4); ff.pack(fill="x")
        lbl(ff,"Date:").pack(side="left")
        dv=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        de=fld(ff,dv,w=14); de.pack(side="left",padx=4)
        attach_date_segments(de)
        cols=("Sr","Bill No","Date","Vyapari","Net Bags","Total Wg","Net Amt")
        wids={"Sr":36,"Bill No":80,"Date":85,"Vyapari":220,"Net Bags":70,"Total Wg":80,"Net Amt":90}
        tbl=Table(win,cols,wids,height=13,multiselect=True); tbl.pack(fill="both",expand=True,padx=6,pady=4)
        rows_cache=[None]

        def load(e=None, all_dates=False):
            conn=get_db()
            date_str=dv.get().strip()
            try: parsed=parse_date(date_str)
            except: parsed=None
            if not all_dates and parsed:
                rows=conn.execute("""SELECT vb.id,vb.bill_no,vb.bill_date,p.name,vb.net_bags,vb.total_wg,vb.net_amt
                    FROM vyapari_bills vb LEFT JOIN parties p ON vb.vyapari_code=p.code
                    WHERE vb.bill_date=? ORDER BY vb.id DESC""",(parsed,)).fetchall()
            else:
                rows=conn.execute("""SELECT vb.id,vb.bill_no,vb.bill_date,p.name,vb.net_bags,vb.total_wg,vb.net_amt
                    FROM vyapari_bills vb LEFT JOIN parties p ON vb.vyapari_code=p.code
                    ORDER BY vb.id DESC LIMIT 500""").fetchall()
            conn.close()
            tbl.load([(i+1, r["bill_no"], fmt_date(r["bill_date"]), r["name"],
                       r["net_bags"] or 0, f"{r['total_wg']:.0f}", f"{r['net_amt']:.0f}")
                      for i,r in enumerate(rows)])
            rows_cache[0]=rows

        def _beep():
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            except: pass

        def _focus_vyapari():
            try: self.deiconify(); self.lift(); self.focus_force()
            except: pass

        def select(e=None):
            items=tbl.selected_items()
            if not items or not rows_cache[0]:
                messagebox.showinfo("","Select a bill first.",parent=win); return
            s=items[0]
            for r in rows_cache[0]:
                if str(r["bill_no"])==str(s[1]):
                    self._load_bill(r["id"])
                    win.after(50, _beep)
                    win.after(80, _focus_vyapari)
                    return

        def _print_bills_direct(bill_ids):
            conn2 = get_db()
            parts = []
            label_parts = []
            for bid in bill_ids:
                text = self._build_bill_text(bid)
                if not text: continue
                b = conn2.execute("SELECT bill_no FROM vyapari_bills WHERE id=?", (bid,)).fetchone()
                bno = b["bill_no"] if b else str(bid)
                parts.append(text)
                label_parts.append(bno)
            conn2.close()
            if not parts: return
            combined = ("\n\n" + "~"*42 + "\n\n").join(parts)
            title = ", ".join(label_parts) if len(label_parts) <= 3 else f"{label_parts[0]} … ({len(label_parts)} bills)"
            pv = self._show_print_preview(combined, title)
            if pv:
                win.wait_window(pv)

        def print_selected():
            sel_rows=tbl.selected_items()
            if not sel_rows or not rows_cache[0]: return
            sel_bill_nos={str(s[1]) for s in sel_rows}
            ids=[r["id"] for r in rows_cache[0] if str(r["bill_no"]) in sel_bill_nos]
            if ids: _print_bills_direct(ids)

        def print_all():
            if not rows_cache[0]: return
            _print_bills_direct([r["id"] for r in rows_cache[0]])

        def delete_selected():
            items=tbl.selected_items()
            if not items or not rows_cache[0]: messagebox.showinfo("","Select a bill to delete.",parent=win); return
            sel_bill_nos={str(s[1]) for s in items}
            ids=[r["id"] for r in rows_cache[0] if str(r["bill_no"]) in sel_bill_nos]
            if not ids: return
            label=", ".join(sel_bill_nos) if len(sel_bill_nos)<=3 else f"{len(sel_bill_nos)} bills"
            try: import winsound; winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except: pass
            if not messagebox.askyesno("Confirm Delete",f"Delete {label}?",parent=win): return
            conn=get_db()
            for bid in ids:
                conn.execute("DELETE FROM vyapari_bill_items WHERE vbill_id=?",(bid,))
                conn.execute("DELETE FROM vyapari_bills WHERE id=?",(bid,))
            conn.commit(); conn.close()
            try: import winsound; winsound.MessageBeep(winsound.MB_ICONASTERISK)
            except: pass
            load()

        tbl.on_double(lambda e: select())
        tbl.tv.bind("<Return>", lambda e: select())
        de.bind("<Return>",  lambda e: load())
        de.bind("<FocusOut>",lambda e: load(), add=True)
        btn(ff,"Search",    lambda *_: load(),                  w=8).pack(side="left",padx=4)
        btn(ff,"All",       lambda *_: load(all_dates=True),    w=6).pack(side="left",padx=2)
        btn(ff,"Open / Edit",lambda *_: select(), w=10,bg="#2196F3",fg=WHITE).pack(side="left",padx=8)
        btn(ff,"Delete",    lambda *_: delete_selected(),       w=8,bg="#e53935",fg=WHITE).pack(side="left",padx=4)
        tk.Button(ff,text="↻",command=load,font=("Tahoma",10,"bold"),bg="#4CAF50",fg="white",
                  relief="flat",bd=0,cursor="hand2",padx=4,pady=1).pack(side="left",padx=4)
        btn(ff,"Print Selected",lambda *_: print_selected(),    w=13).pack(side="left",padx=4)
        btn(ff,"Print All", lambda *_: print_all(),             w=9).pack(side="left",padx=4)
        load()

    def _build_bill_text(self, bill_id):
        """Build plain-text bill string for a given vyapari_bill id."""
        if not bill_id: return None
        conn = get_db()
        b = conn.execute(
            "SELECT vb.*,p.name as vname FROM vyapari_bills vb LEFT JOIN parties p ON vb.vyapari_code=p.code WHERE vb.id=?",
            (bill_id,)).fetchone()
        if not b: conn.close(); return None
        items = conn.execute(
            "SELECT vi.*,kb.rate FROM vyapari_bill_items vi LEFT JOIN kisan_bills kb ON vi.kisan_bill_id=kb.id WHERE vi.vbill_id=?",
            (bill_id,)).fetchall()
        conn.close()

        def fv(v, dec=3):
            try:
                f = float(v)
                if f == int(f): return str(int(f))
                return f"{f:.{dec}f}".rstrip("0").rstrip(".")
            except: return str(v) if v else "0"

        table_rows = [(int(r["qty_bags"]), float(r["total_wg"]), float(r["rate"] or 0), float(r["amt"])) for r in items]
        total_qty  = sum(r[0] for r in table_rows)
        total_wg   = float(b["total_wg"] or 0)
        net_wg     = float(b["net_wg"] or 0)
        given_bags = int(float(b["bags_return"] or 0))
        amount     = float(b["amount"] or 0)
        cc_amt     = float(b["cc_amt"] or 0)
        cl_amt     = float(b["cl_amt"] or 0)
        vardana    = float(b["vardana"] or 0)
        mandi_tax  = float(b["mandi_tax"] or 0)
        other_chg  = float(b["other_charges"] or 0)
        less_amt   = float(b["less_amt"] or 0)
        jaali_amt  = float(b["jaali_amt"] or 0)
        net_amt    = float(b["net_amt"] or 0)
        narration  = (b["narration"] or "").strip()
        vname      = (b["vname"] or "").replace(", .", "").strip()
        bill_no    = b["bill_no"]
        bill_dt    = fmt_date(b["bill_date"])

        W=42; SEP="─"*W; SEP2="═"*W
        WI,WD=5,3; CQ,CR,CA=4,8,11; CW=WI+1+WD
        HDR_SEP = "─"*W

        def fmt_wt(v):
            s=f"{float(v):.3f}"
            i,d=s.split("."); return f"{i:>{WI}}.{d:<{WD}}"

        def r2(v):
            # format without trailing .00 or .0
            try:
                f=float(v)
                if f==int(f): return str(int(f))
                s=f"{f:.2f}".rstrip("0").rstrip(".")
                return s
            except: return str(v)

        def srow(label, val, bold=False):
            """Summary row: value right-aligned to Amount column edge."""
            s = val if isinstance(val, str) else r2(val)
            # label_w aligns value with Amount column: CQ+2+(CW+2)+2+CR+2
            label_w = CQ + 2 + (CW + 2) + 2 + CR + 2
            line = f"{label:<{label_w}}{s:>{CA}}"
            return ("\x02" + line + "\x03") if bold else line

        _now_time = b["saved_time"] if b["saved_time"] else ""
        lines=[]
        lines.append(SEP)
        lines.append(f"Date    : {bill_dt}  |  {_now_time}")
        lines.append("")
        lines.append(f"Bill No.: {bill_no}")
        lines.append("")
        lines.append(f"Vyapari : {vname}")
        lines.append("")
        lines.append(SEP)

        lines.append(f"{'Qty':^{CQ}}  {'Weight':^{CW+2}}  {'Rate':>{CR}}  {'Amount':>{CA}}")
        lines.append(HDR_SEP)
        for qty,wg,rate,amt in table_rows:
            lines.append(f"{str(qty):^{CQ}}  {fmt_wt(wg):^{CW+2}}  {fv(rate,0):>{CR}}  {f'{amt:.2f}':>{CA}}")
            lines.append("")
        lines.append("="*W)

        net_bags = total_qty - given_bags
        lines.append(srow(f"Total W  : {fmt_wt(total_wg)}", f"{amount:.2f}"))
        lines.append("")
        lines.append(srow(f"Net W    : {fmt_wt(net_wg)}", f"{cc_amt:.2f}"))
        lines.append("")
        lines.append(srow(f"Total Qty: {str(total_qty):<{CW}}", f"{cl_amt:.2f}"))
        lines.append("")
        if vardana:
            lines.append(srow(f"Vardana ({net_bags}) :", f"{vardana:.2f}"))
            lines.append("")
        lines.append(f"Given Bags: {given_bags}")
        lines.append("")
        if mandi_tax:
            lines.append(srow("Mandi Tax  :", f"{mandi_tax:.2f}"))
            lines.append("")
        if other_chg:
            lines.append(srow("Other Chg  :", f"{other_chg:.2f}"))
            lines.append("")
        if jaali_amt:
            lines.append(srow("Jaali Amt  :", f"{jaali_amt:.2f}"))
            lines.append("")
        if less_amt:
            lines.append(srow("Less Amt   :", f"{-abs(less_amt):.2f}"))
            lines.append("")
        lines.append(SEP)
        lines.append(srow("Net Amount :", f"{int(net_amt)}.00", bold=True))
        lines.append(SEP2)
        if narration: lines.append(f"Note: {narration}")
        INDENT = "   "
        return "\n".join(INDENT + l for l in lines)

    def _show_print_preview(self, bill_text, bill_no):
        """Open a print preview window for a given bill_text string."""
        import tempfile, subprocess, sys
        comp_name = get_company().get("name", COMP_NAME)
        win = tk.Toplevel(self)
        win.title(f"Vyapari Bill Print — {bill_no}")
        win.configure(bg=WHITE)
        win.geometry("560x560")
        win.resizable(True, True)

        hf = tk.Frame(win, bg=BLUE, pady=4)
        hf.pack(fill="x")
        tk.Label(hf, text="VYAPARI BILL", bg=BLUE, fg=WHITE,
                 font=("Courier New", 10, "bold")).pack()

        _sf = tk.Frame(win, bg=WHITE); _sf.pack(fill="both", expand=True)
        _sb = tk.Scrollbar(_sf, orient="vertical"); _sb.pack(side="right", fill="y")
        txt = tk.Text(_sf, font=("Courier New", 10), bg=WHITE, fg="black",
                      padx=10, pady=10, relief="flat", width=46,
                      yscrollcommand=_sb.set, wrap="none")
        txt.pack(side="left", fill="both", expand=True)
        _sb.config(command=txt.yview)
        txt.insert("1.0", bill_text)
        txt.config(state="disabled")

        def do_save():
            from tkinter import filedialog
            fname = filedialog.asksaveasfilename(parent=win, title="Save Vyapari Bill",
                defaultextension=".txt", initialfile=f"VyapariBill_{bill_no}.txt",
                filetypes=[("Text File","*.txt"),("All Files","*.*")])
            if fname:
                with open(fname, "w", encoding="utf-8") as f: f.write(bill_text)
                messagebox.showinfo("Saved", f"Saved to:\n{fname}", parent=win)

        def do_print():
            _raw_print_text(win, bill_text, f"VyapariBill_{bill_no}", big_font=False)

        def do_notepad():
            tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
                      encoding='utf-8', prefix=f"VyapariBill_{bill_no}_")
            tmp.write(bill_text); tmp.close()
            try:
                if sys.platform == "win32": subprocess.Popen(["notepad.exe", tmp.name])
                else: subprocess.Popen(["gedit", tmp.name])
            except: messagebox.showinfo("File Saved", f"Bill saved at:\n{tmp.name}", parent=win)

        bf = tk.Frame(win, bg="#f0f0f0", pady=6)
        bf.pack(fill="x")
        tk.Button(bf, text="System Print",
                  command=lambda *_: _html_system_print(bill_text, "Vyapari Bill", comp_name),
                  bg="#00796B", fg=WHITE, font=FN_B, relief="raised", bd=2,
                  padx=8, cursor="hand2").pack(side="left", padx=4)
        tk.Button(bf, text="Direct Print",
                  command=lambda *_: _do_escpos(win, bill_text),
                  bg="#7B1FA2", fg=WHITE, font=FN_B, relief="raised", bd=2,
                  padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="🖨  Print", command=do_print,
                  bg="#2196F3", fg=WHITE, font=FN_B, relief="raised", bd=2,
                  padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="💾  Save TXT", command=do_save,
                  bg="#4CAF50", fg=WHITE, font=FN_B, relief="raised", bd=2,
                  padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="📝  Notepad", command=do_notepad,
                  bg="#FF9800", fg=WHITE, font=FN_B, relief="raised", bd=2,
                  padx=6, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="⚙ Printer",
                  command=lambda *_: _ask_printer_name(win),
                  bg="#607D8B", fg=WHITE, font=FN,
                  relief="raised", bd=2, padx=5, cursor="hand2").pack(side="left", padx=2)
        tk.Button(bf, text="✖  Close", command=win.destroy,
                  bg=BTN, fg="black", font=FN, relief="raised", bd=2,
                  padx=6, cursor="hand2").pack(side="right", padx=4)
        return win

    def _print(self):
        """Print Vyapari Bill - GUI table format matching image, #93488f theme."""
        import tempfile, subprocess, sys

        PURPLE  = "#93488f"
        WHITE_  = "#ffffff"
        LIGHT_P = "#f5eef4"   # very light purple for alternate rows
        BLACK_  = "#000000"
        GRAY_   = "#f0f0f0"

        comp    = get_company()
        comp_name = comp.get("name", COMP_NAME)
        bill_no = self.v["bill_no"].get()
        if not bill_no: messagebox.showinfo("Print", "No bill loaded.", parent=self); return

        vname   = self.v["vyapari"].get().replace(", .", "").strip()
        bill_dt = self.v["bill_date"].get()

        def fv(v, dec=3):
            try:
                f = float(v)
                if f == int(f): return str(int(f))
                return f"{f:.{dec}f}".rstrip("0").rstrip(".")
            except: return str(v) if v else "0"

        # ── Fetch per-kisan rate from kisan_bills ─────────────────────
        conn = get_db()
        table_rows = []
        for b in self.linked_bills:
            bid  = b.get("id")
            qty  = int(b.get("qty_bags", 0))
            wg   = float(b.get("total_wg", 0))
            amt  = float(b.get("amt", 0))
            rate = 0
            if bid:
                krow = conn.execute("SELECT rate FROM kisan_bills WHERE id=?", (bid,)).fetchone()
                if krow: rate = float(krow["rate"] or 0)
            table_rows.append((qty, wg, rate, amt))
        conn.close()

        # ── Totals ────────────────────────────────────────────────────
        total_qty  = sum(r[0] for r in table_rows)
        total_wg   = float(self.v["total_wg"].get() or 0)
        net_wg     = float(self.v["net_wg"].get() or 0)
        given_bags = int(float(self.v["bags_return"].get() or 0))
        net_bags   = total_qty - given_bags
        amount     = float(self.v["amount"].get() or 0)
        cc_amt     = float(self.v["cc_amt"].get() or 0)
        cl_amt     = float(self.v["cl_amt"].get() or 0)
        vardana    = float(self.v["vardana"].get() or 0)
        mandi_tax  = float(self.v["mandi_tax"].get() or 0)
        other_chg  = float(self.v["other_charges"].get() or 0)
        less_amt   = float(self.v["less_amt"].get() or 0)
        jaali_amt  = float(self.v["jaali_amt"].get() or 0)
        net_amt    = float(self.v["net_amt"].get() or 0)
        narration  = self.v["narration"].get().strip()

        # ── Build thermal-ready plain-text bill ───────────────────────
        W    = 42
        SEP  = "─" * W
        SEP2 = "═" * W
        WI, WD = 5, 3
        CQ, CR, CA = 4, 8, 11
        HDR_SEP = "─" * W

        def fmt_wt(v):
            s = f"{float(v):.3f}"
            i, d = s.split(".")
            return f"{i:>{WI}}.{d:<{WD}}"

        def r2(v): return fv(float(v), 2)  # strips .00 / .0 trailing zeros

        CW = WI + 1 + WD   # total weight column width = 9

        ROW_SEP = f"|{'─'*CQ}|{'─'*(CW+2)}|{'─'*CR}|{'─'*CA}|"

        def srow(label, val, bold=False):
            s = val if isinstance(val, str) else r2(val)
            label_w = CQ + 2 + (CW + 2) + 2 + CR + 2
            line = f"{label:<{label_w}}{s:>{CA}}"
            return ("\x02" + line + "\x03") if bold else line

        _conn2 = get_db()
        _st_row = _conn2.execute("SELECT saved_time FROM vyapari_bills WHERE id=?", (self.current_id,)).fetchone() if self.current_id else None
        _conn2.close()
        _now_time = (_st_row["saved_time"] if _st_row and _st_row["saved_time"] else "")
        lines = []
        lines.append(SEP)
        lines.append(f"Date    : {bill_dt}  |  {_now_time}")
        lines.append("")
        lines.append(f"Bill No.: {bill_no}")
        lines.append("")
        lines.append(f"Vyapari : {vname}")
        lines.append("")
        lines.append(SEP)
        lines.append(f"{'Qty':^{CQ}}  {'Weight':^{CW+2}}  {'Rate':>{CR}}  {'Amount':>{CA}}")
        lines.append(HDR_SEP)
        for qty, wg, rate, amt in table_rows:
            lines.append(f"{str(qty):^{CQ}}  {fmt_wt(wg):^{CW+2}}  {fv(rate,0):>{CR}}  {f'{amt:.2f}':>{CA}}")
            lines.append("")
        lines.append("="*W)
        lines.append(srow(f"Total W  : {fmt_wt(total_wg)}", f"{amount:.2f}"))
        lines.append("")
        lines.append(srow(f"Net W    : {fmt_wt(net_wg)}", f"{cc_amt:.2f}"))
        lines.append("")
        lines.append(srow(f"Total Qty: {str(total_qty):<{CW}}", f"{cl_amt:.2f}"))
        lines.append("")
        if vardana:
            lines.append(srow(f"Vardana ({net_bags}) :", f"{vardana:.2f}"))
            lines.append("")
        lines.append(f"Given Bags: {given_bags}")
        lines.append("")
        if mandi_tax:
            lines.append(srow("Mandi Tax  :", f"{mandi_tax:.2f}"))
            lines.append("")
        if other_chg:
            lines.append(srow("Other Chg  :", f"{other_chg:.2f}"))
            lines.append("")
        if jaali_amt:
            lines.append(srow("Jaali Amt  :", f"{jaali_amt:.2f}"))
            lines.append("")
        if less_amt:
            lines.append(srow("Less Amt   :", f"{-abs(less_amt):.2f}"))
            lines.append("")
        lines.append(SEP)
        lines.append(srow("Net Amount :", f"{int(float(net_amt or 0))}.00", bold=True))
        lines.append(SEP2)
        if narration:
            lines.append(f"Note: {narration}")
        INDENT = "   "   # 3-space left margin centres the 42-char block on 80mm paper
        bill_text = "\n".join(INDENT + l for l in lines)
        comp_name = get_company().get("name", COMP_NAME)
        def _direct(): _raw_print_text(self, bill_text, f"VyapariBill_{bill_no}", big_font=False)
        def _html():   _html_system_print(bill_text, "Vyapari Bill", comp_name)
        _print_options_dialog(self, bill_text, _direct, _html)




class AddKisanToBill(tk.Toplevel):
    def __init__(self,master,callback):
        super().__init__(master); self.callback=callback
        self.title("Select Kisan Bill to Add"); self.configure(bg=BG); self.geometry("760x420"); self.grab_set()
        ff=tk.Frame(self,bg=BG,padx=8,pady=4); ff.pack(fill="x")
        lbl(ff,"Date:").pack(side="left")
        self.dv=tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        fld(ff,self.dv,w=12).pack(side="left",padx=4)
        btn(ff,"Search",self._load,w=8).pack(side="left",padx=4)
        btn(ff,"All",lambda *_:self._load(True),w=6).pack(side="left",padx=2)
        lbl(ff,"  Double-click to add",fg="#666666").pack(side="left",padx=8)
        cols=("Trn No","Date","Kisan","Vyapari","Bags","Total Wg","Net Amt")
        wids={"Trn No":72,"Date":82,"Kisan":155,"Vyapari":155,"Bags":45,"Total Wg":72,"Net Amt":80}
        self.tbl=Table(self,cols,wids,height=14); self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.on_double(lambda e:self._select()); self._rows=[]; self._load()

    def _load(self,all_dates=False):
        conn=get_db()
        if all_dates:
            rows=conn.execute("""SELECT kb.id,kb.trn_no,kb.trn_date,p1.name as kname,p2.name as vname,
                kb.total_bags,kb.total_wg,kb.net_wg,kb.rate,kb.amount FROM kisan_bills kb
                LEFT JOIN parties p1 ON kb.kisan_code=p1.code
                LEFT JOIN parties p2 ON kb.vyapari_code=p2.code ORDER BY kb.id DESC LIMIT 500""").fetchall()
        else:
            rows=conn.execute("""SELECT kb.id,kb.trn_no,kb.trn_date,p1.name as kname,p2.name as vname,
                kb.total_bags,kb.total_wg,kb.net_wg,kb.rate,kb.amount FROM kisan_bills kb
                LEFT JOIN parties p1 ON kb.kisan_code=p1.code
                LEFT JOIN parties p2 ON kb.vyapari_code=p2.code
                WHERE kb.trn_date=? ORDER BY kb.id DESC""",(self.dv.get(),)).fetchall()
        conn.close()
        def fn(v):
            v=float(v)
            return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        self.tbl.load([(r["trn_no"],fmt_date(r["trn_date"]),r["kname"],r["vname"],r["total_bags"],fn(r["total_wg"]),fn(r["amount"])) for r in rows])
        self._rows=rows

    def _select(self):
        s=self.tbl.selected()
        if not s: return
        for r in self._rows:
            if r["trn_no"]==s[0]:
                bill={"id":r["id"],"trn_no":r["trn_no"],"ch_no":"",
                      "qty_bags":r["total_bags"],"total_wg":r["total_wg"],
                      "net_wg":r["net_wg"],"rate":r["rate"],"amt":r["amount"]}
                self.callback(bill); self.destroy(); return


# ══════════════════════════════════════════════════════════════════
#  VOUCHER FORMS
# ══════════════════════════════════════════════════════════════════
def _voucher_form(master, title, table, prefix):
    win=Child(master,title,960,500); win.centre()
    conn=get_db()
    rows=conn.execute("SELECT code,name FROM parties WHERE active=1 ORDER BY name").fetchall()
    conn.close()
    parties={f"{r['name']} [{r['code']}]":r["code"] for r in rows}
    plist=sorted(parties)
    pane=tk.PanedWindow(win,orient="horizontal",bg=BG,sashwidth=5)
    pane.pack(fill="both",expand=True,padx=4,pady=2)
    lf=tk.Frame(pane,bg=BG,padx=8,pady=6); pane.add(lf,minsize=380)
    g=tk.Frame(lf,bg=BG); g.pack(fill="x")
    v={k:tk.StringVar() for k in ["vr_no","vr_date","party","pay_mode","amount","ch_no","ch_date","bank","narration"]}
    v["vr_date"].set(date.today().strftime("%d-%m-%Y")); v["pay_mode"].set("Cash")
    v["vr_no"].set(next_no(table,"vr_no",prefix))
    current_id=[None]

    lbl(g,"Voucher No:").grid(row=0,column=0,sticky="e",padx=3,pady=3)
    fld(g,v["vr_no"],w=12,readonly=True).grid(row=0,column=1,sticky="w",padx=3)
    lbl(g,"Date:").grid(row=0,column=2,sticky="e",padx=3)
    _vr_date_e=fld(g,v["vr_date"],w=12); _vr_date_e.grid(row=0,column=3,sticky="w",padx=3)
    attach_date_segments(_vr_date_e)
    lbl(g,"Party:").grid(row=1,column=0,sticky="e",padx=3,pady=3)
    ttk.Combobox(g,textvariable=v["party"],values=plist,width=34,font=FN).grid(row=1,column=1,columnspan=3,sticky="w",padx=3)
    lbl(g,"Pay Mode:").grid(row=2,column=0,sticky="e",padx=3,pady=3)
    ttk.Combobox(g,textvariable=v["pay_mode"],values=["Cash","Cheque","NEFT","RTGS","UPI","DD"],
                 width=12,font=FN,state="readonly").grid(row=2,column=1,sticky="w",padx=3)
    lbl(g,"Amount Rs.:").grid(row=2,column=2,sticky="e",padx=3)
    tk.Entry(g,textvariable=v["amount"],width=14,font=("Tahoma",10,"bold"),bg=WHITE,relief="sunken").grid(row=2,column=3,sticky="w",padx=3)
    lbl(g,"Cheque/Ref:").grid(row=3,column=0,sticky="e",padx=3,pady=3)
    fld(g,v["ch_no"],w=15).grid(row=3,column=1,sticky="w",padx=3)
    lbl(g,"Ch. Date:").grid(row=3,column=2,sticky="e",padx=3)
    _ch_date_e=fld(g,v["ch_date"],w=12); _ch_date_e.grid(row=3,column=3,sticky="w",padx=3)
    attach_date_segments(_ch_date_e)
    lbl(g,"Bank:").grid(row=4,column=0,sticky="e",padx=3,pady=3)
    fld(g,v["bank"],w=32).grid(row=4,column=1,columnspan=3,sticky="w",padx=3)
    lbl(g,"Narration:").grid(row=5,column=0,sticky="e",padx=3,pady=3)
    fld(g,v["narration"],w=36).grid(row=5,column=1,columnspan=3,sticky="w",padx=3)

    rf=tk.Frame(pane,bg=BG,padx=4,pady=6); pane.add(rf,minsize=320)
    lbl(rf,f"{title} Register",font=FN_B,fg=BLUE).pack(anchor="w")
    cols2=("Vr No","Date","Party","Mode","Amount")
    vtbl=Table(rf,cols2,{"Vr No":75,"Date":82,"Party":172,"Mode":70,"Amount":90},height=18)
    vtbl.pack(fill="both",expand=True)
    rows_cache=[None]

    def load():
        conn=get_db()
        rws=conn.execute(f"SELECT r.id,r.vr_no,r.vr_date,p.name,r.pay_mode,r.amount FROM {table} r JOIN parties p ON r.party_code=p.code ORDER BY r.id DESC LIMIT 300").fetchall()
        conn.close()
        vtbl.load([(r["vr_no"],r["vr_date"],r["name"],r["pay_mode"],f"Rs.{r['amount']:,.2f}") for r in rws])
        rows_cache[0]=rws

    def new():
        for k in v: v[k].set("")
        v["vr_date"].set(date.today().strftime("%d-%m-%Y")); v["pay_mode"].set("Cash")
        v["vr_no"].set(next_no(table,"vr_no",prefix)); current_id[0]=None

    def save():
        ps=v["party"].get(); pc=parties.get(ps)
        if not pc:
            for k,val in parties.items():
                if ps.lower() in k.lower(): pc=val; break
        if not pc: messagebox.showerror("Error","Select valid party.",parent=win); return
        try: amt=float(v["amount"].get() or 0)
        except: messagebox.showerror("Error","Invalid amount.",parent=win); return
        if amt<=0: messagebox.showerror("Error","Amount must be > 0.",parent=win); return
        td=parse_date(v["vr_date"].get())
        conn=get_db()
        try:
            if current_id[0]:
                conn.execute(f"UPDATE {table} SET vr_date=?,party_code=?,pay_mode=?,amount=?,ch_no=?,ch_date=?,bank=?,narration=? WHERE id=?",
                             (td,pc,v["pay_mode"].get(),amt,v["ch_no"].get(),v["ch_date"].get(),v["bank"].get(),v["narration"].get(),current_id[0]))
            else:
                conn.execute(f"INSERT INTO {table} (vr_no,vr_date,party_code,pay_mode,amount,ch_no,ch_date,bank,narration,created_by) VALUES (?,?,?,?,?,?,?,?,?,?)",
                             (v["vr_no"].get(),td,pc,v["pay_mode"].get(),amt,v["ch_no"].get(),v["ch_date"].get(),v["bank"].get(),v["narration"].get(),master.current_user))
            conn.commit(); load(); messagebox.showinfo("Saved","Voucher saved!",parent=win)
        except Exception as e: messagebox.showerror("Error",str(e),parent=win)
        finally: conn.close()

    def delete():
        if not current_id[0]: return
        if messagebox.askyesno("Confirm","Delete?",parent=win):
            conn=get_db(); conn.execute(f"DELETE FROM {table} WHERE id=?",(current_id[0],)); conn.commit(); conn.close()
            new(); load()

    def select(e=None):
        s=vtbl.selected()
        if not s or not rows_cache[0]: return
        for r in rows_cache[0]:
            if r["vr_no"]==s[0]:
                current_id[0]=r["id"]
                conn=get_db()
                rec=conn.execute(f"SELECT r.*,p.name as pname FROM {table} r JOIN parties p ON r.party_code=p.code WHERE r.id=?",(r["id"],)).fetchone()
                conn.close()
                if rec:
                    d=dict(rec)
                    v["vr_no"].set(d["vr_no"]); v["vr_date"].set(fmt_date(d["vr_date"]))
                    for k,val in parties.items():
                        if val==d["party_code"]: v["party"].set(k); break
                    v["pay_mode"].set(d["pay_mode"]); v["amount"].set(str(d["amount"]))
                    v["ch_no"].set(d["ch_no"] or ""); v["ch_date"].set(str(d["ch_date"] or ""))
                    v["bank"].set(d["bank"] or ""); v["narration"].set(d["narration"] or "")
                break

    vtbl.on_double(select)
    win.add_toolbar_btns([("New",new),("Save",save),("Delete",delete),("Cancel",win.destroy)])
    load()
    return win


# ══════════════════════════════════════════════════════════════════
#  REPORTS
# ══════════════════════════════════════════════════════════════════
class AamadRegister(tk.Toplevel):
    def __init__(self,master):
        key="AamadRegister"
        if key in _OPEN_WINDOWS and _OPEN_WINDOWS[key].winfo_exists():
            _OPEN_WINDOWS[key].lift(); _OPEN_WINDOWS[key].focus_force(); return
        super().__init__(master); _OPEN_WINDOWS[key]=self
        self.protocol("WM_DELETE_WINDOW", lambda *_: (_OPEN_WINDOWS.pop(key,None), self.destroy()))
        self.title("Report Filter (Aamad Register)")
        self.wm_transient(master); self.lift(); self.focus_force()
        self.after(50, lambda *_: _restore_win_buttons(self))
        self.configure(bg=BG); self.geometry("500x320"); self.grab_set()
        _setup_mini_bar(self, "Aamad Register")
        tb=tk.Frame(self,bg=BG,bd=1,relief="raised"); tb.pack(fill="x")
        ok_btn=tbtn(tb,"OK",self._run); ok_btn.pack(side="left",padx=4,pady=3)
        tk.Label(tb,text="||",bg=BG).pack(side="left")
        tbtn(tb,"Cancel",self.destroy,takefocus=False).pack(side="left",padx=4)
        f=tk.Frame(self,bg=CREAM,padx=20,pady=15,bd=1,relief="sunken"); f.pack(fill="both",expand=True,padx=10,pady=10)
        lbl(f,"From Date",bg=CREAM).grid(row=0,column=0,sticky="e",padx=6,pady=4)
        self.d1=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        _d1e=fld(f,self.d1,w=13); _d1e.grid(row=0,column=1,sticky="w",padx=4); attach_date_segments(_d1e)
        lbl(f,"To Date",bg=CREAM).grid(row=0,column=2,sticky="e",padx=6)
        self.d2=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        _d2e=fld(f,self.d2,w=13); _d2e.grid(row=0,column=3,sticky="w",padx=4); attach_date_segments(_d2e)
        self.all_var=tk.IntVar()
        all_cb=tk.Checkbutton(f,text="All",variable=self.all_var,bg=CREAM,font=FN,takefocus=True)
        all_cb.grid(row=0,column=4,padx=6)
        conn=get_db()
        all_kisans=[""]+ [r["name"] for r in conn.execute("SELECT name FROM parties WHERE party_type='Farmer' AND active=1 ORDER BY name").fetchall()]
        all_vyaparis=[""]+ [r["name"] for r in conn.execute("SELECT name FROM parties WHERE party_type='Merchant' AND active=1 ORDER BY name").fetchall()]
        villages=[""]+ [r["name"] for r in conn.execute("SELECT name FROM villages ORDER BY name").fetchall()]
        items=[""]+ [r["name"] for r in conn.execute("SELECT name FROM items ORDER BY name").fetchall()]
        conn.close()
        kisans=list(all_kisans)
        vyaparis=list(all_vyaparis)
        self.kv=tk.StringVar(); self.vv=tk.StringVar(); self.vill_v=tk.StringVar()
        self.iv=tk.StringVar(); self.kbn1=tk.StringVar(); self.kbn2=tk.StringVar()
        combos=[]
        for i,(label,var,vals) in enumerate([
            ("Kisan",self.kv,kisans),("Vyapari",self.vv,vyaparis),
            ("Villege",self.vill_v,villages),("Item Name",self.iv,items)]):
            lbl(f,label,bg=CREAM).grid(row=1+i,column=0,sticky="e",padx=6,pady=4)
            cb=ttk.Combobox(f,textvariable=var,values=vals,width=35,font=FN)
            cb.grid(row=1+i,column=1,columnspan=4,sticky="w",padx=4)
            combos.append(cb)
        kisan_cb,vyapari_cb,village_cb,item_cb=combos
        lbl(f,"KBN From",bg=CREAM).grid(row=5,column=0,sticky="e",padx=6,pady=4)
        kbn1e=fld(f,self.kbn1,w=10); kbn1e.grid(row=5,column=1,sticky="w",padx=4)
        lbl(f,"To",bg=CREAM).grid(row=5,column=2,sticky="e",padx=4)
        kbn2e=fld(f,self.kbn2,w=10); kbn2e.grid(row=5,column=3,sticky="w",padx=4)

        # Live search on kisan and vyapari comboboxes
        attach_search_drop(kisan_cb, kisans, f, next_widget=vyapari_cb)
        attach_search_drop(vyapari_cb, vyaparis, f, next_widget=ok_btn)

        def _refresh_party_lists(*_):
            if self.all_var.get():
                new_k=list(all_kisans); new_v=list(all_vyaparis)
            else:
                try:
                    fd=parse_date(self.d1.get()); td=parse_date(self.d2.get())
                except: return
                conn=get_db()
                new_k=[""]+[r["name"] for r in conn.execute(
                    """SELECT DISTINCT p.name FROM kisan_bills kb
                       LEFT JOIN parties p ON kb.kisan_code=p.code
                       WHERE kb.trn_date BETWEEN ? AND ? AND p.name IS NOT NULL
                       ORDER BY p.name""",(fd,td)).fetchall()]
                new_v=[""]+[r["name"] for r in conn.execute(
                    """SELECT DISTINCT p.name FROM kisan_bills kb
                       LEFT JOIN parties p ON kb.vyapari_code=p.code
                       WHERE kb.trn_date BETWEEN ? AND ? AND p.name IS NOT NULL
                       ORDER BY p.name""",(fd,td)).fetchall()]
                conn.close()
            kisans.clear(); kisans.extend(new_k)
            vyaparis.clear(); vyaparis.extend(new_v)
            kisan_cb["values"]=kisans; vyapari_cb["values"]=vyaparis
            if self.kv.get() not in kisans: self.kv.set("")
            if self.vv.get() not in vyaparis: self.vv.set("")

        self.d1.trace_add("write", lambda *_: self.after(400, _refresh_party_lists))
        self.d2.trace_add("write", lambda *_: self.after(400, _refresh_party_lists))
        self.all_var.trace_add("write", lambda *_: _refresh_party_lists())
        _refresh_party_lists()  # initial filter for today's date

        # Tab chain: OK → From Date → To Date → All → Kisan → Vyapari → OK
        chain=[ok_btn, _d1e, _d2e, all_cb, kisan_cb, vyapari_cb]
        for w in [village_cb, item_cb, kbn1e, kbn2e]:
            w.config(takefocus=False)
        def _tab_to(w):
            w.focus_set()
            if isinstance(w, tk.Entry): w.selection_range(0,'end')
        def _make_tab(i):
            nxt=chain[(i+1)%len(chain)]
            prv=chain[(i-1)%len(chain)]
            def _fwd(e,w=nxt): _tab_to(w); return 'break'
            def _bwd(e,w=prv): _tab_to(w); return 'break'
            chain[i].bind('<Tab>',           _fwd)
            chain[i].bind('<Shift-Tab>',     _bwd)
            chain[i].bind('<ISO_Left_Tab>',  _bwd)
        for i in range(len(chain)): _make_tab(i)
        ok_btn.bind('<Return>', lambda e: ok_btn.invoke())
        ok_btn.bind('<space>',  lambda e: ok_btn.invoke())
        all_cb.bind('<Return>', lambda e: all_cb.invoke())
        self.after(50, lambda *_: ok_btn.focus_set())

    def _run(self):
        self.destroy()
        AamadResult(self.master,self.d1.get(),self.d2.get(),
                    self.kv.get(),self.vv.get(),self.iv.get(),self.all_var.get())


class AamadResult(tk.Toplevel):
    def __init__(self,master,d1,d2,kisan,vyapari,item,all_dates):
        super().__init__(master); self.title("Aamad Register")
        self.wm_transient(master); self.lift(); self.focus_force()
        self.after(50, lambda *_: _restore_win_buttons(self))
        self.configure(bg=BG); self.geometry("1100x600")
        _setup_mini_bar(self, "Aamad Register")
        self._rows=[]; self._d1=d1; self._d2=d2; self._all_dates=all_dates

        # Toolbar with Print Selected button
        tb=tk.Frame(self,bg=BG,bd=1,relief="raised"); tb.pack(fill="x")
        tbtn(tb,"Print Selected",self._print_selected).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Print All",self._print_all).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Save PDF",self._save_pdf).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Close",self.destroy).pack(side="left",padx=4,pady=3)
        lbl(tb,"  (Ctrl+Click or Shift+Click to select multiple rows)",fg="#666666").pack(side="left",padx=8)

        # Header: register name + date range
        hf=tk.Frame(self,bg=BG); hf.pack(fill="x",pady=(6,0))
        tk.Label(hf,text="Aamad Register",font=("Tahoma",14,"bold","underline"),
                 bg=BG,fg=BLUE).pack()
        date_txt=(f"from Date  {d1}  to  {d2}") if not all_dates else "All Dates"
        tk.Label(hf,text=date_txt,font=("Tahoma",9),bg=BG,fg="#333333").pack(pady=(1,4))

        cols=("Sr","Bill No","Date","Kisan","Bags","Rate","Total Wt","Net Wt","Amount","Net Amt","Vyapari","CC","CL","Old Bal","Advance","Kiraya","Bhada","Less Wg","Item")

        sb=tk.Frame(self,bg=CREAM,pady=3); sb.pack(fill="x",side="bottom")
        self.tv_lbl=tk.StringVar()
        tk.Label(sb,textvariable=self.tv_lbl,bg=CREAM,fg=BLUE,font=FN_B).pack(side="left",padx=8)

        conn=get_db()
        q="""SELECT kb.id,kb.trn_no,kb.trn_date,p1.name as kname,p2.name as vname,
            COALESCE(i.name,'-') as iname,kb.total_bags,kb.total_wg,kb.net_wg,
            kb.rate,kb.amount,kb.cc_cl,kb.net_amt,kb.cc_pct,kb.cl_rate,
            kb.less_wg,kb.net_fact,kb.old_bal,kb.advance,kb.kiraya,kb.freight
            FROM kisan_bills kb
            LEFT JOIN parties p1 ON kb.kisan_code=p1.code
            LEFT JOIN parties p2 ON kb.vyapari_code=p2.code
            LEFT JOIN items i ON kb.item_code=i.code WHERE 1=1"""
        params=[]
        if not all_dates:
            try:
                fd=parse_date(d1); td=parse_date(d2)
                q+=" AND kb.trn_date BETWEEN ? AND ?"; params+=[fd,td]
            except: pass
        if kisan: q+=" AND p1.name=?"; params.append(kisan)
        if vyapari: q+=" AND p2.name=?"; params.append(vyapari)
        if item: q+=" AND i.name=?"; params.append(item)
        q+=" ORDER BY kb.trn_date,kb.trn_no"
        self._rows=conn.execute(q,params).fetchall(); conn.close()

        def fn(v):
            v=float(v); return str(int(v)) if v==int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
        table_rows=[]
        t_bags=0; t_total_wg=0.0; t_net_wg=0.0; t_amount=0.0; t_net_amt=0.0
        t_cc=0.0; t_cl=0.0; t_old=0.0; t_adv=0.0; t_kiraya=0.0; t_freight=0.0
        for i,r in enumerate(self._rows):
            cc = round(float(r["amount"] or 0) * float(r["cc_pct"] or 0) / 100, 2)
            cl = round(float(r["total_wg"] or 0) * float(r["cl_rate"] or 0) / 100, 2)
            t_bags+=r["total_bags"]; t_total_wg+=float(r["total_wg"] or 0)
            t_net_wg+=float(r["net_wg"] or 0); t_amount+=float(r["amount"] or 0)
            t_net_amt+=float(r["net_amt"] or 0)
            t_cc+=cc; t_cl+=cl
            t_old+=float(r["old_bal"] or 0); t_adv+=float(r["advance"] or 0)
            t_kiraya+=float(r["kiraya"] or 0); t_freight+=float(r["freight"] or 0)
            table_rows.append((
                i+1,r["trn_no"],fmt_date(r["trn_date"]),r["kname"],
                r["total_bags"],fn(r["rate"]),f"{float(r['total_wg'] or 0):.3f}",fn(r['net_wg']),
                fn(r['amount']),f"{int(float(r['net_amt'] or 0))}.00",r["vname"],fn(cc),fn(cl),
                fn(r["old_bal"] or 0),fn(r["advance"] or 0),fn(r["kiraya"] or 0),fn(r["freight"] or 0),
                fn(r["less_wg"] or 0),r["iname"]))
        hi_idx = set()
        if table_rows:
            hi_idx.add(len(table_rows))
            table_rows.append((
                "","","","TOTAL :",
                t_bags,"",f"{t_total_wg:.3f}",fn(t_net_wg),
                fn(t_amount),f"{int(t_net_amt)}.00",fn(round(t_cc+t_cl,2))+" =",fn(round(t_cc,2)),fn(round(t_cl,2)),
                fn(round(t_old,2)),fn(round(t_adv,2)),
                fn(round(t_kiraya,2)),fn(round(t_freight,2)),"",""))

        wids=_auto_col_widths(cols, table_rows)
        self.tbl=Table(self,cols,wids,height=18,multiselect=True,center_cols=set(cols))
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.load(table_rows, highlight_rows=hi_idx)

        tw=sum(float(r["net_wg"] or 0) for r in self._rows); ta=sum(float(r["amount"] or 0) for r in self._rows)
        self.tv_lbl.set(f"Total: {len(self._rows)}   Net Wt: {tw:.3f} KG   Amount: Rs.{ta:,.0f}   |   Select rows to print")

    def _get_selected_rows(self):
        sel=self.tbl.selected_items()
        if not sel: return []
        selected=[]
        for vals in sel:
            trn_no=str(vals[1])  # vals[0]=Sr, vals[1]=Trn No
            for r in self._rows:
                if str(r["trn_no"])==trn_no: selected.append(r); break
        return selected

    def _print_selected(self):
        rows=self._get_selected_rows()
        if not rows:
            messagebox.showinfo("","Select at least one row to print.\n(Use Ctrl+Click or Shift+Click to select multiple)",parent=self); return
        self._do_print(rows)

    def _print_all(self):
        if not self._rows: return
        self._do_print(list(self._rows))

    def _do_print(self, rows):
        try:
            self._do_print_html(rows)
        except Exception as e:
            import traceback
            messagebox.showerror("Print Error", traceback.format_exc(), parent=self)

    def _do_print_html(self, rows):
        import tempfile, webbrowser, html as _html
        def fn(v):
            try:
                f = float(v)
                if f == int(f): return str(int(f))
                return f"{f:.2f}".rstrip("0").rstrip(".")
            except: return str(v) if v is not None else ""

        headers = ["S.No","Bill No","Date","Kisan Name","Bags","Rate",
                   "Total Wg","Net Wg","Amount","Net Amt","Vyapari Name","CC","CL",
                   "Old Bal","Advance","Kiraya","Bhada","Less Wg","Item"]

        t_bags=t_twg=t_nwg=t_amt=t_net_amt=t_cc=t_cl=t_old=t_adv=t_kiraya=t_freight=0.0
        row_htmls = []
        for i, r in enumerate(rows, 1):
            cc = round(float(r["amount"] or 0) * float(r["cc_pct"] or 0) / 100, 2)
            cl = round(float(r["total_wg"] or 0) * float(r["cl_rate"] or 0) / 100, 2)
            t_bags    += int(r["total_bags"] or 0)
            t_twg     += float(r["total_wg"] or 0);   t_nwg     += float(r["net_wg"] or 0)
            t_amt     += float(r["amount"] or 0);      t_net_amt += float(r["net_amt"] or 0)
            t_cc      += cc;                           t_cl      += cl
            t_old     += float(r["old_bal"] or 0);     t_adv     += float(r["advance"] or 0)
            t_kiraya  += float(r["kiraya"] or 0);      t_freight += float(r["freight"] or 0)
            cells = [str(i), str(r["trn_no"]), fmt_date(r["trn_date"]),
                     str(r["kname"] or ""), str(r["total_bags"]),
                     fn(r["rate"]), f"{float(r['total_wg'] or 0):.3f}", fn(r["net_wg"]),
                     fn(r["amount"]), f"{int(float(r['net_amt'] or 0))}.00", str(r["vname"] or ""),
                     fn(cc), fn(cl), fn(r["old_bal"]), fn(r["advance"]),
                     fn(r["kiraya"] or 0), fn(r["freight"] or 0), fn(r["less_wg"] or 0), str(r["iname"] or "")]
            tds = "".join(f"<td>{_html.escape(str(c))}</td>" for c in cells)
            row_htmls.append(f"<tr>{tds}</tr>")

        total_cells = ["","","","TOTAL :", fn(t_bags), "",
                       f"{t_twg:.3f}", fn(round(t_nwg,2)),
                       fn(round(t_amt,2)), f"{int(t_net_amt)}.00",
                       fn(round(t_cc+t_cl,2)) + " =",
                       fn(round(t_cc,2)), fn(round(t_cl,2)),
                       fn(round(t_old,2)), fn(round(t_adv,2)),
                       fn(round(t_kiraya,2)), fn(round(t_freight,2)), "", ""]
        total_tds = "".join(f"<td><b>{_html.escape(str(c))}</b></td>" for c in total_cells)
        total_row = f'<tr class="total">{total_tds}</tr>'

        header_html = "".join(f"<th>{h}</th>" for h in headers)
        date_line = (f'<div class="reg-date">from Date {_html.escape(self._d1)} to {_html.escape(self._d2)}</div>'
                     if not self._all_dates else '')

        ROWS_PER_PAGE = 8
        pages = []
        for start in range(0, len(row_htmls), ROWS_PER_PAGE):
            chunk = row_htmls[start:start+ROWS_PER_PAGE]
            is_last = (start + ROWS_PER_PAGE >= len(row_htmls))
            pages.append(
                f'<div class="page">'
                f'<div class="page-header"><div class="reg-title">Aamad Register</div>{date_line}</div>'
                f'<table><thead><tr>{header_html}</tr></thead><tbody>'
                + "\n".join(chunk)
                + (total_row if is_last else "")
                + f'</tbody></table></div>'
            )

        html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  @media print {{
    @page {{ size: landscape; margin: 4mm; }}
    .page {{ page-break-after: always; }}
    .page:last-child {{ page-break-after: avoid; }}
  }}
  body {{ font-family: Arial, sans-serif; font-size: 11pt; font-weight: bold; margin: 0; padding: 0; }}
  .page {{ padding: 3mm; box-sizing: border-box; }}
  .page-header {{ text-align: center; margin-bottom: 4mm; }}
  .reg-title {{ font-size: 16pt; font-weight: bold; text-decoration: underline; }}
  .reg-date {{ font-size: 11pt; font-weight: bold; margin-top: 2mm; }}
  table {{ border-collapse: collapse; width: 100%; table-layout: auto; }}
  th, td {{ border: 1.5px solid #333; padding: 5px 6px; white-space: nowrap; text-align: center; font-weight: bold; }}
  th {{ background: white; color: black; font-size: 11pt; font-weight: 900; border-bottom: 2.5px solid #000; }}
  td {{ background: white; font-size: 11pt; }}
  tr.total td {{ border-top: 3px solid #000; border-bottom: 3px solid #000; background: #f0f0f0; color: #000; font-size: 12pt; font-weight: 900; }}
</style>
</head>
<body>
{"".join(reversed(pages))}
<script>window.onload=function(){{setTimeout(function(){{window.print();}},400);}}</script>
</body></html>"""

        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False,
                                          encoding="utf-8", prefix="aamad_reg_")
        tmp.write(html); tmp.close()
        webbrowser.open("file://" + tmp.name)

    def _save_pdf(self):
        if not self._rows:
            messagebox.showinfo("No Data","No records to save.",parent=self); return
        from tkinter import filedialog
        date_label=f"{self._d1}_to_{self._d2}".replace("/","-").replace("\\","-") if not self._all_dates else "All"
        fn=filedialog.asksaveasfilename(parent=self,title="Save Aamad Register PDF",
            defaultextension=".pdf",initialfile=f"AamadRegister_{date_label}.pdf",
            filetypes=[("PDF File","*.pdf"),("All Files","*.*")])
        if not fn: return
        try:
            from reportlab.lib.pagesizes import landscape, A4
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            def fv(v):
                try:
                    f=float(v); return str(int(f)) if f==int(f) else f"{f:.2f}".rstrip("0").rstrip(".")
                except: return str(v) if v is not None else ""
            headers=["Sr","Bill No","Date","Kisan","Bags","Rate","T.Wt","N.Wt","Amount","Net Amt","Vyapari","CC","CL","Old Bal","Adv","Kiraya","Bhada","Less","Item"]
            data=[headers]
            t_bags=t_twg=t_nwg=t_amt=t_net=t_cc=t_cl=t_old=t_adv=t_kir=t_fr=0.0
            for i,r in enumerate(self._rows,1):
                cc=round(float(r["amount"] or 0)*float(r["cc_pct"] or 0)/100,2)
                cl=round(float(r["total_wg"] or 0)*float(r["cl_rate"] or 0)/100,2)
                t_bags+=int(r["total_bags"] or 0); t_twg+=float(r["total_wg"] or 0)
                t_nwg+=float(r["net_wg"] or 0); t_amt+=float(r["amount"] or 0)
                t_net+=float(r["net_amt"] or 0); t_cc+=cc; t_cl+=cl
                t_old+=float(r["old_bal"] or 0); t_adv+=float(r["advance"] or 0)
                t_kir+=float(r["kiraya"] or 0); t_fr+=float(r["freight"] or 0)
                data.append([str(i),str(r["trn_no"]),fmt_date(r["trn_date"]),str(r["kname"] or ""),
                    str(r["total_bags"]),fv(r["rate"]),f"{float(r['total_wg'] or 0):.3f}",fv(r["net_wg"]),
                    fv(r["amount"]),f"{int(float(r['net_amt'] or 0))}.00",str(r["vname"] or ""),
                    fv(cc),fv(cl),fv(r["old_bal"] or 0),fv(r["advance"] or 0),
                    fv(r["kiraya"] or 0),fv(r["freight"] or 0),fv(r["less_wg"] or 0),str(r["iname"] or "")])
            data.append(["","","","TOTAL",str(int(t_bags)),"",f"{t_twg:.3f}",fv(round(t_nwg,2)),
                fv(round(t_amt,2)),f"{int(t_net)}.00",fv(round(t_cc+t_cl,2))+"=",
                fv(round(t_cc,2)),fv(round(t_cl,2)),fv(round(t_old,2)),fv(round(t_adv,2)),
                fv(round(t_kir,2)),fv(round(t_fr,2)),"",""])
            W,H=landscape(A4)
            # Explicit column widths (mm) for 19 cols — Sr,BillNo,Date,Kisan,Bags,Rate,T.Wt,N.Wt,Amt,NetAmt,Vyapari,CC,CL,OldBal,Adv,Kiraya,Bhada,Less,Item
            cw=[c*mm for c in [6,13,15,30,8,11,13,13,15,15,28,11,11,13,11,11,11,9,15]]
            doc=SimpleDocTemplate(fn,pagesize=landscape(A4),leftMargin=8*mm,rightMargin=8*mm,topMargin=12*mm,bottomMargin=8*mm)
            styles=getSampleStyleSheet()
            title_p=Paragraph("<b><u>Aamad Register</u></b>",styles["Title"])
            date_txt=f"from Date {self._d1} to {self._d2}" if not self._all_dates else "All Dates"
            date_p=Paragraph(date_txt,styles["Normal"])
            tbl=Table(data,colWidths=cw,repeatRows=1)
            tbl.setStyle(TableStyle([
                ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
                ("FONTSIZE",(0,0),(-1,-1),7),
                ("ALIGN",(0,0),(-1,-1),"CENTER"),
                ("GRID",(0,0),(-1,-1),0.5,colors.black),
                ("BACKGROUND",(0,0),(-1,0),colors.lightgrey),
                ("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold"),
                ("LINEABOVE",(0,-1),(-1,-1),1.5,colors.black),
                ("LINEBELOW",(0,-1),(-1,-1),1.5,colors.black),
            ]))
            doc.build([title_p,Spacer(1,3*mm),date_p,Spacer(1,3*mm),tbl])
            messagebox.showinfo("Saved",f"PDF saved to:\n{fn}",parent=self)
        except Exception:
            import traceback
            messagebox.showerror("PDF Error",traceback.format_exc(),parent=self)

    def _show_print_win(self,text,fname):
        import tempfile,subprocess,sys,os
        win=tk.Toplevel(self); win.title("Print Preview"); win.configure(bg=WHITE); win.geometry("600x580")
        sf=tk.Frame(win,bg=WHITE); sf.pack(fill="both",expand=True)
        sb=tk.Scrollbar(sf,orient="vertical"); sb.pack(side="right",fill="y")
        txt=tk.Text(sf,font=("Courier New",9),bg=WHITE,padx=10,pady=8,relief="flat",
                    width=56,yscrollcommand=sb.set,wrap="none")
        txt.pack(side="left",fill="both",expand=True)
        sb.config(command=txt.yview)
        txt.insert("1.0",text); txt.config(state="disabled")
        f=tk.Frame(win,bg=WHITE,pady=6); f.pack(fill="x")
        def do_print():
            tmp=tempfile.NamedTemporaryFile(mode='w',suffix='.txt',delete=False,
                encoding='utf-8',prefix=fname+"_"); tmp.write(text); tmp.close()
            try:
                if sys.platform=="win32": os.startfile(tmp.name,"print")
                else: subprocess.Popen(["lp",tmp.name])
            except: messagebox.showinfo("File",f"Saved at:\n{tmp.name}",parent=win)
        def save():
            from tkinter import filedialog
            fn=filedialog.asksaveasfilename(parent=win,defaultextension=".txt",
                initialfile=fname+".txt",filetypes=[("Text","*.txt"),("All","*.*")])
            if fn:
                with open(fn,"w",encoding="utf-8") as f2: f2.write(text)
                messagebox.showinfo("Saved",f"Saved to:\n{fn}",parent=win)
        def notepad():
            import tempfile,subprocess,sys,os
            tmp=tempfile.NamedTemporaryFile(mode='w',suffix='.txt',delete=False,encoding='utf-8'); tmp.write(text); tmp.close()
            try:
                if sys.platform=="win32": subprocess.Popen(["notepad.exe",tmp.name])
                else: subprocess.Popen(["gedit",tmp.name])
            except: pass
        tk.Button(f,text="System Print",command=lambda *_:_html_system_print(text,fname),bg="#00796B",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=8,cursor="hand2").pack(side="left",padx=4)
        tk.Button(f,text="Direct Print",command=lambda *_:_do_escpos(win,text),bg="#7B1FA2",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="🖨 Print",command=do_print,bg="#2196F3",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="💾 Save",command=save,bg="#4CAF50",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="📝 Notepad",command=notepad,bg="#FF9800",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="⚙ Printer",command=lambda *_:_ask_printer_name(win),bg="#607D8B",fg=WHITE,font=FN,relief="raised",bd=2,padx=5,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="✖ Close",command=win.destroy,bg=BTN,fg="black",font=FN,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="right",padx=4)


class VyapariPurchaseRegister(tk.Toplevel):
    MAX_SEL = 4

    def __init__(self,master):
        key="VyapariPurchaseRegister"
        if key in _OPEN_WINDOWS and _OPEN_WINDOWS[key].winfo_exists():
            _OPEN_WINDOWS[key].lift(); _OPEN_WINDOWS[key].focus_force(); return
        super().__init__(master); _OPEN_WINDOWS[key]=self
        self.protocol("WM_DELETE_WINDOW", lambda *_: (_OPEN_WINDOWS.pop(key,None), self.destroy()))
        self.title("Report Filter (Vyapari Purchase Register)")
        self.wm_transient(master); self.lift(); self.focus_force()
        self.after(50, lambda *_: _restore_win_buttons(self))
        self.configure(bg=BG); self.geometry("580x460"); self.grab_set()
        _setup_mini_bar(self, "Vyapari Purchase Register")
        tb=tk.Frame(self,bg=BG,bd=1,relief="raised"); tb.pack(fill="x")
        ok_btn=tbtn(tb,"OK",self._run); ok_btn.pack(side="left",padx=4,pady=3)
        tk.Label(tb,text="||",bg=BG).pack(side="left")
        tbtn(tb,"Clear",self._clear_all,takefocus=False).pack(side="left",padx=4)
        tbtn(tb,"Cancel",self.destroy,takefocus=False).pack(side="left",padx=4)


        f=tk.Frame(self,bg=CREAM,padx=16,pady=12,bd=1,relief="sunken")
        f.pack(fill="both",expand=True,padx=10,pady=10)

        # ── date row ──
        lbl(f,"From Date",bg=CREAM).grid(row=0,column=0,sticky="e",padx=6,pady=4)
        self.d1=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        _d1e=fld(f,self.d1,w=13); _d1e.grid(row=0,column=1,sticky="w",padx=4); attach_date_segments(_d1e)
        lbl(f,"To Date",bg=CREAM).grid(row=0,column=2,sticky="e",padx=6)
        self.d2=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        _d2e=fld(f,self.d2,w=13); _d2e.grid(row=0,column=3,sticky="w",padx=4); attach_date_segments(_d2e)
        self.all_var=tk.IntVar()
        all_cb=tk.Checkbutton(f,text="All Dates",variable=self.all_var,bg=CREAM,font=FN,takefocus=True)
        all_cb.grid(row=0,column=4,padx=6)

        # ── search box ──
        lbl(f,"Search Vyapari",bg=CREAM).grid(row=1,column=0,sticky="e",padx=6,pady=(8,2))
        self._sv=tk.StringVar()
        self._sv.trace_add("write",lambda *_:self._filter())
        _sv_e=fld(f,self._sv,w=32); _sv_e.grid(row=1,column=1,columnspan=4,sticky="w",padx=4,pady=(8,2))

        # ── selection counter label ──
        self._sel_lbl=tk.StringVar(value="Selected: 0 / 4")
        tk.Label(f,textvariable=self._sel_lbl,bg=CREAM,fg=BLUE,font=FN_B).grid(
            row=2,column=0,columnspan=5,sticky="w",padx=6,pady=(2,4))

        # ── scrollable checkbox list ──
        outer=tk.Frame(f,bd=1,relief="solid",bg="#cccccc")
        outer.grid(row=3,column=0,columnspan=5,sticky="nsew",padx=4,pady=4)
        f.rowconfigure(3,weight=1)
        f.columnconfigure(4,weight=1)

        canvas=tk.Canvas(outer,bg=WHITE,highlightthickness=0)
        vsb=ttk.Scrollbar(outer,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right",fill="y")
        canvas.pack(side="left",fill="both",expand=True)

        self._cb_frame=tk.Frame(canvas,bg=WHITE)
        self._cb_win=canvas.create_window((0,0),window=self._cb_frame,anchor="nw")
        self._cb_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
            lambda e: canvas.itemconfig(self._cb_win,width=e.width))
        canvas.bind("<Button-4>",lambda e:canvas.yview_scroll(-1,"units"))
        canvas.bind("<Button-5>",lambda e:canvas.yview_scroll( 1,"units"))
        canvas.bind("<MouseWheel>",lambda e:canvas.yview_scroll(int(-e.delta/120),"units"))
        self._canvas=canvas

        conn=get_db()
        self._all_vyapari_list=[r["name"] for r in conn.execute(
            "SELECT name FROM parties WHERE party_type='Merchant' AND active=1 ORDER BY name").fetchall()]
        conn.close()
        self._vyapari_list=[]   # date-filtered subset, populated by _reload_list

        # IntVar per vyapari (all merchants); trace each for max-4 and counter
        self._vars={}
        for name in self._all_vyapari_list:
            v=tk.IntVar()
            v.trace_add("write",lambda *_, n=name: self._on_toggle(n))
            self._vars[name]=v

        # Wire date fields + All checkbox to reload list
        self.d1.trace_add("write", lambda *_: self.after(400, self._reload_list))
        self.d2.trace_add("write", lambda *_: self.after(400, self._reload_list))
        self.all_var.trace_add("write", lambda *_: self._reload_list())

        self._reload_list()   # initial load

        # Tab chain: OK → From Date → To Date → All Dates → Vyapari search → OK
        _vpr_chain=[ok_btn, _d1e, _d2e, all_cb, _sv_e]
        def _vpr_tab_to(w):
            w.focus_set()
            if isinstance(w, tk.Entry): w.selection_range(0,'end')
        def _vpr_make_tab(i):
            nxt=_vpr_chain[(i+1)%len(_vpr_chain)]
            prv=_vpr_chain[(i-1)%len(_vpr_chain)]
            def _fwd(e,w=nxt): _vpr_tab_to(w); return 'break'
            def _bwd(e,w=prv): _vpr_tab_to(w); return 'break'
            _vpr_chain[i].bind('<Tab>',          _fwd)
            _vpr_chain[i].bind('<Shift-Tab>',    _bwd)
            _vpr_chain[i].bind('<ISO_Left_Tab>', _bwd)
        for i in range(len(_vpr_chain)): _vpr_make_tab(i)
        ok_btn.bind('<Return>', lambda e: ok_btn.invoke())
        ok_btn.bind('<space>',  lambda e: ok_btn.invoke())
        all_cb.bind('<Return>', lambda e: all_cb.invoke())
        _sv_e.bind('<Return>',  lambda e: ok_btn.invoke())
        self.after(50, lambda *_: ok_btn.focus_set())

        # ── bill range ──
        lbl(f,"V. Bill From",bg=CREAM).grid(row=4,column=0,sticky="e",padx=6,pady=(6,4))
        self.vbn1=tk.StringVar()
        fld(f,self.vbn1,w=10).grid(row=4,column=1,sticky="w",padx=4)
        lbl(f,"To",bg=CREAM).grid(row=4,column=2,sticky="e",padx=4)
        self.vbn2=tk.StringVar()
        fld(f,self.vbn2,w=10).grid(row=4,column=3,sticky="w",padx=4)

    def _reload_list(self):
        """Fetch vyaparis who have bills in the selected date range, then rebuild."""
        conn=get_db()
        if self.all_var.get():
            rows=conn.execute(
                """SELECT DISTINCT p.name FROM vyapari_bills vb
                   LEFT JOIN parties p ON vb.vyapari_code=p.code
                   WHERE p.name IS NOT NULL ORDER BY p.name""").fetchall()
        else:
            try:
                fd=parse_date(self.d1.get()); td=parse_date(self.d2.get())
            except Exception:
                conn.close(); return
            rows=conn.execute(
                """SELECT DISTINCT p.name FROM vyapari_bills vb
                   LEFT JOIN parties p ON vb.vyapari_code=p.code
                   WHERE vb.bill_date BETWEEN ? AND ? AND p.name IS NOT NULL
                   ORDER BY p.name""", (fd, td)).fetchall()
        conn.close()
        self._vyapari_list=[r["name"] for r in rows]
        # Clear selections that are no longer in the list
        valid=set(self._vyapari_list)
        for name,v in self._vars.items():
            if v.get() and name not in valid:
                v.set(0)
        self._filter()

    def _build_checkboxes(self, names):
        for w in self._cb_frame.winfo_children(): w.destroy()
        if not names:
            tk.Label(self._cb_frame,text="No vyapari found for this date range.",
                     bg=WHITE,fg="#888888",font=FN).pack(padx=10,pady=10)
            return
        for name in names:
            tk.Checkbutton(self._cb_frame,text=name,variable=self._vars[name],
                           bg=WHITE,fg="black",font=FN,anchor="w",
                           activebackground="#e8f0ff").pack(fill="x",padx=6,pady=1)

    def _filter(self):
        txt=self._sv.get().lower()
        filtered=[n for n in self._vyapari_list if txt in n.lower()]
        self._build_checkboxes(filtered)

    def _on_toggle(self, name):
        selected=self._selected()
        if len(selected)>self.MAX_SEL:
            # Revert the just-checked box
            self._vars[name].set(0)
            messagebox.showwarning("Maximum 4",
                f"You can select a maximum of {self.MAX_SEL} vyaparis.",parent=self)
            return
        self._sel_lbl.set(f"Selected: {len(selected)} / {self.MAX_SEL}")

    def _selected(self):
        return [n for n,v in self._vars.items() if v.get()]

    def _clear_all(self):
        for v in self._vars.values(): v.set(0)
        self._sel_lbl.set("Selected: 0 / 4")

    def _run(self):
        selected=self._selected()
        self.destroy()
        VyapariPurchaseResult(self.master,self.d1.get(),self.d2.get(),selected,self.all_var.get())


class VyapariPurchaseResult(tk.Toplevel):
    def __init__(self,master,d1,d2,vyaparis,all_dates):
        super().__init__(master); self.title("Vyapari Purchase Register")
        self.wm_transient(master); self.lift(); self.focus_force()
        self.after(50, lambda *_: _restore_win_buttons(self))
        self.configure(bg=BG); self.geometry("1000x580")
        _setup_mini_bar(self, "Vyapari Purchase Register")
        self._rows=[]; self._d1=d1; self._d2=d2; self._all_dates=all_dates

        tb=tk.Frame(self,bg=BG,bd=1,relief="raised"); tb.pack(fill="x")
        tbtn(tb,"Print Selected",self._print_selected).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Print All",self._print_all).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Save PDF",self._save_pdf).pack(side="left",padx=4,pady=3)
        tbtn(tb,"Close",self.destroy).pack(side="left",padx=4,pady=3)
        lbl(tb,"  (Ctrl+Click or Shift+Click for multiple)",fg="#666666").pack(side="left",padx=8)

        # Header: register name + date range
        hf=tk.Frame(self,bg=BG); hf.pack(fill="x",pady=(6,0))
        tk.Label(hf,text="Vyapari Purchase Register",font=("Tahoma",14,"bold","underline"),
                 bg=BG,fg=BLUE).pack()
        date_txt=(f"from Date  {d1}  to  {d2}") if not all_dates else "All Dates"
        tk.Label(hf,text=date_txt,font=("Tahoma",9),bg=BG,fg="#333333").pack(pady=(1,4))

        cols=("Sr","Bill No","Date","Vyapari","T.Bags","Net Amt","Total Wg","Net Wg","Amount","Commission","Lever","Vardana","Mandi Tax","Other","Less Amt","Jaali Amt","Item")

        sb=tk.Frame(self,bg=CREAM,pady=3); sb.pack(fill="x",side="bottom")
        self.tv_lbl=tk.StringVar()
        tk.Label(sb,textvariable=self.tv_lbl,bg=CREAM,fg=BLUE,font=FN_B).pack(side="left",padx=8)

        conn=get_db()
        q="""SELECT vb.bill_no,vb.bill_date,p.name,vb.total_bags,vb.bags_return,vb.net_bags,
            vb.total_wg,vb.net_wg,vb.amount,vb.cc_amt,vb.cl_amt,vb.net_amt,
            vb.cc_amt_pct,vb.cl_amt_pct,vb.vardana,vb.mandi_tax,vb.other_charges,
            vb.total_amt,vb.less_amt,vb.jaali_amt,
            (SELECT GROUP_CONCAT(DISTINCT i.name)
             FROM vyapari_bill_items vbi
             JOIN kisan_bills kb ON vbi.kisan_bill_id=kb.id
             JOIN items i ON kb.item_code=i.code
             WHERE vbi.vbill_id=vb.id) as item_name
            FROM vyapari_bills vb LEFT JOIN parties p ON vb.vyapari_code=p.code WHERE 1=1"""
        params=[]
        if not all_dates:
            try:
                fd=parse_date(d1); td=parse_date(d2)
                q+=" AND vb.bill_date BETWEEN ? AND ?"; params+=[fd,td]
            except: pass
        if vyaparis:
            placeholders=",".join("?" for _ in vyaparis)
            q+=f" AND p.name IN ({placeholders})"; params+=list(vyaparis)
        q+=" ORDER BY vb.bill_date,vb.bill_no"
        self._rows=conn.execute(q,params).fetchall(); conn.close()

        def fn(v):
            v=float(v); return str(int(v)) if v==int(v) else f"{v:.2f}".rstrip("0").rstrip(".")
        table_rows=[]
        t_bags=0; t_cc=0.0; t_cl=0.0; t_vardana=0.0; t_mandi=0.0
        t_other=0.0; t_less=0.0; t_net_amt=0.0; t_total_wg=0.0; t_net_wg=0.0; t_amount=0.0; t_jaali=0.0
        for i,r in enumerate(self._rows):
            t_bags+=int(r["total_bags"] or 0)
            t_total_wg+=float(r["total_wg"] or 0); t_net_wg+=float(r["net_wg"] or 0)
            t_amount+=float(r["amount"] or 0)
            t_cc+=float(r["cc_amt"] or 0); t_cl+=float(r["cl_amt"] or 0)
            t_vardana+=float(r["vardana"] or 0)
            t_mandi+=float(r["mandi_tax"] or 0)
            t_other+=float(r["other_charges"] or 0)
            t_less+=float(r["less_amt"] or 0)
            t_net_amt+=float(r["net_amt"] or 0)
            t_jaali+=float(r["jaali_amt"] or 0)
            table_rows.append((
                i+1, r["bill_no"], fmt_date(r["bill_date"]), r["name"],
                r["total_bags"], f"{int(float(r['net_amt'] or 0))}.00",
                f"{float(r['total_wg'] or 0):.3f}", f"{float(r['net_wg'] or 0):.3f}", fn(r["amount"]),
                fn(r["cc_amt"] or 0), fn(r["cl_amt"] or 0), fn(r["vardana"] or 0),
                fn(r["mandi_tax"] or 0), fn(r["other_charges"] or 0), fn(r["less_amt"] or 0),
                fn(r["jaali_amt"] or 0), r["item_name"] or ""))
        hi_idx=set()
        if table_rows:
            hi_idx.add(len(table_rows))
            table_rows.append((
                "","","","TOTAL :", t_bags, f"{int(t_net_amt)}.00",
                f"{t_total_wg:.3f}", f"{t_net_wg:.3f}", fn(round(t_amount,2)),
                fn(round(t_cc,2)), fn(round(t_cl,2)), fn(round(t_vardana,2)),
                fn(round(t_mandi,2)), fn(round(t_other,2)), fn(round(t_less,2)),
                fn(round(t_jaali,2)), ""))

        wids=_auto_col_widths(cols, table_rows)
        self.tbl=Table(self,cols,wids,height=18,multiselect=True,center_cols=set(cols))
        self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        self.tbl.load(table_rows, highlight_rows=hi_idx)

        self.tv_lbl.set(f"Total: {len(self._rows)}   Net Amount: Rs.{t_net_amt:,.0f}   |   Select rows to print")

    def _get_selected_rows(self):
        sel=self.tbl.selected_items()
        if not sel: return []
        selected=[]
        for vals in sel:
            bill_no=str(vals[1])  # vals[0]=Sr, vals[1]=Bill No
            for r in self._rows:
                if r["bill_no"]==bill_no: selected.append(r); break
        return selected

    def _print_selected(self):
        rows=self._get_selected_rows()
        if not rows:
            messagebox.showinfo("","Select at least one row.\n(Ctrl+Click or Shift+Click for multiple)",parent=self); return
        self._do_print(rows)

    def _print_all(self):
        if not self._rows: return
        self._do_print(list(self._rows))

    def _do_print(self,rows):
        try:
            self._do_print_html(rows)
        except Exception as e:
            import traceback
            messagebox.showerror("Print Error", traceback.format_exc(), parent=self)

    def _do_print_html(self,rows):
        import tempfile, webbrowser, html as _html
        def fn(v):
            try:
                f=float(v)
                if f==int(f): return str(int(f))
                return f"{f:.2f}".rstrip("0").rstrip(".")
            except: return str(v) if v is not None else ""

        headers=["S.No","Bill No","Date","Vyapari","T.Bags",
                 "Net Amt","Total Wg","Net Wg","Amount","Commission","Lever","Vardana","Mandi Tax","Other","Less Amt","Jaali Amt","Item"]

        t_bags=0; t_cc=t_cl=t_vard=t_mandi=t_other=t_less=t_net=t_twg=t_nwg=t_amt=t_jaali=0.0

        row_htmls=[]
        for i,r in enumerate(rows,1):
            t_bags+=int(r["total_bags"] or 0)
            t_twg+=float(r["total_wg"] or 0); t_nwg+=float(r["net_wg"] or 0)
            t_amt+=float(r["amount"] or 0)
            t_cc+=float(r["cc_amt"] or 0); t_cl+=float(r["cl_amt"] or 0)
            t_vard+=float(r["vardana"] or 0)
            t_mandi+=float(r["mandi_tax"] or 0)
            t_other+=float(r["other_charges"] or 0)
            t_less+=float(r["less_amt"] or 0)
            t_net+=float(r["net_amt"] or 0)
            t_jaali+=float(r["jaali_amt"] or 0)
            cells=[i, r["bill_no"], fmt_date(r["bill_date"]), r["name"],
                   r["total_bags"], f"{int(float(r['net_amt'] or 0))}.00",
                   f"{float(r['total_wg'] or 0):.3f}", f"{float(r['net_wg'] or 0):.3f}", fn(r["amount"]),
                   fn(r["cc_amt"] or 0), fn(r["cl_amt"] or 0), fn(r["vardana"] or 0),
                   fn(r["mandi_tax"] or 0), fn(r["other_charges"] or 0), fn(r["less_amt"] or 0),
                   fn(r["jaali_amt"] or 0), r["item_name"] or ""]
            tds="".join(f"<td>{_html.escape(str(c) if c is not None else '')}</td>" for c in cells)
            row_htmls.append(f"<tr>{tds}</tr>")

        total_cells=["","","","TOTAL :", t_bags, f"{int(t_net)}.00",
                     f"{t_twg:.3f}", f"{t_nwg:.3f}", fn(round(t_amt,2)),
                     fn(round(t_cc,2)), fn(round(t_cl,2)), fn(round(t_vard,2)),
                     fn(round(t_mandi,2)), fn(round(t_other,2)), fn(round(t_less,2)),
                     fn(round(t_jaali,2)), ""]
        total_tds="".join(f"<td><b>{_html.escape(str(c))}</b></td>" for c in total_cells)
        total_row=f'<tr class="total">{total_tds}</tr>'

        header_html="".join(f"<th>{h}</th>" for h in headers)
        date_line=(f'<div class="reg-date">from Date {_html.escape(self._d1)} to {_html.escape(self._d2)}</div>'
                   if not self._all_dates else '')

        ROWS_PER_PAGE=8
        pages=[]
        for start in range(0,len(row_htmls),ROWS_PER_PAGE):
            chunk=row_htmls[start:start+ROWS_PER_PAGE]
            is_last=(start+ROWS_PER_PAGE>=len(row_htmls))
            pages.append(
                f'<div class="page">'
                f'<div class="page-header"><div class="reg-title">Vyapari Purchase Register</div>{date_line}</div>'
                f'<table><thead><tr>{header_html}</tr></thead><tbody>'
                +"\n".join(chunk)
                +(total_row if is_last else "")
                +f'</tbody></table></div>'
            )

        html=f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  @media print {{
    @page {{ size: landscape; margin: 4mm; }}
    .page {{ page-break-after: always; }}
    .page:last-child {{ page-break-after: avoid; }}
  }}
  body {{ font-family: Arial, sans-serif; font-size: 11pt; font-weight: bold; margin: 0; padding: 0; }}
  .page {{ padding: 3mm; box-sizing: border-box; }}
  .page-header {{ text-align: center; margin-bottom: 4mm; }}
  .reg-title {{ font-size: 16pt; font-weight: bold; text-decoration: underline; }}
  .reg-date {{ font-size: 11pt; font-weight: bold; margin-top: 2mm; }}
  table {{ border-collapse: collapse; width: 100%; table-layout: auto; }}
  th, td {{ border: 1.5px solid #333; padding: 5px 6px; white-space: nowrap; text-align: center; font-weight: bold; }}
  th {{ background: white; color: black; font-size: 11pt; font-weight: 900; border-bottom: 2.5px solid #000; }}
  td {{ background: white; font-size: 11pt; }}
  tr.total td {{ border-top: 3px solid #000; border-bottom: 3px solid #000; background: #f0f0f0; color: #000; font-size: 12pt; font-weight: 900; }}
</style>
</head>
<body>
{"".join(reversed(pages))}
<script>window.onload=function(){{setTimeout(function(){{window.print();}},400);}}</script>
</body></html>"""

        tmp=tempfile.NamedTemporaryFile(mode="w",suffix=".html",delete=False,
                                        encoding="utf-8",prefix="vyapari_reg_")
        tmp.write(html); tmp.close()
        webbrowser.open("file://"+tmp.name)

    def _save_pdf(self):
        if not self._rows:
            messagebox.showinfo("No Data","No records to save.",parent=self); return
        from tkinter import filedialog
        date_label=f"{self._d1}_to_{self._d2}".replace("/","-").replace("\\","-") if not self._all_dates else "All"
        fn=filedialog.asksaveasfilename(parent=self,title="Save Vyapari Purchase Register PDF",
            defaultextension=".pdf",initialfile=f"VyapariPurchaseRegister_{date_label}.pdf",
            filetypes=[("PDF File","*.pdf"),("All Files","*.*")])
        if not fn: return
        try:
            from reportlab.lib.pagesizes import landscape, A4
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            def fv(v):
                try:
                    f=float(v); return str(int(f)) if f==int(f) else f"{f:.2f}".rstrip("0").rstrip(".")
                except: return str(v) if v is not None else ""
            headers=["Sr","Bill No","Date","Vyapari","T.Bags","Net Amt","Total Wg","Net Wg",
                     "Amount","Commission","Lever","Vardana","Mandi Tax","Other","Less Amt","Jaali Amt","Item"]
            data=[headers]
            t_bags=t_cc=t_cl=t_vard=t_mandi=t_other=t_less=t_net=t_twg=t_nwg=t_amt=t_jaali=0.0
            for i,r in enumerate(self._rows,1):
                t_bags+=int(r["total_bags"] or 0)
                t_twg+=float(r["total_wg"] or 0); t_nwg+=float(r["net_wg"] or 0)
                t_amt+=float(r["amount"] or 0)
                t_cc+=float(r["cc_amt"] or 0); t_cl+=float(r["cl_amt"] or 0)
                t_vard+=float(r["vardana"] or 0); t_mandi+=float(r["mandi_tax"] or 0)
                t_other+=float(r["other_charges"] or 0); t_less+=float(r["less_amt"] or 0)
                t_net+=float(r["net_amt"] or 0); t_jaali+=float(r["jaali_amt"] or 0)
                data.append([str(i),str(r["bill_no"]),fmt_date(r["bill_date"]),str(r["name"] or ""),
                    str(r["total_bags"]),f"{int(float(r['net_amt'] or 0))}.00",f"{float(r['total_wg'] or 0):.3f}",f"{float(r['net_wg'] or 0):.3f}",
                    fv(r["amount"]),fv(r["cc_amt"] or 0),fv(r["cl_amt"] or 0),fv(r["vardana"] or 0),
                    fv(r["mandi_tax"] or 0),fv(r["other_charges"] or 0),fv(r["less_amt"] or 0),
                    fv(r["jaali_amt"] or 0),str(r["item_name"] or "")])
            data.append(["","","","TOTAL",str(int(t_bags)),f"{int(t_net)}.00",
                f"{t_twg:.3f}",f"{t_nwg:.3f}",fv(round(t_amt,2)),
                fv(round(t_cc,2)),fv(round(t_cl,2)),fv(round(t_vard,2)),
                fv(round(t_mandi,2)),fv(round(t_other,2)),fv(round(t_less,2)),
                fv(round(t_jaali,2)),""])
            W,H=landscape(A4)
            # Explicit column widths (mm) for 17 cols — Sr,BillNo,Date,Vyapari,T.Bags,NetAmt,TotalWg,NetWg,Amount,Commission,Lever,Vardana,MandiTax,Other,LessAmt,JaaliAmt,Item
            cw=[c*mm for c in [6,13,15,32,10,15,14,14,15,16,14,14,15,13,14,14,20]]
            doc=SimpleDocTemplate(fn,pagesize=landscape(A4),leftMargin=8*mm,rightMargin=8*mm,topMargin=12*mm,bottomMargin=8*mm)
            styles=getSampleStyleSheet()
            title_p=Paragraph("<b><u>Vyapari Purchase Register</u></b>",styles["Title"])
            date_txt=f"from Date {self._d1} to {self._d2}" if not self._all_dates else "All Dates"
            date_p=Paragraph(date_txt,styles["Normal"])
            tbl=Table(data,colWidths=cw,repeatRows=1)
            tbl.setStyle(TableStyle([
                ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
                ("FONTSIZE",(0,0),(-1,-1),7),
                ("ALIGN",(0,0),(-1,-1),"CENTER"),
                ("GRID",(0,0),(-1,-1),0.5,colors.black),
                ("BACKGROUND",(0,0),(-1,0),colors.lightgrey),
                ("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold"),
                ("LINEABOVE",(0,-1),(-1,-1),1.5,colors.black),
                ("LINEBELOW",(0,-1),(-1,-1),1.5,colors.black),
            ]))
            doc.build([title_p,Spacer(1,3*mm),date_p,Spacer(1,3*mm),tbl])
            messagebox.showinfo("Saved",f"PDF saved to:\n{fn}",parent=self)
        except Exception:
            import traceback
            messagebox.showerror("PDF Error",traceback.format_exc(),parent=self)

    def _show_print_win(self,text,fname):
        import tempfile,subprocess,sys,os
        win=tk.Toplevel(self); win.title("Print Preview"); win.configure(bg=WHITE); win.geometry("600x560")
        sf=tk.Frame(win,bg=WHITE); sf.pack(fill="both",expand=True)
        sb=tk.Scrollbar(sf,orient="vertical"); sb.pack(side="right",fill="y")
        txt=tk.Text(sf,font=("Courier New",9),bg=WHITE,padx=10,pady=8,relief="flat",
                    width=56,yscrollcommand=sb.set,wrap="none")
        txt.pack(side="left",fill="both",expand=True)
        sb.config(command=txt.yview)
        txt.insert("1.0",text); txt.config(state="disabled")
        f=tk.Frame(win,bg=WHITE,pady=6); f.pack(fill="x")
        def do_print():
            tmp=tempfile.NamedTemporaryFile(mode='w',suffix='.txt',delete=False,encoding='utf-8',prefix=fname+"_")
            tmp.write(text); tmp.close()
            try:
                if sys.platform=="win32": os.startfile(tmp.name,"print")
                else: subprocess.Popen(["lp",tmp.name])
            except: messagebox.showinfo("File",f"Saved at:\n{tmp.name}",parent=win)
        def save():
            from tkinter import filedialog
            fn=filedialog.asksaveasfilename(parent=win,defaultextension=".txt",
                initialfile=fname+".txt",filetypes=[("Text","*.txt"),("All","*.*")])
            if fn:
                with open(fn,"w",encoding="utf-8") as f2: f2.write(text)
                messagebox.showinfo("Saved",f"Saved:\n{fn}",parent=win)
        def notepad():
            tmp=tempfile.NamedTemporaryFile(mode='w',suffix='.txt',delete=False,encoding='utf-8'); tmp.write(text); tmp.close()
            try:
                if sys.platform=="win32": subprocess.Popen(["notepad.exe",tmp.name])
                else: subprocess.Popen(["gedit",tmp.name])
            except: pass
        tk.Button(f,text="System Print",command=lambda *_:_html_system_print(text,fname),bg="#00796B",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=8,cursor="hand2").pack(side="left",padx=4)
        tk.Button(f,text="Direct Print",command=lambda *_:_do_escpos(win,text),bg="#7B1FA2",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="🖨 Print",command=do_print,bg="#2196F3",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="💾 Save",command=save,bg="#4CAF50",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="📝 Notepad",command=notepad,bg="#FF9800",fg=WHITE,font=FN_B,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="⚙ Printer",command=lambda *_:_ask_printer_name(win),bg="#607D8B",fg=WHITE,font=FN,relief="raised",bd=2,padx=5,cursor="hand2").pack(side="left",padx=2)
        tk.Button(f,text="✖ Close",command=win.destroy,bg=BTN,fg="black",font=FN,relief="raised",bd=2,padx=6,cursor="hand2").pack(side="right",padx=4)


class VoucherRpt(tk.Toplevel):
    def __init__(self,master,table,title):
        key=f"VoucherRpt:{title}"
        if key in _OPEN_WINDOWS and _OPEN_WINDOWS[key].winfo_exists():
            _OPEN_WINDOWS[key].lift(); _OPEN_WINDOWS[key].focus_force(); return
        super().__init__(master); _OPEN_WINDOWS[key]=self
        self.protocol("WM_DELETE_WINDOW", lambda *_: (_OPEN_WINDOWS.pop(key,None), self.destroy()))
        self.title(title); self.configure(bg=BG); self.geometry("900x520")
        fb=tk.Frame(self,bg=BG,padx=6,pady=4); fb.pack(fill="x")
        lbl(fb,"From:").pack(side="left")
        self.d1=tk.StringVar(value=date.today().replace(day=1).strftime("%Y-%m-%d"))
        fld(fb,self.d1,w=12).pack(side="left",padx=3)
        lbl(fb,"To:").pack(side="left")
        self.d2=tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        fld(fb,self.d2,w=12).pack(side="left",padx=3)
        btn(fb,"Show",self._load,w=7).pack(side="left",padx=6)
        cols=("Vr No","Date","Party","Mode","Amount","Cheque No","Narration")
        wids={"Vr No":78,"Date":84,"Party":185,"Mode":80,"Amount":100,"Cheque No":90,"Narration":200}
        self.tbl=Table(self,cols,wids,height=18); self.tbl.pack(fill="both",expand=True,padx=6,pady=4)
        sb=tk.Frame(self,bg=CREAM,pady=3); sb.pack(fill="x",side="bottom")
        self.tv=tk.StringVar()
        tk.Label(sb,textvariable=self.tv,bg=CREAM,fg=BLUE,font=FN_B).pack(side="left",padx=8)
        self.table=table; self._load()

    def _load(self):
        conn=get_db()
        rows=conn.execute(f"SELECT r.vr_no,r.vr_date,p.name,r.pay_mode,r.amount,r.ch_no,r.narration FROM {self.table} r JOIN parties p ON r.party_code=p.code WHERE r.vr_date BETWEEN ? AND ? ORDER BY r.vr_date,r.id",(self.d1.get(),self.d2.get())).fetchall()
        conn.close()
        self.tbl.load([(r["vr_no"],r["vr_date"],r["name"],r["pay_mode"],f"Rs.{r['amount']:,.2f}",r["ch_no"] or "-",r["narration"] or "-") for r in rows])
        ta=sum(r["amount"] for r in rows)
        self.tv.set(f"Total: {len(rows)}   Amount: Rs.{ta:,.2f}")


class ChangePassword(Child):
    def __init__(self,master):
        super().__init__(master,"Change Password",380,240)
        if not self._child_ready: return
        self.centre()
        self.add_toolbar_btns([("Change",self._change),("Cancel",self.destroy)])
        f=tk.Frame(self,bg=BG,padx=30,pady=16); f.pack()
        self.old=tk.StringVar(); self.new=tk.StringVar(); self.conf=tk.StringVar()
        frow(f,"Current Password",self.old,0,show="*")
        frow(f,"New Password",self.new,1,show="*")
        frow(f,"Confirm Password",self.conf,2,show="*")

    def _change(self):
        if self.new.get()!=self.conf.get(): messagebox.showerror("Error","Passwords don't match.",parent=self); return
        conn=get_db(); u=conn.execute("SELECT * FROM users WHERE username=?",(self.master.current_user,)).fetchone()
        if not u or u["password"]!=hash_pw(self.old.get()):
            messagebox.showerror("Error","Current password wrong.",parent=self); conn.close(); return
        conn.execute("UPDATE users SET password=? WHERE username=?",(hash_pw(self.new.get()),self.master.current_user))
        conn.commit(); conn.close()
        messagebox.showinfo("Done","Password changed!",parent=self); self.destroy()


# ══════════════════════════════════════════════════════════════════
#  MAIN WINDOW
# ══════════════════════════════════════════════════════════════════
class MainWindow(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.current_user=user["username"]
        self._comp=get_company()
        self.title("Arat Vegitable")
        self.configure(bg=BG)
        self.geometry("1100x700")
        _set_app_icon(self)
        try: self.state("zoomed")
        except: self.attributes("-zoomed",True)
        self._build_menu(); self._build_toolbar()
        self._build_statusbar()
        self._build_workspace()
        self.bind("<Control-Shift-Alt-R>", self._reset_license)
        self.bind("<Control-Shift-Alt-r>", self._reset_license)
        self.bind("<Unmap>", self._on_app_minimize)
        self.bind("<Map>",   self._on_app_restore)
        self.protocol("WM_DELETE_WINDOW", self._confirm_exit)

    def _on_app_minimize(self, event):
        if event.widget is not self: return
        for bar in list(_MINI_BARS):
            try:
                if bar.winfo_exists(): bar.withdraw()
            except: pass

    def _on_app_restore(self, event):
        if event.widget is not self: return
        for bar in list(_MINI_BARS):
            try:
                if bar.winfo_exists(): bar.deiconify()
            except: pass
        # Re-apply min/max buttons on all child windows (transient strips them on restore)
        for win in list(_WIN_STACK):
            try:
                if win.winfo_exists() and hasattr(win, "_restore_minmax"):
                    win.after(100, lambda *_: win._restore_minmax())
            except: pass

    def _build_menu(self):
        mb=tk.Menu(self,bg=BG,fg="black",font=FN,relief="flat",
                   activebackground=SEL,activeforeground=WHITE)
        self.config(menu=mb)
        def m(parent,label,items):
            mn=tk.Menu(parent,tearoff=0,bg=WHITE,fg="black",font=FN,
                       activebackground=SEL,activeforeground=WHITE)
            parent.add_cascade(label=label,menu=mn)
            for item in items:
                if item is None: mn.add_separator()
                else: mn.add_command(label=item[0],command=item[1])
        m(mb,"Master",[
            ("Company Master",            lambda *_:CompanyForm(self)),
            None,
            ("Party Master",              lambda *_:PartyForm(self,None,"Farmer",lambda *_:None)),
            ("Party Master - Search",     lambda *_:PartyMaster(self)),
            None,
            ("Item Master",               lambda *_:ItemMaster(self)),
            ("Bag Type Master",           lambda *_:BagTypeMaster(self)),
            ("Village Master",            lambda *_:VillageMaster(self)),
            None,
            ("User Master",               lambda *_:UserMaster(self)),
        ])
        m(mb,"Transactions",[
            ("Kisan Bill",      lambda *_:KisanBill(self)),
            ("Vyapari Bill",    lambda *_:VyapariBill(self)),
            None,
            ("Receipt Voucher", lambda *_:_voucher_form(self,"Receipt","receipts","RCP")),
            ("Payment Voucher", lambda *_:_voucher_form(self,"Payment","payments","PMT")),
        ])
        m(mb,"Report",[
            ("Aamad Register",            lambda *_:AamadRegister(self)),
            ("Vyapari Purchase Register", lambda *_:VyapariPurchaseRegister(self)),
            None,
            ("Receipt Register",  lambda *_:VoucherRpt(self,"receipts","Receipt Register")),
            ("Payment Register",  lambda *_:VoucherRpt(self,"payments","Payment Register")),
        ])
        m(mb,"Utility",[
            ("Change Password",  lambda *_:ChangePassword(self)),
            None,
            ("Backup Database",  self._backup),
            ("About",            self._about),
        ])
        mb.add_command(label="Log Off", command=self._logoff)
        mb.add_command(label="Exit",    command=self._exit)

    def _build_toolbar(self):
        tb=tk.Frame(self,bg=CREAM,bd=1,relief="sunken"); tb.pack(fill="x",side="top")
        self.cv=tk.StringVar(value=self._comp.get("name",COMP_NAME))
        tk.Label(tb,textvariable=self.cv,bg=CREAM,fg=BLUE,
                 font=("Tahoma",11,"bold"),padx=10,pady=3).pack(side="left")
        self._active_tb_btn=None
        tb_btns=[]
        def _make_tb_btn(label,cmd,parent):
            b=tk.Button(parent,text=label,command=lambda *_:None,bg=CREAM,fg=BLUE,font=FN_B,
                      relief="flat",cursor="hand2",padx=8,pady=2,activebackground="#d0e8ff")
            def _cb():
                if self._active_tb_btn and self._active_tb_btn.winfo_exists():
                    self._active_tb_btn.config(bg=CREAM,fg=BLUE)
                b.config(bg="#1565C0",fg=WHITE)
                self._active_tb_btn=b
                cmd()
            b.config(command=_cb)
            return b
        for label,cmd in [
            ("Exit",                     self._exit),
            ("Log Off",                  self._logoff),
            ("Vyapari Register",         lambda *_:VyapariPurchaseRegister(self)),
            ("Aamad Register",           lambda *_:AamadRegister(self)),
            ("Vyapari Bill",             lambda *_:VyapariBill(self)),
            ("Kisan Bill",               lambda *_:KisanBill(self))]:
            b=_make_tb_btn(label,cmd,tb); b.pack(side="right",padx=2)
            tb_btns.append(b)

        # Tab / Shift-Tab cycles through Home toolbar buttons; Enter invokes focused one
        n = len(tb_btns)
        for i, b in enumerate(tb_btns):
            b.bind("<Tab>",          lambda e, j=i: (tb_btns[(j-1)%n].focus_set(), "break")[1])
            b.bind("<Shift-Tab>",    lambda e, j=i: (tb_btns[(j+1)%n].focus_set(), "break")[1])
            b.bind("<ISO_Left_Tab>", lambda e, j=i: (tb_btns[(j+1)%n].focus_set(), "break")[1])
            b.bind("<Return>",       lambda e, b=b: b.invoke())
            b.config(highlightthickness=2, highlightbackground=CREAM, highlightcolor=CREAM)
            b.bind("<FocusIn>",  lambda e, b=b: b.config(highlightbackground="#2196F3", highlightcolor="#2196F3", bg="#BBDEFB", fg=BLUE))
            b.bind("<FocusOut>", lambda e, b=b: b.config(highlightbackground=CREAM, highlightcolor=CREAM, bg=CREAM, fg=BLUE))

    def _build_workspace(self):
        self.ws=tk.Frame(self,bg="#808080"); self.ws.pack(fill="both",expand=True)
        tk.Label(self.ws,text=self._comp.get("name",COMP_NAME),
                 bg="#808080",fg=WHITE,font=("Tahoma",18,"bold")).place(relx=0.5,rely=0.42,anchor="center")
        tk.Label(self.ws,text="Mandi Management System  |  Use the menu above to access all features",
                 bg="#808080",fg="#dddddd",font=FN).place(relx=0.5,rely=0.52,anchor="center")

    def _build_statusbar(self):
        sb=tk.Frame(self,bg=CREAM,bd=1,relief="sunken"); sb.pack(fill="x",side="bottom")
        tk.Label(sb,text=f"Login By :  {self.current_user.upper()}",
                 bg=CREAM,fg="black",font=FN,padx=10).pack(side="left")
        tk.Label(sb,text=f"Developed By : {DEV_NAME}",
                 bg=CREAM,fg="#555555",font=FN,padx=10).pack(side="right")
        self.cl=tk.Label(sb,bg=CREAM,fg="black",font=FN,padx=10); self.cl.pack(side="right")
        self._tick()

    def _tick(self):
        self.cl.config(text=datetime.now().strftime("%d-%m-%Y  %I:%M:%S %p"))
        self.after(1000, lambda *_: self._tick())

    def _refresh_title(self):
        self._comp=get_company(); self.cv.set(self._comp.get("name",""))

    def _backup(self):
        ts=datetime.now().strftime("%d-%m-%Y_%I-%M-%S_%p")
        dest=os.path.join(BASE_DIR,f"Backup_{ts}.db")
        try: shutil.copy2(DB_PATH,dest); messagebox.showinfo("Backup",f"Backed up to:\n{dest}")
        except Exception as e: messagebox.showerror("Error",str(e))

    def _about(self):
        messagebox.showinfo("About",
            f"{COMP_NAME}\nMandi Management System v3.0\n\n"
            f"Developed by: {DEV_NAME}\n"
            "Email: aniwyte@gmail.com\n\n"
            "Features:\n"
            "  Kisan Bill with multiple bag types (A/R buttons)\n"
            "  Vyapari Bill linked from Kisan Bills\n"
            "  CC+CL, Kiraya (@), Freight calculations\n"
            "  NET FACT = 105 (net weight calculation)\n"
            "  Receipt & Payment Vouchers\n"
            "  Aamad Register, Vyapari Purchase Register\n"
            "  Print Bill & Print Takpatti (thermal)\n"
            "  Party Master with Bank A/c, PAN, Village\n"
            "  Village Master with Rate of Kiraya\n\n"
            f"Database: {DB_PATH}")

    def _reset_license(self, e=None):
        pw = simpledialog.askstring("Reset License", "Enter master password:", show="*", parent=self)
        if pw is None: return
        if _master_ok(pw):
            try: os.remove(LICENSE_PATH)
            except: pass
            _activate()
            messagebox.showinfo("Reset", "License reset and re-activated on this PC.", parent=self)
        else:
            messagebox.showerror("Error", "Wrong password.", parent=self)

    def _logoff(self):
        if messagebox.askyesno("Log Off","Log off current user?"):
            self.destroy(); LoginWindow().mainloop()

    def _confirm_exit(self):
        try:
            import winsound; winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except: pass
        dlg=tk.Toplevel(self); dlg.title("Close Application")
        dlg.configure(bg="white"); dlg.resizable(False,False)
        dlg.grab_set(); dlg.focus_force()
        tk.Label(dlg,text="⚠",font=("Tahoma",28),bg="white",fg="#e65100").pack(pady=(18,4))
        tk.Label(dlg,text="Do you want to close the Application?",
                 font=("Tahoma",11,"bold"),bg="white",fg="#333333").pack(padx=30)
        bf=tk.Frame(dlg,bg="white",pady=14); bf.pack()
        def _do_exit():
            dlg.destroy(); self.destroy()
        ok_btn=tk.Button(bf,text="OK",command=_do_exit,width=9,
                         bg="#c62828",fg="white",font=("Tahoma",10,"bold"),
                         relief="flat",cursor="hand2")
        ok_btn.pack(side="left",padx=8)
        tk.Button(bf,text="Cancel",command=dlg.destroy,width=9,
                  bg="#555555",fg="white",font=("Tahoma",10,"bold"),
                  relief="flat",cursor="hand2").pack(side="left",padx=8)
        ok_btn.focus_set()
        dlg.bind("<Return>",lambda e:_do_exit())
        dlg.bind("<Escape>",lambda e:dlg.destroy())
        dlg.update_idletasks()
        x=self.winfo_x()+(self.winfo_width()-dlg.winfo_width())//2
        y=self.winfo_y()+(self.winfo_height()-dlg.winfo_height())//2
        dlg.geometry(f"+{x}+{y}")

    def _exit(self): self._confirm_exit()


# ══════════════════════════════════════════════════════════════════
#  LOGIN WINDOW
# ══════════════════════════════════════════════════════════════════
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        try:
            ttk.Style(self).theme_use("clam")
        except Exception:
            pass
        _set_app_icon(self)
        self.withdraw()  # hide root — only the login dialog should appear
        self._show_login()

    def _show_login(self):
        dlg=tk.Toplevel(self); dlg.title("Login"); dlg.configure(bg=BG)
        dlg.resizable(False,False)
        dlg.protocol("WM_DELETE_WINDOW",self.destroy)
        # Left blue panel
        lp=tk.Frame(dlg,bg="#1565C0",width=115); lp.pack(side="left",fill="y"); lp.pack_propagate(False)
        tk.Label(lp,text="AMARJEET\nTRADING\nCOMPANY",bg="#1565C0",fg=WHITE,
                 font=("Tahoma",11,"bold"),justify="right",anchor="e").pack(expand=True,fill="both",padx=8)
        # Right form
        rp=tk.Frame(dlg,bg=BG,padx=18,pady=18); rp.pack(side="left",fill="both",expand=True)
        tk.Label(rp,text="User Name",bg=BG,fg=LBL,font=FN_B,anchor="w").pack(fill="x")
        uv=tk.StringVar(value="admin")
        ue=tk.Entry(rp,textvariable=uv,width=22,bg=WHITE,relief="sunken",bd=1,font=FN,
                    highlightthickness=1,highlightcolor=BLUE,highlightbackground="#aaaaaa")
        ue.pack(fill="x",pady=(2,8))
        tk.Label(rp,text="Password",bg=BG,fg=LBL,font=FN_B,anchor="w").pack(fill="x")
        pv=tk.StringVar()
        pe=tk.Entry(rp,textvariable=pv,show="*",width=22,bg=WHITE,relief="sunken",bd=1,font=FN,
                    highlightthickness=1,highlightcolor=BLUE,highlightbackground="#aaaaaa")
        pe.pack(fill="x",pady=(2,10))
        self.ev=tk.StringVar()
        tk.Label(rp,textvariable=self.ev,bg=BG,fg=RED,font=FN).pack()
        def do_login():
            conn=get_db()
            row=conn.execute("SELECT * FROM users WHERE username=? AND active=1",(uv.get().strip(),)).fetchone()
            conn.close()
            if row and row["password"]==hash_pw(pv.get().strip()):
                dlg.destroy(); self.destroy(); MainWindow(dict(row)).mainloop()
            else:
                self.ev.set("Invalid username or password!"); pv.set("")
        bf=tk.Frame(rp,bg=BG); bf.pack(fill="x")
        tk.Button(bf,text="Login",command=do_login,width=8,bg="#2196F3",fg=WHITE,
                  font=FN_B,relief="raised",bd=2,cursor="hand2").pack(side="left",padx=(0,8))
        tk.Button(bf,text="Cancel",command=self.destroy,width=8,
                  bg=BTN,font=FN,relief="raised",bd=2,cursor="hand2").pack(side="left")
        pe.bind("<Return>",lambda e:do_login())
        # Centre after all widgets are rendered
        def _centre():
            dlg.update_idletasks()
            sw=dlg.winfo_screenwidth(); sh=dlg.winfo_screenheight()
            w=dlg.winfo_width(); h=dlg.winfo_height()
            dlg.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")
            dlg.lift(); dlg.focus_force(); dlg.grab_set()
            pe.focus()
        dlg.after(10, lambda *_: _centre())


# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # ── License check ─────────────────────────────────────────────
    if not _check_license():
        activated = _show_activation_dialog()
        if not activated:
            import sys; sys.exit(0)

    if not os.path.exists(DB_PATH):
        import tkinter as _tk_warn
        _r = _tk_warn.Tk(); _r.withdraw()
        messagebox.showwarning(
            "Database Not Found",
            f"No existing database was found at:\n{DB_PATH}\n\n"
            "If you have an existing mandi_data.db file, close this and copy it to:\n"
            f"{BASE_DIR}\n\n"
            "Proceeding will create a NEW blank database."
        )
        _r.destroy()
    init_db()
    LoginWindow().mainloop()
