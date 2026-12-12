// desenele tehnice noel-marquet.net (SVG) -> PNG pe fundal alb. Rulare: node desene.cjs <a.svg> [b.svg ...] (scrie a.svg.png)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1200, height: 1200 } });
  for (const f of process.argv.slice(2)) {
    const s = fs.readFileSync(f).toString('base64');
    await pg.setContent(`<html><body style="margin:0;background:#fff"><img id=i style="width:1100px;max-height:1100px;padding:40px;background:#fff" src="data:image/svg+xml;base64,${s}"></body></html>`);
    await pg.waitForTimeout(100);
    await pg.locator('#i').screenshot({ path: f + '.png' });
  }
  await b.close();
})();
