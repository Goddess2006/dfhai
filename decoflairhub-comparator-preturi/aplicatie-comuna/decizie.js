/* Foaia „Decizie decoflairhub.ro” din aplicația comună de listare.
   Ce punem pe site: vânzări, prezența în lanțurile DIY, marjă, roluri (vedetă / best-seller / nou / scos), prețuri,
   kituri fereastră 3+1 cu kit de montaj și reguli. Datele (decizie.json, decizie-poze.json) au vânzări și costuri:
   există doar în aplicația privată din Claude, nu în repo și nu în varianta HTML de trimis.
   Salvare: colecțiile decizii, decizie-kituri și documentul stare/decizie din baza aplicației. */
(() => {
const $ = s => document.querySelector(s);
const box = () => document.getElementById('decv');
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const lei = v => v == null ? '—' : Number(v).toLocaleString('ro-RO', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const kLei = v => v >= 1e6 ? (v / 1e6).toLocaleString('ro-RO', {maximumFractionDigits: 2}) + ' mil.' : v >= 1e3 ? Math.round(v / 1e3).toLocaleString('ro-RO') + ' mii' : Math.round(v).toLocaleString('ro-RO');
// terminație ,90 cu pas de 1 leu (62,09 → 61,90): prețul rămâne lângă reper, nu 2 lei sub el
const p90 = x => x > 10 ? Math.round((Math.floor(x + 0.1) - 0.1) * 100) / 100 : Math.round(x * 100) / 100;
const ROLES = {vedeta: 'Vedetă', bs: 'Best-seller', gama: 'În gamă', nou: 'Nou', scoate: 'Scoate'};
const DEF = {ved: 2, diy: 0, disc: 10, kdisc: 12, marj: 2, cref: 'min', cprem: 0, quota: {}};
// kitul de montaj exterior (exclusiv exterior): lipire ADRo-Fix, îmbinare ADRo-Kit A+B, finisare ADRo-Quartz
const MONTAJ = [['Adro-Fix1.5', 'lipire'], ['ADRo-Kit A+B', 'îmbinare'], ['Adro-Quartz1.5', 'finisare']];
const id = k => k.replace(/[^A-Za-z0-9_-]/g, '_');

const NFX = {};
let rows = [], pics = {}, dec = {}, kits = {}, noi = {}, set = structuredClone(DEF), lant = {}, byK = {};
let tab = 'analiza', limit = 120, sort = {k: 's', d: -1}, loaded = null, db = null, dbTried = false, downloads = null, desktop = null;
const F = {q: '', z: '', f: '', r: '', d: false, o: false, lz: ''};

const sales = r => r.s[2] + r.s[3];
const quota = r => set.quota[r.fam] ?? r.q;
function rec(r) {
  if (r.nou) return 'nou';
  if (r.use) return r.fx || sales(r) > 0 ? 'bs' : 'scoate';  // adezivi și scule: în gamă, fără rol de vedetă
  if (r.fx) return sales(r) > 0 && r.rk <= set.ved ? 'vedeta' : 'bs';
  if (sales(r) <= 0) return 'scoate';
  if (r.rk <= set.ved) return 'vedeta';
  return r.rk2 <= quota(r) - (NFX[r.z + r.fam] || 0) ? 'bs' : 'scoate';  // codurile cerute ocupă locuri din cotă
}
const role1 = r => dec[r.k]?.r || rec(r);
/* Propunerea 2: codurile din lanțuri (Hornbach, Brico Dépôt, Dedeman) cu geamăn ies, geamănul intră în locul lor */
let MODE = 1;
const ALTOF = {};
function role(r) {
  const b = role1(r);
  if ((MODE !== 2 && MODE !== 4) || r.z !== 'Exterior') return b;
  if (r.lc && r.alt && byK[r.alt]) return 'scoate';
  const src = ALTOF[r.k] && byK[ALTOF[r.k]];
  if (src && role1(src) !== 'scoate') return b === 'vedeta' || role1(src) === 'vedeta' ? 'vedeta' : (b !== 'scoate' ? b : 'bs');
  if (r.lc && b === 'vedeta') return 'bs';
  return b;
}
const sub = k => (MODE === 2 || MODE === 4) && byK[k]?.lc && byK[k]?.alt && byK[byK[k].alt] ? byK[k].alt : k;
const kept = r => role(r) !== 'scoate';
function target(r) {
  if (!r.p || r.z !== 'Exterior' || role(r) !== 'vedeta') return r.p;
  const ref = [r.p];
  if (r.ded) ref.push(r.ded[0] * (1 + set.diy / 100));
  if (r.tg && r.tg[0]) ref.push(r.tg[0]);
  const floor = r.cost ? r.cost * 1.21 * set.marj : r.p * 0.8;
  const t = p90(Math.min(...ref));
  return t >= floor ? t : p90(floor + 5);
}
/* Propunerea 3: lista din propunerea 2, cu prețul de exterior coborât la produsul similar de la Freshouse / Fabrica de Profile.
   Nu urcă prețul și nu coboară sub pragul de marjă. Întoarce [preț, stare, reper, produsul-reper]. */
function align(r) {
  const R = ['fh', 'fp'].map(x => r.cc?.[x]).filter(o => o?.eq && o.sc <= 0.3);
  if (r.z !== 'Exterior' || r.use || !r.p || !R.length) return [r.p, 'fara', null, null];
  const lo = R.reduce((a, b) => a.eq <= b.eq ? a : b), ref = set.cref === 'med' ? R.reduce((s, o) => s + o.eq, 0) / R.length : lo.eq;
  const t = p90(ref * (1 + (set.cprem || 0) / 100) + 1);
  if (t >= r.p) return [r.p, 'sub', ref, lo];
  const floor = r.cost ? r.cost * 1.21 * set.marj : r.p * 0.8;
  return t < floor ? [Math.min(r.p, p90(floor + 5)), 'prag', ref, lo] : [t, 'aliniat', ref, lo];
}
const refTxt = r => { const o = r.cc || {}; return [o.fh && o.fh.sc <= 0.3 && o.fh.eq ? `Freshouse ${o.fh.c} ${lei(o.fh.eq)}` : '', o.fp && o.fp.sc <= 0.3 && o.fp.eq ? `Fabrica de Profile ${o.fp.c} ${lei(o.fp.eq)}` : ''].filter(Boolean).join(' · '); };
// interior: prețul de listă rămâne; Noël & Marquet nu se atinge deloc, celelalte vedete au doar discount (max. 20%)
const disc = r => r.z !== 'Interior' || r.nmc ? 0 : Math.min(20, dec[r.k]?.disc ?? (role(r) === 'vedeta' ? set.disc : 0));
function price(r) {
  if (!r) return null;
  if (r.z === 'Interior') return r.p ? Math.round(r.p * (1 - disc(r) / 100) * 100) / 100 : null;
  if (MODE === 4) return dec[r.k]?.p ?? align(r)[0];
  if (MODE === 2) return dec[r.k]?.p ?? r.p;  // fără aliniere la Dedeman: codurile propuse nu sunt la lanțuri
  return dec[r.k]?.p ?? target(r);
}
const diyTxt = r => {
  const parts = [];
  if (r.ded) parts.push('Dedeman ' + lei(r.ded[0]));
  for (const [k, v] of Object.entries(r.ch || {})) parts.push((lant[k] || k) + ' ' + Math.round(v[0] + v[1]).toLocaleString('ro-RO') + ' buc.');
  return parts;
};
const pic = r => r && pics[r.img] ? `<img class="dz-pic" src="${pics[r.img]}" alt="" loading="lazy">` : '<span class="dz-pic"></span>';
const toast = t => { const e = $('#dzToast'); if (!e) return; e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), 1900); };

const CSS = `
.decv{--dz-acc:light-dark(#b54708,#ffa45c);--dz-accbg:light-dark(#fff1e6,#3a2414);--dz-card:var(--bg);background:var(--panel)}
.decv .dz-wrap{max-width:1400px;margin:0 auto;padding:16px max(2vw,14px) 60px}
.decv h2{font-size:clamp(22px,2.6vw,30px)}
.decv .dz-head{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;align-items:flex-end}
.decv .dz-head p{margin:6px 0 0;color:var(--mute);max-width:90ch}
.decv .dz-btns{display:flex;gap:8px;flex-wrap:wrap}
.decv .dz-btn{min-height:38px;padding:7px 13px;border:1px solid var(--line);background:var(--dz-card);border-radius:6px;font-weight:600;font-size:14px}
.decv .dz-btn.pri{background:var(--pick);border-color:var(--pick);color:var(--bg)}
.decv .dz-scale{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:8px;overflow:hidden;margin:14px 0 0}
.decv .dz-scale div{background:var(--dz-card);padding:10px 14px}
.decv .dz-scale b{display:block;font:700 clamp(20px,2.2vw,26px)/1.1 Archivo,Inter;font-variant-numeric:tabular-nums}
.decv .dz-scale span{color:var(--mute);font-size:13px}
.decv .dz-scale .hot b{color:var(--dz-acc)}
.decv .dz-meter{height:5px;background:var(--line);border-radius:3px;margin-top:6px;overflow:hidden}
.decv .dz-meter i{display:block;height:100%;background:var(--dz-acc)}
.decv .dz-tabs{display:flex;gap:4px;margin:16px 0 12px;border-bottom:1px solid var(--line);overflow-x:auto}
.decv .dz-tabs button{flex:none;border:0;background:none;padding:9px 14px;font-weight:600;color:var(--mute);border-bottom:3px solid transparent}
.decv .dz-tabs button[aria-pressed=true]{color:var(--ink);border-color:var(--dz-acc)}
.decv .dz-status{font-size:13px;color:var(--mute)}
.decv .dz-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}
.decv .dz-bar input,.decv .dz-bar select{min-height:38px;padding:5px 9px;border:1px solid var(--line);border-radius:6px;background:var(--dz-card);font-size:15px}
.decv .dz-bar input[type=search]{flex:1 1 220px}
.decv .dz-bar label{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--mute)}
.decv .dz-note{color:var(--mute);font-size:13px;margin:0 0 10px}
.decv .dz-scroll{overflow-x:auto}
.decv table{width:100%;border-collapse:collapse;background:var(--dz-card);border:1px solid var(--line)}
.decv th,.decv td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle;font-size:14px}
.decv th{font-size:12px;color:var(--mute);font-weight:600;background:var(--sand);white-space:nowrap}
.decv th button{all:unset;cursor:pointer}.decv th button:hover{color:var(--ink)}
.decv .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.decv .dz-pic{width:46px;height:46px;border-radius:4px;background:var(--sand);object-fit:cover;display:block}
.decv .dz-code b{display:block;font-family:Archivo,Inter}.decv .dz-code small{color:var(--mute)}
.decv .dz-nm{max-width:32ch;line-height:1.3}.decv .dz-nm small{display:block;color:var(--mute)}
.decv .dz-chip{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;background:var(--sand);white-space:nowrap;margin:1px 0}
.decv .dz-chip.diy{background:var(--dz-accbg);color:var(--dz-acc)}
.decv .dz-chip.nmc{background:var(--pickbg);color:var(--pick)}
.decv .dz-chip.ved{background:var(--dz-acc);color:var(--bg)}
.decv .dz-rel{display:inline-block;height:6px;border-radius:3px;background:var(--dz-acc);vertical-align:middle;margin-right:6px}
.decv select.dz-role{min-height:34px;border-radius:6px;border:1px solid var(--line);padding:3px 6px;background:var(--dz-card);font-size:14px}
.decv select.dz-role[data-r=vedeta]{border-color:var(--dz-acc);color:var(--dz-acc);font-weight:600}
.decv select.dz-role[data-r=scoate]{color:var(--mute);text-decoration:line-through}
.decv select.dz-role[data-ovr]{box-shadow:inset 3px 0 0 var(--pick)}
.decv input.dz-price{width:90px;min-height:34px;border:1px solid var(--line);border-radius:6px;padding:3px 6px;text-align:right;background:var(--dz-card);font-size:15px}
.decv input.dz-price[data-ovr]{border-color:var(--pick);box-shadow:inset 3px 0 0 var(--pick)}
.decv tr.out td{opacity:.5}
.decv .dz-why{font-size:12px;color:var(--mute);max-width:28ch}
.decv .dz-more{display:block;margin:12px auto}
.decv .dz-fam{margin:20px 0 6px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.decv .dz-fam h3{font-size:19px}.decv .dz-fam span{color:var(--mute);font-size:13px}.decv .dz-fam .over{color:var(--dz-acc);font-weight:600}
.decv .dz-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}
.decv .dz-kit{background:var(--dz-card);border:1px solid var(--line);border-radius:10px;padding:14px;display:grid;gap:9px;align-content:start}
.decv .dz-kit.montaj{border-color:var(--dz-acc)}
.decv .dz-kit h3{font-size:17px}
.decv .dz-pair{display:grid;grid-template-columns:auto 1fr;gap:7px 10px;align-items:center}
.decv .dz-kit select,.decv .dz-kit input[type=number]{min-height:36px;border:1px solid var(--line);border-radius:6px;padding:3px 7px;background:var(--dz-card);font-size:15px;width:100%}
.decv .dz-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}
.decv .dz-nums label{font-size:12px;color:var(--mute);display:grid;gap:2px}
.decv .dz-kit .dz-chk{display:flex;gap:7px;align-items:center;font-size:14px}
.decv .dz-tot{display:flex;justify-content:space-between;align-items:baseline;gap:10px;border-top:1px solid var(--line);padding-top:9px}
.decv .dz-tot b{font:700 24px Archivo,Inter;color:var(--dz-acc);white-space:nowrap}
.decv .dz-tot del,.decv .dz-tot small{color:var(--mute)}
.decv .dz-x{justify-self:end;border:0;background:none;color:var(--mute);font-size:13px;text-decoration:underline}
.decv .dz-mlist{margin:0;padding:0;list-style:none;display:grid;gap:6px}
.decv .dz-mlist li{display:grid;grid-template-columns:auto 1fr auto;gap:10px;align-items:center;font-size:14px}
.decv .dz-mlist input{width:56px}
.decv .dz-rules{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
.decv .dz-rules label{background:var(--dz-card);border:1px solid var(--line);border-radius:8px;padding:9px 11px;display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:14px}
.decv .dz-rules input{width:84px;min-height:36px;border:1px solid var(--line);border-radius:6px;padding:3px 7px;background:var(--panel);font-size:15px;text-align:right}
.decv .dz-panel{background:var(--dz-card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:14px}
.decv .dz-panel ul{margin:6px 0 0;padding-left:18px}.decv .dz-panel li{margin:3px 0}
.decv .dz-new{background:var(--pickbg);border-radius:6px;padding:6px 9px;font-size:12px;color:var(--ink);margin-top:4px;max-width:34ch}
.dz-toast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:9px 15px;border-radius:6px;font-size:14px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:50}
.dz-toast.on{opacity:1}
.decv dialog{border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);max-width:min(580px,94vw)}
.decv dialog textarea{width:100%;min-height:220px;font:12px/1.4 ui-monospace,monospace;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px}
@media(max-width:700px){.decv .dz-stack thead{display:none}.decv .dz-stack tr{display:grid;padding-block:8px;border-bottom:1px solid var(--line)}.decv .dz-stack td{display:flow-root;border:0;padding:3px 9px;padding-inline-start:8.5em;text-align:start}.decv .dz-stack td::before{content:attr(data-l);float:inline-start;width:8em;margin-inline-start:-8em;color:var(--mute);font-size:12px}.decv .dz-stack td:empty{display:none}}
@media (prefers-reduced-motion:reduce){.dz-toast{transition:none}}`;

function shell() {
  if (box().dataset.ready) return;
  box().dataset.ready = '1';
  const st = document.createElement('style'); st.textContent = CSS; document.head.append(st);
  const t = document.createElement('div'); t.className = 'dz-toast'; t.id = 'dzToast'; t.setAttribute('role', 'status'); document.body.append(t);
  box().innerHTML = `<div class="dz-wrap">
    <div class="dz-head"><div><h2>Ce punem pe decoflairhub.ro</h2>
      <p>Site curat, pentru prima alegere a clientului: din fiecare familie, ce se vinde. Alegi rolul și prețul fiecărui cod; listarea finală, kiturile și cifrele de sus se refac pe loc. Exteriorul se vinde cu kitul de montaj ADRo, interiorul Noël & Marquet păstrează prețul de listă.</p></div>
      <div class="dz-btns"><button class="dz-btn" id="dzInstall" hidden type="button">Instalează pe desktop</button><button class="dz-btn" id="dzExport" type="button">Exportă pentru Codex</button></div></div>
    <div class="dz-scale" id="dzScale"></div><div class="dz-meter" title="Vânzări acoperite de codurile listate"><i id="dzCover"></i></div>
    <div class="dz-tabs" role="group" aria-label="Foaia de decizie">${[['analiza', 'Analiză'], ['listare', 'Listare finală'], ['kituri', 'Kituri'], ['reguli', 'Reguli']].map(([k, v]) => `<button type="button" data-dzt="${k}" aria-pressed="${k === tab}">${v}</button>`).join('')}<span style="flex:1"></span><span class="dz-status" id="dzStatus">Se încarcă…</span></div>
    <div id="dzBody"></div></div>
    <dialog id="dzDlg"><h3 style="margin-top:0">Deciziile, pentru Codex</h3><p class="dz-note">Codex le vede în repo, în <code>decoflairhub-comparator-preturi/decizie-listare/decizii.json</code> (fără vânzări și costuri). Spune-i lui Claude „sincronizează deciziile” sau salvează fișierul de mai jos.</p><textarea id="dzDlgT" readonly></textarea><p class="dz-bar"><button class="dz-btn pri" id="dzDlgSave" type="button">Salvează fișierul</button><button class="dz-btn" id="dzDlgCopy" type="button">Copiază</button><button class="dz-btn" id="dzDlgX" type="button">Închide</button></p></dialog>`;
  box().addEventListener('click', onClick);
  box().addEventListener('change', onChange);
  box().addEventListener('input', onInput);
}

/* —— cifrele de sus —— */
function scale() {
  const K = rows.filter(kept), tot = rows.reduce((a, r) => a + sales(r), 0) || 1, cov = K.reduce((a, r) => a + sales(r), 0) / tot;
  const ext = K.filter(r => r.z === 'Exterior').length;
  const cells = [[K.length + ' / ' + rows.length, 'coduri listate', 1], [ext, 'exterior'], [K.length - ext, 'interior'], [K.filter(r => role(r) === 'vedeta').length, 'vedete'],
    [K.filter(r => role(r) === 'nou').length, 'produse noi'], [Math.round(cov * 100) + '%', 'din vânzări acoperite', 1], [Object.keys(kits).length, 'kituri fereastră'], [Object.keys(dec).length, 'alegeri ale tale']];
  $('#dzScale').innerHTML = cells.map(([b, s, h]) => `<div class="${h ? 'hot' : ''}"><b>${esc(b)}</b><span>${esc(s)}</span></div>`).join('');
  $('#dzCover').style.width = (cov * 100).toFixed(1) + '%';
}

/* —— analiză —— */
function filtered() {
  const q = F.q.trim().toLowerCase();
  return rows.filter(r => (!F.z || r.z === F.z) && (!F.f || r.z + '|' + r.fam === F.f) && (!F.r || role(r) === F.r) &&
    (!F.d || r.ded || Object.keys(r.ch || {}).length) && (!F.o || dec[r.k]) && (!q || (r.c + ' ' + r.n + ' ' + r.nm).toLowerCase().includes(q)));
}
function sorted(list) {
  const key = {c: r => r.n, s: r => sales(r), rk: r => r.z + r.fam + String(r.rk).padStart(4, '0')}[sort.k];
  return list.sort((a, b) => { const x = key(a), y = key(b); return (x > y ? 1 : x < y ? -1 : 0) * sort.d; });
}
function whyTxt(r) {
  if (r.nou) return 'Produs nou. ' + (r.calc || '');
  if (r.use) return 'Montaj: ' + r.use + (r.fx ? '. Se listează mereu, ca produsele să se poată monta.' : '.');
  const s = sales(r), share = r.sh + '% din familie';
  if (r.fx && s <= 0) return 'Cerut pe site.';
  if (s <= 0) return 'Fără vânzări în 2025 și 2026.';
  if (r.rk <= set.ved) return `Locul ${r.rk} în familie, ${share}.` + (r.ded ? ' E și la Dedeman: preț aliniat, câștigul vine din kit.' : '') + (r.fx ? ' Cerut pe site.' : '');
  if (r.fx) return `Cerut pe site (locul ${r.rk}, ${share}).`;
  if (rec(r) !== 'scoate') return `Locul ${r.rk}, în cota de ${quota(r)}; ${share}.`;
  return `Locul ${r.rk}, peste cota de ${quota(r)}` + (NFX[r.z + r.fam] ? ` (${NFX[r.z + r.fam]} locuri sunt ale codurilor cerute).` : '.');
}
const FAMTOP = {};
function rowHtml(r) {
  const ro = role(r), pr = price(r), d = dec[r.k] || {};
  const top = FAMTOP[r.z + r.fam] ||= Math.max(...rows.filter(x => x.z === r.z && x.fam === r.fam).map(sales), 1);
  const marg = r.cost && pr ? (pr / 1.21 / r.cost).toFixed(1) + '×' : '';
  const why = d.note || (ro === rec(r) ? whyTxt(r) : 'Ales de tine (recomandat: ' + ROLES[rec(r)] + ')');
  let pc;
  if (r.z === 'Interior' && r.nmc) pc = `${lei(r.p)}<br><span class="dz-chip nmc">Noël & Marquet · fix</span>`;
  else if (r.z === 'Interior') pc = `${lei(r.p)}<br><label class="dz-note" style="margin:0">discount <input class="dz-price" style="width:54px" type="number" min="0" max="20" step="1" data-dzdisc="${esc(r.k)}" value="${disc(r)}" ${d.disc != null ? 'data-ovr' : ''}>%</label>`;
  else pc = `<input class="dz-price" type="number" step="0.1" min="0" data-dzprice="${esc(r.k)}" value="${pr ?? ''}" ${d.p != null ? 'data-ovr' : ''} aria-label="Preț ${esc(r.n)}">${r.p && pr && Math.abs(pr - r.p) > .005 ? `<br><small class="dz-note">nivel ${lei(r.p)}</small>` : ''}`;
  return `<tr class="${ro === 'scoate' ? 'out' : ''}" data-k="${esc(r.k)}">
    <td>${pic(r)}</td>
    <td class="dz-code"><b>${esc(r.n)}</b><small>${esc(r.c)}</small></td>
    <td class="dz-nm">${esc(r.nm)}<small>${esc(r.z)} · ${esc(r.fam)}${r.dim ? ' · ' + esc(r.dim) : ''}${r.b ? ' · ' + esc(r.b) : ''}</small>${r.nou ? `<div class="dz-new">${esc(r.ref || '')}</div>` : ''}</td>
    <td class="num"><span class="dz-rel" style="width:${Math.max(2, 44 * sales(r) / top).toFixed(0)}px"></span>${kLei(sales(r))}<br><small class="dz-note">${r.s[0] + r.s[1] ? Math.round(r.s[0] + r.s[1]).toLocaleString('ro-RO') + ' buc.' : ''}</small></td>
    <td class="num">${sales(r) > 0 ? r.rk + ' / ' + quota(r) : '—'}</td>
    <td>${diyTxt(r).map(t => `<span class="dz-chip diy">${esc(t)}</span>`).join(' ')}</td>
    <td class="num">${r.cost ? lei(r.cost) + '<br><small class="dz-note">' + marg + '</small>' : ''}</td>
    <td class="num">${pc}</td>
    <td style="font-size:12px;max-width:16ch">${esc(r.mt || r.use || '')}</td>
    <td><select class="dz-role" data-dzrole="${esc(r.k)}" data-r="${ro}" ${d.r ? 'data-ovr' : ''} aria-label="Rol ${esc(r.n)}">${Object.entries(ROLES).map(([k, v]) => `<option value="${k}" ${k === ro ? 'selected' : ''}>${v}</option>`).join('')}</select></td>
    <td class="dz-why">${esc(why)}</td></tr>`;
}
function renderAnaliza() {
  const fams = [...new Set(rows.map(r => r.z + '|' + r.fam))].sort();
  $('#dzBody').innerHTML = `<div class="dz-bar">
      <input type="search" id="dzQ" placeholder="Caută cod nou, cod vechi sau denumire" aria-label="Caută" value="${esc(F.q)}">
      <select id="dzZ" aria-label="Zonă"><option value="">Exterior și interior</option>${['Exterior', 'Interior'].map(z => `<option ${F.z === z ? 'selected' : ''}>${z}</option>`).join('')}</select>
      <select id="dzF" aria-label="Familie"><option value="">Toate familiile</option>${fams.map(f => `<option value="${esc(f)}" ${F.f === f ? 'selected' : ''}>${esc(f.replace('|', ' · '))}</option>`).join('')}</select>
      <select id="dzR" aria-label="Rol"><option value="">Toate rolurile</option>${Object.entries(ROLES).map(([k, v]) => `<option value="${k}" ${F.r === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
      <label><input type="checkbox" id="dzD" ${F.d ? 'checked' : ''}> doar în DIY</label><label><input type="checkbox" id="dzO" ${F.o ? 'checked' : ''}> doar modificate de mine</label></div>
    <p class="dz-note">Vânzări = lei fără TVA, toate canalele (2025 întreg + 2026 la zi). „Rol” pornește de la recomandare; o schimbare a ta are bară albastră și rămâne salvată. „Montaj” = cu ce se montează pe site.</p>
    <div class="dz-scroll"><table class="dz-stack" id="dzTab"><thead><tr><th></th><th><button type="button" data-dzs="c">Cod</button></th><th>Produs</th><th class="num"><button type="button" data-dzs="s">Vânzări</button></th>
      <th class="num"><button type="button" data-dzs="rk">Loc</button></th><th>Lanțuri DIY</th><th class="num">Cost · marjă</th><th class="num">Preț site</th><th>Montaj</th><th>Rol</th><th>De ce</th></tr></thead><tbody></tbody></table></div>
    <button class="dz-btn dz-more" id="dzMore" type="button"></button>`;
  rowsAnaliza();
}
function rowsAnaliza() {
  const list = sorted(filtered());
  $('#dzTab tbody').innerHTML = list.slice(0, limit).map(rowHtml).join('') || '<tr><td colspan="11" class="dz-note">Nimic pentru filtrele alese.</td></tr>';
  $('#dzMore').hidden = list.length <= limit;
  $('#dzMore').textContent = `Arată mai multe (${list.length - limit} rămase)`;
}

/* —— listarea finală —— */
const sheetRows = () => rows.filter(r => kept(r) && (!F.lz || r.z === F.lz));
function renderListare() {
  const groups = {};
  for (const r of sheetRows()) (groups[r.z + ' · ' + r.fam] ||= []).push(r);
  $('#dzBody').innerHTML = `<div class="dz-bar"><select id="dzLZ" aria-label="Zonă"><option value="">Exterior și interior</option>${['Exterior', 'Interior'].map(z => `<option ${F.lz === z ? 'selected' : ''}>${z}</option>`).join('')}</select>
      <button class="dz-btn" id="dzCsv" type="button">Descarcă foaia (CSV)</button><button class="dz-btn" id="dzCopy" type="button">Copiază foaia pentru Excel</button></div>
    <p class="dz-note">Doar codurile păstrate, pe familii, cu prețul final și cu ce se montează. Peste cotă apare cu portocaliu. Interiorul Noël & Marquet păstrează prețul de listă.</p>` +
    (Object.keys(groups).sort().map(g => {
      const list = groups[g].sort((a, b) => (a.nou || 0) - (b.nou || 0) || a.rk - b.rk), q = quota(list[0]), over = list.length > q;
      return `<div class="dz-fam"><h3>${esc(g)}</h3><span class="${over ? 'over' : ''}">${list.length} coduri${over ? ' · peste cota de ' + q : ' din cota de ' + q}</span><span>${kLei(list.reduce((a, r) => a + sales(r), 0))} lei vânzări</span></div>
      <div class="dz-scroll"><table class="dz-stack"><thead><tr><th></th><th>Cod</th><th>Produs</th><th>Rol</th><th class="num">Preț final</th><th>Montaj</th><th>DIY</th><th>În kit</th></tr></thead><tbody>${list.map(r => {
        const nk = Object.values(kits).filter(k => k.a === r.k || k.s === r.k).length, pr = price(r);
        return `<tr><td>${pic(r)}</td><td class="dz-code"><b>${esc(r.n)}</b><small>${esc(r.c)}</small></td><td class="dz-nm">${esc(r.nm)}</td>
          <td><span class="dz-chip ${role(r) === 'vedeta' ? 'ved' : ''}">${ROLES[role(r)]}</span>${r.nmc ? ' <span class="dz-chip nmc">N&M</span>' : ''}</td>
          <td class="num"><b>${lei(pr)}</b>${r.p && pr && Math.abs(r.p - pr) > .01 ? `<br><small class="dz-note"><del>${lei(r.p)}</del></small>` : ''}</td>
          <td style="font-size:12px">${esc(r.mt || r.use || '')}</td><td>${r.ded ? `<span class="dz-chip diy">Dedeman ${lei(r.ded[0])}</span>` : ''}</td><td>${nk ? nk + (nk > 1 ? ' kituri' : ' kit') : ''}</td></tr>`;
      }).join('')}</tbody></table></div>`;
    }).join('') || '<p class="dz-note">Niciun cod păstrat.</p>');
}
function sheetCsv(sep) {
  const head = ['zona', 'familie', 'cod_nou', 'cod_vechi', 'denumire', 'rol', 'pret_final', 'pret_nivel_sau_lista', 'discount_%', 'montaj', 'dedeman', 'nota'];
  const q = v => sep === '\t' ? String(v ?? '').replace(/\s+/g, ' ') : `"${String(v ?? '').replace(/"/g, '""')}"`;
  return [head.join(sep), ...sheetRows().sort((a, b) => (a.z + a.fam).localeCompare(b.z + b.fam) || a.rk - b.rk).map(r =>
    [r.z, r.fam, r.n, r.c, r.nm, ROLES[role(r)], price(r) ?? '', r.p ?? '', disc(r) || '', r.mt || r.use || '', r.ded ? r.ded[0] : '', dec[r.k]?.note || (r.nou ? r.calc : '')].map(q).join(sep))].join('\n');
}

/* —— kituri —— */
const ancs = () => rows.filter(r => r.fam === 'Ancadramente' && kept(r));
const sols = () => rows.filter(r => r.fam === 'Solbancuri' && kept(r));
const mont = () => kits.montaj || {q: {}, disc: 10};
function montajPrice() {
  const m = mont();
  const full = MONTAJ.reduce((a, [k]) => a + (m.q?.[k] ?? 1) * (price(byK[k]) || 0), 0);
  return [full, p90(full * (1 - (m.disc ?? 10) / 100))];
}
function kitPrice(k) {
  const a = byK[sub(k.a)], s = byK[sub(k.s)];
  if (!a || !s) return [0, 0, 0];
  const full = (k.qa ?? 3) * (price(a) || 0) + (k.qs ?? 1) * (price(s) || 0);
  const [mf, mp] = k.m === false ? [0, 0] : montajPrice();
  return [full + mf, p90(full * (1 - (k.disc ?? set.kdisc) / 100) + mp), mp];
}
function pairFor(a) {
  const c = sols().filter(s => s.w && a.w && s.w >= a.w + 10).sort((x, y) => x.w - y.w || sales(y) - sales(x));
  return (c.length ? c.filter(s => s.w - c[0].w <= 15).sort((x, y) => sales(y) - sales(x))[0] : null) || sols().sort((x, y) => sales(y) - sales(x))[0];
}
function renderKituri() {
  const opt = (list, sel) => list.sort((x, y) => sales(y) - sales(x)).map(r => `<option value="${esc(r.k)}" ${r.k === sel ? 'selected' : ''}>${esc(r.n)} · ${esc((r.dim || '').replace(/\s*L = .*$/, ''))} · ${lei(price(r))}</option>`).join('');
  const m = mont(), [mf, mp] = montajPrice();
  const win = Object.entries(kits).filter(([kid]) => kid !== 'montaj').sort((a, b) => (a[1].t || 0) - (b[1].t || 0));
  $('#dzBody').innerHTML = `<div class="dz-panel"><h3>Kit fereastră: 3 ancadramente + 1 solbanc, cu kit de montaj</h3>
      <p class="dz-note" style="margin:4px 0 0">Trei bare de ancadrament îmbracă fereastra pe trei laturi, solbancul o închide jos. Pachetul are preț promo, ca să câștige comparația cu raftul DIY fără să coborâm prețul pe bucată. La exterior se adaugă kitul de montaj ADRo: Fix (lipire), Kit A+B (îmbinare), Quartz (finisare); kitul e doar pentru exterior.</p></div>
    <div class="dz-bar"><button class="dz-btn pri" id="dzSuggest" type="button">Propune kituri pentru vedete și best-selleri</button><button class="dz-btn" id="dzAddKit" type="button">Kit nou</button></div>
    <div class="dz-grid">
      <article class="dz-kit montaj"><h3>Kit montaj exterior ADRo</h3><ul class="dz-mlist">${MONTAJ.map(([k, u]) => { const r = byK[k]; return `<li>${pic(r)}<span><b>${esc(r ? r.nm : k)}</b><br><small class="dz-note">${u} · ${lei(price(r))} lei</small></span><input type="number" min="0" max="10" data-dzmq="${esc(k)}" value="${m.q?.[k] ?? 1}" aria-label="Bucăți ${esc(k)}"></li>`; }).join('')}</ul>
        <div class="dz-nums" style="grid-template-columns:1fr"><label>Reducere kit montaj %<input type="number" min="0" max="40" data-dzmd="1" value="${m.disc ?? 10}"></label></div>
        <div class="dz-tot"><span>Kit montaj<br><del>${lei(mf)} lei</del></span><b>${lei(mp)} lei</b></div></article>
      ${win.map(([kid, k]) => {
        const [full, promo] = kitPrice(k), a = byK[k.a], s = byK[k.s];
        return `<article class="dz-kit" data-dzkit="${esc(kid)}">
          <div class="dz-pair">${pic(a)}<select data-f="a" aria-label="Ancadrament">${opt(ancs(), k.a)}</select>${pic(s)}<select data-f="s" aria-label="Solbanc">${opt(sols(), k.s)}</select></div>
          <div class="dz-nums"><label>Ancadramente<input type="number" min="1" max="12" data-f="qa" value="${k.qa ?? 3}"></label><label>Solbancuri<input type="number" min="1" max="4" data-f="qs" value="${k.qs ?? 1}"></label><label>Reducere %<input type="number" min="0" max="40" data-f="disc" value="${k.disc ?? set.kdisc}"></label></div>
          <label class="dz-chk"><input type="checkbox" data-f="m" ${k.m === false ? '' : 'checked'}> cu kit de montaj exterior (${lei(mp)} lei)</label>
          <div class="dz-tot"><span>Kit ${esc(a?.n || '')} + ${esc(s?.n || '')}<br><del>${lei(full)} lei</del></span><b>${lei(promo)} lei</b></div>
          <button class="dz-x" type="button" data-dzdel="${esc(kid)}">Șterge kitul</button></article>`;
      }).join('')}</div>
    ${win.length ? '' : '<p class="dz-note">Niciun kit fereastră încă. „Propune kituri” face câte unul pentru fiecare ancadrament vedetă sau best-seller.</p>'}`;
}

/* —— reguli —— */
function renderReguli() {
  const r1 = [['ved', 'Vedete pe familie', 0, 5, 1], ['diy', 'Vedete față de Dedeman (%)', -10, 10, 1], ['marj', 'Prag de marjă (× cost)', 1.2, 4, 0.1],
    ['disc', 'Discount vedete interior, fără N&M (%)', 0, 20, 1], ['kdisc', 'Reducere kit fereastră implicită (%)', 0, 40, 1]];
  const fams = [...new Map(rows.map(r => [r.z + ' · ' + r.fam, r])).values()].sort((a, b) => (a.z + a.fam).localeCompare(b.z + b.fam));
  $('#dzBody').innerHTML = `<div class="dz-panel"><h3>Cum recomandă foaia</h3><ul>
      <li>În fiecare familie, codurile se ordonează după vânzări (2025 + 2026 la zi, toate canalele; codurile se potrivesc și cu spații sau liniuțe diferite, ex. FUGA PANEL 1).</li>
      <li>Primele ${set.ved} devin vedete, apoi best-selleri până la cota familiei; restul și tot ce n-a vândut nimic se scot.</li>
      <li>Se listează mereu: NCL113, NCL114 (colțare, la prețul clasei NCL106 / NCL107), FUGA PANEL 1 de 4 cm, produsele noi FUGA PANEL 1 și SIDING PANEL 1 de 3 cm, kitul de montaj exterior și adezivii de interior.</li>
      <li>Montaj: exteriorul ADRo cu ADRo-Fix + ADRo-Kit A+B + ADRo-Quartz (doar exterior); ADRo-EPS doar la baghetele LX (Dynamic); restul interiorului cu Adefix (lipire) + Adefix Plus (îmbinare).</li>
      <li>Vedetele de exterior: aliniate la Dedeman cu terminație ,90, nu sub reper, cu prag de marjă. Interiorul păstrează prețul de listă; Noël & Marquet nu se modifică deloc, celelalte vedete de interior au doar discount (max. 20%).</li>
      <li>Produsele noi de 3 cm au preț calculat din FUGA PANEL 1 de 4 cm (rășina rămâne, polistirenul scade la 3/4); se verifică la fabricadeprofile.ro și se corectează în Analiză.</li></ul></div>
    <div class="dz-rules">${r1.map(([k, t, mn, mx, st]) => `<label>${esc(t)}<input type="number" data-dzset="${k}" min="${mn}" max="${mx}" step="${st}" value="${set[k]}"></label>`).join('')}</div>
    <h3 style="margin:20px 0 8px">Câte coduri păstrăm în fiecare familie</h3>
    <div class="dz-rules">${fams.map(r => `<label>${esc(r.z)} · ${esc(r.fam)}<input type="number" min="0" max="200" data-dzquota="${esc(r.fam)}" value="${quota(r)}"></label>`).join('')}</div>
    <p class="dz-bar" style="margin-top:16px"><button class="dz-btn" id="dzReset" type="button">Șterge toate alegerile mele și revino la recomandare</button></p>`;
}

function render() {
  if (!rows.length) return;
  for (const k in FAMTOP) delete FAMTOP[k];
  scale();
  box().querySelectorAll('[data-dzt]').forEach(b => b.setAttribute('aria-pressed', b.dataset.dzt === tab));
  ({analiza: renderAnaliza, listare: renderListare, kituri: renderKituri, reguli: renderReguli})[tab]();
}

/* —— salvare —— */
const pending = new Map();
const LK = 'decoflairhub-decizie';  // copie locală: în varianta HTML de trimis (fără cont) alegerile rămân în browser
function saveLocal() { try { localStorage.setItem(LK, JSON.stringify({dec, kits, set, noi})); } catch {} }
function save(path, data) { pending.set(path, data); saveLocal(); clearTimeout(save.t); save.t = setTimeout(flush, 500); status(); }
async function flush() {
  if (!db) return status();
  for (const [path, data] of [...pending]) {
    pending.delete(path);
    try { if (data === null) await db.doc(path).delete(); else await db.doc(path).set(data); }
    catch (e) { pending.set(path, data); return status('Nu s-a putut salva: ' + (e.message || e)); }
  }
  status();
}
function status(err) {
  const e = $('#dzStatus'); if (!e) return;
  e.textContent = err || (!db ? (dbTried ? 'Salvat doar în acest browser (fără cont).' : 'Se conectează salvarea…') : pending.size ? 'Se salvează…' : 'Salvat în cont · Codex le vede după sincronizare');
}
const kitPath = kid => 'decizie-kituri/' + kid;

/* —— evenimente —— */
function onInput(e) {
  const t = e.target;
  if (t.id === 'dzQ') { F.q = t.value; limit = 120; rowsAnaliza(); }
}
function onChange(e) {
  const t = e.target;
  if (['dzZ', 'dzF', 'dzR', 'dzD', 'dzO'].includes(t.id)) {
    F[{dzZ: 'z', dzF: 'f', dzR: 'r', dzD: 'd', dzO: 'o'}[t.id]] = t.type === 'checkbox' ? t.checked : t.value; limit = 120; return rowsAnaliza();
  }
  if (t.id === 'dzLZ') { F.lz = t.value; return renderListare(); }
  const k = t.dataset.dzrole || t.dataset.dzprice || t.dataset.dzdisc;
  if (k) {
    const r = byK[k], d = {...(dec[k] || {}), k};
    if (t.dataset.dzrole) { if (t.value === rec(r)) delete d.r; else d.r = t.value; }
    if (t.dataset.dzprice) { const v = parseFloat(t.value); if (isNaN(v) || Math.abs(v - (target(r) ?? -1)) < .005) delete d.p; else d.p = Math.round(v * 100) / 100; }
    if (t.dataset.dzdisc) { const v = Math.max(0, Math.min(20, parseFloat(t.value) || 0)); if (v === (role(r) === 'vedeta' ? set.disc : 0)) delete d.disc; else d.disc = v; }
    const keep = d.r || d.p != null || d.disc != null || d.note;
    if (keep) dec[k] = d; else delete dec[k];
    save('decizii/' + id(k), keep ? d : null);
    t.closest('tr').outerHTML = rowHtml(r); return scale();
  }
  const card = t.closest('[data-dzkit]');
  if (card) {
    const kid = card.dataset.dzkit, f = t.dataset.f, kk = {...kits[kid]};
    kk[f] = f === 'm' ? t.checked : ['qa', 'qs', 'disc'].includes(f) ? Number(t.value) : t.value;
    kits[kid] = kk; save(kitPath(kid), kk); renderKituri(); return scale();
  }
  if (t.dataset.dzmq || t.dataset.dzmd) {
    const m = structuredClone(mont()); m.q ||= {};
    if (t.dataset.dzmq) m.q[t.dataset.dzmq] = Math.max(0, Number(t.value) || 0); else m.disc = Math.max(0, Math.min(40, Number(t.value) || 0));
    kits.montaj = m; save(kitPath('montaj'), m); return renderKituri();
  }
  if (t.dataset.dzset) { set[t.dataset.dzset] = Number(t.value); save('stare/decizie', set); return render(); }
  if (t.dataset.dzquota) { set.quota[t.dataset.dzquota] = Number(t.value); save('stare/decizie', set); return render(); }
}
const newKit = (a, s, kid) => { kid ||= id('kit-' + a.c + '-' + s.c); if (kits[kid]) return 0; kits[kid] = {a: a.k, s: s.k, qa: 3, qs: 1, disc: set.kdisc, m: true, t: Date.now()}; save(kitPath(kid), kits[kid]); return 1; };
async function saveFile(name, text, type) {
  try { if (!downloads) throw 0; await downloads.save({filename: name, data: new Blob([text], {type})}); toast('Fișier salvat'); }
  catch { try { await navigator.clipboard.writeText(text); toast('Nu se poate salva aici; l-am copiat'); } catch { toast('Salvarea a fost refuzată'); } }
}
function onClick(e) {
  const t = e.target.closest('button'); if (!t) return;
  if (t.dataset.dzt) { tab = t.dataset.dzt; return render(); }
  if (t.dataset.dzs) { sort = {k: t.dataset.dzs, d: sort.k === t.dataset.dzs ? -sort.d : (t.dataset.dzs === 's' ? -1 : 1)}; return rowsAnaliza(); }
  if (t.id === 'dzMore') { limit += 200; return rowsAnaliza(); }
  if (t.id === 'dzCsv') return saveFile('listare-decoflairhub.csv', '﻿' + sheetCsv(','), 'text/csv');
  if (t.id === 'dzCopy') return navigator.clipboard.writeText(sheetCsv('\t')).then(() => toast('Foaia e copiată, se lipește în Excel'), () => toast('Copierea a fost refuzată'));
  if (t.id === 'dzSuggest') {
    let n = 0;
    for (const a of ancs().filter(r => ['vedeta', 'bs'].includes(role(r))).sort((x, y) => sales(y) - sales(x)).slice(0, 8)) { const s = pairFor(a); if (s) n += newKit(a, s); }
    renderKituri(); scale(); return toast(n ? `${n} kituri propuse` : 'Kiturile propuse există deja');
  }
  if (t.id === 'dzAddKit') {
    const a = ancs().sort((x, y) => sales(y) - sales(x))[0], s = a && pairFor(a);
    if (!a || !s) return toast('Păstrează întâi un ancadrament și un solbanc');
    newKit(a, s, id('kit-' + Date.now())); renderKituri(); return scale();
  }
  if (t.dataset.dzdel) { delete kits[t.dataset.dzdel]; save(kitPath(t.dataset.dzdel), null); renderKituri(); return scale(); }
  if (t.id === 'dzReset') {
    if (t.dataset.sure !== '1') { t.dataset.sure = '1'; t.textContent = 'Sigur? Apasă din nou ca să ștergi ' + Object.keys(dec).length + ' alegeri'; return; }
    for (const k of Object.keys(dec)) save('decizii/' + id(k), null);
    dec = {}; render(); return toast('Alegerile au fost șterse');
  }
  if (t.id === 'dzExport') { $('#dzDlgT').value = exportJson(); return $('#dzDlg').showModal(); }
  if (t.id === 'dzDlgX') return $('#dzDlg').close();
  if (t.id === 'dzDlgCopy') return navigator.clipboard.writeText($('#dzDlgT').value).then(() => toast('Copiat'), () => { $('#dzDlgT').select(); toast('Selectează și copiază'); });
  if (t.id === 'dzDlgSave') return saveFile('decizii.json', $('#dzDlgT').value, 'application/json');
}

/* —— export pentru Codex: fără vânzări și costuri —— */
function exportJson() {
  const [mf, mp] = montajPrice();
  return JSON.stringify({
    generat: new Date().toLocaleString('ro-RO'), reguli: set,
    listare: sheetRows().map(r => ({zona: r.z, familie: r.fam, cod_nou: r.n, cod_vechi: r.c, rol: ROLES[role(r)], pret_final: price(r), pret_nivel_sau_lista: r.p, discount_procent: disc(r),
      montaj: r.mt || r.use || '', noel_marquet: !!r.nmc, produs_nou: !!r.nou, ales_manual: !!dec[r.k]})),
    scoase: rows.filter(r => !kept(r)).map(r => r.n),
    produse_adaugate: Object.entries(noi).map(([nid, v]) => ({id: nid, ...v})),
    modificari: changes().map(c => c.t),
    kit_montaj_exterior: {componente: MONTAJ.map(([k, u]) => ({cod: k, rol: u, buc: mont().q?.[k] ?? 1, pret: price(byK[k])})), reducere_procent: mont().disc ?? 10, pret_intreg: Math.round(mf * 100) / 100, pret_kit: mp},
    kituri_fereastra: Object.entries(kits).filter(([kid]) => kid !== 'montaj').map(([, k]) => { const a = byK[k.a], s = byK[k.s], [full, promo] = kitPrice(k); return {ancadrament: a?.n, solbanc: s?.n, buc_ancadrament: k.qa ?? 3, buc_solbanc: k.qs ?? 1, reducere_procent: k.disc ?? set.kdisc, cu_kit_montaj: k.m !== false, pret_intreg: Math.round(full * 100) / 100, pret_kit: promo}; }),
  }, null, 1);
}

/* —— pornire: la prima deschidere a foii —— */
async function connect() {
  if (!window.claude?.use) { dbTried = true; return status(); }
  claude.use('downloads').then(d => { downloads = d; }).catch(() => {});
  claude.use('desktop').then(async d => {
    desktop = d;
    try {
      const s = await d?.install?.state(), b = $('#dzInstall');
      if (s === 'available') { b.hidden = false; b.onclick = () => d.install.request(); }
      else if (s === 'installed' && d.install.open) { b.hidden = false; b.textContent = 'Deschide aplicația de pe desktop'; b.onclick = () => d.install.open(); }
    } catch {}
  }).catch(() => {});
  try {
    db = await Promise.race([claude.use('db'), new Promise(r => setTimeout(() => r(null), 10000))]);
  } catch { db = null; }
  dbTried = true;
  if (!db) return status();
  db.collection('decizii').onSnapshot(s => {
    if (s.metadata?.fromCache && !s.docs.length) return;
    const next = {};
    for (const doc of s.docs) { const v = doc.data(); if (v?.k) next[v.k] = {...v}; }
    for (const [path, v] of pending) if (path.startsWith('decizii/')) { const k = Object.keys(dec).find(x => 'decizii/' + id(x) === path); if (k) next[k] = dec[k]; else if (v?.k) next[v.k] = v; }
    dec = next; saveLocal(); rerender();
  }, () => status('Deciziile nu s-au putut citi'));
  db.collection('decizie-kituri').onSnapshot(s => {
    if (s.metadata?.fromCache && !s.docs.length) return;
    const next = {};
    for (const doc of s.docs) next[doc.id] = {...doc.data()};
    for (const [path, v] of pending) if (path.startsWith('decizie-kituri/')) { const kid = path.slice(15); if (v) next[kid] = v; else delete next[kid]; }
    kits = next; saveLocal(); rerender();
  }, () => {});
  db.collection('decizie-noi').onSnapshot(s => {
    if (s.metadata?.fromCache && !s.docs.length) return;
    const next = {};
    for (const doc of s.docs) next[doc.id] = {...doc.data()};
    for (const [path, v] of pending) if (path.startsWith('decizie-noi/')) { const nid = path.slice(12); if (v) next[nid] = v; else delete next[nid]; }
    noi = next; applyNoi(); saveLocal(); rerender();
  }, () => {});
  db.doc('stare/decizie').onSnapshot(s => { if (s.exists && !pending.has('stare/decizie')) { const d = s.data(); set = {...structuredClone(DEF), ...d, quota: {...(d.quota || {})}}; rerender(); } }, () => {});
  status();
}
const vis = () => document.getElementById('app')?.classList.contains('dec');
const visP = () => document.getElementById('app')?.classList.contains('prop');
function rerender() { if (!rows.length) return; if (vis()) render(); if (visP()) renderProp(); }

/* —— „Propunere de verificat”: aceeași decizie, ca document pentru colegi (fără valori de vânzări, costuri, marje) —— */
const PCSS = `
.propv{background:var(--bg)}
.propv .pw{max-width:1240px;margin:0 auto;padding:0 max(2vw,14px) 50px}
.propv .phd{background:var(--sand);border-bottom:1px solid var(--line);padding:28px 0 22px}
.propv h2{font-size:clamp(26px,3.6vw,40px)}.propv h3{font-size:clamp(20px,2.4vw,26px);margin:0 0 10px}.propv h4{font:700 17px Archivo,Inter;margin:0 0 6px}
.propv .phd p{max-width:78ch;margin:10px 0 0}
.propv .pbtn{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.propv .pbtn button{min-height:38px;padding:7px 13px;border:1px solid var(--line);background:var(--bg);border-radius:6px;font-weight:600;font-size:14px}
.propv .pstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:8px;overflow:hidden;margin-top:18px}
.propv .pstats div{background:var(--bg);padding:10px 14px}.propv .pstats b{display:block;font:700 26px/1.1 Archivo,Inter;font-variant-numeric:tabular-nums}.propv .pstats span{color:var(--mute);font-size:13px}
.propv .blk{padding:26px 0 4px}
.propv .rules{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px}
.propv .card{border:1px solid var(--line);border-radius:10px;padding:14px 16px}.propv .card ul{margin:0;padding-left:18px}.propv .card li{margin:4px 0}
.propv .check{background:var(--pickbg);border-radius:10px;padding:16px 20px}.propv .check ol{margin:6px 0 0;padding-left:20px}.propv .check li{margin:6px 0}
.propv .kits{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.propv .kit{border:1px solid var(--line);border-radius:10px;padding:14px}.propv .kit p{margin:8px 0 0}.propv .pair{display:flex;gap:8px}
.propv .kit img,.propv .kit .ph0,.propv td.im img,.propv td.im .ph0{width:56px;height:56px;border-radius:5px;object-fit:cover;background:var(--sand);display:block}
.propv .price b{font:700 22px Archivo,Inter;color:light-dark(#b54708,#ffa45c)}.propv .price del,.propv .sm{color:var(--mute)}.propv .sm{font-size:13px}
.propv .toc{display:flex;flex-wrap:wrap;gap:6px}.propv .toc button{border:1px solid var(--line);background:var(--bg);border-radius:99px;padding:4px 12px;font-size:14px}.propv .toc b{color:light-dark(#b54708,#ffa45c)}
.propv .fam{margin:24px 0}.propv .fam h4 span{font:400 14px Inter;color:var(--mute);margin-left:6px}
.propv .scroll{overflow-x:auto}.propv table{width:100%;border-collapse:collapse;font-size:14px}
.propv th,.propv td{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}.propv th{font-size:12px;color:var(--mute);background:var(--sand);white-space:nowrap}
.propv .cd b{display:block;font-family:Archivo,Inter}.propv .cd small{color:var(--mute)}.propv .nm{max-width:34ch;line-height:1.35}
.propv .num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.propv .num del{color:var(--mute);font-size:12px}
.propv .mt{font-size:12px;max-width:18ch}.propv .why{font-size:12px;color:var(--mute);max-width:30ch}
.propv .tag{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;background:var(--sand);white-space:nowrap}.propv .tag.ved{background:light-dark(#b54708,#ffa45c);color:var(--bg)}.propv .tag.new{background:var(--pick);color:var(--bg)}.propv .tag.nmc{background:var(--pickbg);color:var(--pick)}
.propv details{margin-top:8px}.propv summary{cursor:pointer;color:var(--mute);font-size:14px}.propv .gone{font-size:13px;color:var(--mute)}
.propv .foot{color:var(--mute);font-size:13px;padding-top:24px}
.propv .pbtn button.pri,.pdlg .pri{background:var(--pick);color:var(--bg);border-color:var(--pick)}
.propv .pacts{white-space:nowrap}.propv .pacts button,.propv .padd,.propv .pre,.propv .pchg button{min-height:32px;padding:3px 10px;margin:2px 4px 2px 0;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:6px;font-size:13px;cursor:pointer}
.propv .pacts button:hover,.propv .padd:hover,.propv .pre:hover,.propv .pchg button:hover{border-color:var(--pick);color:var(--pick)}
.propv .padd{margin-left:10px;font:600 13px Inter}.propv .pre{font-size:12px}
.propv .pchg{list-style:none;margin:0;padding:0;border:1px solid var(--line);border-radius:10px}.propv .pchg li{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:8px 14px;border-bottom:1px solid var(--line)}.propv .pchg li:last-child{border:0}
.pdlg{border:1px solid var(--line);border-radius:12px;padding:22px;width:min(560px,94vw);background:var(--bg);color:var(--ink)}.pdlg::backdrop{background:#0006}
.pdlg h3{font:700 22px Archivo,Inter;margin:0 0 8px}.pdlg .sm{color:var(--mute);font-size:14px}.pdlg label{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:600;margin-top:10px}
.pdlg input,.pdlg select,.pdlg textarea{font:15px Inter;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);width:100%}
.pdlg .pgrid{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}.pdlg .w2{grid-column:1/-1}.pdlg .pnew[hidden]{display:none}
.pdlg .pact{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}.pdlg .pact button{min-height:40px;padding:8px 16px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font-weight:600;cursor:pointer}
.ptoast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,30px);opacity:0;background:var(--ink);color:var(--bg);padding:9px 16px;border-radius:8px;font-size:14px;transition:.2s;pointer-events:none;z-index:99}.ptoast.on{opacity:1;transform:translate(-50%,0)}
@media(max-width:700px){.pdlg .pgrid{grid-template-columns:1fr}.propv .pchg li{flex-direction:column;align-items:flex-start}}
@media(max-width:700px){.propv table thead{display:none}.propv tr{display:grid;grid-template-columns:62px 1fr;gap:2px 10px;padding:10px 0;border-bottom:1px solid var(--line)}.propv td{border:0;padding:2px 0}.propv td.im{grid-row:span 3}.propv td.num{text-align:left}.propv td:empty{display:none}}`;
const ppic = r => r && pics[r.img] ? `<img src="${pics[r.img]}" alt="" loading="lazy">` : '<span class="ph0"></span>';
function pwhy(r) {
  if (MODE === 4 && r.z === 'Exterior' && dec[r.k]?.p == null) {
    const [p, st] = align(r), sw = ALTOF[r.k] && byK[ALTOF[r.k]] ? ` Înlocuiește ${byK[ALTOF[r.k]].c} (la lanțuri).` : '';
    if (st === 'aliniat') return `Aliniat la concurență: ${refTxt(r)}.${sw}`;
    if (st === 'prag') return `Coboară spre concurență (${refTxt(r)}), dar se oprește la pragul de marjă.${sw}`;
    if (st === 'sub') return `Suntem deja la nivelul concurenței sau sub (${refTxt(r)}); prețul rămâne.${sw}`;
  }
  if ((MODE === 2 || MODE === 4) && ALTOF[r.k] && byK[ALTOF[r.k]]) { const x = byK[ALTOF[r.k]]; return `Înlocuiește ${x.c} (${x.w || '?'} × ${x.d || '?'} mm), care e la ${x.lc.join(', ')}. ${x.p === r.p ? 'Aceeași clasă de preț.' : `Clasă de preț ${lei(r.p)} în loc de ${lei(x.p)}.`}`; }
  if ((MODE === 2 || MODE === 4) && r.lc) return `E la ${r.lc.join(', ')}; nu are geamăn apropiat, rămâne la prețul clasei.`;
  if (r.nou) return 'Produs nou. ' + (r.calc || '');
  if (r.use) return `Montaj (${r.use}); se listează mereu.`;
  if (dec[r.k]?.note) return dec[r.k].note;
  const s = sales(r);
  if (r.fx && !s) return 'Cerut explicit pe site.';
  if (!s) return dec[r.k]?.r ? 'Ales manual.' : '';
  let t = `Locul ${r.rk} în familie, ${String(r.sh).replace('.', ',')}% din vânzările familiei.`;
  if (r.fx) t += ' Cerut explicit pe site.';
  if (role(r) === 'vedeta' && r.ded) t += price(r) <= r.ded[0] + .01 ? ' E și la Dedeman: preț aliniat, avantajul vine din kit.' : ` E și la Dedeman (${lei(r.ded[0])}); prețul nu coboară sub pragul de marjă.`;
  if (dec[r.k]?.r) t += ' Rol ales manual.';
  return t;
}

/* —— modificări din foaia de propunere: scoate, înlocuiește, adaugă, preț —— */
const MT = {Exterior: 'ADRo-Fix + ADRo-Kit A+B + ADRo-Quartz', Interior: 'Adefix + Adefix Plus'};
function noiRow(nid, v) {
  return {k: 'nou-' + nid, id: nid, c: v.c, n: v.n || 'DF' + String(v.c || '').replace(/\s+/g, ''), nm: v.nm, h1: v.nm, z: v.z, fam: v.fam, cat: v.fam, q: 0, rk: 999, rk2: 999, sh: 0,
    s: [0, 0, 0, 0], ch: {}, nou: 1, fx: 1, ua: 1, p: v.p, lp: null, spec: null, w: null, d: null, dim: v.dim || '', mt: MT[v.z] || '', use: '', img: '', ded: null, cost: null, tg: null,
    calc: v.note || '', ref: 'Adăugat în propunere' + (v.t ? ', ' + new Date(v.t).toLocaleDateString('ro-RO') : '') + (v.inl ? ' · înlocuiește ' + v.inl : ''), url: ''};
}
function applyNoi() {
  rows = rows.filter(r => !r.ua);
  for (const k of Object.keys(byK)) if (byK[k].ua) delete byK[k];
  for (const [nid, v] of Object.entries(noi)) { if (!v?.c) continue; const r = noiRow(nid, v); rows.push(r); byK[r.k] = r; }
}
function setDec(k, patch) {
  const r = byK[k], d = {...(dec[k] || {}), ...patch, k, t: Date.now()};
  if (d.r && d.r === rec(r) && !patch.keepR) delete d.r;
  delete d.keepR;
  for (const f of ['p', 'disc', 'note', 'r']) if (d[f] == null || d[f] === '') delete d[f];
  const keep = d.r || d.p != null || d.disc != null || d.note;
  if (keep) dec[k] = d; else delete dec[k];
  save('decizii/' + id(k), keep ? d : null);
}
function addNoi(v) { const nid = id('n-' + v.c + '-' + Date.now()); noi[nid] = {...v, t: Date.now()}; save('decizie-noi/' + nid, noi[nid]); applyNoi(); return nid; }
function dropNoi(nid) { delete noi[nid]; save('decizie-noi/' + nid, null); applyNoi(); }
function changes() {
  const out = [];
  for (const d of Object.values(dec)) {
    const r = byK[d.k]; if (!r) continue;
    const name = `${r.n} (${r.c})`, bits = [];
    if (d.r === 'scoate') bits.push('scos din listă');
    else if (d.r) bits.push((rec(r) === 'scoate' ? 'adăugat în listă ca ' : 'rol schimbat în ') + ROLES[d.r]);
    if (d.p != null) bits.push(`preț ${lei(target(r))} → ${lei(d.p)} lei`);
    if (d.disc != null) bits.push(`discount ${d.disc}%`);
    out.push({k: d.k, t: `${name}: ${bits.join(', ') || 'notă'}${d.note ? ' — ' + d.note : ''}`, at: d.t || 0});
  }
  for (const [nid, v] of Object.entries(noi)) out.push({nid, t: `Produs nou ${v.c}${v.nm ? ' – ' + v.nm : ''} (${v.z} · ${v.fam}), ${lei(v.p)} lei${v.inl ? ', înlocuiește ' + v.inl : ''}${v.note ? ' — ' + v.note : ''}`, at: v.t || 0});
  return out.sort((a, b) => b.at - a.at);
}
const famsOf = z => [...new Set(rows.filter(r => r.z === z).map(r => r.fam))].sort();
function dlg() {
  let d = document.getElementById('pDlg');
  if (d) return d;
  d = document.createElement('dialog'); d.id = 'pDlg'; d.className = 'pdlg'; document.body.append(d);
  d.addEventListener('click', e => { if (e.target === d) d.close(); });
  d.addEventListener('change', e => {
    if (e.target.name === 'pick') d.querySelector('.pnew').hidden = e.target.value !== '__nou';
    if (e.target.name === 'z') { const f = d.querySelector('[name=fam]'); f.innerHTML = famsOf(e.target.value).map(x => `<option>${esc(x)}</option>`).join(''); }
  });
  d.addEventListener('submit', e => { e.preventDefault(); if (e.submitter?.value === 'x') return d.close(); doAction(d.dataset.a, d.dataset.k, new FormData(e.target)); });
  return d;
}
function newFields(z, fam, req) {
  return `<div class="pnew" ${req ? '' : 'hidden'}><div class="pgrid">
    <label>Cod produs<input name="c" placeholder="ex. NA250" autocomplete="off"></label>
    <label>Preț (lei, cu TVA)<input name="p" type="number" step="0.01" min="0"></label>
    <label class="w2">Denumire<input name="nm" placeholder="ex. Ancadrament fereastră NA250, 120 × 40 mm"></label>
    <label>Zonă<select name="z">${['Exterior', 'Interior'].map(x => `<option ${x === z ? 'selected' : ''}>${x}</option>`).join('')}</select></label>
    <label>Familie<select name="fam">${famsOf(z).map(x => `<option ${x === fam ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select></label>
    <label class="w2">Dimensiuni<input name="dim" placeholder="ex. 120 x 40 x 2000 mm"></label></div></div>`;
}
function openAct(a, k, fam) {
  const d = dlg(), r = byK[k];
  d.dataset.a = a; d.dataset.k = k || '';
  const head = r ? `<p class="sm"><b>${esc(r.n)}</b> (${esc(r.c)}) · ${esc(r.nm)}</p>` : '';
  const note = (lbl, ph) => `<label class="w2">${lbl}<textarea name="note" rows="2" placeholder="${ph}"></textarea></label>`;
  let body = '';
  if (a === 'scoate') body = `<h3>Scoate produsul din listă</h3>${head}${r?.ua ? '<p class="sm">E un produs adăugat în propunere: se șterge de tot.</p>' : ''}${note('Motiv', 'ex. nu se mai produce, stoc mic, se suprapune cu alt cod')}`;
  if (a === 'pret') {
    if (r.z === 'Interior' && r.nmc) body = `<h3>Preț</h3>${head}<p>Prețurile Noël &amp; Marquet de interior nu se modifică: rămâne ${lei(r.p)} lei.</p>`;
    else if (r.z === 'Interior') body = `<h3>Discount</h3>${head}<p class="sm">La interior rămâne prețul de listă (${lei(r.p)} lei); se poate da doar discount, maximum 20%.</p><label>Discount (%)<input name="disc" type="number" min="0" max="20" step="1" value="${disc(r)}"></label>${note('Motiv', 'opțional')}`;
    else body = `<h3>Modifică prețul</h3>${head}<p class="sm">Prețul clasei: ${lei(r.p)} lei${r.ded ? ` · Dedeman ${lei(r.ded[0])} lei` : ''}. Acum: <b>${lei(price(r))} lei</b>.</p><label>Preț nou (lei, cu TVA)<input name="p" type="number" step="0.01" min="0" value="${price(r) ?? ''}" required></label>${note('Motiv', 'opțional')}`;
  }
  if (a === 'inloc') {
    const cand = rows.filter(x => x.z === r.z && x.fam === r.fam && x.k !== k && !kept(x)).sort((x, y) => sales(y) - sales(x));
    body = `<h3>Înlocuiește produsul</h3>${head}<label class="w2">Cu<select name="pick"><option value="">Alege un cod din familie…</option>${cand.map(x => `<option value="${esc(x.k)}">${esc(x.n)} (${esc(x.c)}) – ${esc(x.nm).slice(0, 70)}</option>`).join('')}<option value="__nou">Produs nou, care nu e în bază…</option></select></label>${newFields(r.z, r.fam, false)}${note('Motiv', 'ex. noul cod e mai cerut, același profil mai ieftin')}`;
  }
  if (a === 'add') {
    const [z, f] = (fam || 'Exterior|').split('|');
    const cand = rows.filter(x => !kept(x) && (!f || (x.z === z && x.fam === f))).sort((x, y) => sales(y) - sales(x));
    body = `<h3>Adaugă produs${f ? ' la ' + esc(f) : ''}</h3><label class="w2">Produs<select name="pick">${cand.length ? `<option value="">Alege un cod care nu e listat…</option>${cand.map(x => `<option value="${esc(x.k)}">${esc(x.n)} (${esc(x.c)}) – ${esc(x.nm).slice(0, 70)}</option>`).join('')}` : ''}<option value="__nou" ${cand.length ? '' : 'selected'}>Produs nou, care nu e în bază…</option></select></label>${newFields(z, f, !cand.length)}${note('Motiv', 'ex. cerut de clienți, completează un kit')}`;
  }
  d.innerHTML = `<form method="dialog">${body}<div class="pact"><button value="x" formnovalidate>Renunță</button>${a === 'pret' && r?.nmc && r.z === 'Interior' ? '' : '<button value="ok" class="pri">Salvează</button>'}</div></form>`;
  d.showModal();
}
function readNew(f) {
  const v = {c: (f.get('c') || '').trim(), nm: (f.get('nm') || '').trim(), z: f.get('z'), fam: f.get('fam'), p: parseFloat(f.get('p')), dim: (f.get('dim') || '').trim(), note: (f.get('note') || '').trim()};
  if (!v.c || !v.nm || !(v.p > 0)) { toastP('Completează codul, denumirea și prețul'); return null; }
  return v;
}
function doAction(a, k, f) {
  const r = byK[k], note = (f.get('note') || '').trim(), d = document.getElementById('pDlg');
  if (a === 'scoate') {
    if (r.ua) dropNoi(r.id); else setDec(k, {r: 'scoate', note: note || 'Scos din propunere', keepR: 1});
    toastP(r.n + ' a fost scos');
  }
  if (a === 'pret') {
    if (r.z === 'Interior') { const v = Math.max(0, Math.min(20, parseFloat(f.get('disc')) || 0)); setDec(k, {disc: v === (role(r) === 'vedeta' ? set.disc : 0) ? null : v, note: note || dec[k]?.note}); }
    else if (r.ua) { const v = parseFloat(f.get('p')); if (v > 0) { noi[r.id] = {...noi[r.id], p: v, t: Date.now()}; save('decizie-noi/' + r.id, noi[r.id]); applyNoi(); } }
    else { const v = parseFloat(f.get('p')); setDec(k, {p: isNaN(v) || Math.abs(v - (target(r) ?? -1)) < .005 ? null : Math.round(v * 100) / 100, note: note || dec[k]?.note}); }
    toastP('Prețul a fost salvat');
  }
  if (a === 'inloc' || a === 'add') {
    const pick = f.get('pick');
    let label;
    if (!pick) return toastP('Alege un produs');
    if (pick === '__nou') { const v = readNew(f); if (!v) return; if (a === 'inloc') v.inl = r.c; addNoi(v); label = v.c; }
    else { const x = byK[pick]; setDec(pick, {r: a === 'inloc' && role(r) === 'vedeta' ? 'vedeta' : 'bs', note: (a === 'inloc' ? 'Înlocuiește ' + r.c : 'Adăugat în propunere') + (note ? ': ' + note : ''), keepR: 1}); label = x.c; }
    if (a === 'inloc') { if (r.ua) dropNoi(r.id); else setDec(k, {r: 'scoate', note: 'Înlocuit cu ' + label + (note ? ': ' + note : ''), keepR: 1}); }
    toastP(a === 'inloc' ? `${r.c} → ${label}` : label + ' a fost adăugat');
  }
  d.close(); rerender();
}
function undo(b) {
  if (b.dataset.nid) dropNoi(b.dataset.nid);
  else { delete dec[b.dataset.k]; save('decizii/' + id(b.dataset.k), null); }
  rerender(); toastP('Modificarea a fost anulată');
}
const toastP = t => { let e = document.getElementById('pToast'); if (!e) { e = document.createElement('div'); e.id = 'pToast'; e.className = 'ptoast'; e.setAttribute('role', 'status'); document.body.append(e); } e.textContent = t; e.classList.add('on'); clearTimeout(toastP.t); toastP.t = setTimeout(() => e.classList.remove('on'), 2200); };
function swapsHtml() {
  const L = rows.filter(r => r.lc && role1(r) !== 'scoate' && !r.use).sort((a, b) => a.fam.localeCompare(b.fam) || a.rk - b.rk);
  const sw = L.filter(r => r.alt && byK[r.alt]), stay = L.filter(r => !(r.alt && byK[r.alt]));
  const dim = r => r.w && r.d ? `${r.w} × ${r.d} mm` : (r.dim || '');
  return `<section class="blk"><h3>Ce înlocuim (${sw.length})</h3><p class="sm">Coduri din propunerea 1 care sunt la lanțuri, și geamănul propus în locul lor.</p><div class="scroll"><table><thead><tr><th></th><th>Scoatem</th><th>E la</th><th></th><th>Punem în loc</th><th>Dimensiuni</th><th class="num">Preț (lei)</th><th>Rol</th></tr></thead><tbody>${sw.map(r => { const a = byK[r.alt]; return `<tr><td class="im">${ppic(r)}</td><td class="cd"><b>${esc(r.c)}</b><small>${esc(r.fam)}</small></td><td class="mt">${esc(r.lc.join(', '))}</td><td class="im">${ppic(a)}</td><td class="cd"><b>${esc(a.c)}</b><small>${esc(a.n)}</small></td><td class="mt">${esc(dim(r))} → ${esc(dim(a))}</td><td class="num">${lei(price(a))}${Math.abs((a.p || 0) - (r.p || 0)) > .01 ? `<br><del>${lei(r.p)}</del>` : ''}</td><td><span class="tag ${role(a) === 'vedeta' ? 'ved' : ''}">${ROLES[role(a)]}</span></td></tr>`; }).join('')}</tbody></table></div>${stay.length ? `<p class="sm" style="margin-top:12px"><b>Rămân, fără geamăn apropiat (${stay.length}):</b> ${stay.map(r => esc(r.c) + ' (' + esc(r.lc.join(', ')) + ')').join(', ')}. Stau pe site la prețul clasei, fără reducere sub Dedeman.</p>` : ''}</section>`;
}
function alignHtml() {
  const L = rows.filter(r => kept(r) && r.z === 'Exterior' && !r.use).map(r => ({r, a: align(r)})).filter(x => x.a[1] !== 'fara').sort((x, y) => x.r.fam.localeCompare(y.r.fam) || x.r.rk - y.r.rk);
  const ST = {aliniat: ['Aliniat', 'ok'], prag: ['Oprit la pragul de marjă', 'mid'], sub: ['Deja sub concurență', '']};
  const n = s => L.filter(x => x.a[1] === s).length, down = L.filter(x => x.a[0] < x.r.p - .01);
  const avg = down.length ? down.reduce((s, x) => s + (1 - x.a[0] / x.r.p), 0) / down.length : 0;
  const nofx = rows.filter(r => kept(r) && r.z === 'Exterior' && !r.use && align(r)[1] === 'fara');
  return `<section class="blk"><h3>Ce schimbăm la preț (${down.length})</h3><p class="sm">${n('aliniat')} coduri aliniate, ${n('prag')} oprite la pragul de marjă, ${n('sub')} deja la nivelul concurenței sau sub (rămân cum sunt). Scăderea medie: ${Math.round(avg * 100)}%. Prețul concurenței e adus la lungimea codului nostru.</p><div class="scroll"><table class="cmpx"><thead><tr><th></th><th>Cod</th><th>Familie</th><th class="num">Preț P2</th><th>Reper concurență</th><th class="num">Preț P3</th><th class="num">Schimbare</th><th>Stare</th></tr></thead><tbody>${L.map(({r, a}) => `<tr><td class="im">${ppic(r)}</td><td class="cd"><b>${esc(r.n)}</b><small>${esc(r.c)}${r.w && r.d ? ` · ${r.w} × ${r.d} mm` : ''}</small></td><td class="sm">${esc(r.fam)}</td><td class="num">${lei(r.p)}</td><td class="cx">${esc(refTxt(r))}</td><td class="num"><b>${lei(price(r))}</b></td><td class="num dp">${Math.abs(price(r) - r.p) > .01 ? pct(price(r) / r.p - 1) : '—'}</td><td class="v"><span class="${ST[a[1]][1]}">${ST[a[1]][0]}</span></td></tr>`).join('')}</tbody></table></div>${nofx.length ? `<p class="sm" style="margin-top:12px"><b>Fără produs similar (${nofx.length}), prețul rămâne:</b> ${nofx.map(r => esc(r.c)).join(', ')}.</p>` : ''}</section>`;
}
function propHtml(standalone) {
  const P2 = MODE === 2 || MODE === 4, P3 = MODE === 4, ro = standalone || P2;
  const K = rows.filter(kept), ext = K.filter(r => r.z === 'Exterior').length, news = K.filter(r => role(r) === 'nou');
  const groups = {}, gone = {};
  for (const r of K) (groups[r.z + ' · ' + r.fam] ||= []).push(r);
  for (const r of rows.filter(r => !kept(r))) (gone[r.z + ' · ' + r.fam] ||= []).push(r);
  const win = Object.entries(kits).filter(([kid]) => kid !== 'montaj');
  const m = mont(), [mf, mp] = montajPrice(), fid = g => 'pf-' + g.replace(/[^A-Za-z0-9]+/g, '-');
  const ved = K.find(r => role(r) === 'vedeta' && r.z === 'Exterior' && r.ded && r.p && price(r) < r.p);
  const fams = Object.keys(groups).sort();
  return `<div class="phd"><div class="pw" style="padding-bottom:0">
    <h2>${P3 ? 'Propunerea 3: prețuri aliniate la concurență' : P2 ? 'Propunerea 2: fără codurile din lanțuri' : 'Propunere listare decoflairhub.ro'}</h2>
    ${P3 ? `<p>Lista din propunerea 2 (fără codurile din lanțuri), cu prețurile de exterior coborâte la nivelul produsului similar de la Freshouse sau Fabrica de Profile: ${set.cref === 'med' ? 'media celor doi' : 'cel mai ieftin dintre cei doi'}${set.cprem ? `, ${set.cprem > 0 ? '+' : ''}${set.cprem}%` : ''}, cu terminația ,90. Prețul nu urcă acolo unde suntem deja sub concurență și nu coboară sub pragul de marjă. Interiorul rămâne ca în propunerea 1 (Noël &amp; Marquet neatins). Situația din ${new Date().toLocaleDateString('ro-RO')}.</p>` : P2 ? `<p>Aceeași listă ca propunerea 1, dar codurile de exterior pe care le vând Hornbach, Brico Dépôt sau Dedeman sunt înlocuite cu un cod geamăn din aceeași familie, cu dimensiuni apropiate și din aceeași clasă de preț, pe care lanțurile nu îl au. Așa clientul nu poate compara direct prețul cu raftul lor, iar noi nu mai coborâm prețul ca să ne aliniem. Topul de vânzări (2025 + 2026 la zi) decide ce intră; prețurile rămân pe clase. Situația din ${new Date().toLocaleDateString('ro-RO')}.</p>` : `<p>Ce punem pe site și la ce preț, ca să verificați. Ideea: un site curat, pentru prima alegere a clientului. Din fiecare familie intră ce se vinde, plus câteva vedete de preț și kituri pentru fereastră. Corecturile se fac în foaia „Decizie decoflairhub.ro”; pagina aceasta se reface singură. Situația din ${new Date().toLocaleDateString('ro-RO')}.</p>`}
    ${standalone ? '' : P2 ? `<div class="pbtn">${P3 ? `<label class="p3s">Reper <select data-p3="cref"><option value="min"${set.cref !== 'med' ? ' selected' : ''}>cel mai ieftin similar</option><option value="med"${set.cref === 'med' ? ' selected' : ''}>media celor doi</option></select></label><label class="p3s">Față de reper <input type="number" step="1" min="-20" max="30" data-p3="cprem" value="${set.cprem || 0}"> %</label>` : ''}<button type="button" id="pApply" class="pri">Aplică propunerea ${P3 ? 3 : 2} în foaia de decizie</button><button type="button" id="pDl">Descarcă pagina pentru colegi (HTML)</button><button type="button" id="pGo">Deschide foaia de decizie</button></div>` : '<div class="pbtn"><button type="button" data-pa="add" class="pri">+ Adaugă produs</button><button type="button" id="pDl">Descarcă pagina pentru colegi (HTML)</button><button type="button" id="pGo">Deschide foaia de decizie</button></div>'}
    <div class="pstats"><div><b>${K.length}</b><span>coduri listate</span></div><div><b>${ext}</b><span>exterior</span></div><div><b>${K.length - ext}</b><span>interior</span></div><div><b>${K.filter(r => role(r) === 'vedeta').length}</b><span>vedete de preț</span></div><div><b>${news.length}</b><span>produse noi</span></div><div><b>${rows.length - K.length}</b><span>coduri scoase</span></div><div><b>${win.length + 1}</b><span>kituri (montaj + fereastră)</span></div></div></div></div>
  <div class="pw">
  ${P3 ? alignHtml() : ''}
  ${P2 ? swapsHtml() : ''}
  ${P2 ? '' : (() => { const C = changes(); return C.length ? `<section class="blk"><h3>Modificări propuse (${C.length})</h3><ul class="pchg">${C.map(c => `<li><span>${esc(c.t)}</span>${standalone ? '' : `<button type="button" data-pundo ${c.nid ? `data-nid="${esc(c.nid)}"` : `data-k="${esc(c.k)}"`}>Anulează</button>`}</li>`).join('')}</ul></section>` : (standalone ? '' : '<section class="blk"><p class="sm">Pe fiecare rând: <b>Preț</b>, <b>Înlocuiește</b> sau <b>Scoate</b>. Sub fiecare familie: <b>+ Adaugă</b> (un cod scos sau un produs nou). Modificările se salvează în cont și apar aici, cu buton de anulare.</p></section>'); })()}
  <section class="blk"><div class="check"><h3>Ce vă rugăm să verificați</h3><ol>
    ${P3 ? `<li><b>Prețurile aliniate.</b> Fiecare cod de exterior cu produs similar coboară la prețul acelui produs (tabelul „Ce schimbăm la preț”). Profilul și finisajul diferă de la un producător la altul: comparația e corectă ca dimensiuni?</li><li><b>Codurile oprite la pragul de marjă</b> rămân peste concurență. Le păstrăm așa sau le scoatem din listă?</li>` : ''}
    ${P2 ? `<li><b>Gemenii propuși.</b> Pentru fiecare cod scos, geamănul are aceeași funcție și dimensiuni apropiate (tabelul de mai sus). Se potrivesc ca aspect și ca stoc?</li><li><b>Codurile fără geamăn</b> rămân pe site la prețul clasei, fără reducere sub Dedeman. E acceptabil?</li>` : `<li><b>Prețul vedetelor de exterior.</b> Codurile care se vând și la Dedeman au prețul aliniat cu Dedeman, cu terminație ,90${ved ? `. Exemplu: ${esc(ved.n)} (${esc(ved.c)}) la ${lei(price(ved))} lei în loc de ${lei(ved.p)}` : ''}. Nu coborâm sub Dedeman, ca să nu intrăm în conflict cu lanțurile DIY. E bine așa?</li>`}
    ${news.length ? `<li><b>Produsele noi</b> (${news.map(r => esc(r.n)).join(', ')}): preț calculat, de verificat la fabricadeprofile.ro; dimensiunile SIDING PANEL 1 sunt de confirmat.</li>` : ''}
    <li><b>Kitul de montaj exterior</b> (${MONTAJ.map(([k]) => esc(k) + ' × ' + (m.q?.[k] ?? 1)).join(', ')}): cantitățile ajung pentru o fereastră?</li>
    <li><b>Codurile scoase</b> din fiecare familie (lista e sub fiecare tabel): lipsește ceva ce clienții cer des?</li>
    <li><b>Domostyl</b> rămâne cu adezivul recomandat de producător, nu cu kitul ADRo. Corect?</li></ol></div></section>
  <section class="blk"><h3>Regulile</h3><div class="rules">
    <div class="card"><h4>Ce intră</h4><ul><li>În fiecare familie, codurile se ordonează după vânzări (2025 + 2026 la zi, toate canalele).</li><li>Primele ${set.ved} sunt vedete de preț, apoi best-selleri până la numărul de coduri stabilit pentru familie. Restul nu intră.</li>${P2 ? '<li><b>Propunerea 2:</b> codurile de exterior care sunt la Hornbach, Brico Dépôt sau Dedeman se înlocuiesc cu geamănul lor fără lanț; rolul (vedetă / best-seller) trece la geamăn.</li>' : ''}<li>Intră mereu: NCL113, NCL114, FUGA PANEL 1 de 4 cm, produsele noi de 3 cm, kitul de montaj și adezivii de interior.</li></ul></div>
    <div class="card"><h4>Montaj</h4><ul><li><b>Exterior:</b> kit ADRo: ADRo-Fix (lipire), ADRo-Kit A+B (îmbinare), ADRo-Quartz (finisare). Doar pentru exterior.</li><li><b>ADRo-EPS:</b> doar interior, doar baghetele LX (Dynamic).</li><li><b>Interior Noël &amp; Marquet:</b> Adefix (lipire) + Adefix Plus (îmbinare).</li></ul></div>
    <div class="card"><h4>Prețuri</h4><ul><li>Exterior: prețul clasei de dimensiune; vedetele aliniate la Dedeman${set.diy ? ` (${set.diy > 0 ? '+' : ''}${set.diy}%)` : ''}, cu prag de marjă.</li><li>Interior Noël &amp; Marquet (Arstyl, Wallstyl, Nomastyl, Domostyl): prețul de listă, nu se modifică.</li><li>Celelalte vedete de interior: doar discount (${set.disc}%, maximum 20%).</li></ul></div></div></section>
  ${news.length ? `<section class="blk"><h3>Produse noi</h3><div class="kits">${news.map(r => `<div class="kit"><div class="pair">${ppic(r)}</div><p><b>${esc(r.n)}</b><br>${esc(r.nm)}</p><p class="price"><b>${lei(price(r))} lei</b></p><p class="sm">${esc(r.calc || '')}</p><p class="sm">${esc(r.ref || '')}</p></div>`).join('')}</div></section>` : ''}
  <section class="blk"><h3>Kituri</h3><div class="kits">
    <div class="kit"><h4>Kit montaj exterior ADRo</h4><ul class="sm" style="padding-left:18px;margin:0">${MONTAJ.map(([k, u]) => `<li><b>${esc(k)}</b> · ${u} · ${m.q?.[k] ?? 1} buc. × ${lei(price(byK[k]))} lei</li>`).join('')}</ul><p class="price"><del>${lei(mf)} lei</del> <b>${lei(mp)} lei</b> <span class="sm">−${m.disc ?? 10}%</span></p></div>
    ${win.map(([, k]) => { const a = byK[k.a], s = byK[k.s], [full, promo] = kitPrice(k); return `<div class="kit"><div class="pair">${ppic(a)}${ppic(s)}</div><p><b>${k.qa ?? 3} × ${esc(a?.n || '')}</b> (${esc(a?.c || '')}) + <b>${k.qs ?? 1} × ${esc(s?.n || '')}</b> (${esc(s?.c || '')})${k.m === false ? '' : ' + kit montaj'}</p><p class="price"><del>${lei(full)} lei</del> <b>${lei(promo)} lei</b> <span class="sm">−${k.disc ?? set.kdisc}% la profile</span></p></div>`; }).join('')}
    </div><p class="sm">Kit fereastră: 3 ancadramente pe trei laturi + 1 solbanc jos, cu preț de pachet. Avantajul față de raftul DIY vine din pachet, nu din prețul pe bucată.</p></section>
  <section class="blk"><h3>Listarea pe familii</h3><nav class="toc" aria-label="Familii">${fams.map(g => `<button type="button" data-pjump="${fid(g)}">${esc(g)} <b>${groups[g].length}</b></button>`).join('')}</nav>
  ${fams.map(g => { const L = groups[g].sort((a, b) => (a.nou || 0) - (b.nou || 0) || a.rk - b.rk), G = (gone[g] || []).sort((a, b) => a.rk - b.rk);
    return `<section class="fam" id="${fid(g)}"><h4>${esc(g)} <span>${L.length} coduri listate${G.length ? ' · ' + G.length + ' scoase' : ''}</span>${ro ? '' : `<button type="button" class="padd" data-pa="add" data-fam="${esc(L[0].z + '|' + L[0].fam)}">+ Adaugă</button>`}</h4><div class="scroll"><table><thead><tr><th></th><th>Cod</th><th>Produs</th><th>Rol</th><th class="num">Preț final (lei, cu TVA)</th><th>Montaj</th><th>${P3 ? 'Reper concurență' : P2 ? 'În lanțuri' : 'La Dedeman'}</th><th>De ce</th>${ro ? '' : '<th>Modifică</th>'}</tr></thead><tbody>${L.map(r => {
      const pr = price(r), ro = role(r);
      return `<tr><td class="im">${ppic(r)}</td><td class="cd"><b>${esc(r.n)}</b><small>${esc(r.c)}</small></td><td class="nm">${esc(r.h1 || r.nm)}</td><td><span class="tag ${ro === 'vedeta' ? 'ved' : ro === 'nou' ? 'new' : ''}">${ROLES[ro]}</span>${r.nmc ? ' <span class="tag nmc">N&amp;M · preț fix</span>' : ''}</td><td class="num"><b>${lei(pr)}</b>${r.p && pr && Math.abs(r.p - pr) > .01 ? `<br><del>${lei(r.p)}</del>` : ''}</td><td class="mt">${esc(r.mt || r.use || '')}</td><td class="mt">${P3 ? esc(r.z === 'Exterior' ? refTxt(r) : '') : P2 ? esc((r.lc || []).join(', ')) : r.ded ? 'Dedeman ' + lei(r.ded[0]) : ''}</td><td class="why">${esc(pwhy(r))}</td>${ro ? '' : `<td class="pacts"><button type="button" data-pa="pret" data-k="${esc(r.k)}">Preț</button><button type="button" data-pa="inloc" data-k="${esc(r.k)}">Înlocuiește</button><button type="button" data-pa="scoate" data-k="${esc(r.k)}">Scoate</button></td>`}</tr>`;
    }).join('')}</tbody></table></div>${G.length ? `<details><summary>Ce scoatem (${G.length})</summary><p class="gone">${ro ? G.map(x => esc(x.n + ' (' + x.c + ')')).join(', ') : G.map(x => `<button type="button" class="pre" data-pre="${esc(x.k)}" title="Pune înapoi în listă">+ ${esc(x.n)} (${esc(x.c)})</button>`).join(' ')}</p></details>` : ''}</section>`; }).join('')}</section>
  <p class="foot">Prețuri în lei, cu TVA. Despre vânzări pagina arată doar locul în familie și ponderea; valorile, costurile și marjele rămân în foaia de decizie. Coloana „La Dedeman” e prețul public de pe dedeman.ro.</p></div>`;
}

/* —— „Concurență exterior”: propunerile 1 și 2 față de produse similare de la Freshouse și Fabrica de Profile —— */
const inMode = (m, f) => { const o = MODE; MODE = m; try { return f(); } finally { MODE = o; } };
const med = a => { const s = a.filter(x => x != null && isFinite(x)).sort((x, y) => x - y); return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null; };
const pct = x => x == null ? '—' : (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(Math.round(x * 100)) + '%';
function verdict(x) {
  if (x == null) return ['', 'fără reper'];
  if (x <= -0.05) return ['ok', 'Sub concurență'];
  if (x <= 0.10) return ['ok', 'Aliniat'];
  if (x <= 0.30) return ['mid', 'Peste piață'];
  return ['hi', 'Mult peste: de revăzut'];
}
function concData() {
  const ext = r => r.z === 'Exterior' && !r.use && !r.nou;
  const p1 = new Map(inMode(1, () => rows.filter(r => ext(r) && kept(r)).map(r => [r.k, price(r)])));
  const p2 = new Map(inMode(2, () => rows.filter(r => ext(r) && kept(r)).map(r => [r.k, price(r)])));
  const all = rows.filter(r => p1.has(r.k) || p2.has(r.k)).sort((a, b) => a.fam.localeCompare(b.fam) || a.rk - b.rk);
  return all.map(r => {
    const our = p2.get(r.k) ?? p1.get(r.k), fh = r.cc?.fh, fp = r.cc?.fp;
    const ok = o => o?.eq && o.sc <= 0.3 ? o.eq : null;  // asemănare slabă: se arată, dar nu intră în diferențe și medii
    const dfh = ok(fh) ? our / fh.eq - 1 : null, dfp = ok(fp) ? our / fp.eq - 1 : null;
    const refs = [ok(fh), ok(fp)].filter(Boolean), ref = refs.length ? Math.min(...refs) : null;
    return {r, in1: p1.has(r.k), in2: p2.has(r.k), pr1: p1.get(r.k), pr2: p2.get(r.k), our, fh, fp, dfh, dfp, dref: ref ? our / ref - 1 : null};
  });
}
const CCSS = `
.propv .cmpx td.v span{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;white-space:nowrap;background:var(--sand)}
.propv .cmpx td.v span.ok{background:light-dark(#dff3e4,#16301d);color:light-dark(#1d6b35,#8fd6a5)}
.propv .cmpx td.v span.mid{background:light-dark(#fdf0d5,#33280f);color:light-dark(#8a5a00,#f2c46b)}
.propv .cmpx td.v span.hi{background:light-dark(#fde2dc,#3a1a14);color:light-dark(#b42318,#ff9c8a)}
.propv .cmpx .cx small{display:block;color:var(--mute);font-size:12px}.propv .cmpx .cx a{color:var(--pick)}
.propv .cmpx .dp{font-weight:600}.propv .p3s{display:flex;align-items:center;gap:6px;font-size:14px;font-weight:600}.propv .p3s select,.propv .p3s input{min-height:38px;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);font:14px Inter}.propv .p3s input{width:64px}.propv .in12{white-space:nowrap}`;
function concHtml(standalone) {
  const D = concData(), C = window.__CONC_META || {}, withRef = D.filter(x => x.dref != null);
  const fams = [...new Set(D.map(x => x.r.fam))];
  const dimTxt = (w, d, L) => (w && d ? `${w} × ${d}` : '') + (L ? ` × ${L}` : '') + (w && d ? ' mm' : '');
  const cx = (o, L) => o ? `<b>${esc(o.c)}</b> · ${lei(o.p)} lei<small>${esc(dimTxt(o.w, o.d, o.L))}${o.L && L && o.L !== L ? ` · pe ${L / 1000} m: ${lei(o.eq)} lei` : ''}${o.eq == null ? ' · lungime neconfirmată, fără comparație' : ''}${o.sc > 0.3 ? ' · asemănare slabă, nu intră în comparație' : ''}</small>` : '<span class="sm">—</span>';
  const sumRow = (lab, L) => { const a = L.filter(x => x.in1), b = L.filter(x => x.in2);
    return `<tr><td><b>${esc(lab)}</b></td><td class="num">${L.filter(x => x.dref != null).length} / ${L.length}</td><td class="num dp">${pct(med(a.map(x => x.dfh)))}</td><td class="num dp">${pct(med(a.map(x => x.dfp)))}</td><td class="num dp">${pct(med(b.map(x => x.dfh)))}</td><td class="num dp">${pct(med(b.map(x => x.dfp)))}</td><td class="num">${b.filter(x => x.dref != null && x.dref > 0.3).length}</td></tr>`; };
  const hi = withRef.filter(x => x.dref > 0.3).sort((a, b) => b.dref - a.dref);
  const nores = D.filter(x => !x.fh && !x.fp);
  return `<div class="phd"><div class="pw" style="padding-bottom:0">
    <h2>Concurență exterior: propunerile 1 și 2</h2>
    <p>Pentru fiecare cod de exterior din propunerea 1 sau 2, cel mai apropiat produs ca formă și dimensiuni de la <b>Freshouse</b> și de la <b>Fabrica de Profile</b>. Prețul lor e adus la lungimea codului nostru (de exemplu, un colțar de 0,5 m e dublat pentru 1 m). Diferența arată cu cât e prețul nostru peste (+) sau sub (−) al lor. Prețuri cu TVA.</p>
    ${standalone ? '' : '<div class="pbtn"><button type="button" id="pDl">Descarcă pagina (HTML)</button><button type="button" id="pGo">Deschide foaia de decizie</button></div>'}
    <div class="pstats"><div><b>${D.length}</b><span>coduri de exterior în P1 sau P2</span></div><div><b>${withRef.length}</b><span>cu produs similar</span></div><div><b>${pct(med(D.filter(x => x.in1).map(x => x.dfh)))}</b><span>P1 față de Freshouse (mediană)</span></div><div><b>${pct(med(D.filter(x => x.in1).map(x => x.dfp)))}</b><span>P1 față de Fabrica de Profile</span></div><div><b>${pct(med(D.filter(x => x.in2).map(x => x.dfh)))}</b><span>P2 față de Freshouse</span></div><div><b>${pct(med(D.filter(x => x.in2).map(x => x.dfp)))}</b><span>P2 față de Fabrica de Profile</span></div></div></div></div>
  <div class="pw">
  <section class="blk"><h3>Pe familii</h3><div class="scroll"><table><thead><tr><th>Familie</th><th class="num">Cu reper</th><th class="num">P1 vs Freshouse</th><th class="num">P1 vs Fabrica de Profile</th><th class="num">P2 vs Freshouse</th><th class="num">P2 vs Fabrica de Profile</th><th class="num">P2: coduri cu peste +30%</th></tr></thead><tbody>${fams.map(f => sumRow(f, D.filter(x => x.r.fam === f))).join('')}${sumRow('Total exterior', D)}</tbody></table></div><p class="sm">Mediana diferenței pe codurile care au reper. „Cu reper”: câte coduri au un produs similar la cel puțin unul dintre cei doi.</p></section>
  ${hi.length ? `<section class="blk"><div class="check"><h3>De discutat</h3><ol>${hi.slice(0, 12).map(x => `<li><b>${esc(x.r.n)}</b> (${esc(x.r.c)}, ${esc(x.r.fam)}): ${lei(x.our)} lei, cu ${pct(x.dref)} peste cel mai ieftin similar${x.dfp != null && (x.dfh == null || x.fp.eq <= x.fh.eq) ? ` (Fabrica de Profile ${esc(x.fp.c)}, ${lei(x.fp.eq)} lei)` : x.fh ? ` (Freshouse ${esc(x.fh.c)}, ${lei(x.fh.eq)} lei)` : ''}.</li>`).join('')}</ol>${hi.length > 12 ? `<p class="sm">Și încă ${hi.length - 12} coduri, în tabelele de mai jos.</p>` : ''}</div></section>` : ''}
  <section class="blk"><h3>Cod cu cod</h3>
  ${fams.map(f => { const L = D.filter(x => x.r.fam === f); return `<section class="fam"><h4>${esc(f)} <span>${L.length} coduri</span></h4><div class="scroll"><table class="cmpx"><thead><tr><th></th><th>Cod</th><th>În</th><th class="num">Preț P1</th><th class="num">Preț P2</th><th>Freshouse similar</th><th class="num">Dif.</th><th>Fabrica de Profile similar</th><th class="num">Dif.</th><th>Verdict</th></tr></thead><tbody>${L.map(x => { const [vc, vt] = verdict(x.dref), r = x.r;
      return `<tr><td class="im">${ppic(r)}</td><td class="cd"><b>${esc(r.n)}</b><small>${esc(r.c)} · ${esc(dimTxt(r.w, r.d, r.ccL))}</small></td><td class="in12">${x.in1 ? '<span class="tag">P1</span> ' : ''}${x.in2 ? `<span class="tag ${x.in1 ? '' : 'new'}">P2</span>` : ''}${ALTOF[r.k] && x.in2 && !x.in1 ? `<br><span class="sm">în locul ${esc(byK[ALTOF[r.k]]?.c || '')}</span>` : ''}</td><td class="num">${x.in1 ? lei(x.pr1) : '—'}</td><td class="num">${x.in2 ? lei(x.pr2) : '—'}</td><td class="cx">${cx(x.fh, r.ccL)}</td><td class="num dp">${pct(x.dfh)}</td><td class="cx">${cx(x.fp, r.ccL)}</td><td class="num dp">${pct(x.dfp)}</td><td class="v"><span class="${vc}">${vt}</span></td></tr>`; }).join('')}</tbody></table></div></section>`; }).join('')}</section>
  ${nores.length ? `<section class="blk"><h3>Fără produs similar (${nores.length})</h3><p class="sm">${nores.map(x => esc(x.r.n + ' (' + x.r.c + ')')).join(', ')}. Coloane, capace de gard, ornamente și scule nu au echivalent comparabil în datele adunate; la Freshouse, brâurile, cheile de boltă și pilaștrii n-au putut fi citiți.</p></section>` : ''}
  <section class="blk"><h3>Surse și limite</h3><ul class="sm">${Object.values(C).map(s => `<li><b>${esc(s.nume)}</b> (<a href="${esc(s.site)}" target="_blank" rel="noopener">${esc(s.site.replace('https://', ''))}</a>), ${esc(s.data)}: ${esc(s.metoda)}.</li>`).join('')}<li>Asemănarea e după familie și dimensiuni (lățime, adâncime); profilul, materialul și finisajul pot diferi. „Asemănare slabă” = dimensiuni prea departe (scor peste 0,3); produsul se arată, dar nu intră în diferențe și mediane.</li><li>La Freshouse, cornișele, colțarele, consolele și panourile sunt citite doar de pe prima pagină a categoriei.</li><li>Fabrica de Profile: la panouri (termosistem) lungimea nu e confirmată, așa că nu intră în comparație.</li></ul></section>
  <p class="foot">Pagina arată doar prețuri publice; nu conține vânzări, costuri sau marje.</p></div>`;
}
function renderProp() {
  const el = document.getElementById('propv'); if (!el) return;
  const y = el.scrollTop; el.innerHTML = MODE === 3 ? concHtml(false) : propHtml(false); el.scrollTop = y;
}
function propShell() {
  const el = document.getElementById('propv');
  if (el.dataset.ready) return;
  el.dataset.ready = '1';
  const st = document.createElement('style'); st.textContent = PCSS + CCSS; document.head.append(st);
  el.addEventListener('change', e => {
    const f = e.target.dataset?.p3; if (!f) return;
    set[f] = f === 'cprem' ? Math.max(-20, Math.min(30, Number(e.target.value) || 0)) : e.target.value;
    save('stare/decizie', set); renderProp();
  });
  el.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.pjump) return document.getElementById(b.dataset.pjump)?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    if (b.id === 'pGo') return document.querySelector('[data-v="dec"]')?.click();
    if (b.id === 'pApply') {
      const L = rows.filter(r => r.lc && r.alt && byK[r.alt] && role1(r) !== 'scoate' && !r.use);
      const P3 = MODE === 4, PL = P3 ? rows.filter(r => kept(r) && r.z === 'Exterior' && !r.use && dec[r.k]?.p == null).map(r => [r, align(r)]).filter(([r, a]) => a[0] < r.p - .01) : [];
      if (b.dataset.sure !== '1') { b.dataset.sure = '1'; b.textContent = `Sigur? Apasă din nou: ${L.length} coduri înlocuite${P3 ? `, ${PL.length} prețuri aliniate` : ''} în foaia de decizie`; return; }
      for (const r of L) {
        const a = byK[r.alt], ra = role(a);
        setDec(a.k, {r: ra, note: `Propunerea 2: înlocuiește ${r.c} (la ${r.lc.join(', ')})`, keepR: 1});
        setDec(r.k, {r: 'scoate', note: `Propunerea 2: e la ${r.lc.join(', ')}; înlocuit cu ${a.c}`, keepR: 1});
      }
      for (const r of rows.filter(r => r.lc && !r.alt && role1(r) === 'vedeta')) setDec(r.k, {r: 'bs', note: `Propunerea 2: e la ${r.lc.join(', ')}, fără geamăn; fără aliniere la Dedeman`, keepR: 1});
      for (const [kid, k] of Object.entries(kits)) { if (kid === 'montaj') continue; const na = sub(k.a), ns = sub(k.s); if (na !== k.a || ns !== k.s) { kits[kid] = {...k, a: na, s: ns}; save(kitPath(kid), kits[kid]); } }
      for (const [r, a] of PL) setDec(r.k, {p: a[0], note: [dec[r.k]?.note, `Propunerea 3: ${a[1] === 'prag' ? 'spre concurență, oprit la pragul de marjă' : 'aliniat la concurență'} (${refTxt(r)})`].filter(Boolean).join('; '), keepR: 1});
      MODE = 1; document.querySelector('[data-v="prop"]')?.click(); return toastP(P3 ? `Propunerea 3 a fost aplicată: ${L.length} coduri înlocuite, ${PL.length} prețuri aliniate` : `Propunerea 2 a fost aplicată: ${L.length} coduri înlocuite`);
    }
    if (b.dataset.pa) return openAct(b.dataset.pa, b.dataset.k, b.dataset.fam);
    if (b.dataset.pre) { setDec(b.dataset.pre, {r: 'bs', note: 'Pus înapoi în propunere', keepR: 1}); rerender(); return toastP(byK[b.dataset.pre].n + ' e din nou în listă'); }
    if ('pundo' in b.dataset) return undo(b);
    if (b.id === 'pDl') {
      const css = PCSS + CCSS;
      const page = `<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${MODE === 4 ? 'Propunerea 3: prețuri aliniate la concurență' : MODE === 3 ? 'Concurență exterior: propunerile 1 și 2' : MODE === 2 ? 'Propunerea 2: fără codurile din lanțuri' : 'Propunere listare decoflairhub.ro'}</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet"><style>:root{color-scheme:light dark;--bg:light-dark(#fff,#141414);--ink:light-dark(#1d1d1b,#ecebe6);--mute:light-dark(#66645e,#a6a39a);--line:light-dark(#e4e0d7,#30302e);--sand:light-dark(#efe4cf,#2a251c);--pick:light-dark(#1b4f8a,#86b6ef);--pickbg:light-dark(#e6eef8,#18293d)}*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}h2,h3,h4{font-family:Archivo,Inter,sans-serif;letter-spacing:-.02em;line-height:1.15;margin:0}${css}</style></head><body><div class="propv">${(MODE === 3 ? concHtml(true) : propHtml(true)).replace(/<button type="button" data-pjump="([^"]+)">/g, '<a href="#$1" style="border:1px solid var(--line);border-radius:99px;padding:4px 12px;font-size:14px;text-decoration:none;color:var(--ink)">').replace(/<\/b><\/button>/g, '</b></a>')}</div></body></html>`;
      return saveFile(MODE === 4 ? 'propunere-3-preturi-concurenta-decoflairhub.html' : MODE === 3 ? 'concurenta-exterior-decoflairhub.html' : MODE === 2 ? 'propunere-2-fara-lanturi-decoflairhub.html' : 'propunere-listare-decoflairhub.html', page, 'text/html');
    }
  });
}
function load() {
  return loaded ||= Promise.all([fetch('decizie.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }), fetch('decizie-poze.json').then(r => r.json()).catch(() => ({}))])
    .then(([d, p]) => {
      rows = d.rows; lant = d.lant || {}; pics = p; window.__CONC_META = d.conc || {};
      const seen = {};
      for (const r of rows) if (r.alt) ALTOF[r.alt] = r.k;
      for (const r of [...rows].sort((a, b) => a.rk - b.rk)) { byK[r.k] = r; const f = r.z + r.fam; if (r.fx) NFX[f] = (NFX[f] || 0) + 1; else r.rk2 = seen[f] = (seen[f] || 0) + 1; }
      try { const L = JSON.parse(localStorage.getItem(LK) || 'null'); if (L) { dec = L.dec || {}; kits = L.kits || {}; noi = L.noi || {}; set = {...structuredClone(DEF), ...(L.set || {}), quota: {...(L.set?.quota || {})}}; } } catch {}
      if (window.__DECIZIE_KITURI && !Object.keys(kits).length) kits = structuredClone(window.__DECIZIE_KITURI);
      applyNoi();
      connect();
    })
    .catch(() => { $('#dzBody').innerHTML = '<p class="dz-note">Foaia de decizie are vânzări și costuri, așa că se deschide doar în aplicația privată din Claude, nu în varianta HTML de trimis.</p>'; status(' '); });
}
window.decizie = {
  show() { MODE = 1; shell(); status(); load().then(() => { if (rows.length) render(); }); },
  render() { rerender(); },
  showProp(m) {
    MODE = [2, 3, 4].includes(m) ? m : 1;
    shell(); propShell();
    const el = document.getElementById('propv');
    if (!rows.length) el.innerHTML = '<p class="note" style="padding:20px">Se încarcă propunerea…</p>';
    load().then(() => { if (rows.length) renderProp(); else el.innerHTML = '<p class="note" style="padding:20px">Propunerea se deschide doar în aplicația privată din Claude.</p>'; });
  },
};
if (vis()) window.decizie.show();
if (visP()) window.decizie.showProp();
})();
