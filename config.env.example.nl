# Kopieer naar ~/.config/homelab/config.env en vul in (chmod 600)
TELEGRAM_BOT_TOKEN=123456789:ABC...      # van @BotFather
TELEGRAM_CHAT_ID=123456789               # jouw eigen chat-ID (zie HANDLEIDING stap 3)
UMBREL_IP=192.168.1.10                   # IP van je Umbrel
MODEM_IP=192.168.1.1                     # IP van je router/modem (voor netwatch)
BOT_LANG=nl                              # taal van de bot en meldingen: en of nl
TEMP_MAX=75                              # °C: melding als de Umbrel warmer wordt
DISK_MAX=85                              # %: melding als de opslag voller wordt
# Pc aanzetten met Wake-on-LAN (/pc in de bot). Niet nodig? Laat het zo staan; zie HANDLEIDING stap 7.
PC_MAC=aa:bb:cc:dd:ee:ff                 # MAC-adres van de netwerkkaart van je pc
LAN_BROADCAST=192.168.1.255              # broadcast van je thuisnetwerk (IP-reeks met .255 aan het eind)
SKIP_SSH_KEYS=                           # vult wol-setup.sh zelf in (WoL-logins niet melden)
