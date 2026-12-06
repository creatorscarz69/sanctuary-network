"""Phase Two prototype tests (standard library; jsonschema optional).

Run from the repo root:
    python3 -m unittest discover -s phase2/tests -v
For schema validation also install jsonschema (see requirements-dev.txt).
"""
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
P2 = ROOT / "phase2"
STATIC = P2 / "prototype" / "static"
sys.path.insert(0, str(P2 / "prototype"))
import server  # noqa: E402

server.Handler.log_message = lambda self, fmt, *a: None  # keep test output quiet

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

EX = json.loads((P2 / "examples" / "example-findings.json").read_text(encoding="utf-8"))


def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


class _Quiet(unittest.TestCase):
    def assertAbsent(self, needle, text, label=""):
        if needle in text:
            self.fail("found forbidden %r %s" % (needle, label))


@unittest.skipIf(jsonschema is None, "jsonschema not installed; schema validation skipped")
class SchemaValidation(unittest.TestCase):
    def test_examples_validate_against_repo_schemas(self):
        fs = json.loads(read(ROOT / "schemas/finding-record.schema.json"))
        ps = json.loads(read(ROOT / "schemas/provenance.schema.json"))
        for f in EX["findings"]:
            jsonschema.Draft202012Validator(fs).validate(f)
        for p in EX["provenance"]:
            jsonschema.Draft202012Validator(ps).validate(p)

    def test_accounting_file_matches_schema_def(self):
        ps = json.loads(read(ROOT / "schemas/provenance.schema.json"))
        acc = json.loads(read(P2 / "examples/prototype-accounting.json"))
        acc.pop("label")
        sub = {"$schema": ps["$schema"], "$defs": ps["$defs"], "$ref": "#/$defs/environmental_accounting"}
        jsonschema.Draft202012Validator(sub).validate(acc)


class ExampleIntegrity(unittest.TestCase):
    def test_everything_is_labeled_example_data(self):
        self.assertIn("EXAMPLE DATA", EX["label"])
        for f in EX["findings"]:
            self.assertTrue(f["finding_id"].startswith("example-"))
            self.assertIn("EXAMPLE DATA", f["notes"])
            self.assertIn("[EXAMPLE]", f["claim_text"])
        for p in EX["provenance"]:
            self.assertIn("EXAMPLE DATA", p["notes"])

    def test_hashes_are_reproducible_sha256_of_the_example_strings(self):
        for p in EX["provenance"]:
            for s in p["sources"]:
                text = EX["source_texts"][s["source_id"]]
                self.assertEqual(s["content_hash"]["value"], hashlib.sha256(text.encode("utf-8")).hexdigest())

    def test_no_invented_measurements(self):
        for p in EX["provenance"]:
            env = p["environmental_accounting"]
            self.assertIs(env["measured"], False)
            for k in ("energy_kwh_estimate", "co2e_kg_estimate", "duration_seconds"):
                self.assertIsNone(env[k])
            self.assertIsNone(p["verification"]["confidence"])
            self.assertIsNone(p["verification"]["verifier"]["model_family"])

    def test_uncertainty_fields_present_and_epistemic_class_separated(self):
        classes = set()
        for f in EX["findings"]:
            for k in ("contradictions", "gaps", "remaining_uncertainty", "minority_views", "epistemic_class", "consent"):
                self.assertIn(k, f)
            self.assertTrue(f["remaining_uncertainty"].strip())
            classes.add(f["epistemic_class"])
        self.assertEqual(classes, {"empirical_measurement", "speculation_or_interpretation"})

    def test_truth_beacon_labels_are_not_used_as_verdicts(self):
        for f in EX["findings"]:
            self.assertNotIn(f["verdict"]["status"], {"unresolved", "probable", "certain"})
            self.assertIsNone(f["truthbeacon_interop"])

    def test_example_set_covers_contested_gap_and_interpretation(self):
        st = {f["verdict"]["status"] for f in EX["findings"]}
        self.assertTrue({"supports", "contested", "not_enough_info"} <= st)


class ServerBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server("127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def get(self, path, method="GET"):
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), method=method)
        try:
            return urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            return e

    def test_serves_pages_and_data(self):
        for path, ctype in [("/", "text/html"), ("/static/app.js", "javascript"), ("/static/core.js", "javascript"),
                            ("/static/app.css", "text/css"), ("/data/example-findings.json", "application/json"),
                            ("/data/prototype-accounting.json", "application/json"), ("/static/promos.json", "application/json"),
                            ("/healthz", "text/plain")]:
            r = self.get(path)
            self.assertEqual(r.status, 200, path)
            self.assertIn(ctype, r.headers["Content-Type"], path)

    def test_privacy_headers_and_no_cookies(self):
        r = self.get("/")
        self.assertIsNone(r.headers.get("Set-Cookie"))
        csp = r.headers["Content-Security-Policy"]
        self.assertIn("default-src 'none'", csp)
        self.assertIn("connect-src 'self'", csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertEqual(r.headers["Referrer-Policy"], "no-referrer")

    def test_read_only_and_traversal_blocked(self):
        for m in ("POST", "PUT", "DELETE"):
            self.assertEqual(self.get("/data/example-findings.json", m).status, 405)
        for bad in ["/static/../server.py", "/data/../server.py", "/static/%2e%2e/server.py", "/data/schema.json",
                    "/static/", "/static/.hidden", "/data/build_examples.py", "/nope"]:
            self.assertEqual(self.get(bad).status, 404, bad)

    def test_examples_dir_python_files_not_served(self):
        self.assertEqual(self.get("/data/build_examples.py").status, 404)

    def test_resolve_stays_inside_roots(self):
        self.assertIsNone(server.resolve("/static/..%2fserver.py"))
        self.assertIsNone(server.resolve("/static/a/b"))


class StaticSourceChecks(_Quiet):
    html = read(STATIC / "index.html")
    js = re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", "", read(STATIC / "app.js") + read(STATIC / "core.js"), flags=re.S)
    css = read(STATIC / "app.css")

    def test_html_a11y_baseline(self):
        self.assertIn('<html lang="en">', self.html)
        self.assertIn('class="skip-link" href="#main"', self.html)
        self.assertIn('<aside class="banner" aria-label="Prototype notice">', self.html)
        self.assertEqual(self.html.count("<main"), 1)
        self.assertIn('aria-label="Main"', self.html)
        self.assertIn('role="status" aria-live="polite"', self.html)
        self.assertNotRegex(self.html, r"user-scalable\s*=\s*no|maximum-scale")
        self.assertNotRegex(self.html, r'tabindex="[1-9]')
        self.assertIn('id="step-back"', self.html)

    def test_css_a11y_baseline(self):
        self.assertIn("prefers-reduced-motion", self.css)
        self.assertIn(":focus-visible", self.css)
        self.assertIn("forced-colors", self.css)
        self.assertRegex(self.css, r"min-height:\s*2\.75rem")  # >= 24px target size (WCAG 2.2 SC 2.5.8)
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", self.css):
            if re.search(r"outline:\s*(none|0)\s*;", body):
                self.assertEqual(sel.strip(), "main:focus", "outline removed on " + sel.strip())  # main is a non-interactive focus target

    def test_contrast_ratios_meet_aa(self):
        vars_ = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", self.css))

        def lum(hex_):
            c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

        def ratio(a, b):
            la, lb = sorted([lum(vars_[a]), lum(vars_[b])], reverse=True)
            return (la + 0.05) / (lb + 0.05)

        text_pairs = [("text", "bg"), ("muted", "bg"), ("link", "bg"), ("btn-text", "btn-bg"), ("btn2-text", "btn2-bg"),
                      ("danger-text", "danger-bg"), ("banner-text", "banner-bg"), ("panel-text", "panel-bg"),
                      ("muted", "panel-bg"), ("danger-bg", "bg"), ("link", "panel-bg")]
        for a, b in text_pairs:
            self.assertGreaterEqual(ratio(a, b), 4.5, "%s on %s" % (a, b))
        for a, b in [("focus", "bg"), ("focus", "panel-bg"), ("border", "bg")]:
            self.assertGreaterEqual(ratio(a, b), 3.0, "%s on %s (non-text, 3:1)" % (a, b))

    def test_no_innerhtml_eval_or_outside_urls_in_code(self):
        for bad in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            self.assertAbsent(bad, self.js)
        self.assertNotRegex(self.html + self.css, r"https?://")
        self.assertNotRegex(self.js, r"https?://")
        self.assertNotIn("XMLHttpRequest", self.js)
        self.assertNotIn("sendBeacon", self.js)
        # the only network calls are same-origin loads of local example files
        for m in re.findall(r'get\("([^"]+)"\)', self.js):
            self.assertTrue(m.startswith("/"), m)

    def test_no_analytics_cookies_or_accounts(self):
        for bad in ("document.cookie", "analytics", "gtag", "fbq(", "password", "login", "sign in"):
            self.assertAbsent(bad, (self.html + self.js).lower())

    def test_no_paywall_language_anywhere_in_ui(self):
        ui = (self.html + self.js + self.css).lower()
        for w in ("subscribe", "subscription", "premium", "upgrade", "paywall", "free trial", "checkout", "add to cart", "pricing"):
            self.assertAbsent(w, ui)

    def test_promotions_gumroad_external_and_allowed_stages_only(self):
        promos = json.loads(read(STATIC / "promos.json"))
        self.assertEqual({i["url"] for i in promos["items"]},
                         {"https://wolfscar5.gumroad.com/l/etogb", "https://wolfscar5.gumroad.com/l/clhamu"})
        app = read(STATIC / "app.js")
        self.assertIn("noopener noreferrer sponsored", app)
        self.assertIn("Hide promotions", app)
        self.assertIn('maybePromo("home")', app)
        self.assertIn('maybePromo("explore")', app)
        self.assertIn('maybePromo("data")', app)
        self.assertIn('maybePromo("stepped-back")', app)

        def fn_body(fn):
            i = app.index(fn)
            rest = app[i + len(fn):]
            nxt = rest.find("\n  function ")
            return rest if nxt < 0 else rest[:nxt]

        for fn in ("function pageFinding", "function pageConsent", "function pageAbout"):
            self.assertNotIn("maybePromo", fn_body(fn), fn)
            self.assertNotIn("promoPanel(", fn_body(fn), fn)
        self.assertIn("canPersist()", app)

    def test_core_has_no_dom_or_network(self):
        core = re.sub(r"/\*.*?\*/|//[^\n]*", "", read(STATIC / "core.js"), flags=re.S)
        for bad in ("document.", "window.", "fetch(", "XMLHttpRequest", "localStorage"):
            self.assertAbsent(bad, core)


class Docs(_Quiet):
    def test_required_files_exist(self):
        for f in ("ARCHITECTURE.md", "README.md", "OWNER_REVIEW_NEEDED.md", "SEER_REWARDS_DESIGN_STUB.md",
                  "CHANGELOG.md", "changes.md", "adr/ADR-P2-0001-prototype-stack-and-scope.md"):
            self.assertTrue((P2 / f).is_file(), f)

    def test_owner_pending_items_logged_and_byline_not_pending(self):
        t = read(P2 / "OWNER_REVIEW_NEEDED.md")
        for needle in ("Phase Two start week", "Seer reward"):
            self.assertIn(needle, t)
        for f in P2.rglob("*.md"):
            self.assertNotIn("BYLINE PENDING", read(f), str(f))

    def test_seer_stub_invents_no_numbers(self):
        t = read(P2 / "SEER_REWARDS_DESIGN_STUB.md")
        self.assertIn("TBD", t)
        self.assertNotRegex(t, r"\$\s?\d|\d+\s?(USD|dollars|%|percent)")

    def test_architecture_states_swarm_is_mock_only_and_covers_mappings(self):
        t = read(P2 / "ARCHITECTURE.md")
        # The swarm now has a first local build; the doc must still say it is mock only and verifies nothing.
        self.assertRegex(t, r"(?i)mock adapters only")
        self.assertRegex(t, r"(?i)no real verification")
        for needle in ("Truth Beacon", "UNRESOLVED", "CERTAIN", "MOS", "SanctuaryConnector", "Integrity Swarm", "no Seer paywalls".lower()):
            self.assertIn(needle.lower(), t.lower(), needle)


class NodeSuites(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_node_suites(self):
        env = dict(os.environ)
        r = subprocess.run(["node", "--test", str(P2 / "tests/core.test.js"), str(P2 / "tests/ui.test.js")],
                           capture_output=True, text=True, env=env, cwd=str(ROOT))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"fail 0")


if __name__ == "__main__":
    unittest.main()
