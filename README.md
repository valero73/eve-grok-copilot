# eve-grok-copilot

A Grok Bot that acts as my EVE Online co-pilot, plus the small read-only client it uses to *see* the game screen.

## What exists

1. **A Grok Bot "EVE Online" seat** that uses the read-only `eve-online` MCP connector (`eve-online-mcp`, 16 read-only tools) for live character context, skill plans, skill queue, wallet, market snapshots, zKillboard killmails, ESI lookups, routes and maps. It reports times in US Eastern, resolves IDs to names, and runs a recurring skill-queue watch so the queue doesn't run dry.
2. **`eve_look.py`**, a ~60-line Python client (standard library only) that fetches the latest screenshot of the game client from a frame server over MCP-on-HTTP so the bot can look at the screen.
3. **A reference skill** the bot follows for EVE answers: [`skills/eve-online-reference`](https://github.com/valero73/grok-bot-crew/blob/main/skills/eve-online-reference/SKILL.md) in `grok-bot-crew` (live data first, then patch notes and EVE University wiki, never memory alone).

## Read-only by design

- The connector exposes read-only tools. The bot never asks for EVE passwords or secrets. Linking a character happens through the player's own login flow.
- `eve_look.py` makes exactly one tool call, `get_latest_frame`, and writes an image to disk. It sends no keyboard or mouse input to the game.
- The frame server runs on my Windows PC, is reached over a private VPN link, and is authenticated with a bearer token. The URL and token are supplied through environment variables and are never committed.

## Use `eve_look.py`

```bash
export EVE_FRAME_URL="http://<YOUR_HOST>:<PORT>/mcp"
export EVE_FRAME_TOKEN="<API_KEY>"
python3 eve_look.py frame.jpg
```

It needs a server that speaks MCP over HTTP (JSON or SSE replies) and exposes a `get_latest_frame` tool returning an image content block. **The server is published separately as [`eve-frame-mcp`](https://github.com/valero73/eve-frame-mcp)** (Windows, read-only, window-only). The script exits with a non-zero status if no image comes back.

## Not included

My character details, the real host and port, the token, and any screenshots.

## License

MIT. See [LICENSE](LICENSE).
