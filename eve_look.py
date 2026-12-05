#!/usr/bin/env python3
"""Fetch the latest EVE Online frame from a read-only frame server over MCP (HTTP).

The server side (an MCP server exposing a `get_latest_frame` tool that returns the most
recent screenshot of the game client) is published separately as valero73/eve-frame-mcp.
This client only ever calls that one read-only tool. It sends no input to the game.

Usage:
    EVE_FRAME_URL=http://<YOUR_HOST>:<PORT>/mcp \
    EVE_FRAME_TOKEN=<API_KEY> \
    python3 eve_look.py [out.jpg]
"""
import base64
import json
import os
import sys
import urllib.request

URL = os.environ.get("EVE_FRAME_URL", "").strip()
TOK = os.environ.get("EVE_FRAME_TOKEN", "").strip()
if not URL or not TOK:
    sys.exit("Set EVE_FRAME_URL (e.g. http://<YOUR_HOST>:<PORT>/mcp) and EVE_FRAME_TOKEN.")

OUT = sys.argv[1] if len(sys.argv) > 1 else "eve-live.jpg"
sid = None


def rpc(payload):
    """POST one JSON-RPC message; handle both plain JSON and SSE replies."""
    global sid
    headers = {
        "Authorization": "Bearer " + TOK,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if sid:
        headers["Mcp-Session-Id"] = sid
    req = urllib.request.Request(URL, json.dumps(payload).encode(), headers)
    r = urllib.request.urlopen(req, timeout=30)
    sid = r.headers.get("Mcp-Session-Id") or sid
    body = r.read().decode()
    if not body.strip():
        return None
    if "text/event-stream" in (r.headers.get("Content-Type") or ""):
        data = [l[5:].strip() for l in body.splitlines() if l.startswith("data:")]
        return json.loads(data[-1]) if data else None
    return json.loads(body)


# MCP handshake, then one read-only tool call.
rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                "clientInfo": {"name": "grokbot-eve-look", "version": "1"}}})
rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})
res = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
           "params": {"name": "get_latest_frame", "arguments": {}}})

for c in (res or {}).get("result", {}).get("content", []):
    if c.get("type") == "image":
        with open(OUT, "wb") as f:
            f.write(base64.b64decode(c["data"]))
        print("saved", OUT)
        break
else:
    print("no image:", json.dumps(res)[:500])
    sys.exit(1)
