"""Lab 24 tests (Chapter 36): Istio manifests checked against the security API subset and Enterprise One rules, and
a teaching model of peer authentication and authorization evaluation. Refusals assert reasons."""
import copy
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import mesh_policy as mp  # noqa: E402

GOOD = sorted((HERE.parent / "manifests" / "good").glob("*-*.yaml"))       # policy manifests (mesh-config is separate)
BAD = [HERE.parent / "manifests" / "bad" / "misconfigured.yaml"]
TD = "prod.enterprise-one.example"
PAY_API = f"{TD}/ns/payments/sa/payments-api"
REPORTING = f"{TD}/ns/analytics/sa/reporting"


def ledger(**kw):
    base = dict(namespace="payments", labels={"app": "ledger"}, port=8080, mtls=True, peer=PAY_API, method="POST", path="/entries")
    base.update(kw)
    return mp.Request(**base)


class Lab24(unittest.TestCase):
    def setUp(self):
        self.docs = mp.load(GOOD)

    def test_good_manifests_pass_the_checker(self):
        self.assertEqual(mp.check(self.docs, {TD}, {"payments"}), [])
        mesh = __import__("yaml").safe_load(open(HERE.parent / "manifests" / "good" / "mesh-config.yaml"))
        self.assertEqual((mesh["trustDomain"], mesh["trustDomainAliases"]), (TD, ["cluster.local"]))

    def test_bad_manifests_are_flagged(self):
        f = mp.check(mp.load(BAD), {TD}, {"payments"})
        expected = [
            "PeerAuthentication payments/legacy-permissive: PERMISSIVE mTLS in a production namespace",
            "AuthorizationPolicy payments/ledger-allow-all-but-reporting: ALLOW with notPrincipals (allow-list by exclusion)",
            "AuthorizationPolicy payments/ledger-deny-profile-path: path-based DENY is fragile to normalisation; prefer ALLOW with paths",
            "AuthorizationPolicy payments/ledger-any-principal: ALLOW for any authenticated principal",
            "AuthorizationPolicy payments/ledger-wrong-domain: principal nonprod.enterprise-one.example/ns/payments/sa/payments-api outside trusted domains",
            "AuthorizationPolicy payments/ledger-wrong-domain: unknown operation fields ['method']",
            "no mesh-wide STRICT PeerAuthentication in the root namespace",
            "namespace payments has no default-deny (allow-nothing) policy",
        ]
        self.assertEqual(sorted(f), sorted(expected))

    def test_allowed_peer_operation(self):
        self.assertEqual(mp.decide(self.docs, ledger()), (True, "allowed by ledger-post-entries"))

    def test_other_workload_denied_by_default_deny(self):
        self.assertEqual(mp.decide(self.docs, ledger(peer=f"{TD}/ns/channels/sa/statements")), (False, "denied: no ALLOW policy matched"))

    def test_method_not_allowed(self):
        self.assertEqual(mp.decide(self.docs, ledger(method="GET")), (False, "denied: no ALLOW policy matched"))

    def test_plaintext_rejected_under_strict(self):
        self.assertEqual(mp.decide(self.docs, ledger(mtls=False, peer=None)),
                         (False, "connection rejected: STRICT mTLS and the client sent plaintext"))

    def test_deny_evaluated_before_allow(self):
        docs = self.docs + [{"apiVersion": "security.istio.io/v1", "kind": "AuthorizationPolicy",
                             "metadata": {"name": "ledger-allow-all-mesh", "namespace": "payments"},
                             "spec": {"selector": {"matchLabels": {"app": "ledger"}}, "action": "ALLOW", "rules": [{}]}}]
        self.assertTrue(mp.decide(docs, ledger(peer=f"{TD}/ns/channels/sa/statements"))[0])   # the mistake allows others ...
        self.assertEqual(mp.decide(docs, ledger(peer=REPORTING)), (False, "denied by DENY policy ledger-deny-analytics"))

    def test_permissive_namespace_and_principal_rules(self):
        docs = [d for d in self.docs if d["kind"] != "PeerAuthentication"] + [
            {"apiVersion": "security.istio.io/v1", "kind": "PeerAuthentication",
             "metadata": {"name": "default", "namespace": "payments"}, "spec": {"mtls": {"mode": "PERMISSIVE"}}}]
        # plaintext is accepted at the transport level but carries no principal, so principal-based ALLOW rules fail
        self.assertEqual(mp.decide(docs, ledger(mtls=False)), (False, "denied: no ALLOW policy matched"))

    def test_port_level_strict_on_permissive_workload(self):
        docs = self.docs + [{"apiVersion": "security.istio.io/v1", "kind": "PeerAuthentication",
                             "metadata": {"name": "ledger", "namespace": "payments"},
                             "spec": {"selector": {"matchLabels": {"app": "ledger"}}, "mtls": {"mode": "PERMISSIVE"},
                                      "portLevelMtls": {8443: {"mode": "STRICT"}}}}]
        self.assertEqual(mp.mtls_mode(docs, ledger(port=8443)), "STRICT")    # the case ISTIO-SECURITY-2026-009 got wrong
        self.assertEqual(mp.mtls_mode(docs, ledger(port=8080)), "PERMISSIVE")
        self.assertFalse(mp.decide(docs, ledger(port=8443, mtls=False))[0])

    def test_trust_domain_migration_with_alias(self):
        old = "cluster.local/ns/payments/sa/payments-api"
        self.assertEqual(mp.decide(self.docs, ledger(peer=old)), (False, "denied: no ALLOW policy matched"))
        self.assertEqual(mp.decide(self.docs, ledger(peer=old), aliases=("cluster.local",)), (True, "allowed by ledger-post-entries"))

    def test_request_authentication_needs_a_deny_rule_for_missing_tokens(self):
        api = dict(namespace="payments", labels={"app": "payments-api"}, port=8080, mtls=True,
                   peer=f"{TD}/ns/edge/sa/gateway", method="POST", path="/payments")
        self.assertEqual(mp.decide(self.docs, mp.Request(**api, jwt="valid", request_principal="https://login.enterprise-one.example/cust-4711")),
                         (True, "allowed by payments-api-from-gateway"))
        self.assertEqual(mp.decide(self.docs, mp.Request(**api, jwt="invalid")), (False, "401: invalid JWT rejected by RequestAuthentication"))
        self.assertEqual(mp.decide(self.docs, mp.Request(**api)), (False, "denied by DENY policy payments-api-require-jwt"))
        without_deny = [d for d in self.docs if d["metadata"]["name"] != "payments-api-require-jwt"]
        self.assertTrue(mp.decide(without_deny, mp.Request(**api))[0])      # RequestAuthentication alone admits no-token requests

    def test_no_policies_means_allow(self):
        docs = [d for d in copy.deepcopy(self.docs) if d["kind"] == "PeerAuthentication"]
        self.assertEqual(mp.decide(docs, ledger(peer=REPORTING)), (True, "allowed: no ALLOW policy selects this workload"))


if __name__ == "__main__":
    unittest.main()
