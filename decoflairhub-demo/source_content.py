"""Read editorial content from the public export, without the legacy page scripts."""
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

OLD_SITE = "https://decoflair.ro/"
OLD_HOSTS = {"decoflair.ro", "www.decoflair.ro"}
ELEMENTS = {
    "a", "abbr", "b", "blockquote", "br", "caption", "code", "dd", "details",
    "div", "dl", "dt", "em", "figcaption", "figure", "h2", "h3", "h4", "hr", "i",
    "img", "li", "ol", "p", "section", "small", "span", "strong", "summary", "table",
    "tbody", "td", "th", "thead", "tr", "ul",
}
VOID = {"br", "hr", "img"}
DROP = {"button", "form", "iframe", "noscript", "object", "script", "style", "svg", "template", "title"}


def old_key(url):
    parsed = urlsplit(url)
    return unquote(parsed.path).rstrip("/") or "/", parsed.query


class EditorialHTML(HTMLParser):
    def __init__(self, source_url, base, routes, local_images, include_images):
        super().__init__()
        self.source_url = source_url
        self.base = base
        self.routes = routes
        self.local_images = local_images
        self.include_images = include_images
        self.parts = []
        self.skip = []

    def address(self, value):
        value = value.strip()
        if value.startswith("#"):
            return value
        absolute = urljoin(self.source_url, value)
        parsed = urlsplit(absolute)
        if parsed.scheme not in {"https", "http", "mailto", "tel"}:
            return ""
        if parsed.hostname in OLD_HOSTS and old_key(absolute) in self.routes:
            path = self.routes[old_key(absolute)]
            fragment = "#" + parsed.fragment if parsed.fragment else ""
            return f"{self.base}{path}index.html{fragment}"
        return absolute

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in DROP:
            self.skip.append(tag)
            return
        if self.skip:
            return
        if tag == "h1":
            tag = "h2"
        if tag not in ELEMENTS:
            return
        output = {}
        if attrs.get("id"):
            output["id"] = attrs["id"]
        if tag == "a" and attrs.get("href"):
            if address := self.address(attrs["href"]):
                output["href"] = address
        if tag == "img":
            if not self.include_images:
                return
            source = attrs.get("src", "")
            parsed = urlsplit(urljoin(self.source_url, source))
            if source in self.local_images:
                image = self.local_images[source]
            elif source and parsed.scheme == "https" and parsed.hostname in OLD_HOSTS:
                image = parsed.geturl()
            else:
                return
            output.update(src=image, alt=attrs.get("alt", ""), loading="lazy", decoding="async")
            for attr in ("width", "height"):
                if (attrs.get(attr) or "").isdigit():
                    output[attr] = attrs[attr]
        if tag in {"td", "th"}:
            for attr in ("colspan", "rowspan"):
                if (attrs.get(attr) or "").isdigit():
                    output[attr] = attrs[attr]
        packed = "".join(f' {key}="{escape(value)}"' for key, value in output.items())
        self.parts.append(f"<{tag}{packed}>")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.pop()
            return
        if tag == "h1":
            tag = "h2"
        if tag in ELEMENTS - VOID:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(escape(data, quote=False))


def editorial(source, source_url, base, routes, local_images=None, *, include_images=True):
    parser = EditorialHTML(source_url, base, routes, local_images or {}, include_images)
    parser.feed(source)
    parser.close()
    return "".join(parser.parts)
