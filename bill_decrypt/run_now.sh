#!/bin/bash
# macOS：手動解密一次 inbox。用法：bash bill_decrypt/run_now.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/data/python_path.txt" ] || { echo "請先執行 install_mac.sh"; exit 1; }
cd "$HERE" && "$(cat data/python_path.txt)" -X utf8 bill_sync.py
