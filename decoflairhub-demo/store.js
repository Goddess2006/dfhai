(() => {
  const items = new Map(window.catalog.map(product => [product.id, product]));
  const base = document.body.dataset.base;
  const cartKey = "decoflairhub-demo-cart-v1";
  const money = new Intl.NumberFormat("ro-RO", { style: "currency", currency: "RON" });
  const sellingPrice = product => product.promo_cents ?? product.cents;
  const stockLimit = id => {
    const stock = items.get(id)?.stock;
    return stock?.state === "available" ? Math.min(999, stock.quantity ?? 999) : 0;
  };
  let cart = {};
  try {
    const saved = JSON.parse(localStorage.getItem(cartKey));
    for (const [id, quantity] of Object.entries(saved ?? {})) {
      const limit = stockLimit(id);
      if (limit && Number.isInteger(quantity) && quantity > 0) cart[id] = Math.min(quantity, limit);
    }
  } catch {
    // The preview still works in memory when the browser restricts storage.
  }

  function updateCount() {
    const count = Object.values(cart).reduce((sum, quantity) => sum + quantity, 0);
    document.querySelectorAll("[data-cart-count]").forEach(node => { node.textContent = count; });
  }

  function save() {
    try {
      localStorage.setItem(cartKey, JSON.stringify(cart));
    } catch {
      // Storage availability is controlled by the browser.
    }
    updateCount();
  }

  const form = document.querySelector("[data-add]");
  form?.addEventListener("submit", event => {
    event.preventDefault();
    const id = form.dataset.add;
    const quantity = form.elements.quantity.valueAsNumber;
    if (!items.has(id) || !Number.isInteger(quantity) || quantity < 1 || quantity > 999) return;
    const status = document.querySelector("[data-add-status]");
    const next = (cart[id] ?? 0) + quantity;
    const limit = stockLimit(id);
    if (next > limit) {
      status.textContent = `Poți adăuga în total cel mult ${limit} ${limit === 1 ? "unitate" : "unități"} din acest produs.`;
      return;
    }
    cart[id] = next;
    save();
    status.textContent = "Produs adăugat în coș.";
  });

  const gallery = document.querySelector("[data-gallery]");
  const thumbnails = [...document.querySelectorAll("[data-photo]")];
  const mainAlt = gallery?.alt;
  thumbnails.forEach((button, index) => {
    button.addEventListener("click", () => {
      gallery.src = button.dataset.photo;
      gallery.alt = button.dataset.photoAlt || (index === 0 ? mainAlt : `${mainAlt} · imaginea ${index + 1}`);
      thumbnails.forEach(thumb => thumb.setAttribute("aria-pressed", String(thumb === button)));
    });
  });

  function normalize(value) {
    return value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();
  }

  const filter = document.querySelector("[data-filter]");
  if (filter) {
    const tiles = [...document.querySelectorAll("[data-tile]")];
    const grid = document.querySelector("[data-products]");
    const results = document.querySelector("[data-results]");
    function updateResults() {
      const query = normalize(filter.elements.q.value);
      const category = filter.elements.category.value;
      const sort = filter.elements.sort.value;
      const ordered = [...tiles];
      if (sort) {
        ordered.sort((left, right) => {
          const difference = sellingPrice(items.get(left.dataset.tile)) - sellingPrice(items.get(right.dataset.tile));
          return sort === "asc" ? difference : -difference;
        });
      }
      let visible = 0;
      ordered.forEach(tile => {
        const product = items.get(tile.dataset.tile);
        tile.hidden = Boolean((category && category !== product.category) ||
          !normalize([product.name, product.sku, ...(product.codes ?? [])].join(" ")).includes(query));
        if (!tile.hidden) visible += 1;
        grid.append(tile);
      });
      results.textContent = visible ? `Produse găsite: ${visible}` : "Nu am găsit produse pentru această căutare.";
    }
    filter.addEventListener("input", updateResults);
    filter.addEventListener("submit", event => event.preventDefault());
    updateResults();
  }

  const cartLines = document.querySelector("[data-cart-lines]");
  if (cartLines) {
    const isCheckout = !document.querySelector("[data-checkout]");
    function updateTotal() {
      const total = Object.entries(cart).reduce((sum, [id, quantity]) => sum + sellingPrice(items.get(id)) * quantity, 0);
      document.querySelector("[data-total]").textContent = total
        ? `Subtotal: ${money.format(total / 100)}`
        : "";
    }

    function renderCart() {
      cartLines.replaceChildren();
      Object.entries(cart).forEach(([id, quantity]) => {
        const product = items.get(id);
        const row = document.createElement("article");
        row.className = "cartitem";
        row.innerHTML = '<img alt="" width="75" height="57"><div><a></a><p class="muted"></p></div><div></div>';
        const image = base + product.images[0];
        row.querySelector("img").src = window.decoFlairOffline?.resource(image) ?? image;
        const link = row.querySelector("a");
        link.href = base + product.path + "index.html";
        link.textContent = product.name;
        const summary = row.querySelector("p");
        function updateLine() {
          summary.textContent = `${cart[id]} × ${money.format(sellingPrice(product) / 100)}`;
        }
        updateLine();
        if (!isCheckout) {
          const controls = row.lastElementChild;
          controls.innerHTML = '<label>Cantitate<input type="number" step="1" min="1" max="999" required></label><button type="button">Elimină</button>';
          const input = controls.querySelector("input");
          input.setAttribute("aria-label", `Cantitate pentru ${product.name}`);
          input.max = stockLimit(id);
          input.value = quantity;
          input.addEventListener("change", () => {
            if (!input.validity.valid) {
              input.value = cart[id];
              return;
            }
            cart[id] = input.valueAsNumber;
            save();
            updateLine();
            updateTotal();
          });
          const remove = controls.querySelector("button");
          remove.setAttribute("aria-label", `Elimină ${product.name}`);
          remove.addEventListener("click", () => {
            delete cart[id];
            save();
            renderCart();
            (cartLines.querySelector("button") ?? document.querySelector(".inner .button")).focus();
          });
        }
        cartLines.append(row);
      });

      const empty = !Object.keys(cart).length;
      if (empty) cartLines.textContent = "Coșul este gol.";
      const checkout = document.querySelector("[data-checkout]");
      if (checkout) checkout.hidden = empty;
      updateTotal();
    }
    renderCart();
  }
  updateCount();
})();

(() => {
  const shapeFilter = document.querySelector("[data-shape-filter]");
  if (shapeFilter) {
    const cards = [...document.querySelectorAll("[data-shape]")];
    const status = document.querySelector("[data-shape-status]");
    function filterShapes() {
      const { shape, zone } = shapeFilter.elements;
      let count = 0;
      cards.forEach(card => {
        card.hidden = Boolean((shape.value && shape.value !== card.dataset.shape) ||
          (zone.value && zone.value !== card.dataset.zone));
        if (!card.hidden) count += 1;
      });
      status.textContent = count ? `Modele găsite: ${count}` : "Nu există modele pentru combinația aleasă.";
    }
    shapeFilter.addEventListener("change", filterShapes);
    shapeFilter.addEventListener("submit", event => event.preventDefault());
    filterShapes();
  }

  const calculator = document.querySelector("[data-config]");
  if (!calculator) return;
  const result = document.querySelector("[data-config-result]");
  const formatLength = new Intl.NumberFormat("ro-RO", { maximumFractionDigits: 3 });
  const metres = mm => formatLength.format(mm / 1000);

  function packCuts(lengths, bar, kerf) {
    const remaining = [];
    for (const cut of [...lengths].sort((a, b) => b - a)) {
      const size = cut + kerf;
      const index = remaining.findIndex(free => free >= size);
      if (index < 0) remaining.push(bar - cut);
      else remaining[index] -= size;
    }
    return remaining.length;
  }

  function packFrame(short, long, shortCount, longCount, bar, kerf) {
    const capacity = bar + kerf;
    const small = short + kerf;
    const large = long + kerf;
    const lowerBound = Math.ceil((small * shortCount + large * longCount) / capacity);
    if (small === large) return Math.ceil((shortCount + longCount) / Math.floor(capacity / small));

    const cuts = [...Array(shortCount).fill(short), ...Array(longCount).fill(long)];
    const upperBound = packCuts(cuts, bar, kerf);
    if (lowerBound === upperBound) return upperBound;

    // At a fixed count of long pieces per bar, keep the maximum room for short pieces.
    const maxLong = Math.min(longCount, Math.floor(capacity / large));
    const shortSlots = Array.from({ length: maxLong + 1 },
      (_, count) => Math.floor((capacity - count * large) / small));
    let best = Array(longCount + 1).fill(-1);
    best[0] = 0;
    for (let bars = 1; bars < upperBound; bars += 1) {
      const next = Array(longCount + 1).fill(-1);
      for (let used = 0; used <= Math.min(longCount, (bars - 1) * maxLong); used += 1) {
        if (best[used] < 0) continue;
        for (let added = 0; added <= Math.min(maxLong, longCount - used); added += 1) {
          next[used + added] = Math.max(next[used + added], best[used] + shortSlots[added]);
        }
      }
      if (bars >= lowerBound && next[longCount] >= shortCount) return bars;
      best = next;
    }
    return upperBound;
  }

  calculator.addEventListener("submit", event => {
    event.preventDefault();
    const fields = calculator.elements;
    const mm = field => Math.round(fields[field].valueAsNumber * 1000);
    const width = mm("width");
    const height = mm("height");
    const bar = mm("bar");
    const reserve = fields.reserve.valueAsNumber;
    const kerf = fields.kerf.valueAsNumber;
    let length;
    let bars;
    let linear = false;

    if (calculator.dataset.config === "plinte") {
      const input = fields.runs.value.trim();
      if (input) {
        const parts = input.split(/[;\s]+/).filter(Boolean);
        const runs = parts.map(segment => /^\d+(?:[.,]\d{1,3})?$/.test(segment) ? Math.round(Number(segment.replace(",", ".")) * 1000) : NaN);
        if (!runs.length || runs.length > 200 || runs.some(run => !Number.isFinite(run) || run < 10 || run > 100000)) {
          result.textContent = "Introdu între 1 și 200 de tronsoane, fiecare de la 0,01 la 100 m. Separă cotele prin punct și virgulă.";
          return;
        }
        length = runs.reduce((sum, run) => sum + run, 0);
        const wholeBars = runs.reduce((sum, run) => sum + Math.floor(run / bar), 0);
        bars = wholeBars + packCuts(runs.map(run => run % bar).filter(Boolean), bar, kerf);
      } else {
        length = 2 * (width + height) - mm("openings");
        if (length <= 0) {
          result.textContent = "Totalul golurilor trebuie să fie mai mic decât perimetrul camerei.";
          return;
        }
        linear = true;
        bars = Math.ceil(length / bar);
      }
    } else {
      const count = fields.count.valueAsNumber;
      const widths = (fields.sides?.value === "3" ? 1 : 2) * count;
      const heights = 2 * count;
      length = width * widths + height * heights;
      if (Math.max(width, height) > bar) {
        result.textContent = "O latură depășește lungimea barei. Alege o bară mai lungă sau stabilește separat poziția îmbinării.";
        return;
      }
      bars = width <= height
        ? packFrame(width, height, widths, heights, bar, kerf)
        : packFrame(height, width, heights, widths, bar, kerf);
    }

    const total = Math.max(bars, Math.ceil(length * (100 + reserve) / (100 * bar)));
    const label = total === 1 ? "bară" : "bare";
    const details = [];
    if (linear) details.push("Minim liniar, cu îmbinări. Introdu tronsoanele pentru a ține cont de tăieturi.");
    if (total > bars) details.push(`Include ${total - bars} ${total - bars === 1 ? "bară suplimentară" : "bare suplimentare"} pentru rezerva netă.`);
    else if (reserve) details.push("Rezerva liniară aleasă este deja acoperită de lungimea barelor din calcul.");
    result.textContent = `${metres(length)} m utili · ${total} ${label}.` + (details.length ? ` ${details.join(" ")}` : "");
  });

  const substrate = document.querySelector("[data-substrate]");
  function updateRecommendedAdhesive() {
    document.querySelectorAll("[data-adhesive-for]").forEach(card => {
      const preferred = card.dataset.adhesiveFor === substrate.value;
      card.classList.toggle("adhesive-preferred", preferred);
      card.querySelector("[data-adhesive-selected]").hidden = !preferred;
    });
  }
  if (substrate) {
    substrate.addEventListener("change", updateRecommendedAdhesive);
    updateRecommendedAdhesive();
  }

  calculator.addEventListener("input", () => {
    result.textContent = "Dimensiunile s-au schimbat. Calculează din nou.";
  });
})();

(() => {
  const designs = ["studio", "heritage", "type"];
  const options = document.querySelector(".brand-options");
  let selection = "studio";
  try {
    const saved = sessionStorage.getItem("decoflairhub-header-design");
    if (designs.includes(saved)) selection = saved;
  } catch {
    // Previews still work on the comparison page without session storage.
  }
  document.body.dataset.headerDesign = selection;
  if (!options) return;
  options.querySelectorAll('input[name="header-design"]').forEach(input => {
    input.checked = input.value === selection;
  });
  options.addEventListener("change", event => {
    if (event.target.name !== "header-design" || !designs.includes(event.target.value)) return;
    document.body.dataset.headerDesign = event.target.value;
    try {
      sessionStorage.setItem("decoflairhub-header-design", event.target.value);
    } catch {
      // The picked design is already visible on this page.
    }
  });
})();
