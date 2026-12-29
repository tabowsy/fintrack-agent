#!/bin/bash
# install_mac.sh — macOS setup: creates a Python virtual environment, installs packages, runs bill_sync.py every 15 minutes via launchd
# Usage: in Terminal run  bash bill_decrypt/install_mac.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
mkdir -p data

PY_SYS="$(command -v python3 || true)"
if [ -z "$PY_SYS" ]; then
  echo "python3 not found. Install Python 3 (python.org or Homebrew: brew install python) and run this again."
  exit 1
fi
echo "Using Python: $PY_SYS"

# Use a separate virtual environment so the system / Homebrew Python is untouched
if [ ! -x data/venv/bin/python ]; then
  "$PY_SYS" -m venv data/venv
fi
PY="$HERE/data/venv/bin/python"
echo "Installing packages (keyring, pikepdf, pdfplumber, pymupdf)…"
"$PY" -m pip install --upgrade --quiet pip
"$PY" -m pip install --upgrade --quiet -r requirements.txt
echo "$PY" > data/python_path.txt

LABEL="com.fintrack-agent.billsync"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PY</string>
    <string>-X</string><string>utf8</string>
    <string>$HERE/bill_sync.py</string>
  </array>
  <key>WorkingDirectory</key><string>$HERE</string>
  <key>StartInterval</key><integer>900</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HERE/data/launchd.log</string>
  <key>StandardErrorPath</key><string>$HERE/data/launchd.log</string>
</dict>
</plist>
PL

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"

echo ""
echo "Done! Created the launchd job $LABEL: checks the inbox every 15 minutes and at sign-in, and decrypts new statements."
echo "Next: in Terminal run  bash \"$HERE/setup_passwords.sh\"  and enter your statement passwords (stored in the Keychain)."
case "$HERE" in
  "$HOME/Documents"*|"$HOME/Desktop"*|"$HOME/Downloads"*)
    echo ""
    echo "Note: this folder is under Documents/Desktop/Downloads, which macOS may block for background jobs."
    echo "Move the repo to ~/fintrack-agent and run this again, or add this under System Settings → Privacy & Security → Full Disk Access:"
    echo "  $PY"
    ;;
esac
