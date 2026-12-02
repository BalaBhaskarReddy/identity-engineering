import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from zookie_model import AclStore, Replica  # noqa: E402


def fga() -> str:
    for c in (os.environ.get("FGA"), str(Path.home() / ".cache/identity-engineering/bin/fga"), shutil.which("fga")):
        if c and Path(c).exists():
            return c
    raise FileNotFoundError("fga CLI not found: run labs/_engines/fetch.sh or set FGA=/path/to/fga")


def run_tests(test_file: Path) -> list:
    r = subprocess.run([fga(), "model", "test", "--tests", str(test_file), "--verbose", "--suppress-summary"],
                       capture_output=True, text=True, timeout=120)
    return json.loads(r.stdout)


def failures(results: list) -> list:
    bad = []
    for t in results:
        for kind in ("check_results", "list_objects_results", "list_users_results"):
            for res in t.get(kind) or []:
                if res.get("error") or res.get("expected") != res.get("got"):
                    bad.append((t["name"], kind, res.get("request")))
    return bad


class OpenFgaModel(unittest.TestCase):
    def test_model_tests_pass_in_real_openfga(self):
        results = run_tests(LAB / "model" / "sharing.fga.yaml")
        self.assertEqual(len(results), 6)
        self.assertEqual(failures(results), [])

    def test_removing_the_exclusion_is_caught_by_the_tests(self):
        """Regression guard: a model edit that drops 'but not blocked' must make the suite fail."""
        with tempfile.TemporaryDirectory() as d:
            model = (LAB / "model" / "model.fga").read_text()
            weakened = model.replace("define viewer: (owner or delegate) but not blocked", "define viewer: owner or delegate")
            self.assertNotEqual(model, weakened)
            Path(d, "model.fga").write_text(weakened)
            Path(d, "sharing.fga.yaml").write_text((LAB / "model" / "sharing.fga.yaml").read_text())
            names = {name for name, _, _ in failures(run_tests(Path(d, "sharing.fga.yaml")))}
        self.assertIn("a blocked user loses access even through the household (exclusion)", names)


class NewEnemyProblem(unittest.TestCase):
    """Zanzibar (USENIX ATC 2019), the 'new enemy' problem: ACL changes must not be missed by later content."""

    def scenario(self):
        acl = AclStore()
        acl.write("folder:plans", "viewer", "user:bob")      # revision 1
        acl.delete("folder:plans", "viewer", "user:bob")     # revision 2: Alice removes Bob ...
        doc = {"id": "doc:merger", "folder": "folder:plans", "zookie": acl.token()}  # ... then adds a new document
        return acl, doc

    def test_stale_replica_shows_new_document_to_removed_user(self):
        acl, doc = self.scenario()
        stale = Replica(acl); stale.catch_up(to=1)
        self.assertTrue(stale.check_document(doc, "viewer", "user:bob"), "without a token the new enemy sees the document")

    def test_token_forces_a_snapshot_at_least_as_fresh_as_the_content(self):
        acl, doc = self.scenario()
        stale = Replica(acl); stale.catch_up(to=1)
        with self.assertRaises(LookupError):
            stale.check_document(doc, "viewer", "user:bob", at_least=doc["zookie"])
        fresh = Replica(acl); fresh.catch_up()
        self.assertFalse(fresh.check_document(doc, "viewer", "user:bob", at_least=doc["zookie"]))

    def test_snapshot_reads_are_repeatable(self):
        acl, doc = self.scenario()
        r = Replica(acl); r.catch_up()
        before = r.check_document(doc, "viewer", "user:bob")
        acl.write("folder:plans", "viewer", "user:bob")  # a later write is invisible at the same snapshot
        self.assertEqual(r.check_document(doc, "viewer", "user:bob"), before)


if __name__ == "__main__":
    unittest.main()
