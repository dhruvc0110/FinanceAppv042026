// Starts FinApp in a headless browser on the demo database, with no Google sign-in.
// The app's CDN libraries are served from e2e/node_modules, because cloud sessions
// often cannot reach the CDNs. Tailwind is the v4 browser build, so a few styles
// may differ slightly from the live site (the live site uses the v3 Play CDN).
const http = require('http'), fs = require('fs'), path = require('path');
const { execSync } = require('child_process');

function loadPlaywright() {
  try { return require('playwright'); } catch (_) {}
  const g = execSync('npm root -g').toString().trim();
  return require(path.join(g, 'playwright'));
}

const ROOT = path.resolve(__dirname, '..', '..');
const NM = path.resolve(__dirname, '..', 'node_modules');
const OUT = path.resolve(__dirname, '..', 'out');
const DEMO_DB = path.resolve(__dirname, '..', 'demo', 'finance-demo.sqlite');

function serve(port) {
  return new Promise(res => {
    const srv = http.createServer((q, r) => {
      let p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
      if (p.endsWith(path.sep)) p += 'index.html';
      fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); } else r.end(d); });
    }).listen(port, () => res(srv));
  });
}

// opts: { phone: true } for a phone-sized viewport
async function openApp(opts = {}) {
  fs.mkdirSync(OUT, { recursive: true });
  const port = 8700 + Math.floor(Math.random() * 200);
  const srv = await serve(port);
  const { chromium, devices } = loadPlaywright();
  const browser = await chromium.launch();
  const ctx = opts.phone
    ? await browser.newContext({ ...devices['iPhone 13'] })
    : await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => { if (!/tailwind is not defined/.test(e.message)) errors.push(e.message); });
  await page.route('**/*', r => {
    const u = new URL(r.request().url());
    if (u.host === `localhost:${port}`) {
      return u.pathname.endsWith('sw.js') ? r.fulfill({ status: 404, body: '' }) : r.continue();
    }
    if (u.host === 'cdn.tailwindcss.com')
      return r.fulfill({ path: NM + '/@tailwindcss/browser/dist/index.global.js', contentType: 'text/javascript' });
    if (u.host === 'cdnjs.cloudflare.com' && u.pathname.includes('sql.js')) {
      const f = path.basename(u.pathname);
      return r.fulfill({ path: NM + '/sql.js/dist/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'text/javascript' });
    }
    if (u.host === 'cdn.jsdelivr.net' && u.pathname.includes('chart.js'))
      return r.fulfill({ path: NM + '/chart.js/dist/chart.umd.js', contentType: 'text/javascript' });
    return r.abort(); // Google, Firebase, Anthropic: not reachable in tests
  });
  await page.goto(`http://localhost:${port}/index.html`, { waitUntil: 'load' });
  const bytes = [...fs.readFileSync(DEMO_DB)];
  await page.evaluate(async bytes => {
    /* global SQL, db, currentUser, startApp, initSqlJs */
    if (!SQL) SQL = await initSqlJs({ locateFile: f => 'https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.2/' + f });
    db = new SQL.Database(new Uint8Array(bytes));
    currentUser = { name: 'Demo', email: 'demo@example.com' };
    startApp();
  }, bytes);
  await page.waitForTimeout(2000);

  const shot = async name => page.screenshot({ path: path.join(OUT, name + '.png') });
  const go = async pg => { await page.evaluate(p => navigate(p), pg); await page.waitForTimeout(1200); };
  const close = async () => { await browser.close(); srv.close(); };
  return { page, errors, shot, go, close };
}

// Runs one journey and prints a one-line result. A journey is async ({page, shot, go, check}).
async function journey(name, fn, opts) {
  const app = await openApp(opts);
  const problems = [];
  const check = (ok, msg) => { if (!ok) problems.push(msg); };
  try { await fn({ ...app, check }); }
  catch (e) { problems.push('Crashed: ' + e.message); await app.shot(name + '-crash').catch(() => {}); }
  problems.push(...app.errors.map(e => 'Page error: ' + e));
  await app.close();
  console.log(problems.length ? `FAIL ${name}\n  - ${problems.join('\n  - ')}` : `PASS ${name}`);
  if (problems.length) process.exitCode = 1;
}

module.exports = { openApp, journey, OUT };
