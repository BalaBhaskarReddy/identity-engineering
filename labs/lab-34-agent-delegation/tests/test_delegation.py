"""Lab 34 tests: delegated authorization for agents. Each refusal asserts its reason."""
import sys
import time
import unittest
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab-50-token-exchange" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab-33-agent-identity" / "src"))
from delegation import AgentTokenService, ConsentStore, Denied, ToolGateway  # noqa: E402
from agent_registry import TD, AgentRegistry, sm  # noqa: E402
from exchange_lab import AS  # noqa: E402

ISS = "https://login.enterprise-one.example"
AGENT_GW, PAY, MAIL = "https://agents.enterprise-one.example", "https://api.enterprise-one.example/payments", "https://api.enterprise-one.example/mail"
DIGEST = "sha256:" + "b2" * 32
SEL = {"k8s:ns:agents", "k8s:sa:assistant", f"container:image_digest:{DIGEST}"}
PAYMENT = {"creditor_iban": "DE02100100100006820101", "amount": "120.00", "currency": "EUR"}   # illustrative
NOW = time.time()


def csr():
    k = ec.generate_private_key(ec.SECP256R1())
    return x509.CertificateSigningRequestBuilder().subject_name(x509.Name([])).sign(k, hashes.SHA256())


class Delegation(unittest.TestCase):
    def setUp(self):
        self.server = sm.SpireServer(TD)
        node, _ = self.server.attest_agent(self.server.create_join_token(), csr())
        self.reg = AgentRegistry(self.server, node, {"u-owner-17", "u-platsec-2"})
        self.reg.register("assistant", "u-owner-17", "banking assistant", {"pay_bill", "get_balance"}, DIGEST, "high")
        self.reg.approve("assistant", "u-platsec-2")
        self.agent = f"spiffe://{TD}/agent/assistant"
        self.AS = AS(ISS)
        self.AS.allow_exchange("agent-runtime", AGENT_GW, {PAY: {"payments:initiate"}, MAIL: {"mail:send"}})
        self.consents = ConsentStore()
        self.consents.grant("cust-4711", self.agent, {"payments:initiate"}, NOW + 3600)
        self.tts = AgentTokenService(self.AS, self.reg, self.consents)
        self.gw = ToolGateway(self.AS, self.reg, {
            "pay_bill": {"audience": PAY, "scope": "payments:initiate", "bound_to_rar": True, "high_risk": True},
            "send_mail": {"audience": MAIL, "scope": "mail:send"}}, humans={"cust-4711"})
        self.user = self.AS.issue("cust-4711", "mobile-app", AGENT_GW, {"payments:initiate"}, NOW,
                                  authorization_details=[{"type": "payment_initiation", "params": PAYMENT}],
                                  may_act={"sub": self.agent})

    def delegated(self, aud=PAY, scope=("payments:initiate",)):
        actor = self.tts.actor_token(self.reg.jwt_svid("assistant", SEL, [ISS]), NOW)
        return self.tts.exchange(self.user, actor, aud, set(scope), NOW)

    def test_delegated_payment_with_fresh_approval(self):
        tok = self.delegated()
        self.gw.approve("cust-4711", "pay_bill", PAYMENT, NOW)
        self.assertEqual(self.gw.call("pay_bill", PAYMENT, tok, NOW)["status"], "done")
        self.assertEqual(self.gw.log[-1]["act"], [self.agent])            # both principals in the record

    def test_injected_parameters_refused(self):
        tok = self.delegated()
        evil = dict(PAYMENT, creditor_iban="DE00999999999999999999", amount="4900.00")
        self.gw.approve("cust-4711", "pay_bill", evil, NOW)                 # even a (tricked) approval does not help
        with self.assertRaisesRegex(Denied, "differ from what the user authorized"):
            self.gw.call("pay_bill", evil, tok, NOW)

    def test_high_risk_needs_approval_for_exact_parameters(self):
        tok = self.delegated()
        with self.assertRaisesRegex(Denied, "human approval required"):
            self.gw.call("pay_bill", PAYMENT, tok, NOW)

    def test_agent_own_token_is_not_authority(self):
        """Agent identity is not solved by a service account: the agent's own token carries no human."""
        own = self.AS.issue(self.agent, "agent-runtime", PAY, {"payments:initiate"}, NOW)
        with self.assertRaisesRegex(Denied, "not a human principal"):
            self.gw.call("pay_bill", PAYMENT, own, NOW)

    def test_withdrawn_consent_stops_exchange(self):
        self.consents.withdraw("cust-4711", self.agent)
        with self.assertRaisesRegex(Denied, "no active consent"):
            self.delegated()

    def test_scope_beyond_consent_refused(self):
        with self.assertRaisesRegex(Denied, "exceeds the user's consent"):
            self.delegated(aud=MAIL, scope=("mail:send",))

    def test_suspended_agent_refused_at_gateway(self):
        tok = self.delegated()
        self.reg.suspend("assistant")
        self.gw.approve("cust-4711", "pay_bill", PAYMENT, NOW)
        with self.assertRaisesRegex(Denied, "not a registered, active agent"):
            self.gw.call("pay_bill", PAYMENT, tok, NOW)

    def test_wrong_audience_token_refused(self):
        self.consents.grant("cust-4711", self.agent, {"payments:initiate", "mail:send"}, NOW + 3600)
        user = self.AS.issue("cust-4711", "mobile-app", AGENT_GW, {"payments:initiate", "mail:send"}, NOW,
                             may_act={"sub": self.agent})
        self.user = user
        mail_tok = self.delegated(aud=MAIL, scope=("mail:send",))
        with self.assertRaisesRegex(Denied, "token refused"):
            self.gw.call("pay_bill", PAYMENT, mail_tok, NOW)

    def test_tool_outside_capabilities_refused(self):
        self.reg.agents["assistant"].capabilities = frozenset({"get_balance"})
        tok = self.delegated()
        self.gw.approve("cust-4711", "pay_bill", PAYMENT, NOW)
        with self.assertRaisesRegex(Denied, "outside the agent's registered capabilities"):
            self.gw.call("pay_bill", PAYMENT, tok, NOW)

    def test_may_act_names_the_agent(self):
        """A different agent cannot use a token whose may_act names the assistant."""
        self.reg.register("other", "u-owner-17", "x", {"pay_bill"}, DIGEST)
        self.reg.approve("other", "u-platsec-2")
        self.consents.grant("cust-4711", f"spiffe://{TD}/agent/other", {"payments:initiate"}, NOW + 3600)
        sel = {"k8s:ns:agents", "k8s:sa:other", f"container:image_digest:{DIGEST}"}
        actor = self.tts.actor_token(self.reg.jwt_svid("other", sel, [ISS]), NOW)
        with self.assertRaisesRegex(Exception, "may_act"):
            self.tts.exchange(self.user, actor, PAY, {"payments:initiate"}, NOW)


if __name__ == "__main__":
    unittest.main()
