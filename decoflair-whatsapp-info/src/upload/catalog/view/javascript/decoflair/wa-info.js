/* decoflair: buton WhatsApp informatii  v1.0.0  2026-12-08
 *
 * Buton flotant pe paginile de produs si de informatii. Deschide WhatsApp
 * cu mesajul "As dori mai multe informatii", titlul paginii si linkul ei.
 * Desktop: buton cu text in dreapta jos. Mobil: buton rotund cu sigla.
 * Se aseaza automat deasupra elementelor fixe ale temei (sageata "sus",
 * bara "Adauga in cos" de pe mobil, meniul de jos).
 */
(function () {
    'use strict';

    // ---- Setari -----------------------------------------------------------
    var CFG = {
        phone: '40765740280',               // format international, fara +
        label: 'Întreabă pe WhatsApp',
        // {title} = titlul paginii (H1), {url} = linkul paginii
        message: 'Aș dori mai multe informații:\n{title}\n{url}',
        // paginile pe care apare (clasa route-* pusa de Journal pe <html>)
        routes: ['route-product-product', 'route-information-information'],
        // elemente fixe peste care nu trebuie sa stea butonul
        avoid: '.scroll-top, .bottom-menu, .button-group-page, .cc-window, .cc-revoke'
    };
    // -------------------------------------------------------------------------

    if (window.top !== window.self) return;            // nu in quickview
    var root = document.documentElement;
    var ok = CFG.routes.some(function (r) { return root.classList.contains(r); });
    if (!ok) return;

    var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>';

    function text(el) {
        return el ? (el.textContent || '').replace(/\s+/g, ' ').trim() : '';
    }

    function pageTitle() {
        return text(document.querySelector('#product-product h1, #information-information h1, h1')) || document.title;
    }

    function pageUrl() {
        var c = document.querySelector('link[rel="canonical"]');
        var href = c && c.getAttribute('href');
        if (href) {
            try { return new URL(href, location.href).href; } catch (e) {}
        }
        return location.href.split('#')[0];
    }

    function waLink() {
        var msg = CFG.message.split('{title}').join(pageTitle()).split('{url}').join(pageUrl());
        return 'https://wa.me/' + CFG.phone + '?text=' + encodeURIComponent(msg);
    }

    var BASE = 20;   // distanta minima fata de marginea de jos (px)
    var btn;

    function visible(el) {
        if (!el.offsetWidth || !el.offsetHeight) return false;
        var c = getComputedStyle(el);
        return c.display !== 'none' && c.visibility !== 'hidden' && parseFloat(c.opacity) > 0.05;
    }

    // Ridica butonul deasupra elementelor fixe din coltul dreapta-jos.
    function place() {
        if (!btn) return;
        var vh = window.innerHeight, vw = window.innerWidth;
        var mine = btn.getBoundingClientRect();
        var left = vw - Math.max(mine.width, 60) - 30;
        var lift = BASE;
        var els = document.querySelectorAll(CFG.avoid);
        for (var i = 0; i < els.length; i++) {
            var el = els[i];
            if (!visible(el)) continue;
            var pos = getComputedStyle(el).position;
            if (pos !== 'fixed' && pos !== 'sticky') continue;
            var r = el.getBoundingClientRect();
            if (r.right < left || r.top > vh || r.bottom < vh * 0.5) continue; // nu e in coltul dreapta-jos
            lift = Math.max(lift, vh - r.top + 12);
        }
        btn.style.bottom = Math.round(lift) + 'px';
    }

    var ticking = false;
    function schedule() {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function () { ticking = false; place(); });
    }

    function start() {
        btn = document.createElement('a');
        btn.className = 'df-wa-float';
        btn.target = '_blank';
        btn.rel = 'noopener';
        btn.href = waLink();
        btn.setAttribute('aria-label', CFG.label);
        btn.title = CFG.label;
        btn.innerHTML = ICON + '<span class="df-wa-float-text">' + CFG.label + '</span>';
        // linkul se reface la click: titlul/URL-ul pot fi schimbate de tema dupa incarcare
        btn.addEventListener('click', function () {
            btn.href = waLink();
            if (window.dataLayer && window.dataLayer.push) {
                window.dataLayer.push({ event: 'whatsapp_click', wa_location: 'buton_flotant', page_url: pageUrl() });
            }
        });
        document.body.appendChild(btn);
        place();
        window.addEventListener('scroll', schedule, { passive: true });
        window.addEventListener('resize', schedule);
        setInterval(place, 1000);   // bannere care apar/dispar fara scroll (cookie-uri)
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', start);
    } else {
        start();
    }
})();
