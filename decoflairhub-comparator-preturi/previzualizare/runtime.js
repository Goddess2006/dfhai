// Runtime pentru artifact, după offline-demo.js (Codex): paginile vin din pagini/N.json,
// resursele sunt fișierele din s/ (servite de artifact și încărcate la cerere).
(async () => {
  const virtual = "https://demo.invalid";
  const hosted = "https://decoflairhub-demo.nmcromania-5784.chatgpt.site";
  const frame = document.getElementById("storefront");
  const status = document.getElementById("status");
  const { where, files, packs } = JSON.parse(document.getElementById("manifest").textContent);
  const GIF = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";
  const packData = {};
  const blobs = new Map();
  const decode = value => Uint8Array.from(atob(value), c => c.charCodeAt(0));
  const pack = n => packData[n] || (packData[n] = fetch(`img/${n}.json`).then(r => {
    if (!r.ok) throw new Error("img " + n);
    return r.json();
  }));
  const load = async key => {
    if (blobs.has(key)) return blobs.get(key);
    const data = await pack(packs[key]);
    if (!blobs.has(key)) {
      const [type, bits] = data[key];
      blobs.set(key, URL.createObjectURL(new Blob([decode(bits)], { type })));
    }
    return blobs.get(key);
  };
  const keyOf = (value, route) => {
    const address = new URL(value, virtual + route);
    return address.origin === virtual ? decodeURIComponent(address.pathname.slice(1)) : null;
  };
  const known = new Set(files);
  const root = new URL("s/", location.href);
  const chunks = {};
  const css = {};
  const chunk = n => chunks[n] || (chunks[n] = fetch(`pagini/${n}.json`).then(r => {
    if (!r.ok) throw new Error("pagini " + n);
    return r.json();
  }));
  const normalize = path => path.replace(/\/index\.html$/, "/");
  const routeFor = path => {
    const route = normalize(path);
    if (route in where) return route;
    const directory = route + "/";
    return directory in where ? directory : null;
  };
  const relative = (value, route) => new URL(value, virtual + route);
  const resource = (value, route = "/") => {
    const address = relative(value, route);
    if (address.origin !== virtual) return value;
    const key = decodeURIComponent(address.pathname.slice(1));
    if (key in packs) {
      if (blobs.has(key)) return blobs.get(key);
      load(key);
      return GIF;
    }
    if (!known.has(key)) return value;
    return new URL(key.split("/").map(encodeURIComponent).join("/"), root).href + address.hash;
  };
  const move = address => {
    const url = new URL(address);
    if (url.origin !== virtual && url.origin !== hosted) return false;
    const route = routeFor(url.pathname);
    if (!route) return false;
    const target = "/" === route[0] ? route + url.hash : route;
    if (location.hash.slice(1) === target) reveal(url.hash);
    else location.hash = target;
    return true;
  };
  window.decoFlairBundle = { move, resource, load };
  let currentRoute = "";
  let currentAnchor = "";
  function reveal(anchor) {
    const doc = frame.contentDocument;
    if (!doc) return;
    if (anchor) doc.getElementById(decodeURIComponent(anchor.slice(1)))?.scrollIntoView();
    else frame.contentWindow.scrollTo(0, 0);
  }
  async function stylesheet(path) {
    if (!(path in css)) {
      const text = known.has(path) ? await fetch(new URL(path, root)).then(r => r.text()) : "";
      const keys = [...text.matchAll(/url\(\s*['"]?([^\s)'"]+)['"]?\s*\)/g)].map(m => keyOf(m[1], "/" + path)).filter(k => k in packs);
      await Promise.all(keys.map(load));
      css[path] = text.replace(/url\(\s*['"]?([^\s)'"]+)['"]?\s*\)/g, (_, value) => `url("${resource(value, "/" + path)}")`);
    }
    return css[path];
  }
  async function render() {
    const address = relative(location.hash.startsWith("#/") ? location.hash.slice(1) : "/", "/");
    const route = routeFor(address.pathname) ?? "/";
    currentAnchor = address.hash;
    if (currentRoute === route) {
      reveal(currentAnchor);
      return;
    }
    currentRoute = route;
    const html = (await chunk(where[route]))[route];
    if (currentRoute !== route) return;
    const page = new DOMParser().parseFromString(html, "text/html");
    const used = new Set();
    for (const element of page.querySelectorAll("[src], [srcset], [data-photo]")) {
      for (const value of [element.getAttribute("src"), element.getAttribute("data-photo"),
        ...(element.getAttribute("srcset") || "").split(",").map(e => e.trim().split(/\s+/)[0])]) {
        const key = value && keyOf(value, route);
        if (key && key in packs) used.add(key);
      }
    }
    const lazy = used.size > 48;
    if (lazy) {
      for (const img of page.querySelectorAll("img[src]:not([srcset])")) {
        const key = keyOf(img.getAttribute("src"), route);
        if (key && key in packs && !blobs.has(key)) {
          img.setAttribute("data-dfk", key);
          img.setAttribute("src", GIF);
          used.delete(key);
        }
      }
    }
    await Promise.all([...used].map(load));
    if (currentRoute !== route) return;
    for (const element of page.querySelectorAll("[src], [srcset], [data-photo]")) {
      for (const attr of ["src", "data-photo"]) {
        if (element.hasAttribute(attr)) element.setAttribute(attr, resource(element.getAttribute(attr), route));
      }
      if (element.hasAttribute("srcset")) {
        element.setAttribute("srcset", element.getAttribute("srcset").split(",").map(entry => {
          const [source, ...descriptor] = entry.trim().split(/\s+/);
          return [resource(source, route), ...descriptor].join(" ");
        }).join(", "));
      }
    }
    for (const link of page.querySelectorAll('link[rel="stylesheet"]')) {
      const path = relative(link.getAttribute("href"), route).pathname.slice(1);
      const style = page.createElement("style");
      style.textContent = await stylesheet(path);
      link.replaceWith(style);
    }
    const setup = page.createElement("script");
    setup.textContent = `(${connectPage})(${JSON.stringify(route)}, ${JSON.stringify(virtual)});`;
    page.head.prepend(setup);
    const notice = page.querySelector(".demo");
    if (notice) notice.textContent = "Previzualizare decoflairhub.ro · coduri noi, imagini și prețuri propuse · nimic nu e publicat";
    if (currentRoute !== route) return;
    document.title = page.title;
    frame.srcdoc = "<!doctype html>" + page.documentElement.outerHTML;
  }
  frame.addEventListener("load", () => {
    if (!frame.hasAttribute("srcdoc")) return;
    status.hidden = true;
    frame.hidden = false;
    requestAnimationFrame(() => reveal(currentAnchor));
  });
  window.addEventListener("hashchange", () => render().catch(fail));
  const fail = error => {
    console.error(error);
    status.hidden = false;
    status.textContent = "Pagina nu s-a putut deschide. Reîncarcă previzualizarea.";
  };
  render().catch(fail);
})();

function connectPage(route, virtual) {
  const bundled = window.parent.decoFlairBundle;
  const resolve = value => new URL(value, virtual + route).href;
  const watch = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      const img = entry.target;
      watch.unobserve(img);
      bundled.load(img.dataset.dfk).then(url => { img.src = url; img.removeAttribute("data-dfk"); });
    }
  }, { rootMargin: "600px" });
  document.addEventListener("DOMContentLoaded", () => document.querySelectorAll("img[data-dfk]").forEach(img => watch.observe(img)));
  window.decoFlairOffline = {
    resource: value => bundled.resource(value, route),
    route: value => resolve(value),
  };
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (event.defaultPrevented || !link || link.hasAttribute("download")) return;
    const value = resolve(link.getAttribute("href"));
    if (bundled.move(value)) event.preventDefault();
    else if (/^https?:/.test(value)) {
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
  });
}
