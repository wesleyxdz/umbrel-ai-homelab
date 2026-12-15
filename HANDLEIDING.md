# Starterkit: Claude Code + Telegram-bot op je Umbrel

Hiermee krijg je dezelfde opzet als bij mij:
- **Claude Code** in een Debian-VM op de Umbrel. Het beheert je Umbrel via de ingebouwde MCP-koppeling en is
  ook te bedienen vanaf je telefoon (Remote Control in de Claude-app).
- Een **Telegram-bot** met knoppen (`/status`, `/pc` en `/speed`) en automatische meldingen:
  - Umbrel te warm of opslag te vol
  - een app ligt eruit
  - VM aan of uit, updates beschikbaar, SSH-logins op de Umbrel
  - internetstoringen (met hoe lang ze duurden)
  - een dienst van de VM is uitgevallen

  De bot en de meldingen zijn gewone Python-scripts, dus ze **kosten geen Claude-tokens**.

Je hebt nodig: een Umbrel (getest op een Pi 5 met umbrelOS en de app Machines), een Claude-abonnement
(Pro of Max) en Telegram.

---

## 1. De VM maken
1. Umbrel → **Machines** → nieuwe machine → **Debian (Server)**. Geef hem 2 cores, 3 GB RAM en minimaal 32 GB opslag.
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
Zet de map `umbrel-starterkit` in de VM (scp, USB of de Umbrel-share) en draai:
```sh
cd umbrel-starterkit && sh install.sh
```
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
- Druk in Telegram op **📊 Status**. Je krijgt dan temperatuur, RAM, opslag, apps en VM's te zien.
- **claude-remote** start `claude remote-control` in tmux. In de Claude-app (telefoon of claude.ai → Code)
  verschijnt de sessie dan als "Thuis-agent", en vanaf daar kun je je VM bedienen.

## 7. Pc aanzetten met de bot (Wake-on-LAN)
Uit de VM werkt Wake-on-LAN niet rechtstreeks, want een broadcast komt niet door de NAT van de Umbrel.
De VM vraagt het daarom aan de Umbrel. Dat gaat met een SSH-sleutel die op de Umbrel **alleen** dat ene
pakket mag versturen; een shell of iets anders kan er niet mee.
1. Zoek het **MAC-adres** van je pc op (Windows: `ipconfig /all` → "Fysiek adres" van de bekabelde netwerkkaart).
2. Vul `PC_MAC` en `LAN_BROADCAST` in `config.env` in. Is je pc-IP bijvoorbeeld 192.168.1.23, dan is
   LAN_BROADCAST `192.168.1.255`.
3. Draai `wol-setup.sh`. Dat maakt de sleutel en toont een blok tekst.
4. Plak dat blok in de Umbrel-terminal (**Settings → Advanced settings → Terminal → umbrelOS**). Je ziet dan `KEY-OK`.
5. Test vanuit de VM: `ssh -T -i ~/.ssh/umbrel_wol umbrel@<UMBREL_IP>`. Bij de eerste keer typ je `yes`,
   daarna zie je `WOL-OK`. Druk vanaf nu in Telegram op **💻 Pc aan**.
6. Gaat de pc niet aan, zet dan Wake-on-LAN aan in de **BIOS** en bij de netwerkkaart in Windows
   (Apparaatbeheer → netwerkkaart → Energiebeheer en Geavanceerd → "Wake on Magic Packet"). Zet ook
   **Snel opstarten** uit. Werkt alleen met een kabel, niet via wifi.

Intrekken: verwijder op de Umbrel de regel met `wol-agent-vm` uit `~/.ssh/authorized_keys`.

## 8. Optioneel
- **Tailscale** (van buitenaf bij de VM, zonder poorten open te zetten):
  ```sh
  curl -fsSL https://tailscale.com/install.sh | sh && sudo tailscale up
  ```
  Open daarna de login-link.
- **Downloads-share van de Umbrel** in de VM koppelen (zodat Claude bij je Downloads kan):
  ```sh
  sudo apt-get install -y cifs-utils && mkdir -p ~/downloads
  sudo mount -t cifs "//<UMBREL_IP>/<share-naam>/Downloads" ~/downloads -o username=umbrel,uid=$(id -u),gid=$(id -g)
  ```
  De share-naam en het wachtwoord staan in Umbrel → Files → Network. Wil je dat de share na een herstart
  vanzelf terugkomt, zet hem dan in `/etc/fstab` met een credentials-bestand (chmod 600).

---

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
  `BUTTONS`, `KEYBOARD` en `HELP`. Daarna `sudo systemctl restart homelab-bot`. Je kunt het ook gewoon aan Claude vragen.
- Een nieuwe melding maken: in `~/homelab/notifier.py` een `check_*`-functie toevoegen met `a.check(...)`
  (aan/uit-toestand, plus melding bij herstel) of `a.once(...)` (eenmalig), en die opnemen in `main()`.
- Grenzen aanpassen: `TEMP_MAX` en `DISK_MAX` in `config.env`.

**Veiligheid:** `config.env` en `~/.claude.json` bevatten tokens. Deel ze nooit en laat ze op chmod 600 staan.
De bot reageert alleen op jouw chat-ID.
