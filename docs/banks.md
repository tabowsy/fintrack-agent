# Statement format notes by bank

Taiwanese banks tested so far. Sender and subject are what the AI uses to find the emails. Password rules follow each bank's own email (the program stores only the password's *name*; the password itself is typed by the user in setup_passwords).

Subject keywords stay in Chinese because they must match the banks' actual email subjects.

| key | Bank | Statement | Sender | Subject keyword | Notes |
|---|---|---|---|---|---|
| ctbc_card | CTBC (中國信託) | Credit card | ebill@estats.ctbcbank.com | 信用卡電子帳單 | The PDF fonts have no Unicode mapping for Chinese, so extracted text is garbled → the program saves `output\pages\*.png`; read the images |
| ctbc_bank | CTBC (中國信託) | Deposit account | ebill@estats.ctbcbank.com | 銀行電子對帳單 | Same as above |
| taishin_card | Taishin (台新) | Credit card | webmaster@bhurecv.taishinbank.com.tw | 信用卡電子帳單 | Attachments include the statement and a payment slip (PaymentSlip); take only the statement |
| taishin_bank | Taishin (台新) | Combined statement (Richart) | webmaster@bhurecv.taishinbank.com.tw | 綜合對帳單 | Different password from the credit card |
| fubon_bank | Taipei Fubon (台北富邦) | Deposit account | service@bhu.taipeifubon.com.tw | 銀行對帳單 | |
| fubon_card | Taipei Fubon (台北富邦) | Credit card | rs@cf.taipeifubon.com.tw | 信用卡帳單 | By default Fubon sends a web link that needs a verification code, which the program can't open; you can ask Fubon to switch back to PDF attachments. Without a PDF, read the payment-received notification emails instead |
| fubon_sec | Fubon Securities (富邦證券) | Monthly statement | admin@bhu.fbs.com.tw | 月對帳單 | Trade confirmation emails are plain text and need no decryption |

## Adding a bank

1. Add an entry to `statements` in `bill_decrypt/config.example.json`: key (lowercase with underscores), bank, kind, from, subject, password (the name in the credential store).
2. Add a line to `password_hints` describing the password rule (never a real password).
3. Add a row to the table above and open a PR.
4. Test with your own statements, but **never put real statements, screenshots or decrypted text in the repo**.

## Instant transfer notifications

Some banks email you right after each transfer. The balance check (`prompts/balance-check.md`) uses these so a top-up before a card's due date is reflected the same day, instead of waiting for next month's statement.

| Bank | Sender | Subject | Contents |
|---|---|---|---|
| Taipei Fubon (台北富邦) mobile banking | mbank@dfm.taipeifubon.com.tw | 臺幣轉帳交易「成功」通知 / 預約臺幣轉帳交易生效結果通知 | Time, amount, source account (masked), balance after the transfer (即時餘額), destination bank code and masked account, recipient name (masked) |
| Taipei Fubon (台北富邦) credit card | service@bhu.taipeifubon.com.tw | 收到您繳納信用卡帳款之訊息通知 | Payment date and amount |

Taishin Richart didn't email incoming transfers in our testing, so money moved in from a bank without these emails only shows up at the next statement (or when the user says so).

