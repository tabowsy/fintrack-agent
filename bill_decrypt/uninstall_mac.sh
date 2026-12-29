#!/bin/bash
# macOS: disable background decryption (statements and passwords are kept). Usage: bash bill_decrypt/uninstall_mac.sh
LABEL="com.fintrack-agent.billsync"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
echo "Disabled $LABEL. You can delete the passwords yourself in Keychain Access → search for bill-decrypt."
