// Job: check investments (holdings, gains) and the Buy-Vest-Sell screen.
const { journey } = require('../lib/app.cjs');
journey('05-investments', async ({ go, shot }) => {
  await go('review-equity');
  await shot('05-equity-review');
  await go('transact-equity');
  await shot('05-buy-vest-sell');
});
