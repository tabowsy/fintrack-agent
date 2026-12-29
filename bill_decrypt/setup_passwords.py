"""
setup_passwords.py — stores statement PDF passwords in the OS secure store (Windows Credential Manager / macOS Keychain, via keyring).
You type the passwords yourself in this window; nothing is shown and nothing is written to any file.
Press Enter to skip an entry (keeps the existing setting).
The entries come from the password names used in your config (../personal/config.json).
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
    raise SystemExit("Config not found; create ../personal/config.json first")

SERVICE = CONFIG.get("keyring_service", "bill-decrypt")
HINTS = CONFIG.get("password_hints", {})
names = []
for s in CONFIG["statements"]:
    if s["password"] not in names:
        names.append(s["password"])

print("=== Statement password setup ===")
print("Type each password and press Enter; Enter alone = skip.\n")
for name in names:
    exists = keyring.get_password(SERVICE, name) is not None
    mark = "(set)" if exists else "(not set)"
    pw = getpass.getpass(f"{HINTS.get(name, name)} {mark}: ")
    if pw:
        keyring.set_password(SERVICE, name, pw.strip())
        print("  → saved")
    else:
        print("  → skipped")

print("\nDone. Run this again any time to change a password.")
input("Press Enter to close…")
