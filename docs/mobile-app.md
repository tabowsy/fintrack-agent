# Mobile app setup (for AI agents)

`app/` is a phone web app (PWA) that can be added to the home screen: full-screen, with its own icon, reading live from the user's own Google Sheet. Data flows like this:

```
User's Google Sheet ──(Apps Script web app, key required)──▶ app/index.html on the phone
```

GitHub holds only the web app code and icons — **no one's data, endpoint URL or key**.

## Ask the user one thing first

Which URL to use for the app:

- **A. Share the original site (simplest)**: `https://tabowsy.github.io/fintrack-agent/app/`. The page contains no data; data goes straight from the user's own Apps Script to their phone. Downside: when the original author updates the page, their screen changes too.
- **B. Host your own**: fork this repo on GitHub (a plain clone to a computer doesn't create a site) → in the fork, Settings → Pages → Source "Deploy from a branch", branch `main`, folder `/ (root)` → Save. The URL becomes `https://<username>.github.io/fintrack-agent/app/` and goes live in a minute or two.

## Steps

1. **Paste the code**: open the user's finance Google Sheet → Extensions → Apps Script. Replace the contents with `apps_script/Code.gs`, rename the project "FinTrack App", save.
   - For option B, change `APP_URL` at the top to your own URL.
2. **Deploy**: Deploy → New deployment → type "Web app" → Execute as "Me", Who has access "Anyone" → Deploy.
   - Google shows an authorization window (read the sheet, send email to yourself). The user must click this themselves; explain what is being granted and get consent first. "Google hasn't verified this app" appears because the script is the user's own; click "Advanced → Go to FinTrack App".
   - "Anyone" only lets the phone connect without signing in to Google; any request without the correct key gets `unauthorized` and no data.
3. **Set the real URL**: Deploy → Manage deployments → copy the web app URL ending in **`/exec`** and paste it into `WEBAPP_URL`, save.
   - Don't use the `/dev` URL that `ScriptApp.getService().getUrl()` returns from the editor: only the signed-in owner can use it, so the phone can't connect.
4. **Send the setup link**: choose `setupApp` in the function menu → Run. It generates the key (stored in the script properties) and emails "FinTrack App setup link" to the user's own Gmail.
   - **Never read out, repeat or type that key**, and never paste the link into the chat. Let the user open the email on their phone.
5. **On the phone**: open the link in iPhone Safari (not Gmail's built-in browser) → once numbers appear, tap Share → Add to Home Screen.
   - If it still shows "Not connected yet": long-press the link in the email → Copy Link, paste it into the box at the bottom of the page and tap Apply. The bottom of the email also has the full link to copy.
   - The setup stays in the URL after `#` (never sent to a server), so the home-screen icon opens with the setup included.

## Verify

- In any browser console run `fetch('<exec URL>?k=wrong').then(r => r.text())`; it should return `{"ok":false,"error":"unauthorized"}`. That shows the endpoint is reachable anonymously and rejects wrong keys.
- Ask the user to open the app and confirm the home screen shows cash and Highlights and that all four tabs (Summary / Bills Board / Transactions / Assets) have data. You can't see the user's real numbers on their phone — don't claim you did.

## Rotating the key, turning it off

- Key leaked: run `resetKey`, then `setupApp` to email a new link; the old link stops working immediately. The phone needs to open the new link and re-add the home-screen icon.
- No longer needed: Deploy → Manage deployments → archive the deployment.

## Ranges the app reads

`RANGES` in `Code.gs` follows the fintrack-agent template tabs: 總覽 B4:D11 (number cards), B14:E30 (monthly health + highlights), B25:D100 (spending this month); 資產 A4:K40 (holdings), A1:G60 (cash and card bills); 預測 A4:C42 (next month) and A4:J42 (forecast spending per month); 記帳 A4:H3000; 紀錄 A4:K60 (month-by-month history and net invested per month). If you change the sheet layout, update these and `parse()` in `app/index.html` together.

## Icon

**The FinTrack icon is fixed**: charcoal background, ivory card, terracotta bar (sources: `app/icon.svg` and `app/icon-1024.png`). Always keep this icon when setting up for a user; don't swap, recolor or redraw it unless the user explicitly asks.

Files: `app/icon-180.png` (iPhone home screen), `icon-192.png` / `icon-512.png` / `icon-1024.png` (manifest) and `icon.svg`. To change the icon, use a 1024×1024, pure RGB, opaque PNG without pre-rounded corners, regenerate every size, and bump the `?v=` version in `index.html` and `manifest.webmanifest` so iPhones don't use a cached copy. Icons already on a home screen don't update; remove and re-add them.
