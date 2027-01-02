# Card-payment balance check (suggested daily)

> Replace `{{SHEET_ID}}`, `{{USER_NAME}}` and `{{LANG}}` with the values from `personal\settings.md`, then use this as the instructions of a scheduled task. This task runs in the cloud: it only needs the Gmail and Google Sheets connectors, not the user's computer.

Why: statements arrive once a month, so when the user moves money into the account a card is paid from, the Sheet would still show "not enough to pay the card" until the next statement. Banks that send an instant email for each transfer let this task update the balance the same day.

Card-payment balance check for {{USER_NAME}}. Reply in {{LANG}}, briefly. Sheet: `{{SHEET_ID}}`; tabs `資產` (Assets), `記帳` (Ledger).

1. Read `資產`: the cash-account section (account, update date in column D, balance in column G) and the credit-card section (card, paying account, due date, amount due).
2. **Read instant transfer notifications** from the last 7 days with the Gmail connector — emails a bank sends right after a transfer, which state the time, amount, source account, destination account and usually the source's balance after the transfer (see `docs/banks.md` for which banks send them and their senders). For each one whose transfer time is later than the source account's update date:
   - Source account: if the email gives the balance after the transfer, set column G to it; otherwise subtract the amount. Set column D to the transfer date.
   - Destination: only if it is one of the user's own accounts in the cash section (match the bank code and the last digits of the account number against earlier `內部轉帳` rows in the Ledger) and the transfer time is later than that account's update date: add the amount to its balance and set its update date.
   - Ledger: add a row (date, source account, type `內部轉帳` for own accounts, otherwise `支出`; amount; description "to <destination>"; category `內部轉帳` or by recipient; counted `否` for own accounts, `是` otherwise; source "transfer notification <date time>") unless a row with the same date, account, amount and notification time already exists. Append the rows and read them back, as in AGENTS.md "Writing to the Ledger".
3. **Fix duplicates**: look at Ledger rows from the last 60 days for groups with the same date, account, amount and description. For each group, count the matching transactions in the source: the notification emails, or the statement text for statement rows. Mark every extra row as type `重複（已排除）`, counted `否`, source "duplicate of row N, excluded <date>". Don't delete rows. Mention it to the user only if the source can't settle how many there are.
4. **Check upcoming card payments**: for each card whose due date is within the next 3 days and whose amount due is more than 0, compare it with the paying account's balance.
5. **Notify only when useful**: if a payment is short, send one short message: card, due date, amount due, account balance, how much to transfer. If an earlier shortfall is now covered by a transfer you just recorded, send one line saying it is covered. Otherwise send nothing.

Updating `資產`: find each account's row by the name in column A right before writing and write only that row's D and G cells; never write the header row (`現金帳戶`) or a whole block. Read the section back afterwards: the header and every account must still be there exactly once.

Rules: only use numbers written in the emails; never guess a balance. Don't touch the Settings tab, the Forecast tab or any formula. Never request, enter or read passwords or ID numbers; never move money.
