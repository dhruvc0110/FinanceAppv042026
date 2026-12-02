# Finance App — Claude Code Hand-Off Document

> **Last updated:** 2026-11-22 — clean-up session (see "Nov 2026 clean-up" at the end)
> **State:** Production, deployed, working. ~17,600 lines in `index.html`.
>
> **Nov 2026:** GitHub (`main`) is now the master copy — do not re-upload `index.html` from the old local Mac folder. Named snapshots of past live versions and the rollback steps are in `VERSIONS.md`. Before any change goes live, snapshot the current `main` first.
>
> **Session 3 highlights:** Browser back-gesture restoration. PWA long-press shortcuts. Day-of-month allows 1–31 + "Last day" (sentinel 32). LLM-driven Ask FinApp built, iterated, and abandoned. Pivot to deterministic Reports (self-service drag-and-drop pivot builder) — Phase A+B shipped, then UI surface paused for a future hardening pass.

## Project Overview

A single-file personal household finance tracker (`index.html`) deployed as a static GitHub Pages site. All data lives in a SQLite database file stored in the user's own Google Drive. There is no backend server, no database server, and no Anthropic-controlled persistence. The app is 100% client-side.

**Live URL:** `https://dhruvc0110.github.io/FinanceAppv042026/`
**Repo:** GitHub `main` branch (sole developer, single branch)
**Deployment:** Push to `main` → GitHub Pages auto-deploys within ~60 seconds

---

## How to Resume Work in a New Claude Code Session

1. Open this folder in Claude Code: `/Users/dhruv/Desktop/FinApp/`
2. The system loads `MEMORY.md` automatically on session start — read it for decisions and rationale.
3. Read `HANDOFF.md` (this file) for the architecture and current-state snapshot.
4. Skim `ERRORS.md` before suggesting any non-trivial approach — it documents known pitfalls in this codebase.
5. Latest deployed commit on `main` matches what's on disk in `index.html`.

---

## Architecture

```
Browser (index.html)
  ├── sql.js (SQLite compiled to WASM)        — in-memory DB
  ├── Google OAuth 2.0                        — auth + Drive access
  ├── Google Drive API                        — reads/writes finance.sqlite
  ├── Firebase Realtime Database              — session lock (multi-tab safety)
  ├── Anthropic API
  │     ├─ Sonnet 4 (claude-sonnet-4-20250514)            — Dictate, screenshot import
  │     └─ Haiku 4.5 (claude-haiku-4-5-20251001)          — ticker lookup, small classification
  ├── Google Apps Script (external)           — scheduled email notifications
  ├── Service worker (sw.js)                  — PWA shell cache
  └── Manifest (manifest.webmanifest)         — installable PWA
```

### Data Flow
1. User signs in via Google OAuth.
2. App downloads `finance.sqlite` from Google Drive into memory.
3. sql.js loads the binary as an in-memory SQLite DB.
4. All reads/writes go to the in-memory DB.
5. Every write calls `syncAfterWrite()` which debounces a Drive upload (~500ms).
6. Auto-save runs every 30 seconds as a fallback.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Runtime | Pure browser — no build step, no bundler |
| Database | sql.js (SQLite → WebAssembly) |
| Persistence | Google Drive REST API v3 |
| Auth | Google Identity Services (OAuth 2.0, `drive.file` scope) |
| Styling | Tailwind CSS via CDN (JIT, all utilities available) |
| Session lock | Firebase Realtime Database |
| AI — Dictate & screenshot import | Anthropic Messages API — `claude-sonnet-4-20250514` |
| AI — ticker lookup / lightweight classification | Anthropic Messages API — `claude-haiku-4-5-20251001` |
| Email notifications | Google Apps Script (external, user-managed) |
| Hosting | GitHub Pages |
| Installable app | Web manifest + service worker (PWA) |

---

## Files in Repo

| File | Purpose |
|------|---------|
| `index.html` | The entire application (~15,500 lines) |
| `manifest.webmanifest` | PWA manifest — name=FinApp, display=standalone, theme=#0f172a |
| `sw.js` | Service worker — network-first HTML, cache-first same-origin assets |
| `icon.svg` | App icon — slate-900 background with white `$` glyph |
| `FinanceNotifications.gs` | Google Apps Script for email notifications |
| `PriceRelay.gs` | Google Apps Script web app that fetches stock prices for FinApp (setup steps at the top of the file) |
| `notifications-setup.md` | One-time setup instructions for the Apps Script (not in the GitHub repo; copy lives in the old local folder) |
| `firebase-security-rules.md` | Firebase lock-down guide (code ready; console steps + rules not yet applied) |
| `VERSIONS.md` | Saved snapshots of past live versions + how to roll back |
| `tools/check-app.mjs` | Syntax check for every inline script, `sw.js` and the manifest (`node tools/check-app.mjs`) |
| `.github/workflows/check.yml` | Runs the check above automatically on every push and pull request |
| `HANDOFF.md` | This document |
| `MEMORY.md` | Cross-session decision log (loaded automatically) |
| `ERRORS.md` | Known failure modes with fixes |
| `.gitignore` | Excludes `.DS_Store`, `.claude/` |
| `.claude/settings.local.json` | Local permission rules for git push to main |
| `.claude/launch.json` | Local `npx http-server` preview config |

---

## Single-File Structure (`index.html`)

Approximate line ranges. The file grows — these are guides, not contracts.

| Lines (approx) | Contents |
|---------------|----------|
| 1–310 | HTML head, CSS, Google/Firebase SDK scripts, mobile-card + view-mode CSS |
| 310–395 | Constants: `DRIVE_FOLDER_NAME`, `DRIVE_FILE_NAME`, `NOTIF_FILE_NAME`, OAuth client ID, Firebase config |
| 395–700 | Google OAuth sign-in flow, token management |
| 700–900 | Drive helpers: `driveGet`, `driveUploadFile`, `driveDownloadFile` |
| 900–1100 | DB init: load from Drive via IndexedDB cache, `loadFromDrive()` |
| 1100–1250 | Firebase lock system: `checkAndClaimLock`, `releaseLock` |
| 1250–1640 | Sidebar HTML, navigation (`navigate()`), `_pageTabBar()` helper |
| 1640–1910 | `startApp()` — all table creation/migrations |
| 1910–2000 | SQL helpers: `query(sql, params)`, `queryVal(sql, params)` |
| 2000–2115 | Format helpers: `fmtCurrency`, `fmtDate`, `escHtml`, `genId` |
| 2115–2250 | Account Tracker page |
| 2250–2430 | Equity Tracker — Dividends tab |
| 2430–2560 | `_TX_COMBO_TABS`, sub-tab state, **early `let` declarations including `_showDictateTab`** |
| 2560–7720 | Remaining page renderers (P&L, Balance Sheet, Budget, Transactions, etc.) |
| 7720–8260 | Future Transactions page |
| 8260–9120 | Import Transactions (screenshot AI import) |
| 9120–9600 | Dictate Transaction feature |
| 9600–10460 | Repeatable Transaction tab |
| 10460–11000 | Duplicate Review, Equity Tracker (lots/sales) |
| 11000–11500 | Credit Card page, Notes, Notification CRUD + `writeNotificationsJson()` |
| 11500–12000 | Settings page tabs |
| 12000–13145 | View-mode logic (`_applyViewMode` etc.), responsive helpers, global handlers |
| 13145–13780 | Build History panel, history-aware `_pushNavState` / popstate, late-mounted feature glue |
| 13780–14660 | **Reports module** (Session 3) — semantic model (`RPT_DIMENSIONS`, `RPT_MEASURES`), `_rptBuildQuery`, `_rptPivot`, `renderReports`, drag-and-drop, drill-down modal, save/load. UI surface currently paused. |
| ~15,800–16,300 | **Sensitivity Analysis** (Sep 2026) — `_ST_TABS` Scenario / Sensitivity / Holdings; what-if moves of market / sector / single stock on covered-call vs traditional ETFs. Tickers are opted in from the Equity page ("Sensitivity Analysis" checkbox, `stToggleLinked`). |

> Line ranges above are from session 3 and have drifted; search by function name.
>
> ✅ **Dead-tail removed (Nov 2026).** The leftover `repPlaySave()` code that ran `navigate('transactions')` at script load (and threw `r is not defined` twice on every load) is gone. The early `let _showDictateTab` declaration and the `_historyReady` gate were left in place; they are harmless.
>
> ✅ **Ask FinApp module removed (Nov 2026).** ~1,000 lines deleted. Its `SavedQuery` / `QueryPattern` tables are still created on start-up so existing Drive DBs are untouched.

---

## Database Schema

All tables are created with `CREATE TABLE IF NOT EXISTS` in `startApp()` (and `_initCoreSchema()`). Migrations use `ALTER TABLE ... ADD COLUMN` wrapped in try/catch.

### Core Accounting Tables

```sql
Account (
  id TEXT PRIMARY KEY,
  code TEXT, name TEXT NOT NULL, type TEXT NOT NULL,  -- ASSET|LIABILITY|EQUITY|INCOME|EXPENSE
  role TEXT,          -- BELOW_THE_LINE | EXCLUDED | FLUX_PL | NULL
  grouping TEXT,
  hasSubAccounts INTEGER NOT NULL DEFAULT 0,
  showOnInquiry INTEGER NOT NULL DEFAULT 1,
  isActive INTEGER NOT NULL DEFAULT 1,
  createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL
)

SubAccount (
  id TEXT PRIMARY KEY, accountId TEXT NOT NULL,
  code TEXT, name TEXT NOT NULL,
  isActive INTEGER NOT NULL DEFAULT 1
)

"Transaction" (
  id TEXT PRIMARY KEY,
  trxDate TEXT NOT NULL,    -- ISO timestamp
  period TEXT NOT NULL,     -- YYYYMM
  description TEXT NOT NULL,
  amount REAL NOT NULL,
  drAccountId TEXT NOT NULL, crAccountId TEXT NOT NULL,
  drSubId TEXT, crSubId TEXT,
  notes TEXT,
  isReconciled INTEGER NOT NULL DEFAULT 0,
  importSource TEXT,        -- Manual | Scheduled | Recurring | Imported | Equity | Dictate | excel
  createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL
)

FutureTransaction (
  id TEXT PRIMARY KEY,
  trxDate TEXT NOT NULL, period TEXT NOT NULL,
  description TEXT NOT NULL, amount REAL NOT NULL,
  drAccountId TEXT NOT NULL, crAccountId TEXT NOT NULL,
  drSubId TEXT, crSubId TEXT, notes TEXT,
  recurrence TEXT DEFAULT 'Once',
  endDate TEXT, isActive INTEGER NOT NULL DEFAULT 1,
  importSource TEXT,        -- NEW in session 2 — propagates to Transaction on migrate
  createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL
)

Period (
  period TEXT PRIMARY KEY,  -- YYYYMM
  isLocked INTEGER NOT NULL DEFAULT 0
)
```

> **`FutureTransaction.importSource` (added in session 2):** When a FutureTransaction is auto-migrated to `Transaction` by `migrateFutureTransactions()` (i.e., its due date has arrived), the `importSource` value carries through. If `FutureTransaction.importSource` is null/empty, the migrated row uses `'Scheduled'`. This is critical because the Recent Dividends tab queries `Transaction WHERE importSource='Equity'` — if origin is lost during migration, posted dividends silently disappear from the list.

### Budget Tables

```sql
BudgetPlan (id PK, accountId, period, amount, projectedClose)
BudgetNote (id PK, accountId, period, note, createdAt, updatedAt)
SectionLayout (section PK, items JSON, updatedAt)
```

### Equity Tables

```sql
EquityLot (id PK, ticker, stockName, trxDate, period, qty, price, amount,
           drAccountId, crAccountId, notes, linkedTxId, createdAt,
           fees)       -- fees: buy commission (Dec 2026); price = (qty*price + fees)/qty
EquityLotSale (id PK, lotId, trxDate, period, qty, price,
               proceeds, costBasis, gainLoss,
               drAccountId, crAccountId, notes, linkedTxId, createdAt,
               gainTxId, fees, feeTxId)  -- gainTxId: realized gain/loss entry; fees + feeTxId: sale fee posted as an expense (Dec 2026, ALTER in startApp)
MarketPrice (ticker PK, price, isManual, updatedAt)
```

### Configuration Tables

```sql
CreditCard (id PK, name, liabilityAccountId, paymentAccountId, creditLimit,
            paymentDueDay, status='ACTIVE', createdAt, updatedAt)
BankAccount (id PK, name, type, assetAccountId, status='Active', createdAt, updatedAt)
LoanRate (id PK, loanId, effectiveDate, annualRate, interestMethod, createdAt)  -- rate/basis history; '0000-01-01' = original terms
Loan (id PK, name, loanAccountId, interestAccountId, annualRate,
      escrowAccountId, escrowAmount, status='ACTIVE', createdAt, updatedAt,
      paymentAccountId, monthlyPayment, paymentDay, lender, notes)  -- Dec 2026, Settings › Loans
RepeatableTransaction (id PK, name, description, amount, dayOfMonth,
                       drAccountId, crAccountId, notes,
                       isAutoGenerate, status='ACTIVE',
                       templateType='Undefined', createdAt, updatedAt)
RepeatableGenLog (id PK, repeatableId, period, createdAt)
NotificationConfig (id PK, creditCardId, daysInAdvance JSON, recipientEmail,
                    isActive, createdAt, updatedAt)
```

### Import / Drafts Tables

```sql
ScreenshotTemplate (id PK, creditCardId, cardNickname, dateFormat,
                    amountConvention='negative-charges', excludePending,
                    paymentKeywords, refundKeywords, customNotes,
                    extractionPrompt, fingerprintData, sampleImageDataUrl,
                    createdAt, updatedAt)
DraftBatch (id PK, templateId, detectedCardName, status='pending',
            rowCount, approvedCount, rejectedCount,
            source='Import',  -- 'Import' | 'Dictate'
            createdAt, updatedAt)
DraftTransaction (id PK, batchId, date, description, amount,
                  txnType='charge',
                  suggestedDrAccountId, suggestedCrAccountId,
                  drAccountId, crAccountId,
                  status='pending', rawExtracted, createdAt)
ImportLog (id PK, batchId, cardName, templateId,
           rowCount, approvedCount, rejectedCount, importedAt)
```

### Utility Tables

```sql
TransactionLink (id PK, txAId, txBId, note, createdAt)
DuplicateReview (id PK, txARef, txBRef, status='FLAGGED',
                 deleteRef, createdAt, updatedAt)
ScratchPad (id PK, title, data JSON, createdAt, updatedAt)
AppSettings (key PK, value, updatedAt)
  -- known keys: anthropicApiKey, dashTiles
Note (id PK, title, body, createdAt, updatedAt)
User (id PK, email, name, preferences JSON, createdAt)
```

### Session 3 Tables

```sql
SavedQuery (id PK, name, question, mode='table', createdAt, updatedAt)
  -- User-named pinned questions for the (paused) Ask FinApp modal.
QueryPattern (id PK, signature, sqlTemplate, originalQuestion,
              hits=1, confidence='low', lastUsedAt, createdAt, updatedAt)
  -- Ask FinApp's KB. LLM-generalized {PARAM} templates from agent runs.
  -- Confidence ladder: 1 hit=low / 2-4=medium / 5+ or 👍=high; 👎 deletes.
  -- Paused alongside Ask. Code intact; matcher unreachable from UI.
SavedReport (id PK, name, config TEXT JSON, createdAt, updatedAt)
  -- Reports pivot builder. config is the full {filters, rows, cols, values}
  -- shape. Loadable by id; CRUD synced via syncAfterWrite() to Drive.
```

---

## Key Patterns

### SQL — always use parameterized queries

```javascript
// ✓ Correct
db.run('INSERT INTO "Transaction" (id, description) VALUES (?, ?)', [genId(), desc]);

// ✗ Wrong
db.run(`INSERT INTO "Transaction" (id, description) VALUES ('${id}', '${desc}')`);
```

`query(sql, params)` returns `[]` of row objects. `queryVal(sql, params)` returns the first cell.

**Pre-existing exception:** `buildTxWhere()` and FT `buildWhere()` use string interpolation for filter conditions. Low risk (inputs are typed date inputs + escaped search strings) but should be parameterized eventually.

### Page rendering — two patterns

**Pattern A — `innerHTML` template** (most pages, including all composite tabs):
```javascript
function _renderTxPage(container) {
  if (!container) container = _getActiveContent();  // see helper below
  container.innerHTML = `…template…`;
}
```

**Pattern B — `createElement`** (Account Tracker, some composite pages):
```javascript
function _renderATPage(container) {
  const wrap = document.createElement('div');
  // build DOM
  container.innerHTML = '';
  container.appendChild(wrap);
}
```

### Composite-page container resolution: `_getActiveContent()`

Composite pages have an inner content `<div>` that owns the rendered body, while a sibling tab-bar persists. Code that re-renders the page after a sort/filter/click change should write into the **inner** content div, **not** the outer page container — writing to the outer div wipes the tab bar.

```javascript
function _getActiveContent() {
  return document.getElementById('atContent')
      || document.getElementById('fsContent')
      || document.getElementById('txComboContent')
      || document.getElementById('teContent')
      || document.getElementById('pageContent');
}
```

Use this helper whenever a click handler needs to re-render "the current page" without resetting tab state. Pattern recurs in Transactions, Future Transactions, Account Tracker, Financial Statements, and Equity Tracker.

### Sub-tab state preservation

Each composite page tracks its own active sub-tab in a module-level `let`:
- `_txComboTab` — Transactions composite
- `_atTab` — Account Tracker
- `_teTab` — Equity Tracker
- `_fsTab` — Financial Statements
- `settingsTab` — Settings
- `dupTab` — Duplicate Review

`navigate(page)` reads/writes these to restore the user's prior sub-tab when they return to a composite page. **Caveat:** `renderSettings()` re-assigns `settingsTab = 'scratchpad'` at the top — deep-link into a settings sub-tab via `navigate('settings'); settingsGoTab('display');` (in that order). See ERRORS.md.

### Visible-tabs filtering: `_visibleTxComboTabs()`

```javascript
function _visibleTxComboTabs() {
  return _TX_COMBO_TABS.filter(t => !(t.id === 'dictate-transaction' && !_showDictateTab));
}
```

User-controlled Display setting `_showDictateTab` (persisted in `AppSettings`) hides/shows the Dictate sub-tab. **`_showDictateTab` must be declared early in the file** — see the dead-tail warning in the file structure section.

### Sortable headers on tile-expansion panels

Each panel keeps its own sort state in module-level `let`s:
- `_aiTxSortCol` / `_aiTxSortDir` — Account Tracker tile expansion
- `_ccTxSortCol` / `_ccTxSortDir` — Credit Card tile expansion
- `_baTxSortCol` / `_baTxSortDir` — Bank Account tile expansion
- `_acTxSortCol` / `_acTxSortDir` — Accrual tile expansion

Default for all: `trxDate DESC`. The sort handlers are named `aiTxSetSort`, `ccTxSetSort`, `baTxSetSort`, `accrualTxSetSort`. **Each handler removes the existing panel before injecting the new one** (otherwise panels stack — see ERRORS.md). The `_accrualReinject()` helper exists because accrual injection is split across two render paths.

### View mode (Phone / Tablet / Desktop / Auto)

Stored in `AppSettings` under key `viewMode`. Module-level `let _viewMode` mirrors it. `_applyViewMode()` toggles two classes on `<html>`:

| View | `html.use-cards` | `html.use-tablet-hide` |
|------|------------------|------------------------|
| Phone | yes | yes |
| Tablet | no | yes |
| Desktop | no | no |
| Auto | matches device width breakpoints | matches device width breakpoints |

CSS picks up the classes:
- `html.use-cards .table-mobile-cards` → table renders as stacked cards via `data-label` attrs
- `html.use-tablet-hide .tablet-hide` → less-important columns are hidden

Settable from Settings → Display → Layout. Handler: `gcSetView(mode)`. **Apply `.table-mobile-cards` to tables that benefit from card layout on small screens.** Apply `.tablet-hide` to non-essential columns. Currently applied to four high-traffic tables (Transactions, Future Transactions, Credit Card detail, Bank Account detail).

### Navigation

```javascript
navigate('dashboard');
navigate('settings');           // mounts settings, resets settingsTab to 'scratchpad'
navigate('transactions');       // mounts composite, restores _txComboTab
navigate('account-tracker');    // mounts composite, restores _atTab
```

To deep-link into a sub-tab: `navigate('settings'); settingsGoTab('display');`. The `XGoTab(sub)` family is the canonical way to switch sub-tabs.

### ID Generation

```javascript
const id = genId();  // UUID v4
```

### Drive Upload

```javascript
// 4th param is the filename — REQUIRED for non-DB files (notifications JSON etc.)
const uploaded = await driveUploadFile(uint8Array, existingFileId || null, driveFolderId, filename);
// existingFileId: null on first creation; pass cached ID for updates
```

---

## Features Snapshot (Session 1 + Session 2)

### Security & Persistence
- **SQL injection fix:** all `db.run()` writes parameterized; `driveUploadFile()` accepts a `filename` arg
- **Service worker (`sw.js`):** network-first HTML, cache-first same-origin static, pass-through cross-origin

### PWA / Install
- `manifest.webmanifest` — `name=FinApp`, `short_name=FinApp`, `display=standalone`, `theme_color=#0f172a`
- `icon.svg` — slate-900 bg, white `$` glyph (works as `any` + `maskable`)
- `<link rel="manifest">`, apple-touch meta tags, SW registration all wired in `index.html`
- Installable from Chrome / Safari; launches in its own window from the home screen

### Transactions / Future Transactions
- `createdAt` surfaced as visible "Created" column; backfill migration in `startApp()`
- Date range filters "Created from / to" on both filter bars
- Collapsible filter bar with active count badge (`txFiltersOpen`, `ftFiltersOpen`)
- Sortable column headers (`txSortCol/Dir`, `ftSortCol/Dir`); `_txOrderBy()` / `_ftOrderBy()` build the ORDER BY
- **Timezone fix:** `trxDate` is now stored as `YYYY-MM-DDTHH:MM:SS.000Z` *built from local date components*, not from `new Date(dateOnly).toISOString()` (which shifts by UTC offset). Applies across all transaction-creation paths.
- **`FutureTransaction.importSource` preservation on migrate:** see schema note above. Recent Dividends now correctly shows future-dated dividends after their due date passes.

### Dictate Transaction
- **Tab:** Settings → Transactions → Dictate Transaction (the standalone landing — toggleable via Display setting)
- **Floating mic** (red, fixed bottom-left at `left:15rem`) on Transactions / Future Transactions / Account Tracker tabs
- **Voice:** Web Speech API push-to-talk; `continuous: false` + session-restart loop to work around mobile Chrome interim-replay
- **Text input:** plain textarea, editable transcript before submit
- **AI:** Anthropic `claude-sonnet-4-20250514`. Header `anthropic-dangerous-direct-browser-access: true`
- **Multi-tx via `#`:** start of each transaction in the input separates a draft. Use `"#"` (quoted) to insert a literal hash
- **Draft review:** creates `DraftBatch (source='Dictate')` + `DraftTransaction`s; same review UI as screenshot import
- **Context system:**
  ```javascript
  let _dtContext = 'tab';   // 'tab' | 'modal'
  let _dtTarget  = 'tx';    // 'tx' | 'ft' — which table receives the approved draft
  ```
- **Modal width:** widened so user doesn't horizontal-scroll
- **Return-to-origin after post:** `_dtCloseOrRefresh()` restores the page where the user opened Dictate
- **Show/Hide toggle:** Display setting `_showDictateTab` controls whether the standalone Dictate sub-tab appears under Transactions. The floating mic and other Dictate entry points are unaffected.

### Account Tracker / Credit Card / Bank Account
- Tile-expansion panels each have sortable headers (default `trxDate DESC`)
- Sort handlers remove the existing panel before re-rendering (idempotent in the DOM)
- Tile-click handlers use `_getActiveContent()` so the tab bar isn't wiped

### Dividends
- **Scheduled Dividends** — `FutureTransaction WHERE description LIKE 'Dividend%'`, ASC (soonest first)
- **Recent Dividends (last 20 paid)** — `Transaction WHERE importSource='Equity' AND description LIKE 'Dividend%'`, DESC (newest first)
- Both tables have bold **Total** footer rows
- Posted dividends from migrated future-dated entries now appear correctly thanks to `importSource` preservation

### Notifications
- `NotificationConfig` table — full CRUD UI in Settings → Configuration → Notifications
- `writeNotificationsJson()` writes `finance-notifications.json` to the user's FinanceApp Drive folder
- Bell icon (🔔) on Credit Card Tracker tiles when notifications are active
- External `FinanceNotifications.gs` Apps Script reads JSON and sends Gmail daily

### Responsive / Layout
- Page width cap removed (`max-w-7xl` dropped) — pages fill the viewport
- **Layout view selector** in Settings → Display: Auto / Phone / Tablet / Desktop
- `.table-mobile-cards` + `data-label` attrs: tables render as stacked cards under Phone view
- `.tablet-hide`: less-important columns hidden in Tablet view
- Currently applied to four highest-traffic tables — extending the pattern is just CSS class additions

### Build History
- Settings → About → Build History panel
- `aboutFetchBuilds()` calls GitHub API to list recent commits on `main`
- Read-only display, useful for "what changed recently?"

### Universal transaction drill-down (Session 3, late)
- Helper: `showTxDrillPanel(anchorEl, {id, txId | ftId | where, label, limit?, filterArgs?})` — folds out a tile right where the user clicked. Detects table context (`closest('tr')`) and inserts as a colspan'd `<tr>` inside tables, or as a sibling `<div>` outside. One panel open at a time; click-outside dismiss; re-clicking the source anchor toggles it off.
- Shared row actions: `_txRowActionsHtml(txId, kind?)` returns Edit + Link + Open-in-Tx as small icon buttons. `kind='ft'` substitutes a single Open-in-Future-Tx button (FutureTransaction has no Edit/Link wired). Used by both the drill panel AND the existing tile expansions.
- Navigation: `txOpenFiltered(partial, label?)` merges partial filter overrides into `txF`, sets `_txComboTab='transactions'`, opens the filter bar, navigates. Falls back to a toast showing the active filter label.
- Edit / Link: `drillEditTx(id)` / `drillLinkTx(id)` — if the user is already on the Transactions tab, the modals are mounted and open immediately. Otherwise navigate then `setTimeout(60)` before opening.
- Surfaces wired:
  - **CC / BA / AI / Accruals tile expansions** — gained an Actions column with `_txRowActionsHtml` on each row.
  - **P&L rows** — clicking the Actual cell folds out the tx that make up that account's sum across the selected period range. Filter side (drId vs crId) routed by account type.
  - **Balance Sheet rows** — clicking the Balance cell folds out the running balance's underlying tx through `bsPeriod`. Header label notes "running balance through YYYYMM" since SUM(panel rows) ≠ displayed balance.
  - **Dashboard MTD Income/Expenses tiles** — Actions column added to the existing transaction list.
  - **Recent / Scheduled Dividends** — Actions column on both tables; Scheduled uses `kind='ft'`.
- **Surfaces deferred** (Phase 2):
  - Projected Balance Sheet — cells are forward-looking budget projections, not transaction sums, so drilling doesn't have a direct mapping.
  - Budget grid — cells own onclick for budget edit + oncontextmenu for notes; drill would conflict. Could be added via alt+click.
  - Future Transactions list — rows already have Edit / Del; the user can drill on the FT row itself via showTxDrillPanel({ftId}) but no inline wiring yet.
  - Equity lots / sales — each is linked to a Transaction via `linkedTxId`; could drill into the linked tx.
  - Duplicate Review pairs — could fold out both tx side by side.
  - Transactions list main rows — already have Edit / Link / Delete inline; no additional drill needed (user is already there).
- **How to add a new surface**: in the surface's row HTML, set `data-drill-anchor` on the cell + `onclick="showTxDrillPanel(this, {id:'<unique>', where:\"<sql>\", label:<json>, filterArgs:{...}})"`. Or for already-rendered tx lists, just add `<td>${_txRowActionsHtml(t.id)}</td>` to the row.

---

## Features Snapshot (Session 3 additions)

### Browser back-gesture restoration (synthetic history)
- Every `navigate(page)` and every composite `XSetTab(sub)` call `_pushNavState(page, sub)` which `history.pushState`-es a `{__finapp, page, sub}` entry. Single `popstate` listener restores prior state without re-pushing (guarded by `_navFromPop`).
- URL is never changed (no GitHub Pages 404 risk).
- `_historyReady` stays false until just before the post-login `navigate('dashboard')`, so the `repPlaySave` dead-tail's orphan `navigate('transactions')` doesn't pollute the stack on script load.

### PWA long-press shortcuts + maskable icon
- `manifest.webmanifest` has `shortcuts`: Dictate / Trxns / Future / Home. Each shortcut URL is `./?startPage=…&sub=…`. `startApp()` reads those params, deep-links via `navigate(startPage) + _switchSub(...)`, then strips the query so reloads don't re-fire.
- New `icon-maskable.svg` (font-size 260 instead of 320) for circular-mask launchers (Pixel, Samsung). Multiple sized entries in the manifest icons array.
- SW cache bumped `v1 → v2 → v3` over the session; users on the old SW pick up changes on next launch.

### Day-of-month: 1–31 + explicit "Last day"
- Storage: `dayOfMonth` (Repeatable), `paymentDueDay` (CreditCard). NULL = unset; 1–31 = that day clamped to month-end on short months; 32 = explicit "Last day". Schema unchanged.
- Helpers: `DOM_LAST=32`, `_daysInMonth`, `_resolveDom`, `_domDisplay`, `_domOptions`.
- All three form inputs (Settings → Repeatable, Settings → Credit Cards, Transactions Repeatable composite) are now `<select>` boxes populated by `_domOptions(stored)`.
- Consumption sites updated: `migrateFutureTransactions` (auto-gen), CC tile due-date math (current + next month resolved separately), `repPlay` (manual play).
- `FinanceNotifications.gs` rewritten from scratch (file wasn't in the repo) to mirror the same logic.

### Floating pill (Dictate · New transaction · Ask · Reports)
- One `_floatingPillHtml()` returns a two-half pill (red Dictate mic + slate Ask button + thin separator).
- Mounted ONCE in `startApp()`, appended to `document.body`. `position:fixed` so DOM placement is irrelevant.
- Dictate context derived at click time via `_dtCtxFromPage()` (Future Transactions → 'ft', otherwise 'tx').
- **Session 3 evolution:** right half was Ask (LLM) → became Reports (deterministic) → paused → **restored Nov 2026** (dark like the other halves, tooltip "Reports"). Navigates to `renderReports`.
- **Nov 2026:** an **Ask** button (speech bubble with a question mark) sits between New transaction and Reports. `rptOpenAsk()` opens Reports and focuses the Ask box.

### Ask FinApp (paused, code intact)
- **Architecture:** Single Chat mode. KB-first routing: HIGH → cached SQL single-shot; MEDIUM → cached SQL with visible "inferred params" assumptions; LOW → tool-using agent (`describe_table`, `distinct_values`, `sample_rows`, `run_query`) that iterates until it has enough grounding to answer.
- **Honest empty:** `_askIsLogicallyEmpty(rows, columns)` catches single-row all-zero aggregates. Empty results never get a confident LLM narrative; SQL panel auto-shows with a yellow warning.
- **KB:** `QueryPattern` table. Agent runs auto-populate after success (non-empty only). 👍 promotes (hits++ → low / medium / high). 👎 deletes. Modal sidebar has a "Clear all cached patterns" admin button.
- **Token economy:** System prompt wrapped with `cache_control: {type: 'ephemeral'}` on agent calls. 90% input-token discount on iterations 2-N within 5-min TTL. Reduces rate-limit risk significantly.
- **Why paused:** Despite many targeted fixes, NL-to-SQL against opinionated finance data kept producing partially-correct answers. User pivoted to deterministic Reports. See `ERRORS.md` → "LLM-SQL whack-a-mole."
- **Reviving:** Pill no longer routes to `askOpen`. The function still works if called directly. Modal HTML is built lazily on first call.

### Reports — self-service pivot builder (live again, Nov 2026)
- **Surface:** Sidebar entry under Review (after Documents) + the pill's right half.
- **Nov 2026 hardening (step 1 of conversational analytics):**
  - **Date shortcuts:** `RPT_DATE_PRESETS` + `_rptPresetRange()`. Stored as `config.datePreset` (`this_month`, `last_month`, `this_quarter`, `last_quarter`, `this_year`, `last_year`, `last_12`, `custom`; absent = all time). Resolved at query time on `tx.period`, so saved reports stay relative. `custom` keeps the old managed `date between` filter (hidden from the Filters chips). All WHERE building goes through `_rptWhereParts(cfg)` (used by `_rptBuildQuery` and `rptDrillDown`).
  - **Charts:** `_rptChartModel()` picks the form from the pivot shape: time rows + one series → line; time rows + several additive positive series → stacked bars; category rows → horizontal bars sorted by size (top 25). >8 series fold into "Other". Fixed 8-colour palette `RPT_SERIES_COLORS`. Clicking a mark drills down. `config.view` = `chart` (default) | `table`. Chart instance `_rptChart`, also pushed to `activeCharts`.
  - **Quick starts:** `RPT_QUICK_STARTS` shown on the empty state.
  - **Phone layout:** `RPT_CSS` + `RPT_PHONE_RULES`, applied under `@media (max-width:768px)` and under `html.use-cards` (Phone view mode). Result first, setup below, field library behind "+ Add a field".
  - **Click a field:** measures → Values; dimensions open an "Add to Rows / Columns / Filters" menu (`_rptFieldClick`, works with touch).
  - **Filter editor:** modal (`rptEditFilter`, `rptFilterApply`, `rptFilterCancel`) with a datalist of real values (`_rptDistinctValues`), month picker for Period, date picker for Date. Cancelling a just-added filter removes it.
  - **Honest empty:** a report whose only row is all null/0 says "No transactions match" instead of showing $0.
- **Ask (step 2, Nov 2026):** Ask box at the top of the Reports page (`rptAsk`).
  - `_rptAskClaude` calls `claude-opus-5-5` (effort `low`, `fallbacks: "default"` + beta `server-side-fallback-2026-07-01`) with **structured output** (`output_config.format` json_schema from `_rptAskSchema()`): enums for every field, measure, preset and operator. System prompt `_rptAskSystemPrompt()` is static (cached); the user turn carries today's date + the account list (`_rptAskContext`). No transactions are sent.
  - `_rptPlanToConfig` validates and drops anything unknown, matches eq/ne text values against real values (`_rptResolveValue`, case/spacing-insensitive) and warns when a name isn't found.
  - `answerable: false` → no report, just Claude's one-sentence reason.
  - The answer sentence (`_rptAnswerSentence`) and "How I read it" (`_rptDescribeConfig`) are computed by code from the result/config, never by the model. Both refresh when the builder is edited.
  - Same API key as Dictate (`AppSettings.anthropicApiKey`).
- **Ask chat (Nov 2026):** the tray's Ask button (`askChatToggle`) grows a floating chat window (`#askChat`, z-index 250, CSS `ASK_CSS` injected once) out of the button. Desktop: drag by header, CSS `resize: both`, "make bigger" toggle; box remembered in localStorage `finapp.askChat.box.v1`. Phone (`<640px` or `html.use-cards`): full screen. Conversation `_askMsgs` kept in localStorage `finapp.askChat.v1` (last 40, cleared on Sign Out).
  - `_askHistory()` sends earlier turns to Claude: the person's messages + Claude's previous setups as JSON (assistant turns), so follow-ups edit the last setup. Context (date + accounts) is prepended to the first user turn.
  - Schema now has `reply_type` (`report` | `clarify` | `cannot`, replaces `answerable`), `options` (tap-to-answer chips for clarify) and `chart` (`auto|bar|line|pie|table`).
  - Each answer card runs `_rptCompute(cfg)` (engine without touching the Reports page; `_rptWith` swaps the globals) and draws with `_rptDrawChart(..., {compact:true, maxRows:10})`. Card buttons: chart type, Open in Reports (`askOpenInReports`), Save as report (`askSaveReport` → SavedReport).
  - Reports page: chart type picker (`rptSetChartType`, `config.chartType`: bar/line/pie; pie folds past 8 slices into Other and falls back to bars when it can't apply). The Reports Ask box now sends into the chat (`rptAsk` → `askSend`).
- **Ask: investment returns (Nov 2026):** tool `investment_returns` (`_askInvestments`, async; `ASK_TOOL_RUN` calls are awaited now). Reads `EquityLot` (buys), `EquityLotSale` (sales: proceeds, gainLoss), `MarketPrice` (price, updatedAt, isManual) and dividends from transactions described `Dividend - TICKER` (`_askDividendsByTicker`, last word = ticker, so QQQI doesn't count as QQQ). Per ticker: shares held, avg cost, cost basis held, price + date + source, market value, unrealized gain/%, realized gain, dividends, total invested, total return/% (unrealized + realized + dividends over money put in), money-weighted annualized return (`_askXirr`, only after 30 days; note under a year), buy/sale/dividend lists. Several tickers → `portfolio` totals. `price_override` for what-ifs, `live_price` uses `_eqFetchTickerPrice` without saving it. Card shows `_askInvHtml`.
- **Reports folded into Ask (Nov 2026):** the Reports page is retired. Route `ask` (sidebar "Ask"; the tray's grid button; old `reports` links are aliased in `navigate`) runs `renderAskPage`, which moves the same `#askChat` element into the page with class `docked` (`wide` at 860px+ shows the pins column). `navigate` calls `_askUndock()` first so the element is moved back to `<body>` before the page is replaced.
  - **Pinned answers** = rows in `SavedReport` (so earlier saved reports appear automatically): `_askPinList`, `askSaveReport` (Pin), `askPinUpdate`, `askOpenPin` (adds a `report` card that reruns on today's data), `askRenamePin`, `askDeletePin`, `_askRenderPins`, `askTogglePins` (overlay when not wide).
  - **Edit sheet** (`askEdit(id)` / `askEditClose(apply)`, `#askEdit`, z-index 280): renders the old builder (`_rptBuilderHtml()`: date chips, filter/rows/columns/values boxes, field library behind "+ Add a field", result with Chart/Table/Transactions, chart type, drill-down, Export CSV) on a copy of the answer's config in `_rptConfig`. Done copies it back (`m.edited`, mentioned to Claude in history). Show SQL and the Reports page's save bar, Ask box and drag-and-drop page layout are gone; drag-and-drop still works inside the sheet.
- **Ask as an analyst, phase 1 (Nov 2026):** Ask no longer returns one report setup. `_askRunAnalyst` runs a tool-use loop with Claude (`_askPost`; no structured-output format; `output_config.effort: 'medium'`; top-level `cache_control` for the growing conversation plus a breakpoint on the system prompt). Tools (`_askTools`, executed by `ASK_TOOL_RUN` on the Reports engine via `_askToConfig` → `_rptPlanToConfig`): `run_report`, `compare_periods`, `monthly_average`, `look_at_transactions` (max 25 rows), `find_names` (accounts or descriptions). Claude ends with `give_answer` (text, assumptions, show_step, chart, followups) or `ask_user` (question + tap options). Forced `tool_choice` is not used (it 400s with thinking): if Claude ends without an end tool it is nudged once.
  - Each loop turn appends Claude's `content` unchanged (thinking blocks included) and returns all `tool_result`s in one user message (`is_error` for failures). Limits: `ASK_MAX_ROUNDS` 6 calculation rounds, `ASK_MAX_CALLS` 9 requests.
  - **Number check** (`_askNumbersIn`, `_askCheckNumbers`): every $ amount, % and number over 31 (years excluded) in the answer must match a number in this question's tool results, the person's own words, or the facts saved with recent answers (`m.facts`), within the rounding it was written with. A mismatch goes back to Claude once as an error; if it still fails, the card shows a ⚠ line naming the figures.
  - Earlier turns go back as plain text (`_askTurnText`: answer + assumptions + step labels + step results JSON, capped), not as the original tool calls.
  - Answer card `type: 'analyst'` (`_askAnalystCardHtml`): Claude's text, the chart/table of `show_step` (its config is copied to `m.cfg`, so chart switch / Open in Reports / Save as report work as before; a comparison shows `_askCmpHtml`), "What I assumed", "How I worked it out" (collapsible step list), follow-up chips. `type: 'ask'` replaces `clarify`. Old `report`/`clarify`/`cannot` messages still render.
  - Removed: `_rptAskSchema`, `_rptAskSystemPrompt` (data knowledge now in `_askDataGuide`), `_rptAskClaude`, `_askReplyFromPlan`.
- **Groups of categories (Nov 2026):** new filter operator `in` ("is one of"; list kept in `f.values`, `_rptInValues`, SQL `IN (...)`), also usable by hand (checkbox list in the filter modal). The prompt tells Claude to interpret words like *discretionary*, *essentials*, *fixed bills* itself and return `dr_name in [...]` from the real account list, and to name the categories in `note`. Unknown names are dropped with a warning. Fixes "Show me the discretionary spend I made this year?" being rejected.
- **Also added for Ask:** `view: 'list'` (Transactions list, `_rptRunList`, honours filters/dates/`sort`/`limit`), `amount` filter-only dimension with ops `gt`/`lt` (`_rptOpsFor`), and `config.sort` (`value_desc`/`value_asc`) + `config.limit` applied in `_rptPivot` (`allRowCount` keeps the pre-limit count).
- **Semantic model** (hand-curated JS arrays at the top of the Reports module):
  - `RPT_DIMENSIONS`: 15 fields in 3 categories — `When` (Date, Year, Quarter, Period YYYYMM, Month name, Day of week), `Where` (Debit/Credit account name/type/grouping), `What` (Description, Source, Reconciled). Each carries an SQL expression that drops into SELECT and GROUP BY.
  - `RPT_MEASURES`: 5 fields — Sum / Avg / Max / Min of Amount, Transaction count.
  - `RPT_FILTER_OPS`: eq / ne / contains / between.
- **Query compiler** (`_rptBuildQuery`): composes `SELECT … FROM "Transaction" tx LEFT JOIN Account dra LEFT JOIN Account cra WHERE … GROUP BY … ORDER BY … LIMIT 5000`.
- **Pivot transformer** (`_rptPivot`): flat group-by rows → `{headerCols, rowKeys, matrix, rowTotals, colTotals, grandTotal}`. Totals are only computed for additive measures (SUM, COUNT) — AVG/MIN/MAX get blank totals.
- **UI:** Left field library (When / Where / What / How much), drop zones (Filters / Rows / Columns / Values), live result table with totals + Export CSV + Show SQL.
- **Drag-and-drop:** HTML5 API on desktop; click/tap menu everywhere.
- **Drill-down:** Click any value cell → modal lists underlying transactions for that row × col × filters intersection. Independent Export CSV.
- **Save/Load/Delete:** `SavedReport` table. Top-bar dropdown for browsing.
- **Roadmap:** Settings → About → "Roadmap — Reports". A–E Shipped (D partly: comparison / % of total still later). "Ask" (Claude fills the report setup; the app does the maths) Planned.

---

## State Variables Quick Reference

| Variable | Type | Purpose |
|----------|------|---------|
| `_txComboTab` | string | Active sub-tab on Transactions composite |
| `_atTab` | string | Active tab on Account Tracker |
| `_teTab` | string | Active tab on Equity Tracker |
| `_fsTab` | string | Active tab on Financial Statements |
| `settingsTab` | string | Active sub-tab on Settings (reset by renderSettings) |
| `dupTab` | string | Active sub-tab on Duplicate Review |
| `_viewMode` | 'auto'\|'phone'\|'tablet'\|'desktop' | User-selected layout mode |
| `_showDictateTab` | boolean | Show standalone Dictate sub-tab. **Declared early (line ~2544)** |
| `_aiTxSortCol/Dir` | string | Sort state for Account Tracker tile expansion |
| `_ccTxSortCol/Dir` | string | Sort state for Credit Card tile expansion |
| `_baTxSortCol/Dir` | string | Sort state for Bank Account tile expansion |
| `_acTxSortCol/Dir` | string | Sort state for Accrual tile expansion |
| `_dtContext` | 'tab'\|'modal' | Dictate UI context |
| `_dtTarget` | 'tx'\|'ft' | Which table approved drafts post to |
| `_dtRecognition` | SpeechRecognition | Web Speech API instance |
| `_dtFinalTranscript` | string | Accumulated transcript |
| `_dtSessionBase` | string | Text from prior session restarts |
| `_dtMicHeld` | boolean | Push-to-talk button state |
| `notifFileId` | string | Cached Drive file ID for notifications JSON |

---

## Key Helper Functions

| Function | Purpose |
|----------|---------|
| `query(sql, params)` | SELECT → array of row objects |
| `queryVal(sql, params)` | SELECT → first cell value |
| `db.run(sql, params)` | INSERT/UPDATE/DELETE |
| `db.getRowsModified()` | Affected row count after `db.run()` |
| `syncAfterWrite()` | Debounced Drive sync (~500ms) |
| `writeNotificationsJson()` | Write notification config to Drive |
| `genId()` | UUID v4 |
| `fmtCurrency(v, decimals)` | Format number as USD |
| `fmtDate(isoStr)` | Format ISO date as "May 15, 2026" |
| `escHtml(str)` | Escape HTML entities |
| `navigate(page)` | Navigate to a page (restores sub-tab state where applicable) |
| `_getActiveContent()` | Returns the inner content `<div>` of the active composite page |
| `_visibleTxComboTabs()` | Filtered list of Transactions sub-tabs (honors `_showDictateTab`) |
| `_applyViewMode()` | Toggle `html.use-cards` / `html.use-tablet-hide` classes |
| `gcSetView(mode)` | Set + persist view mode |
| `gcToggleDictateTab()` | Toggle + persist `_showDictateTab` |
| `aiTxSetSort` / `ccTxSetSort` / `baTxSetSort` / `accrualTxSetSort` | Sort handlers for tile-expansion panels |
| `_accrualReinject()` | Re-inject accrual panel (handles two render paths) |
| `_dtProcessText(text, onComplete)` | Send dictate text to Anthropic, create draft batch |
| `_dtCreateMultiDraft(segments)` | Build multi-draft batch from `#`-split segments |
| `_dtCloseOrRefresh()` | After draft post: close modal + return to origin page |
| `aboutFetchBuilds()` | Fetch recent commits for Build History panel |
| `currentPeriod()` | Current `YYYYMM` string |
| `_itGetApiKey()` / `_itHasApiKey()` | Anthropic API key from AppSettings |
| `acctPickerHtml(id, val, placeholder, opts)` | Account search picker |
| `showToast(msg)` | Temporary toast notification |
| `settingsGoTab(sub)` / `xGoTab(sub)` family | Set + render a sub-tab — use after `navigate(x)` |

---

## External Services

### Google Drive
- Scope: `https://www.googleapis.com/auth/drive.file` (app can only access files it created)
- Main DB: `FinanceApp/finance.sqlite`
- Notifications: `FinanceApp/finance-notifications.json`
- `notifFileId` is cached at module level

### Firebase Realtime Database
- Session lock only (prevents two tabs from writing simultaneously)
- Path: `/locks/{emailKey}` (email with special chars replaced by `_`)
- **Rules are currently open** — see `firebase-security-rules.md`
- Nov 2026: requests can now carry a Firebase ID token (`_fbEnsureAuth()` exchanges the Google access token via `accounts:signInWithIdp`). Switched on by setting `FIREBASE_WEB_API_KEY`; while blank, the app uses open mode as before.
- Lock failure is non-fatal — app continues with a console warning

### Anthropic API
- Key in `AppSettings.anthropicApiKey` (per-user, configured via Settings)
- Browser header required: `'anthropic-dangerous-direct-browser-access': 'true'`
- **Sonnet 5.5 (`claude-sonnet-5-5`)** — Dictate (`_dtProcessText`), sent with `thinking: {type: 'between_tools'}` (thinking off)
- **Haiku 5.5 (`claude-haiku-5-5`)** — screenshot import and ticker lookup, sent with `thinking: {type: 'disabled'}`
- Always read replies with `_claudeText(data)`; current models can return non-text blocks first, so `content[0].text` is not safe.
- Account usage panel still calls the legacy `/v1/usage` endpoint (needs an Admin key; shows a hint otherwise).

### Google Apps Script (Notifications)
- External — user creates at script.google.com
- Source: `FinanceNotifications.gs`
- Reads `finance-notifications.json` from Drive daily, sends Gmail via `GmailApp.sendEmail()`
- Writes a sent log back to JSON to prevent duplicates
- Setup: `notifications-setup.md`

---

## Known Issues / Pre-existing Tech Debt

1. ~~Dead-tail~~ — removed Nov 2026.

2. **`buildTxWhere()` and FT `buildWhere()`** still interpolate dates/search strings into SQL. Low real-world risk (dates are typed inputs, strings are `replace(/'/g,"''")`-escaped) but should be parameterized.

3. **Inline `onclick` handlers** in `innerHTML` templates throughout. Works, but harder to debug than `addEventListener`.

4. **Schema duplication.** Some table definitions appear in both `_initCoreSchema()` and `startApp()` migrations. Consolidate eventually.

5. **Firebase rules** are open. See `firebase-security-rules.md` for the tightening plan (requires adding Firebase Auth or a custom JWT).

6. **Single file, ~15,500 lines.** Maintainable for solo dev but module split would help future work. Reports module (~880 lines) and Ask module (~1000 lines, paused) account for most of session 3 growth.

7. **Service worker cache during dev.** When iterating on `index.html` against a browser that previously loaded the PWA, hard reload alone is not enough — unregister the SW first, test in incognito, or bump the `CACHE` constant in `sw.js` (currently `'finapp-shell-v3'`).

8. ~~**Ask FinApp module — dead in UI.**~~ Removed Nov 2026. Original note: ~1000 lines of Ask code (state, modal, agent loop, KB matcher, KB store, narrative, render, save, feedback, Clear KB button) remain in the script. The floating pill no longer routes there. If reviving, see `ERRORS.md` → "LLM-SQL whack-a-mole" for the failure modes to design around. If not, delete in a cleanup pass.

9. **Reports module — UI surface paused.** Phase A+B fully built and working when navigated to directly. Sidebar entry removed; pill's right half visually muted. Hardening pass needed before re-promoting: inline filter editor (replacing `prompt()` calls), responsive/touch layout, sub-account dimension, calculated measures, charts, date presets. See Roadmap card in Settings → About.

10. **Filter editor uses `prompt()`.** OK for MVP; ugly in production. Inline popover deferred to Reports Phase E.

---

## Deployment

```bash
git add index.html             # or whichever files you changed
git commit -m "short description"
git push origin main
# GitHub Pages auto-deploys in ~60 seconds
```

No build step. The file you edit IS the file that gets served.

**Local permission rule:** `.claude/settings.local.json` allows `git push` to `main` without re-prompting on every push.

---

## Session 2 (2026-05-27) — Summary

12 commits shipped:

1. `a1262d0` — Dictate UX: timezone, modal width, multi-tx `#` delimiter, return-to-origin
2. `97132da` — Sub-tab state preservation across navigation (composite pages)
3. `1829ada` — Build History panel in Settings → About
4. `7cbc378` — Fix sub-tab bar getting wiped (introduced `_getActiveContent()` pattern)
5. `ae23e39` — Widen pages (drop max-w-7xl); responsive POCs on selected tables
6. `550f458` — Apply mobile card layout to four highest-traffic tables
7. `fb97d3c` — Layout view selector in Settings → Display (Auto/Phone/Tablet/Desktop)
8. `078e65a` — Installable PWA: manifest, icon, service worker
9. `8f7e223` — Sortable headers on tile-expansion transaction panels
10. `37a58c6` — Fix sort clicks stacking duplicate panels on CC/BA
11. `237f2b1` — Show/Hide Dictate Sub-tab toggle in Settings → Display
12. `b625df4` + `d649b75` — Recent Dividends bug + deeper fix: preserve `importSource` through FT→Transaction migration

All decisions, rationale, and rejected alternatives are in `MEMORY.md`. All session-2 failure modes and how to avoid them are in `ERRORS.md`.

---

## Session 3 (2026-05-28) — Summary

14 commits shipped (session arc: small UX wins → ambitious LLM Ask → many targeted prompt fixes → architectural pivot to deterministic Reports → paused Reports UI):

1. `427bd78` — Back gesture restores previous tab/sub-tab (synthetic history)
2. `4883d1d` — PWA: long-press shortcuts + sized icons + maskable variant
3. `0bec5f2` — Day-of-month: allow 29-31 and explicit "Last day" for Repeatable & CC
4. `9a35e87` — Add `FinanceNotifications.gs` with day-of-month resolver (fresh-written; user pastes into Apps Script)
5. `ee2ce52` — Ask FinApp: conversational reporting (Phase 1+2) + Dictate/Ask floating pill
6. `06f7d10` — Floating Dictate + Ask pill: mount once globally (visible on every page)
7. `aebac03` — Ask FinApp v2 rebuild: KB + tool-using agent + honest empty-result UX
8. `bf699c6` — Ask: fix date awareness + aggregate-empty detection + honest chip
9. `39972d6` — Ask: dash normalization + broad-LIKE preference + mandatory empty-debug
10. `4152391` — Ask: hard-mandate AND-of-substrings LIKE + sanity-check aggregate counts
11. `8c5400e` — Ask: Clear KB cache button in modal sidebar
12. `6a9a005` — Ask: prompt caching + 429 handling + smaller tool-result cap
13. `324403e` — Reports: self-service pivot builder (Phase A+B). Ask pill → Reports.
14. `e18ba1d` — Reports: pause UI surface — remove sidebar entry, grey the pill

All decisions, rationale, and rejected alternatives are in `MEMORY.md` → "2026-05-28 — Session 3". All session-3 failure modes and how to avoid them are in `ERRORS.md` (the LLM-SQL whack-a-mole entry, aggregate-empty, Unicode dashes, KB poisoning, prompt caching, edit-tool anchor disappearance).


---

## Changes after session 5 (not previously documented)

- **2026-09-26** — `d33f14d`, `accdfb9`, `d0e2790`: **Sensitivity Analysis** page (sidebar entry) with Scenario / Sensitivity / Holdings tabs, linked to Equity tickers via a per-ticker checkbox.
- **2026-11-21** — `0915d19`, `7f0c529`: **Pending** flag on transactions (`Transaction.isPending`, checkbox in the form and rows, "Pending" filter, report dimension). Also an account-picker click fix (`onclick` instead of `onmousedown`). Note: the first of these two uploads briefly replaced the app with an older ~5,700-lines-shorter file; the second upload 13 minutes later restored it.

## Nov 2026 clean-up — Summary

- Version safety net: named snapshots + rollback guide (`VERSIONS.md`).
- Removed the load-time dead-tail (cleared 2 uncaught errors and ~14 null-DB SQL errors on every page load).
- Fixed `let accessToken` being swallowed by the comment on the line above it (it was an implicit global; sign-out and idle sign-out threw `accessToken is not defined` when no token was set).
- Removed the abandoned Ask FinApp module.
- Deleting a transaction that has refunds now warns, keeps the refunds, and clears their `linkedTxId` and `TransactionLink` rows (`_txRefundDeleteWarning`, `_txUnlinkDeleted`) — single and bulk delete.
- AI calls moved to Sonnet 5.5 / Haiku 5.5 with thinking off and safe text extraction (`_claudeText`).
- Firebase auth support (off until `FIREBASE_WEB_API_KEY` is set) + lock-down guide.
- Automatic syntax check on every push / PR (`.github/workflows/check.yml`).
- Verified with a headless browser against `finance-demo.sqlite`: every page renders, no new errors.

- **2026-11-30** — **Pending Reconciliation / Pending Posting.** The old "Pending" checkbox is now labelled **Pending Reconciliation** everywhere (DB column stays `Transaction.isPending`, dashboard tile key stays `'Pending'` so saved tile settings keep working). New **Pending Posting** checkbox (`Transaction.isPendingPosting`, added by ALTER in startApp): a ticked row is left out of every balance, P&L, budget, chart, report and Ask answer until unticked. Done centrally in `_txReadSql()`, which `query()`, `queryVal()` and the Reports `db.exec` calls run every SELECT through: it swaps `"Transaction"` for a posted-only subquery. Reads that must see unposted rows (Transactions list, edit form, link/refund modals, duplicate scan, sidebar/backup counts, the two Dashboard tiles) carry the marker `/*ALL_TX*/` (constant `TX_ALL`). **New code that reads transactions gets the posted-only view by default; add `TX_ALL` only when the user must see unposted rows.** Two Dashboard tiles (Pending Reconciliation, Pending Posting) open a list; the Pending Posting list has a Post button per row, and "Open in Transactions" filters by the new `txF.posting` filter.
- **2026-11-30 (b)** — Repeatable templates get the same two boxes (`RepeatableTransaction.isPending` / `isPendingPosting`, also added to `FutureTransaction`). New and edit template forms show them; Play pre-ticks them from the template; auto-generate, Play and future-dated transactions carry them, and `migrateFutureTransactions` copies them when a future row posts. The main form's future-dated save/edit now keeps them too. The Future Transactions page has its own copy of the transaction form (`txFormModal` inside `_renderFTPage`); it now has both boxes too, and the Future Transactions list tags flagged rows.
- **2026-11-30 (c)** — Pill "New transaction" opens the transaction form over whatever page is showing instead of jumping to Transactions (`txOpenNewFromPill`). Pages that already have the form (Transactions, Future Transactions) reuse it; others get it mounted in `#txFormOverlayHost` (`_txOpenFormOverlay`). After Save, `_txRefreshBehind()` redraws the page in place (Account Inquiry keeps its open panel, Dashboard its open tile, Transactions its filters; other pages re-render with scroll restored; Ask/Settings/Documents/Roadmap/Shock Test/Import are left alone). The modal markup lives in `_txFormModalHtml(ic)`.
- **2026-11-30 (d)** — Transaction form: **Amount accepts formulas** (`evalAmountFormula`: numbers, + - * / and brackets, optional leading "=", "$" and commas ignored; hand-written parser, no eval). A "= $X" line shows under the box. **Live balance preview** under DR and CR (`_txFormPreviewUpdate` / `_txAcctBalance`): balance after save, P&L accounts for the transaction's period (PTD), balance-sheet accounts inception to date; posted rows only, the edited row's saved amount excluded, and no change shown while Pending Posting is ticked. The Future Transactions page now uses the shared `_txFormModalHtml` instead of its own copy.
- **2026-11-30 (e)** — Amount boxes use the normal text keyboard (the phone decimal pad had no + * / keys, so formulas couldn't be typed there). Negative amounts are allowed on the transaction form, Repeatable templates and Play. The template, Play and Refund amount boxes take formulas too (Refund still has to be above zero).
- **2026-12-01** — **Realized gains and losses reach the books.** A sale used to post one "Sell T" entry for the full proceeds (DR cash / CR investment), so the investment account drifted from cost and the P&L never saw the gain. `eqSaveSell` now posts "Sell T" for min(proceeds, cost basis) and a second entry for the difference: gain = DR cash / CR gain-loss account, loss = DR gain-loss account / CR investment, described `Realized gain - T` / `Realized loss - T`, id in `EquityLotSale.gainTxId`. The gain-loss account is picked on the Record Sale form (default key `sellGl` in Settings → Default accounts); if none is set, `_eqEnsureGainLossAcct()` creates INCOME account code `RGL` "Realized Gain/Loss on Investments" (role NULL, so it is on the P&L; a loss shows as negative income). Cost basis is still the lot the user picks (specific lot). Reverse sale deletes both entries. **Past sales are left as recorded** (Dhruv, 2026-12-01): sales with no `gainTxId` keep their single full-proceeds entry, so the investment account is still off by their gains and they're not on the P&L.
- **2026-12-01 (b)** — **Brokerage fees.** Buy / Vest: new Fees box; Total Cost = qty × price + fees (still editable) is what posts, and the lot's `price` is stored as Total Cost / qty, so buy fees are in the cost basis everywhere (sales, unrealized gain, Ask). Record Sale (Dhruv: the fee must be an expense): new Fees box and Fees Account picker (default key `sellFee`, Settings → Default accounts). The fee posts as its own entry `Sale fee - T`, DR fees expense / CR cash, id in `EquityLotSale.feeTxId`; proceeds and realized gain stay gross (qty × price − basis). Cash net = proceeds − fee. A fee with no expense account picked is refused. Reverse sale deletes the fee entry too.
- **2026-12-01 (c)** — **Loan payments split into principal and interest.** New `Loan` table and Settings › Configuration › **Loans** tab (`loansTab`, `loanShowModal`, `loanSave`): loan account (liability), interest account (expense), annual rate, optional escrow account + fixed escrow per payment, status; one active loan per loan account. On the transaction form, when the DR account is an active loan's account (new entries and Future Transactions, not edits of posted rows), a blue panel offers **Split into principal and interest** (ticked by default): Interest is pre-filled as balance before the payment date × rate ÷ 12 (`_loanSplitCalc`, posted rows only), Escrow from the loan, Principal = amount − interest − escrow; Interest/Escrow can be typed over (Re-estimate puts the estimate back). Save posts up to three rows via `_loanPostPayment`: `<desc> - principal` DR loan / CR pay-from, `<desc> - interest` DR interest / CR pay-from, `<desc> - escrow` DR escrow / CR pay-from; zero legs are skipped; legs are tied with `TransactionLink` rows (note 'Loan payment'), **not** `linkedTxId` (that is the Refund parent pointer and is summed as "refunded so far"). Unticking posts the payment whole (extra principal). Future-dated entries save one FutureTransaction with `loanSplit=1`; `migrateFutureTransactions` (now ordered by date) splits it when it posts using the balance on that date, principal leg keeps the FT id. Repeatable templates got the same `loanSplit` flag (checkbox shows when DR is a loan, "Loan split" badge on the list); Play on such a template opens the full transaction form pre-filled (`_repPlayLoan`, importSource 'Repeatable') so the interest can be checked; `generateRepeatables` splits too. If the loan setup is deleted or closed, flagged rows post whole. **Loan details and defaults (Dhruv, same day):** the loan setup also holds lender, pay-from account (default CR), monthly payment (default amount), payment day and notes. Picking a loan account as DR on a new transaction fills in CR, Amount and Description where they are still empty (`_txFormLoanDefaults`, hooked in `_apChanged`); the **Pay** button on the Loans screen opens the form pre-filled with this month's payment day (`loanPay`). Also removed `r.lastGeneratedPeriod` from the Settings › Repeatable list query (the column doesn't exist in all databases, which made that list show empty).
- **2026-12-02** — Loan split fixes after Dhruv saw no split when running a payment: **Play on any Repeatable template whose DR is an active loan's account** now opens the split form (before, only templates with `loanSplit=1` did, so existing templates opened the old Play box and posted whole). The split panel now lists the entries Save will post (`#txFormLoanLegs`: DR account, CR account and amount per leg). **Future-dated payments now split on the form too** (Dhruv's Mazda payment on the 25th showed only "splits when it posts"): the Interest/Escrow boxes and the entry list show for future dates, and Save writes one FutureTransaction per leg with those amounts (`_loanPostPayment` with `future: true`), linked like posted legs; each posts on its date. Only editing an existing flagged Future Transaction (loanSplit=1, e.g. from a template) still splits at posting time.
- **2026-12-02 (b)** — **Loans moved to Transactions › Repeatable** (Dhruv: saved loans should show as templates on the Repeatable page, not in Configuration). The Settings › Configuration › Loans tab is gone. The Repeatable page's Loans section now always shows: a "+ New Loan" button (opens `loanShowModal`), one row per saved loan (`_loanRepRows`: name + lender, "<name> payment", rate / balance / next interest, monthly payment, DR loan account, CR pay-from, payment day, status; ▶ Play = `loanPay`, Edit, Del), then any templates typed Loans. `loanSave` / `loanDelete` re-render via `_loanRefresh()`. Also the transaction form modal now scrolls (`max-h-[92vh] overflow-y-auto`) so Save stays reachable on phones when the split panel makes it tall. Interest note: Dhruv's Mazda statements (Oct $25.42 on $11,371.98, Nov $24.30 on $10,346.39, payments received Sep 28 / Oct 25 / Nov 25, rate 2.9%) don't fit monthly or daily simple interest, so the estimate stays balance × rate ÷ 12 and he types the statement interest.
- **2026-12-02 (c)** — **Daily interest and interest-only loans** (Dhruv's Sallie Mae loan: payment varies with days in the month). New `Loan.interestMethod` ('monthly' default | 'daily') and `Loan.interestOnly` (0/1), set on the loan form ("Interest is charged" select, "Interest only" box; monthly payment can be left blank). `_loanInterestEst(loan, ymd)`: monthly = balance before ymd × rate ÷ 12; daily = Σ balance each day × rate ÷ 365 from the last payment (`_loanLastPaidBefore`: last posted row debiting the loan account, or an "… - interest" row debiting its interest account; falls back to the first disbursement) to ymd, so a tranche drawn mid-period only accrues from its own date. Interest only: `_loanSuggestedAmount` = estimated interest + escrow, filled into Amount on Play / when the loan is picked as DR and kept in step with the Date while not typed over (`_txLoanAmtAuto`); `_loanSplitCalc` puts everything after escrow into interest. The Loans rows show "daily" / "interest only", the next due date's interest (`_loanNextDue`) and "≈ amount" or "varies".
- **2026-12-02 (e)** — **Daily interest covers the current month only** (Dhruv). `_loanInterestEst` daily counts from the later of the last payment and the same day one month before the payment date (`_loanMonthBefore`, clamps Mar 31 → Feb 28/29). Before this, a loan with no recorded payments counted from the first disbursement (Sallie Mae showed 149 days, $288.41, instead of 30 days, $58.07).
- **2026-12-02 (d)** — **Three interest bases and prospective rate changes** (Dhruv). `interestMethod` is now 'monthly' | 'daily' (365) | 'daily360' (`_LOAN_METHODS`). Changing the rate or basis on an existing loan asks for an effective date (default today) and writes `LoanRate` rows (seeded with the old terms at '0000-01-01'; rows on/after the new date are replaced). `_loanInterestEst` uses `_loanTermsOn(rates, date)`: monthly uses the terms on the payment date; daily walks each day from the last payment, using that day's balance, rate and basis, so a mid-period change splits the period. Posted entries are never recalculated. The loan form shows the history line ("start 7.2% daily/360 → Oct 10, 2026 9% daily/360").
- **2026-12-02 (f)** — **Stock prices via your own Apps Script relay** (Dhruv picked this over Finnhub / Twelve Data keys). The ↻ Prices buttons had stopped working: Yahoo blocks browser calls (no CORS) and allorigins.win times out; ~8 other free CORS relays tested from the live origin all fail. New `PriceRelay.gs` (web app, Execute as Me, access Anyone, optional `TOKEN`): `GET ?tickers=A,B[&token=]` → `{ok, prices:{T:{price,source}}, failed}`; Yahoo v8 via `UrlFetchApp.fetchAll` (query1 then query2), leftovers via `GOOGLEFINANCE()` in a helper sheet it creates. App: AppSettings `priceRelayUrl` / `priceRelayToken`, set in Settings › Backup & Sync › Stock Price Relay (Save & test fetches AAPL first; not saved if the test fails). `_eqRelayFetch(tickers)` (30 s timeout, readable errors); `eqRefreshPrices` makes one relay call for all tickers; `_eqFetchTickerPrice` (per-row ↻, Ask `live_price`) uses the relay, and only without one falls back to the old Yahoo direct / allorigins attempts. Failure reason shows on the button / row tooltip.
