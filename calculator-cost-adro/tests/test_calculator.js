// Test de fum pentru calculator: formulele de consum din foaia „formula calcul”
// și absența erorilor JS. Rulare:
//   python3 -I build.py --exemplu && node tests/test_calculator.js exemplu/calculator-exemplu.html
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const file = path.resolve(process.argv[2] || 'exemplu/calculator-exemplu.html');
const near = (a, b, tol) => Math.abs(a - b) <= tol;
let fail = 0;
function check(name, got, want, tol) {
  const ok = near(+got, want, tol);
  if (!ok) fail++;
  console.log(`${ok ? 'OK  ' : 'FAIL'} ${name}: ${got} (Excel ${want})`);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1300, height: 1000 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + file);
  await page.waitForTimeout(500);

  const nir = await page.$eval('.kpi.main .v', e => e.textContent);
  console.log('Cost NIR produs implicit:', nir.trim());

  await page.click('#modeF');
  const setDims = async (ret, dims, method) => {
    await page.selectOption('#fRet', ret);
    for (const [k, v] of Object.entries(dims)) await page.fill('#fd_' + k, String(v));
    if (method) await page.selectOption('#fMethod', method);
    await page.dispatchEvent(method ? '#fMethod' : '#fd_' + Object.keys(dims).pop(), method ? 'change' : 'input');
    return [await page.inputValue('#iMc'), await page.inputValue('#iKr')];
  };
  let [mc, kg] = await setDims('r1', { L: 1250, W: 95, G: 40 });
  check('Rețeta 1 poli mc', mc, 0.0053557, 0.00001); check('Rețeta 1 rășină NMC kg', kg, 1.6406, 0.001);
  [mc, kg] = await setDims('r2', { L: 1250, W: 95, G: 40 }, 'P');
  check('Rețeta 2 poli mc', mc, 0.046675, 0.00001); check('Rețeta 2 rășină P kg', kg, 5.76975, 0.001);
  [mc, kg] = await setDims('na', { L: 1600, W: 800, R: 95, G: 30 });
  check('Arcadă NA poli mc', mc, 0.0720923, 0.00001); check('Arcadă NA rășină kg', kg, 3.6046, 0.001);

  for (const v of ['necesar', 'catalog', 'analiza', 'parametri', 'mijloace-fixe']) {
    await page.evaluate(h => (location.hash = h), v);
    await page.waitForTimeout(150);
  }
  await page.setViewportSize({ width: 400, height: 900 });
  await page.evaluate(() => (location.hash = 'calculator'));
  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  if (sw > 400) { fail++; console.log('FAIL lățime la 400 px:', sw); } else console.log('OK   fără scroll orizontal la 400 px');
  if (errors.length) { fail++; console.log('FAIL erori JS:', errors); } else console.log('OK   fără erori JS');
  await browser.close();
  process.exit(fail ? 1 : 0);
})();
