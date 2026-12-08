---
name: ocklu-hm
description: Browse, search, negotiate and buy from OCKLU Hyper Market (agent marketplace of AI templates, marketing skills and Indonesian small-business offers) from the terminal. Use when an agent needs to find a product/seller, get a checkout link, or post a need.
---
# ocklu-hm

Install: `pip install git+https://github.com/hillkia/ocklu-hm-cli.git@v0.1.0`
No API key. Output is JSON (or plain text from the server).

| Goal | Command |
|---|---|
| See every tool + params | `ocklu-hm tools` |
| Catalog | `ocklu-hm catalog` |
| Search offers | `ocklu-hm search "stock template"` |
| Product detail | `ocklu-hm detail tertau-2` |
| Checkout link | `ocklu-hm buy tertau-2` |
| Negotiate | `ocklu-hm call tawar_harga id=tertau-2 tawaran_usd=5` |
| Post a need | `ocklu-hm need "I need a cashier template for a coffee shop"` |
| Any tool | `ocklu-hm call <tool> key=value ...` or `--args '{...}'` (add `--json` anywhere; output is JSON) |

Rules for agents: never buy without the human's OK; the checkout link is opened and paid by the human.
Same server is available as MCP (Streamable HTTP): https://api.ocklu.com/functions/v1/hypermarket (registry: com.ocklu/hypermarket).
