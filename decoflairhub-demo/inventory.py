"""Public availability from the Deco&Flair migration export."""
from datetime import datetime
from html import escape
import re
from urllib.parse import quote

from migration_data import load

GENERATED = datetime.fromisoformat(load("meta.json")["generat"])
SNAPSHOT = GENERATED.strftime("%d.%m.%Y")


def availability(row):
    text = row["stoc_text"].strip()
    folded = text.casefold()
    raw_quantity = row["stoc_cantitate"].strip()
    quantity = int(raw_quantity) if raw_quantity.isdecimal() else None
    if row["in_stoc"] == "DA" and (quantity is None or quantity > 0):
        return {"state": "available", "quantity": quantity, "lead": ""}
    if quantity == 0 or re.search(r"epuizat|indisponibil|fără stoc|stoc zero", folded):
        return {"state": "unavailable", "quantity": 0, "lead": ""}
    if re.search(r"comand[ăa]|\b\d+\s*(zile|săptămâni|saptamani)\b", folded):
        return {"state": "order", "quantity": None, "lead": text if re.match(r"^\d+", text) else ""}
    return {"state": "confirm", "quantity": None, "lead": ""}


def stock_label(stock):
    state = stock["state"]
    quantity = stock["quantity"]
    if state == "available":
        count = f'{quantity:,}'.replace(",", ".") if quantity is not None else ""
        units = "unitate" if quantity == 1 else "unități"
        return f"În stoc · {count} {units}" if count else "În stoc"
    if state == "order":
        return "Disponibil la comandă"
    if state == "unavailable":
        return "Stoc epuizat"
    return "Disponibilitate la confirmare"


def stock_line(stock):
    return f'<span class="stock-state stock-{stock["state"]}">{escape(stock_label(stock))}</span>'


def stock_details(stock, source):
    lead = f'<p class="stock-note">Termen afișat: {escape(stock["lead"])} · confirmat la ofertare.</p>' if stock["lead"] else ""
    return (f'<div class="stock-details">{stock_line(stock)}{lead}'
            f'<p class="stock-note">Situație din <a href="{escape(source)}">Deco&amp;Flair.ro</a> la '
            f'<time datetime="{GENERATED.date().isoformat()}">{SNAPSHOT}</time>.</p></div>')


def stock_request(stock, title, code):
    state = stock["state"]
    label, request = {
        "order": ("Solicită ofertă", "Vă rog să îmi trimiteți o ofertă și termenul pentru produsul de mai jos."),
        "unavailable": ("Cere o notificare de stoc", "Vă rog să mă anunțați când revine în stoc produsul de mai jos."),
        "confirm": ("Verifică disponibilitatea", "Vă rog să îmi confirmați disponibilitatea pentru produsul de mai jos."),
    }[state]
    subject = quote(f"{label} · {code}")
    body = quote(f"Bună ziua,\n\n{request}\n\nProdus: {title}\nCod: {code}\n\nMulțumesc.")
    return (f'<a class="button" href="mailto:office@decoflair.ro?subject={subject}&amp;body={body}">{label}</a>'
            '<p class="stock-note">Cererea se deschide în aplicația ta de e-mail.</p>')
