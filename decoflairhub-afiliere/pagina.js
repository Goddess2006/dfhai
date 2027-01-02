const money = new Intl.NumberFormat('ro-RO', { style: 'currency', currency: 'RON' });
const rates = {
  interior: { standard: 4, activ: 6, strategic: 8 },
  exterior: { standard: 3, activ: 5, strategic: 6 },
};
const exteriorProjectThresholdBani = 2_000_000;
const calculator = document.querySelector('#calculator');
const amount = document.querySelector('#valoare');
const category = document.querySelector('#categorie');
const level = document.querySelector('#nivel');
const project = document.querySelector('#proiect-aprobat');
const confirmProject = document.querySelector('#confirmare-proiect');
const estimate = document.querySelector('#estimat');
const percentage = document.querySelector('#procent');

function updateEstimate() {
  const strategicExterior = category.value === 'exterior' && level.value === 'strategic';
  const amountBani = Math.round(amount.valueAsNumber * 100);
  const aboveThreshold = amountBani > exteriorProjectThresholdBani;
  confirmProject.hidden = !strategicExterior || !aboveThreshold || !amount.validity.valid;
  if (confirmProject.hidden) project.checked = false;

  if (!amount.validity.valid) {
    percentage.textContent = '';
    estimate.textContent = 'Introdu o valoare validă';
    return;
  }
  const rate = strategicExterior && aboveThreshold && project.checked ? 7 : rates[category.value][level.value];
  const commissionBani = Math.round(amountBani * rate / 100);
  percentage.textContent = `(${rate}%)`;
  estimate.textContent = money.format(commissionBani / 100);
}

calculator.hidden = false;
calculator.addEventListener('input', updateEstimate);
calculator.addEventListener('submit', event => event.preventDefault());
updateEstimate();

const demo = document.querySelector('#demonstratie');
const destination = document.querySelector('#destinatie');
const demoLink = document.querySelector('#link-demo');
const copyStatus = document.querySelector('#copiere-status');

function updateDemo() {
  const url = new URL(destination.value, 'https://decoflairhub.ro');
  url.searchParams.set('ref', 'DEMO');
  demoLink.value = url.href;
  copyStatus.textContent = 'Codul DEMO este ilustrativ.';
}

demo.hidden = false;
destination.addEventListener('change', updateDemo);
document.querySelector('#copiaza').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(demoLink.value);
    copyStatus.textContent = 'Linkul demonstrativ a fost copiat.';
  } catch {
    demoLink.focus();
    demoLink.select();
    copyStatus.textContent = 'Linkul este selectat. Copiază-l din câmp.';
  }
});
updateDemo();

const application = document.querySelector('#candidatura');
application.hidden = false;
application.elements.canal.addEventListener('input', event => event.target.setCustomValidity(''));
application.addEventListener('submit', event => {
  event.preventDefault();
  const values = new FormData(application);
  const channel = application.elements.canal;
  const url = new URL(String(values.get('canal')));
  if (url.protocol !== 'https:' && url.protocol !== 'http:') {
    channel.setCustomValidity('Folosește un link care începe cu https:// sau http://.');
    channel.reportValidity();
    return;
  }
  const subject = 'Candidatură afiliere Deco & Flair Hub';
  const body = [
    'Bună ziua, doresc să candidez pentru programul de afiliere.',
    '',
    `Nume sau brand: ${String(values.get('nume')).trim()}`,
    `E-mail: ${String(values.get('email')).trim()}`,
    `Canal: ${url.href}`,
    `Idee de promovare: ${String(values.get('promovare')).trim()}`,
  ].join('\n');
  location.href = `mailto:office@decoflair.ro?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
});
