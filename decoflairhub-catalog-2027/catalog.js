(() => {
  const chapters = [...document.querySelectorAll(".chapter")];
  const cards = [...document.querySelectorAll("[data-product]")];
  const search = document.querySelector("#cautare");
  const category = document.querySelector("#categorie");
  const toggle = document.querySelector("#doar-salvate");
  const status = document.querySelector("#rezultate");
  const cacheKey = "decoflairhub-catalog-2027-saved";
  let saved = new Set();
  try {
    const ids = JSON.parse(localStorage.getItem(cacheKey) || "[]");
    if (Array.isArray(ids)) saved = new Set(ids.filter(id => cards.some(card => card.dataset.product === id)));
  } catch {
    // The catalog works with an in-memory selection when storage is unavailable.
  }
  const normalized = value => value.toLocaleLowerCase("ro").normalize("NFD").replace(/\p{Diacritic}/gu, "").trim();
  const searchIndex = new Map(cards.map(card => [card, normalized(card.dataset.search)]));

  function render() {
    const terms = normalized(search.value).split(/\s+/).filter(Boolean);
    const onlySaved = toggle.getAttribute("aria-pressed") === "true";
    let count = 0;
    for (const chapter of chapters) {
      let visible = 0;
      for (const card of chapter.querySelectorAll("[data-product]")) {
        const isSaved = saved.has(card.dataset.product);
        const button = card.querySelector(".save");
        button.setAttribute("aria-pressed", String(isSaved));
        button.textContent = isSaved ? "Salvat" : "Salvează";
        card.hidden = Boolean(category.value && category.value !== chapter.id)
          || (onlySaved && !isSaved)
          || terms.some(term => !searchIndex.get(card).includes(term));
        if (!card.hidden) visible += 1;
      }
      chapter.hidden = visible === 0;
      count += visible;
    }
    toggle.querySelector("span").textContent = saved.size;
    status.textContent = count ? `${count} ${count === 1 ? "reper" : "repere"} în selecție` : "Nu am găsit produse. Schimbă filtrele.";
  }

  for (const card of cards) {
    card.querySelector(".save").addEventListener("click", () => {
      const id = card.dataset.product;
      if (saved.has(id)) saved.delete(id);
      else saved.add(id);
      try { localStorage.setItem(cacheKey, JSON.stringify([...saved])); } catch {}
      render();
    });
  }
  function showResult() {
    render();
    const first = chapters.find(chapter => !chapter.hidden);
    if (first) first.scrollIntoView();
  }
  search.addEventListener("input", render);
  search.addEventListener("keydown", event => {
    if (event.key === "Enter") showResult();
  });
  category.addEventListener("change", showResult);
  toggle.addEventListener("click", () => {
    toggle.setAttribute("aria-pressed", String(toggle.getAttribute("aria-pressed") !== "true"));
    showResult();
  });
  function reveal(page) {
    if (!page?.hidden) return;
    search.value = "";
    category.value = "";
    toggle.setAttribute("aria-pressed", "false");
    render();
  }
  document.querySelector("main").addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const target = document.getElementById(link.hash.slice(1));
    reveal(target?.hidden ? target : target?.closest(".chapter"));
    if (target?.hidden) reveal(target);
  });
  render();
})();
