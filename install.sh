#!/bin/sh
# Starterkit installeren op een verse Debian-VM op Umbrel. Draai als je gewone gebruiker (niet root): sh install.sh
set -e
[ "$(id -u)" = 0 ] && { echo "Niet als root draaien, maar als je eigen gebruiker (met sudo)."; exit 1; }
KIT=$(cd "$(dirname "$0")" && pwd)

echo "== Pakketten"
sudo apt-get update
sudo apt-get install -y python3 curl tmux earlyoom openssh-client
sudo timedatectl set-timezone Europe/Amsterdam

echo "== Ookla Speedtest (voor /speed)"
if ! command -v speedtest >/dev/null; then
  case $(uname -m) in aarch64) A=aarch64;; x86_64) A=x86_64;; *) A="";; esac
  if [ -n "$A" ]; then
    T=$(mktemp -d); curl -fsSL "https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-linux-$A.tgz" | tar -xz -C "$T"
    sudo install -m 755 "$T/speedtest" /usr/local/bin/; rm -rf "$T"
  fi
fi

echo "== Bestanden"
mkdir -p "$HOME/homelab" "$HOME/.local/bin" "$HOME/projects" "$HOME/.config/homelab"
cp "$KIT"/homelab/*.py "$HOME/homelab/"
install -m 755 "$KIT/bin/tg" "$KIT/bin/wol-setup.sh" "$HOME/.local/bin/"
if [ ! -f "$HOME/.config/homelab/config.env" ]; then
  cp "$KIT/config.env.voorbeeld" "$HOME/.config/homelab/config.env"
  echo "!! Vul nu ~/.config/homelab/config.env in (nano ~/.config/homelab/config.env)"
fi
chmod 700 "$HOME/.config/homelab"; chmod 600 "$HOME/.config/homelab/config.env"
[ -f "$HOME/CLAUDE.md" ] || [ -f "$HOME/.claude/CLAUDE.md" ] || { mkdir -p "$HOME/.claude"; cp "$KIT/CLAUDE.md.voorbeeld" "$HOME/.claude/CLAUDE.md"; }

echo "== systemd-diensten"
for f in "$KIT"/systemd/*; do
  sed -e "s#@USER@#$(id -un)#g" -e "s#@HOME@#$HOME#g" "$f" | sudo tee "/etc/systemd/system/$(basename "$f")" >/dev/null
done
sudo usermod -aG systemd-journal "$(id -un)"   # watchdog leest earlyoom-meldingen
sudo systemctl daemon-reload
sudo systemctl enable --now earlyoom

echo
echo "Klaar met installeren. Nog doen (zie HANDLEIDING.md):"
echo " 1. config.env invullen        2. Claude Code installeren + inloggen + Umbrel-MCP koppelen"
echo " 3. sudo systemctl enable --now homelab-bot.service homelab-notifier.timer homelab-netwatch.timer homelab-watchdog.timer claude-remote.service"
