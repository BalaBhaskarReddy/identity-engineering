"""Lab 34 - delegated agent authorization: token exchange with actor claims, consent, capability checks, parameter
binding and human approval at the tool gateway (Chapter 52; extends flagship FS-10 of Chapter 28).

TEACHING CODE (Python 3.13, PyJWT 2.15). Reuses Lab 50's authorization server (RFC 8693 delegation with `act` and
`may_act`, RFC 9396 authorization_details) and Lab 33's agent registry and SPIRE model (imported, not copied). The
tool gateway stands for the MCP gateway C-34 deciding AZ-09. Identifiers are illustrative; keys are generated per run.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import jwt

LABS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LABS / "lab-50-token-exchange" / "src"))
sys.path.insert(0, str(LABS / "lab-33-agent-identity" / "src"))
from agent_registry import AgentRegistry  # noqa: E402  (Lab 33)
from exchange_lab import AS, AT_TYPE, TE, OAuthError  # noqa: E402  (Lab 50)

MAX_CHAIN = 2          # user -> agent -> at most one sub-agent


class Denied(Exception):
    pass


def params_hash(params: dict) -> str:
    return hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()


class ConsentStore:
    """The human's grant to an agent: what it may do, until when. Checked on every exchange."""

    def __init__(self):
        self.grants = {}

    def grant(self, user, agent_id, scopes: set, until: float):
        self.grants[(user, agent_id)] = {"scopes": set(scopes), "until": until}

    def withdraw(self, user, agent_id):
        self.grants.pop((user, agent_id), None)

    def check(self, user, agent_id, scope: set, now) -> None:
        g = self.grants.get((user, agent_id))
        if g is None or g["until"] <= now:
            raise Denied("no active consent from the user for this agent")
        if not scope <= g["scopes"]:
            raise Denied("requested scope exceeds the user's consent")


class AgentTokenService:
    """C-17 for agents: actor tokens only from valid JWT-SVIDs of active agents; exchanges only with live consent."""

    def __init__(self, as_: AS, registry: AgentRegistry, consents: ConsentStore):
        self.AS, self.registry, self.consents = as_, registry, consents

    def actor_token(self, jwt_svid: str, now) -> str:
        c = jwt.decode(jwt_svid, self.registry.server.jwt_key.public_key(), algorithms=["ES256"],
                       audience=self.AS.issuer, options={"verify_iat": False, "verify_exp": False})
        if c["exp"] <= now:
            raise Denied("JWT-SVID expired")
        agent = next((a for a in self.registry.agents.values() if a.spiffe_id == c["sub"]), None)
        if agent is None or agent.state != "active":
            raise Denied("actor is not a registered, active agent")
        return self.AS.issue(c["sub"], "agent-runtime", self.AS.issuer, set(), now)

    def exchange(self, user_token, actor_token, audience, scope: set, now) -> str:
        user = jwt.decode(user_token, options={"verify_signature": False})["sub"]
        agent = jwt.decode(actor_token, options={"verify_signature": False})["sub"]
        self.consents.check(user, agent, scope, now)
        out = self.AS.token_exchange("agent-runtime", {"grant_type": TE, "subject_token": user_token,
                                                       "subject_token_type": AT_TYPE, "actor_token": actor_token,
                                                       "actor_token_type": AT_TYPE, "audience": audience,
                                                       "scope": " ".join(sorted(scope))}, now)
        return out["access_token"]


class ToolGateway:
    """PEP for agent tool calls (AZ-09): who acts, for whom, which tool, which parameters, at what risk."""

    def __init__(self, as_: AS, registry: AgentRegistry, tools: dict, humans: set):
        self.AS, self.registry, self.tools, self.humans = as_, registry, tools, humans
        self.log, self.approvals = [], {}

    def approve(self, user, tool, params, now):
        """A human approval, made in a channel the agent cannot drive (the app, with a passkey), bound to parameters."""
        self.approvals[(user, tool, params_hash(params))] = now

    def call(self, tool: str, params: dict, token: str, now) -> dict:
        spec = self.tools.get(tool)
        if spec is None:
            raise Denied("unknown tool")
        try:
            c = self.AS.verify_own(token, spec["audience"], now)
        except OAuthError as exc:
            raise Denied(f"token refused: {exc}") from exc
        chain, a = [], c.get("act")
        while a:
            chain.append(a["sub"])
            a = a.get("act")
        decision = self._decide(tool, spec, params, c, chain, now)
        self.log.append({"sub": c["sub"], "act": chain, "tool": tool, "params": params_hash(params), "decision": decision})
        if decision != "permit":
            raise Denied(decision)
        return {"status": "done", "tool": tool}

    def _decide(self, tool, spec, params, c, chain, now) -> str:
        if c["sub"] not in self.humans:
            return "subject is not a human principal: an agent may not act on its own authority (service-account pattern)"
        if not chain:
            return "no actor: agent tool calls must carry act"
        if len(chain) > MAX_CHAIN:
            return "delegation chain too long"
        agents = {a.spiffe_id: a for a in self.registry.agents.values()}
        for actor in chain:
            if actor not in agents or agents[actor].state != "active":
                return f"actor {actor} is not a registered, active agent"
        if tool not in agents[chain[0]].capabilities:
            return "tool outside the agent's registered capabilities"
        if spec["scope"] not in c["scope"].split():
            return f"missing scope {spec['scope']}"
        if spec.get("bound_to_rar"):
            if [params] != [d.get("params") for d in c.get("authorization_details", [])][:1]:
                return "parameters differ from what the user authorized (authorization_details)"
        if spec.get("high_risk"):
            t = self.approvals.get((c["sub"], tool, params_hash(params)))
            if t is None or now - t > 300:
                return "human approval required for these exact parameters"
        return "permit"
