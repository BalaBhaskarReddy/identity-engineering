import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from opa_tools import OpaServer, build_signed_bundle, evaluate, keypair, opa, tamper  # noqa: E402

TABLE = json.loads((LAB / "tests" / "decision_table.json").read_text())


def opa_input(case: dict) -> dict:
    p = {"id": case["p"], **TABLE["principals"][case["p"]]}
    r = {"type": "Account", "id": case["r"], **TABLE["accounts"][case["r"]]}
    return {"principal": p, "action": case["a"], "resource": r, "context": case["ctx"]}


class PolicyQuality(unittest.TestCase):
    def test_unit_tests_pass_with_full_coverage(self):
        r = subprocess.run([opa(), "test", "--coverage", "--format=json", str(LAB / "policy")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(json.loads(r.stdout)["coverage"], 95.0)

    def test_strict_check_and_format(self):
        self.assertEqual(subprocess.run([opa(), "check", "--strict", str(LAB / "policy")]).returncode, 0)
        self.assertEqual(subprocess.run([opa(), "fmt", "-l", str(LAB / "policy")], capture_output=True, text=True).stdout, "")

    def test_rego_v0_syntax_is_rejected_by_opa_1(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "old.rego").write_text("package old\n\nallow { input.user == \"admin\" }\n")
            r = subprocess.run([opa(), "check", d], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0, "rules without 'if' are v0 syntax")

    def test_negation_over_undefined_builtin_call_does_not_fire(self):
        """The pitfall that shaped the forbid rule: observed with OPA v1.22.4."""
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.rego").write_text('package p\n\na if not is_boolean(input.frozen)\n\nb if object.get(input, "frozen", true) != false\n')
            self.assertIsNone(evaluate({}, "data.p.a", Path(d, "p.rego")))
            self.assertTrue(evaluate({}, "data.p.b", Path(d, "p.rego")))


class DecisionTable(unittest.TestCase):
    def test_every_case(self):
        for case in TABLE["cases"]:
            with self.subTest(case["why"]):
                self.assertEqual(evaluate(opa_input(case)), case["allow"])


class SignedBundles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.key, cls.pub = keypair(cls.dir)
        cls.bundle = build_signed_bundle(cls.dir, cls.key, "r-2026-11-23")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_signed_bundle_contains_signature_and_revision(self):
        import tarfile
        with tarfile.open(self.bundle) as t:
            names = [m.name.lstrip("/") for m in t.getmembers()]
            manifest = json.loads(t.extractfile([m for m in t.getmembers() if m.name.endswith(".manifest")][0]).read())
        self.assertIn(".signatures.json", names)
        self.assertNotIn("customer_api_test.rego", " ".join(names), "tests are not shipped to PDPs")
        self.assertEqual(manifest["revision"], "r-2026-11-23")

    def test_verified_server_serves_decisions(self):
        s = OpaServer(self.bundle, self.pub)
        try:
            self.assertTrue(s.start(), "OPA should accept a correctly signed bundle")
            stranger = opa_input(TABLE["cases"][2])
            self.assertFalse(s.query("e1/customer_api/allow", stranger))
            self.assertTrue(s.query("e1/customer_api/allow", opa_input(TABLE["cases"][0])))
        finally:
            s.stop()

    def test_tampered_bundle_is_refused(self):
        evil = tamper(self.bundle, self.dir / "evil.tar.gz", "default allow := false", "default allow := true")
        s = OpaServer(evil, self.pub)
        started = s.start(timeout=5)
        log = s.stop()
        self.assertFalse(started, "a bundle whose files do not match the signature must not be activated")
        self.assertIn("digest mismatch", log)

    def test_bundle_signed_with_another_key_is_refused(self):
        other_key, _ = keypair(Path(tempfile.mkdtemp(dir=self.dir)))
        other = Path(tempfile.mkdtemp(dir=self.dir))
        foreign = build_signed_bundle(other, other_key, "r-attacker")
        s = OpaServer(foreign, self.pub)
        started = s.start(timeout=5)
        log = s.stop()
        self.assertFalse(started)
        self.assertIn("verification", log.lower())


if __name__ == "__main__":
    unittest.main()
