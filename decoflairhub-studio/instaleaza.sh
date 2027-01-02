#!/usr/bin/env bash
# O singura data, pe serverul cu Codex, din /home/dfh/workspace. Face o copie separata a proiectului si porneste verificarea la 2 minute.
set -euo pipefail
RAMURA="claude/nice-thompson-sjrtrh"; LUCRU="${STUDIO_DIR:-$HOME/dfh-studio}"; SURSA="$(git remote get-url origin)"
for p in git codex python3 flock crontab; do command -v "$p" >/dev/null || { echo "Lipseste programul: $p"; exit 1; }; done
[ -d "$LUCRU/.git" ] || git clone --depth 50 --branch "$RAMURA" "$SURSA" "$LUCRU"
LINIE="*/2 * * * * PATH=$PATH bash $LUCRU/decoflairhub-studio/codex-ruleaza.sh >> $LUCRU/.git/studio.log 2>&1"
{ crontab -l 2>/dev/null | grep -v 'decoflairhub-studio/codex-ruleaza.sh' || true; echo "$LINIE"; } | crontab -
git -C "$LUCRU" push --dry-run -q origin "HEAD:$RAMURA" && echo "Gata. Codex verifica la 2 minute comenzile din Studio. Jurnal: $LUCRU/.git/studio.log"
