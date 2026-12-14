"""Interior editorial images and faithful manufacturer fallbacks."""
from media import section

MODERN_INTERIORS = {
    "interior-cover": ("living-chenare-1440.webp", "Living minimalist în tonuri de fildeș, cu chenare discrete", 1440, 810),
    "perete": ("interior-chenare-800.webp", "Chenare în ton salvie pe un perete luminos de hol", 800, 1000),
    "tavan": ("amenajare/cornisa-moderna.webp", "Cornișă continuă într-un dormitor grej, cu linii simple", 1080, 720),
    "lumina": ("amenajare/led-cornisa.webp", "Lumină indirectă deasupra unei cornișe albe, într-un interior modern", 1080, 720),
    "scafe": ("amenajare/led-scafa.webp", "Scafă modernă cu o linie de lumină caldă pe tavan", 1080, 720),
    "pardoseala": ("amenajare/pardoseala.webp", "Plintă albă pe parchet deschis, sub o consolă suspendată", 560, 470),
    "plinte": ("configuratoare/plinte.webp", "Plintă profilată, finisată în alb, într-un hol cu pardoseală de stejar", 768, 490),
    "caroiaj": ("showroom/caroiaj.webp", "Perete fildeș cu chenare decorative în două registre", 960, 640),
    "chenare-hol": ("amenajare/birou-chenare.webp", "Chenare albastru prăfuit într-un birou contemporan", 1080, 720),
    "chenare-dormitor": ("showroom/chenare-dormitor.webp", "Dormitor în roz stins cu chenare în același ton cu peretele", 960, 640),
    "panouri": ("amenajare/panouri-canelate.webp", "Dormitor modern cu panouri canelate, textile din in și lumină naturală", 1080, 720),
    "rozete": ("amenajare/tavan.webp", "Rozetă albă de tavan deasupra unei suspensii cu abajur simplu", 560, 470),
}


def interior_picture(key):
    if key in MODERN_INTERIORS:
        path, alt, width, height = MODERN_INTERIORS[key]
        return f"assets/{path}", alt, width, height
    photo, alt = section(key)
    return photo.public, alt, 960, 640
