"""Tests for the Chapter 3 identity inventory checks (v0.2.0). Run from this folder: python3 -m unittest -v

Table-driven: every rule has at least one record that triggers it and one similar record that
does not, and every identity type appears in at least one case. All identifiers are illustrative.
"""
import unittest
from dataclasses import replace
from datetime import date

from inventory import Credential, IdentityRecord, IdentityType as T, check, check_all, credential_maturity, env_class

TODAY = date(2026, 11, 12)
OLD = date(2025, 1, 1)
SVID = Credential("x509_svid", TODAY, TODAY)


def rec(identity_id="spiffe://prod.enterprise-one.example/ns/payments/sa/ledger", type=T.WORKLOAD, **kw):
    base = dict(owner="u-2040", credentials=[SVID], last_used=TODAY, used_by={"payments/ledger"},
                environments={"prod"}, created=OLD)
    base.update(kw)
    return IdentityRecord(identity_id, type, **base)


def rules(r):
    return {x.rule for x in check(r, TODAY)}


# (rule, record that must trigger it, similar record that must not)
CASES = [
    ("INV-00", rec(status="Retired"), rec(status="Active")),
    ("INV-00", rec(credentials=[Credential("x509_svid", date(2027, 1, 1))]), rec()),
    ("INV-01", rec(owner=None, credentials=[Credential("x509_svid", date(2027, 1, 1))]), rec(credentials=[Credential("x509_svid", date(2027, 1, 1))])),  # future date does not hide other rules
    ("INV-01", rec(owner=None), rec()),
    ("INV-01", rec("https://api.enterprise-one.example/payments", T.API, owner=None, credentials=[]),
               rec("https://api.enterprise-one.example/payments", T.API, credentials=[])),
    ("INV-02", rec(owner_active=False), rec()),
    ("INV-02", rec("u-1999", T.WORKFORCE, owner=None, source_active=False, used_by={"u-1999"}),
               rec("u-1999", T.WORKFORCE, owner=None, used_by={"u-1999"})),
    ("INV-03", rec("svc-reporting", T.SERVICE, credentials=[Credential("password", OLD)]),
               rec("svc-reporting", T.SERVICE, credentials=[Credential("password", date(2026, 11, 1), date(2027, 1, 1))])),
    ("INV-03", rec("app-crm", T.APPLICATION, credentials=[Credential("client_secret", date(2026, 11, 1), date(2028, 11, 1))]),
               rec("app-crm", T.APPLICATION, credentials=[Credential("private_key_jwt", date(2026, 11, 1), date(2028, 11, 1))])),
    ("INV-03", rec("svc-batch", T.SERVICE, credentials=[Credential("ssh_key", date(2019, 5, 1))]),
               rec("svc-batch", T.SERVICE, credentials=[Credential("ssh_key", date(2019, 5, 1), date(2020, 5, 1))])),  # expired: not live
    ("INV-04", rec(credentials=[Credential("access_key", date(2026, 11, 1), date(2026, 12, 1))], platform_federation_available=True),
               rec(credentials=[Credential("access_key", date(2026, 11, 1), date(2026, 12, 1))])),
    ("INV-05", rec(last_used=date(2026, 1, 5)), rec(last_used=None, created=date(2026, 11, 1))),        # new identity: grace period
    ("INV-05", rec("u-1001", T.WORKFORCE, owner=None, last_used=None, used_by={"u-1001"}),
               rec("c-77", T.CONSUMER, owner=None, last_used=None, used_by={"c-77"})),               # consumers excluded
    ("INV-05", rec("host-db-17", T.MACHINE, credentials=[Credential("x509_cert", date(2026, 6, 1), date(2027, 6, 1), binding="hardware_key")], last_used=date(2026, 9, 1)),
               rec("host-db-17", T.MACHINE, credentials=[Credential("x509_cert", date(2026, 6, 1), date(2027, 6, 1), binding="hardware_key")])),
    ("INV-06", rec(used_by={"payments/ledger", "batch/reports"}), rec(used_by={"payments/ledger"})),
    ("INV-07", rec(environments={"production", "test"}), rec(environments={"prod", "prod-eu"})),
    ("INV-07", rec(environments={"prd-eu", "staging"}), rec(environments={"production", "production-eu", "prd-eu", "dr"})),
    ("INV-03", rec("svc-sync", T.SERVICE, credentials=[Credential("refresh_token", date(2026, 1, 1))]),
               rec("svc-sync", T.SERVICE, credentials=[Credential("x509_svid", TODAY, TODAY)])),
    ("INV-08", rec(interactive_logins=3), rec()),
    ("INV-08", rec("svc-reporting", T.SERVICE, interactive_logins=1), rec("did:example:holder-1", T.DECENTRALIZED, owner=None, interactive_logins=4)),
    ("INV-08", rec("app-crm", T.APPLICATION, interactive_logins=2), rec("dev-laptop-4411", T.DEVICE, interactive_logins=40)),
    ("INV-09", rec("u-1001", T.WORKFORCE, owner=None, privileged=True, used_by={"u-1001"}),
               rec("adm-u-1001", T.PRIVILEGED, owner=None, privileged=True, used_by={"u-1001"})),
    ("INV-10", rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT,
                   credentials=[Credential("user_refresh_token", date(2026, 11, 1), date(2027, 2, 1), subject="u-1001")]),
               rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT,
                   credentials=[Credential("delegated_token", TODAY, TODAY, subject="u-1001",
                                           actor="spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", binding="key")])),
    ("INV-10", rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT,
                   credentials=[Credential("delegated_token", TODAY, TODAY, subject="u-1001", actor="spiffe://prod.enterprise-one.example/ns/other")]),
               rec("client:partner-acme-agents", T.AGENT, credentials=[Credential("private_key_jwt", date(2026, 6, 1), date(2027, 6, 1), binding="key")])),
    ("INV-11", rec("svc-deploy", T.SERVICE, privileged=True, credentials=[Credential("api_key", date(2026, 11, 1), date(2026, 12, 1))]),
               rec("svc-deploy", T.SERVICE, privileged=True, credentials=[Credential("oidc_federation", TODAY, TODAY)])),
    ("INV-09", rec("p-acme-88", T.PARTNER, owner=None, privileged=True, used_by={"p-acme-88"}),
               rec("p-acme-88", T.PARTNER, owner=None, used_by={"p-acme-88"})),
    ("INV-05", rec("dev-laptop-4411", T.DEVICE, credentials=[Credential("tpm_device_cert", date(2026, 3, 1), date(2027, 3, 1))], last_used=date(2026, 8, 1)),
               rec("dev-laptop-4411", T.DEVICE, credentials=[Credential("tpm_device_cert", date(2026, 3, 1), date(2027, 3, 1))])),
    ("INV-12", rec("adm-shared", T.PRIVILEGED, owner=None, used_by={"u-1", "u-2", "u-3"}),
               rec("adm-u-1", T.PRIVILEGED, owner=None, used_by={"u-1"})),
    ("INV-13", rec(status="disabled", credentials=[Credential("x509_cert", date(2026, 6, 1), date(2027, 6, 1))]),
               rec(status="disabled", credentials=[Credential("x509_cert", date(2025, 6, 1), date(2026, 6, 1))])),
    ("INV-13", rec("svc-legacy", T.SERVICE, status="disabled", credentials=[Credential("keytab", date(2026, 1, 1))]),
               rec("svc-legacy", T.SERVICE, status="disabled", credentials=[Credential("password", date(2026, 1, 1))])),
    ("INV-10", rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT,
                   credentials=[Credential("user_refresh_token", date(2026, 11, 1), date(2027, 2, 1), subject="u-1001",
                                           actor="spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent")]),
               rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT)),       # actor label on a user token does not help
    ("INV-13", rec("u-1777", T.WORKFORCE, owner=None, status="suspended", used_by={"u-1777"},
                   credentials=[Credential("personal_access_token", date(2026, 9, 1), date(2027, 9, 1))]),
               rec("u-1777", T.WORKFORCE, owner=None, status="suspended", used_by={"u-1777"},
                   credentials=[Credential("passkey", date(2026, 1, 1)), Credential("password", date(2026, 1, 1))])),
]


class InventoryChecks(unittest.TestCase):
    def test_each_rule_triggers_and_does_not_trigger(self):
        for rule, bad, good in CASES:
            with self.subTest(rule=rule, bad=bad.identity_id):
                self.assertIn(rule, rules(bad))
                self.assertNotIn(rule, rules(good))

    def test_every_identity_type_is_exercised(self):
        seen = {r.type for _, b, g in CASES for r in (b, g)}
        self.assertEqual(seen, set(T))

    def test_healthy_records_of_each_family_have_no_findings(self):
        for r in (rec(), rec("u-1001", T.WORKFORCE, owner=None, used_by={"u-1001"}),
                  rec("did:example:holder-1", T.DECENTRALIZED, owner=None, credentials=[], interactive_logins=2)):
            with self.subTest(r=r.identity_id):
                self.assertEqual(rules(r), set())

    def test_agent_with_own_static_secret_is_a_secret_problem_not_a_user_credential(self):
        agent = rec("spiffe://prod.enterprise-one.example/ns/assist/sa/expense-agent", T.AGENT,
                    credentials=[Credential("password", OLD)])
        self.assertIn("INV-03", rules(agent)); self.assertNotIn("INV-10", rules(agent))

    def test_disabled_identities_report_only_live_credentials(self):
        self.assertEqual(rules(rec(status="disabled", owner=None, credentials=[])), set())

    def test_credential_maturity_has_kind_and_binding(self):
        self.assertEqual(credential_maturity(Credential("password", OLD)), ("static secret", "bearer"))
        self.assertEqual(credential_maturity(Credential("private_key_jwt", OLD)), ("long-lived key pair", "key"))   # default by kind
        with self.assertRaises(ValueError):
            Credential("password", OLD, binding="hardware_key")
        with self.assertRaises(ValueError):
            Credential("x509_cert", OLD, binding="bearer")
        self.assertEqual(credential_maturity(Credential("tpm_device_cert", OLD, binding="hardware_key")), ("long-lived key pair", "hardware_key"))
        self.assertEqual(credential_maturity(Credential("x509_svid", TODAY, TODAY, binding="key")), ("short-lived platform-issued", "key"))

    def test_environment_normalization(self):
        self.assertEqual([env_class(e) for e in ("Prod", "production", "prod-eu", "production-eu", "prd_eu", "dr", "staging", "test", "producer-sandbox", "dr-test", "live-demo")],
                         ["prod", "prod", "prod", "prod", "prod", "prod", "nonprod", "nonprod", "nonprod", "nonprod", "nonprod"])

    def test_results_are_ordered_by_severity(self):
        out = check_all([rec(last_used=date(2026, 1, 5)), rec(owner=None)], TODAY)
        self.assertEqual([x.severity for x in out], ["high", "medium"])


if __name__ == "__main__":
    unittest.main()
