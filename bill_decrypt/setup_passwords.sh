#!/bin/bash
# macOS: enter statement passwords into the Keychain. Usage: bash bill_decrypt/setup_passwords.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/data/python_path.txt" ] || { echo "Run install_mac.sh first"; exit 1; }
"$(cat "$HERE/data/python_path.txt")" -X utf8 "$HERE/setup_passwords.py"
