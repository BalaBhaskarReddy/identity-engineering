"""Lab 42 tests (Chapters 58, 59): the structured-authentication teaching model with real CEL, and the
reference-architecture invariants over the manifests and Terraform. Keys are generated per run."""
import copy
import json
import shutil
import sys
import time
import unittest
from pathlib import Path

import jwt
import yaml
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import reference as r  # noqa: E402

NOW = int(time.time())
WF, CI = "https://login.enterprise-one.example/workforce", "https://token.actions.ci.enterprise-one.example"
SA_ISSUER = "https://oidc.eks.region-a.amazonaws.com/id/EXAMPLE0000000000000000000000000"


def keypair(kid):
    k = ec.generate_private_key(ec.SECP256R1())
    pub = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(k.public_key()))
    return k, {**pub, "kid": kid, "alg": "ES256"}


class StructuredAuthn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = next(d for d in r.load_manifests() if d["kind"] == "AuthenticationConfiguration")
        cls.wk, wj = keypair("wf-1")
        cls.ck, cj = keypair("ci-1")
        cls.auth = r.Authenticator(cls.cfg, {WF: {"keys": [wj]}, CI: {"keys": [cj]}}, SA_ISSUER)

    def tok(self, key, kid, **claims):
        base = {"iat": NOW, "exp": NOW + 600}
        return jwt.encode({**base, **claims}, key, algorithm="ES256", headers={"kid": kid})

    def wf(self, **kw):
        c = dict(iss=WF, aud="kubernetes-prod", email="a.admin@enterprise-one.example", groups=["platform-admins"],
                 oid="0000-illustrative", acr="aal3")
        c.update(kw)
        return self.tok(self.wk, "wf-1", **c)

    def test_workforce_admin_mapped_with_prefixes(self):
        user = self.auth.authenticate(self.wf(), NOW)
        self.assertEqual(user, {"username": "oidc:a.admin@enterprise-one.example", "groups": ["oidc:platform-admins"],
                                "uid": "0000-illustrative"})

    def test_aal2_token_refused_by_claim_rule(self):
        with self.assertRaises(r.AuthError) as ctx:
            self.auth.authenticate(self.wf(acr="aal2"), NOW)
        self.assertIn("AAL3", str(ctx.exception))

    def test_unverified_email_refused(self):
        # kube-apiserver requires claims.email_verified to be checked when username.expression uses claims.email
        with self.assertRaises(r.AuthError) as ctx:
            self.auth.authenticate(self.wf(email_verified=False), NOW)
        self.assertIn("unverified", str(ctx.exception))
        self.assertTrue(any("email_verified" in v["expression"] for v in self.cfg["jwt"][0]["claimValidationRules"]))

    def test_long_lived_token_refused(self):
        with self.assertRaises(r.AuthError):
            self.auth.authenticate(self.wf(exp=NOW + 86400), NOW)

    def test_wrong_audience_and_expired_refused(self):
        with self.assertRaises(r.AuthError):
            self.auth.authenticate(self.wf(aud="another-cluster"), NOW)
        with self.assertRaises(r.AuthError):
            self.auth.authenticate(self.wf(), NOW + 3600)

    def test_system_group_injection_neutralised_by_prefix_and_refused_without_it(self):
        user = self.auth.authenticate(self.wf(groups=["system:masters"]), NOW)
        self.assertEqual(user["groups"], ["oidc:system:masters"])           # prefixed: not the real system group
        unprefixed = copy.deepcopy(self.cfg)
        unprefixed["jwt"][0]["claimMappings"]["groups"]["expression"] = "claims.groups"
        auth = r.Authenticator(unprefixed, self.auth.jwks, SA_ISSUER)
        with self.assertRaises(r.AuthError) as ctx:                           # the userValidationRule is the backstop
            auth.authenticate(self.wf(groups=["system:masters"]), NOW)
        self.assertIn("reserved system prefix", str(ctx.exception))

    def test_ci_only_production_environment(self):
        good = self.tok(self.ck, "ci-1", iss=CI, aud="kubernetes-prod-deploy",
                        sub="repo:enterprise-one/platform-deploy:environment:production")
        self.assertEqual(self.auth.authenticate(good, NOW)["groups"], ["ci:deployers"])
        fork = self.tok(self.ck, "ci-1", iss=CI, aud="kubernetes-prod-deploy", sub="repo:enterprise-one/experiments:pull_request")
        with self.assertRaises(r.AuthError):
            self.auth.authenticate(fork, NOW)

    def test_issuer_equal_to_service_account_issuer_rejected(self):
        bad = copy.deepcopy(self.cfg)
        bad["jwt"][1]["issuer"]["url"] = SA_ISSUER
        with self.assertRaises(ValueError):
            r.Authenticator(bad, {}, SA_ISSUER)


class Invariants(unittest.TestCase):
    def test_reference_manifests_and_terraform_are_compliant(self):
        self.assertEqual(r.check_manifests(r.load_manifests()), [])
        self.assertEqual(r.check_terraform(r.load_terraform()), [])

    def test_manifest_regressions_are_caught(self):
        docs = copy.deepcopy(r.load_manifests())
        dep = next(d for d in docs if d["kind"] == "Deployment")["spec"]["template"]["spec"]
        dep["serviceAccountName"] = "default"
        dep["automountServiceAccountToken"] = True
        dep["containers"][0]["image"] = "registry.enterprise-one.example/payments-api:latest"
        next(d for d in docs if d["kind"] == "PeerAuthentication")["spec"]["mtls"]["mode"] = "PERMISSIVE"
        next(d for d in docs if d["kind"] == "ValidatingAdmissionPolicy")["spec"]["failurePolicy"] = "Ignore"
        codes = sorted({f.split()[0] for f in r.check_manifests(docs)})
        self.assertEqual(codes, ["RA-02", "RA-03", "RA-04", "RA-07", "RA-10"])

    def test_terraform_regressions_are_caught(self):
        src = r.ROOT / "terraform" / "reference"
        tmp = Path(__file__).resolve().parent / "_tf"
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(src, tmp)
        try:
            cc = (tmp / "cross_cloud.tf").read_text()
            cc = cc.replace('"system:serviceaccount:reporting:reporting-export"', '"system:serviceaccount:reporting:*"')
            cc = cc.replace("attribute_condition = \"assertion.arn.startsWith('arn:aws:sts::111111111111:assumed-role/prod-reporting-export/')\"",
                            'attribute_condition = ""')
            (tmp / "cross_cloud.tf").write_text(cc)
            eks = (tmp / "eks_identity.tf").read_text().replace("max_session_duration = 3600", "max_session_duration = 43200")
            (tmp / "eks_identity.tf").write_text(eks)
            codes = sorted({f.split()[0] for f in r.check_terraform(r.load_terraform(tmp))})
            self.assertEqual(codes, ["RA-20", "RA-21", "RA-22"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_vap_expressions_compile_and_hold_for_reference_pod(self):
        vap = next(d for d in r.load_manifests() if d["kind"] == "ValidatingAdmissionPolicy")
        pod = {"spec": next(d for d in r.load_manifests() if d["kind"] == "Deployment")["spec"]["template"]["spec"]}
        results = [bool(r._cel(v["expression"], {"object": pod})) for v in vap["spec"]["validations"]]
        self.assertTrue(len(results) == 5 and all(results), results)
        exprs = [v["expression"] for v in vap["spec"]["validations"]]
        digest = pod["spec"]["containers"][0]["image"]
        pod["spec"]["containers"][0]["image"] = "busybox:latest"
        self.assertFalse(bool(r._cel(exprs[2], {"object": pod})))
        # Regression (review of Listing 59.2): init and ephemeral containers must not bypass digest pinning.
        pod["spec"]["containers"][0]["image"] = digest
        pod["spec"]["initContainers"] = [{"name": "init", "image": "busybox:latest"}]
        self.assertFalse(bool(r._cel(exprs[3], {"object": pod})))
        pod["spec"]["initContainers"] = [{"name": "init", "image": digest}]
        pod["spec"]["ephemeralContainers"] = [{"name": "debug", "image": "busybox:latest"}]
        self.assertTrue(bool(r._cel(exprs[3], {"object": pod})))
        self.assertFalse(bool(r._cel(exprs[4], {"object": pod})))

    @unittest.skipUnless(shutil.which("terraform"), "terraform binary not available in this environment")
    def test_terraform_validate(self):
        import subprocess
        d = r.ROOT / "terraform" / "reference"
        subprocess.run(["terraform", "init", "-backend=false"], cwd=d, check=True)
        subprocess.run(["terraform", "validate"], cwd=d, check=True)


if __name__ == "__main__":
    unittest.main()
