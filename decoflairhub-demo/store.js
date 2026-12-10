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
