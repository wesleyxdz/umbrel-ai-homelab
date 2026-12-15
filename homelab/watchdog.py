#!/usr/bin/env python3
"""Bewaakt de meldingsdiensten zelf, elke 5 min (homelab-watchdog.timer). Melding na 2 checks op rij + bij herstel."""
import os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import send, fmt, load, save

STATE = os.path.expanduser("~/.local/state/homelab-watchdog.json")
SERVICES = {"homelab-bot.service": "de Telegram-bot draait niet",
            "claude-remote.service": "Claude Code Remote Control draait niet",
            "earlyoom.service": "earlyoom (beschermt tegen vol RAM) draait niet"}
TIMERS = {"homelab-notifier": "Notifier", "homelab-netwatch": "Netwatch"}


def is_active(unit):
    return subprocess.run(["systemctl", "is-active", unit], capture_output=True, text=True).stdout.strip()


def problems():
    found = {u: t for u, t in SERVICES.items() if is_active(u) != "active"}
    for unit, name in TIMERS.items():
        if is_active(f"{unit}.timer") != "active":
            found[f"{unit}.timer"] = f"{name} staat uit"
        if is_active(f"{unit}.service") == "failed":
            found[unit] = f"{name} gaf een fout bij de laatste run"
    try:
        auth = subprocess.run([os.path.expanduser("~/.local/bin/claude"), "auth", "status"],
                              capture_output=True, text=True, timeout=60).stdout
        if '"loggedIn": false' in auth:
            found["claude-login"] = "Claude Code is uitgelogd (log opnieuw in)"
    except Exception:
        pass
    return found


def main():
    state = load(STATE)
    counts, active = state.setdefault("counts", {}), state.setdefault("active", {})
    now = time.time()
    out = subprocess.run(["journalctl", "-u", "earlyoom", "--since", f"@{int(state.get('oom', now))}", "-o", "cat", "-q"],
                         capture_output=True, text=True).stdout
    killed = re.findall(r'sending SIG\w+ to process \d+ uid \d+ "([^"]+)"', out)
    if killed:
        send(f"🧠 Agent-VM: RAM was vol, earlyoom heeft {', '.join(sorted(set(killed)))} gestopt.")
    state["oom"] = now
    found = problems()
    for key, text in found.items():
        counts[key] = counts.get(key, 0) + 1
        if counts[key] >= 2 and key not in active:
            send(f"⚠️ Agent-VM: {text} (journalctl -u {key})")
            active[key] = now
    for key in [k for k in counts if k not in found]:
        del counts[key]
    for key in [k for k in active if k not in found]:
        send(f"✅ Agent-VM: {key} werkt weer (duurde {fmt(now - active.pop(key))})")
    save(STATE, state)


if __name__ == "__main__":
    main()
