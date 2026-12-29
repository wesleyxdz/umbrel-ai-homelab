#!/bin/sh
# Installs the starterkit on a fresh Debian VM on Umbrel. Run as your normal user (not root):
#   sh install.sh        English
#   sh install.sh nl     Nederlands
set -e
[ "$(id -u)" = 0 ] && { echo "Do not run this as root, but as your own user (with sudo)."; exit 1; }
KIT=$(cd "$(dirname "$0")" && pwd)
case "${1:-en}" in en) EX="";; nl) EX=".nl";; *) echo "Usage: sh install.sh [en|nl]"; exit 2;; esac
t() { if [ -n "$EX" ]; then echo "$2"; else echo "$1"; fi; }

t "== Packages" "== Pakketten"
sudo apt-get update
sudo apt-get install -y python3 curl tmux earlyoom openssh-client ca-certificates

t "== Ookla Speedtest (for /speed)" "== Ookla Speedtest (voor /speed)"
if ! command -v speedtest >/dev/null; then
  case $(uname -m) in aarch64) A=aarch64;; x86_64) A=x86_64;; *) A="";; esac
  if [ -n "$A" ]; then
    T=$(mktemp -d); curl -fsSL "https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-linux-$A.tgz" | tar -xz -C "$T"
    sudo install -m 755 "$T/speedtest" /usr/local/bin/; rm -rf "$T"
  fi
fi

t "== Files" "== Bestanden"
mkdir -p "$HOME/homelab" "$HOME/.local/bin" "$HOME/projects" "$HOME/.config/homelab"
cp "$KIT"/homelab/*.py "$HOME/homelab/"
install -m 755 "$KIT/bin/tg" "$KIT/bin/wol-setup.sh" "$HOME/.local/bin/"
[ -f "$HOME/.config/homelab/config.env" ] || cp "$KIT/config.env.example$EX" "$HOME/.config/homelab/config.env"
chmod 700 "$HOME/.config/homelab"; chmod 600 "$HOME/.config/homelab/config.env"
[ -f "$HOME/CLAUDE.md" ] || [ -f "$HOME/.claude/CLAUDE.md" ] || { mkdir -p "$HOME/.claude"; cp "$KIT/CLAUDE.md.example$EX" "$HOME/.claude/CLAUDE.md"; }

t "== systemd services" "== systemd-diensten"
for f in "$KIT"/systemd/*; do
  sed -e "s#@USER@#$(id -un)#g" -e "s#@HOME@#$HOME#g" "$f" | sudo tee "/etc/systemd/system/$(basename "$f")" >/dev/null
done
sudo usermod -aG systemd-journal "$(id -un)"   # the watchdog reads earlyoom's messages
sudo systemctl daemon-reload
sudo systemctl enable --now earlyoom

echo
t "Installed. Still to do (see MANUAL.md):" "Klaar met installeren. Nog doen (zie HANDLEIDING.md):"
t " 1. Fill in ~/.config/homelab/config.env" " 1. ~/.config/homelab/config.env invullen"
t " 2. Install Claude Code, log in, connect the Umbrel MCP" " 2. Claude Code installeren, inloggen, Umbrel-MCP koppelen"
echo " 3. sudo systemctl enable --now homelab-bot.service homelab-notifier.timer homelab-netwatch.timer homelab-watchdog.timer claude-remote.service"
