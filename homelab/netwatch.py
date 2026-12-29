#!/usr/bin/env python3
"""Keeps track of internet outages. Runs every minute (homelab-netwatch.timer).

Telegram is unreachable during an outage, so the message is sent once the internet is back, with start and duration.
"""
import json, os, socket, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CFG, send, fmt, tr

STATE_FILE = os.path.expanduser("~/.local/state/homelab-netwatch.json")
INTERNET = [("1.1.1.1", 443), ("8.8.8.8", 443), ("9.9.9.9", 443)]
MODEM = (CFG.get("MODEM_IP", "192.168.1.1"), 80)
FAILS_NEEDED = 2  # gone for 2 minutes in a row = outage (one missed check is not)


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
            extra = tr("\n📡 The modem was unreachable too (power, or a modem restart?)",
                       "\n📡 Het modem was ook onbereikbaar (stroom of modem-herstart?)") if state.get("modem_down") else ""
            try:
                dur = fmt(now - state["down_since"])
                send(tr(f"🌐 Internet is back!\nGone since {start}, for about {dur}.", f"🌐 Internet is terug!\nWeg sinds {start}, duur ±{dur}.") + extra)
            except OSError:
                return  # Telegram not reachable yet: keep the state, try again next minute
        state = {}

    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    json.dump(state, open(STATE_FILE, "w"))


if __name__ == "__main__":
    main()
