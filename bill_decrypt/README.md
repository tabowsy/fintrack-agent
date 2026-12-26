# bill_decrypt

在你電腦上解密帳單 PDF 的小程式。AI 把加密的 PDF 放進 `inbox\`，工作排程 **BillSync** 每 15 分鐘解密一次，結果放到 `output\`。程式不連網路、不碰 Gmail；密碼只存在 Windows 認證管理員。

## 安裝

1. 把 `config.example.json` 複製到 `..\personal\config.json`，刪掉你沒有的銀行。
2. 雙擊 `install.bat`：安裝 Python 套件（keyring、pikepdf、pdfplumber、pymupdf），建立工作排程 BillSync。需要先裝好 Python 3。
3. 雙擊 `setup_passwords.bat`：依提示輸入各家帳單 PDF 密碼（畫面不顯示字元是正常的，按 Enter 跳過）。之後要改，再執行一次。

## inbox 檔名

`<key>_<收信日YYYYMMDD>_<序號>.pdf`，key 對應設定檔的 statements，例如 `taishin_card_20270106_0.pdf`。

## 輸出

| 位置 | 內容 |
|---|---|
| `output\text\*.txt` | 每份帳單解密後的全文 |
| `output\pages\*.png` | 文字讀不出來（字型沒有中文對照）時，每頁存成圖片 |
| `output\summary.csv` | 應繳金額、餘額等摘要 |
| `output\transactions.csv` | 能從文字抓到的交易列 |
| `output\last_run.json` | 最近一次結果；`waiting_password` 有東西＝那家密碼沒設或打錯 |
| `data\encrypted\` | 處理完的原始 PDF |

以上資料夾都在 `.gitignore`，不會被 commit。

## 其他

- 手動跑一次：雙擊 `run_now.bat`
- 停用：工作排程器 → 刪除「BillSync」
