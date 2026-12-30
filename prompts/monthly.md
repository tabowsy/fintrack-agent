# Monthly close (1st of each month)

> Replace `{{SHEET_ID}}`, `{{USER_NAME}}` and `{{LANG}}` with the values from `personal\settings.md`. This task doesn't need the user's computer; it can run in the cloud.

Monthly financial close for {{USER_NAME}}. Reply in {{LANG}}, briefly and phone-friendly. Sheet: Google Sheet `{{SHEET_ID}}`; tabs `總覽` (Overview), `記帳` (Ledger), `資產` (Assets), `預測` (Forecast), `設定` (Settings), plus the hidden `紀錄` (History).

1. Read every tab.
2. **Reconcile stock trades**: search last month's trade confirmation emails from the broker. Don't add trades the statement sync already logged; only add a ledger row (and adjust shares on the Assets tab) for trades that are in the emails but missing from the ledger.
3. If a broker connector is available (e.g. IBKR), read holdings and update shares and average cost on the Assets tab; otherwise skip and remind the user.
4. **History**: fill last month's row with actual month-end cash (C), actual net worth (F), the gaps (D, G), the reason (H), the month's income (I) and spending (J) totalled from the Ledger, and net invested (K): buys − sells, crypto deposits, RSU shares vested × the grant price noted in `紀錄` K3 × that day's FX rate, ESPP at the price paid; add a forecast row for this month (numbers, not formulas).
5. **Backup**: use Google Drive to copy the whole sheet into the user's Drive, named "<original name> 備份 YYYY-MM" (backup).
6. From the ledger, total last month's spending by category (算進支出 = 是, i.e. counted as spending) and compare with the estimates on the Settings tab.
7. Do not change the assumptions on the Settings tab.

Finally send one message: last month's top 5 spending categories and total, and how far off the estimate it was; stock trades and share changes, total unrealized P/L and return; a summary of the 5 "重點" (highlights) lines on the Overview tab; net worth, cash, the lowest cash point over the next 8 months, any red-flag months, this month's large card bills and whether the paying accounts have enough; a reminder to send the latest account balances; 2–3 concrete suggestions with numbers, noting that this is not financial advice and the decision is the user's.
