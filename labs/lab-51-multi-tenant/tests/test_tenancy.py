"""Lab 51 tests: the real OpenFGA model tests, then tenant resolution, issuer validation, lifecycle and isolation."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import jwt

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
from tenancy import PartnerIdP, Registry, TenancyError, TenantScopedStore  # noqa: E402

PORTAL = "https://partners.enterprise-one.example"
NOW = 1_800_000_000


def fga() -> str:
    for c in (os.environ.get("FGA"), str(Path.home() / ".cache/identity-engineering/bin/fga"), shutil.which("fga")):
        if c and Path(c).exists():
            return c
    raise FileNotFoundError("fga CLI not found: run `make tools` or set FGA=/path/to/fga")


class OpenFgaTenancyModel(unittest.TestCase):
    def test_model_tests_pass_in_real_openfga(self):
        r = subprocess.run([fga(), "model", "test", "--tests", str(LAB / "model" / "tenants.fga.yaml"), "--verbose",
                            "--suppress-summary"], capture_output=True, text=True, timeout=120)
        results = json.loads(r.stdout)
        names = {t["name"] for t in results}
        self.assertIn("support access is time-bound, view-only and tenant-specific", names)
        bad = [(t["name"], res.get("request")) for t in results for k in ("check_results", "list_objects_results")
               for res in t.get(k) or [] if res.get("error") or res.get("expected") != res.get("got")]
        self.assertEqual(bad, [])


class Tenancy(unittest.TestCase):
    def setUp(self):
        self.reg = Registry(PORTAL)
        self.acme, self.globex = PartnerIdP("https://idp.acme.example"), PartnerIdP("https://login.globex.example")
        self.reg.onboard("acme", self.acme.issuer, {"acme.example"}, self.acme.key.public_key(),
                         {"acme.example": "e1-verify=acme"})
        self.reg.onboard("globex", self.globex.issuer, {"globex.example"}, self.globex.key.public_key(),
                         {"globex.example": "e1-verify=globex"})
        self.reg.transition("acme", "active")
        self.reg.transition("globex", "active")

    def test_domain_claims_need_proof_and_are_unique(self):
        with self.assertRaisesRegex(TenancyError, "not verified"):
            self.reg.onboard("evil", "https://idp.evil.example", {"evil.example"}, None, {})
        with self.assertRaisesRegex(TenancyError, "already verified by another tenant"):
            self.reg.onboard("evil", "https://idp.evil.example", {"acme.example"}, None, {"acme.example": "e1-verify=evil"})

    def test_discovery_is_a_hint_for_verified_domains_only(self):
        self.assertEqual(self.reg.discover("bo@ACME.example"), "acme")
        with self.assertRaisesRegex(TenancyError, "no active tenant"):
            self.reg.discover("x@gmail.example")

    def test_sign_in_maps_issuer_to_tenant(self):
        ctx = self.reg.authenticate(self.acme.token("u-17", PORTAL, NOW), NOW)
        self.assertEqual(ctx, {"tenant": "acme", "user": "u-17@acme"})

    def test_unknown_issuer_refused(self):
        """BingBang pattern: a token from any other directory must not be accepted."""
        rogue = PartnerIdP("https://login.any-tenant.example")
        with self.assertRaisesRegex(TenancyError, "not a configured tenant IdP"):
            self.reg.authenticate(rogue.token("u-1", PORTAL, NOW), NOW)

    def test_token_signed_by_another_tenant_for_this_issuer_refused(self):
        claims = jwt.decode(self.globex.token("u-1", PORTAL, NOW), options={"verify_signature": False})
        claims["iss"] = self.acme.issuer
        forged = jwt.encode(claims, self.globex.key, algorithm="ES256")      # Globex's key, Acme's issuer
        with self.assertRaisesRegex(TenancyError, "token invalid"):
            self.reg.authenticate(forged, NOW)

    def test_tenant_claim_must_match_issuer(self):
        with self.assertRaisesRegex(TenancyError, "does not match"):
            self.reg.authenticate(self.acme.token("u-17", PORTAL, NOW, tenant="globex"), NOW)

    def test_email_never_links_accounts(self):
        """nOAuth pattern: same email from two IdPs gives two accounts, keyed by (iss, sub)."""
        a = self.reg.authenticate(self.acme.token("u-1", PORTAL, NOW, email="cfo@acme.example"), NOW)
        g = self.reg.authenticate(self.globex.token("u-9", PORTAL, NOW, email="cfo@acme.example"), NOW)
        self.assertNotEqual(a, g)
        self.assertEqual(g["tenant"], "globex")

    def test_mfa_assertion_required(self):
        with self.assertRaisesRegex(TenancyError, "did not assert MFA"):
            self.reg.authenticate(self.acme.token("u-17", PORTAL, NOW, amr=["pwd"]), NOW)

    def test_wrong_audience_refused(self):
        with self.assertRaisesRegex(TenancyError, "token invalid"):
            self.reg.authenticate(self.acme.token("u-17", "https://other-app.example", NOW), NOW)

    def test_suspended_and_terminated_tenants_refused(self):
        self.reg.transition("acme", "suspended")
        with self.assertRaisesRegex(TenancyError, "tenant is suspended"):
            self.reg.authenticate(self.acme.token("u-17", PORTAL, NOW), NOW)
        self.reg.transition("acme", "terminated")
        with self.assertRaisesRegex(TenancyError, "cannot go from terminated to active"):
            self.reg.transition("acme", "active")

    def test_data_isolation_requires_tenant_context(self):
        store = TenantScopedStore()
        store.insert("acme", {"id": "r1"})
        store.insert("globex", {"id": "r2"})
        self.assertEqual([r["id"] for r in store.query({"tenant": "acme"})], ["r1"])
        with self.assertRaisesRegex(TenancyError, "without tenant context"):
            store.query(None)
        with self.assertRaisesRegex(TenancyError, "cross-tenant filter refused"):
            store.query({"tenant": "acme"}, tenant="globex")


if __name__ == "__main__":
    unittest.main()
