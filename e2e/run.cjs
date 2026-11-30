// Runs every journey in e2e/journeys/ one after another. Screenshots go to e2e/out/.
// Setup once:  cd e2e && npm install      Run:  node e2e/run.cjs
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const dir = path.join(__dirname, 'journeys');
let failed = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.cjs')).sort()) {
  try { process.stdout.write(execFileSync(process.execPath, [path.join(dir, f)]).toString()); }
  catch (e) { failed++; process.stdout.write((e.stdout || '').toString() + (e.stderr || '').toString()); }
}
console.log(failed ? `${failed} journey(s) failed. Screenshots in e2e/out/` : 'All journeys passed. Screenshots in e2e/out/');
process.exitCode = failed ? 1 : 0;
