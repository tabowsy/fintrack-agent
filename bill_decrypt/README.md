# bill_decrypt

A small program that decrypts statement PDFs on your computer, for **Windows** and **macOS**. The AI puts encrypted PDFs in `inbox/`; a background job decrypts them every 15 minutes and writes results to `output/`. The program never connects to the internet or touches Gmail; passwords live only in Windows Credential Manager or the macOS Keychain.

## Install

First copy `config.example.json` to `../personal/config.json` and delete the banks you don't use. Both platforms need Python 3.

### Windows
1. Double-click `install.bat`: installs packages (keyring, pikepdf, pdfplumber, pymupdf) and creates the scheduled task **BillSync** (every 15 minutes and at sign-in).
2. Double-click `setup_passwords.bat`: type each statement's PDF password when prompted (nothing is shown while typing; press Enter to skip).

### macOS
1. In Terminal run `bash bill_decrypt/install_mac.sh`: creates a virtual environment in `data/venv`, installs packages and registers the launchd job `com.fintrack-agent.billsync` (every 15 minutes and at sign-in).
2. Run `bash bill_decrypt/setup_passwords.sh` and type each statement's PDF password; they're stored in the Keychain.
3. The first time the background job reads a password, macOS may ask for Keychain access — choose "Always Allow".
4. Keep the repo at `~/fintrack-agent`. If it's under Documents/Desktop/Downloads, macOS blocks the background job from reading files; add `data/venv/bin/python` under System Settings → Privacy & Security → Full Disk Access.

To change a password later, run setup_passwords again.

## Inbox file names

`<key>_<received date YYYYMMDD>_<index>.pdf`, where key matches a statement in the config, e.g. `taishin_card_20270106_0.pdf`.

## Output

| Location | Contents |
|---|---|
| `output\text\*.txt` | Full decrypted text of each statement |
| `output\pages\*.png` | Page images, when the text can't be read (fonts without a Chinese mapping) |
| `output\summary.csv` | Summary: amount due, balances, etc. |
| `output\transactions.csv` | Transaction lines found in the text |
| `output\last_run.json` | Result of the latest run; anything under `waiting_password` = that bank's password is missing or wrong |
| `data\encrypted\` | Original PDFs after processing |

All of these folders are in `.gitignore` and never committed.

## Other

- Run once by hand: Windows `run_now.bat`; macOS `bash bill_decrypt/run_now.sh`
- Disable: Windows — delete "BillSync" in Task Scheduler; macOS — `bash bill_decrypt/uninstall_mac.sh`
- Background log: `data/bill_sync.log` (macOS also `data/launchd.log`)
