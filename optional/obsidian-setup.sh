#!/bin/sh
# Optional: an Obsidian vault in ~/vault as the archive, kept in sync by Syncthing.
# Run as your normal user: sh optional/obsidian-setup.sh      (Dutch folder names: ... obsidian-setup.sh nl)
set -e
[ "$(id -u)" = 0 ] && { echo "Do not run this as root, but as your own user (with sudo)."; exit 1; }
sudo apt-get update
sudo apt-get install -y syncthing
V="$HOME/vault"
mkdir -p "$V"
new() { [ -e "$1" ] || cat > "$1"; }   # never overwrite a note
if [ "${1:-en}" = nl ]; then
  mkdir -p "$V/10 Projecten" "$V/20 Homelab" "$V/90 Lessen"
  new "$V/00 Start.md" <<'T'
# Start
- [[Inbox]]: losse ideeën en wensen
- **10 Projecten**: één notitie per project, met bovenaan `status:`
- **20 Homelab**: hoe alles is ingesteld, per apparaat of dienst
- **90 Lessen**: wat misging en hoe het is opgelost
T
  RULE='
## Archief (Obsidian)
- De vault staat in ~/vault. Lees eerst de projectnotitie voordat je aan een project begint.
- Na een mijlpaal: werk `status:` bovenaan de projectnotitie bij. Een opgelost probleem komt in "90 Lessen".
- Zet nooit wachtwoorden of tokens in de vault: die wordt naar andere apparaten gekopieerd.
- Verwijder geen notities; markeer ze als afgerond.'
else
  mkdir -p "$V/10 Projects" "$V/20 Homelab" "$V/90 Lessons"
  new "$V/00 Start.md" <<'T'
# Start
- [[Inbox]]: loose ideas and wishes
- **10 Projects**: one note per project, with `status:` at the top
- **20 Homelab**: how everything is set up, per device or service
- **90 Lessons**: what went wrong and how it was solved
T
  RULE='
## Archive (Obsidian)
- The vault is in ~/vault. Read the project note before starting on a project.
- After a milestone: update `status:` at the top of the project note. A solved problem goes into "90 Lessons".
- Never put passwords or tokens in the vault: it is copied to other devices.
- Do not delete notes; mark them as finished.'
fi
new "$V/Inbox.md" <<'T'
# Inbox
T
mkdir -p "$HOME/.claude"
grep -q '~/vault' "$HOME/.claude/CLAUDE.md" 2>/dev/null || printf '%s\n' "$RULE" >> "$HOME/.claude/CLAUDE.md"
sudo systemctl enable --now "syncthing@$(id -un).service"
echo
echo "Vault: $V   (rules for Claude added to ~/.claude/CLAUDE.md)"
echo "Next: connect Syncthing, see the manual, step 10."
