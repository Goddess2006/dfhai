#!/usr/bin/env bash
# O singura data, pe serverul cu Codex, din /home/dfh/workspace. Face o copie separata a proiectului si porneste verificarea la 2 minute.
set -euo pipefail
RAMURA="claude/nice-thompson-sjrtrh"; LUCRU="${STUDIO_DIR:-$HOME/dfh-studio}"; SURSA="$(git remote get-url origin)"
for p in git codex python3 flock timeout; do command -v "$p" >/dev/null || { echo "Lipseste programul: $p"; exit 1; }; done
codex login status >/dev/null 2>&1 || echo "Atentie: Codex nu pare conectat pentru acest utilizator. Ruleaza: codex login"
[ -d "$LUCRU/.git" ] || git clone -q --depth 50 --branch "$RAMURA" "$SURSA" "$LUCRU"
# aceleasi drepturi de trimitere ca in proiectul principal
if [ "$(git rev-parse --show-toplevel)" != "$LUCRU" ]; then
  git config --local --get-regexp '^(credential|http|core\.sshcommand)' 2>/dev/null | while read -r cheie val; do git -C "$LUCRU" config --local --replace-all "$cheie" "$val"; done || true
fi
git -C "$LUCRU" fetch -q origin "$RAMURA"
git -C "$LUCRU" push --dry-run -q origin "FETCH_HEAD:refs/heads/$RAMURA" || { echo "Nu am drept de push din $LUCRU. Verifica accesul la GitHub al acestui utilizator."; exit 1; }
COMANDA="bash $LUCRU/decoflairhub-studio/codex-ruleaza.sh >> $LUCRU/.git/studio.log 2>&1"
if command -v crontab >/dev/null && { { crontab -l 2>/dev/null | grep -v 'decoflairhub-studio/codex-ruleaza.sh' || true; echo "*/2 * * * * PATH=$PATH ${CODEX_HOME:+CODEX_HOME=$CODEX_HOME }$COMANDA"; } | crontab -; }; then
  echo "Gata. Codex verifica la 2 minute comenzile din Studio."
else
  # fara crontab: un proces separat, care se opreste la repornirea serverului
  setsid nohup bash -c "while sleep 120; do $COMANDA; done" >/dev/null 2>&1 &
  echo "Gata, fara crontab. Dupa repornirea serverului, ruleaza din nou aceasta comanda."
fi
echo "Jurnal: $LUCRU/.git/studio.log"
