(() => {
'use strict';
const D = window.DF_DATA;
const P = D.products;
const X = D.extras;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const NS = 'http://www.w3.org/2000/svg';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const r2 = v => Math.round(v * 100) / 100;
const cm = v => Math.round(v * 100);
const fmt = (v, d = 2) => v.toLocaleString('ro-RO', { minimumFractionDigits: d, maximumFractionDigits: d });
const lei = v => v.toLocaleString('ro-RO', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const LAYOUTS = {
  serie: { name: 'Serie egală', short: 'chenare egale', counts: [1, 2, 3, 4, 5, 6] },
  central: { name: 'Central lat + laterale', short: 'chenar central lat cu laterale', counts: [3, 5] },
  registru: { name: 'Sus + jos, cu brâu', short: 'boiserie: chenare sus și jos, brâu la mijloc', counts: [1, 2, 3, 4, 5, 6] },
  lambriu: { name: 'Lambriu jos cu brâu', short: 'lambriu cu casete jos și brâu', counts: [1, 2, 3, 4, 5, 6] },
  mobilier: { name: 'Chenar pe mobilier', short: 'chenar centrat pe mobilier', counts: [1, 3, 5] },
};
const ROOMS = {
  living: { fw: 2.2, furn: 'sofa', furnName: 'canapeaua', on: 'canapea' },
  dormitor: { fw: 1.8, furn: 'bed', furnName: 'patul', on: 'pat' },
  hol: { fw: 1.0, furn: 'bench', furnName: 'banca sau consola', on: 'bancă' },
  dining: { fw: 1.6, furn: 'sideboard', furnName: 'comoda', on: 'comodă' },
  birou: { fw: 1.4, furn: 'desk', furnName: 'biroul', on: 'birou' },
  comercial: { fw: 1.2, furn: 'console', furnName: 'consola', on: 'consolă' },
};
const WALLS = [
  ['ivoriu', 'Ivoriu', '#ece5d8'], ['greige', 'Greige', '#d6ccbe'], ['nisipiu', 'Nisipiu', '#cbbca5'],
  ['argila', 'Argilă pală', '#d2b5a2'], ['salvie', 'Verde salvie', '#a8b199'], ['albastru', 'Albastru gri', '#8d9ba7'],
  ['oliv', 'Verde oliv', '#5d6a4d'], ['bleumarin', 'Bleumarin', '#2f3f55'], ['bordo', 'Bordo', '#6a2f35'], ['alb', 'Alb cald', '#f3f0ea'],
];
const DARK = new Set(['oliv', 'bleumarin', 'bordo', 'albastru']);

const S = {
  w: 4, h: 2.7, room: 'living', style: 'premium', fw: 2.2,
  layout: 'registru', n: 3, double: false, corners: false, wallpaper: false,
  frame: 'WL1', inner: 'SP1', rail: 'WL5', wall: 'ivoriu', pcolor: 'same',
  custom: {}, inset: 0.07, plinth: 0.10, cornice: 0.08, reserve: 10,
  auto: true, dims: true, furniture: true, tab: 'schita',
};

/* ---------- culori ---------- */
function hex2rgb(h) { h = h.slice(1); if (h.length === 3) h = h.replace(/./g, c => c + c); const n = parseInt(h, 16); return [n >> 16, (n >> 8) & 255, n & 255]; }
function rgb2hex(c) { return '#' + c.map(v => clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join(''); }
function mix(a, b, t) { const A = hex2rgb(a), B = hex2rgb(b); return rgb2hex(A.map((v, i) => v + (B[i] - v) * t)); }
const wallHex = () => WALLS.find(w => w[0] === S.wall)[2];
function profileHex() {
  const w = wallHex();
  if (S.pcolor === 'white') return '#f7f5f0';
  if (S.pcolor === 'contrast') return DARK.has(S.wall) ? mix(w, '#000', .28) : mix(w, '#3a3027', .3);
  return mix(w, '#fff', .07);
}

/* ---------- distanțe ---------- */
function spacing() {
  const { w, h } = S;
  const base = r2(clamp(0.035 * w, 0.08, 0.16));
  const auto = {
    ms: base,
    gap: S.layout === 'lambriu' ? r2(clamp(base * .8, .06, .12)) : base,
    mt: r2(clamp(0.065 * h, 0.14, 0.26)),
    mb: r2(clamp(0.05 * h, 0.10, 0.18)),
    railh: r2(clamp(h * 0.335, 0.85, 1.05)),
  };
  const out = {};
  for (const k in auto) out[k] = S.custom[k] != null ? S.custom[k] / 100 : auto[k];
  out.auto = auto;
  return out;
}

/* ---------- geometrie (metri, y de la podea în sus) ---------- */
function compose(st = S) {
  const sp = spacing();
  const { w, h, n } = st;
  const floor = st.plinth, ceil = h - st.cornice;
  const y0 = floor + sp.mb, y1 = ceil - sp.mt;
  const frames = [];
  let rail = null, furniture = null, ok = true;
  const row = (count, ya, yb, kind, units) => {
    units = units || Array(count).fill(1);
    const sum = units.reduce((a, b) => a + b, 0);
    const u = (w - 2 * sp.ms - (count - 1) * sp.gap) / sum;
    let x = sp.ms;
    units.forEach((k, i) => { frames.push({ x, y: ya, w: u * k, h: yb - ya, kind, i }); x += u * k + sp.gap; });
    return u;
  };
  const railFace = P[st.rail].face / 1000;
  if (st.layout === 'serie') row(n, y0, y1, 'main');
  else if (st.layout === 'central') row(n, y0, y1, 'main', n === 5 ? [1, 1, 2.1, 1, 1] : [1, 2, 1]);
  else if (st.layout === 'registru' || st.layout === 'lambriu') {
    rail = { y: sp.railh - railFace / 2, h: railFace };
    row(n, y0, rail.y - sp.mb, 'lower');
    if (st.layout === 'registru') row(n, rail.y + rail.h + sp.mb, y1, 'upper');
  } else if (st.layout === 'mobilier') {
    const fw = st.fw > 0 ? st.fw : w * .5;
    const cw = Math.min(fw + 0.2, w - 2 * sp.ms);
    const top = furnTop(st.room) + 0.22;
    const cx = (w - cw) / 2;
    frames.push({ x: cx, y: Math.min(top, y1 - 0.3), w: cw, h: y1 - Math.min(top, y1 - 0.3), kind: 'center' });
    const side = (n - 1) / 2;
    if (side > 0) {
      const sw = (cx - sp.ms - side * sp.gap) / side;
      for (let i = 0; i < side; i++) {
        frames.push({ x: sp.ms + i * (sw + sp.gap), y: y0, w: sw, h: y1 - y0, kind: 'side' });
        frames.push({ x: cx + cw + sp.gap + i * (sw + sp.gap), y: y0, w: sw, h: y1 - y0, kind: 'side' });
      }
    }
  }
  if (frames.some(f => f.w < 0.22 || f.h < 0.2)) ok = false;
  const inner = [];
  if (st.double) frames.forEach(f => {
    const iw = f.w - 2 * st.inset, ih = f.h - 2 * st.inset;
    if (iw > 0.15 && ih > 0.15) inner.push({ x: f.x + st.inset, y: f.y + st.inset, w: iw, h: ih });
  });
  const R = ROOMS[st.room];
  if (st.fw > 0) furniture = { type: R.furn, w: Math.min(st.fw, w - 0.1), x: (w - Math.min(st.fw, w - 0.1)) / 2 };
  return { frames, inner, rail, furniture, sp, ok, y0, y1, floor, ceil };
}
function furnTop(room) { return { living: .86, dormitor: 1.15, hol: .82, dining: .86, birou: .76, comercial: .9 }[room]; }

/* ---------- recomandare ---------- */
function bestProfiles(style, w, h) {
  const big = h > 3.0 || w > 5.2, small = w < 1.6;
  const frame = {
    modern: small ? 'WL7' : big ? 'WD4' : 'WD5',
    premium: small ? 'WD5' : big ? 'W1' : 'WL1',
    clasic: small ? 'SP2' : big ? 'W1' : 'SP3',
  }[style];
  const inner = { modern: 'WL7', premium: 'SP1', clasic: 'SP2' }[style];
  const rail = { modern: big ? 'WD2' : 'WD1', premium: 'WL5', clasic: 'Z13' }[style];
  return { frame, inner, rail, corners: style === 'clasic' && !!P[frame].corner };
}
function option(layout, n, double, title, text, why) { return { layout, n, double, title, text, why }; }
function recommend() {
  const { w, h, room } = S;
  const list = [];
  const low = h < 2.5, tall = h > 3.0;
  const seriesN = clamp(Math.round(w / 0.85), 2, 6);
  if (room === 'hol') {
    list.push(option('serie', seriesN, tall, `${seriesN} chenare verticale egale`,
      `O serie de ${seriesN} chenare identice${tall ? ', dublate cu o baghetă subțire' : ''}, la distanțe egale.`,
      'Pe hol, repetiția creează ritm și înalță vizual spațiul. Profilele cu relief discret nu îngustează holul.'));
  } else if (w < 1.4) {
    list.push(option('serie', 1, w >= 1 && h >= 2.6, 'Un singur chenar simplu',
      'Un chenar centrat, cu margini generoase față de colțuri.',
      'Pe un perete mic, un singur chenar aduce eleganță fără aglomerare. Alege o baghetă subțire.'));
  } else if (w < 2.6) {
    if (h <= 2.85) list.push(option('serie', 2, true, '2 chenare lungi, dublate cu un chenar subțire',
      'Două chenare verticale pe toată înălțimea, fiecare dublat în interior de o baghetă fină.',
      `La ${fmt(w)} m lățime și ${fmt(h)} m înălțime, două chenare lungi păstrează verticala, iar dublarea adaugă profunzime fără să încarce peretele.`));
    else list.push(option('registru', 2, false, '2 chenare sus, 2 jos și brâu',
      'Două chenare înalte deasupra brâului și două casete joase dedesubt.',
      'Un perete îngust dar înalt are nevoie de un registru orizontal ca să nu pară un coridor vertical.'));
  } else if (w < 3.4) {
    if (low) list.push(option('serie', 3, false, '3 chenare verticale',
      'Trei chenare egale pe toată înălțimea.', 'Sub un tavan jos, liniile verticale cresc senzația de înălțime. Evită brâul la mijloc.'));
    else if ((room === 'living' || room === 'dormitor' || room === 'dining') && S.fw > 0 && S.fw < w - 0.9)
      list.push(option('mobilier', 3, room === 'dormitor', `Chenar lat pe ${ROOMS[room].on}, cu două laterale`,
        `Un chenar centrat pe ${ROOMS[room].on}, cu ${fmt(S.fw + .2)} m lățime, și două chenare înalte pe laterale.`,
        `Compoziția se raportează la ${ROOMS[room].furnName}, nu la toată lungimea peretelui: simetrie și punct focal.`));
    else list.push(option('central', 3, false, 'Un chenar central lat și două laterale',
      'Chenarul din mijloc are dublul lățimii celor laterale.', 'Pe un perete lat de living, compoziția creează simetrie și un punct focal, fără să încarce încăperea.'));
  } else if (w <= 4.8) {
    if (low) list.push(option('serie', 4, false, '4 chenare verticale',
      'Patru chenare egale pe toată înălțimea.', 'Sub un tavan sub 2,5 m, brâul ar tăia peretele. Verticalele îl înalță.'));
    else if (room === 'dormitor' && S.fw > 0) list.push(option('mobilier', 3, true, 'Chenar dublat pe pat, cu laterale',
      'Un chenar lat deasupra tăbliei, dublat în interior, și câte un chenar înalt pe fiecare parte, deasupra noptierelor.',
      'În dormitor, liniile chenarelor se corelează cu lățimea patului și poziția noptierelor.'));
    else list.push(option('registru', 3, tall, '3 chenare sus, 3 jos și un brâu la mijloc',
      `Trei chenare înalte deasupra brâului, trei casete joase dedesubt${tall ? ', dublate cu o baghetă subțire' : ''}.`,
      `La ${fmt(w)} m lățime și ${fmt(h)} m înălțime, brâul așezat la o treime din înălțime împarte peretele în proporții clasice de boiserie.`));
  } else {
    const n = clamp(Math.round(w / 1.35), 4, 6);
    if (low) list.push(option('serie', clamp(Math.round(w / 1.0), 4, 6), false, 'Serie de chenare verticale',
      'Chenare egale pe toată înălțimea.', 'Pe un perete lung, cu tavan jos, verticalele dau ritm fără să coboare tavanul.'));
    else list.push(option('registru', n, tall, `${n} chenare sus, ${n} jos și brâu`,
      `Registru dublu pe toată lungimea, cu ${n} chenare pe rând.`,
      'Pe un perete amplu, un profil prea subțire devine aproape invizibil: compoziția în registre și un profil cu prezență mai puternică țin peretele.'));
  }
  // alternative
  const cands = [
    option('registru', clamp(Math.round(w / 1.35), 1, 6), false, 'Boiserie: sus + jos cu brâu', 'Chenare deasupra și dedesubtul brâului.', ''),
    option('central', w > 4.4 ? 5 : 3, false, 'Central lat + laterale', 'Simetrie cu punct focal în centru.', ''),
    option('mobilier', w > 4.4 ? 5 : 3, false, 'Chenar pe mobilier', `Chenarul principal urmează ${ROOMS[room].furnName}.`, ''),
    option('serie', clamp(Math.round(w / 0.9), 1, 6), false, 'Serie verticală', 'Ritm egal, accent pe înălțime.', ''),
    option('lambriu', clamp(Math.round(w / 0.8), 1, 6), false, 'Lambriu jos cu brâu', 'Casete joase, deasupra vopsea sau tapet.', ''),
    option('serie', 2, true, '2 chenare lungi dublate', 'Două chenare verticale, fiecare dublat.', ''),
  ];
  for (const c of cands) {
    if (list.length >= 3) break;
    if (list.some(o => o.layout === c.layout)) continue;
    if (c.layout === 'mobilier' && !(S.fw > 0 && S.fw < w - 0.9)) continue;
    if (c.layout === 'registru' && low) continue;
    if (!compose({ ...S, layout: c.layout, n: c.n, double: c.double }).ok) continue;
    list.push(c);
  }
  return list;
}
function applyOption(o) {
  Object.assign(S, { layout: o.layout, n: o.n, double: o.double }, bestProfiles(S.style, S.w, S.h));
  if (!compose().ok) { // reduce numărul până încape
    const counts = LAYOUTS[S.layout].counts.filter(c => c < S.n).reverse();
    for (const c of counts) { S.n = c; if (compose().ok) break; }
  }
}

/* ---------- necesar ---------- */
function pack(pieces, bar, kerf) {
  const bins = [];
  [...pieces].sort((a, b) => b - a).forEach(p => {
    const need = p + kerf;
    const bin = bins.find(b => b.left >= need);
    if (bin) { bin.left -= need; bin.items.push(p); } else bins.push({ left: bar - need, items: [p] });
  });
  return bins;
}
function bom(g) {
  const pieces = {};
  const add = (code, len) => {
    const bar = P[code].bar;
    const k = Math.ceil(len / (bar - 0.005));
    (pieces[code] = pieces[code] || []);
    for (let i = 0; i < k; i++) pieces[code].push(len / k);
  };
  const corner = S.corners && P[S.frame].corner ? X[P[S.frame].corner] : null;
  const leg = corner ? corner.leg : 0;
  g.frames.forEach(f => { [f.w, f.w, f.h, f.h].forEach(l => add(S.frame, l - 2 * leg)); });
  g.inner.forEach(f => { [f.w, f.w, f.h, f.h].forEach(l => add(S.inner, l)); });
  if (g.rail) add(S.rail, S.w);
  const lines = [];
  let glue = 0, plus = 0, total = 0;
  const role = { [S.frame]: 'chenare', [S.inner]: 'chenar interior', [S.rail]: 'brâu' };
  for (const code in pieces) {
    const p = P[code];
    const lm = pieces[code].reduce((a, b) => a + b, 0);
    const bins = pack(pieces[code], p.bar, 0.003);
    const reserve = Math.ceil(bins.length * S.reserve / 100);
    const qty = bins.length + reserve;
    const value = qty * p.price;
    total += value;
    glue += lm * p.glue;
    if (p.jointGlue.includes('PLUS')) plus += lm * p.joint; else glue += lm * p.joint;
    lines.push({ p, role: role[code], lm, cuts: pieces[code].length, bars: bins.length, reserve, qty, value, waste: bins.reduce((a, b) => a + b.left, 0) });
  }
  if (corner) {
    const v = g.frames.length * corner.price;
    total += v;
    lines.push({ p: corner, role: 'colțare', extra: `${g.frames.length} × 4 colțuri`, qty: g.frames.length, unit: 'set', value: v });
  }
  const glueQ = Math.max(1, Math.ceil(glue));
  total += glueQ * X.Adefix.price;
  lines.push({ p: X.Adefix, role: 'lipire și îmbinare', extra: `aprox. ${fmt(glue, 1)} cartușe`, qty: glueQ, unit: 'buc', value: glueQ * X.Adefix.price });
  if (plus > 0) {
    const q = Math.ceil(plus);
    total += q * X['Adefix+'].price;
    lines.push({ p: X['Adefix+'], role: 'îmbinare brâu', extra: `aprox. ${fmt(plus, 2)} cartușe`, qty: q, unit: 'buc', value: q * X['Adefix+'].price });
  }
  return { lines, total };
}

/* ---------- desen ---------- */
function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
let lastShape = '';
function draw() {
  const svg = $('#scene');
  const g = compose();
  [...svg.children].forEach(c => { if (!['title', 'desc'].includes(c.tagName)) c.remove(); });
  const VW = 1000, VH = 640, top = 44, bottom = 64, left = 64, right = 28;
  const s = Math.min((VW - left - right) / S.w, (VH - top - bottom) / S.h);
  const WW = S.w * s, WH = S.h * s;
  const ox = left + (VW - left - right - WW) / 2, floorY = VH - bottom;
  const X0 = x => ox + x * s, Y0 = y => floorY - y * s;
  const wall = wallHex(), pc = profileHex();
  const defs = el('defs', {}, svg);
  const lg = el('linearGradient', { id: 'wallg', x1: 0, y1: 0, x2: 1, y2: .4 }, defs);
  el('stop', { offset: 0, 'stop-color': mix(wall, '#fff8ec', .16) }, lg);
  el('stop', { offset: .55, 'stop-color': wall }, lg);
  el('stop', { offset: 1, 'stop-color': mix(wall, '#2a2118', .13) }, lg);
  const fg = el('linearGradient', { id: 'floorg', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  el('stop', { offset: 0, 'stop-color': '#b99470' }, fg); el('stop', { offset: 1, 'stop-color': '#9c7754' }, fg);
  const f = el('filter', { id: 'relief', x: '-5%', y: '-5%', width: '110%', height: '110%' }, defs);
  el('feDropShadow', { dx: 1.2, dy: 1.8, stdDeviation: 1.4, 'flood-color': '#1d150e', 'flood-opacity': DARK.has(S.wall) ? .45 : .28 }, f);
  const sh = el('filter', { id: 'soft', x: '-20%', y: '-20%', width: '140%', height: '140%' }, defs);
  el('feGaussianBlur', { stdDeviation: 6 }, sh);
  const pat = el('pattern', { id: 'wp', width: 26, height: 34, patternUnits: 'userSpaceOnUse' }, defs);
  el('rect', { width: 26, height: 34, fill: mix(wall, '#fff', .12) }, pat);
  el('path', { d: 'M13 2 C20 9 20 14 13 17 C6 14 6 9 13 2 Z M0 19 C7 26 7 31 0 34 M26 19 C19 26 19 31 26 34', fill: 'none', stroke: mix(wall, '#6b5638', .35), 'stroke-width': 1.1, opacity: .8 }, pat);

  // cameră: pereți laterali, tavan, podea
  el('rect', { x: 0, y: 0, width: VW, height: VH, fill: mix(wall, '#3b3026', .22) }, svg);
  el('rect', { x: 0, y: 0, width: VW, height: Y0(S.h), fill: mix(wall, '#fff', .35) }, svg);
  el('path', { d: `M0 ${floorY} H${VW} V${VH} H0 Z`, fill: 'url(#floorg)' }, svg);
  for (let i = -12; i <= 12; i++) {
    const xb = VW / 2 + i * 95;
    el('line', { x1: VW / 2 + i * 60, y1: floorY, x2: xb, y2: VH, stroke: '#7d5d40', 'stroke-opacity': .22, 'stroke-width': 1 }, svg);
  }
  el('rect', { x: X0(0), y: Y0(S.h), width: WW, height: WH, fill: 'url(#wallg)' }, svg);
  // lumină de la fereastră
  el('path', { d: `M${X0(0)} ${Y0(S.h * .92)} L${X0(S.w * .42)} ${Y0(S.h * .98)} L${X0(S.w * .7)} ${floorY} L${X0(S.w * .18)} ${floorY} Z`, fill: '#fff6e4', opacity: DARK.has(S.wall) ? .07 : .16, filter: 'url(#soft)' }, svg);

  // tapet
  if (S.wallpaper) {
    if (S.layout === 'lambriu' && g.rail) el('rect', { x: X0(0), y: Y0(g.ceil), width: WW, height: (g.ceil - g.rail.y - g.rail.h) * s, fill: 'url(#wp)', opacity: .9 }, svg);
    else (g.inner.length ? g.inner : g.frames).forEach(r => {
      const t = (g.inner.length ? P[S.inner] : P[S.frame]).face / 1000;
      el('rect', { x: X0(r.x + t), y: Y0(r.y + r.h - t), width: (r.w - 2 * t) * s, height: (r.h - 2 * t) * s, fill: 'url(#wp)', opacity: .9 }, svg);
    });
  }

  // cornișă și plintă
  if (S.cornice > 0) {
    const cy = Y0(S.h), ch = S.cornice * s;
    el('rect', { x: X0(0), y: cy, width: WW, height: ch, fill: mix(pc, '#fff', .2), filter: 'url(#relief)' }, svg);
    [0.35, 0.62, 0.82].forEach((k, i) => el('line', { x1: X0(0), x2: X0(S.w), y1: cy + ch * k, y2: cy + ch * k, stroke: i === 1 ? '#fff' : '#000', 'stroke-opacity': i === 1 ? .5 : .12, 'stroke-width': 1 }, svg));
  }
  if (S.plinth > 0) {
    el('rect', { x: X0(0), y: Y0(S.plinth), width: WW, height: S.plinth * s, fill: mix(pc, '#fff', .15), filter: 'url(#relief)' }, svg);
    el('line', { x1: X0(0), x2: X0(S.w), y1: Y0(S.plinth) + 2, y2: Y0(S.plinth) + 2, stroke: '#fff', 'stroke-opacity': .6 }, svg);
  }

  const shape = `${S.layout}-${S.n}-${S.double}`;
  const grp = el('g', { class: shape !== lastShape ? 'frames' : '' }, svg);
  lastShape = shape;
  const profile = (r, code, parent) => {
    const t = Math.max(P[code].face / 1000 * s, 2.2);
    const x = X0(r.x), y = Y0(r.y + r.h), w = r.w * s, h = r.h * s;
    const gg = el('g', { filter: 'url(#relief)' }, parent);
    el('rect', { x: x + t / 2, y: y + t / 2, width: w - t, height: h - t, fill: 'none', stroke: pc, 'stroke-width': t, 'stroke-linejoin': 'miter' }, gg);
    if (t > 4) {
      el('rect', { x: x + t * .22, y: y + t * .22, width: w - t * .44, height: h - t * .44, fill: 'none', stroke: '#fff', 'stroke-opacity': .55, 'stroke-width': Math.max(t * .14, .8) }, gg);
      el('rect', { x: x + t * .68, y: y + t * .68, width: w - t * 1.36, height: h - t * 1.36, fill: 'none', stroke: '#000', 'stroke-opacity': .13, 'stroke-width': Math.max(t * .12, .7) }, gg);
    }
    el('rect', { x, y, width: w, height: h, fill: 'none', stroke: '#000', 'stroke-opacity': .1, 'stroke-width': .7 }, gg);
    [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([cx, cy, dx, dy]) =>
      el('line', { x1: cx, y1: cy, x2: cx + dx * t, y2: cy + dy * t, stroke: '#000', 'stroke-opacity': .16, 'stroke-width': .7 }, gg));
    return { x, y, w, h, t };
  };
  g.frames.forEach(r => {
    const b = profile(r, S.frame, grp);
    if (S.corners && P[S.frame].corner) {
      const L = X[P[S.frame].corner].leg * s;
      [[b.x, b.y, 1, 1], [b.x + b.w, b.y, -1, 1], [b.x, b.y + b.h, 1, -1], [b.x + b.w, b.y + b.h, -1, -1]].forEach(([cx, cy, dx, dy]) => {
        const d = `M${cx} ${cy} h${dx * L} q${-dx * L * .25} ${dy * L * .35} ${-dx * L * .55} ${dy * L * .45} q${-dx * L * .35} ${dy * .1 * L} ${-dx * L * .45} ${dy * L * .55} Z`;
        el('path', { d, fill: mix(pc, '#fff', .1), stroke: '#000', 'stroke-opacity': .15, filter: 'url(#relief)' }, grp);
        el('circle', { cx: cx + dx * L * .38, cy: cy + dy * L * .38, r: L * .12, fill: 'none', stroke: '#000', 'stroke-opacity': .18 }, grp);
      });
    }
  });
  g.inner.forEach(r => profile(r, S.inner, grp));
  if (g.rail) {
    const t = Math.max(g.rail.h * s, 3);
    const y = Y0(g.rail.y + g.rail.h);
    const rg = el('g', { filter: 'url(#relief)' }, grp);
    el('rect', { x: X0(0), y, width: WW, height: t, fill: mix(pc, '#fff', .05) }, rg);
    el('line', { x1: X0(0), x2: X0(S.w), y1: y + t * .25, y2: y + t * .25, stroke: '#fff', 'stroke-opacity': .6, 'stroke-width': Math.max(t * .12, .8) }, rg);
    el('line', { x1: X0(0), x2: X0(S.w), y1: y + t * .7, y2: y + t * .7, stroke: '#000', 'stroke-opacity': .14, 'stroke-width': Math.max(t * .1, .7) }, rg);
  }

  if (S.furniture && g.furniture) drawFurniture(svg, g.furniture, X0, Y0, s);

  if (S.dims) {
    const ink = DARK.has(S.wall) ? '#f6f1e8' : '#23374b';
    const dg = el('g', { class: 'dims', 'font-family': 'system-ui, sans-serif', 'font-size': 13, fill: ink }, svg);
    const arrow = (x1, y1, x2, y2, label, vertical) => {
      el('line', { x1, y1, x2, y2, stroke: ink, 'stroke-width': 1 }, dg);
      [[x1, y1], [x2, y2]].forEach(([x, y]) => el('line', vertical
        ? { x1: x - 5, x2: x + 5, y1: y, y2: y, stroke: ink }
        : { x1: x, x2: x, y1: y - 5, y2: y + 5, stroke: ink }, dg));
      const tx = vertical ? x1 - 8 : (x1 + x2) / 2, ty = vertical ? (y1 + y2) / 2 : y1 - 8;
      const t = el('text', { x: tx, y: ty, 'text-anchor': vertical ? 'end' : 'middle', 'dominant-baseline': vertical ? 'middle' : 'auto', 'font-weight': 600 }, dg);
      t.textContent = label;
      if (vertical) t.setAttribute('transform', `rotate(-90 ${tx} ${ty})`), t.setAttribute('text-anchor', 'middle');
    };
    arrow(X0(0), Y0(S.h) - 16, X0(S.w), Y0(S.h) - 16, `${fmt(S.w)} m`);
    arrow(X0(0) - 18, Y0(S.h), X0(0) - 18, floorY, `${fmt(S.h)} m`, true);
    const seen = new Set();
    g.frames.forEach(r => {
      const label = `${cm(r.w)} × ${cm(r.h)}`;
      const tw = label.length * 6.6;
      if (r.w * s < tw + 8 || r.h * s < 26) return;
      const key = `${label}-${r.kind}`;
      const t = el('text', { x: X0(r.x + r.w / 2), y: Y0(r.y + r.h / 2), 'text-anchor': 'middle', 'dominant-baseline': 'middle', 'font-size': 12, 'fill-opacity': seen.has(key) ? .55 : .85 }, dg);
      t.textContent = label;
      seen.add(key);
    });
    if (g.rail) {
      const t = el('text', { x: X0(S.w) + 6, y: Y0(g.rail.y + g.rail.h / 2), 'font-size': 11, 'dominant-baseline': 'middle' }, dg);
      t.textContent = `${cm(g.rail.y + g.rail.h / 2)}`;
    }
  }
  const total = g.frames.length + g.inner.length;
  $('#scene-desc').textContent = `Perete de ${fmt(S.w)} pe ${fmt(S.h)} m, ${LAYOUTS[S.layout].short}, ${g.frames.length} chenare${g.inner.length ? ` și ${g.inner.length} chenare interioare` : ''}${g.rail ? ', brâu' : ''}. Total ${total} contururi.`;
  return g;
}
function drawFurniture(svg, f, X0, Y0, s) {
  const g = el('g', { class: 'furniture' }, svg);
  const fab = '#d9cfc1', fabD = '#c4b8a7', wood = '#a07a55', woodD = '#7f5d3f';
  const x = X0(f.x), w = f.w * s, fy = Y0(0);
  el('ellipse', { cx: x + w / 2, cy: fy + 4, rx: w * .55, ry: 9, fill: '#000', opacity: .18, filter: 'url(#soft)' }, g);
  const R = (xx, y, ww, hh, fill, rx = 0) => el('rect', { x: xx, y: Y0(y + hh), width: ww, height: hh * s, fill, rx: rx * s, ry: rx * s }, g);
  if (f.type === 'sofa') {
    R(x, .08, w, .38, fabD, .05); R(x + .02 * s, .38, w - .04 * s, .48, fab, .08);
    R(x - .02 * s, .1, .2 * s, .5, fabD, .07); R(x + w - .18 * s, .1, .2 * s, .5, fabD, .07);
    const seats = Math.max(2, Math.round(f.w / .8));
    for (let i = 0; i < seats; i++) R(x + .2 * s + i * (w - .4 * s) / seats + 2, .3, (w - .4 * s) / seats - 4, .18, mix(fab, '#fff', .15), .04);
    R(x + w * .12, .45, .38 * s, .32, '#b9714e', .06);
    [x + .06 * s, x + w - .1 * s].forEach(lx => R(lx, 0, .04 * s, .08, woodD));
  } else if (f.type === 'bed') {
    R(x, .3, w, .85, mix(fab, '#fff', .1), .06);
    R(x - .05 * s, 0, w + .1 * s, .5, '#efe9df', .04);
    R(x + .1 * s, .45, w * .38, .2, '#fbf8f3', .05); R(x + w * .52, .45, w * .38, .2, '#fbf8f3', .05);
    [x - .6 * s, x + w + .12 * s].forEach(nx => {
      R(nx, 0, .48 * s, .55, wood, .02); R(nx + .16 * s, .55, .16 * s, .28, '#e9dcc4', .06);
      el('ellipse', { cx: nx + .24 * s, cy: Y0(.88), rx: .14 * s, ry: .05 * s, fill: '#f4ead6' }, g);
    });
  } else if (f.type === 'sideboard' || f.type === 'console' || f.type === 'bench' || f.type === 'desk') {
    const hh = { sideboard: .78, console: .82, bench: .45, desk: .74 }[f.type];
    if (f.type === 'sideboard') { R(x, .12, w, hh - .12, wood, .02); for (let i = 1; i < 3; i++) el('line', { x1: x + w * i / 3, x2: x + w * i / 3, y1: Y0(hh - .03), y2: Y0(.14), stroke: woodD, 'stroke-opacity': .6 }, g); }
    else R(x, hh - .05, w, .05, wood, .01);
    [x + .03 * s, x + w - .07 * s].forEach(lx => R(lx, 0, .04 * s, f.type === 'sideboard' ? .12 : hh - .05, woodD));
    if (f.type !== 'bench') { R(x + w * .2, hh, .16 * s, .3, '#e8dcc6', .07); el('path', { d: `M${x + w * .28} ${Y0(hh + .3)} q${-.15 * s} ${-.3 * s} ${-.05 * s} ${-.45 * s} M${x + w * .28} ${Y0(hh + .3)} q${.12 * s} ${-.25 * s} ${.1 * s} ${-.4 * s}`, stroke: '#6f7d5a', fill: 'none', 'stroke-width': 2 }, g); }
  }
}

/* ---------- interfață ---------- */
function layoutIcon(key) {
  const st = { ...S, w: 3.6, h: 2.6, layout: key, n: key === 'central' || key === 'mobilier' ? 3 : 3, double: false, fw: 1.6, custom: {} };
  const g = compose(st);
  const sx = 86 / st.w, sy = 52 / st.h;
  let out = `<svg viewBox="0 0 86 52" aria-hidden="true"><rect width="86" height="52" fill="#efe8de"/>`;
  g.frames.forEach(r => { out += `<rect x="${(r.x * sx).toFixed(1)}" y="${(52 - (r.y + r.h) * sy).toFixed(1)}" width="${(r.w * sx).toFixed(1)}" height="${(r.h * sy).toFixed(1)}" fill="none" stroke="#23374b" stroke-width="1.4"/>`; });
  if (g.rail) out += `<rect x="0" y="${(52 - (g.rail.y + g.rail.h) * sy - 1).toFixed(1)}" width="86" height="2" fill="#23374b"/>`;
  if (key === 'mobilier') out += `<rect x="${(1 * sx).toFixed(1)}" y="${(52 - .8 * sy).toFixed(1)}" width="${(1.6 * sx).toFixed(1)}" height="${(.7 * sy).toFixed(1)}" rx="2" fill="#c4b8a7"/>`;
  return out + '</svg>';
}
function buildStatic() {
  $('.layouts').innerHTML = Object.entries(LAYOUTS).map(([k, l]) =>
    `<button type="button" role="radio" data-value="${k}">${layoutIcon(k)}<span>${l.name}</span></button>`).join('');
  $('.swatches').innerHTML = WALLS.map(([k, name, hex]) =>
    `<button type="button" role="radio" data-value="${k}" style="background:${hex}" aria-label="${name}" title="${name}"></button>`).join('');
  const frames = Object.values(P).filter(p => p.roles.includes('rama'));
  $('.profiles').innerHTML = frames.map(p =>
    `<button type="button" role="radio" data-value="${p.code}"><img src="${p.img}" alt="" width="96" height="96" loading="lazy"><b>${p.code}</b><span>${p.face} mm · ${lei(p.price)} lei</span><span class="rec" data-rec></span></button>`).join('');
  $('#inner').innerHTML = Object.values(P).filter(p => p.roles.includes('interior')).map(p => `<option value="${p.code}">${p.code} · ${p.face} mm · ${lei(p.price)} lei</option>`).join('');
  $('#rail').innerHTML = Object.values(P).filter(p => p.roles.includes('brau')).map(p => `<option value="${p.code}">${p.code} · ${p.face} mm · ${lei(p.price)} lei</option>`).join('');
  $('#source').textContent = `${D.source}. Barele au 2 m. Adezivul se estimează din consumul indicat de producător. Verifică secțiunea pe fișa profilului înainte de comandă.`;
}
function syncRadios() {
  const val = { room: S.room, style: S.style, layout: S.layout, n: String(S.n), frame: S.frame, wall: S.wall, pcolor: S.pcolor };
  $$('[data-group]').forEach(gr => {
    const v = val[gr.dataset.group];
    $$('[role="radio"]', gr).forEach(b => {
      const on = b.dataset.value === v;
      b.setAttribute('aria-checked', on); b.tabIndex = on ? 0 : -1;
    });
  });
}
function renderCounts() {
  const allowed = LAYOUTS[S.layout].counts;
  $('[data-group="n"]').innerHTML = [1, 2, 3, 4, 5, 6].map(c => {
    const fits = allowed.includes(c) && compose({ ...S, n: c }).ok;
    return `<button type="button" role="radio" data-value="${c}"${fits ? '' : ' disabled'}>${c}</button>`;
  }).join('');
  const help = { central: 'Numai impar: chenarul central rămâne pe axă.', mobilier: 'Chenarul central plus perechi de laterale.', registru: 'Același număr sus și jos.', lambriu: 'Casete sub brâu.', serie: '' }[S.layout];
  $('#count-help').textContent = help + (help ? ' ' : '') + 'Opțiunile estompate dau chenare prea înguste pentru perete.';
}
function renderReco() {
  const list = recommend();
  const p = list[0];
  const prof = bestProfiles(S.style, S.w, S.h);
  const applied = S.layout === p.layout && S.n === p.n && S.double === p.double;
  $('#reco').innerHTML = `<div class="reco-card"><h3>${p.title}</h3><p>${p.text}</p>
    <p class="why">${p.why}</p><p class="why">Profil propus: <b>${prof.frame}</b>${p.double ? `, dublat cu <b>${prof.inner}</b>` : ''}${['registru', 'lambriu'].includes(p.layout) ? `, brâu <b>${prof.rail}</b>` : ''}${prof.corners ? ', cu colțare ornamentale' : ''}.</p>
    ${applied ? '<p class="applied">✓ Compoziția din imagine</p>' : '<button type="button" class="button small" data-apply="0">Aplică recomandarea</button>'}</div>`;
  $('#alts').innerHTML = list.slice(1).map((o, i) =>
    `<button type="button" data-apply="${i + 1}"><b>${o.title.replace(/^./, c => c.toUpperCase())}${o.n > 1 && !/\d/.test(o.title) ? ` · ${o.n}` : ''}</b>${o.text}</button>`).join('');
  $$('[data-apply]').forEach(b => b.onclick = () => {
    const o = list[+b.dataset.apply];
    applyOption(o); S.auto = +b.dataset.apply === 0; update(true);
  });
  return list;
}
function photo() {
  const key = `${S.layout}-${S.n}${S.double ? '-dublat' : ''}`;
  const img = $('#photo'), cap = $('#photo-caption');
  if (D.renders.includes(key)) {
    img.src = (D.renderData && D.renderData[key]) || `imagini/compozitii/${key}.webp`;
    img.alt = `Randare: perete cu ${LAYOUTS[S.layout].short}, ${S.n} pe rând`;
    cap.innerHTML = `<span class="badge">Compoziția aleasă</span>${img.alt}. Proporțiile exacte sunt în schița la scară.`;
    return;
  }
  let k = { serie: S.n === 2 ? 'doua' : 'serie', central: S.room === 'dormitor' ? 'dormitor' : 'central', registru: 'registru', lambriu: 'lambriu', mobilier: S.room === 'dormitor' ? (S.n === 1 ? 'pat' : 'dormitor') : 'mobilier' }[S.layout];
  if (DARK.has(S.wall) && S.layout !== 'registru') k = 'colorat';
  const i = D.inspiration[k];
  img.src = i.img; img.alt = i.alt;
  cap.innerHTML = `<span class="badge">Inspirație</span>${i.alt}. Numărul de chenare și proporțiile pentru peretele tău sunt în schița la scară.`;
}
function warnings(g) {
  const out = [];
  const minW = Math.min(...g.frames.map(f => f.w)), maxW = Math.max(...g.frames.map(f => f.w));
  const face = P[S.frame].face;
  if (!g.ok) out.push(['warn', 'Chenarele ies prea înguste pentru acest perete. Alege mai puține chenare sau micșorează distanțele.']);
  else if (minW < 0.4) out.push(['warn', `Chenare înguste (${cm(minW)} cm): prea multe rame pot aglomera peretele. Încearcă cu un chenar mai puțin.`]);
  if (S.layout === 'serie' && S.n === 1 && S.w > 3) out.push(['warn', 'Un singur chenar pe un perete de peste 3 m poate părea prea mic. Un chenar central cu laterale ține mai bine peretele.']);
  if (face < 30 && (S.h > 3 || S.w > 5)) out.push(['warn', `Profilul ${S.frame} (${face} mm) se pierde pe un perete atât de mare. Alege un profil de cel puțin 38–55 mm.`]);
  if (face >= 55 && S.w < 2) out.push(['warn', `Profilul ${S.frame} (${face} mm) domină un perete mic. O baghetă subțire e mai potrivită.`]);
  if (S.h < 2.5 && ['registru', 'lambriu'].includes(S.layout)) out.push(['warn', 'Sub un tavan de sub 2,5 m, brâul taie peretele pe orizontală și coboară vizual tavanul.']);
  if (S.layout === 'registru' && g.frames.some(f => f.kind === 'lower' && f.h < 0.35)) out.push(['warn', 'Casetele de jos sunt foarte joase. Ridică brâul sau micșorează marginile.']);
  if (S.layout === 'mobilier' && S.fw > S.w - 0.4) out.push(['warn', 'Mobilierul ocupă aproape tot peretele: chenarul central nu mai are laterale.']);
  if (S.pcolor !== 'same') out.push(['warn', 'Profilele în altă culoare decât peretele scot în evidență îmbinările. Montajul și chituirea trebuie să fie impecabile.']);
  if (S.corners && !P[S.frame].corner) out.push(['warn', 'Colțarele ornamentale există numai pentru SP2 și SP3.']);
  if (S.corners && P[S.frame].corner && !X[P[S.frame].corner].stock) out.push(['warn', `Colțarul ${P[S.frame].corner} nu e în stoc la data exportului. Confirmă termenul.`]);
  if (g.ok && maxW - minW < 0.005 && S.layout !== 'central') out.push(['ok', `Chenare identice, la margini de ${cm(g.sp.ms)} cm și ${cm(g.sp.gap)} cm între ele.`]);
  else if (g.ok) out.push(['ok', `Margini egale: ${cm(g.sp.ms)} cm față de colțuri, ${cm(g.sp.gap)} cm între chenare.`]);
  out.push(['ok', 'Stabilește prizele, întrerupătoarele și aplicele înainte de montaj.']);
  out.push(['ok', 'Alege profilul după secțiune și o fotografie din ambient, nu numai după un prim-plan.']);
  return out;
}
function cuts(g) {
  const out = [];
  const groups = {};
  const names = { main: 'Chenare', upper: 'Chenare sus', lower: 'Casete jos', center: 'Chenar central', side: 'Chenare laterale' };
  g.frames.forEach(f => {
    const k = `${f.kind}|${cm(f.w)}|${cm(f.h)}`;
    (groups[k] = groups[k] || { f, n: 0 }).n++;
  });
  Object.values(groups).forEach(({ f, n }) => out.push(`<b>${names[f.kind]}${n > 1 ? ` (${n})` : ''}:</b> ${cm(f.w)} × ${cm(f.h)} cm exterior, de la ${cm(f.y)} la ${cm(f.y + f.h)} cm de la podea. Necesar: (${fmt(f.w)} × 2) + (${fmt(f.h)} × 2) = ${fmt(2 * f.w + 2 * f.h)} m.`));
  if (g.inner.length) out.push(`<b>Chenare interioare (${g.inner.length}):</b> retrase ${cm(S.inset)} cm față de conturul exterior.`);
  if (g.rail) out.push(`<b>Brâu:</b> axul la ${cm(g.rail.y + g.rail.h / 2)} cm de la podea, pe toată lățimea de ${cm(S.w)} cm.`);
  out.push(`Margini: ${cm(g.sp.ms)} cm lateral, ${cm(g.sp.mt)} cm sub cornișă, ${cm(g.sp.mb)} cm deasupra plintei.`);
  return out;
}
function renderBom(g) {
  const { lines, total } = bom(g);
  $('#bom').innerHTML = lines.map(l => `<tr><td><div class="prod"><img src="${l.p.img}" alt="" width="46" height="46" loading="lazy"><div><a href="${l.p.url}" target="_blank" rel="noopener">${l.p.name}</a><small>${l.role}</small></div></div></td>
    <td data-l="Necesar">${l.lm != null ? `${fmt(l.lm)} ml · ${l.cuts} piese` : l.extra}</td>
    <td data-l="Cantitate">${l.bars != null ? `${l.qty} bare${l.reserve ? ` <small>(${l.bars} + ${l.reserve} rezervă)</small>` : ''}` : `${l.qty} ${l.unit}`}</td>
    <td data-l="Valoare">${lei(l.value)} lei</td></tr>`).join('');
  $('#total').textContent = lei(total);
  return { lines, total };
}
let current = null;
function update(layoutChanged) {
  if (S.auto) { const o = recommend()[0]; applyOption(o); }
  if (!LAYOUTS[S.layout].counts.includes(S.n)) S.n = LAYOUTS[S.layout].counts.find(c => c >= S.n) || LAYOUTS[S.layout].counts.slice(-1)[0];
  if (!compose().ok) { // peretele s-a îngustat: păstrăm tipul, cu cât mai multe chenare încap
    const fit = LAYOUTS[S.layout].counts.filter(c => c < S.n && compose({ ...S, n: c }).ok);
    if (fit.length) S.n = fit[fit.length - 1];
  }
  renderCounts();
  syncRadios();
  const sp = spacing();
  ['ms', 'gap', 'mt', 'mb', 'railh'].forEach(k => { const i = $('#' + k); if (document.activeElement !== i) i.value = cm(sp[k]); });
  $('#inner').value = S.inner; $('#rail').value = S.rail;
  $('#double').checked = S.double; $('#corners').checked = S.corners; $('#wallpaper').checked = S.wallpaper;
  $('#corners').disabled = !P[S.frame].corner;
  $('#corners').closest('label').classList.toggle('disabled', !P[S.frame].corner);
  $('#inner-wrap').hidden = !S.double;
  $('#rail-wrap').hidden = !['registru', 'lambriu'].includes(S.layout);
  $('#railh').closest('label').hidden = $('#rail-wrap').hidden;
  const prof = bestProfiles(S.style, S.w, S.h);
  $$('.profiles button').forEach(b => { $('[data-rec]', b).textContent = b.dataset.value === prof.frame ? 'Recomandat' : ''; });
  renderReco();
  const g = draw();
  photo();
  const b = renderBom(g);
  $('#cuts').innerHTML = cuts(g).map(c => `<li>${c}</li>`).join('');
  $('#warnings').innerHTML = warnings(g).map(([c, t]) => `<li class="${c}">${t}</li>`).join('');
  const label = `${LAYOUTS[S.layout].name} · ${S.layout === 'registru' ? `${S.n} sus + ${S.n} jos` : `${g.frames.length} ${g.frames.length === 1 ? 'chenar' : 'chenare'}`}${S.double ? ', dublate' : ''}`;
  $('#stage-title').textContent = label;
  current = { g, b, label };
  try { history.replaceState(null, '', '#' + encode()); } catch { /* cadru fără history */ }
}

/* ---------- link partajabil ---------- */
const KEYS = ['w', 'h', 'room', 'style', 'fw', 'layout', 'n', 'double', 'corners', 'wallpaper', 'frame', 'inner', 'rail', 'wall', 'pcolor', 'reserve', 'plinth', 'cornice', 'inset', 'auto'];
function encode() {
  const q = new URLSearchParams();
  KEYS.forEach(k => q.set(k, typeof S[k] === 'boolean' ? +S[k] : S[k]));
  Object.entries(S.custom).forEach(([k, v]) => q.set('c_' + k, v));
  return q.toString();
}
function decode(str = location.hash.slice(1)) {
  const q = new URLSearchParams(str);
  if (!q.has('w')) return;
  KEYS.forEach(k => {
    if (!q.has(k)) return;
    const v = q.get(k);
    if (typeof S[k] === 'boolean') S[k] = v === '1';
    else if (typeof S[k] === 'number') { const n = parseFloat(v); if (isFinite(n)) S[k] = n; }
    else S[k] = v;
  });
  for (const [k, v] of q) if (k.startsWith('c_')) S.custom[k.slice(2)] = parseFloat(v);
  if (!P[S.frame]) S.frame = 'WL1'; if (!P[S.inner]) S.inner = 'SP1'; if (!P[S.rail]) S.rail = 'WL5';
  if (!LAYOUTS[S.layout]) S.layout = 'serie'; if (!ROOMS[S.room]) S.room = 'living';
  if (!WALLS.some(w => w[0] === S.wall)) S.wall = 'ivoriu';
}

/* ---------- evenimente ---------- */
function bind() {
  const num = (id, key, min, max, after) => $('#' + id).addEventListener('input', e => {
    const v = parseFloat(String(e.target.value).replace(',', '.'));
    if (!isFinite(v)) return;
    S[key] = clamp(v, min, max); after && after(); update();
  });
  num('w', 'w', 0.6, 12); num('h', 'h', 2, 5); num('fw', 'fw', 0, 6);
  num('reserve', 'reserve', 0, 30);
  ['plinth', 'cornice', 'inset'].forEach(k => $('#' + k).addEventListener('input', e => {
    const v = parseFloat(e.target.value); if (!isFinite(v)) return;
    S[k] = clamp(v, 0, k === 'inset' ? 20 : 25) / 100; update();
  }));
  ['ms', 'gap', 'mt', 'mb', 'railh'].forEach(k => $('#' + k).addEventListener('input', e => {
    const v = parseFloat(e.target.value); if (!isFinite(v)) return;
    S.custom[k] = v; update();
  }));
  $('#reset-spacing').onclick = () => { S.custom = {}; update(); };
  $$('[data-group]').forEach(gr => {
    gr.addEventListener('click', e => {
      const b = e.target.closest('[role="radio"]'); if (!b || b.disabled) return;
      choose(gr.dataset.group, b.dataset.value);
    });
    gr.addEventListener('keydown', e => {
      if (!['ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp'].includes(e.key)) return;
      const items = $$('[role="radio"]:not(:disabled)', gr);
      const i = items.indexOf(document.activeElement);
      const next = items[(i + (e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length];
      e.preventDefault(); choose(gr.dataset.group, next.dataset.value);
      $(`[data-value="${next.dataset.value}"]`, gr).focus();
    });
  });
  $('#double').onchange = e => { S.double = e.target.checked; S.auto = false; update(true); };
  $('#corners').onchange = e => { S.corners = e.target.checked; S.auto = false; update(); };
  $('#wallpaper').onchange = e => { S.wallpaper = e.target.checked; update(); };
  $('#inner').onchange = e => { S.inner = e.target.value; S.auto = false; update(); };
  $('#rail').onchange = e => { S.rail = e.target.value; S.auto = false; update(); };
  $('#show-dims').onchange = e => { S.dims = e.target.checked; draw(); };
  $('#show-furniture').onchange = e => { S.furniture = e.target.checked; draw(); };
  $$('.stage-tabs button').forEach(b => b.onclick = () => tab(b.dataset.tab));
  $('.stage-tabs').addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const t = S.tab === 'schita' ? 'foto' : 'schita'; tab(t); $(`[data-tab="${t}"]`).focus(); }
  });
  $('#copy').onclick = () => copy(listText(), 'Lista a fost copiată.');
  $('#share').onclick = () => copy(location.href, 'Linkul compoziției a fost copiat.');
  $('#print').onclick = () => { tab('schita'); window.print(); };
  $('#config').addEventListener('submit', e => e.preventDefault());
}
function choose(group, v) {
  if (group === 'room') { S.room = v; S.fw = ROOMS[v].fw; $('#fw').value = S.fw; $('#furn-help').textContent = `Lățimea pentru ${ROOMS[v].furnName}. 0 dacă peretele e liber.`; }
  else if (group === 'style') { S.style = v; Object.assign(S, bestProfiles(v, S.w, S.h)); }
  else if (group === 'layout') { S.layout = v; S.auto = false; if (!compose().ok || !LAYOUTS[v].counts.includes(S.n)) { const c = LAYOUTS[v].counts.filter(c => compose({ ...S, n: c }).ok); S.n = c.includes(S.n) ? S.n : (c.reverse().find(x => x <= S.n) || c[c.length - 1] || LAYOUTS[v].counts[0]); } }
  else if (group === 'n') { S.n = +v; S.auto = false; }
  else if (group === 'frame') { S.frame = v; S.auto = false; if (!P[v].corner) S.corners = false; }
  else if (group === 'wall') S.wall = v;
  else if (group === 'pcolor') S.pcolor = v;
  update(group === 'layout' || group === 'n');
}
function tab(t) {
  S.tab = t;
  $$('.stage-tabs button').forEach(b => { const on = b.dataset.tab === t; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
  $('#panel-schita').hidden = t !== 'schita'; $('#panel-foto').hidden = t !== 'foto';
}
function listText() {
  const { g, b, label } = current;
  const rows = b.lines.map(l => `- ${l.p.name}: ${l.bars != null ? `${l.qty} bare (${fmt(l.lm)} ml)` : `${l.qty} ${l.unit}`} = ${lei(l.value)} lei`);
  return [`Deco&Flair Hub · compoziție pe perete`, `Perete ${fmt(S.w)} × ${fmt(S.h)} m · ${label}`, ...cuts(g).map(c => '• ' + c.replace(/<[^>]+>/g, '')), '', ...rows, `Total orientativ: ${lei(b.total)} lei cu TVA`, location.href].join('\n');
}
async function copy(text, msg) {
  try { await navigator.clipboard.writeText(text); $('#status').textContent = msg; }
  catch { $('#status').textContent = 'Copierea nu este permisă de browser. Selectează textul manual.'; }
  setTimeout(() => { $('#status').textContent = ''; }, 4000);
}

/* ---------- start ---------- */
buildStatic();
decode();
const hot = window.claude?.hot;
hot?.snapshot?.(() => ({ q: encode() }));
function start() {
Object.assign(S, S.auto ? bestProfiles(S.style, S.w, S.h) : {});
$('#w').value = S.w; $('#h').value = S.h; $('#fw').value = S.fw; $('#reserve').value = S.reserve;
$('#plinth').value = cm(S.plinth); $('#cornice').value = cm(S.cornice); $('#inset').value = cm(S.inset);
bind();
update(true);
}
if (hot?.ready) hot.ready(d => { if (d?.q) decode(d.q); start(); }); else start();
})();
