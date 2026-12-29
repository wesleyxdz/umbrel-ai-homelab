# Handleiding: Claude Code + Telegram-bot op je Umbrel

*[English](MANUAL.md)*

Je hebt nodig: een Umbrel (getest op een Pi 5 met umbrelOS en de app Machines), een Claude-abonnement (Pro of Max) en Telegram.

## 1. De VM maken
1. Umbrel → **Machines** → nieuwe machine → **Debian (Server)**. Geef hem 2 cores, 3 GB RAM en minimaal 32 GB opslag.
   Zet in de instellingen van de VM **autostart** aan, dan komt hij terug na een stroomstoring of update.
2. Maak bij de installatie een gebruiker aan, bijvoorbeeld `agent`, en log in via de console of SSH.
3. Geef die gebruiker sudo zonder wachtwoord. Claude werkt dan zonder steeds te vragen:
   ```sh
   su -c "apt-get install -y sudo && echo 'agent ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/agent"
   ```
4. Extra swapruimte voorkomt vastlopen bij weinig RAM (optioneel, aanrader):
   ```sh
   sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```

## 2. De starterkit installeren
```sh
sudo apt-get install -y git
git clone https://github.com/wesleyxdz/umbrel-ai-homelab
cd umbrel-ai-homelab && sh install.sh nl
```
Met `nl` zijn de bot, de meldingen en het CLAUDE.md-voorbeeld Nederlands; zonder `nl` Engels. Later wisselen: `BOT_LANG` in
`config.env`, daarna `sudo systemctl restart homelab-bot`.

Tijden in meldingen volgen de tijdzone van de VM. Klopt die niet: `sudo timedatectl set-timezone Europe/Amsterdam`.

Het script installeert:
- python3, tmux, earlyoom en de Ookla Speedtest-CLI
- de scripts in `~/homelab` en het commando `tg` in `~/.local/bin`
- de systemd-diensten (staan nog uit)

## 3. Telegram-bot aanmaken
1. Stuur in Telegram een bericht naar **@BotFather**: `/newbot` → kies een naam → je krijgt een **token**.
2. Stuur je nieuwe bot één bericht (bijvoorbeeld "hoi").
3. Open in een browser `https://api.telegram.org/bot<TOKEN>/getUpdates`. Bij `"chat":{"id":…}` staat je **chat-ID**.
   Doe dit voordat de bot draait; daarna neemt de bot die berichten zelf op.
4. Vul in de VM de config in:
   ```sh
   nano ~/.config/homelab/config.env     # token, chat-ID, IP van Umbrel en modem
   ```
5. Test of het werkt: `~/.local/bin/tg "test"`. Daarna moet er een bericht in Telegram staan.

## 4. Claude Code installeren
```sh
curl -fsSL https://claude.ai/install.sh | bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && . ~/.bashrc
cd ~/projects && claude         # log in met je Claude-account (link openen in de browser)
```
Pas daarna `~/.claude/CLAUDE.md` aan (het voorbeeld is al neergezet). Daarin staan de huisregels voor Claude,
zoals "verwijderen altijd eerst vragen". Vul je naam en IP's in.

## 5. Umbrel-MCP koppelen (Claude bestuurt de Umbrel)
1. Umbrel → **Settings → AI agents (MCP)**. Zet de toegang aan, kies wat Claude mag (apps, machines,
   bestanden, systeem) en kopieer de **token**.
2. Koppel hem in de VM (vul je eigen IP en token in):
   ```sh
   claude mcp add --scope user --transport http umbrel http://<UMBREL_IP>/mcp --header "Authorization: Bearer <TOKEN>"
   claude mcp list               # moet tonen: umbrel ✔ Connected
   ```
   De bot en de notifier lezen deze token uit `~/.claude.json` en gebruiken hem **alleen voor leesacties**.

## 6. Alles aanzetten
```sh
sudo systemctl enable --now homelab-bot.service homelab-notifier.timer homelab-netwatch.timer \
     homelab-watchdog.timer claude-remote.service
```
- Stuur je bot `/start` en druk op **📊 Status**. Je krijgt dan temperatuur, RAM, opslag, apps en VM's te zien.
- **claude-remote** start `claude remote-control` in tmux. In de Claude-app (telefoon of claude.ai → Code)
  verschijnt de sessie dan als "home-agent", en vanaf daar kun je je VM bedienen.

## 7. Pc aanzetten met de bot (Wake-on-LAN)
Uit de VM werkt Wake-on-LAN niet rechtstreeks, want een broadcast komt niet door de NAT van de Umbrel.
De VM vraagt het daarom aan de Umbrel. Dat gaat met een SSH-sleutel die op de Umbrel **alleen** dat ene
pakket mag versturen; een shell of iets anders kan er niet mee.
1. Zoek het **MAC-adres** van je pc op (Windows: `ipconfig /all` → "Fysiek adres" van de bekabelde netwerkkaart).
2. Vul `PC_MAC` en `LAN_BROADCAST` in `config.env` in. Is je pc-IP bijvoorbeeld 192.168.1.23, dan is
   LAN_BROADCAST `192.168.1.255`.
3. Draai `~/.local/bin/wol-setup.sh`. Dat maakt de sleutel en toont een blok tekst.
4. Plak dat blok in de Umbrel-terminal (**Settings → Advanced settings → Terminal → umbrelOS**). Je ziet dan `KEY-OK`.
5. Test vanuit de VM: `ssh -T -i ~/.ssh/umbrel_wol umbrel@<UMBREL_IP>`. Bij de eerste keer typ je `yes`,
   daarna zie je `WOL-OK`. Druk vanaf nu in Telegram op **💻 Pc aan**.
6. Gaat de pc niet aan, zet dan Wake-on-LAN aan in de **BIOS** en bij de netwerkkaart in Windows
   (Apparaatbeheer → netwerkkaart → Energiebeheer en Geavanceerd → "Wake on Magic Packet"). Zet ook
   **Snel opstarten** uit. Werkt alleen met een kabel, niet via wifi.

Intrekken: verwijder op de Umbrel de regel met `wol-agent-vm` uit `~/.ssh/authorized_keys`.

## 8. Tailscale: overal bij kunnen
Tailscale is een versleuteld privénetwerk tussen je eigen apparaten. Je zet niets open op je router, en elk apparaat houdt overal dezelfde naam en hetzelfde
adres. Het is optioneel, maar je hebt het ook nodig om Claude opnieuw in te loggen als je niet thuis bent (stap 11).

1. Maak een account op [tailscale.com](https://tailscale.com) en installeer de app op je **telefoon** en computer.
2. **De Umbrel:** installeer **Tailscale** uit de Umbrel App Store en log in. Je Umbrel-dashboard en apps zijn nu van buitenaf bereikbaar.
3. **De VM:** dat is een aparte machine, dus die krijgt een eigen Tailscale:
   ```sh
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up --hostname agent-vm      # open de login-link
   ```
4. Voor SSH van buitenaf moet de SSH-server in de VM staan. Zo niet: `sudo apt-get install -y openssh-server`. Test het met mobiele data:
   `ssh agent@agent-vm`.
5. Zet voor apparaten die altijd bereikbaar moeten zijn, zoals de VM, **key expiry** uit in de beheerpagina van Tailscale (Machines → ⋯ → Disable key expiry).
   Anders vallen ze na een tijd uit je netwerk en moet je daar opnieuw inloggen.

VM's op de Umbrel kunnen elkaar niet rechtstreeks bereiken. Met Tailscale in allebei lukt dat wel.

## 9. Optioneel: Codex voor een tweede mening
[Codex](https://github.com/openai/codex) is de programmeer-agent van OpenAI. Wij laten hem de plannen van Claude nakijken en grote logs doorzoeken: een ander
model ziet andere fouten. Hij krijgt een eigen Linux-gebruiker, `codex`, **zonder sudo**, zonder toegang tot je thuismap (en je tokens), en met een firewall die
internet toestaat, maar je thuisnetwerk, de Umbrel en Tailscale blokkeert.
```sh
sh optional/codex-setup.sh
sudo -u codex -H codex login --device-auth     # inloggen met je ChatGPT-account
```
Log uit de VM en weer in, en test het:
```sh
cx "Zeg hallo"
```
- Codex werkt in `/srv/codex`. Zet daar de bestanden neer die hij mag lezen of aanpassen.
- Claude kan hem gebruiken met een regel in `~/.claude/CLAUDE.md`: *Zet een groot plan in /srv/codex/PLAN.md en laat Codex het nakijken met
  `cx "Review PLAN.md"`.*
- `cx` start niet als de firewall uit staat.
- Bijwerken: `sudo npm install -g @openai/codex@latest`.

## 10. Optioneel: Obsidian als archief
**Waarom:** een sessie vergeet alles zodra hij stopt. Notities niet. In een [Obsidian](https://obsidian.md)-vault houdt Claude bij hoe elk project ervoor staat,
hoe alles is ingesteld en wat er eerder misging. Jij leest en bewerkt dezelfde notities op je telefoon. Het zijn gewone Markdown-bestanden, dus ze blijven van jou.

1. In de VM:
   ```sh
   sh optional/obsidian-setup.sh nl
   ```
   Dit maakt `~/vault` met een eenvoudige indeling, installeert Syncthing en zet de regels voor het archief in `~/.claude/CLAUDE.md`.
2. **Syncthing op de Umbrel** (dan is je telefoon niet afhankelijk van de VM): installeer **Portainer** uit de App Store en maak een stack met de inhoud van
   `optional/syncthing-compose.yml`. Open `http://<UMBREL_IP>:8388` en **stel meteen een wachtwoord in** (Acties → Instellingen → GUI).
3. **Syncthing in de VM** heeft zijn pagina alleen op de VM zelf. Open hem via SSH vanaf je computer en ga naar `http://localhost:8384`:
   ```sh
   ssh -L 8384:localhost:8384 agent@agent-vm
   ```
4. Koppel de twee: kies op de pagina van de VM **Extern apparaat toevoegen**, vul het apparaat-ID van de Umbrel in en geef als adres
   `tcp://<UMBREL_IP>:22000`. Accepteer het aan de andere kant. Voeg daarna in de VM de map `~/vault` toe, deel die met de Umbrel en kies daar `/vault` als pad.
5. **Op je telefoon:** installeer Obsidian en een Syncthing-app (op Android bijvoorbeeld Syncthing-Fork), koppel die op dezelfde manier aan de Syncthing van de
   Umbrel en open de map als vault. Zoek voor een iPhone uit welke Syncthing-app met Obsidian werkt; dat hebben wij niet geprobeerd.

**Zet nooit wachtwoorden of tokens in de vault.** Die wordt naar elk apparaat gekopieerd. En synchroniseren is geen back-up: een verwijderde notitie is overal weg.

## 11. Claude is uitgelogd: opnieuw inloggen
Eens in de zoveel tijd wil Claude Code dat je opnieuw inlogt. Remote Control werkt dan niet meer, dus vanuit de Claude-app kun je het niet oplossen. De watchdog
stuurt een Telegram-bericht: *Claude Code is uitgelogd (log opnieuw in)*. Daarna:

1. Open SSH naar de VM. Op je telefoon kan dat met een SSH-app zoals Termius, buitenshuis via Tailscale:
   ```sh
   ssh agent@agent-vm
   ```
   Geen Tailscale? Gebruik thuis de console van de VM in Umbrel (**Machines**), of maak in de instellingen van de VM een port forward naar poort 22.
2. Log in: open de link, geef toestemming en plak de code terug.
   ```sh
   claude auth login
   ```
3. Herstart Remote Control:
   ```sh
   sudo systemctl restart claude-remote
   ```
4. De sessie "home-agent" staat weer in de Claude-app. De bot en de meldingen bleven al die tijd werken, want die hebben Claude niet nodig.

## 12. Optioneel: Downloads van de Umbrel in de VM
Zodat Claude bij je Downloads kan:
```sh
sudo apt-get install -y cifs-utils && mkdir -p ~/downloads
sudo mount -t cifs "//<UMBREL_IP>/<share-naam>/Downloads" ~/downloads -o username=umbrel,uid=$(id -u),gid=$(id -g)
```
De share-naam en het wachtwoord staan in Umbrel → Files → Network. Wil je dat de share na een herstart vanzelf terugkomt, zet hem dan in `/etc/fstab` met een
credentials-bestand (chmod 600).

## Beheer en problemen
| Wat | Commando |
| --- | --- |
| Bot reageert niet | `systemctl status homelab-bot` · `sudo journalctl -u homelab-bot -n 30` |
| Meldingen nalopen | `sudo journalctl -u homelab-notifier -n 30` |
| Script met de hand draaien | `python3 -I ~/homelab/notifier.py` |
| Remote Control-sessie bekijken | `tmux attach -t rc` (verlaten met Ctrl-b d) |
| Bericht sturen vanuit een script | `tg "build klaar"` |

- Roep **zelf nooit `getUpdates`** aan terwijl de bot draait. Dat steelt berichten of geeft fout 409.
- Een nieuwe knop maken: in `~/homelab/bot.py` een `cmd_*`-functie toevoegen en die opnemen in `COMMANDS`,
  `BUTTONS`, `KEYBOARD`, `HELP` en `MENU`. Daarna `sudo systemctl restart homelab-bot`. Je kunt het ook gewoon aan Claude vragen.
- Een nieuwe melding maken: in `~/homelab/notifier.py` een `check_*`-functie toevoegen met `a.check(...)`
  (aan/uit-toestand, plus melding bij herstel) of `a.once(...)` (eenmalig), en die opnemen in `main()`.
- Grenzen aanpassen: `TEMP_MAX` en `DISK_MAX` in `config.env`.
- Gebruik je Remote Control niet? Haal `claude-remote.service` uit `SERVICES` in `~/homelab/watchdog.py`, anders meldt hij dat die niet draait.

**Veiligheid:** `config.env` en `~/.claude.json` bevatten tokens. Deel ze nooit en laat ze op chmod 600 staan.
De bot reageert alleen op jouw chat-ID.
