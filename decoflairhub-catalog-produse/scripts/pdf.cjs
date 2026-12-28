// Transformă paginile HTML ale catalogului în PDF A4 (Chromium prin Playwright).
// node scripts/pdf.cjs '[{"html": "...", "pdf": "..."}]'
const { chromium } = require('playwright');
const { pathToFileURL } = require('url');

(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const j of jobs) {
    await page.goto(pathToFileURL(j.html).href, { waitUntil: 'load', timeout: 0 });
    await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    });
    await page.pdf({ path: j.pdf, preferCSSPageSize: true, printBackground: true, tagged: true, outline: true });
    console.log('  pdf', j.pdf.split('/').pop());
  }
  await browser.close();
})();
