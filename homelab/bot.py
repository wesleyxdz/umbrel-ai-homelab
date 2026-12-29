#!/usr/bin/env python3
"""Telegram bot with fixed buttons (no AI, uses no tokens). Runs as homelab-bot.service.
Answers only TELEGRAM_CHAT_ID; every other message is ignored.
To extend: write a cmd_* function and add it to COMMANDS, BUTTONS, KEYBOARD, HELP and MENU."""
import json, os, subprocess, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umbrel_mcp
from common import CFG, tr

API = f"https://api.telegram.org/bot{CFG['TELEGRAM_BOT_TOKEN']}"
CHAT = int(CFG["TELEGRAM_CHAT_ID"])
HELP = tr("""Commands:
/status – Umbrel, apps and VMs
/pc – turn on the PC (Wake-on-LAN)
/speed – internet speed test
/help – this overview""", """Commando's:
/status – Umbrel, apps en VM's
/pc – pc aanzetten (Wake-on-LAN)
/speed – snelheidstest internet
/help – dit overzicht""")
MENU = [("status", tr("Umbrel, apps and VMs", "Umbrel, apps en VM's")), ("pc", tr("Turn on the PC", "Pc aanzetten")),
        ("speed", tr("Speed test", "Snelheidstest")), ("help", tr("Overview", "Overzicht"))]
# Both languages stay valid: an old keyboard can still be on screen after switching BOT_LANG.
BUTTONS = {"📊 Status": "/status", "💻 PC on": "/pc", "💻 Pc aan": "/pc", "⚡ Speed": "/speed", "❓ Help": "/help"}
KEYBOARD = json.dumps({"keyboard": [["📊 Status", tr("💻 PC on", "💻 Pc aan")], ["⚡ Speed", "❓ Help"]], "resize_keyboard": True, "is_persistent": True})


def tg(method, data=None, timeout=60):
    req = urllib.request.Request(f"{API}/{method}", urllib.parse.urlencode(data or {}).encode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def reply(text):
    tg("sendMessage", {"chat_id": CHAT, "text": text, "reply_markup": KEYBOARD})


def cmd_status():
    r = umbrel_mcp.call("get_system_resources")
    st, mem = r["storage"], r["memory"]
    lines = ["🏠 Umbrel",
             f"🌡️ {r['temperature']['temperature']:.1f} °C · CPU {r['cpu']['totalUsed']:.0f}%",
             f"🧠 RAM {100 * mem['totalUsed'] / mem['size']:.0f}% · 💾 {tr('storage', 'opslag')} {100 * st['totalUsed'] / st['size']:.0f}%"]
    apps = umbrel_mcp.call("list_apps")
    lines.append("📦 " + ", ".join(f"{a['name']} {'✅' if a['state'] == 'ready' else '⚠️ ' + a['state']}" for a in apps))
    icons = {"running": "🟢", "stopped": "🔴"}
    lines.append(tr("🖥️ VMs", "🖥️ VM's"))
    lines += [f"{icons.get(m['state'], '🟡')} {m['name']} ({m['state']})" for m in umbrel_mcp.call("list_machines")]
    reply("\n".join(lines))


def cmd_pc():
    # Through the Umbrel: a broadcast from the VM does not get past the Umbrel's NAT. On the Umbrel this key
    # can only send the WoL packet (forced command, see bin/wol-setup.sh).
    key = os.path.expanduser("~/.ssh/umbrel_wol")
    if not os.path.exists(key):
        return reply(tr("💻 Wake-on-LAN is not set up yet (run wol-setup.sh)", "💻 Wake-on-LAN is nog niet ingesteld (draai wol-setup.sh)"))
    r = subprocess.run(["ssh", "-T", "-i", key, "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
                        f"umbrel@{CFG['UMBREL_IP']}"], capture_output=True, text=True, timeout=30)
    reply(tr("💻 Turning on the PC (magic packet sent)", "💻 Pc wordt aangezet (magic packet verstuurd)") if "WOL-OK" in r.stdout
          else f"❌ Wake-on-LAN {tr('failed', 'mislukt')}: {(r.stderr or r.stdout).strip()[:200]}")


def cmd_speed():
    reply(tr("⚡ Speed test started, takes about 45 seconds…", "⚡ Snelheidstest gestart, duurt ±45 seconden…"))
    r = subprocess.run(["speedtest", "--accept-license", "--accept-gdpr", "-f", "json"],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        return reply(f"❌ {tr('Speed test failed', 'Snelheidstest mislukt')}: {(r.stderr or r.stdout).strip()[-200:]}")
    d = json.loads(r.stdout)
    reply(f"⚡ {tr('Internet speed', 'Internetsnelheid')} (Ookla)\n⬇️ {d['download']['bandwidth'] * 8 / 1e6:.0f} Mbit/s\n"
          f"⬆️ {d['upload']['bandwidth'] * 8 / 1e6:.0f} Mbit/s\n📶 ping {d['ping']['latency']:.0f} ms\n"
          f"🛰️ {d['server']['name']} ({d['server']['location']})\n🔗 {d['result']['url']}")


COMMANDS = {"/status": cmd_status, "/pc": cmd_pc, "/speed": cmd_speed, "/help": lambda: reply(HELP), "/start": lambda: reply(HELP)}


def main():
    tg("setMyCommands", {"commands": json.dumps([{"command": c, "description": d} for c, d in MENU])})
    offset = None
    while True:
        try:
            upd = tg("getUpdates", {"timeout": 50, **({"offset": offset} if offset else {})}, timeout=70)
        except OSError as e:
            print(f"getUpdates error: {e!r}", flush=True)
            time.sleep(10)
            continue
        for u in upd.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            if msg.get("chat", {}).get("id") != CHAT:
                continue  # only the owner
            text = (msg.get("text") or "").strip()
            cmd = BUTTONS.get(text) or (text.split()[0].split("@")[0].lower() if text else "")
            fn = COMMANDS.get(cmd)
            print(f"received: {cmd!r}", flush=True)
            try:
                tg("sendChatAction", {"chat_id": CHAT, "action": "typing"})
                fn() if fn else reply(tr("Unknown command. Use the buttons below.", "Onbekend commando. Gebruik de knoppen hieronder.") + "\n\n" + HELP)
            except Exception as e:
                print(f"error in {cmd!r}: {e!r}", flush=True)
                try:
                    reply(f"❌ {tr('Error in', 'Fout bij')} {cmd}: {e}")
                except Exception:
                    pass


if __name__ == "__main__":
    main()
