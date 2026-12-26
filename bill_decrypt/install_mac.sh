#!/bin/bash
# install_mac.sh — macOS 安裝：建立 Python 虛擬環境、安裝套件、用 launchd 每 15 分鐘執行 bill_sync.py
# 用法：在「終端機」執行  bash bill_decrypt/install_mac.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
mkdir -p data

PY_SYS="$(command -v python3 || true)"
if [ -z "$PY_SYS" ]; then
  echo "找不到 python3。請先安裝 Python 3（python.org 或 Homebrew：brew install python）再執行一次。"
  exit 1
fi
echo "使用 Python：$PY_SYS"

# 用獨立的虛擬環境，避免動到系統或 Homebrew 的 Python
if [ ! -x data/venv/bin/python ]; then
  "$PY_SYS" -m venv data/venv
fi
PY="$HERE/data/venv/bin/python"
echo "安裝套件（keyring、pikepdf、pdfplumber、pymupdf）…"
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
echo "完成！已建立 launchd 工作「$LABEL」：每 15 分鐘和每次登入時檢查 inbox，有新帳單就解密。"
echo "下一步：在終端機執行  bash \"$HERE/setup_passwords.sh\"  輸入各家帳單密碼（存在鑰匙圈）。"
case "$HERE" in
  "$HOME/Documents"*|"$HOME/Desktop"*|"$HOME/Downloads"*)
    echo ""
    echo "注意：這個資料夾在「文件／桌面／下載項目」底下，macOS 可能不讓背景程式讀取。"
    echo "建議把 repo 移到 ~/fintrack-agent 再執行一次，或到「系統設定 → 隱私權與安全性 → 完整磁碟取用權限」加入："
    echo "  $PY"
    ;;
esac
