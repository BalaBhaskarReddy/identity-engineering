"""Lab 23 tests (Chapter 30): SVID mTLS on real sockets plus Txn-Token propagation through a call chain.
Refusals assert reasons."""
import json
import os
import sys
import tempfile
import time
import unittest

import jwt

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "lab-21-spire", "src"))
import s2s  # noqa: E402
import spire_model as sm  # noqa: E402

TD = "prod.enterprise-one.example"
ID = {n: f"spiffe://{TD}/ns/{ns}/sa/{n}" for n, ns in
      [("gateway", "edge"), ("payments-api", "payments"), ("ledger", "payments"), ("reporting", "analytics")]}
AS_ISS = "https://login.enterprise-one.test"                              # illustrative customer AS


class Lab23(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = tempfile.mkdtemp(prefix="lab23-")
        cls.spire = sm.SpireServer(TD)
        cls.agent = sm.SpireAgent(cls.spire, cls.spire.create_join_token(), f"{d}/agent.sock")
        for sid in ID.values():
            cls.spire.create_entry(sid, cls.agent.agent_id, {f"unix:uid:{os.getuid()}"})
        r = sm.workload_call(f"{d}/agent.sock", "FetchX509SVID")
        cls.svid = {s["spiffe_id"]: s for s in r["svids"]}
        cls.bundle = r["bundle"]
        cls.as_key = sm.ec.generate_private_key(sm.ec.SECP256R1())
        cls.tts = s2s.TransactionTokenService(TD, AS_ISS, cls.as_key, {ID["gateway"]})
        cls.ledger = s2s.Service("ledger", cls.svid[ID["ledger"]], cls.bundle, cls.tts, {ID["payments-api"]}, "payments:post", limit=10000)
        cls.payments = s2s.Service("payments-api", cls.svid[ID["payments-api"]], cls.bundle, cls.tts, {ID["gateway"]},
                                   "payments:post", downstream=(cls.ledger.port, ID["ledger"]))

    @classmethod
    def tearDownClass(cls):
        for s in (cls.ledger, cls.payments, cls.agent):
            s.close()

    def access_token(self, scope="payments:post accounts:read", aud="https://api.enterprise-one.test"):
        now = int(time.time())
        return jwt.encode({"iss": AS_ISS, "sub": "cust-4711", "aud": aud, "scope": scope, "iat": now, "exp": now + 300},
                          self.as_key, algorithm="ES256", headers={"typ": "at+jwt"})

    def txn_token(self, amount="120.00", requester=None):
        return self.tts.exchange(requester or ID["gateway"], {
            "grant_type": s2s.TOKEN_EXCHANGE, "requested_token_type": s2s.TXN_TOKEN_TYPE, "audience": TD,
            "scope": "payments:post", "subject_token": self.access_token(),
            "subject_token_type": "urn:ietf:params:oauth:token-type:access_token",
            "request_details": json.dumps({"account": "a-200", **({} if amount is None else {"amount": amount})}),
            "request_context": json.dumps({"client_ip": "198.51.100.7"})})

    def as_(self, who, port, server, msg):
        return s2s.call(self.svid[ID[who]], self.bundle, port, ID[server], msg)

    def test_end_to_end_chain_preserves_subject_and_transaction(self):
        t = self.txn_token()
        r = self.as_("gateway", self.payments.port, "payments-api", {"op": "pay", "Txn-Token": t})
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["sub"], "cust-4711")
        self.assertEqual(self.payments.audit[-1]["txn"], self.ledger.audit[-1]["txn"])   # one transaction id end to end
        self.assertEqual(self.ledger.audit[-1]["peer"], ID["payments-api"])
        claims = jwt.decode(t, options={"verify_signature": False})
        self.assertEqual((claims["aud"], claims["req_wl"], jwt.get_unverified_header(t)["typ"]), (TD, ID["gateway"], "txntoken+jwt"))

    def test_peer_with_valid_svid_but_not_allowed_is_denied(self):
        r = self.as_("reporting", self.ledger.port, "ledger", {"op": "post-entry", "Txn-Token": self.txn_token()})
        self.assertEqual(r, {"ok": False, "error": f"peer {ID['reporting']} not allowed to call ledger"})

    def test_forwarded_access_token_is_not_a_txn_token(self):
        r = self.as_("payments-api", self.ledger.port, "ledger", {"op": "post-entry", "Txn-Token": self.access_token()})
        self.assertIn("not a Txn-Token (typ=at+jwt)", r["error"])

    def test_tampered_transaction_context_rejected(self):
        h, p, s = self.txn_token().split(".")
        claims = json.loads(jwt.utils.base64url_decode(p))
        claims["tctx"]["amount"] = "9000000.00"
        forged = ".".join([h, jwt.utils.base64url_encode(json.dumps(claims).encode()).decode(), s])
        r = self.as_("payments-api", self.ledger.port, "ledger", {"op": "post-entry", "Txn-Token": forged})
        self.assertIn("Signature verification failed", r["error"])

    def test_ledger_enforces_its_own_limit_from_tctx(self):
        r = self.as_("gateway", self.payments.port, "payments-api", {"op": "pay", "Txn-Token": self.txn_token("25000.00")})
        self.assertEqual(r["error"], "amount above this service's limit")

    def test_missing_or_invalid_amount_fails_closed(self):
        # Regression (review of Listing 30.1): a missing amount used to default to 0 and pass the limit.
        for amount in (None, "lots", "nan"):
            r = self.as_("gateway", self.payments.port, "payments-api", {"op": "pay", "Txn-Token": self.txn_token(amount)})
            self.assertIn(r["error"], ("transaction context has no valid amount", "amount above this service's limit"))

    def test_txn_token_for_another_trust_domain_rejected(self):
        other = s2s.TransactionTokenService("nonprod.enterprise-one.example", AS_ISS, self.as_key, {ID["gateway"]})
        other.key = self.tts.key                                  # even with the same signing key (a shared-key mistake)
        t = other.exchange(ID["gateway"], {"grant_type": s2s.TOKEN_EXCHANGE, "requested_token_type": s2s.TXN_TOKEN_TYPE,
                                           "audience": "nonprod.enterprise-one.example", "scope": "payments:post",
                                           "subject_token": self.access_token()})
        r = self.as_("payments-api", self.ledger.port, "ledger", {"op": "post-entry", "Txn-Token": t})
        self.assertIn("Audience doesn't match", r["error"])

    def test_expired_txn_token_rejected_and_not_replaceable(self):
        old = self.tts.clock
        self.tts.clock = lambda: time.time() - 3600
        t = self.txn_token()
        self.tts.clock = old
        r = self.as_("payments-api", self.ledger.port, "ledger", {"op": "post-entry", "Txn-Token": t})
        self.assertIn("expired", r["error"].lower())
        with self.assertRaisesRegex(s2s.Denied, "expired"):
            self.tts.exchange(ID["gateway"], {"grant_type": s2s.TOKEN_EXCHANGE, "requested_token_type": s2s.TXN_TOKEN_TYPE,
                                              "audience": TD, "scope": "payments:post", "subject_token": t,
                                              "subject_token_type": s2s.TXN_TOKEN_TYPE})

    def test_replacement_cannot_expand_scope_and_keeps_txn_and_sub(self):
        t = self.txn_token()
        base = {"grant_type": s2s.TOKEN_EXCHANGE, "requested_token_type": s2s.TXN_TOKEN_TYPE, "audience": TD,
                "subject_token": t, "subject_token_type": s2s.TXN_TOKEN_TYPE}
        with self.assertRaisesRegex(s2s.Denied, "must not expand"):
            self.tts.exchange(ID["gateway"], dict(base, scope="payments:post payments:refund"))
        new = self.tts.verify(self.tts.exchange(ID["gateway"], dict(base, scope="payments:post")))
        old = self.tts.verify(t)
        self.assertEqual((new["txn"], new["sub"], new["aud"]), (old["txn"], old["sub"], old["aud"]))

    def test_only_edge_workloads_may_request_txn_tokens(self):
        with self.assertRaisesRegex(s2s.Denied, "may not request transaction tokens"):
            self.txn_token(requester=ID["reporting"])

    def test_scope_cannot_exceed_subject_token(self):
        with self.assertRaisesRegex(s2s.Denied, "exceeds the subject token"):
            self.tts.exchange(ID["gateway"], {"grant_type": s2s.TOKEN_EXCHANGE, "requested_token_type": s2s.TXN_TOKEN_TYPE,
                                              "audience": TD, "scope": "payments:refund", "subject_token": self.access_token()})

    def test_client_authenticates_server_by_spiffe_id(self):
        with self.assertRaisesRegex(s2s.Denied, "expected"):
            self.as_("payments-api", self.payments.port, "ledger", {"op": "post-entry"})   # payments-api posing as ledger

    def test_service_survives_peer_that_sends_nothing_or_garbage(self):
        # Regression (2026-11-24): on Python 3.12 a peer that closed after the handshake made readline() return ""
        # and the JSON error stopped the service's accept loop, so every later call timed out.
        ctx = s2s.tls_context(self.svid[ID["payments-api"]], self.bundle, server=False)
        for payload in (b"", b"not json\n"):
            with s2s.socket.create_connection(("127.0.0.1", self.ledger.port), timeout=5) as raw, ctx.wrap_socket(raw) as tls:
                if payload:
                    tls.sendall(payload)
                    self.assertEqual(json.loads(tls.makefile().readline())["error"], "malformed request")
        r = self.as_("gateway", self.payments.port, "payments-api", {"op": "pay", "Txn-Token": self.txn_token()})
        self.assertTrue(r["ok"], r)


if __name__ == "__main__":
    unittest.main()
