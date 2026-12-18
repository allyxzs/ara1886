import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from kit_offline.core import analyze, demo_analysis  # noqa: E402
from kit_offline.server import make_server  # noqa: E402
from kit_offline.web import DICIONARIOS, pagina_html  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


class CoreTest(unittest.TestCase):
    def test_demo_kit(self):
        d = demo_analysis()
        self.assertEqual(len(d["categories"]), 6)
        self.assertTrue(0 < d["readiness"] < 100)
        self.assertIn("offline-map-region", d["missing"])
        self.assertGreater(d["downloadMinutes"], 0)
        self.assertEqual(len(d["chart"]), 6)

    def test_profile_rules(self):
        home = analyze({"days": 2, "abroad": False, "driving": False, "hiking": False})
        names = [i["name"] for i in home["items"]]
        self.assertNotIn("passport-scan", names)
        self.assertNotIn("trail-map", names)
        trip = analyze({"days": 9, "abroad": True, "driving": True, "hiking": True, "readyPct": 100})
        self.assertEqual(trip["readiness"], 100)
        self.assertEqual(trip["missing"], [])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            analyze({"days": 0})
        with self.assertRaises(ValueError):
            analyze("nope")


class I18nTest(unittest.TestCase):
    def test_same_keys_nonempty(self):
        en = sorted(DICIONARIOS["en"])
        self.assertEqual(sorted(DICIONARIOS["pt"]), en)
        self.assertEqual(sorted(DICIONARIOS["es"]), en)
        for lang in ("en", "pt", "es"):
            for k, v in DICIONARIOS[lang].items():
                self.assertTrue(isinstance(v, str) and v.strip(), f"{lang}.{k} empty")

    def test_page_embeds_i18n_selector_default(self):
        html = pagina_html()
        for lang in ("en", "pt", "es"):
            self.assertIn(f'data-lang="{lang}"', html)
        self.assertIn('localStorage.getItem("ara1886-lang") || "en"', html)
        self.assertIn('localStorage.setItem("ara1886-lang"', html)
        self.assertIn('<html lang="en">', html)
        self.assertNotIn("https://", html.replace("http://127.0.0.1", ""))

    def test_readmes_link_each_other(self):
        files = ["README.md", "README.pt-BR.md", "README.es.md"]
        for f in files:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                text = fh.read()
            for other in files:
                if other != f:
                    self.assertIn(other, text[:1200], f"{f} must link {other}")
            self.assertIn("assets/demo.gif", text)
            self.assertIn("127.0.0.1:18860", text)


class ServerTest(unittest.TestCase):
    def test_health_demo_post(self):
        srv = make_server(0)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health") as r:
                self.assertEqual(json.load(r), {"ok": True, "agente": "ara1886", "porta": 18860})
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/build",
                data=json.dumps({"days": 3}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertIn("readiness", json.load(r))
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
