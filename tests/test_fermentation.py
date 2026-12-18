import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from fermentation_logbook.core import analyze, demo_request, salt_for
from fermentation_logbook.grafico import grafico_svg
from fermentation_logbook.web import PAGE
from fermentation_logbook.server import Handler, PORT

ROOT = os.path.join(os.path.dirname(__file__), "..")


class CoreTest(unittest.TestCase):
    def test_salt_for(self):
        self.assertEqual(salt_for(1000, 2.0), 20.0)
        self.assertEqual(salt_for(1800, 3.5), 63.0)
        with self.assertRaises(ValueError):
            salt_for(0, 2.0)

    def test_demo_statuses(self):
        r = analyze(demo_request())
        by = {b["name"]: b for b in r["batches"]}
        self.assertEqual(by["Sauerkraut jar 1"]["days"], 21)
        self.assertEqual(by["Sauerkraut jar 1"]["salt_pct"], 2.0)
        self.assertEqual(by["Sauerkraut jar 1"]["status"], "ready")
        self.assertEqual(by["Kimchi batch"]["status"], "young")
        self.assertEqual(by["Dill pickles"]["salt_needed_g"], 63.0)
        self.assertEqual(by["Hot sauce mash"]["ph_flag"], "acidified")
        self.assertEqual(r["total_batches"], 4)

    def test_ph_caution_and_low_salt(self):
        req = {"reference_date": "2026-12-18", "batches": [
            {"name": "Risky", "type": "brine_pickles", "started": "2026-12-01",
             "vegetable_g": 500, "water_g": 500, "salt_g": 10, "temp_c": 20, "ph": 5.2}]}
        r = analyze(req)
        self.assertEqual(r["batches"][0]["ph_flag"], "caution")
        self.assertEqual(r["batches"][0]["salt_flag"], "low")
        self.assertEqual(r["caution"], 1)

    def test_temperature_window(self):
        base = {"name": "K", "type": "sauerkraut", "started": "2026-12-01",
                "vegetable_g": 1000, "water_g": 0, "salt_g": 20}
        warm = analyze({"reference_date": "2026-12-18", "batches": [dict(base, temp_c=30)]})
        cold = analyze({"reference_date": "2026-12-18", "batches": [dict(base, temp_c=10)]})
        self.assertLess(warm["batches"][0]["window_days"][0], cold["batches"][0]["window_days"][0])

    def test_validation(self):
        with self.assertRaises(ValueError):
            analyze({"batches": [{"name": "x", "type": "nope", "started": "2026-12-01", "vegetable_g": 1}]})
        with self.assertRaises(ValueError):
            analyze({"reference_date": "2026-12-18", "batches": [
                {"name": "x", "type": "kvass", "started": "2027-01-01", "vegetable_g": 100}]})

    def test_grafico_deterministic(self):
        a = grafico_svg(analyze(demo_request()))
        self.assertEqual(a, grafico_svg(analyze(demo_request())))
        self.assertIn("<svg", a)
        self.assertIn("Sauerkraut", a)


class I18nTest(unittest.TestCase):
    def test_three_languages_same_keys(self):
        start = PAGE.index("const I18N=") + len("const I18N=")
        end = PAGE.index(";\nlet lang", start)
        d = json.loads(PAGE[start:end])
        self.assertEqual(sorted(d), ["en", "es", "pt"])
        self.assertEqual(sorted(d["pt"]), sorted(d["en"]))
        self.assertEqual(sorted(d["es"]), sorted(d["en"]))
        self.assertGreaterEqual(len(d["en"]), 15)

    def test_selector_and_default(self):
        for lang in ("en", "pt", "es"):
            self.assertIn('data-lang="%s"' % lang, PAGE)
        self.assertIn('localStorage.getItem("ara1906-lang")', PAGE)
        self.assertIn('||"en"', PAGE)

    def test_readmes_link_each_other(self):
        for f in ("README.md", "README.pt-BR.md", "README.es.md"):
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for g in ("README.md", "README.pt-BR.md", "README.es.md"):
                self.assertIn(g, txt)
            self.assertIn("assets/demo.gif", txt)


class ServerTest(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(PORT, 19060)
        srv = HTTPServer(("127.0.0.1", 0), Handler)
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/api/health" % port) as r:
                self.assertEqual(json.load(r), {"ok": True, "agente": "ara1906", "porta": 19060})
            with urllib.request.urlopen("http://127.0.0.1:%d/api/demo" % port) as r:
                self.assertEqual(json.load(r)["total_batches"], 4)
            req = urllib.request.Request("http://127.0.0.1:%d/api/analyze" % port,
                                         data=json.dumps(demo_request()).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(json.load(r)["ready_or_mature"], 3)
            with urllib.request.urlopen("http://127.0.0.1:%d/" % port) as r:
                self.assertIn("ARA 1906", r.read().decode())
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
