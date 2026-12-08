#!/bin/sh
# Construieste cele doua variante ale OCMOD-ului in out/.
#   decoflair-pret-zero-oferta.ocmod.zip           -> butonul duce la Contact
#   decoflair-pret-zero-oferta-whatsapp.ocmod.zip  -> butonul deschide WhatsApp
set -e
cd "$(dirname "$0")"
WA=40765740280
JS=upload/catalog/view/javascript/decoflair/pret-zero.js
mkdir -p out
rm -f out/*.ocmod.zip

(cd src && zip -qrX ../out/decoflair-pret-zero-oferta.ocmod.zip install.xml upload)

TMP=$(mktemp -d)
cp -R src/. "$TMP"
sed -i "s/whatsapp: ''/whatsapp: '$WA'/" "$TMP/$JS"
grep -q "whatsapp: '$WA'" "$TMP/$JS"
(cd "$TMP" && zip -qrX "$OLDPWD/out/decoflair-pret-zero-oferta-whatsapp.ocmod.zip" install.xml upload)
rm -rf "$TMP"
ls -l out
