// Job: see budget vs actual for the month.
const { journey } = require('../lib/app.cjs');
journey('04-budget', async ({ page, go, shot, check }) => {
  await go('budget');
  await shot('04-budget-plan');
  const toggle = page.getByText('Actual vs Budget').first();
  check(await toggle.count() > 0, '"Actual vs Budget" view toggle not found');
  if (await toggle.count()) { await toggle.click(); await page.waitForTimeout(800); }
  await shot('04-budget-actual');
});
