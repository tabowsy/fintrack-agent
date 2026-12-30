# Google Sheet specification

An AI agent follows this document to create a blank spreadsheet in the user's Google Drive. Every amount comes from the user or from statements — **never reuse example numbers**.

Tab names are in Chinese because the formulas, the sync prompts and the mobile app all refer to them. Tab order: `總覽` (Overview), `記帳` (Ledger), `資產` (Assets), `預測` (Forecast), `設定` (Settings), plus a hidden `紀錄` (History). Layout favors phone readability: few columns, large text, numbers formatted `#,##0`.

---

## 設定 — Settings (assumptions, entered by the user)

Column A is the item name, column B the value (blue text = editable), columns C/D the month or a note. At minimum these blocks:

| Block | Items |
|---|---|
| Monthly salary | Base salary, fixed allowances, ESPP contribution rate (can be 0), voluntary pension contribution rate, insured amounts and rates for labor and health insurance, monthly withholding tax |
| Monthly living expenses | Rent or mortgage, car loan, fuel, utilities, eating out (cost per meal on weekdays/weekends × days × meals, computed into a monthly figure) |
| Card bills | B = usual monthly card spending (average of the last 2–3 actual bills, excluding tax instalments); D = estimate for cards not yet billed in a month where another card already has a bill |
| Regular investing | Monthly DCA amount; optionally a row "temporarily reduced to X until month Y" and a row "remaining debit in a specific month" |
| One-off income/expenses | One row each: item, total amount, start month, number of instalments. Insurance instalments, income-tax instalments, annual taxes and bonuses go here; bonuses have an extra "withholding rate" row. Don't list items that already appear in actual card bills (e.g. travel), to avoid double counting |
| Stocks | Employer share price, exchange rate, RSU shares per quarter and vesting months, ESPP purchase months and discount (leave blank if none) |
| Account balances | Pulled from the Assets tab: cash total and each broker's market value, with a total row |

## 記帳 — Ledger (every transaction)

Row 1 title, row 2 rules, row 4 column headers, data from row 5. Row 4 is a basic filter; freeze the first 4 rows.

| Col | Name | Meaning |
|---|---|---|
| A | 日期 Date | `yyyy/mm/dd` |
| B | 帳戶 Account | e.g. bank account name, "X card", broker |
| C | 類型 Type | 支出 expense, 收入 income, 卡費 card payment, 內部轉帳 internal transfer, 投資 investment |
| D | 金額 Amount | Positive number, `#,##0` |
| E | 對象／說明 Payee / description | Merchant or transfer counterparty |
| F | 分類 Category | 餐飲 dining, 便利商店 convenience store, 超市 groceries, 購物 shopping, 停車 parking, 交通 transport, 加油 fuel, 汽車 car, 電信 phone, 訂閱 subscriptions, 旅遊 travel, 醫療健康 health, 稅金 tax, 保險 insurance, 房租 rent, 房貸 mortgage, 車貸 car loan, 投資 investing, 薪資 salary, 獎金 bonus, 股利 dividends, 卡費繳款 card payment, 內部轉帳 internal transfer, 待分類 uncategorized… |
| G | 算進支出 Counted as spending | 是 yes / 否 no. When a card has itemized lines, its card-payment row is 否; transfers between the user's own accounts and stock trades are 否, to avoid double counting |
| H | 來源 Source | Which statement or notification |

## 資產 — Assets

- Stocks (header on row 4): account, symbol, name, shares, price, currency, market value (TWD), average cost, cost (TWD), unrealized P/L, return. Price uses `GOOGLEFINANCE`; US stocks are multiplied by the exchange rate. Average cost is entered manually or by the sync task (blue text, original currency); cost = shares × average cost × rate; P/L = market value − cost; return = P/L ÷ cost, left blank where average cost is blank. Colors follow the Taiwanese convention: gains red, losses green. Total row at the bottom (sums only holdings with a cost).
- Cash accounts: account, type, purpose, update date, balance. Total row.
- Credit cards (billed, not yet paid): card, amount due, due date, paying account. Total row.

## 預測 — Forecast (this month plus the next 7, rolling)

- Row 4: column B is this month `=EOMONTH(TODAY(),-1)+1`, columns C–I add one month each, column J is the period total.
- Every item is computed from Settings; month-specific one-offs use "only when the month matches" formulas; instalments are divided by the number of instalments starting from the start month.
- Top to bottom:
  1. Income: base salary, allowances, bonuses → total income
  2. Payroll deductions: ESPP, pension contribution, labor insurance, health insurance, withholding tax, bonus withholding → take-home pay
  3. Living expenses: monthly expenses from Settings → total living expenses. The **card bills** row uses actual data where available:
     - This month: only amounts in the Assets credit-card section whose due date is this month and haven't been paid yet (already-paid bills aren't counted again).
     - Later months: use the billed amount when a bill is due that month; if only some cards are billed, add the Settings D estimate; if none, use the usual monthly estimate in Settings B.
  4. One-off expenses → one-off total
  5. Investing and cash: DCA, selling stock to raise cash → net cash flow, opening cash (this month = current cash, later = previous month-end), month-end cash
  6. Non-cash accumulation: ESPP, pension, RSU shares and value
  7. Assets and liabilities (month-end): cash, TW stocks, US stocks, employer stock, other → total assets; unpaid card bills and instalments → total liabilities; net worth
  8. Ratios and health: cash share of total assets, debt ratio, emergency-fund months (month-end cash ÷ monthly living expenses), monthly net-worth change, health (fund < 3 months shows "預備金偏低" low reserve; month-end cash < 0 shows "現金不足" cash shortfall)

## 總覽 — Overview (dashboard)

- Big number cards: net worth now, projected net worth at the end of the period, cash now, net-worth change over the period, monthly take-home pay, monthly living expenses (median over the 8 months, so one large card bill doesn't inflate it)
- Monthly health table: month, month-end cash, net worth, status, with conditional formatting for red-flag months
- **重點 (Highlights)**: 5 short lines, each with a colored label on the left and one sentence on the right, all formulas that update with the data. Say only "what to do now and what happens next" — no tables:
  - 現金 Cash: how much to keep (3 months of living expenses), how much there is now, what's left after pending card bills, and the gap. Label turns orange when short.
  - 卡費 Cards: for each card, check "amount due > paying account balance" and say how much to transfer into which account by which date; otherwise say all is covered. Label turns red when a transfer is needed.
  - 時程 Timeline: the month cash is expected to reach the target (first month-end cash ≥ target), the tightest month and how much is left.
  - 投資 Invest: what new money should buy (the category furthest from its target allocation).
  - 配置 Allocation: single-stock share vs target; a reminder when employer stock (RSU/ESPP) will keep growing automatically.
  - The target allocation (e.g. TW market-cap ETFs 35%, global ETFs 25%, single stocks 30%, high dividend 5%, crypto 5%) lives in the formulas; categories are matched by regular expressions on the symbols.
- Spending this month: `QUERY` over the ledger for this month's rows with 算進支出 = 是, summed by category, with percentages
- Charts: monthly total assets, cash and net-worth trend, this month's spending by category (pie)

## 紀錄 — History (hidden)

Written by the monthly close on the 1st. Row 4 is the header, one row per month from row 5, oldest first. Numbers, not formulas.

| Col | Name | Meaning |
|---|---|---|
| A | 月份 Month | `yyyy/m` |
| B | 預測月底現金 Forecast month-end cash | What the forecast said at the start of the month |
| C | 實際月底現金 Actual month-end cash | Sum of all cash accounts at month end (bank statements) |
| D | 現金差額 Cash gap | C − B |
| E | 預測淨資產 Forecast net worth | |
| F | 實際淨資產 Actual net worth | Cash + investments at month-end prices (exclude the car loan, as in Assets) |
| G | 淨資產差額 Net worth gap | F − E |
| H | 差異原因 Reason | Short note on the gap, or how the row was rebuilt |
| I | 收入 Income | Ledger rows of type income for the month (salary, bonuses; not internal transfers) |
| J | 支出 Spending | Ledger rows counted as spending (`是`) for the month |
| K | 投資淨投入 Net invested | Money put into investments this month: buys − sells, crypto deposits, RSU shares vested × grant price × that day's FX rate, ESPP at the price actually paid. Keep the grant price in K3 or another note so the monthly close can use it |

The mobile app reads A–K. It draws the month-by-month chart from A–J, and the Assets tab's "Returns by year" card from K: each year's gain = investments on Dec 31 (F − C) − investments on Jan 1 (last December's F − C) − that year's K + dividends from the Ledger (`股利` and `投資收益` rows); the current year runs to today using the live holdings. Return % = gain ÷ (Jan 1 value + half of K). past rows come from here, future months from `總覽` and `預測`. To rebuild history for months before you started, use month-end balances from bank statements and holdings × month-end prices; say so in column H.
