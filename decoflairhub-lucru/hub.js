const $ = id => document.getElementById(id);
const zones = ["exterior", "interior"];
const tabs = ["calculator", ...zones, "comparator"];
const tabLinks = [...document.querySelectorAll("nav a")];
const money = new Intl.NumberFormat("ro-RO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const percent = new Intl.NumberFormat("ro-RO", { style: "percent", signDisplay: "exceptZero", maximumFractionDigits: 0 });
const format = (number, formatter = money) => Number.isFinite(number) ? formatter.format(number) : "—";
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
})[char]);
const safeLink = value => typeof value === "string" && value.startsWith("https://");
const image = value => safeLink(value) ? `<img loading="lazy" src="${escapeHTML(value)}" alt="">` : "";

let active;
let transfer = [];
let timer;
function route() {
  const section = location.hash.slice(1);
  active = tabs.includes(section) ? section : "calculator";
  for (const id of tabs) $(id === "comparator" ? "cmp" : id).hidden = active !== id;
  for (const link of tabLinks) {
    if (link.hash === "#" + active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  $("calc-note").hidden = active !== "calculator";
  if (active === "calculator" && !$("calculator").hasAttribute("src")) $("calculator").src = $("calculator").dataset.src;
  if (active === "comparator") render();
}

function open(section) {
  if (location.hash !== "#" + section) location.hash = section;
  route();
}
window.addEventListener("hashchange", route);
window.listareStatus = (zone, text) => {
  const node = $("status-" + zone);
  if (node.textContent !== text) node.textContent = text;
};
window.listareChanged = () => {
  clearTimeout(timer);
  if (active === "comparator") timer = setTimeout(render, 100);
};
function transferNow() {
  const accept = $("calculator").contentWindow?.acceptCommercialProduct;
  if (accept) {
    for (const item of transfer) accept(item);
    transfer = [];
  }
}
window.addToOffer = item => {
  transfer.push(item);
  open("calculator");
  transferNow();
  $("calculator").focus();
};
$("calculator").addEventListener("load", transferNow);

function render() {
  const lists = zones.map(zone => ({ zone, rows: $(zone).contentWindow?.commercialRows?.() }));
  const rows = lists.flatMap(({ zone, rows }) => (rows || []).map(row => ({ ...row, zone })));
  const selectedZone = $("zone").value;
  const byZone = rows.filter(row => !selectedZone || row.zone === selectedZone);
  const families = [...new Set(byZone.map(row => row.family).filter(Boolean))].sort((a, b) => a.localeCompare(b, "ro"));
  const family = $("family").value;
  $("family").replaceChildren(new Option("Toate gamele", ""), ...families.map(name => new Option(name, name)));
  if (families.includes(family)) $("family").value = family;
  const query = $("q").value.trim().toLocaleLowerCase("ro");
  const order = ["scump", "ușor peste", "la Dedeman", "competitiv", "fără echivalent", "fără preț"];
  const matches = byZone.filter(row =>
    (!$("listed").checked || row.listed) && (!$("family").value || row.family === $("family").value) &&
    (!$("verdict").value || row.verdict === $("verdict").value) &&
    (!query || [row.code, row.newCode, row.name, row.match?.code].join(" ").toLocaleLowerCase("ro").includes(query))
  ).sort((a, b) => zones.indexOf(a.zone) - zones.indexOf(b.zone) ||
    (a.family || "").localeCompare(b.family || "", "ro") || order.indexOf(a.verdict) - order.indexOf(b.verdict) ||
    a.code.localeCompare(b.code, "ro", { numeric: true }));

  const ready = lists.every(list => list.rows);
  const count = ready ? `${matches.length} produse în rezultate` : "Se încarcă produsele…";
  if ($("count").textContent !== count) $("count").textContent = count;
  const focused = document.activeElement?.closest("#results [data-key]");
  const focusKey = focused && [focused.dataset.zone, focused.dataset.key];
  $("results").innerHTML = matches.map(row => {
    const verdictClass = ["scump", "competitiv"].includes(row.verdict) ? row.verdict : "";
    const matchName = escapeHTML(row.match?.code || "—");
    const match = safeLink(row.match?.url) ?
      `<a href="${escapeHTML(row.match.url)}" target="_blank" rel="noopener">${matchName}</a>` : matchName;
    return `<tr>
      <td><div class="product">${image(row.photo)}<div><button type="button" data-zone="${row.zone}" data-key="${escapeHTML(row.key)}">${escapeHTML(row.newCode)}</button><small>${escapeHTML(row.code)} · ${escapeHTML(row.name)}</small></div></div></td>
      <td>${row.zone === "exterior" ? "Exterior" : "Interior"}<small>${escapeHTML(row.family)}</small></td>
      <td class="number">${format(row.p)}</td><td class="number">${format(row.perMeter)}</td>
      <td><div class="product">${image(row.matchPhoto)}<div>${match}<small>${row.match ? format(row.match.p) + " lei / bară" : ""}</small></div></div></td>
      <td class="number">${format(row.match?.perMeter)}</td><td class="number">${format(row.gap, percent)}</td>
      <td><span class="badge ${verdictClass}">${escapeHTML(row.verdict)}</span></td><td class="number">${format(row.target)}</td>
    </tr>`;
  }).join("") || (ready ? '<tr><td colspan="9">Niciun produs pentru filtrele alese.</td></tr>' : "");
  if (focusKey) [...$("results").querySelectorAll("[data-key]")].find(button =>
    button.dataset.zone === focusKey[0] && button.dataset.key === focusKey[1])?.focus({ preventScroll: true });
}

for (const id of ["q", "zone", "family", "listed", "verdict"]) $(id).addEventListener(id === "q" ? "input" : "change", render);
$("results").addEventListener("click", event => {
  const button = event.target.closest("[data-key]");
  if (!button) return;
  const zone = button.dataset.zone;
  open(zone);
  $(zone).contentWindow.openCommercialProduct(button.dataset.key);
});
for (const zone of zones) $(zone).src = zone + "/";
route();
