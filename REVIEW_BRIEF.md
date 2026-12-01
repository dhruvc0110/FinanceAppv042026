# Review brief (Dhruv's file)

The scheduled reviewer reads this every run. It changes this file only by applying a proposal Dhruv marked APPROVE in IMPROVEMENTS.md. Dhruv can edit it any time, and the charter below is how he raises or lowers the reviewer's authority.

## Product in one line
FinApp is Dhruv's personal household finance app: a single-page, installable web app (GitHub Pages) that keeps a double-entry ledger in a SQLite file in his own Google Drive, with dashboards, statements, budgets, investments and plain-language Ask.

## Users (personas)
- **Dhruv, the household's finance manager.** The only user. Knows accounting (debits/credits, accruals, P&L vs balance sheet), so jargon is fine, but he is not a coder. Uses it on desktop for month-end work and on his phone for quick capture and quick looks. Has years of real data, so screens must hold up with lots of transactions.
- **Dhruv on the phone, in a hurry.** One hand, a minute or less: log something he just paid, check a balance, ask a quick question. Every extra tap or tiny target hurts.

## Top jobs
1. Log transactions: the form, Dictate (voice), screenshot import, and scheduled/future items.
2. Glance at the dashboard: net worth, this month's income and spending, what is coming up.
3. Ask a question about his money in plain language (Ask) and trust the answer.
4. Check budget vs actual for the month and move budget between categories.
5. Track investments: Buy-Vest-Sell, holdings, gains and ROI.
6. Read the statements: P&L, Balance Sheet, Cash Flow, net worth over time.
7. Reconcile accounts and credit cards against statements (Account Tracker, cards).
8. Manage future and scheduled transactions and when they post.

## What must never feel bad
- **Numbers he can trust.** The same balance must show the same on every screen (dashboard, statements, Ask, exports). Known trap: there is no single balance chokepoint in the code (see MEMORY.md, Session 5), so any change touching balances must be checked on every surface.
- **Data safety.** Nothing lost, duplicated or silently overwritten. Deletes are confirmed and say what else is affected.
- **Fast on the phone.** Opening the app, logging a transaction and reading the dashboard should feel instant and fit a phone screen.

## Start command and URL
- One-time setup in a fresh session: `cd e2e && npm install && cd ..`
- Walk every journey: `node e2e/run.cjs` (screenshots land in `e2e/out/`, which is not committed).
- How it works: `e2e/lib/app.cjs` serves the repo on a local port, loads the app in headless Chromium, swaps in `e2e/demo/finance-demo.sqlite` instead of Google sign-in, and serves the CDN libraries from `e2e/node_modules`. Google, Firebase and Anthropic calls are blocked, so Drive sync, Dictate, screenshot import and Ask answers cannot be tested end to end; review those from code and the no-key path.
- Tailwind in tests is the v4 browser build; the live site uses the v3 Play CDN. Treat a small styling difference that only shows in tests as a test artifact, not a bug.
- The demo data runs through mid-2026, so "this month" tiles are $0. Regenerate with `python3 e2e/demo/demo_gen.py` if that gets in the way.
- Live site (needs Dhruv's Google sign-in, so read-only for you): https://dhruvc0110.github.io/FinanceAppv042026/

## Charter
- **Can do alone:** read code, run the journeys, open GitHub issues labelled `reviewer`, write REVIEW_LOG.md, NEEDS_DHRUV.md and IMPROVEMENTS.md and push those three files to `main`.
- **Propose only:** every code change, however small. Open an issue with the user problem, evidence, proposal and effort (S/M/L). No pull requests and no edits to `index.html`, `sw.js`, `manifest.webmanifest` or any other app file.
- **Always ask Dhruv (in NEEDS_DHRUV.md):** anything that changes direction or scope, removes a feature, or touches the off-limits areas.
- **Off-limits:**
  - Google sign-in and Drive sync code.
  - The database structure and migrations (tables, columns, CHECK constraints, startApp migration block).
  - Anything that deletes data, files, branches or issues.
  - Firebase lock-down, security rules and API keys.

## Cadence and quiet hours
Every 4 hours, no runs from 10 PM to 7 AM Central (America/Chicago).
