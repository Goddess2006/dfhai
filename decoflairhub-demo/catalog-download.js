(() => {
  const button = document.querySelector("[data-catalog-pdf]");
  let url;
  async function loadBrochure() {
    await new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = window.decoFlairOffline?.resource("brosura.js") ?? "brosura.js";
      script.onload = () => { script.remove(); resolve(); };
      script.onerror = () => { script.remove(); reject(new Error("Brochure unavailable")); };
      document.head.append(script);
    });
    const text = atob(window.decoFlairBrochure);
    delete window.decoFlairBrochure;
    const bytes = Uint8Array.from(text, character => character.charCodeAt(0));
    return URL.createObjectURL(new Blob([bytes], { type: "application/pdf" }));
  }
  button.addEventListener("click", async event => {
    if (url) return;
    event.preventDefault();
    if (button.getAttribute("aria-busy") === "true") return;
    button.setAttribute("aria-busy", "true");
    button.textContent = "Se pregătește PDF-ul…";
    try {
      url = await loadBrochure();
      button.href = url;
      button.download = "DecoFlairHub-Catalog-2027-A4.pdf";
      button.textContent = "Descarcă PDF A4";
      button.click();
    } catch {
      button.textContent = "Reîncearcă descărcarea PDF";
    } finally {
      button.removeAttribute("aria-busy");
    }
  });
  window.addEventListener("pagehide", event => {
    if (!event.persisted && url) URL.revokeObjectURL(url);
  });
})();
