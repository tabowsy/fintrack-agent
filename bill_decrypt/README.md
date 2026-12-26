# bill_decrypt

在你電腦上解密帳單 PDF 的小程式，支援 **Windows** 和 **macOS**。AI 把加密的 PDF 放進 `inbox/`，背景排程每 15 分鐘解密一次，結果放到 `output/`。程式不連網路、不碰 Gmail；密碼只存在 Windows 認證管理員或 macOS 鑰匙圈。

## 安裝

先把 `config.example.json` 複製到 `../personal/config.json`，刪掉你沒有的銀行。兩個平台都要先裝好 Python 3。

### Windows
1. 雙擊 `install.bat`：安裝套件（keyring、pikepdf、pdfplumber、pymupdf），建立工作排程 **BillSync**（每 15 分鐘＋登入時）。
2. 雙擊 `setup_passwords.bat`：依提示輸入各家帳單 PDF 密碼（畫面不顯示字元是正常的，按 Enter 跳過）。

### macOS
1. 在「終端機」執行 `bash bill_decrypt/install_mac.sh`：在 `data/venv` 建虛擬環境、裝套件，並用 launchd 建立背景工作 `com.fintrack-agent.billsync`（每 15 分鐘＋登入時）。
2. 執行 `bash bill_decrypt/setup_passwords.sh`，輸入各家帳單 PDF 密碼，存在「鑰匙圈」。
3. 背景程式第一次讀密碼時，macOS 可能跳出鑰匙圈授權視窗，選「永遠允許」。
4. repo 建議放在 `~/fintrack-agent`。放在「文件／桌面／下載項目」底下時，macOS 會擋背景程式讀檔，要到「系統設定 → 隱私權與安全性 → 完整磁碟取用權限」加入 `data/venv/bin/python`。

之後要改密碼，再執行一次 setup_passwords。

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

- 手動跑一次：Windows 雙擊 `run_now.bat`；macOS 執行 `bash bill_decrypt/run_now.sh`
- 停用：Windows 在工作排程器刪除「BillSync」；macOS 執行 `bash bill_decrypt/uninstall_mac.sh`
- 背景紀錄：`data/bill_sync.log`（macOS 另有 `data/launchd.log`）
