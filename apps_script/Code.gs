/**
 * fintrack-agent 手機 App 的資料接口（Google Apps Script）
 *
 * 用法（只要做一次）：
 * 1. 打開你的財務 Google Sheet → 擴充功能 → Apps Script，把這個檔案整個貼上，存檔。
 * 2. 部署 → 新增部署作業 → 類型選「網頁應用程式」
 *    執行身分：我；誰可以存取：所有人 → 部署，照畫面授權。
 * 3. 部署 → 管理部署作業，複製「網頁應用程式」那個結尾是 /exec 的網址，
 *    貼到下面的 WEBAPP_URL。存檔後，上方函式選 setupApp，按「執行」。
 *    它會寄一封信到你的 Gmail，裡面有一個連結。
 * 4. 用手機打開那封信、點連結，App 就會記住你的接口和密鑰。
 *    之後在 Safari 按「分享 → 加入主畫面」。
 *
 * 安全：
 * - 沒有正確密鑰的請求一律拒絕，什麼資料都不回。
 * - 密鑰只存在這個 Apps Script 的「指令碼屬性」和你的手機，不在 GitHub 上。
 * - 想換密鑰：執行 resetKey，再執行一次 setupApp。
 */

// 你的 App 網址（GitHub Pages）。fork 的人改成自己的。
const APP_URL = 'https://tabowsy.github.io/fintrack-agent/app/';

// 部署後「管理部署作業」裡結尾是 /exec 的網址（不是 /dev）
const WEBAPP_URL = '';

// App 要讀的範圍（照 fintrack-agent 範本的分頁）
const RANGES = {
  kpi: '總覽!B4:D11',
  months: '總覽!B14:E30',
  spend: '總覽!B25:D100',
  holdings: '資產!A4:K40',
  assets: '資產!A1:G60',
  flow: '預測!A4:C42',
  ledger: '記帳!A4:H1000',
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

/** 產生密鑰（若還沒有），寄設定連結到自己的 Gmail。 */
function setupApp() {
  const props = PropertiesService.getScriptProperties();
  let key = props.getProperty('APP_KEY');
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '');
    props.setProperty('APP_KEY', key);
  }
  const api = WEBAPP_URL || ScriptApp.getService().getUrl();
  if (!api || !/\/exec$/.test(api)) throw new Error('請先部署成網頁應用程式，並把結尾是 /exec 的網址填進 WEBAPP_URL，再執行 setupApp');
  const link = APP_URL + '#api=' + encodeURIComponent(api) + '&k=' + key;
  const me = Session.getEffectiveUser().getEmail();
  MailApp.sendEmail({
    to: me,
    subject: 'FinTrack App 設定連結',
    htmlBody: '<p>用手機打開這封信，點下面的連結，App 會記住你的資料接口。</p>' +
      '<p><a href="' + link + '">打開 FinTrack App</a></p>' +
      '<p>打開後在 Safari 按「分享 → 加入主畫面」。這個連結含有密鑰，請不要轉寄給別人。</p>' +
      '<p>如果點連結沒有帶到資料，把下面整段複製，貼到 App 的設定框：</p><p style="word-break:break-all;font-family:monospace;font-size:12px">' + link + '</p>',
  });
  Logger.log('已寄設定連結到 ' + me);
}

/** 換一把新密鑰（舊手機上的 App 會失效，要再執行 setupApp）。 */
function resetKey() {
  PropertiesService.getScriptProperties().deleteProperty('APP_KEY');
  Logger.log('密鑰已刪除，請再執行 setupApp');
}

function trim_(values) {
  // 去掉尾端的空白列，回傳量小一點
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
