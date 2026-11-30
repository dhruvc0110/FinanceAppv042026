// Job: read the statements (P&L, Balance Sheet, Cash Flow).
const { journey } = require('../lib/app.cjs');
journey('06-statements', async ({ page, go, shot }) => {
  await go('financial-statements');
  await shot('06-statements');
  for (const tab of ['Balance Sheet', 'Cash Flow']) {
    const t = page.getByText(tab, { exact: true }).first();
    if (await t.count()) { await t.click(); await page.waitForTimeout(1000); await shot('06-' + tab.toLowerCase().replace(' ', '-')); }
  }
});
