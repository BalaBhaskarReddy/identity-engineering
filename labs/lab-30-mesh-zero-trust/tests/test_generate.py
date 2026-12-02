import itertools
import sys
import unittest
from pathlib import Path

import yaml

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
sys.path.insert(0, str(LAB.parent / "lab-24-istio-mtls" / "src"))
from generate import generate, network_allows, principal  # noqa: E402
from mesh_policy import Request, check, decide  # noqa: E402

CAT = yaml.safe_load((LAB / "catalogue" / "services.yaml").read_text())
TD = CAT["trust_domain"]
SVCS = {s["name"]: s for s in CAT["services"]}


def req(src, dst, method, path, mtls=True):
    d = SVCS[dst]
    return Request(namespace=d["namespace"], labels={"app": dst}, port=d["port"], mtls=mtls,
                   peer=principal(TD, SVCS[src]) if src else None, method=method, path=path)


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mesh, cls.net = generate(CAT)

    def test_generated_mesh_policy_passes_lab24_checker(self):
        findings = check(self.mesh, {TD}, {s["namespace"] for s in CAT["services"]})
        self.assertEqual(findings, [])

    def test_every_catalogue_edge_is_allowed(self):
        for e in CAT["edges"]:
            ok, why = decide(self.mesh, req(e["from"], e["to"], e["methods"][0], e["paths"][0]))
            self.assertTrue(ok, f"{e}: {why}")
            self.assertEqual(why, f"allowed by {e['to']}-catalogue")

    def test_nothing_outside_the_catalogue_is_allowed(self):
        edges = {(e["from"], e["to"]) for e in CAT["edges"]}
        for src, dst in itertools.permutations(SVCS, 2):
            if (src, dst) in edges:
                continue
            ok, why = decide(self.mesh, req(src, dst, "POST", "/entries"))
            self.assertFalse(ok, f"{src}->{dst} allowed: {why}")
            self.assertEqual(why, "denied: no ALLOW policy matched")

    def test_allowed_pair_but_wrong_operation_denied(self):
        ok, why = decide(self.mesh, req("reporting", "ledger", "POST", "/entries"))
        self.assertFalse(ok)
        self.assertEqual(why, "denied: no ALLOW policy matched")

    def test_plaintext_rejected_before_policy(self):
        ok, why = decide(self.mesh, req("payments-api", "ledger", "POST", "/entries", mtls=False))
        self.assertFalse(ok)
        self.assertIn("STRICT mTLS", why)

    def test_network_layer_default_deny_and_its_limit(self):
        def ep(name):
            s = SVCS[name]
            return {"namespace": s["namespace"], "labels": {"app": name}, "port": s["port"]}
        self.assertTrue(network_allows(self.net, ep("payments-api"), ep("ledger")))
        self.assertFalse(network_allows(self.net, ep("gateway"), ep("ledger")))
        # The limit: a different workload that carries the caller's label passes the network layer;
        # only the mesh's identity check (its SPIFFE ID) stops it.
        impostor = {"namespace": "payments", "labels": {"app": "payments-api"}, "port": 8080}
        self.assertTrue(network_allows(self.net, impostor, ep("ledger")))
        r = req("payments-api", "ledger", "POST", "/entries")
        r.peer = f"{TD}/ns/payments/sa/batch-job"
        self.assertEqual(decide(self.mesh, r), (False, "denied: no ALLOW policy matched"))

    def test_unknown_service_in_catalogue_rejected(self):
        bad = {**CAT, "edges": CAT["edges"] + [{"from": "ghost", "to": "ledger", "methods": ["GET"], "paths": ["/"]}]}
        with self.assertRaises(ValueError):
            generate(bad)


if __name__ == "__main__":
    unittest.main()
