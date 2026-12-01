// Job: reconcile accounts and credit cards.
const { journey } = require('../lib/app.cjs');
journey('07-reconcile', async ({ go, shot }) => {
  await go('account-tracker');
  await shot('07-account-tracker');
  await go('credit-cards');
  await shot('07-credit-cards');
});
