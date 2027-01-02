(() => {
  const selector = '#dfh-renovare-fatade [data-dfren-add]';
  const productFor = (store, button) =>
    store.products.find(product => product.code === button.dataset.dfrenAdd);

  function enableAvailableButtons() {
    const store = window.DFH;
    if (!Array.isArray(store?.products) || typeof store.add !== 'function') return;
    for (const button of document.querySelectorAll(selector)) {
      if (productFor(store, button)?.price > 0) button.hidden = false;
    }
  }

  window.addEventListener('click', event => {
    const button = event.target instanceof Element && event.target.closest(selector);
    if (!button || button.hidden) return;
    const store = window.DFH;
    if (!Array.isArray(store?.products) || typeof store.add !== 'function') return;
    const product = productFor(store, button);
    const status = button.closest('#dfh-renovare-fatade').querySelector('.dfren-status');
    if (!product || !(product.price > 0)) {
      status.textContent = 'Consultă fișa produsului pentru disponibilitate.';
      return;
    }
    if ((store.cart?.[product.code] || 0) >= 9999) {
      status.textContent = 'Ai atins limita de bucăți pentru acest produs în coș.';
      return;
    }
    store.add(product.code, 1);
  });

  // Jurnalul încarcă articolul asincron, inclusiv la navigarea între postări.
  new MutationObserver(enableAvailableButtons).observe(document.documentElement, {
    childList: true,
    subtree: true
  });
  enableAvailableButtons();
})();
