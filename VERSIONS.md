# Saved versions and how to roll back

Every version of FinApp that has ever been live is kept in GitHub's history.
On top of that, important releases get a **snapshot** with a readable name,
so you don't have to hunt through the history to find them.

## Saved snapshots

| Snapshot | What it is |
|---|---|
| `snapshot/2026-09-26` | Live version from 26 Sep 2026 (Sensitivity Analysis page added) |
| `snapshot/2026-11-21` | Live version from 21 Nov 2026, 9:48 PM CT ("Pending" checkbox). Last version before the Nov 2026 clean-up. |
| `snapshot/2026-11-22` | Live version from 22 Nov 2026 (clean-up + Reports with date shortcuts, charts and phone layout). Last version before the Ask box. |
| `snapshot/2026-11-22b` | Live version from 22 Nov 2026 with the Ask box. Last version before the scheduled posting time setting and local-time fixes. |
| `snapshot/2026-11-22c` | Live version from 22 Nov 2026 evening (scheduled posting time setting). Last version before Ask understood groups like "discretionary" and before the Ask chat window. |
| `snapshot/2026-11-22d` | Live version from 22 Nov 2026 night (Ask chat window, groups like "discretionary"). Last version before Ask worked as an analyst. |
| `snapshot/2026-11-23` | Live version from 23 Nov 2026 (Ask as an analyst, phase 1). Last version with the separate Reports page. |
| `snapshot/2026-11-23b` | Live version from 23 Nov 2026 (Reports folded into Ask). Last version before Ask could read investments. |
| `snapshot/2026-11-23c` | Live version from 23 Nov 2026 (Ask reads investments, ROI and gains). Last version before Proj to Close was renamed Pending to Close, got a revert button, and Projected to Close was added to the P&L. |
| `snapshot/2026-11-30` | Live version from 30 Nov 2026 (Pending to Close revert, Projected to Close). Last version before Pending was renamed Pending Reconciliation and Pending Posting was added. |
| `snapshot/2026-11-30b` | Live version from 30 Nov 2026 evening (Pending Reconciliation, Pending Posting, Dashboard tiles). Last version before the pending boxes were added to Repeatable templates and Future Transactions. |
| `snapshot/2026-11-30c` | Live version from 30 Nov 2026 evening (pending boxes on Repeatable templates and Future Transactions). Last version before the pill's New transaction opened over every page, amount formulas and live DR/CR balances. |
| `snapshot/2026-11-30d` | Live version from 30 Nov 2026 evening (New transaction over any page, amount formulas, live DR/CR balances). Last version before formulas worked on phones, negative amounts and the shorter Estimated PTD/ITD line. |
| `snapshot/2026-12-01` | Live version from 1 Dec 2026 (formulas on phones, negative amounts, shorter balance line). Last version before equity sales posted realized gains and losses. |
| `snapshot/2026-12-01b` | Live version from 1 Dec 2026 afternoon (realized gains and losses on equity sales, sale fees as an expense). Last version before loan payments split into principal and interest. |
| `snapshot/2026-12-02` | Live version from 1 Dec 2026 evening (loan payments split, Loans setup screen). Last version before future-dated loan payments split on the form, Play on any loan template opened the split form, and the form listed the entries it will post. |
| `snapshot/2026-12-02b` | Live version from 1 Dec 2026 night (loan split shown for future-dated payments). Last version before loans moved from Settings › Loans to the Loans section of Transactions › Repeatable. |
| `snapshot/2026-12-02c` | Live version from 1 Dec 2026 late night (loans on the Repeatable page, daily 365/360 and interest-only interest). Last version before daily interest was limited to the current month. |
| `snapshot/2026-12-02d` | Live version from 1 Dec 2026 late night (daily loan interest limited to the current month). Last version before stock prices came through the Apps Script price relay. |
| `snapshot/2026-12-02e` | Live version from 1 Dec 2026, 11:39 PM (stock prices through the Apps Script price relay). Last version before tickers were sent to the relay in batches of 40. |

Before each new change goes live, a new snapshot of the current live version
is made first and added to this table.

## How to roll back the live app

The live site always serves whatever `index.html` is on the `main` branch, so
rolling back means putting an older `index.html` back on `main`.

**Easiest way (in the browser):**
1. On GitHub, open the repository and switch the branch dropdown to the snapshot
   you want, for example `snapshot/2026-11-21`.
2. Click `index.html`, then the **Download raw file** button.
3. Switch back to `main` and use **Add file → Upload files** to upload that
   `index.html`. Commit. The live site updates in about a minute.

**Or ask Claude:** "Roll FinApp back to snapshot 2026-11-21." Claude will open a
change that restores it for you to approve.

Rolling back the app never touches your data: your finances live in
`finance.sqlite` in your Google Drive, not in GitHub. Newer versions only ever
*add* columns or tables to that file, so older versions keep working with it.

## Important: GitHub is the master copy

Make changes through GitHub (or through Claude), not by re-uploading files from
an old local folder. Uploading an old local `index.html` will silently undo any
change made since that folder was last updated.
