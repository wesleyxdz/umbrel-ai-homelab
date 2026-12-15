#!/usr/bin/env python3
"""Internetstoringen bijhouden. Draait elke minuut via systemd (netwatch.timer).

Tijdens een storing kan Telegram niet, dus de melding komt zodra het internet terug is, met begin en duur.
"""
import json, os, socket, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CFG, send, fmt, load, save

STATE_FILE = os.path.expanduser("~/.local/state/homelab-netwatch.json")
INTERNET = [("1.1.1.1", 443), ("8.8.8.8", 443), ("9.9.9.9", 443)]
MODEM = (CFG.get("MODEM_IP", "192.168.1.1"), 80)
FAILS_NEEDED = 2  # 2 minuten op rij weg = storing (geen melding bij één gemiste check)


def reachable(host, port, timeout=4):
    try:
        socket.create_connection((host, port), timeout=timeout).close()
        return True
    except OSError:
        return False



def main():
    state = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {}
    now = time.time()
    online = any(reachable(h, p) for h, p in INTERNET)

    if not online:
        state["fails"] = state.get("fails", 0) + 1
        state.setdefault("first_fail", now)
        if state["fails"] >= FAILS_NEEDED and "down_since" not in state:
            state["down_since"] = state["first_fail"]
        if not reachable(*MODEM):
            state["modem_down"] = True
    else:
        if "down_since" in state:
            start = time.strftime("%H:%M", time.localtime(state["down_since"]))
            extra = "\n📡 Het modem was ook onbereikbaar (stroom of modem-herstart?)" if state.get("modem_down") else ""
            try:
                send(f"🌐 Internet is terug!\nWeg sinds {start}, duur ±{fmt(now - state['down_since'])}.{extra}")
            except OSError:
                return  # Telegram nog niet bereikbaar: toestand bewaren en volgende minuut opnieuw
        state = {}

    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    json.dump(state, open(STATE_FILE, "w"))


if __name__ == "__main__":
    main()
