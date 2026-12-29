# Manual: Claude Code + Telegram bot on your Umbrel

*[Nederlands](HANDLEIDING.md)*

You need an Umbrel (tested on a Pi 5 with umbrelOS and the Machines app), a Claude subscription (Pro or Max) and Telegram.

## 1. Create the VM
1. Umbrel → **Machines** → new machine → **Debian (Server)**. Give it 2 cores, 3 GB RAM and at least 32 GB storage.
   Turn on **autostart** for the VM in its settings, so it comes back after a power cut or an update.
2. Create a user during the installation, for example `agent`, and log in through the console or SSH.
3. Give that user sudo without a password, so Claude can work without asking each time:
   ```sh
   su -c "apt-get install -y sudo && echo 'agent ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/agent"
   ```
4. Extra swap keeps the VM from freezing when RAM runs low (optional, recommended):
   ```sh
   sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```

## 2. Install the starterkit
```sh
sudo apt-get install -y git
git clone https://github.com/wesleyxdz/umbrel-ai-homelab
cd umbrel-ai-homelab && sh install.sh
```
`sh install.sh nl` installs it in Dutch. To switch later, change `BOT_LANG` in `config.env` and run `sudo systemctl restart homelab-bot`.

The script installs:
- python3, tmux, earlyoom and the Ookla Speedtest CLI
- the scripts in `~/homelab` and the command `tg` in `~/.local/bin`
- the systemd services (still turned off)

Times in alerts follow the VM's time zone. If it is wrong: `sudo timedatectl set-timezone Europe/London` (list: `timedatectl list-timezones`).

## 3. Create the Telegram bot
1. In Telegram, send **@BotFather** the message `/newbot` and pick a name. You get a **token**.
2. Send your new bot one message, for example "hi".
3. Open `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser. Your **chat ID** is at `"chat":{"id":…}`.
   Do this before the bot runs; after that, the bot picks up those messages itself.
4. Fill in the config in the VM:
   ```sh
   nano ~/.config/homelab/config.env     # token, chat ID, IP of your Umbrel and modem
   ```
5. Test it: `~/.local/bin/tg "test"`. A message should arrive in Telegram.

## 4. Install Claude Code
```sh
curl -fsSL https://claude.ai/install.sh | bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && . ~/.bashrc
cd ~/projects && claude         # log in with your Claude account (open the link in a browser)
```
Then edit `~/.claude/CLAUDE.md` (the example is already there). It holds the house rules for Claude, such as "always ask before deleting".
Fill in your name and IP addresses.

## 5. Connect the Umbrel MCP (Claude controls the Umbrel)
1. Umbrel → **Settings → AI agents (MCP)**. Turn access on, choose what Claude may do (apps, machines, files, system) and copy the **token**.
2. Connect it in the VM (fill in your own IP and token):
   ```sh
   claude mcp add --scope user --transport http umbrel http://<UMBREL_IP>/mcp --header "Authorization: Bearer <TOKEN>"
   claude mcp list               # should show: umbrel ✔ Connected
   ```
   The bot and the notifier read this token from `~/.claude.json` and use it **for read actions only**.

## 6. Turn everything on
```sh
sudo systemctl enable --now homelab-bot.service homelab-notifier.timer homelab-netwatch.timer \
     homelab-watchdog.timer claude-remote.service
```
- Send your bot `/start` and press **📊 Status**. You get the temperature, RAM, storage, apps and VMs.
- **claude-remote** runs `claude remote-control` in tmux. The session shows up as "home-agent" in the Claude app (phone, or claude.ai → Code),
  and from there you control your VM.

## 7. Turn on your PC with the bot (Wake-on-LAN)
Wake-on-LAN does not work directly from the VM, because a broadcast does not get past the Umbrel's NAT. So the VM asks the Umbrel, with an SSH
key that can **only** send that one packet there: no shell, nothing else.
1. Find your PC's **MAC address** (Windows: `ipconfig /all` → "Physical Address" of the wired network card).
2. Fill in `PC_MAC` and `LAN_BROADCAST` in `config.env`. If your PC's IP is 192.168.1.23, LAN_BROADCAST is `192.168.1.255`.
3. Run `~/.local/bin/wol-setup.sh`. It creates the key and prints a block of text.
4. Paste that block into the Umbrel terminal (**Settings → Advanced settings → Terminal → umbrelOS**). You should see `KEY-OK`.
5. Test it from the VM: `ssh -T -i ~/.ssh/umbrel_wol umbrel@<UMBREL_IP>`. Type `yes` the first time; then you see `WOL-OK`.
   From now on, press **💻 PC on** in Telegram.
6. PC does not turn on? Enable Wake-on-LAN in the **BIOS** and on the network card in Windows (Device Manager → network card → Power Management,
   and Advanced → "Wake on Magic Packet"). Also turn off **Fast startup**. It works over a cable only, not over Wi-Fi.

To revoke it, delete the line with `wol-agent-vm` from `~/.ssh/authorized_keys` on the Umbrel.

## 8. Tailscale: reach it from anywhere
Tailscale is a private, encrypted network between your own devices. You open nothing on your router, and every device keeps the same name and address
wherever it is. It is optional, but it is also how you log Claude in again when you are not at home (step 11).

1. Create an account at [tailscale.com](https://tailscale.com) and install the app on your **phone** and computer.
2. **The Umbrel:** install **Tailscale** from the Umbrel App Store and log in. Your Umbrel dashboard and apps are now reachable from outside.
3. **The VM:** the VM is a separate machine, so it needs its own Tailscale:
   ```sh
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up --hostname agent-vm      # open the login link
   ```
4. For SSH from outside, install the SSH server in the VM if it is not there: `sudo apt-get install -y openssh-server`. Test it with mobile data:
   `ssh agent@agent-vm`.
5. For devices that must always be reachable, such as the VM, turn off **key expiry** in the Tailscale admin console (Machines → ⋯ → Disable key expiry).
   Otherwise they drop out of your network after a while and need a new login.

VMs on the Umbrel cannot reach each other directly. With Tailscale in both, they can.

## 9. Optional: Codex as a second opinion
[Codex](https://github.com/openai/codex) is OpenAI's coding agent. We let it review Claude's plans and search big logs: another model notices other
mistakes. It gets its own Linux user, `codex`, **without sudo**, without access to your home folder (and your tokens), and with a firewall that allows the
internet but blocks your home network, the Umbrel and Tailscale.
```sh
sh optional/codex-setup.sh
sudo -u codex -H codex login --device-auth     # log in with your ChatGPT account
```
Log out of the VM and back in, and test it:
```sh
cx "Say hello"
```
- Codex works in `/srv/codex`. Put files there that it may read or change.
- Let Claude use it by adding a line to `~/.claude/CLAUDE.md`: *For a big plan, put it in /srv/codex/PLAN.md and ask Codex for a review with
  `cx "Review PLAN.md"`.*
- `cx` refuses to start when the firewall is not active.
- Update: `sudo npm install -g @openai/codex@latest`.

## 10. Optional: Obsidian as the archive
**Why:** a session forgets everything when it ends. Notes do not. In an [Obsidian](https://obsidian.md) vault, Claude keeps the state of each project, how
things are set up, and what went wrong before. You read and edit the same notes on your phone. They are plain Markdown files, so they stay yours.

1. In the VM:
   ```sh
   sh optional/obsidian-setup.sh
   ```
   This creates `~/vault` with a simple structure, installs Syncthing, and adds the rules for the archive to `~/.claude/CLAUDE.md`.
2. **Syncthing on the Umbrel** (so your phone does not depend on the VM): install **Portainer** from the App Store, and add a stack with the contents of
   `optional/syncthing-compose.yml`. Open `http://<UMBREL_IP>:8388` and **set a password right away** (Actions → Settings → GUI).
3. **Syncthing in the VM** has its page on the VM itself only. Open it through SSH from your computer and go to `http://localhost:8384`:
   ```sh
   ssh -L 8384:localhost:8384 agent@agent-vm
   ```
4. Connect the two: in the VM's page, **Add Remote Device** with the Umbrel's device ID, and give the address `tcp://<UMBREL_IP>:22000`. Accept it on the
   other side. Then add the folder `~/vault` in the VM, share it with the Umbrel, and choose `/vault` as the path there.
5. **On your phone:** install Obsidian and a Syncthing app (on Android for example Syncthing-Fork), connect it to the Umbrel's Syncthing in the same way, and
   open the synced folder as a vault. On an iPhone, look up which Syncthing app works with Obsidian; we have not tried that.

**Never put passwords or tokens in the vault.** It is copied to every device. And syncing is not a backup: a deleted note is deleted everywhere.

## 11. Claude is logged out: log in again
Every now and then, Claude Code asks for a new login. Remote Control then stops working, so you cannot fix it from the Claude app. The watchdog sends a
Telegram message: *Claude Code is logged out (log in again)*. Then:

1. Open SSH to the VM. From your phone this works with an SSH app such as Termius, away from home through Tailscale:
   ```sh
   ssh agent@agent-vm
   ```
   No Tailscale? At home, use the VM's console in Umbrel (**Machines**), or add a port forward to port 22 in the VM's settings.
2. Log in: open the link, approve, and paste the code back.
   ```sh
   claude auth login
   ```
3. Restart Remote Control:
   ```sh
   sudo systemctl restart claude-remote
   ```
4. The session "home-agent" is back in the Claude app. The bot and the alerts kept working all this time, because they do not need Claude.

## 12. Optional: the Umbrel's Downloads in the VM
So Claude can reach your Downloads:
```sh
sudo apt-get install -y cifs-utils && mkdir -p ~/downloads
sudo mount -t cifs "//<UMBREL_IP>/<share-name>/Downloads" ~/downloads -o username=umbrel,uid=$(id -u),gid=$(id -g)
```
The share name and password are in Umbrel → Files → Network. To mount it again after a reboot, add it to `/etc/fstab` with a credentials file (chmod 600).

## Maintenance and problems
| What | Command |
| --- | --- |
| Bot does not answer | `systemctl status homelab-bot` · `sudo journalctl -u homelab-bot -n 30` |
| Check the alerts | `sudo journalctl -u homelab-notifier -n 30` |
| Run a script by hand | `python3 -I ~/homelab/notifier.py` |
| See the Remote Control session | `tmux attach -t rc` (leave with Ctrl-b d) |
| Send a message from a script | `tg "build finished"` |

- **Never call `getUpdates` yourself** while the bot runs. It steals messages or gives error 409.
- New button: add a `cmd_*` function to `~/homelab/bot.py` and list it in `COMMANDS`, `BUTTONS`, `KEYBOARD`, `HELP` and `MENU`. Then
  `sudo systemctl restart homelab-bot`. Or just ask Claude.
- New alert: add a `check_*` function to `~/homelab/notifier.py` with `a.check(...)` (on/off, with a message on recovery) or `a.once(...)` (one time),
  and call it in `main()`.
- Change the limits: `TEMP_MAX` and `DISK_MAX` in `config.env`.
- Not using Remote Control? Remove `claude-remote.service` from `SERVICES` in `~/homelab/watchdog.py`, or it reports that it is not running.

**Security:** `config.env` and `~/.claude.json` contain tokens. Never share them and keep them on chmod 600. The bot answers only your chat ID.
