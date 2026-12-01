// Job: ask a question about money in plain language.
// No Claude API key in tests, so this checks the screen and the no-key path, not the answer quality.
const { journey } = require('../lib/app.cjs');
journey('03-ask', async ({ page, go, shot, check }) => {
  await go('ask');
  await shot('03-ask-page');
  const input = page.locator('#askInput').first();
  check(await input.isVisible(), 'Ask input box not visible');
  await input.fill('How much did I spend on groceries last month?');
  await page.locator('#askSendBtn').first().click();
  await page.waitForTimeout(2500);
  await shot('03-ask-after-send');
});
