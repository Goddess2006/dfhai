window.acceptCommercialProduct = function (item) {
  openTab("df");
  if (S.example) {
    S.lines = [];
    S.example = false;
  }
  const known = B.catalog.find(product => product.c === item.oldCode);
  const product = { ...known, c: item.code, n: item.title, p: item.price, u: known?.u || "buc" };
  const existing = S.lines.find(line => line.c === product.c && line.n === product.n && line.p === product.p);
  if (existing) existing.q = round2(existing.q + 1);
  else S.lines.push(lineFrom(product));
  renderAll();
  toast(product.c + " adăugat în oferta Deco&Flair");
};
