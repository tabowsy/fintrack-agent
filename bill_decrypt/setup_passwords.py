"""
setup_passwords.py — 把帳單 PDF 密碼存進系統的安全儲存（Windows 認證管理員／macOS 鑰匙圈，透過 keyring）。
密碼由你自己在這個視窗輸入，畫面不會顯示，也不會寫進任何檔案。
直接按 Enter 可以跳過那一項（保留原本的設定）。
要設定哪幾項，依你的設定檔（../personal/config.json）裡用到的 password 名稱。
"""
import getpass
import json
from pathlib import Path

import keyring

BASE = Path(__file__).resolve().parent
for p in (BASE.parent / "personal" / "config.json", BASE / "config.json", BASE / "config.example.json"):
    if p.exists():
        CONFIG = json.loads(p.read_text(encoding="utf-8"))
        break
else:
    raise SystemExit("找不到設定檔，請先建立 ../personal/config.json")

SERVICE = CONFIG.get("keyring_service", "bill-decrypt")
HINTS = CONFIG.get("password_hints", {})
names = []
for s in CONFIG["statements"]:
    if s["password"] not in names:
        names.append(s["password"])

print("=== 帳單解密密碼設定 ===")
print("每一項輸入後按 Enter；直接按 Enter = 跳過。\n")
for name in names:
    exists = keyring.get_password(SERVICE, name) is not None
    mark = "（已設定）" if exists else "（未設定）"
    pw = getpass.getpass(f"{HINTS.get(name, name)} {mark}: ")
    if pw:
        keyring.set_password(SERVICE, name, pw.strip())
        print("  → 已儲存")
    else:
        print("  → 跳過")

print("\n完成。之後要改，再執行一次這個程式即可。")
input("按 Enter 關閉…")
