# 各家帳單格式筆記

目前測過的台灣銀行。寄件者和主旨是 AI 找信用的，密碼規則以各銀行來信為準（程式只存密碼的「名稱」，密碼本身由使用者在 setup_passwords 輸入）。

| key | 銀行 | 帳單 | 寄件者 | 主旨關鍵字 | 筆記 |
|---|---|---|---|---|---|
| ctbc_card | 中國信託 | 信用卡 | ebill@estats.ctbcbank.com | 信用卡電子帳單 | PDF 字型沒有中文對照，文字抽出來是亂碼 → 程式會存成 `output\pages\*.png`，改看圖片 |
| ctbc_bank | 中國信託 | 存款對帳單 | ebill@estats.ctbcbank.com | 銀行電子對帳單 | 同上 |
| taishin_card | 台新 | 信用卡 | webmaster@bhurecv.taishinbank.com.tw | 信用卡電子帳單 | 附件有帳單和繳款單（PaymentSlip），只取帳單 |
| taishin_bank | 台新 | 綜合對帳單（Richart） | webmaster@bhurecv.taishinbank.com.tw | 綜合對帳單 | 密碼和信用卡不同 |
| fubon_bank | 台北富邦 | 存款對帳單 | service@bhu.taipeifubon.com.tw | 銀行對帳單 | |
| fubon_card | 台北富邦 | 信用卡 | rs@cf.taipeifubon.com.tw | 信用卡帳單 | 預設寄的是要輸驗證碼的網頁連結，程式開不了；可向富邦申請改回 PDF 附件版。沒有 PDF 時改讀「繳款入帳通知」信 |
| fubon_sec | 富邦證券 | 月對帳單 | admin@bhu.fbs.com.tw | 月對帳單 | 成交回報信是純文字，不用解密 |

## 新增一家銀行

1. 在 `bill_decrypt/config.example.json` 的 statements 加一筆：key（英文小寫加底線）、bank、kind、from、subject、password（認證管理員裡的名稱）。
2. 在 `password_hints` 加一行說明密碼規則（不要寫真的密碼）。
3. 在這份表格補一列筆記，發 PR。
4. 測試時用你自己的帳單，**不要把真的帳單、截圖或解密後的文字放進 repo**。
