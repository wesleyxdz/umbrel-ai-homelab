# Our setup, for inspiration

*[Nederlands](ONZE-OPSTELLING.md)* · [back to the start](../README.md)

This is what runs at our place. You need none of it to use the starterkit; take what you like. State: December 2026.

## The hardware

| Part | What it is for |
| --- | --- |
| **Raspberry Pi 5, 16 GB** | The server. 16 GB is what makes VMs next to the apps comfortable. |
| **Pironman 5 Max case** (SunFounder) | Turns the bare board into a small server: cooling, a little display, and room for NVMe inside the case. |
| **NVMe SSD** (about 480 GB) | Everything runs from it. Much faster than an SD card, and better suited to VMs and databases that write all day. |

**Why this combination:** the goal was a home server that is always on, uses little power, makes little noise and fits on a shelf. In one measurement with
five apps and the agent VM running: **48 °C, 5% CPU, 6.7 GB of RAM in use**. We have not measured its power use.

Heavy work goes to a gaming PC that is normally off. The bot wakes it.

## Apps on the Umbrel

| App | What we use it for |
| --- | --- |
| **Home Assistant** | The smart home in one place: Philips Hue lights, TV, washing machine, speaker. Claude can write and fix automations through its API. |
| **n8n** | Automations you can see and click together. Claude builds the workflow; the diagram goes into Obsidian. |
| **Portainer** | Docker containers that are not in the Umbrel App Store. |
| **Tailscale** | Reaching the Umbrel from outside, without open ports. |
| **Pironman 5 Max** | Controls the case: fans, lights, display. |

In Portainer:

| Container | What we use it for |
| --- | --- |
| **Scrutiny** | Watches the health of the NVMe SSD, so a dying disk does not come as a surprise. |
| **Syncthing** | Keeps the Obsidian archive the same on the VM and the phone. |

## Virtual machines

| VM | Size | What it is for |
| --- | --- | --- |
| **Agent VM** | 2 cores, 3 GB | Claude Code, Codex, the bot and all alerts. Always on. |
| **Build VM** | 3 cores, 8 GB | Compiling big projects. Off when not in use, so it costs no RAM. Claude starts and stops it. |

**Why two:** a heavy build cannot freeze the agent, and the agent can keep watching the build.

## Tailscale: how it all connects

Tailscale is a private network between your own devices. Each device gets a fixed name and address that works anywhere, and the traffic is encrypted.
Nothing is opened on the router. We use it for:

- **the phone away from home:** the Umbrel dashboard, Home Assistant and the agent VM, as if you were on the couch;
- **logging Claude in again** when that is needed, over SSH, from anywhere;
- **VM to VM:** VMs on the Umbrel cannot reach each other directly, but through Tailscale they can. That is how Claude works in the build VM;
- **the PC:** Claude can work on it over SSH once it is awake, only in the folders we agreed on.

## Claude Code and Codex

- **Claude Code** does the work: maintenance, scripts, builds, notes. Reachable through the Claude app on the phone.
- **Codex** is the second pair of eyes: it reviews a plan before we build, and searches big logs. It runs as a separate Linux user, without access to
  Claude's files or to the home network. Two models rarely make the same mistake.
- **House rules** are in `CLAUDE.md`. The most important one: *deleting always needs a yes first*.

## Obsidian: the archive

An AI session forgets everything when it ends. A folder of plain text files does not. So everything worth keeping goes into one Obsidian vault:

- **projects**, each with its status at the top;
- **the homelab**, how each device and service is set up;
- **lessons**, what went wrong and what fixed it.

Claude reads the note before it starts and updates it afterwards. We read the same notes in the Obsidian app on the phone. They are ordinary Markdown
files, so they stay readable without Obsidian, without Claude and without a subscription. A small timer copies Claude's own memory into the vault every
15 minutes, and a weekly check reports broken links and forgotten notes.

## More alerts we added

All plain Python, no AI:

- security advisories, filtered on the products we actually use;
- free games on Epic, once a day;
- progress of long builds;
- SSD health, through Scrutiny;
- a weekly backup of the agent VM.

The rule for all of them: say it once, say it again when it is solved, and otherwise stay quiet.

## What we learned

1. **Give the VM swap and earlyoom.** With 3 GB, one greedy process can otherwise freeze everything.
2. **Watch the watcher.** A bot that has died sends no alert. That is why there is a separate watchdog.
3. **Do not spend AI on checks.** A script every five minutes costs nothing; an AI every five minutes does.
4. **Freedom with a limit.** Give the AI wide freedom for routine work, and a hard stop at deleting.
5. **Write it down right away.** The fix you do not write down, you will look for again.
6. **Keep a copy somewhere else.** A backup on the same SSD is gone when the SSD is.
