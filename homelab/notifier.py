#!/usr/bin/env python3
"""Umbrel alerts through Telegram, every 5 min (homelab-notifier.timer).
Temperature, storage, apps, VMs, updates and SSH logins on the Umbrel."""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umbrel_mcp
from common import CFG, Alerts, load, save, send, tr

STATE = os.path.expanduser("~/.local/state/homelab-notifier.json")
TEMP_MAX = float(CFG.get("TEMP_MAX", 75))
DISK_MAX = float(CFG.get("DISK_MAX", 85))
SKIP_SSH_KEYS = set(filter(None, CFG.get("SKIP_SSH_KEYS", "").split(",")))  # e.g. your own WoL key


def check_resources(a):
    r = umbrel_mcp.call("get_system_resources")
    t = r["temperature"]["temperature"]
    disk = 100 * r["storage"]["totalUsed"] / r["storage"]["size"]
    a.check("temp", t > TEMP_MAX, tr(f"🔥 Umbrel is hot: {t:.1f} °C (limit {TEMP_MAX:.0f} °C)",
                                       f"🔥 Umbrel is warm: {t:.1f} °C (grens {TEMP_MAX:.0f} °C)"), None)
    a.check("disk", disk > DISK_MAX, tr(f"💾 Umbrel storage almost full: {disk:.0f}% used",
                                          f"💾 Umbrel-opslag bijna vol: {disk:.0f}% gebruikt"), None)


def check_umbrel(a, state):
    for app in umbrel_mcp.call("list_apps"):
        a.check(f"app:{app['id']}", app["state"] != "ready",
                tr(f"⚠️ App {app['name']} is not running (status: {app['state']})",
                   f"⚠️ App {app['name']} is niet actief (status: {app['state']})"),
                tr(f"✅ App {app['name']} is running again", f"✅ App {app['name']} draait weer"))
        if app.get("updateAvailable"):
            a.once(f"appupdate:{app['id']}:{app.get('version')}", tr(f"🆙 Update available for {app['name']}", f"🆙 Update beschikbaar voor {app['name']}"))

    machines = {m["id"]: m for m in umbrel_mcp.call("list_machines")}
    prev = state.get("machines", {})
    for mid, m in machines.items():
        if mid in prev and prev[mid] != m["state"]:
            send(f"🖥️ VM {m['name']}: {prev[mid]} → {m['state']}")
    state["machines"] = {mid: m["state"] for mid, m in machines.items()}

    upd = umbrel_mcp.call("check_os_update")
    if isinstance(upd, dict) and upd.get("available"):
        a.once(f"osupdate:{upd.get('version')}", tr(f"🆙 umbrelOS update available: {upd.get('name')}", f"🆙 umbrelOS-update beschikbaar: {upd.get('name')}"))

    logs = umbrel_mcp.call("get_system_logs", {"type": "system", "lines": 1000})
    logs = logs.get("logs", "") if isinstance(logs, dict) else logs
    for line in logs.splitlines():
        m = re.search(r"^(\w+ +\d+ [\d:]+) .*Accepted (\S+) for (\S+) from (\S+) port (\d+).*?(SHA256:\S+)?$", line)
        if m and m.group(6) not in SKIP_SSH_KEYS:
            when, how, user, ip, port, _ = m.groups()
            a.once(f"ssh:{when}:{ip}:{port}", tr(f"🔐 SSH login on the Umbrel: {user} from {ip} ({how}) at {when} UTC",
                                                 f"🔐 SSH-login op de Umbrel: {user} vanaf {ip} ({how}) om {when} UTC"))


def main():
    state = load(STATE)
    a = Alerts(state)
    fails = state.setdefault("fails", {})
    for name, fn in [("resources", lambda: check_resources(a)), ("umbrel", lambda: check_umbrel(a, state))]:
        err = None
        try:
            fn()
        except Exception as e:  # one broken check must not stop the others
            err = e
            print(f"{name}: {e}", file=sys.stderr)
        fails[name] = fails.get(name, 0) + 1 if err else 0
        a.check(f"fail:{name}", fails[name] >= 3, tr(f"❓ Check '{name}' fails: {err}", f"❓ Controle '{name}' werkt niet: {err}"),
                tr(f"✅ Check '{name}' works again", f"✅ Controle '{name}' werkt weer"))
    save(STATE, state)


if __name__ == "__main__":
    main()
