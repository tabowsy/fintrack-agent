<p align="center"><img src="docs/images/icon.png" width="96" alt="FinTrack icon"></p>

<h1 align="center">fintrack-agent</h1>

<p align="center"><b>讓 AI agent 幫你記帳、追蹤資產、預測未來 8 個月現金的個人財務系統。</b><br>現金、信用卡、台股、美股、加密貨幣都在同一份 Google Sheet，手機上還有一個全螢幕的 FinTrack App。</p>

![FinTrack 手機 App 畫面（示範資料）](docs/images/screens.png)

<sub>畫面裡的數字、帳戶和商家都是虛構的示範資料。</sub>

你的 AI（Claude、Gemini 或其他有 Gmail／Google Sheets 工具的 agent）會定期去 Gmail 找帳單，交給你電腦上的小程式解密，再逐筆分類記帳、更新資產、提醒扣款。你不用自己打開任何一張對帳單。

## 為什麼做這個

市面上的記帳 App 要你手動輸入，資產 App 看不到未來，試算表又要自己維護。fintrack-agent 把三件事接起來：

- **記帳像麻布記帳**：每一筆刷卡、轉帳都有分類，但不用你輸入。
- **資產像 Percento**：各帳戶、各持股的市值、成本、報酬一目了然。
- **再多一個「未來」**：照你的薪資、固定支出、分期和獎金，算出接下來每個月底會剩多少錢，哪個月最緊、預備金夠不夠。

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
| `app\` | 手機 App（GitHub Pages 網頁、圖示、manifest） |
| `apps_script\` | 手機 App 的資料接口（貼到你自己 Sheet 的 Apps Script） |

## 手機 App（選用）

`app/` 是一個可以「加入主畫面」的手機網頁（GitHub Pages），打開是全螢幕、有 FinTrack 圖示，資料每次打開都即時讀你的 Google Sheet。英文介面，AI 寫的建議維持中文；預設深色，可切淺色。

| 首頁 | 帳單看板 | 交易紀錄 | 資產配置 |
|---|---|---|---|
| ![](docs/images/s1_home.png) | ![](docs/images/s2_board.png) | ![](docs/images/s3_tx.png) | ![](docs/images/s4_assets.png) |
| 現金餘額、收入／支出／可存、8 個月後淨資產、AI 給的重點建議 | 已出帳的卡費（快到期會標示）、下個月固定支出與分期、一次性支出 | 依日期、帳戶或類別分組，篩選支出／收入／轉帳 | ETF／個股／加密貨幣／現金比例，個股占比對照 30% 目標 |

設定方式：

1. 把 `apps_script/Code.gs` 貼到你 Sheet 的「擴充功能 → Apps Script」。
2. 部署成「網頁應用程式」（執行身分：我；存取：所有人），把結尾是 `/exec` 的網址填進 `WEBAPP_URL`，再執行 `setupApp`。
3. 用手機打開寄到 Gmail 的設定連結，按 Safari「分享 → 加入主畫面」。

可以直接共用 `https://tabowsy.github.io/fintrack-agent/app/`（網頁裡沒有任何人的資料），也可以 fork 後開自己的 GitHub Pages。完整步驟（給 AI agent 照做）在 [`docs/mobile-app.md`](docs/mobile-app.md)。

### App 的資料怎麼保密

```
你的 Google Sheet ──▶ 你的 Apps Script（要密鑰才回資料）──HTTPS──▶ 你的手機
                         ▲
GitHub Pages 只提供網頁程式和圖示，不經手任何資料
```

- **GitHub 上沒有資料**：網頁只是一個空殼，任何人打開都只看到「Not connected yet」。
- **每個人有自己的接口**：資料接口是你自己 Google 帳號底下的 Apps Script，只讀你自己的 Sheet。別人的 App 連的是他們自己的接口，你看不到他們的，他們也看不到你的。
- **沒有密鑰就不給資料**：`setupApp` 會產生一把 256 位元的隨機密鑰，存在 Apps Script 的指令碼屬性裡，再寄到你自己的 Gmail。請求沒帶正確密鑰，接口只回 `unauthorized`。
- **密鑰不經過 GitHub**：密鑰放在網址 `#` 後面，瀏覽器不會把這段送給 GitHub 的伺服器，只會在讀資料時透過 HTTPS 送到你自己的 Apps Script。
- **要注意的地方**：拿到那個設定連結的人就能看你的數字，所以不要轉寄那封信或截圖網址。外流了就執行 `resetKey` 再 `setupApp`，舊連結立刻失效。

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
