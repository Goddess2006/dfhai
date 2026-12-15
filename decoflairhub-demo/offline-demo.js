(async () => {
  const virtual = "https://demo.invalid";
  const hosted = "https://decoflairhub-demo.nmcromania-5784.chatgpt.site";
  const frame = document.getElementById("storefront");
  const status = document.getElementById("status");
  const bundle = document.getElementById("bundle");
  const decode = value => Uint8Array.from(atob(value), character => character.charCodeAt(0));
  try {
    const compressed = new Blob([decode(bundle.textContent)]);
    bundle.remove();
    const response = new Response(compressed.stream().pipeThrough(new DecompressionStream("gzip")));
    const { pages, resources } = await response.json();
    const urls = new Map();
    const normalize = path => path.replace(/\/index\.html$/, "/");
    const routeFor = path => {
      const route = normalize(path);
      if (route in pages) return route;
      const directory = route + "/";
      return directory in pages ? directory : null;
    };
    const relative = (value, route) => new URL(value, virtual + route);
    const resource = (value, route = "/") => {
      const address = relative(value, route);
      if (address.origin !== virtual) return value;
      const key = decodeURIComponent(address.pathname.slice(1));
      if (!(key in resources)) return value;
      if (!urls.has(key)) {
        const [type, bits] = resources[key];
        urls.set(key, URL.createObjectURL(new Blob([decode(bits)], { type })));
      }
      return urls.get(key) + address.hash;
    };
    const textOf = path => new TextDecoder().decode(decode(resources[path][1]));
    const move = address => {
      const url = new URL(address);
      if (url.origin !== virtual && url.origin !== hosted) return false;
      const route = routeFor(url.pathname);
      if (!route) return false;
      const target = route + url.hash;
      if (location.hash.slice(1) === target) reveal(url.hash);
      else location.hash = target;
      return true;
    };
    window.decoFlairBundle = { move, resource };
    let currentRoute = "";
    let currentAnchor = "";
    function reveal(anchor) {
      const doc = frame.contentDocument;
      if (!doc) return;
      if (anchor) doc.getElementById(decodeURIComponent(anchor.slice(1)))?.scrollIntoView();
      else frame.contentWindow.scrollTo(0, 0);
    }
    function render() {
      const address = relative(location.hash.startsWith("#/") ? location.hash.slice(1) : "/", "/");
      const route = routeFor(address.pathname) ?? "/";
      currentAnchor = address.hash;
      if (currentRoute === route) {
        reveal(currentAnchor);
        return;
      }
      currentRoute = route;
      const page = new DOMParser().parseFromString(pages[route], "text/html");
      for (const element of page.querySelectorAll("[src], [srcset], [data-photo]")) {
        for (const attr of ["src", "data-photo"]) {
          if (element.hasAttribute(attr)) element.setAttribute(attr, resource(element.getAttribute(attr), route));
        }
        if (element.hasAttribute("srcset")) {
          const candidates = element.getAttribute("srcset").split(",").map(entry => {
            const [source, ...descriptor] = entry.trim().split(/\s+/);
            return [resource(source, route), ...descriptor].join(" ");
          });
          element.setAttribute("srcset", candidates.join(", "));
        }
      }
      for (const link of page.querySelectorAll('link[rel="stylesheet"]')) {
        const path = relative(link.getAttribute("href"), route).pathname;
        const style = page.createElement("style");
        style.textContent = textOf(path.slice(1)).replace(/url\(\s*['"]?([^\s)'"]+)['"]?\s*\)/g,
          (_, value) => `url("${resource(value, path)}")`);
        link.replaceWith(style);
      }
      const setup = page.createElement("script");
      setup.textContent = `(${connectPage})(${JSON.stringify(route)}, ${JSON.stringify(virtual)});`;
      page.head.prepend(setup);
      const notice = page.querySelector(".demo");
      if (notice) notice.textContent = "Demo Deco&Flair Hub · Prețuri din catalogul de migrare";
      document.title = page.title;
      frame.srcdoc = "<!doctype html>" + page.documentElement.outerHTML;
    }
    frame.addEventListener("load", () => {
      if (!frame.hasAttribute("srcdoc")) return;
      status.hidden = true;
      frame.hidden = false;
      requestAnimationFrame(() => reveal(currentAnchor));
    });
    window.addEventListener("hashchange", render);
    render();
  } catch (error) {
    console.error(error);
    status.textContent = "Fișierul nu s-a putut deschide. Încearcă să îl deschizi într-un browser actual.";
  }
})();

function connectPage(route, virtual) {
  const bundled = window.parent.decoFlairBundle;
  const resolve = value => new URL(value, virtual + route).href;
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
