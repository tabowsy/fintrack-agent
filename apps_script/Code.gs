/**
 * fintrack-agent mobile app data endpoint (Google Apps Script)
 *
 * One-time setup:
 * 1. Open your finance Google Sheet → Extensions → Apps Script, paste this whole file, save.
 * 2. Deploy → New deployment → type "Web app"
 *    Execute as: Me; Who has access: Anyone → Deploy, and authorize when asked.
 * 3. Deploy → Manage deployments, copy the web app URL that ends in /exec
 *    and paste it into WEBAPP_URL below. Save, choose setupApp in the function menu and click Run.
 *    It emails a link to your own Gmail.
 * 4. Open that email on your phone and tap the link; the app remembers your endpoint and key.
 *    Then in Safari tap Share → Add to Home Screen.
 *
 * Security:
 * - Requests without the correct key are rejected and get no data.
 * - The key lives only in this script's properties and on your phone, never on GitHub.
 * - To rotate the key: run resetKey, then setupApp again.
 */

// Your app URL (GitHub Pages). Change it if you host your own fork.
const APP_URL = 'https://tabowsy.github.io/fintrack-agent/app/';

// The web app URL ending in /exec from Deploy → Manage deployments (not /dev)
const WEBAPP_URL = '';

// Ranges the app reads (tabs from the fintrack-agent template)
const RANGES = {
  kpi: '總覽!B4:D11',
  months: '總覽!B14:E30',
  spend: '總覽!B25:D100',
  holdings: '資產!A4:K40',
  assets: '資產!A1:G60',
  flow: '預測!A4:C42',
  ledger: '記帳!A4:H3000',
  history: '紀錄!A4:K60',
  fcast: '預測!A4:J42',
};

function doGet(e) {
  const key = PropertiesService.getScriptProperties().getProperty('APP_KEY');
  const given = (e && e.parameter && e.parameter.k) || '';
  if (!key || given.length !== key.length || given !== key) {
    return json_({ ok: false, error: 'unauthorized' });
  }
  const ss = SpreadsheetApp.getActive();
  const out = {};
  Object.keys(RANGES).forEach(function (name) {
    try {
      out[name] = trim_(ss.getRange(RANGES[name]).getDisplayValues());
    } catch (err) {
      out[name] = { error: String(err) };
    }
  });
  return json_({ ok: true, updated: new Date().toISOString(), ranges: out });
}

/** Generates the key (if there isn't one) and emails the setup link to your own Gmail. */
function setupApp() {
  const props = PropertiesService.getScriptProperties();
  let key = props.getProperty('APP_KEY');
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '');
    props.setProperty('APP_KEY', key);
  }
  const api = WEBAPP_URL || ScriptApp.getService().getUrl();
  if (!api || !/\/exec$/.test(api)) throw new Error('Deploy as a web app first and put the URL ending in /exec into WEBAPP_URL, then run setupApp');
  const link = APP_URL + '#api=' + encodeURIComponent(api) + '&k=' + key;
  const me = Session.getEffectiveUser().getEmail();
  MailApp.sendEmail({
    to: me,
    subject: 'FinTrack App setup link',
    htmlBody: '<p>Open this email on your phone and tap the link below; the app will remember your data endpoint.</p>' +
      '<p><a href="' + link + '">Open FinTrack App</a></p>' +
      '<p>Then in Safari tap Share → Add to Home Screen. This link contains your key — do not forward it.</p>' +
      '<p>If the link opens without your data, copy the whole line below and paste it into the box in the app:</p><p style="word-break:break-all;font-family:monospace;font-size:12px">' + link + '</p>',
  });
  Logger.log('Setup link sent to ' + me);
}

/** Rotates the key (the app on your phone stops working until you run setupApp again). */
function resetKey() {
  PropertiesService.getScriptProperties().deleteProperty('APP_KEY');
  Logger.log('Key deleted; run setupApp again');
}

function trim_(values) {
  // Drop trailing empty rows/cells to keep the response small
  let end = values.length;
  while (end > 0 && values[end - 1].every(function (c) { return c === ''; })) end--;
  return values.slice(0, end).map(function (r) {
    let n = r.length;
    while (n > 0 && r[n - 1] === '') n--;
    return r.slice(0, n);
  });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
