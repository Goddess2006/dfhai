#!/bin/sh
# Construieste out/decoflair-whatsapp-info-v<VER>.ocmod.zip
# Versiunea e in numele fisierului (OpenCart respinge "... (1).zip") si in ?v= (cache Cloudflare).
set -e
cd "$(dirname "$0")"
VER=100
mkdir -p out
rm -f out/*.ocmod.zip
TMP=$(mktemp -d)
cp -R src/. "$TMP"
sed -i "s/__VER__/$VER/g" "$TMP/install.xml"
(cd "$TMP" && zip -qrX "$OLDPWD/out/decoflair-whatsapp-info-v$VER.ocmod.zip" install.xml upload)
rm -rf "$TMP"
ls -l out
