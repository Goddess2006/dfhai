(() => {
  function activateCalculator() {
    const form = document.querySelector('#df-perete-accent .dfa-calc');
    if (!form) return;

    const result = form.querySelector('.dfa-result');
    const format = new Intl.NumberFormat('ro-RO', { maximumFractionDigits: 2 });

    function calculate() {
      const width = form.elements.namedItem('width').valueAsNumber;
      const height = form.elements.namedItem('height').valueAsNumber;
      const count = form.elements.namedItem('count').valueAsNumber;
      const lengths = [width, height].sort((a, b) => b - a);
      const leftovers = [];

      // Distribuie laturile lungi întâi și lasă 1 cm de toleranță per latură.
      for (const length of lengths) {
        const cut = length + 1;
        for (let side = 0; side < count * 2; side += 1) {
          const piece = leftovers.findIndex(remainder => remainder >= cut);
          if (piece < 0) leftovers.push(200 - cut);
          else leftovers[piece] -= cut;
        }
      }

      const metres = 2 * (width + height) * count / 100;
      const stock = leftovers.length;
      const reserve = Math.ceil(stock / 10);
      result.textContent = `${format.format(metres)} m de profil montat. Recomandare orientativă: ${stock + reserve} buc. de 2 m (${stock} pentru tăiere + ${reserve} de rezervă).`;
    }

    form.addEventListener('input', () => {
      result.textContent = '';
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      calculate();
    });
    calculate();
    form.hidden = false;
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', activateCalculator, { once: true });
  } else {
    activateCalculator();
  }
})();
