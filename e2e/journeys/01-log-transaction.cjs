// Job: log a transaction by hand (desktop), then check it appears in the list.
const { journey } = require('../lib/app.cjs');
journey('01-log-transaction', async ({ page, go, shot, check }) => {
  await go('transactions');
  await shot('01-transactions-list');
  await page.getByText('+ New Transaction').first().click();
  await page.waitForTimeout(500);
  check(await page.locator('#txFormModal').isVisible(), 'New Transaction form did not open');
  await shot('01-new-transaction-form');
  await page.fill('#txFormAmt', '42.17');
  await page.fill('#txFormDesc', 'Reviewer test coffee');
  await shot('01-form-filled');
  // Accounts are picked with the app's own picker; the reviewer completes the save by hand
  // the first time and should extend this journey (via an approved proposal) once it knows the picker.
});
