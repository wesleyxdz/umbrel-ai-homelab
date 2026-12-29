# Umbrel AI Homelab

**A small, quiet, always-on home server that an AI looks after** · version 1.0 · by wesleyxdz

*[Nederlands](README.nl.md)*

A Raspberry Pi 5 running umbrelOS, with **Claude Code** living in a small VM on it. It is online day and night, you talk to it from your phone, and
a **Telegram bot** tells you when something is wrong. This repository has everything to build the same: scripts, a manual from A to Z, and a tour of
our own setup for inspiration.

**Jump to:** [why](#why-we-built-this) · [what it looks like](#what-it-looks-like) · [what you get](#what-you-get) · [our setup](docs/OUR-SETUP.md) · [install](#install) · [security](#security-read-this-first) · [full manual](MANUAL.md)

## Why we built this

Claude Code on a laptop stops when the laptop closes. A long job breaks off, and away from home you cannot reach it. Leaving a big PC on all day
only for that wastes power.

The Umbrel was already on, day and night. So Claude Code moved in there, in a VM of its own:

- **Always online.** It starts with the Umbrel and restarts itself after a crash. Start something at your desk, check it on your phone from the train.
- **Low power.** A Raspberry Pi 5 does the everyday work. The big PC sleeps, and the bot wakes it only when it is needed.
- **It manages the server it lives on.** Through Umbrel's built-in MCP server, Claude can see and control apps, VMs and files, as far as you allow.
- **Its own room.** Claude works in a VM, not on umbrelOS itself. If the VM breaks, you make a new one and your apps keep running.
- **Alerts cost nothing.** The bot and the checks are plain Python. No AI, no tokens.
- **It remembers.** What we learn goes into an Obsidian archive, so a new session does not start from zero.

```text
 Phone ── Claude app ─────────────┐
   │                              ▼
   ├──── Telegram ◄──► ┌─────── Agent VM (Debian) ───────┐
   │                   │ Claude Code   bot + alerts      │
   ├──── Tailscale ──► │ Codex (opt.)  Obsidian (opt.)   │
   │                   └───────┬─────────────────────────┘
   │                           │ MCP
   └──── Tailscale ──► ┌───────▼─────────────────────────┐
                       │ umbrelOS: apps, VMs, files      │ ──► wakes the PC
                       │ Raspberry Pi 5 · NVMe SSD       │
                       └─────────────────────────────────┘
```

## What it looks like

An example with made-up values. You press **📊 Status**, the bot answers:

```text
🏠 Umbrel
🌡️ 48.0 °C · CPU 5%
🧠 RAM 40% · 💾 storage 37%
📦 Home Assistant ✅, Tailscale ✅, n8n ⚠️ stopped
🖥️ VMs
🟢 agent-vm (running)
🔴 build-vm (stopped)
```

And alerts arrive by themselves:

```text
⚠️ App n8n is not running (status: stopped)
✅ App n8n is running again (lasted 10 min)

🌐 Internet is back!
Gone since 03:12, for about 18 min.
📡 The modem was unreachable too (power, or a modem restart?)
```

A problem that lasts is reported **once**, not every five minutes.

## What you get

| Button | |
| --- | --- |
| 📊 Status | temperature, CPU, RAM, storage, apps and VMs |
| 💻 PC on | wakes your PC with Wake-on-LAN |
| ⚡ Speed | internet speed test (Ookla) |

| Alert | Checked every |
| --- | --- |
| Umbrel too hot, or storage almost full | 5 minutes |
| An app is down, or back up | 5 minutes |
| A VM started or stopped | 5 minutes |
| Updates for apps and umbrelOS | 5 minutes |
| Someone logged in to the Umbrel over SSH | 5 minutes |
| Internet outage, with start and duration (sent once you are back online) | 1 minute |
| The bot, the alerts or Claude Code stopped, or Claude is logged out | 5 minutes |

There is also `tg "build finished"`, to message yourself from any script. The bot speaks English and Dutch.

**Optional extras**

| | Why |
| --- | --- |
| [Tailscale](MANUAL.md#8-tailscale-reach-it-from-anywhere) | reach everything from outside without opening a port |
| [Codex](MANUAL.md#9-optional-codex-as-a-second-opinion) | a second AI that reviews Claude's plans, as a separate user kept off your home network |
| [Obsidian](MANUAL.md#10-optional-obsidian-as-the-archive) | an archive that you and Claude both read and write, also on your phone |

## What you need

- An Umbrel with the **Machines** app (tested on a Raspberry Pi 5 with 16 GB)
- Room for a Debian VM: 2 cores, 3 GB RAM, 32 GB storage
- Telegram
- A Claude Pro or Max subscription
- For Codex only: a ChatGPT account with access to Codex

## Install

In the VM, as your normal user (not root):

```sh
sudo apt-get install -y git
git clone https://github.com/wesleyxdz/umbrel-ai-homelab
cd umbrel-ai-homelab
sh install.sh
```

Then:

1. Create a bot with **@BotFather** and put the token and your chat ID in `~/.config/homelab/config.env`.
2. Install Claude Code, log in, and connect it to your Umbrel (**Settings → AI agents (MCP)**).
3. Turn everything on:

   ```sh
   sudo systemctl enable --now homelab-bot.service homelab-notifier.timer \
        homelab-netwatch.timer homelab-watchdog.timer claude-remote.service
   ```

Every step is in the **[manual](MANUAL.md)**, from creating the VM to logging in again when Claude is logged out.

## Security: read this first

- **Claude gets real power.** The manual gives the VM user sudo without a password, and Claude can do on your Umbrel whatever you allow in the
  MCP settings. Allow only what you need, and keep backups.
- **The bot only reads from the Umbrel.** It uses the same MCP token as Claude, but its code refuses anything outside a short list of read
  actions. That limit is in the script, not in the token.
- **The bot only answers you.** Messages from any other chat ID are ignored.
- **The Wake-on-LAN key can do one thing.** The Umbrel accepts it only for sending that single packet, not for a shell.
- **No ports are opened to the internet.**
- `config.env` and `~/.claude.json` contain tokens. Never share them.

## What was tested

The scripts grew out of the setup we use every day. For this release, both installers and the optional Codex and Obsidian scripts were run on a clean Debian 13
(arm64), and the status button and the alerts were checked in both languages with simulated data. Not tested: x86 Umbrels, connecting Syncthing from scratch, and logging in to Codex from a fresh install.

## Make it your own

A new button is one `cmd_*` function in `homelab/bot.py`; a new alert is one `check_*` function in `homelab/notifier.py`. Or ask Claude to do it.
See [our setup](docs/OUR-SETUP.md) for ideas.

## License

[MIT](LICENSE). Use at your own risk. This is a hobby project, not affiliated with Umbrel, Anthropic, OpenAI, Telegram, Tailscale, Obsidian or any
other product named here.
