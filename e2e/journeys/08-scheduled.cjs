// Job: manage future / scheduled transactions.
const { journey } = require('../lib/app.cjs');
journey('08-scheduled', async ({ go, shot }) => {
  await go('future-transactions');
  await shot('08-future-transactions');
}, { phone: true });
