(() => {
  const items = new Map(window.catalog.map(product => [product.id, product]));
  const base = document.body.dataset.base;
  const cartKey = "decoflairhub-demo-cart-v1";
  const money = new Intl.NumberFormat("ro-RO", { style: "currency", currency: "RON" });
  let cart = {};
  try {
    const saved = JSON.parse(localStorage.getItem(cartKey));
    cart = Object.fromEntries(Object.entries(saved ?? {}).filter(([id, quantity]) =>
      items.has(id) && Number.isInteger(quantity) && quantity > 0 && quantity <= 999));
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
    if (next > 999) {
      status.textContent = "Limita în demo este de 999 de bucăți per produs.";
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
      gallery.alt = index === 0 ? mainAlt : `${mainAlt} · imaginea ${index + 1}`;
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
          const difference = items.get(left.dataset.tile).cents - items.get(right.dataset.tile).cents;
          return sort === "asc" ? difference : -difference;
        });
      }
      let visible = 0;
      ordered.forEach(tile => {
        const product = items.get(tile.dataset.tile);
        tile.hidden = Boolean((category && category !== product.category) ||
          !normalize(`${product.name} ${product.sku}`).includes(query));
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
      const total = Object.entries(cart).reduce((sum, [id, quantity]) => sum + items.get(id).cents * quantity, 0);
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
        row.querySelector("img").src = base + product.images[0];
        const link = row.querySelector("a");
        link.href = base + product.path + "index.html";
        link.textContent = product.name;
        const summary = row.querySelector("p");
        function updateLine() {
          summary.textContent = `${cart[id]} × ${money.format(product.cents / 100)}`;
        }
        updateLine();
        if (!isCheckout) {
          const controls = row.lastElementChild;
          controls.innerHTML = '<label>Cantitate<input type="number" step="1" min="1" max="999" required></label><button type="button">Elimină</button>';
          const input = controls.querySelector("input");
          input.setAttribute("aria-label", `Cantitate pentru ${product.name}`);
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

  calculator.addEventListener("submit", event => {
    event.preventDefault();
    const fields = calculator.elements;
    const mm = field => Math.round(fields[field].valueAsNumber * 1000);
    const width = mm("width");
    const height = mm("height");
    const bar = mm("bar");
    const reserve = fields.reserve.valueAsNumber;
    let length;
    let bars;

    if (calculator.dataset.config === "plinte") {
      length = 2 * (width + height) - mm("openings");
      if (length <= 0) {
        result.textContent = "Totalul golurilor trebuie să fie mai mic decât perimetrul camerei.";
        return;
      }
      bars = Math.ceil(length / bar);
    } else {
      const count = fields.count.valueAsNumber;
      const twoWidths = fields.sides?.value !== "3";
      const segments = Array.from({ length: count }, () =>
        twoWidths ? [width, width, height, height] : [width, height, height]).flat();
      length = segments.reduce((sum, segment) => sum + segment, 0);
      // Allow 5 mm per cut. Pack longest pieces first, keeping reusable offcuts.
      const cuts = segments.map(segment => segment + 5).sort((a, b) => b - a);
      if (cuts[0] > bar) {
        result.textContent = "O latură, cu adaosul de tăiere de 5 mm, depășește lungimea barei.";
        return;
      }
      const remaining = [];
      cuts.forEach(cut => {
        const index = remaining.findIndex(free => free >= cut);
        if (index === -1) remaining.push(bar - cut);
        else remaining[index] -= cut;
      });
      bars = remaining.length;
    }

    const extra = Math.ceil((length * reserve) / (100 * bar));
    const total = bars + extra;
    const label = total === 1 ? "bară estimată" : "bare estimate";
    result.textContent = `${formatLength.format(length / 1000)} m utili · ${total} ${label}`
      + (extra ? ` (inclusiv ${extra} rezervă).` : ".");
  });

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
