/* Căutare după cod în antetul site-ului: cod nou (DFA147), cod vechi (NA147), coduri de variantă sau denumire. */
(() => {
  const form = document.querySelector("[data-cod-search]");
  if (!form) return;
  const input = form.querySelector("input");
  const list = form.querySelector("[data-cod-results]");
  const base = document.body.dataset.base || "";
  const flat = value => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().replace(/[^a-z0-9]+/g, "");
  const words = value => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
  const lei = cents => cents ? (cents / 100).toLocaleString("ro-RO", { minimumFractionDigits: 2 }) + " lei" : "Preț la cerere";
  let found = [];
  let active = -1;

  function rank(product, query, text) {
    const codes = [product.sku, ...(product.codes || [])].map(flat);
    const short = codes.map(code => code.replace(/^df/, ""));
    if (codes.includes(query) || short.includes(query)) return 0;
    if (codes.some(code => code.startsWith(query)) || short.some(code => code.startsWith(query))) return 1;
    if (codes.some(code => code.includes(query))) return 2;
    if (text.split(/\s+/).filter(Boolean).every(word => words(product.name).includes(word))) return 3;
    return -1;
  }

  function search() {
    const text = words(input.value).trim();
    const query = flat(input.value);
    found = [];
    active = -1;
    if (query.length >= 2 && window.catalog) {
      found = window.catalog.map(product => [rank(product, query, text), product])
        .filter(([score]) => score >= 0)
        .sort((left, right) => left[0] - right[0] || left[1].sku.length - right[1].sku.length)
        .slice(0, 8).map(([, product]) => product);
    }
    list.innerHTML = "";
    found.forEach((product, index) => {
      const link = document.createElement("a");
      link.href = base + product.path + "index.html";
      link.id = "cod-rezultat-" + index;
      link.setAttribute("role", "option");
      link.innerHTML = "<span><b></b><small></small></span><em></em>";
      link.querySelector("b").textContent = product.sku + (product.codes && product.codes[0] ? ` · ${product.codes[0]}` : "");
      link.querySelector("small").textContent = product.name;
      link.querySelector("em").textContent = lei(product.promo_cents ?? product.cents);
      list.append(link);
    });
    if (query.length >= 2 && !found.length) list.innerHTML = '<p class="cod-nimic">Niciun produs cu acest cod.</p>';
    list.hidden = query.length < 2;
    form.style.setProperty("--cod-top", input.getBoundingClientRect().bottom + 6 + "px");
    input.setAttribute("aria-expanded", String(!list.hidden));
  }

  function mark(index) {
    const links = [...list.querySelectorAll("a")];
    links.forEach((link, i) => link.setAttribute("aria-selected", String(i === index)));
    active = index;
    if (links[index]) input.setAttribute("aria-activedescendant", links[index].id);
  }

  input.addEventListener("input", search);
  input.addEventListener("focus", () => { if (input.value) search(); });
  input.addEventListener("keydown", event => {
    if (event.key === "ArrowDown" && found.length) { event.preventDefault(); mark((active + 1) % found.length); }
    if (event.key === "ArrowUp" && found.length) { event.preventDefault(); mark((active - 1 + found.length) % found.length); }
    if (event.key === "Escape") { list.hidden = true; input.setAttribute("aria-expanded", "false"); }
  });
  form.addEventListener("submit", event => {
    event.preventDefault();
    const link = list.querySelectorAll("a")[Math.max(active, 0)];
    if (link) link.click();
  });
  document.addEventListener("click", event => {
    if (!form.contains(event.target)) list.hidden = true;
  });
})();
