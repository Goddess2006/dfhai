(() => {
  for (const carousel of document.querySelectorAll("[data-carousel]")) {
    const track = carousel.querySelector(".carousel-track");
    const controls = carousel.querySelector(".carousel-controls");
    const [prev, next] = controls.querySelectorAll("button");
    const sync = () => {
      const room = track.scrollWidth - track.clientWidth;
      controls.hidden = room < 2;
      prev.disabled = track.scrollLeft < 2;
      next.disabled = track.scrollLeft >= room - 2;
    };
    for (const button of [prev, next]) {
      button.addEventListener("click", () => {
        const card = track.firstElementChild;
        const step = card.offsetWidth + parseFloat(getComputedStyle(track).columnGap);
        const reduced = document.documentElement.hasAttribute("data-access-motion")
          || matchMedia("(prefers-reduced-motion: reduce)").matches;
        track.scrollBy({ left: Number(button.dataset.scroll) * step, behavior: reduced ? "instant" : "smooth" });
      });
    }
    track.addEventListener("scroll", sync, { passive: true });
    new ResizeObserver(sync).observe(track);
    sync();
  }

  for (const tool of document.querySelectorAll("[data-wall-tool]")) {
    tool.addEventListener("change", event => {
      if (event.target.name !== "wall-layout") return;
      for (const plan of tool.querySelectorAll("[data-plan]")) plan.hidden = plan.dataset.plan !== event.target.value;
    });
  }

  const menu = document.querySelector("[data-accessibility]");
  if (!menu) return;
  const settings = menu.querySelectorAll("[data-access]");
  const key = "decoflairhub-access";
  let saved = [];
  try {
    const stored = JSON.parse(localStorage.getItem(key));
    if (Array.isArray(stored)) saved = stored;
  } catch {
    // Preferences can still be changed during this visit.
  }
  for (const field of settings) field.checked = saved.includes(field.dataset.access);
  function apply(save) {
    for (const field of settings) {
      document.documentElement.toggleAttribute("data-access-" + field.dataset.access, field.checked);
    }
    if (!save) return;
    try {
      localStorage.setItem(key, JSON.stringify([...settings].filter(field => field.checked).map(field => field.dataset.access)));
    } catch {
      // The settings remain active until the page is closed.
    }
  }
  apply(false);
  menu.addEventListener("change", () => apply(true));
  menu.querySelector("[data-access-reset]").addEventListener("click", () => {
    for (const field of settings) field.checked = false;
    apply(true);
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && menu.open) {
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });
})();
