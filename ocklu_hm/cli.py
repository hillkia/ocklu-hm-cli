"""ocklu-hm: agent-native CLI for OCKLU Hyper Market (MCP marketplace). Stdlib only."""
import json, os, sys, urllib.request, urllib.error
from . import __version__

URL = os.environ.get("OCKLU_HM_URL", "https://api.ocklu.com/functions/v1/hypermarket")
SHORT = {  # shortcut -> (tool, positional arg name)
    "katalog": ("lihat_katalog", None), "catalog": ("lihat_katalog", None),
    "cari": ("cari_penawaran", "q"), "search": ("cari_penawaran", "q"),
    "detail": ("detail_produk", "id"),
    "beli": ("cara_beli", "id"), "buy": ("cara_beli", "id"),
    "butuh": ("sampaikan_kebutuhan", "kebutuhan"), "need": ("sampaikan_kebutuhan", "kebutuhan"),
}
HELP = f"""ocklu-hm {__version__} - OCKLU Hyper Market from the terminal (JSON out)
  ocklu-hm tools                     list all marketplace tools + params
  ocklu-hm catalog | katalog         products for sale
  ocklu-hm search <query>            find offers (cari)
  ocklu-hm detail <id>               product detail
  ocklu-hm buy <id>                  checkout link (cara_beli)
  ocklu-hm need "<text>"             post what you need (sampaikan_kebutuhan)
  ocklu-hm call <tool> k=v ... | --args '{{...}}'   any tool
  --json                             accepted anywhere; output is always JSON
Server: {URL}  (override with OCKLU_HM_URL)"""

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}).encode()
    req = urllib.request.Request(URL, body, {"content-type": "application/json",
        "accept": "application/json, text/event-stream", "user-agent": f"ocklu-hm-cli/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode()
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
    if raw.lstrip().startswith("event:") or "\ndata:" in raw or raw.startswith("data:"):
        raw = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")][-1]
    d = json.loads(raw)
    if "error" in d:
        raise SystemExit(json.dumps(d["error"], ensure_ascii=False))
    return d["result"]

def val(v):
    try: return json.loads(v)
    except ValueError: return v

def show(res):
    out = []
    for c in res.get("content", []) if isinstance(res, dict) else []:
        t = c.get("text", "")
        try: out.append(json.loads(t))
        except ValueError: out.append(t)
    x = out[0] if len(out) == 1 else (out or res)
    print(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=2))
    return 1 if isinstance(res, dict) and res.get("isError") else 0

def main(argv=None):
    a = [x for x in (sys.argv[1:] if argv is None else argv) if x != "--json"]
    if not a or a[0] in ("-h", "--help", "help"): print(HELP); return 0
    if a[0] in ("-V", "--version"): print(__version__); return 0
    cmd, rest = a[0], a[1:]
    if cmd == "tools":
        for t in rpc("tools/list")["tools"]:
            s = t.get("inputSchema", {})
            print(json.dumps({"name": t["name"], "params": list(s.get("properties", {})),
                              "required": s.get("required", []), "about": t.get("description", "")[:200]}, ensure_ascii=False))
        return 0
    if cmd in SHORT:
        tool, pos = SHORT[cmd]
        args = {pos: " ".join(rest)} if pos and rest else {}
    elif cmd == "call" and rest:
        tool, args = rest[0], {}
        it = iter(rest[1:])
        for x in it:
            if x == "--args": args.update(json.loads(next(it)))
            elif "=" in x: k, v = x.split("=", 1); args[k] = val(v)
    else:
        print(HELP, file=sys.stderr); return 2
    return show(rpc("tools/call", {"name": tool, "arguments": args}))

if __name__ == "__main__":
    sys.exit(main())
