# Umbrel AI Homelab

**Een kleine, zuinige thuisserver die altijd aan staat, en waar een AI op past** · versie 1.0 · door wesleyxdz

*[English](README.md)*

Een Raspberry Pi 5 met umbrelOS, en daarop **Claude Code** in een kleine VM. Hij is dag en nacht online, je praat ermee vanaf je telefoon, en een
**Telegram-bot** laat het weten als er iets mis is. Hier vind je alles om hetzelfde te bouwen: de scripts, een handleiding van A tot Z en een
rondleiding door onze eigen opstelling, ter inspiratie.

**Ga naar:** [waarom](#waarom-we-dit-hebben-gebouwd) · [hoe het eruitziet](#hoe-het-eruitziet) · [wat je krijgt](#wat-je-krijgt) · [onze opstelling](docs/ONZE-OPSTELLING.md) · [installeren](#installeren) · [veiligheid](#veiligheid-lees-dit-eerst) · [volledige handleiding](HANDLEIDING.md)

## Waarom we dit hebben gebouwd

Claude Code op een laptop stopt zodra de laptop dichtgaat. Een lange taak breekt dan af, en onderweg kun je er niet bij. Een grote pc de hele dag
aan laten staan, alleen daarvoor, is zonde van de stroom.

De Umbrel stond toch al dag en nacht aan. Dus is Claude Code daar ingetrokken, in een eigen VM:

- **Altijd online.** Hij start mee met de Umbrel en herstart zichzelf na een crash. Begin iets achter je bureau en kijk in de trein op je telefoon hoe het gaat.
- **Energiezuinig.** Een Raspberry Pi 5 doet het dagelijkse werk. De grote pc slaapt, en de bot zet hem alleen aan als hij nodig is.
- **Hij beheert de server waar hij op woont.** Via de ingebouwde MCP-server van Umbrel kan Claude apps, VM's en bestanden zien en bedienen, zover jij dat toestaat.
- **Een eigen kamer.** Claude werkt in een VM en niet op umbrelOS zelf. Gaat de VM stuk, dan maak je een nieuwe en blijven je apps gewoon draaien.
- **Meldingen kosten niets.** De bot en de controles zijn gewone Python-scripts. Geen AI, geen tokens.
- **Hij onthoudt.** Wat we leren gaat naar een archief in Obsidian, zodat een nieuwe sessie niet bij nul begint.

```text
 Telefoon ── Claude-app ──────────┐
   │                              ▼
   ├──── Telegram ◄──► ┌─────── Agent-VM (Debian) ───────┐
   │                   │ Claude Code   bot + meldingen   │
   ├──── Tailscale ──► │ Codex (opt.)  Obsidian (opt.)   │
   │                   └───────┬─────────────────────────┘
   │                           │ MCP
   └──── Tailscale ──► ┌───────▼─────────────────────────┐
                       │ umbrelOS: apps, VM's, bestanden │ ──► zet de pc aan
                       │ Raspberry Pi 5 · NVMe-ssd       │
                       └─────────────────────────────────┘
```

## Hoe het eruitziet

Een voorbeeld met verzonnen waarden. Je drukt op **📊 Status** en de bot antwoordt:

```text
🏠 Umbrel
🌡️ 48.0 °C · CPU 5%
🧠 RAM 40% · 💾 opslag 37%
📦 Home Assistant ✅, Tailscale ✅, n8n ⚠️ stopped
🖥️ VM's
🟢 agent-vm (running)
🔴 build-vm (stopped)
```

En meldingen komen vanzelf:

```text
⚠️ App n8n is niet actief (status: stopped)
✅ App n8n draait weer (duurde 10 min)

🌐 Internet is terug!
Weg sinds 03:12, duur ±18 min.
📡 Het modem was ook onbereikbaar (stroom of modem-herstart?)
```

Een probleem dat blijft duren, wordt **één keer** gemeld en niet elke vijf minuten.

## Wat je krijgt

| Knop | |
| --- | --- |
| 📊 Status | temperatuur, CPU, RAM, opslag, apps en VM's |
| 💻 Pc aan | zet je pc aan met Wake-on-LAN |
| ⚡ Speed | snelheidstest van je internet (Ookla) |

| Melding | Controle elke |
| --- | --- |
| Umbrel te warm of opslag bijna vol | 5 minuten |
| Een app ligt eruit of draait weer | 5 minuten |
| Een VM gaat aan of uit | 5 minuten |
| Updates voor apps en umbrelOS | 5 minuten |
| Iemand logt via SSH in op de Umbrel | 5 minuten |
| Internetstoring, met begin en duur (komt zodra je weer online bent) | 1 minuut |
| De bot, de meldingen of Claude Code is gestopt, of Claude is uitgelogd | 5 minuten |

Met `tg "build klaar"` stuur je jezelf een bericht vanuit elk script. De bot spreekt Nederlands en Engels.

**Optionele onderdelen**

| | Waarom |
| --- | --- |
| [Tailscale](HANDLEIDING.md#8-tailscale-overal-bij-kunnen) | overal van buitenaf bij kunnen zonder een poort open te zetten |
| [Codex](HANDLEIDING.md#9-optioneel-codex-voor-een-tweede-mening) | een tweede AI die de plannen van Claude nakijkt, als aparte gebruiker die niet in je thuisnetwerk kan |
| [Obsidian](HANDLEIDING.md#10-optioneel-obsidian-als-archief) | een archief dat jij en Claude allebei lezen en bijwerken, ook op je telefoon |

## Wat je nodig hebt

- Een Umbrel met de app **Machines** (getest op een Raspberry Pi 5 met 16 GB)
- Ruimte voor een Debian-VM: 2 cores, 3 GB RAM en 32 GB opslag
- Telegram
- Een Claude-abonnement (Pro of Max)
- Alleen voor Codex: een ChatGPT-account met toegang tot Codex

## Installeren

In de VM, als je gewone gebruiker (niet root):

```sh
sudo apt-get install -y git
git clone https://github.com/wesleyxdz/umbrel-ai-homelab
cd umbrel-ai-homelab
sh install.sh nl
```

Daarna:

1. Maak een bot met **@BotFather** en zet de token en je chat-ID in `~/.config/homelab/config.env`.
2. Installeer Claude Code, log in en koppel hem aan je Umbrel (**Settings → AI agents (MCP)**).
3. Zet alles aan:

   ```sh
   sudo systemctl enable --now homelab-bot.service homelab-notifier.timer \
        homelab-netwatch.timer homelab-watchdog.timer claude-remote.service
   ```

Elke stap staat in de **[handleiding](HANDLEIDING.md)**, van de VM maken tot opnieuw inloggen als Claude is uitgelogd.

## Veiligheid: lees dit eerst

- **Claude krijgt echte macht.** Met de handleiding krijgt de VM-gebruiker sudo zonder wachtwoord, en Claude mag op je Umbrel alles wat je in de
  MCP-instellingen toestaat. Sta alleen toe wat nodig is en maak back-ups.
- **De bot leest alleen op de Umbrel.** Hij gebruikt dezelfde MCP-token als Claude, maar de code weigert alles buiten een korte lijst leesacties.
  Die grens zit in het script, niet in de token.
- **De bot antwoordt alleen jou.** Berichten van een ander chat-ID worden genegeerd.
- **De Wake-on-LAN-sleutel kan maar één ding.** De Umbrel accepteert hem alleen om dat ene pakket te versturen, niet voor een shell.
- **Er gaan geen poorten open naar internet.**
- `config.env` en `~/.claude.json` bevatten tokens. Deel ze nooit.

## Wat er getest is

De scripts komen voort uit de opstelling die we elke dag gebruiken. Voor deze versie zijn beide installaties en de optionele scripts voor Codex en Obsidian
op een schone Debian 13 (arm64) gedraaid, en zijn de statusknop en de meldingen in beide talen nagelopen met nagemaakte gegevens. Niet getest: Umbrels met een x86-processor, Syncthing vanaf nul koppelen, en
inloggen bij Codex vanaf een verse installatie.

## Maak het van jezelf

Een nieuwe knop is één `cmd_*`-functie in `homelab/bot.py`, een nieuwe melding één `check_*`-functie in `homelab/notifier.py`. Of vraag het aan
Claude. Ideeën staan in [onze opstelling](docs/ONZE-OPSTELLING.md).

## Licentie

[MIT](LICENSE). Gebruik op eigen risico. Dit is een hobbyproject en staat los van Umbrel, Anthropic, OpenAI, Telegram, Tailscale, Obsidian en de
andere producten die hier genoemd worden.
