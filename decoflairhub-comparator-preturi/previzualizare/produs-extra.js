/* Fișa de produs și textele lungi: cuprins activ, apariție la derulare, galerie pe tot ecranul,
   total pe metri liniari și bara de cumpărare care rămâne la vedere. */
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* apariție la derulare */
  const reveal = [...document.querySelectorAll("[data-df-reveal]")];
  if (reveal.length && "IntersectionObserver" in window && !still) {
    document.documentElement.classList.add("df-anim");
    const seen = new IntersectionObserver(entries => entries.forEach(entry => {
      if (entry.isIntersecting) { entry.target.classList.add("df-in"); seen.unobserve(entry.target); }
    }), { rootMargin: "0px 0px -8% 0px" });
    reveal.forEach(element => {
      if (element.getBoundingClientRect().top < innerHeight) element.classList.add("df-in");
      seen.observe(element);
    });
  }

  /* cuprins: derulare lină și secțiunea curentă evidențiată */
  const toc = [...document.querySelectorAll("[data-df-toc]")];
  toc.forEach(link => link.addEventListener("click", event => {
    const target = document.getElementById(link.getAttribute("href").slice(1));
    if (!target) return;
    event.preventDefault();
    target.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
  }));
  if (toc.length && "IntersectionObserver" in window) {
    const byId = new Map(toc.map(link => [link.getAttribute("href").slice(1), link]));
    const spy = new IntersectionObserver(entries => entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      toc.forEach(link => link.removeAttribute("aria-current"));
      const link = byId.get(entry.target.id);
      if (link) {
        link.setAttribute("aria-current", "true");
        if (getComputedStyle(link.parentElement).flexDirection === "row") {
          link.parentElement.scrollTo({ left: link.offsetLeft - 16, behavior: still ? "auto" : "smooth" });
        }
      }
    }), { rootMargin: "-20% 0px -70% 0px" });
    byId.forEach((_, id) => { const section = document.getElementById(id); if (section) spy.observe(section); });
  }

  /* galerie pe tot ecranul */
  const main = document.querySelector("[data-gallery]");
  if (main) {
    const thumbs = [...document.querySelectorAll("[data-photo]")];
    const box = document.createElement("div");
    box.className = "df-box";
    box.hidden = true;
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", "Galerie foto");
    box.innerHTML = '<img alt=""><p></p><button class="df-x" type="button" aria-label="Închide">×</button>' +
      (thumbs.length > 1 ? '<button class="df-prev" type="button" aria-label="Imaginea anterioară">‹</button>' +
        '<button class="df-next" type="button" aria-label="Imaginea următoare">›</button>' : "");
    document.body.append(box);
    const big = box.querySelector("img");
    const caption = box.querySelector("p");
    let index = 0;
    const show = () => {
      if (thumbs.length) thumbs[index].click();
      big.src = main.currentSrc || main.src;
      big.alt = main.alt;
      caption.textContent = main.alt + (thumbs.length > 1 ? ` · ${index + 1} / ${thumbs.length}` : "");
    };
    const step = delta => { index = (index + delta + thumbs.length) % thumbs.length; show(); };
    const close = () => { box.hidden = true; document.body.style.overflow = ""; main.focus?.(); };
    main.setAttribute("tabindex", "0");
    const open = () => {
      index = Math.max(0, thumbs.findIndex(thumb => thumb.getAttribute("aria-pressed") === "true"));
      show();
      box.hidden = false;
      document.body.style.overflow = "hidden";
      box.querySelector(".df-x").focus();
    };
    main.addEventListener("click", open);
    main.addEventListener("keydown", event => { if (event.key === "Enter") open(); });
    box.addEventListener("click", event => {
      if (event.target.closest(".df-x") || event.target === box) close();
      else if (event.target.closest(".df-prev")) step(-1);
      else if (event.target.closest(".df-next")) step(1);
    });
    document.addEventListener("keydown", event => {
      if (box.hidden) return;
      if (event.key === "Escape") close();
      if (event.key === "ArrowLeft" && thumbs.length > 1) step(-1);
      if (event.key === "ArrowRight" && thumbs.length > 1) step(1);
    });
    let startX = null;
    box.addEventListener("touchstart", event => { startX = event.touches[0].clientX; }, { passive: true });
    box.addEventListener("touchend", event => {
      if (startX === null || thumbs.length < 2) return;
      const dx = event.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
      startX = null;
    });
  }

  /* total pe metri liniari */
  const meter = document.querySelector("[data-df-meter]");
  if (meter) {
    const quantity = document.querySelector("[data-add] input[name=quantity]");
    const metres = parseFloat(meter.dataset.metres);
    const cents = parseInt(meter.dataset.cents, 10);
    const lei = value => (value / 100).toLocaleString("ro-RO", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " lei";
    const metre = value => value.toLocaleString("ro-RO", { maximumFractionDigits: 2 }) + " m";
    const update = () => {
      const count = Math.max(1, parseInt(quantity?.value, 10) || 1);
      meter.innerHTML = `${count} buc. = <b>${metre(count * metres)}</b> · total <b>${lei(count * cents)}</b>` +
        ` · ${lei(cents / metres)} / m`;
    };
    quantity?.addEventListener("input", update);
    update();
  }

  /* bara de cumpărare, la vedere după ce butonul principal iese din ecran */
  const buy = document.querySelector("[data-df-buy]");
  const anchor = document.querySelector("[data-add], .detail .stock-request, .detail .whatsapp");
  if (buy && anchor && "IntersectionObserver" in window) {
    buy.querySelector("button")?.addEventListener("click", () => {
      const form = document.querySelector("[data-add]");
      if (form) form.requestSubmit ? form.requestSubmit() : form.querySelector("button").click();
      else anchor.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" });
    });
    new IntersectionObserver(([entry]) => {
      buy.classList.toggle("on", !entry.isIntersecting && entry.boundingClientRect.top < 0);
    }).observe(anchor);
  }
})();
