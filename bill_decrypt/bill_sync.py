r"""
bill_sync.py — 解密 inbox\ 裡的銀行／信用卡帳單 PDF，整理成 CSV。

分工：
  - AI agent（Claude 等）用 Gmail 連接器下載加密的帳單 PDF，放進 inbox\
    檔名格式：<種類>_<收信日YYYYMMDD>_<序號>.pdf，例如 ctbc_card_20261206_0.pdf
  - 這支程式（Windows 工作排程，每 15 分鐘看一次）只做解密：
      inbox\*.pdf → 用認證管理員裡的密碼解密 → output\text\*.txt、summary.csv、transactions.csv
      解密成功的原檔移到 data\encrypted\；密碼錯的留在 inbox\，下次再試

這支程式不連網路、不碰 Gmail。密碼只從系統安全儲存（Windows 認證管理員／macOS 鑰匙圈）讀取，不會印出或另存。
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
# 設定檔順序：../personal/config.json（你自己的，不進 git）→ ./config.json → ./config.example.json
CONFIG_CANDIDATES = [BASE.parent / "personal" / "config.json", BASE / "config.json", BASE / "config.example.json"]
CONFIG_PATH = next((p for p in CONFIG_CANDIDATES if p.exists()), None)
if CONFIG_PATH is None:
    sys.exit("找不到設定檔：請把 config.example.json 複製到 ../personal/config.json，只留下你有的銀行")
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
    """先試不帶密碼，再試認證管理員裡的密碼。回傳 (text, 狀態)。"""
    for pw in [""] + ([password] if password else []):
        try:
            with pikepdf.open(io.BytesIO(pdf_bytes), password=pw) as pdf:
                buf = io.BytesIO()
                pdf.save(buf)
            data = buf.getvalue()
            with pdfplumber.open(io.BytesIO(data)) as p:
                text = "\n".join((page.extract_text() or "") for page in p.pages)
            try:                                   # 有些銀行（中信）的字型 pdfplumber 讀不出中文，改用 PyMuPDF 再讀一次
                import fitz
                with fitz.open(stream=data, filetype="pdf") as doc:
                    alt = "\n".join(page.get_text() for page in doc)
                    if cjk(alt) > cjk(text):
                        text = alt
                    if cjk(text) < 30:             # 還是讀不出中文：把每頁存成圖片，給 AI agent 看
                        PAGES_DIR.mkdir(parents=True, exist_ok=True)
                        for i, page in enumerate(doc):
                            page.get_pixmap(dpi=150).save(str(PAGES_DIR / f"{stem}_p{i+1}.png"))
            except ImportError:
                pass
            return text, "ok"
        except pikepdf.PasswordError:
            continue
    return None, "密碼錯誤或尚未設定"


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
            report["errors"].append(f"{path.name}: 檔名對不到設定檔的種類")
            continue
        try:
            got = dt.datetime.strptime(m.group("date"), "%Y%m%d").date().isoformat()
            text, status = decrypt_text(path.read_bytes(), secret(src["password"]), path.stem)
            if text is None:
                report["waiting_password"].append(f"{path.name}（認證管理員 {SERVICE} / {src['password']}）")
                continue
            (TEXT_DIR / f"{path.stem}.txt").write_text(text, encoding="utf-8")
            ref = f"text/{path.stem}.txt"
            append_csv(SUMMARY_CSV, ["收信日", "銀行", "類型", "項目", "金額", "來源"],
                       [[got, src["bank"], src["kind"], k, v, ref] for k, v in parse_summary(text)])
            append_csv(TX_CSV, ["收信日", "銀行", "類型", "交易日", "說明", "金額", "來源"],
                       [[got, src["bank"], src["kind"], d, desc, a, ref] for d, desc, a in parse_transactions(text)])
            shutil.move(str(path), DONE_DIR / path.name)
            report["processed"].append(path.name)
        except Exception as e:
            report["errors"].append(f"{path.name}: {e}")
            log.error("%s\n%s", path.name, traceback.format_exc())

    report["finished"] = dt.datetime.now().isoformat(timespec="seconds")
    report["ok"] = not report["errors"] and not report["waiting_password"]
    if pdfs or not LAST_RUN.exists():          # inbox 沒東西就不覆蓋上次結果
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
        print("錯誤：", e)
        sys.exit(1)
