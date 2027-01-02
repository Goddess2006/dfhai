const planLinks = document.querySelectorAll('[data-plan-link]');
const switcher = document.querySelector('.switch');
const groups = [...document.querySelectorAll('.plan-group')];
const selectors = [...switcher.querySelectorAll('button')];
const cards = [...document.querySelectorAll('[data-package]')];

function chooseGroup(group) {
  for (const section of groups) section.hidden = section.id !== group;
  for (const button of selectors) button.setAttribute('aria-pressed', String(button.dataset.view === group));
}

chooseGroup(location.hash === '#exterior' ? 'exterior' : 'interior');
switcher.hidden = false;
switcher.addEventListener('click', event => {
  const button = event.target.closest('button[data-view]');
  if (!button) return;
  chooseGroup(button.dataset.view);
  history.replaceState(null, '', '#' + button.dataset.view);
});
for (const link of planLinks) {
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    chooseGroup(link.dataset.planLink);
  });
}
window.addEventListener('hashchange', () => {
  const group = location.hash.slice(1);
  if (!group || groups.some(section => section.id === group)) chooseGroup(group || 'interior');
});

const dialog = document.querySelector('#comanda');
const visitForm = document.querySelector('#verificare');
const unavailable = document.querySelector('#plata-indisponibila');
const questionLink = document.querySelector('#intreaba-pachet');
const title = document.querySelector('#dialog-titlu');
const dialogPrice = document.querySelector('.dialog-price');
const office = 'office@decoflair.ro';
const configUrl = new URL('./checkout-config.json', document.currentScript.src);
let selected;

function mailLink(subject, body) {
  return `mailto:${office}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

function packageFor(card) {
  const price = card.querySelector('.price').textContent.trim();
  return {
    code: card.dataset.package,
    name: card.querySelector('h4').textContent.trim(),
    price,
    priceLei: Number(price.replace(' lei', '').replaceAll('.', '').replace(',', '.')),
    visit: card.hasAttribute('data-visit'),
  };
}

function checkoutFor(service, config) {
  if (service.visit || !Array.isArray(config.checkoutOrigins) || !Object.hasOwn(config.packages ?? {}, service.code)) return null;
  const entry = config.packages[service.code];
  if (!entry || entry.priceLei !== service.priceLei || typeof entry.url !== 'string') return null;
  try {
    const url = new URL(entry.url);
    return url.protocol === 'https:' && !url.username && !url.password && config.checkoutOrigins.includes(url.origin)
      ? url.href : null;
  } catch {
    return null;
  }
}

function showDialog(service) {
  selected = service;
  title.textContent = service.name;
  dialogPrice.textContent = service.price;
  visitForm.hidden = !service.visit;
  unavailable.hidden = service.visit;
  visitForm.reset();
  questionLink.href = mailLink(`Întrebare: ${service.name}`, `Bună ziua, aș dori detalii despre pachetul ${service.name}.`);
  dialog.showModal();
  if (service.visit) visitForm.elements.localitate.focus();
}

const checkouts = new Map();
for (const card of cards) {
  const service = packageFor(card);
  const action = card.querySelector('.card-action');
  action.hidden = false;
  action.setAttribute('aria-label', `${action.textContent.trim()}: ${service.name}`);
  action.addEventListener('click', () => {
    const checkout = checkouts.get(service.code);
    if (checkout) window.location.assign(checkout);
    else showDialog(service);
  });
}

async function enableCardPayments() {
  try {
    const response = await fetch(configUrl);
    if (!response.ok) return;
    const config = await response.json();
    if (!config || typeof config !== 'object') return;
    for (const card of cards) {
      const service = packageFor(card);
      const checkout = checkoutFor(service, config);
      if (!checkout) continue;
      checkouts.set(service.code, checkout);
      const action = card.querySelector('.card-action');
      action.textContent = 'Plătește cu cardul';
      action.setAttribute('aria-label', `Plătește cu cardul, ${service.price}: ${service.name}`);
      action.classList.add('button-main');
    }
  } catch {
    // Configurația este opțională în previzualizare. Cardurile păstrează traseul de contact.
  }
}

visitForm.addEventListener('submit', event => {
  event.preventDefault();
  if (!selected?.visit) return;
  const form = new FormData(visitForm);
  const locality = String(form.get('localitate')).trim();
  if (!locality) {
    visitForm.elements.localitate.value = '';
    visitForm.elements.localitate.reportValidity();
    return;
  }
  const lines = [
    'Bună ziua, aș dori să verific posibilitatea deplasării.',
    `Pachet: ${selected.name} (${selected.price}).`,
    `Localitate/sector: ${locality}.`,
    `Zonă: ${form.get('judet')}.`,
    `Detalii: ${String(form.get('detalii')).trim() || '—'}`,
  ];
  window.location.href = mailLink(`Verificare deplasare: ${selected.name}`, lines.join('\n'));
});

enableCardPayments();
