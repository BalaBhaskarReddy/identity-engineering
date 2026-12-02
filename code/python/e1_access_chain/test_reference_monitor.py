"""Tests for the Chapter 2 teaching reference monitor (v0.2.0).

Run from this folder:  python3 -m unittest -v
Each test states one distinction from Chapter 2 as an executable check, including the
negative cases found in the independent review (ch02-independent-review.md, R2-01 to R2-05,
R2-18 to R2-20). All names, passwords and key values are illustrative, not real credentials.
"""
import time
import unittest
from datetime import datetime, timedelta, timezone

from reference_monitor import (DENIED, FAILED, AuditLog, DelegationService, Directory, Notary, PolicyDecisionPoint,
                               Principal, ReferenceMonitor, Request, ResourceStore, Verifier)

NOW = datetime(2026, 11, 12, 9, 0, tzinfo=timezone.utc)
AGENT = "spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent"
PROXY = "spiffe://prod.enterprise-one.example/ns/edge/sa/access-proxy"     # identity-aware proxy (C-19)
ASHA_PW = "correct horse battery staple"            # illustrative value - not a real credential
PW = {"password": ASHA_PW}
PW_OTP = {"password": ASHA_PW, "otp": "otp-asha-sim"}
PW_HWK = {"password": ASHA_PW, "hardware_key": "hwk-asha-01"}


class Env:
    def __init__(self) -> None:
        self.now = NOW
        clock = lambda: self.now
        self.directory, self.verifier, self.log, self.res = Directory(), Verifier(), AuditLog(), ResourceStore()
        self.tx = DelegationService(clock)
        asha = Principal("u-1001", "person", {"roles": ["payments-approver"]})
        ravi = Principal("u-1002", "person", {"roles": ["payments-initiator"]})
        agent = Principal(AGENT, "agent", {"delegable": ["payments:view"]})
        self.directory.register(asha, "asha@enterprise-one.example")
        self.directory.register(ravi, "ravi@enterprise-one.example")
        self.directory.register(agent)
        self.directory.register(Principal(PROXY, "workload"))
        self.tx.record_consent("u-1001", AGENT)
        self.verifier.enroll_password("u-1001", ASHA_PW)
        self.verifier.enroll_otp("u-1001", "otp-asha-sim")
        self.verifier.enroll_hardware_key("u-1001", "hwk-asha-01")
        self.verifier.enroll_password("u-1002", "another long illustrative passphrase")
        self.res.put("pay-77", amount=25_000, initiator="u-1002", owner="u-1002")
        self.res.put("pay-12", amount=500, initiator="u-1002", owner="u-1002")
        self.res.put("pay-own", amount=500, initiator="u-1001", owner="u-1001")
        self.res.put("pay-bad", initiator="u-1002", owner="u-1002")                       # no amount
        self.res.put("pay-nan", amount=float("nan"), initiator="u-1002", owner="u-1002")
        self.notary = Notary()
        self.rm = ReferenceMonitor(self.directory, self.verifier, PolicyDecisionPoint(self.res), self.log,
                                   self.tx, user_proxy=PROXY, clock=clock, notary=self.notary, checkpoint_every=2)

    def run(self, action, resource_id, cred=None, who="asha@enterprise-one.example", peer=PROXY, **kw):
        return self.rm.handle(Request(who, action, resource_id, credential=cred or {}, **kw), lambda: "done", peer)

    def last(self, key):
        return self.log.records[-1][key]


class Identification(unittest.TestCase):
    def test_unknown_identifier_is_denied_generically_and_audited(self):
        e = Env()
        self.assertEqual(e.run("payments:approve", "pay-12", PW, who="nobody@enterprise-one.example"), (False, DENIED))
        self.assertEqual(e.last("reason"), "identification failed")

    def test_email_alias_is_case_insensitive_but_subject_id_is_not(self):
        e = Env()
        self.assertTrue(e.run("payments:approve", "pay-12", PW_OTP, who="ASHA@Enterprise-One.example")[0])
        self.assertEqual(e.last("subject"), "u-1001")
        self.assertFalse(e.run("payments:approve", "pay-12", PW_OTP, who="U-1001")[0])

    def test_identifier_cannot_be_rebound_to_another_principal(self):
        e = Env()
        with self.assertRaises(ValueError):
            e.directory.register(Principal("u-9999", "person"), "new@enterprise-one.example", "asha@enterprise-one.example")
        self.assertIsNone(e.directory.identify("new@enterprise-one.example"))      # all-or-nothing

    def test_registered_principal_cannot_be_silently_replaced(self):            # N-06
        e = Env()
        with self.assertRaises(ValueError):
            e.directory.register(Principal("u-1002", "person", {"roles": ["payments-approver"]}))

    def test_non_ascii_identifiers_are_matched_exactly(self):                   # N-06
        e = Env()
        e.directory.register(Principal("u-3001", "person"), "stra\u00dfe@enterprise-one.example")
        self.assertIsNone(e.directory.identify("STRASSE@enterprise-one.example"))


class Authentication(unittest.TestCase):
    def test_wrong_password(self):
        e = Env()
        self.assertEqual(e.run("payments:approve", "pay-12", {"password": "guess"}), (False, DENIED))
        self.assertEqual(e.last("reason"), "authentication failed")

    def test_missing_password_does_equal_work(self):                           # N-03
        e = Env()
        t0 = time.perf_counter(); e.verifier.verify(e.directory.identify("u-1001"), {}, NOW); known = time.perf_counter() - t0
        t0 = time.perf_counter(); e.verifier.verify(None, {}, NOW); unknown = time.perf_counter() - t0
        self.assertGreater(known, unknown / 3)        # both run scrypt; no order-of-magnitude difference

    def test_empty_second_factor_never_matches(self):           # R2-01 regression
        e = Env()
        self.assertEqual(e.verifier.verify(e.directory.identify("ravi@enterprise-one.example"),
                                           {"password": "another long illustrative passphrase", "hardware_key": ""},
                                           NOW).aal, 1)
        self.assertEqual(e.verifier.verify(e.directory.identify("u-1001"),
                                           {"password": ASHA_PW, "hardware_key": ""}, NOW).aal, 1)

    def test_aal_follows_two_distinct_factors(self):
        e = Env()
        asha = e.directory.identify("u-1001")
        self.assertEqual(e.verifier.verify(asha, PW, NOW).methods, ("pwd",))
        self.assertEqual(e.verifier.verify(asha, PW_OTP, NOW).aal, 2)
        self.assertEqual(e.verifier.verify(asha, PW_HWK, NOW).aal, 3)


class Authorization(unittest.TestCase):
    def test_authenticated_is_not_authorized_without_role(self):
        e = Env()
        e.run("payments:approve", "pay-own", {"password": "another long illustrative passphrase"},
              who="ravi@enterprise-one.example")
        self.assertEqual(e.last("reason"), "missing role payments-approver")

    def test_assurance_level_gates_approval(self):
        e = Env()
        e.run("payments:approve", "pay-12", PW)
        self.assertIn("below required AAL2", e.last("reason"))
        self.assertTrue(e.run("payments:approve", "pay-12", PW_OTP)[0])
        e.run("payments:approve", "pay-77", PW_OTP)
        self.assertIn("below required AAL3", e.last("reason"))
        self.assertTrue(e.run("payments:approve", "pay-77", PW_HWK)[0])

    def test_separation_of_duties_uses_the_stored_initiator(self):  # R2-02 regression
        e = Env()
        e.run("payments:approve", "pay-own", PW_HWK)
        self.assertIn("separation of duties", e.last("reason"))

    def test_request_cannot_supply_resource_attributes(self):       # R2-02 regression
        with self.assertRaises(TypeError):                         # no field exists to carry them
            Request("asha@enterprise-one.example", "payments:approve", "pay-77", resource={"amount": 1})

    def test_missing_or_invalid_amount_is_denied(self):            # R2-18 regression
        e = Env()
        for rid in ("pay-bad", "pay-nan"):
            self.assertFalse(e.run("payments:approve", rid, PW_HWK)[0])
            self.assertEqual(e.last("reason"), "payment amount missing or invalid")

    def test_unknown_action_and_unknown_resource_default_deny(self):
        e = Env()
        e.run("payments:delete", "pay-12", PW_HWK)
        self.assertIn("default deny", e.last("reason"))
        e.run("payments:approve", "pay-404", PW_HWK)
        self.assertEqual(e.last("reason"), "unknown resource")


class Delegation(unittest.TestCase):
    def delegated(self, e, scope=("payments:view",)):
        auth = e.verifier.verify(e.directory.identify("u-1001"), PW_OTP, NOW)
        return e.tx.issue(auth, AGENT, scope, "payments-api")

    def test_agent_can_view_for_subject_and_both_principals_are_recorded(self):
        e = Env()
        e.res.put("pay-mine", amount=10, initiator="u-1002", owner="u-1001")
        ok, _ = e.run("payments:view", "pay-mine", peer=AGENT, delegation=self.delegated(e))
        self.assertTrue(ok)
        self.assertEqual((e.last("subject"), e.last("actor"), e.last("outcome")), ("u-1001", AGENT, "completed"))

    def test_agent_cannot_approve_even_if_scope_says_so(self):
        e = Env()
        e.run("payments:approve", "pay-12", peer=AGENT, delegation=self.delegated(e, ("payments:approve",)))
        self.assertIn("actor not permitted", e.last("reason"))

    def test_agent_cannot_omit_itself_by_presenting_user_credentials(self):   # R2-03 regression
        e = Env()
        self.assertFalse(e.run("payments:approve", "pay-77", PW_HWK, peer=AGENT)[0])
        self.assertEqual(e.last("reason"), "non-human peer without delegated token")

    def test_requests_without_an_authenticated_non_human_peer_are_denied(self):  # N-01, N-02
        e = Env()
        self.assertFalse(e.run("payments:approve", "pay-77", PW_HWK, peer=None)[0])
        self.assertFalse(e.run("payments:approve", "pay-77", PW_HWK, peer="u-1002")[0])
        self.assertEqual(e.last("reason"), "no authenticated non-human transport peer")
        self.assertEqual(e.last("peer"), "u-1002")                              # the peer is always recorded

    def test_token_issuance_needs_consent_and_validation_checks_audience(self):  # N-05
        e = Env()
        auth = e.verifier.verify(e.directory.identify("u-1002"), {"password": "another long illustrative passphrase"}, NOW)
        with self.assertRaises(PermissionError):
            e.tx.issue(auth, AGENT, ("payments:view",), "payments-api")
        tok = e.tx.issue(e.verifier.verify(e.directory.identify("u-1001"), PW_OTP, NOW), AGENT, ("payments:view",), "hr-api")
        e.run("payments:view", "pay-12", peer=AGENT, delegation=tok)
        self.assertEqual(e.last("reason"), "invalid delegated token")

    def test_delegated_token_bound_to_actor_and_expiry(self):
        e = Env()
        tok = self.delegated(e)
        other = Principal("spiffe://prod.enterprise-one.example/ns/batch/sa/report", "workload")
        e.directory.register(other)
        e.run("payments:view", "pay-12", peer=other.subject_id, delegation=tok)
        self.assertEqual(e.last("reason"), "invalid delegated token")
        e.now = NOW + timedelta(minutes=6)
        e.run("payments:view", "pay-12", peer=AGENT, delegation=tok)
        self.assertEqual(e.last("reason"), "invalid delegated token")


class Accountability(unittest.TestCase):
    def test_permit_is_recorded_before_and_after_the_operation(self):
        e = Env()
        e.run("payments:approve", "pay-77", PW_HWK)
        self.assertEqual([r["outcome"] for r in e.log.records], ["started", "completed"])
        for f in ("subject", "client", "correlation_id", "aal", "amr", "auth_time", "policy", "decision"):
            self.assertIn(f, e.log.records[-1])

    def test_operation_does_not_run_if_audit_cannot_be_written(self):        # R2-05 regression
        e = Env()
        effects = []

        def broken(_):
            raise OSError("log store unavailable")
        e.log.append = broken
        ok, _ = e.rm.handle(Request("asha@enterprise-one.example", "payments:approve", "pay-77", credential=PW_HWK),
                            lambda: effects.append("paid"), PROXY)
        self.assertFalse(ok); self.assertEqual(effects, []); self.assertTrue(e.rm.audit_degraded)

    def test_failed_operation_is_recorded_as_permit_with_failed_outcome(self):
        e = Env()

        def boom():
            raise RuntimeError("downstream failure")
        ok, why = e.rm.handle(Request("asha@enterprise-one.example", "payments:approve", "pay-12", credential=PW_OTP), boom, PROXY)
        self.assertEqual((ok, why), (False, FAILED))                             # N-04: not reported as a denial
        self.assertEqual((e.last("decision"), e.last("outcome"), e.last("error")), ("permit", "failed", "RuntimeError"))

    def test_chain_detects_naive_edit(self):
        e = Env()
        e.run("payments:approve", "pay-12", PW_OTP); e.run("payments:approve", "pay-12", PW)
        self.assertTrue(e.log.verify_chain())
        e.log.records[0]["outcome"] = "denied"
        self.assertFalse(e.log.verify_chain())

    def test_rewrite_and_truncation_need_an_external_anchor(self):          # R2-04 regression
        e, notary = Env(), Notary()
        e.run("payments:approve", "pay-12", PW_OTP); e.run("payments:approve", "pay-77", PW_HWK)
        cp = notary.sign(*e.log.head())
        # An insider rewrites history and recomputes every hash: the chain alone still verifies...
        forged = AuditLog()
        for rec in e.log.records:
            forged.append({k: v for k, v in rec.items() if k not in ("hash", "prev")} | {"outcome": "denied"})
        self.assertTrue(forged.verify_chain())
        self.assertFalse(forged.verify_chain(cp, notary))           # ...but not against the checkpoint
        e.log.records.pop()                                         # truncation of the newest record
        self.assertTrue(e.log.verify_chain())
        self.assertFalse(e.log.verify_chain(cp, notary))

    def test_monitor_takes_periodic_checkpoints(self):                         # N-07
        e = Env()
        e.run("payments:approve", "pay-12", PW_OTP); e.run("payments:approve", "pay-77", PW_HWK)
        self.assertEqual(len(e.notary.checkpoints), 2)
        self.assertTrue(e.log.verify_chain(e.notary.checkpoints[-1], e.notary))


if __name__ == "__main__":
    unittest.main()
