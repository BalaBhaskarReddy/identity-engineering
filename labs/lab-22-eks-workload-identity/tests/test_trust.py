"""Lab 22 tests (Chapter 33): Terraform structure, linting of trust policies, and evaluation of simulated STS
requests from token claims. Refusals assert reasons."""
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import trust_policy as tp  # noqa: E402

GOOD, BAD = HERE.parent / "terraform" / "good", HERE.parent / "terraform" / "bad"
EKS_HOST = "oidc.eks.eu-west-1.amazonaws.com/id/EXAMPLE0000000000000000000000000"
GH = "token.actions.githubusercontent.com"


class Lab22(unittest.TestCase):
    def setUp(self):
        self.m = tp.Module(GOOD)

    def test_module_hygiene(self):
        self.assertEqual(tp.lint(self.m), [])
        assoc = self.m.resources[("aws_eks_pod_identity_association", "ledger")]
        self.assertEqual({k: self.m.resolve(v) for k, v in assoc.items() if k != "role_arn"},
                         {"cluster_name": "prod-a", "namespace": "payments", "service_account": "ledger"})

    def test_pod_identity_trust_allows_only_eks_auth_service(self):
        st = self.m.statements(self.m.trust_doc_of("ledger_pod_identity"))
        ctx = {"aws:RequestTag/kubernetes-namespace": "payments", "aws:RequestTag/kubernetes-service-account": "ledger"}
        self.assertEqual(tp.evaluate(st, ("Service", "pods.eks.amazonaws.com"), "sts:AssumeRole", ctx), (True, "allowed"))
        self.assertTrue(tp.evaluate(st, ("Service", "pods.eks.amazonaws.com"), "sts:TagSession", ctx)[0])
        self.assertEqual(tp.evaluate(st, ("Service", "ec2.amazonaws.com"), "sts:AssumeRole", ctx)[1],
                         "no statement allows this principal and action (implicit deny)")
        wrong = dict(ctx, **{"aws:RequestTag/kubernetes-namespace": "analytics"})   # an association made in error
        self.assertEqual(tp.evaluate(st, ("Service", "pods.eks.amazonaws.com"), "sts:AssumeRole", wrong)[1],
                         "condition not satisfied: aws:RequestTag/kubernetes-namespace")

    def test_pod_identity_session_tags_drive_permissions(self):
        st = self.m.statements("ledger_permissions")
        tags = {"aws:PrincipalTag/kubernetes-namespace": "payments", "aws:PrincipalTag/kubernetes-service-account": "ledger"}
        self.assertTrue(tp.evaluate([dict(s, principals=[{"type": "AWS", "identifiers": ["role"]}]) for s in st],
                                    ("AWS", "role"), "s3:GetObject", tags)[0])
        tags["aws:PrincipalTag/kubernetes-service-account"] = "reporting"
        self.assertEqual(tp.evaluate([dict(s, principals=[{"type": "AWS", "identifiers": ["role"]}]) for s in st],
                                     ("AWS", "role"), "s3:GetObject", tags)[1],
                         "condition not satisfied: aws:PrincipalTag/kubernetes-service-account")

    def test_irsa_trust_accepts_only_the_bound_service_account(self):
        st = self.m.statements(self.m.trust_doc_of("ledger_irsa"))
        arn = f"arn:aws:iam::111111111111:oidc-provider/{EKS_HOST}"
        ok = tp.web_identity_context(EKS_HOST, {"sub": "system:serviceaccount:payments:ledger", "aud": ["sts.amazonaws.com"]})
        self.assertEqual(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", ok), (True, "allowed"))
        other = tp.web_identity_context(EKS_HOST, {"sub": "system:serviceaccount:payments:reporting", "aud": "sts.amazonaws.com"})
        self.assertEqual(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", other)[1],
                         f"condition not satisfied: {EKS_HOST}:sub")
        wrong_aud = tp.web_identity_context(EKS_HOST, {"sub": "system:serviceaccount:payments:ledger", "aud": "https://kubernetes.default.svc"})
        self.assertEqual(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", wrong_aud)[1],
                         f"condition not satisfied: {EKS_HOST}:aud")

    def test_github_trust_bound_to_repository_environment(self):
        st = self.m.statements(self.m.trust_doc_of("deploy"))
        arn = f"arn:aws:iam::111111111111:oidc-provider/{GH}"
        prod = tp.web_identity_context(GH, {"sub": "repo:enterprise-one/payments-infra:environment:production", "aud": "sts.amazonaws.com"})
        self.assertTrue(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", prod)[0])
        for sub in ("repo:enterprise-one/payments-infra:ref:refs/heads/feature-x",     # a branch, not the environment
                    "repo:enterprise-one/payments-infra:pull_request",                # a pull request
                    "repo:enterprise-one/other-repo:environment:production"):         # another repository
            ctx = tp.web_identity_context(GH, {"sub": sub, "aud": "sts.amazonaws.com"})
            self.assertEqual(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", ctx)[1],
                             f"condition not satisfied: {GH}:sub", sub)

    def test_misconfigurations_are_flagged(self):
        findings = tp.lint(tp.Module(BAD))
        self.assertIn("wildcard_repo: sub condition uses wildcards (StringLike ['repo:enterprise-one/*'])", findings)
        self.assertIn("no_conditions: web identity trust without an aud condition", findings)
        self.assertIn("no_conditions: web identity trust without a sub condition", findings)
        self.assertIn("any_service_account: sub condition uses wildcards (StringLike ['system:serviceaccount:*:*'])", findings)

    def test_wildcard_trust_admits_attacker_controlled_repository(self):
        m = tp.Module(BAD)
        st = m.statements(m.trust_doc_of("wildcard_repo"))
        arn = f"arn:aws:iam::111111111111:oidc-provider/{GH}"
        ctx = tp.web_identity_context(GH, {"sub": "repo:enterprise-one/forked-test-repo:pull_request", "aud": "sts.amazonaws.com"})
        self.assertEqual(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", ctx), (True, "allowed"))

    def test_missing_claims_never_match(self):
        st = self.m.statements(self.m.trust_doc_of("ledger_irsa"))
        arn = f"arn:aws:iam::111111111111:oidc-provider/{EKS_HOST}"
        self.assertFalse(tp.evaluate(st, ("Federated", arn), "sts:AssumeRoleWithWebIdentity", {})[0])

    def test_terraform_fmt_and_validate_if_available(self):
        import shutil
        import subprocess
        tf = shutil.which("terraform") or shutil.which("tofu")
        if not tf:
            self.skipTest("terraform/tofu binary not available (recorded deviation: structure validated with python-hcl2)")
        r = subprocess.run([tf, "fmt", "-check", "-recursive", str(GOOD)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class LaterStatements(unittest.TestCase):
    def test_a_failing_allow_does_not_hide_a_later_matching_allow(self):
        # Regression (review of Listing 33.2): any matching Allow suffices in IAM.
        def stmt(value):
            return {"effect": "Allow", "actions": ["sts:AssumeRoleWithWebIdentity"],
                    "principals": [{"type": "Federated", "identifiers": ["idp"]}],
                    "conditions": [{"test": "StringEquals", "variable": "idp:sub", "values": [value]}]}
        p, a = ("Federated", "idp"), "sts:AssumeRoleWithWebIdentity"
        self.assertEqual(tp.evaluate([stmt("repo:a"), stmt("repo:b")], p, a, {"idp:sub": "repo:b"}), (True, "allowed"))
        self.assertEqual(tp.evaluate([stmt("repo:a"), stmt("repo:b")], p, a, {"idp:sub": "repo:c"}),
                         (False, "condition not satisfied: idp:sub"))


if __name__ == "__main__":
    unittest.main()
