#!/bin/bash
# macOS：停用背景解密（不會刪除帳單或密碼）。用法：bash bill_decrypt/uninstall_mac.sh
LABEL="com.fintrack-agent.billsync"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
echo "已停用 $LABEL。鑰匙圈裡的密碼在「鑰匙圈存取 → 搜尋 bill-decrypt」可以自己刪除。"
