r"""
bill_sync.py — decrypts bank / credit-card statement PDFs in inbox\ and turns them into CSV.

Division of work:
  - The AI agent (Claude etc.) downloads encrypted statement PDFs with a Gmail connector into inbox\
    File name: <kind>_<received date YYYYMMDD>_<index>.pdf, e.g. ctbc_card_20261206_0.pdf
  - This program (scheduled every 15 minutes) only decrypts:
      inbox\*.pdf → decrypt with the password from the credential store → output\text\*.txt, summary.csv, transactions.csv
      Successfully decrypted originals move to data\encrypted\; files with a wrong password stay in inbox\ for the next run

This program never connects to the internet or touches Gmail. Passwords are read only from the OS secure store
(Windows Credential Manager / macOS Keychain) and are never printed or saved anywhere else.
"""
import csv
import datetime as dt
import io
import json
import logging
import re
import shutil
import sys
import traceback
from pathlib import Path

import keyring
import pdfplumber
import pikepdf

BASE = Path(__file__).resolve().parent
# Config lookup order: ../personal/config.json (yours, not in git) → ./config.json → ./config.example.json
CONFIG_CANDIDATES = [BASE.parent / "personal" / "config.json", BASE / "config.json", BASE / "config.example.json"]
CONFIG_PATH = next((p for p in CONFIG_CANDIDATES if p.exists()), None)
if CONFIG_PATH is None:
    sys.exit("Config not found: copy config.example.json to ../personal/config.json and keep only your banks")
CONFIG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
SERVICE = CONFIG.get("keyring_service", "bill-decrypt")
SOURCES = {s["key"]: s for s in CONFIG["statements"]}

INBOX = BASE / "inbox"
OUT = BASE / "output"
TEXT_DIR = OUT / "text"
PAGES_DIR = OUT / "pages"
DONE_DIR = BASE / "data" / "encrypted"
SUMMARY_CSV = OUT / "summary.csv"
TX_CSV = OUT / "transactions.csv"
LAST_RUN = OUT / "last_run.json"
LOG_FILE = BASE / "data" / "bill_sync.log"

for d in (INBOX, OUT, TEXT_DIR, DONE_DIR):
    d.mkdir(parents=True, exist_ok=True)

logging.basicConfig(filename=LOG_FILE, level=logging.INFO, encoding="utf-8",
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("bill_sync")

AMOUNT = r"-?[\d,]+(?:\.\d+)?"
DATE_RE = re.compile(r"^\s*(\d{2,4}[/.-]\d{1,2}[/.-]\d{1,2}|\d{1,2}/\d{1,2})\s+(.+?)\s+(" + AMOUNT + r")\s*$")
NAME_RE = re.compile(r"^(?P<key>[a-z_]+?)_(?P<date>\d{8})(?:_\d+)?$")


def secret(name):
    try:
        return keyring.get_password(SERVICE, name)
    except Exception:
        return None


def cjk(t):
    return sum(1 for ch in t if "\u4e00" <= ch <= "\u9fff")


def to_num(s):
    try:
        return float(s.replace(",", ""))
    except Exception:
        return None


def append_csv(path, header, rows):
    if not rows:
        return
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def decrypt_text(pdf_bytes, password, stem="doc"):
    """Try without a password first, then with the stored password. Returns (text, status)."""
    for pw in [""] + ([password] if password else []):
        try:
            with pikepdf.open(io.BytesIO(pdf_bytes), password=pw) as pdf:
                buf = io.BytesIO()
                pdf.save(buf)
            data = buf.getvalue()
            with pdfplumber.open(io.BytesIO(data)) as p:
                text = "\n".join((page.extract_text() or "") for page in p.pages)
            try:                                   # Some banks (CTBC) use fonts pdfplumber can't read as Chinese; retry with PyMuPDF
                import fitz
                with fitz.open(stream=data, filetype="pdf") as doc:
                    alt = "\n".join(page.get_text() for page in doc)
                    if cjk(alt) > cjk(text):
                        text = alt
                    if cjk(text) < 30:             # Still no readable Chinese: save each page as an image for the AI agent
                        PAGES_DIR.mkdir(parents=True, exist_ok=True)
                        for i, page in enumerate(doc):
                            page.get_pixmap(dpi=150).save(str(PAGES_DIR / f"{stem}_p{i+1}.png"))
            except ImportError:
                pass
            return text, "ok"
        except pikepdf.PasswordError:
            continue
    return None, "wrong or missing password"


def parse_summary(text):
    found, used = [], []
    for kw in sorted(CONFIG["summary_keywords"], key=len, reverse=True):
        for m in re.finditer(re.escape(kw) + r"[^\d\-\n]{0,20}(" + AMOUNT + ")", text):
            if any(m.start() < e and s < m.end() for s, e in used):
                continue
            val = to_num(m.group(1))
            if val is not None:
                found.append((kw, val))
                used.append((m.start(), m.end()))
                break
    return found


def parse_transactions(text):
    rows = []
    for line in text.splitlines():
        m = DATE_RE.match(line)
        if m and (amt := to_num(m.group(3))) is not None:
            rows.append((m.group(1), m.group(2).strip(), amt))
    return rows


def run():
    try:
        import fitz  # noqa: F401
        has_fitz = True
    except ImportError:
        has_fitz = False
    report = {"started": dt.datetime.now().isoformat(timespec="seconds"), "pymupdf": has_fitz,
              "processed": [], "waiting_password": [], "errors": []}
    pdfs = sorted(INBOX.glob("*.pdf"))
    for path in pdfs:
        m = NAME_RE.match(path.stem)
        src = SOURCES.get(m.group("key")) if m else None
        if not src:
            report["errors"].append(f"{path.name}: file name does not match any statement key in the config")
            continue
        try:
            got = dt.datetime.strptime(m.group("date"), "%Y%m%d").date().isoformat()
            text, status = decrypt_text(path.read_bytes(), secret(src["password"]), path.stem)
            if text is None:
                report["waiting_password"].append(f"{path.name} (credential store {SERVICE} / {src['password']})")
                continue
            (TEXT_DIR / f"{path.stem}.txt").write_text(text, encoding="utf-8")
            ref = f"text/{path.stem}.txt"
            append_csv(SUMMARY_CSV, ["received", "bank", "kind", "item", "amount", "source"],
                       [[got, src["bank"], src["kind"], k, v, ref] for k, v in parse_summary(text)])
            append_csv(TX_CSV, ["received", "bank", "kind", "date", "description", "amount", "source"],
                       [[got, src["bank"], src["kind"], d, desc, a, ref] for d, desc, a in parse_transactions(text)])
            shutil.move(str(path), DONE_DIR / path.name)
            report["processed"].append(path.name)
        except Exception as e:
            report["errors"].append(f"{path.name}: {e}")
            log.error("%s\n%s", path.name, traceback.format_exc())

    report["finished"] = dt.datetime.now().isoformat(timespec="seconds")
    report["ok"] = not report["errors"] and not report["waiting_password"]
    if pdfs or not LAST_RUN.exists():          # Don't overwrite the last result when the inbox is empty
        LAST_RUN.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    if pdfs:
        log.info("run: %s", json.dumps(report, ensure_ascii=False))
    return report


if __name__ == "__main__":
    try:
        print(json.dumps(run(), ensure_ascii=False, indent=1))
    except Exception as e:
        LAST_RUN.write_text(json.dumps({"ok": False, "errors": [str(e)],
                                        "started": dt.datetime.now().isoformat(timespec="seconds")},
                                       ensure_ascii=False, indent=1), encoding="utf-8")
        log.error(traceback.format_exc())
        print("Error:", e)
        sys.exit(1)
