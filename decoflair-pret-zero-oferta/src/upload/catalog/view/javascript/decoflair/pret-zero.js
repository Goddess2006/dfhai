/* decoflair: pret 0 = Solicita oferta  v1.1.0  2026-12-08
 *
 * Cere de la server lista produselor active cu pret 0 si, pentru fiecare
 * dintre ele, inlocuieste pretul cu eticheta "Solicita oferta" si butonul
 * de cos cu un buton de cerere de oferta. Daca produsul primeste pret,
 * nu mai apare in lista si redevine automat cumparabil.
 *
 * Functioneaza in listele de categorii, cautare, modulele Journal 3
 * (carusele, produse similare), pe pagina produsului si in quickview.
 */
(function () {
    'use strict';

    // ---- Setari -----------------------------------------------------------
    var CFG = {
        label: 'Solicit\u0103 ofert\u0103',
        button: 'Solicit\u0103 ofert\u0103',
        // Numar WhatsApp in format international fara + (ex. '40722000000').
        // Gol = butonul duce la formularul de contact.
        whatsapp: '',
        message: 'Bun\u0103 ziua, doresc o ofert\u0103 pentru produsul {name} (cod {model}).',
        // Mesajul pentru WhatsApp; {name}, {model} si {url} se completeaza
        // automat din pagina de pe care se face solicitarea.
        messageWhatsapp: 'M\u0103 intereseaz\u0103 acest produs:\n{name}\nCod: {model}\n{url}'
    };
    // -------------------------------------------------------------------------

    var ENDPOINT = 'index.php?route=extension/decoflair/pret_zero';
    var data = null;

    function base() {
        var b = document.querySelector('base');
        return b && b.href ? b.href : '/';
    }

    function text(el) {
        return el ? (el.textContent || '').replace(/\s+/g, ' ').trim() : '';
    }

    function fill(tpl, model, name, url) {
        return tpl.split('{name}').join(name || model)
                  .split('{model}').join(model)
                  .split('{url}').join(url || '');
    }

    // Linkul public al produsului: linkul din card, linkul canonic al paginii
    // sau, la nevoie, ruta standard OpenCart cu product_id.
    function productUrl(id, href) {
        if (href) {
            try { return new URL(href, base()).href; } catch (e) {}
        }
        return base() + 'index.php?route=product/product&product_id=' + id;
    }

    function quoteUrl(model, name, url) {
        if (CFG.whatsapp) {
            return 'https://wa.me/' + CFG.whatsapp + '?text=' + encodeURIComponent(fill(CFG.messageWhatsapp, model, name, url));
        }
        var msg = fill(CFG.message, model, name, url);
        var url = data.contact || (base() + 'index.php?route=information/contact');
        return url + (url.indexOf('?') > -1 ? '&' : '?') + 'df_oferta=' + encodeURIComponent(msg);
    }

    function quoteButton(model, name, url, extraClass) {
        var a = document.createElement('a');
        a.className = 'btn df-quote-btn ' + (extraClass || '');
        a.href = quoteUrl(model, name, url);
        if (CFG.whatsapp) {
            a.className += ' df-wa';
            a.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>';
            a.appendChild(document.createTextNode(' ' + CFG.button));
        } else {
            a.textContent = CFG.button;
        }
        a.setAttribute('data-df-quote', model);
        if (CFG.whatsapp) {
            a.target = '_blank';
            a.rel = 'noopener';
        }
        // in quickview (iframe) deschide pagina in fereastra principala
        if (!CFG.whatsapp && window.top !== window.self) {
            a.target = '_top';
        }
        return a;
    }

    function badge() {
        var s = document.createElement('span');
        s.className = 'df-quote-badge';
        s.textContent = CFG.label;
        return s;
    }

    // ID-ul produsului dintr-un card: din cart.add('123'), wishlist.add, compare.add,
    // atribute data-* sau un link cu product_id=123.
    function cardProductId(card) {
        var el, m;
        var withOnclick = card.querySelectorAll('[onclick]');
        for (var i = 0; i < withOnclick.length; i++) {
            m = /(?:cart|wishlist|compare)\.add\(\s*['"]?(\d+)/.exec(withOnclick[i].getAttribute('onclick'));
            if (m) return m[1];
        }
        el = card.querySelector('[data-product-id]');
        if (el) return el.getAttribute('data-product-id');
        el = card.querySelector('input[name="product_id"]');
        if (el) return el.value;
        var links = card.querySelectorAll('a[href*="product_id="]');
        for (var j = 0; j < links.length; j++) {
            m = /product_id=(\d+)/.exec(links[j].getAttribute('href'));
            if (m) return m[1];
        }
        return null;
    }

    function markCard(card) {
        if (card.getAttribute('data-df-checked')) return;
        card.setAttribute('data-df-checked', '1');

        var id = cardProductId(card);
        if (!id || !Object.prototype.hasOwnProperty.call(data.ids, id)) return;

        var model = data.ids[id];
        var name = text(card.querySelector('.name a, .name, .caption h4 a'));
        var link = card.querySelector('.name a[href], .caption h4 a[href], .image a[href], a[href*="product_id="]');
        var url = productUrl(id, link && link.getAttribute('href'));
        card.classList.add('df-quote');

        var price = card.querySelector('.price');
        if (price) {
            price.innerHTML = '';
            price.appendChild(badge());
        }

        var cart = card.querySelector('.btn-cart, .cart-group .btn, button[onclick*="cart.add"], a[onclick*="cart.add"]');
        if (cart) {
            var group = cart.closest('.cart-group') || cart.parentNode;
            group.insertBefore(quoteButton(model, name, url, 'df-quote-btn-card'), group.firstChild);
        }
    }

    function markProductPage() {
        var input = document.querySelector('#product input[name="product_id"], .product-info input[name="product_id"], input[name="product_id"][type="hidden"]');
        if (!input) return;
        var page = input.closest('#product') || input.closest('.product-info') || document.body;
        if (page.getAttribute('data-df-checked')) return;
        page.setAttribute('data-df-checked', '1');

        var id = input.value;
        if (!Object.prototype.hasOwnProperty.call(data.ids, id)) return;

        var model = data.ids[id];
        var name = text(document.querySelector('.product-info h1, #product-product h1, h1.title, h1'));
        var canonical = document.querySelector('link[rel="canonical"]');
        // in quickview (iframe) adresa paginii contine parametri de popup: foloseste linkul canonic
        var url = productUrl(id, canonical ? canonical.getAttribute('href')
                                           : (window.top === window.self ? location.href.split('#')[0] : null));
        document.documentElement.classList.add('df-quote-page');

        var priceGroup = document.querySelector('.product-price-group, .product-info .product-price, #product .price');
        if (priceGroup) {
            var wrap = document.createElement('div');
            wrap.className = 'df-quote-price';
            wrap.appendChild(badge());
            priceGroup.parentNode.insertBefore(wrap, priceGroup);
        }

        var cartBtn = document.getElementById('button-cart');
        if (cartBtn) {
            var holder = cartBtn.closest('.button-group-page, .buttons-wrapper') || cartBtn.parentNode;
            holder.parentNode.insertBefore(quoteButton(model, name, url, 'df-quote-btn-page'), holder);
        }
    }

    function scan(root) {
        var cards = (root || document).querySelectorAll('.product-thumb, .product-layout');
        for (var i = 0; i < cards.length; i++) {
            // nu marca un .product-layout care contine deja un .product-thumb
            if (cards[i].classList.contains('product-layout') && cards[i].querySelector('.product-thumb')) continue;
            markCard(cards[i]);
        }
        markProductPage();
    }

    // Pe pagina de contact: completeaza mesajul primit prin ?df_oferta=
    function fillContact() {
        var m = /[?&]df_oferta=([^&#]*)/.exec(location.search);
        if (!m) return;
        var ta = document.querySelector('#input-enquiry, textarea[name="enquiry"]');
        if (ta && !ta.value) {
            ta.value = decodeURIComponent(m[1].replace(/\+/g, ' '));
            ta.focus();
        }
    }

    function observe() {
        if (!window.MutationObserver) return;
        var pending = false;
        new MutationObserver(function () {
            if (pending) return;
            pending = true;
            setTimeout(function () { pending = false; scan(document); }, 150);
        }).observe(document.body, { childList: true, subtree: true });
    }

    function start() {
        fillContact();
        var xhr = new XMLHttpRequest();
        xhr.open('GET', base() + ENDPOINT, true);
        xhr.onload = function () {
            if (xhr.status !== 200) return;
            try { data = JSON.parse(xhr.responseText); } catch (e) { return; }
            if (!data || !data.ids) return;
            scan(document);
            observe();
        };
        xhr.send();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', start);
    } else {
        start();
    }
})();
