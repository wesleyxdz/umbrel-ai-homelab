#!/bin/sh
# Optional: Codex CLI (OpenAI) next to Claude Code, as its own Linux user "codex" without sudo and without access to
# your home network. Run as your normal user: sh optional/codex-setup.sh
set -e
[ "$(id -u)" = 0 ] && { echo "Do not run this as root, but as your own user (with sudo)."; exit 1; }
KIT=$(cd "$(dirname "$0")/.." && pwd)
ME=$(id -un)

echo "== Packages"
sudo apt-get update
sudo apt-get install -y nodejs npm nftables ca-certificates git
sudo npm install -g @openai/codex

echo "== User codex and the shared folder /srv/codex"
id codex >/dev/null 2>&1 || sudo useradd -m -s /bin/bash codex
sudo usermod -aG codex "$ME"
sudo install -d -o codex -g codex -m 2770 /srv/codex
chmod 700 "$HOME"                      # codex must not read your tokens
sudo chmod 700 /home/codex             # and it keeps its own login to itself

echo "== Firewall: internet yes, home network no"
sudo install -m 644 "$KIT/optional/codex-firewall.nft" /etc/codex-firewall.nft
sudo install -m 644 "$KIT/optional/codex-firewall.service" /etc/systemd/system/codex-firewall.service
sudo systemctl daemon-reload
sudo systemctl enable codex-firewall.service
sudo systemctl restart codex-firewall.service

mkdir -p "$HOME/.local/bin"
install -m 755 "$KIT/optional/cx" "$HOME/.local/bin/cx"

echo
echo "Installed. Still to do:"
echo " 1. Log in with your ChatGPT account:  sudo -u codex -H codex login --device-auth"
echo " 2. Log out of the VM and back in (for the group codex)"
echo " 3. Test:  cx \"Say hello\""
