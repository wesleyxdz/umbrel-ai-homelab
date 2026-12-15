#!/bin/sh
# Maakt een SSH-sleutel die op de Umbrel ALLEEN een Wake-on-LAN-pakket mag versturen,
# en toont de regel die je in de Umbrel-terminal plakt.
set -e
. "$HOME/.config/homelab/config.env"
[ -n "$PC_MAC" ] && [ -n "$LAN_BROADCAST" ] || { echo "Vul eerst PC_MAC en LAN_BROADCAST in config.env in."; exit 1; }
MAC=$(echo "$PC_MAC" | tr -d ':-' | tr 'A-F' 'a-f')
[ ${#MAC} -eq 12 ] || { echo "PC_MAC ziet er niet uit als een MAC-adres: $PC_MAC"; exit 1; }
KEY="$HOME/.ssh/umbrel_wol"
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
[ -f "$KEY" ] || ssh-keygen -q -t ed25519 -N "" -C wol-agent-vm -f "$KEY"
FP=$(ssh-keygen -lf "$KEY.pub" | awk '{print $2}')
CFG="$HOME/.config/homelab/config.env"
grep -q "^SKIP_SSH_KEYS=.*$FP" "$CFG" || sed -i "s#^SKIP_SSH_KEYS=.*#SKIP_SSH_KEYS=$FP#" "$CFG"
CMD="python3 -c \\\"import socket;s=socket.socket(2,2);s.setsockopt(1,6,1);s.sendto(bytes.fromhex('ff'*6+'$MAC'*16),('$LAN_BROADCAST',9));print('WOL-OK')\\\""
echo
echo "Plak dit in de Umbrel-terminal (Settings → Advanced → Terminal → umbrelOS):"
echo "------------------------------------------------------------------"
cat <<EOT
mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys <<'EOF2'
command="$CMD",no-pty,no-port-forwarding,no-agent-forwarding,no-X11-forwarding $(cat "$KEY.pub")
EOF2
chmod 600 ~/.ssh/authorized_keys && echo KEY-OK
EOT
echo "------------------------------------------------------------------"
echo "Daarna testen: ssh -T -i ~/.ssh/umbrel_wol umbrel@$UMBREL_IP   (verwacht: WOL-OK)"
