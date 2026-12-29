"""Minimal MCP client for the Umbrel, READ actions only. The token comes from ~/.claude.json (mcpServers.umbrel)."""
import json, os, urllib.request
from common import CFG

URL = f"http://{CFG['UMBREL_IP']}/mcp"
READ_ONLY = {"list_apps", "list_machines", "check_os_update", "get_system_logs",
             "get_system_resources", "get_notifications", "get_app_status"}


def _auth():
    cfg = json.load(open(os.path.expanduser("~/.claude.json")))
    return cfg["mcpServers"]["umbrel"]["headers"]["Authorization"]


def _post(body, session=None):
    headers = {"Authorization": _auth(), "Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if session:
        headers["Mcp-Session-Id"] = session
    req = urllib.request.Request(URL, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
        sid = r.headers.get("Mcp-Session-Id", session)
    if raw.lstrip().startswith(("event:", "data:")):
        raw = "\n".join(l[5:] for l in raw.splitlines() if l.startswith("data:"))
    return (json.loads(raw) if raw.strip() else None), sid


def call(tool, args=None):
    if tool not in READ_ONLY:
        raise PermissionError(f"{tool} is not a read action")
    _, sid = _post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "homelab-notifier", "version": "1"}}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    res, _ = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                    "params": {"name": tool, "arguments": args or {}}}, sid)
    if "error" in res:
        raise RuntimeError(res["error"])
    text = res["result"]["content"][0]["text"]
    try:
        return json.loads(text)
    except ValueError:
        return text
