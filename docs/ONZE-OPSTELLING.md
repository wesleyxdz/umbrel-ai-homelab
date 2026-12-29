# Onze opstelling, ter inspiratie

*[English](OUR-SETUP.md)* · [terug naar het begin](../README.nl.md)

Dit draait er bij ons. Voor de starterkit heb je dit niet allemaal nodig; pak eruit wat je leuk vindt. Stand: december 2026.

## De hardware

| Onderdeel | Waarvoor |
| --- | --- |
| **Raspberry Pi 5, 16 GB** | De server. Dankzij 16 GB is er naast de apps genoeg ruimte voor VM's. |
| **Pironman 5 Max-behuizing** (SunFounder) | Maakt van het losse bordje een kleine server: koeling, een schermpje en plek voor NVMe in de kast. |
| **NVMe-ssd** (ongeveer 480 GB) | Alles draait hierop. Veel sneller dan een SD-kaart, en beter geschikt voor VM's en databases die de hele dag schrijven. |

**Waarom deze combinatie:** het doel was een thuisserver die altijd aan staat, weinig stroom gebruikt, weinig geluid maakt en op een plank past. Bij één meting,
met vijf apps en de agent-VM aan: **48 °C, 5% CPU en 6,7 GB RAM in gebruik**. Het stroomverbruik hebben we niet gemeten.

Zwaar werk gaat naar een game-pc die normaal uit staat. De bot zet hem aan.

## Apps op de Umbrel

| App | Waarvoor wij hem gebruiken |
| --- | --- |
| **Home Assistant** | Het slimme huis op één plek: Philips Hue-lampen, tv, wasmachine, speaker. Claude kan via de API automatiseringen maken en repareren. |
| **n8n** | Automatiseringen die je kunt zien en in elkaar klikken. Claude bouwt de workflow, het schema komt in Obsidian. |
| **Portainer** | Docker-containers die niet in de Umbrel App Store staan. |
| **Tailscale** | Van buitenaf bij de Umbrel zonder open poorten. |
| **Pironman 5 Max** | Bedient de behuizing: ventilatoren, verlichting, schermpje. |

In Portainer:

| Container | Waarvoor wij hem gebruiken |
| --- | --- |
| **Scrutiny** | Houdt de gezondheid van de NVMe-ssd bij, zodat een stervende schijf geen verrassing is. |
| **Syncthing** | Houdt het Obsidian-archief gelijk op de VM en de telefoon. |

## Virtuele machines

| VM | Grootte | Waarvoor |
| --- | --- | --- |
| **Agent-VM** | 2 cores, 3 GB | Claude Code, Codex, de bot en alle meldingen. Altijd aan. |
| **Bouw-VM** | 3 cores, 8 GB | Grote projecten compileren. Uit als hij niet nodig is, dan kost hij geen RAM. Claude zet hem aan en uit. |

**Waarom twee:** een zware build kan de agent niet laten vastlopen, en de agent kan de build in de gaten houden.

## Tailscale: hoe alles verbonden is

Tailscale is een privénetwerk tussen je eigen apparaten. Elk apparaat krijgt een vaste naam en een vast adres dat overal werkt, en het verkeer is versleuteld.
Op de router gaat niets open. Wij gebruiken het voor:

- **de telefoon buitenshuis:** het Umbrel-dashboard, Home Assistant en de agent-VM, alsof je op de bank zit;
- **Claude opnieuw inloggen** als dat nodig is, via SSH, waar je ook bent;
- **van VM naar VM:** VM's op de Umbrel kunnen elkaar niet rechtstreeks bereiken, maar via Tailscale wel. Zo werkt Claude in de bouw-VM;
- **de pc:** als die wakker is, kan Claude er via SSH op werken, alleen in de mappen die we hebben afgesproken.

## Claude Code en Codex

- **Claude Code** doet het werk: beheer, scripts, builds en notities. Bereikbaar via de Claude-app op de telefoon.
- **Codex** is het tweede paar ogen: hij kijkt een plan na voordat we bouwen en doorzoekt grote logs. Hij draait als aparte Linux-gebruiker, zonder toegang
  tot de bestanden van Claude of het thuisnetwerk. Twee modellen maken zelden dezelfde fout.
- **De huisregels** staan in `CLAUDE.md`. De belangrijkste: *voor verwijderen is altijd eerst een ja nodig*.

## Obsidian: het archief

Een AI-sessie vergeet alles zodra hij stopt. Een map met gewone tekstbestanden niet. Alles wat de moeite waard is, gaat daarom naar één Obsidian-vault:

- **projecten**, elk met de status bovenaan;
- **het homelab**, hoe elk apparaat en elke dienst is ingesteld;
- **lessen**, wat er misging en wat hielp.

Claude leest de notitie voordat hij begint en werkt hem daarna bij. Wij lezen dezelfde notities in de Obsidian-app op de telefoon. Het zijn gewone
Markdown-bestanden, dus ze blijven leesbaar zonder Obsidian, zonder Claude en zonder abonnement. Een kleine timer zet elk kwartier het eigen geheugen van Claude
in de vault, en een wekelijkse controle meldt kapotte links en vergeten notities.

## Meer meldingen die we erbij hebben gemaakt

Allemaal gewone Python, zonder AI:

- beveiligingslekken, gefilterd op de producten die we echt gebruiken;
- gratis games bij Epic, één keer per dag;
- voortgang van lange builds;
- gezondheid van de ssd, via Scrutiny;
- een wekelijkse back-up van de agent-VM.

De regel voor alles: meld het één keer, meld het nog eens als het is opgelost, en wees verder stil.

## Wat we hebben geleerd

1. **Geef de VM swap en earlyoom.** Met 3 GB kan één gulzig proces anders alles laten vastlopen.
2. **Bewaak de bewaker.** Een bot die dood is, stuurt geen melding. Daarom is er een aparte watchdog.
3. **Gebruik geen AI voor controles.** Een script elke vijf minuten kost niets, een AI elke vijf minuten wel.
4. **Ruimte met een grens.** Geef de AI veel vrijheid voor routinewerk, en een harde stop bij verwijderen.
5. **Schrijf het meteen op.** Een oplossing die je niet opschrijft, zoek je later opnieuw.
6. **Bewaar een kopie ergens anders.** Een back-up op dezelfde ssd ben je kwijt als de ssd stukgaat.
