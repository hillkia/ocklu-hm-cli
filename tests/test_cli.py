import io, json, os, unittest
from contextlib import redirect_stdout
from unittest import mock
from ocklu_hm import cli

def fake_rpc(method, params=None):
    if method == "tools/list":
        return {"tools": [{"name": "lihat_katalog", "description": "List products", "inputSchema": {"properties": {}}}]}
    return {"content": [{"type": "text", "text": json.dumps({"tool": params["name"], "args": params["arguments"]})}]}

def run(*argv):
    buf = io.StringIO()
    with mock.patch.object(cli, "rpc", side_effect=fake_rpc), redirect_stdout(buf):
        code = cli.main(list(argv))
    return code, buf.getvalue()

class Offline(unittest.TestCase):
    def test_help(self):
        self.assertEqual(run("--help")[0], 0)
    def test_tools(self):
        code, out = run("tools", "--json")
        self.assertEqual(json.loads(out.splitlines()[0])["name"], "lihat_katalog")
    def test_search_shortcut(self):
        out = json.loads(run("search", "stock", "template")[1])
        self.assertEqual(out, {"tool": "cari_penawaran", "args": {"q": "stock template"}})
    def test_buy_shortcut(self):
        self.assertEqual(json.loads(run("buy", "tertau-2")[1])["tool"], "cara_beli")
    def test_call_kv_and_args(self):
        out = json.loads(run("call", "tawar_harga", "id=tertau-2", "tawaran_usd=5")[1])
        self.assertEqual(out["args"], {"id": "tertau-2", "tawaran_usd": 5})
        out = json.loads(run("call", "detail_produk", "--args", '{"id": "x"}')[1])
        self.assertEqual(out["args"], {"id": "x"})
    def test_bad_command(self):
        self.assertEqual(run("nope")[0], 2)

@unittest.skipUnless(os.environ.get("OCKLU_HM_E2E"), "set OCKLU_HM_E2E=1 to hit the live server")
class Live(unittest.TestCase):
    def test_tools_list(self):
        names = [t["name"] for t in cli.rpc("tools/list")["tools"]]
        self.assertIn("lihat_katalog", names)
    def test_detail(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli.main(["detail", "tertau-2"]), 0)
        self.assertIn("tertau-2", buf.getvalue())

if __name__ == "__main__":
    unittest.main()
