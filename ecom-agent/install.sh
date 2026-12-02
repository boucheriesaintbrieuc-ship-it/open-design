#!/usr/bin/env bash
# Installation globale de l'agent e-commerce dans ~/.claude (idempotent, ne supprime rien).
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_HOME:-$HOME/.claude}"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$DEST/backups/ecom-agent-$STAMP"
mkdir -p "$DEST/skills" "$DEST/agents" "$DEST/commands" "$DEST/ecom-agent/bin"

backup_copy() {  # $1 source, $2 destination ; sauvegarde la destination si elle diffère
  local s="$1" d="$2"
  if [ -e "$d" ] && ! diff -rq "$s" "$d" >/dev/null 2>&1; then
    mkdir -p "$BACKUP/$(dirname "${d#$DEST/}")"
    cp -a "$d" "$BACKUP/${d#$DEST/}"
    echo "  sauvegarde : $d -> $BACKUP/${d#$DEST/}"
  fi
  rm -rf "$d.tmp-ecom" && cp -a "$s" "$d.tmp-ecom" && rm -rf "$d" && mv "$d.tmp-ecom" "$d"
}

echo "== Skills"
for s in "$SRC"/skills/*/; do n=$(basename "$s"); backup_copy "$s" "$DEST/skills/$n"; echo "  $n"; done
echo "== Sous-agents"
for f in "$SRC"/agents/*.md; do backup_copy "$f" "$DEST/agents/$(basename "$f")"; done; ls "$SRC"/agents | wc -l
echo "== Commandes"
for f in "$SRC"/commands/*.md; do backup_copy "$f" "$DEST/commands/$(basename "$f")"; done; ls "$SRC"/commands | wc -l
echo "== Kit ecomkit"
backup_copy "$SRC/kit" "$DEST/ecom-agent/kit"
cp "$SRC/mcp/servers.json" "$DEST/ecom-agent/mcp-servers.json"
cat > "$DEST/ecom-agent/bin/ecomkit" <<WRAP
#!/usr/bin/env bash
[ -f "\$HOME/.ecom-agent/.env" ] && set -a && . "\$HOME/.ecom-agent/.env" && set +a
PYTHONPATH="$DEST/ecom-agent/kit\${PYTHONPATH:+:\$PYTHONPATH}" exec python3 -m ecomkit "\$@"
WRAP
chmod +x "$DEST/ecom-agent/bin/ecomkit"
python3 -c "import requests, PIL, openpyxl" 2>/dev/null || python3 -m pip install --user -q requests pillow openpyxl \
  || echo "  ATTENTION : installer requests pillow openpyxl (pip) manuellement"
mkdir -p "$HOME/.ecom-agent" && chmod 700 "$HOME/.ecom-agent"
[ -f "$HOME/.ecom-agent/.env" ] || { cp "$SRC/env.example" "$HOME/.ecom-agent/.env"; chmod 600 "$HOME/.ecom-agent/.env"; echo "  modèle de secrets : ~/.ecom-agent/.env (chmod 600)"; }

echo "== Serveurs MCP (portée utilisateur)"
if command -v claude >/dev/null 2>&1; then
  [ -f "$HOME/.ecom-agent/.env" ] && set -a && . "$HOME/.ecom-agent/.env" && set +a
  [ -f "$HOME/.claude.json" ] && cp "$HOME/.claude.json" "$BACKUP.claude.json.bak" 2>/dev/null || true
  python3 - "$SRC/mcp/servers.json" <<'PY' | while IFS=$'\t' read -r name json; do
import json, os, sys
for name, s in json.load(open(sys.argv[1]))["servers"].items():
    missing = [v for v in s["requires"] if not os.environ.get(v)]
    print(f"{name}\t{json.dumps(s['config']) if not missing else 'SKIP:' + ','.join(missing)}")
PY
    if claude mcp get "$name" >/dev/null 2>&1; then echo "  $name : déjà présent (inchangé)";
    elif [[ "$json" == SKIP:* ]]; then echo "  $name : non installé, clé manquante (${json#SKIP:})";
    else claude mcp add-json -s user "$name" "$json" >/dev/null && echo "  $name : installé"; fi
  done
else
  echo "  CLI claude introuvable : ajouter les serveurs de mcp/servers.json manuellement"
fi
echo
echo "Terminé. Vérifier : $DEST/ecom-agent/bin/ecomkit --help ; claude mcp list ; /add-product dans Claude Code."
[ -d "$BACKUP" ] && echo "Sauvegardes : $BACKUP"
