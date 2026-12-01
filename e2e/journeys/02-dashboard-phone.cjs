// Job: glance at the dashboard and net worth on the phone.
const { journey } = require('../lib/app.cjs');
journey('02-dashboard-phone', async ({ page, shot, check }) => {
  await shot('02-dashboard-phone');
  check(await page.getByText('Net Worth').first().isVisible(), 'Net Worth tile not visible on phone');
}, { phone: true });
