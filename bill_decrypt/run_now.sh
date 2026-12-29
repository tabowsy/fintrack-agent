#!/bin/bash
# macOS: decrypt the inbox once by hand. Usage: bash bill_decrypt/run_now.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/data/python_path.txt" ] || { echo "Run install_mac.sh first"; exit 1; }
cd "$HERE" && "$(cat data/python_path.txt)" -X utf8 bill_sync.py
