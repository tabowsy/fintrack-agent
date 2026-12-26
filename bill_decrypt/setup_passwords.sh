#!/bin/bash
# macOS：輸入各家帳單密碼，存進「鑰匙圈」。用法：bash bill_decrypt/setup_passwords.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/data/python_path.txt" ] || { echo "請先執行 install_mac.sh"; exit 1; }
"$(cat "$HERE/data/python_path.txt")" -X utf8 "$HERE/setup_passwords.py"
