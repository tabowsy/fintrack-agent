<p align="center"><img src="docs/images/icon.png" width="96" alt="FinTrack icon"></p>

<h1 align="center">fintrack-agent</h1>

<p align="center"><b>A personal finance system run by your AI agent: bookkeeping, asset tracking and an 8-month cash forecast.</b><br>Cash, credit cards, Taiwan and US stocks and crypto in one Google Sheet — plus a full-screen FinTrack app on your phone.</p>

![FinTrack mobile app (demo data)](docs/images/screens.png)

<sub>All numbers, accounts and merchants in the screenshots are fictional demo data.</sub>

Your AI (Claude, Gemini or any agent with Gmail / Google Sheets tools) regularly finds statements in Gmail, hands them to a small program on your computer to decrypt, then categorizes every transaction, updates your assets and reminds you about upcoming payments. You never have to open a statement yourself.

## Why

Expense apps make you type everything in, net-worth apps can't see the future, and spreadsheets need constant upkeep. fintrack-agent connects all three:

- **Bookkeeping**: every card charge and transfer is categorized — without you typing it.
- **Net worth**: market value, cost and return for every account and holding at a glance.
- **Plus the future**: from your salary, fixed costs, instalments and bonuses it projects your cash at the end of each coming month, which month is tightest and whether your emergency fund is enough.

## What it does

- **Automatic bookkeeping**: splits credit-card statements into individual transactions; bank transfers, card payments and internal transfers are marked so nothing is counted twice
- **Asset tracking**: cash in every account, Taiwan and US stocks (live prices via GOOGLEFINANCE); share counts update from broker trade confirmations
- **Cash-flow forecast**: month-end cash and net worth for the next 8 months, with warnings when cash runs short or the emergency fund is low
- **Monthly close**: actual vs forecast, spending by category, concrete suggestions, plus a backup of the whole sheet

## Getting started

Tell your AI:

> Clone https://github.com/tabowsy/fintrack-agent and set it up for me following AGENTS.md.

The AI asks which banks you use, creates the Google Sheet, walks you through installing the decryption program and sets up the schedules. There's only one thing you do yourself: run setup_passwords (Windows: double-click `setup_passwords.bat`; macOS: `bash bill_decrypt/setup_passwords.sh`) and type your statement PDF passwords.

## Architecture

```
Gmail ──(AI downloads encrypted PDFs)──▶ bill_decrypt\inbox\
                                   │  background job (Windows Task Scheduler / macOS launchd, every 15 min)
                                   ▼  decrypts with passwords from Credential Manager / Keychain
                             bill_decrypt\output\ (full text, CSV, page images when text is unreadable)
                                   │
                         (AI reads and categorizes)
                                   ▼
                          Google Sheet: Overview / Ledger / Assets / Forecast / Settings
```

| Path | Contents |
|---|---|
| `AGENTS.md` | Setup and maintenance guide for AI agents (CLAUDE.md and GEMINI.md point to it) |
| `bill_decrypt\` | Decryption program (Python; Windows Task Scheduler or macOS launchd) |
| `docs\sheet-spec.md` | Google Sheet tabs, columns and formulas |
| `docs\banks.md` | Statement format notes per bank — PRs for your bank welcome |
| `docs\mobile-app.md` | Mobile app setup guide for AI agents |
| `prompts\` | Instruction templates for the scheduled tasks: statement sync, monthly close, card-payment balance check |
| `personal.example\` | Template for your own settings; copy to `personal\` (never uploaded) |
| `app\` | Mobile app (GitHub Pages page, icons, manifest) |
| `apps_script\` | Mobile app data endpoint (paste into your own sheet's Apps Script) |

## Mobile app (optional)

`app/` is a phone web app (GitHub Pages) you can add to your home screen: full-screen, with the FinTrack icon, reading live from your Google Sheet every time it opens. The UI is in English, the AI-written highlights stay in your language; dark by default, with a light mode.

| Home | Month by month | Bills board | Transactions | Allocation |
|---|---|---|---|---|
| ![](docs/images/s1_home.png) | ![](docs/images/s5_timeline.png) | ![](docs/images/s2_board.png) | ![](docs/images/s3_tx.png) | ![](docs/images/s4_assets.png) |
| Cash balance, income / expenses / saved, net worth in 8 months, AI highlights | Drag through past months (from your statements) and the 8-month forecast: net worth, investments, cash, income, expenses; tap a month to see its expense breakdown | Billed card payments (flagged when due soon), next month's fixed bills and instalments, one-offs | Group by date, account or category; filter expenses / income / transfers | ETFs / stocks / crypto / cash split, single-stock share vs a 30% target, holdings with weight and return |

The same address also works on a computer: wider screens get a dashboard layout.

![FinTrack on a desktop (demo data)](docs/images/desktop.png)

Setup:

1. Paste `apps_script/Code.gs` into your sheet's Extensions → Apps Script.
2. Deploy as a web app (execute as: me; access: anyone), put the URL ending in `/exec` into `WEBAPP_URL`, then run `setupApp`.
3. Open the setup link it emails to your Gmail on your phone and tap Safari's Share → Add to Home Screen.

You can share `https://tabowsy.github.io/fintrack-agent/app/` (the page holds no one's data) or fork and enable your own GitHub Pages. Full steps for AI agents: [`docs/mobile-app.md`](docs/mobile-app.md).

### How the app keeps your data private

```
Your Google Sheet ──▶ Your Apps Script (returns data only with the key) ──HTTPS──▶ Your phone
                         ▲
GitHub Pages only serves the page code and icons; it never handles data
```

- **No data on GitHub**: the page is an empty shell; anyone who opens it just sees "Not connected yet".
- **Everyone has their own endpoint**: the data endpoint is an Apps Script under your own Google account, reading only your own sheet. Other people's apps talk to their own endpoints — you can't see theirs and they can't see yours.
- **No key, no data**: `setupApp` generates a random key of about 244 bits (two random UUIDs), stores it in the script properties and emails it to your own Gmail. Requests without the correct key only get `unauthorized`.
- **Guessing is not practical**: at a billion guesses per second it would still take vastly longer than the age of the universe, and Apps Script rate-limits requests anyway. The realistic risk is the key leaking, not being guessed.
- **The key never reaches GitHub**: it sits after `#` in the URL, which browsers don't send to GitHub's servers; it's only sent over HTTPS to your own Apps Script when loading data.
- **What to watch**: anyone with that setup link can see your numbers, so don't forward the email or share screenshots of the URL. If it leaks, run `resetKey` and then `setupApp`; the old link stops working immediately.

## Privacy

- **Passwords never pass through the AI**: you type them; they're stored in Windows Credential Manager or the macOS Keychain and read only locally.
- **The decryption program has no network access** and never touches Gmail.
- **Your data isn't in the repo**: `personal\`, statement PDFs, decrypted output and CSVs are all in `.gitignore`. Your numbers live only in your Google Sheet and on your computer.

## Current limitations

- The decryption program supports Windows and macOS (on Linux you can run `bill_sync.py` from cron — PRs welcome)
- Banks: CTBC, Taishin, Taipei Fubon, Fubon Securities (see `docs/banks.md`)
- Automatic statement fetching needs an AI with Gmail tools; without one, drop PDFs into `bill_decrypt\inbox\` yourself

This is not a financial-advice tool. Forecasts are calculations from your own assumptions; the decisions are yours.

## License

MIT
