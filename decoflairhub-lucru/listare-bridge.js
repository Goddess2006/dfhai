let savedState;
let lastState = "";
let editable = false;
const syncWrite = window.syncListare("__ZONE__", applyShared, message => {
  const save = $("#save");
  save.textContent = message;
  window.parent.listareStatus?.("__ZONE__", message);
}, permission => {
  editable = permission;
  document.documentElement.toggleAttribute("data-editabil", permission);
  applyEditability(document);
  window.parent.listareAccess?.(permission);
});

function applyEditability(root) {
  for (const control of root.querySelectorAll("button[data-c], button[data-l]")) {
    control.disabled = !editable;
  }
}

function publishChanges() {
  window.parent.listareChanged?.();
}

function applyShared(next) {
  savedState = next;
  if (!D) return;
  const serialized = JSON.stringify(next);
  if (serialized === lastState) return;
  lastState = serialized;
  st = next;
  if ($("#pref") !== document.activeElement) $("#pref").value = st.prefix;
  if (vw === "cmp") renderCmp();
  else render();
  if (cur && !["cn", "nt", "pp"].includes(document.activeElement?.id)) sheet(cur);
  publishChanges();
}

function setIt(k, patch) {
  if (!editable) return;
  const product = st.it[k] ||= {};
  const rows = [];
  for (const [field, raw] of Object.entries(patch)) {
    const value = typeof raw === "string" ? raw.slice(0, field === "o" ? 4000 : 120) : raw;
    if (value == null || value === "") delete product[field];
    else product[field] = value;
    rows.push([k, field, product[field] ?? null]);
  }
  lastState = JSON.stringify(st);
  syncWrite(rows);
  publishChanges();
}

function persist() {
  if (!editable) return;
  lastState = JSON.stringify(st);
  syncWrite([["__setari", "prefix", st.prefix]]);
  publishChanges();
}

window.commercialRows = () => D?.items.filter(it => it.cmp).map(it => {
  const c = it.cmp;
  const match = c.same ? { ...c.same, cod: it.cod, sec: it.cod } :
    c.alt.find(other => other.cod === c.twin) || c.alt[0];
  const retailer = match && D.dedeman.find(other => other.sec === match.sec && other.cod === match.cod);
  const p = price(it);
  const perMeter = p && c.L > 0 ? p * 1000 / c.L : null;
  return { key: it.k, code: it.cod, newCode: nou(it), name: it.nume, listed: listed(it),
    family: FN[c.fam], p, perMeter, verdict: verd(it), target: c.tinta,
    photo: images.get(secImg(it.cod)?.f), matchPhoto: match && images.get(secImg(match.sec)?.f),
    match: match && { code: match.nume || match.cod, p: match.pret, perMeter: match.ml, url: retailer?.url || match.url },
    gap: perMeter && match?.ml ? perMeter / match.ml - 1 : null };
});

window.openCommercialProduct = key => {
  if (!I[key]) return;
  setView("lst");
  sheet(key);
  $("#close").focus();
};
