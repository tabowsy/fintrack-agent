# fintrack-agent

**AI agent 驅動的記帳、資產追蹤與金流預測系統。** 現金、信用卡、股票都在同一份 Google Sheet，未來 8 個月的現金與淨資產會自動預測。

讓你的 AI（Claude、Gemini 或其他有 Gmail／Google Sheets 工具的 agent）定期去 Gmail 找帳單，交給你電腦上的小程式解密，再逐筆分類記帳、更新資產、提醒扣款。

## 能做什麼

- **自動記帳**：信用卡帳單逐筆拆開分類，銀行轉帳、卡費、內部轉帳自動標成不重複計算
- **資產追蹤**：各帳戶現金、台股、美股（GOOGLEFINANCE 即時報價），股票成交回報自動加減股數
- **金流預測**：依你的薪資、固定支出、分期、獎金，預測未來 8 個月每月底現金和淨資產，現金不夠或預備金偏低會亮紅燈
- **每月月結**：實際 vs 預測、各分類花費、具體建議，順便備份整份 Sheet

## 怎麼開始

跟你的 AI 說：

> 幫我 clone https://github.com/tabowsy/fintrack-agent ，照 AGENTS.md 幫我裝起來。

AI 會問你有哪幾家銀行、建 Google Sheet、帶你安裝解密程式、設定排程。你只需要自己做一件事：執行 setup_passwords（Windows 雙擊 `setup_passwords.bat`，macOS 執行 `bash bill_decrypt/setup_passwords.sh`），輸入各家帳單的 PDF 密碼。

## 架構

```
Gmail ──(AI 下載加密 PDF)──▶ bill_decrypt\inbox\
                                   │  背景排程（Windows 工作排程／macOS launchd，每 15 分鐘）
                                   ▼  用認證管理員／鑰匙圈裡的密碼解密
                             bill_decrypt\output\（全文、CSV、看不懂的頁面存成圖）
                                   │
                         (AI 讀取、分類)
                                   ▼
                          Google Sheet：總覽／記帳／資產／預測／設定
```

| 路徑 | 內容 |
|---|---|
| `AGENTS.md` | 給 AI 的安裝與維護說明（CLAUDE.md、GEMINI.md 都指向它） |
| `bill_decrypt\` | 解密程式（Python；Windows 工作排程或 macOS launchd） |
| `docs\sheet-spec.md` | Google Sheet 的分頁、欄位與公式規格 |
| `docs\banks.md` | 各家銀行帳單格式筆記，歡迎 PR 補上你的銀行 |
| `prompts\` | 帳單同步、月結兩個排程任務的指示範本 |
| `personal.example\` | 你自己的設定範本，複製成 `personal\`（不會上傳） |

## 手機 App（選用）

`app/` 是一個可以「加入主畫面」的手機網頁（GitHub Pages），全螢幕、自訂圖示，資料即時讀你的 Google Sheet。

1. 把 `apps_script/Code.gs` 貼到你 Sheet 的「擴充功能 → Apps Script」，最上面的 `APP_URL` 改成你自己的 GitHub Pages 網址。
2. 部署成「網頁應用程式」（執行身分：我；存取：所有人），把結尾是 `/exec` 的網址填進 `WEBAPP_URL`，再執行 `setupApp`。
3. 用手機打開寄到 Gmail 的設定連結，按 Safari「分享 → 加入主畫面」。

資料接口要帶密鑰才會回資料；密鑰只存在你的 Apps Script 和手機，不會出現在 GitHub。完整步驟（給 AI agent 照做）在 [`docs/mobile-app.md`](docs/mobile-app.md)。

## 隱私

- **密碼不經過 AI**：你自己輸入，存在 Windows 認證管理員或 macOS 鑰匙圈，程式只在本機讀取。
- **解密程式不連網路**，不碰 Gmail。
- **你的資料不在 repo 裡**：`personal\`、帳單 PDF、解密結果、CSV 都在 `.gitignore`。你的數字只在你的 Google Sheet 和電腦上。

## 目前限制

- 解密程式支援 Windows 和 macOS（Linux 可以用 cron 跑 `bill_sync.py`，歡迎 PR）
- 銀行：中信、台新、台北富邦、富邦證券（見 `docs/banks.md`）
- 自動找信需要 AI 有 Gmail 工具；沒有的話，自己把 PDF 丟進 `bill_decrypt\inbox\` 也可以

這不是理財建議工具，預測只是依你給的假設試算，決定權在你。

## License

MIT
