// Deschide aplicația comună (cu __dump injectat) și scrie produsele în JSON.
const {chromium} = require('playwright');
(async () => {
  const [url, out] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(url); await p.waitForTimeout(4000);
  await p.evaluate(() => setView('seo'));
  await p.waitForFunction(() => __ready(), null, {timeout: 120000});
  await p.waitForTimeout(1000);
  const d = await p.evaluate(() => __dump());
  require('fs').writeFileSync(out, JSON.stringify(d));
  await b.close();
  if (errs.length) { console.error(errs); process.exit(1); }
})();
