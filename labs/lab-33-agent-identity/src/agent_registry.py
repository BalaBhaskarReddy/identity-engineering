"""Lab 33 - agent identity: registration, ownership, attestation-gated SVIDs and lifecycle (Chapter 52).

TEACHING CODE (Python 3.13, cryptography 50, PyJWT 2.15). An agent is a registered principal with an accountable human
owner, a purpose, a capability set, a pinned runtime image and a lifecycle state. Its credentials are SPIFFE SVIDs from
Lab 21's SPIRE teaching model (imported, not copied): issued only while the agent is active and only to a workload whose
attested selectors include the registered image digest. Identifiers are illustrative; keys are generated per run.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab-21-spire" / "src"))
import spire_model as sm  # noqa: E402  (Lab 21)

TD = "prod.enterprise-one.example"
STATES = {"registered": {"active", "retired"}, "active": {"suspended", "retired"}, "suspended": {"active", "retired"},
          "retired": set()}


class AgentError(Exception):
    pass


@dataclass
class Agent:
    name: str
    owner: str                       # an accountable human (workforce identity), never another agent
    purpose: str
    capabilities: frozenset          # tools the agent may ever call (capability ceiling)
    image_digest: str                # the runtime image that may hold this identity
    risk_tier: str = "standard"
    state: str = "registered"
    approved_by: str | None = None
    entry_id: str | None = None
    history: list = field(default_factory=list)

    @property
    def spiffe_id(self) -> str:
        return f"spiffe://{TD}/agent/{self.name}"


class AgentRegistry:
    def __init__(self, server: sm.SpireServer, node_id: str, workforce: set):
        self.server, self.node_id, self.workforce = server, node_id, workforce
        self.agents: dict[str, Agent] = {}

    def register(self, name, owner, purpose, capabilities, image_digest, risk_tier="standard") -> Agent:
        if owner not in self.workforce:
            raise AgentError("owner must be an active workforce identity")
        if not capabilities:
            raise AgentError("an agent without declared capabilities cannot be registered")
        a = Agent(name, owner, purpose, frozenset(capabilities), image_digest, risk_tier)
        self.agents[name] = a
        return a

    def approve(self, name: str, approver: str):
        a = self.agents[name]
        if approver == a.owner:
            raise AgentError("the owner cannot approve their own agent")
        a.approved_by = approver
        self._transition(a, "active")
        selectors = {"k8s:ns:agents", f"k8s:sa:{a.name}", f"container:image_digest:{a.image_digest}"}
        a.entry_id = self.server.create_entry(a.spiffe_id, self.node_id, selectors, x509_ttl=3600, jwt_ttl=300).entry_id

    def _transition(self, a: Agent, new: str):
        if new not in STATES[a.state]:
            raise AgentError(f"cannot go from {a.state} to {new}")
        a.history.append((a.state, new))
        a.state = new

    def suspend(self, name):
        self._transition(self.agents[name], "suspended")

    def resume(self, name):
        self._transition(self.agents[name], "active")

    def retire(self, name):
        a = self.agents[name]
        self._transition(a, "retired")
        self.server.entries.pop(a.entry_id, None)               # no entry, no SVID: the identity ends at the source

    def owner_left(self, owner: str) -> list:
        """Leaver (FS-08): every agent the person owned is suspended until reassigned."""
        self.workforce.discard(owner)
        hit = [a.name for a in self.agents.values() if a.owner == owner and a.state == "active"]
        for n in hit:
            self.suspend(n)
        return hit

    def reassign(self, name, new_owner):
        if new_owner not in self.workforce:
            raise AgentError("owner must be an active workforce identity")
        self.agents[name].owner = new_owner

    # -- credentials -------------------------------------------------------------------------------------------
    def _check(self, name: str, attested: set) -> Agent:
        a = self.agents.get(name)
        if a is None or a.state != "active":
            raise AgentError("agent is not registered and active")
        if f"container:image_digest:{a.image_digest}" not in attested:
            raise AgentError("workload attestation does not match the registered image")
        return a

    def x509_svid(self, name: str, attested: set, csr):
        a = self._check(name, attested)
        return self.server.sign_x509_svid(self.node_id, a.entry_id, csr)

    def jwt_svid(self, name: str, attested: set, audience: list) -> str:
        a = self._check(name, attested)
        return self.server.sign_jwt_svid(self.node_id, a.entry_id, audience)

    def inventory(self) -> list:
        return [{"agent": a.spiffe_id, "owner": a.owner, "state": a.state, "capabilities": sorted(a.capabilities),
                 "owner_active": a.owner in self.workforce} for a in self.agents.values()]
