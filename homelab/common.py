"""Shared: read the config, send a Telegram message, report a problem once and once more when it is over."""
import json, os, time, urllib.parse, urllib.request

CONFIG = os.path.expanduser("~/.config/homelab/config.env")


def env(path=CONFIG):
    out = {}
    if os.path.exists(path):
        for line in open(path):
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


CFG = env()
NL = CFG.get("BOT_LANG", "en").lower() == "nl"


def tr(en, nl):
    """Text in the language chosen with BOT_LANG in config.env."""
    return nl if NL else en


def send(text):
    data = urllib.parse.urlencode({"chat_id": CFG["TELEGRAM_CHAT_ID"], "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{CFG['TELEGRAM_BOT_TOKEN']}/sendMessage", data, timeout=20)


def fmt(seconds):
    m = int(seconds // 60)
    return f"{m // 60} {tr('h', 'u')} {m % 60} min" if m >= 60 else f"{m} min"


def load(path):
    return json.load(open(path)) if os.path.exists(path) else {}


def save(path, state):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(state, open(path, "w"))


class Alerts:
    """Report each problem once, and once when it is over (with its duration)."""
    def __init__(self, state):
        self.state = state
        self.active = state.setdefault("active", {})

    def check(self, key, problem, msg_bad, msg_ok):
        if problem and key not in self.active:
            send(msg_bad)
            self.active[key] = time.time()
        elif not problem and key in self.active:
            since = self.active.pop(key)
            if msg_ok:
                send(f"{msg_ok} ({tr('lasted', 'duurde')} {fmt(time.time() - since)})")

    def once(self, key, msg):
        seen = self.state.setdefault("seen", [])
        if key not in seen:
            send(msg)
            seen.append(key)
            del seen[:-500]
