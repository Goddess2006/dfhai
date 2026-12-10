// Căutare pe dedeman.ro: un rând pe cardul de produs (nume, preț, link, poză), fără potriviri după nume.
// Rulare: node tools/dedeman_cautare.js <iesire.json> "termen 1" "termen 2" ...
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [outFile, ...qs] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', locale: 'ro-RO' });
  const out = {};
  for (const q of qs) {
    for (let pg = 1; pg <= 5; pg++) {
      const u = 'https://www.dedeman.ro/ro/catalogsearch/result/v2?q=' + encodeURIComponent(q) + '&per_page=72&order=score&page=' + pg;
      try { await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(5000); } catch (e) { console.log('ERR', q); break; }
      const items = await p.evaluate(() => [...document.querySelectorAll('.product-item')].map(c => {
        const a = c.querySelector('a.product-item-link'), img = c.querySelector('img.product-image-photo');
        const m = (c.innerText || '').match(/(\d[\d.]*,?\d*)\s*lei/);
        return a ? { name: a.innerText.trim(), href: a.href, img: img ? img.src.split('?')[0] : '', price: m ? m[1] + ' lei' : '' } : null;
      }).filter(Boolean));
      let n = 0;
      for (const it of items) if (!out[it.href]) { out[it.href] = { ...it, q }; n++; }
      console.log(q, pg, items.length, n);
      if (items.length < 72 || n === 0) break;
    }
  }
  fs.writeFileSync(outFile, JSON.stringify(Object.values(out), null, 1));
  console.log(Object.keys(out).length, 'produse');
  await b.close();
})();
