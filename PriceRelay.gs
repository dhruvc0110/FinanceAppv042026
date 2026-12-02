/**
 * FinApp — Stock price relay (Google Apps Script web app).
 *
 * Why this exists:
 *   Browsers block the FinApp page from calling Yahoo Finance directly
 *   (no CORS), and the free public relays FinApp used to go through
 *   stopped working in Dec 2026. Google's servers have no such limit, so
 *   this tiny script fetches the prices server-side and hands them back
 *   to FinApp. It runs in your own Google account, free, no API key.
 *
 * What it does:
 *   GET <web app URL>?tickers=AAPL,MSFT,VOO[&token=...]
 *   -> {"ok":true,"prices":{"AAPL":{"price":231.4,"source":"yahoo"},...},
 *       "failed":["XYZ"],"at":"2026-12-02T05:30:00.000Z"}
 *   1. Tries Yahoo Finance (query1, then query2) for each ticker.
 *   2. Any ticker Yahoo can't answer is looked up with GOOGLEFINANCE()
 *      in a small helper spreadsheet the script creates in your Drive
 *      the first time it needs it ("FinApp price relay helper").
 *
 * One-time setup (about 3 minutes):
 *   1. Go to https://script.google.com and click "New project".
 *   2. Delete the starter code and paste this entire file. Save
 *      (Cmd/Ctrl+S) and name the project, e.g. "FinApp price relay".
 *   3. Optional but recommended: put any random word in TOKEN below
 *      (e.g. 'blue-otter-42') so only FinApp can use your relay. Type the
 *      same word into FinApp's Settings › Backup & Sync › Price relay token.
 *   4. Select the function "testRelay" in the toolbar and click Run.
 *      Approve the permission prompts (it needs to call external URLs
 *      and create the helper spreadsheet). The log should show prices.
 *   5. Click Deploy › New deployment. Gear icon › "Web app".
 *        Execute as:     Me
 *        Who has access: Anyone
 *      Click Deploy and copy the "Web app URL" (ends in /exec).
 *   6. In FinApp: Settings › Backup & Sync › Stock Price Relay, paste the URL,
 *      click "Save & test".
 *
 * Updating: when this file changes in the FinApp repo, paste the new
 * contents over the old ones, Save, then Deploy › Manage deployments ›
 * pencil icon › Version: "New version" › Deploy. The URL stays the same.
 */

var TOKEN = '';                    // optional shared secret; '' = no check
var MAX_TICKERS = 60;               // FinApp sends 40 per request
var HELPER_NAME = 'FinApp price relay helper';

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (TOKEN && p.token !== TOKEN) return _json({ ok: false, error: 'bad token' });

  var tickers = String(p.tickers || p.ticker || '')
    .split(',')
    .map(function (t) { return t.trim().toUpperCase(); })
    .filter(function (t) { return /^[A-Z0-9.\-^=]{1,20}$/.test(t); });
  tickers = tickers.filter(function (t, i) { return tickers.indexOf(t) === i; }).slice(0, MAX_TICKERS);
  if (!tickers.length) return _json({ ok: false, error: 'no tickers' });

  var prices = {};
  var missing = [];
  var yahoo = _yahooPrices(tickers);
  tickers.forEach(function (t) {
    if (yahoo[t] > 0) prices[t] = { price: yahoo[t], source: 'yahoo' };
    else missing.push(t);
  });

  if (missing.length) {
    var g = {};
    try { g = _googleFinancePrices(missing); } catch (err) { console.warn('GOOGLEFINANCE: ' + err); }
    missing.forEach(function (t) { if (g[t] > 0) prices[t] = { price: g[t], source: 'googlefinance' }; });
  }

  var failed = tickers.filter(function (t) { return !prices[t]; });
  return _json({ ok: true, prices: prices, failed: failed, at: new Date().toISOString() });
}

// Yahoo Finance v8 chart endpoint, all tickers fetched in parallel.
function _yahooPrices(tickers) {
  var out = {};
  ['query1', 'query2'].forEach(function (host) {
    var todo = tickers.filter(function (t) { return !(out[t] > 0); });
    if (!todo.length) return;
    var reqs = todo.map(function (t) {
      return {
        url: 'https://' + host + '.finance.yahoo.com/v8/finance/chart/' + encodeURIComponent(t) + '?interval=1d&range=1d',
        muteHttpExceptions: true,
        headers: { 'User-Agent': 'Mozilla/5.0 (FinApp price relay)' }
      };
    });
    var res;
    try { res = UrlFetchApp.fetchAll(reqs); } catch (err) { console.warn('Yahoo ' + host + ': ' + err); return; }
    res.forEach(function (r, i) {
      if (r.getResponseCode() !== 200) return;
      try {
        var d = JSON.parse(r.getContentText());
        var price = d && d.chart && d.chart.result && d.chart.result[0] && d.chart.result[0].meta &&
                    d.chart.result[0].meta.regularMarketPrice;
        if (price > 0) out[todo[i]] = +price;
      } catch (_) {}
    });
  });
  return out;
}

// GOOGLEFINANCE() fallback via a helper spreadsheet in your Drive.
function _googleFinancePrices(tickers) {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty('helperSheetId');
  var ss = null;
  if (id) { try { ss = SpreadsheetApp.openById(id); } catch (_) { ss = null; } }
  if (!ss) {
    ss = SpreadsheetApp.create(HELPER_NAME);
    props.setProperty('helperSheetId', ss.getId());
  }
  var sh = ss.getSheets()[0];
  sh.clear();
  var rows = tickers.map(function (t, i) { return [t, '=IFERROR(GOOGLEFINANCE(A' + (i + 1) + ',"price"),"")']; });
  sh.getRange(1, 1, rows.length, 2).setValues(rows);
  SpreadsheetApp.flush();
  var out = {};
  // GOOGLEFINANCE can take a moment to fill in; poll briefly.
  for (var attempt = 0; attempt < 5; attempt++) {
    var vals = sh.getRange(1, 1, rows.length, 2).getValues();
    var pending = 0;
    vals.forEach(function (v) {
      var n = Number(v[1]);
      if (n > 0) out[String(v[0]).toUpperCase()] = n;
      else pending++;
    });
    if (!pending) break;
    Utilities.sleep(1500);
    SpreadsheetApp.flush();
  }
  return out;
}

function _json(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// Run this from the editor once to approve permissions and check it works.
function testRelay() {
  var res = doGet({ parameter: { tickers: 'AAPL,MSFT,VOO', token: TOKEN } });
  console.log(res.getContent());
}
