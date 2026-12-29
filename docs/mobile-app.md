# 手機 App 設定（給 AI agent）

`app/` 是一個可以「加入主畫面」的手機網頁（PWA），全螢幕、有自訂圖示，資料即時讀使用者自己的 Google Sheet。資料走這條路：

```
使用者的 Google Sheet ──(Apps Script 網頁應用程式，要密鑰)──▶ 手機上的 app/index.html
```

GitHub 上只有網頁程式碼和圖示，**沒有任何人的資料、接口網址或密鑰**。

## 先跟使用者確認一件事

用哪個網址當 App：

- **A. 共用原作者的網站（最簡單）**：`https://tabowsy.github.io/fintrack-agent/app/`。網頁不含資料，資料只從使用者自己的 Apps Script 直接送到他手機。缺點是原作者改版，畫面會跟著變。
- **B. 自己架一個**：在 GitHub 上 fork 這個 repo（單純 clone 到電腦不會有網站）→ fork 的 Settings → Pages → Source 選「Deploy from a branch」，branch 選 `main`、資料夾 `/ (root)` → Save。網址會是 `https://<帳號>.github.io/fintrack-agent/app/`，一兩分鐘後生效。

## 步驟

1. **貼程式**：打開使用者的財務 Google Sheet → 擴充功能 → Apps Script。把 `apps_script/Code.gs` 整個貼上取代原內容，專案名稱改成「FinTrack App」，存檔。
   - 選 B 的話，把最上面的 `APP_URL` 改成自己的網址。
2. **部署**：部署 → 新增部署作業 → 類型「網頁應用程式」→ 執行身分「我」、誰可以存取「所有人」→ 部署。
   - Google 會跳授權視窗（讀 Sheet、寄信給自己）。這一步要使用者自己按；先跟他說明要授權什麼，取得同意。看到「Google 尚未驗證這個應用程式」是因為程式是自己的，點「進階 → 前往 FinTrack App」。
   - 「所有人」只是讓手機不用登入 Google 就能連；沒有正確密鑰的請求一律回 `unauthorized`，不給資料。
3. **填正式網址**：部署 → 管理部署作業 → 複製網頁應用程式結尾是 **`/exec`** 的網址，貼到 `WEBAPP_URL`，存檔。
   - 不要用 `ScriptApp.getService().getUrl()` 在編輯器裡拿到的 `/dev` 網址：那個只有登入的擁有者能用，手機會連不到。
4. **寄設定連結**：上方函式選 `setupApp` → 執行。它會產生密鑰（存在 Apps Script 的指令碼屬性），寄一封主旨「FinTrack App 設定連結」的信到使用者自己的 Gmail。
   - **你不要讀出、轉述或輸入那把密鑰**，也不要把信裡的連結貼到對話裡。讓使用者自己在手機上開信。
5. **手機上**：用 iPhone 的 Safari（不是 Gmail 內建瀏覽器）打開信裡的連結 → 看到數字後按「分享 → 加入主畫面」。
   - 如果點了還是顯示「Not connected yet」：在信裡長按連結 →「拷貝連結」，貼到頁面下方的框按 Apply。信最下面也有一整段可以複製的連結。
   - 設定會留在網址 `#` 後面（不會送到伺服器），所以主畫面圖示打開時也帶著設定。

## 驗證

- 在瀏覽器 console（任何頁面）跑 `fetch('<exec 網址>?k=wrong').then(r => r.text())`，應該回 `{"ok":false,"error":"unauthorized"}`。這代表接口能匿名連、而且會擋錯的密鑰。
- 請使用者打開 App，確認首頁有現金餘額、Highlights，四個分頁（Summary／Bills Board／Transactions／Assets）都有資料。你看不到使用者手機上的真實數字，不要假裝看過。

## 換密鑰、停用

- 密鑰外流：執行 `resetKey`，再執行 `setupApp` 寄新連結，舊連結立刻失效。手機上要重開新連結、重加主畫面。
- 不用了：部署 → 管理部署作業 → 封存那個部署。

## App 讀哪些範圍

`Code.gs` 的 `RANGES` 照 fintrack-agent 範本的分頁：總覽 B4:D11（數字卡）、B14:E30（每月健康度＋重點）、B25:D100（本月消費）；資產 A4:K40（持股）、A1:G60（現金與卡費）；預測 A4:C42；記帳 A4:H1000。改了 Sheet 版面就要一起改這裡和 `app/index.html` 的 `parse()`。

## 圖示

**FinTrack 的圖示是固定的**：炭灰底、象牙白卡片、陶土橘長條（原始檔是 `app/icon.svg` 和 `app/icon-1024.png`）。幫使用者設定時一律沿用這組圖示，不要自己換圖、改色或重畫；只有使用者明確要求時才換。

`app/icon-180.png`（iPhone 主畫面）、`icon-192.png`／`icon-512.png`／`icon-1024.png`（manifest）和 `icon.svg`。換圖示時用 1024×1024、純 RGB、不透明、不要自己切圓角的 PNG，重新產生各尺寸，並把 `index.html` 和 `manifest.webmanifest` 裡的 `?v=` 版號加一，避免 iPhone 用舊快取。已經加到主畫面的圖示不會自己換，要刪掉重加。
