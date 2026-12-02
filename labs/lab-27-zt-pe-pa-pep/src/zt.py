"""Lab 27 - NIST SP 800-207 logical components for Enterprise One workforce access (teaching code, Python 3.13).

PolicyEngine (PE)        decides grant/deny/revoke with a trust algorithm in Rego, evaluated by the real OPA binary.
PolicyAdministrator (PA) turns a PE decision into a per-session credential and configures the PEP; on a signal it asks
                         the PE again and tears down sessions the PE no longer allows.
PolicyEnforcementPoint   admits a request only with a live session credential bound to subject, device and resource.
DataSources              the PE's inputs: ID management, device management (CDM), threat intelligence, activity logs.
Names, keys and thresholds are illustrative; the session credential is an EdDSA JWT whose key lives only in memory.
"""
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

LAB = Path(__file__).resolve().parents[1]
POLICY = LAB / "policy" / "zt.rego"


def opa_binary() -> str:
    for cand in (os.environ.get("OPA"), str(Path.home() / ".cache/identity-engineering/bin/opa"), shutil.which("opa")):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("OPA not found: run labs/_engines/fetch.sh or set OPA=/path/to/opa")


class DataSources:
    """The policy engine's information sources (SP 800-207 Figure 2), as in-memory systems of record."""

    def __init__(self, identities: dict, devices: dict, resources: dict, bad_ips: set):
        self.identities, self.devices, self.resources, self.bad_ips = identities, devices, resources, bad_ips
        self.activity: list[dict] = []          # network and system activity log (also the PE's decision log)

    def recent_denials(self, sub: str, now: float, window: float = 900) -> int:
        return sum(1 for e in self.activity if e["sub"] == sub and not e["allow"] and now - e["t"] <= window)


class PolicyEngine:
    def __init__(self, sources: DataSources):
        self.sources = sources

    def build_input(self, sub: str, device_id: str, resource_id: str, src_ip: str, now: float) -> dict:
        s = self.sources
        return {"now": now, "subject": {"id": sub, **s.identities.get(sub, {"hr_status": "unknown", "groups": [], "aal": 0})},
                "device": {"id": device_id, **s.devices.get(device_id, {"managed": False, "compliant": False, "posture_as_of": 0})},
                "resource": {"id": resource_id, **s.resources.get(resource_id, {"sensitivity": "unknown", "required_group": None})},
                "env": {"ip_reputation": "malicious" if src_ip in s.bad_ips else "clean",
                        "recent_denials": s.recent_denials(sub, now), "impossible_travel": False}}

    def decide(self, sub: str, device_id: str, resource_id: str, src_ip: str, now: float) -> dict:
        inp = self.build_input(sub, device_id, resource_id, src_ip, now)
        try:
            out = subprocess.run([opa_binary(), "eval", "--format", "json", "--stdin-input", "-d", str(POLICY),
                                  "data.e1.zt.decision"], input=json.dumps(inp), capture_output=True, text=True, timeout=20)
            d = json.loads(out.stdout)["result"][0]["expressions"][0]["value"]
        except Exception as e:                       # engine missing, crashed or returned nothing: deny
            d = {"allow": False, "reasons": [f"policy engine error: {type(e).__name__}"], "obligations": [], "session_ttl": 0}
        d["reasons"], d["obligations"] = sorted(d["reasons"]), sorted(d["obligations"])
        self.sources.activity.append({"t": now, "sub": sub, "device": device_id, "resource": resource_id,
                                      "allow": d["allow"], "reasons": d["reasons"]})
        return d


class PolicyEnforcementPoint:
    """Gateway PEP in front of one resource enclave: holds the PA's verification key and its revocations."""

    def __init__(self, name: str):
        self.name, self.pa_key, self.revoked = name, None, set()

    def configure(self, pa_public_key):              # PA -> PEP control channel
        self.pa_key = pa_public_key

    def tear_down(self, sid: str):
        self.revoked.add(sid)

    def admit(self, credential: str, sub: str, device_id: str, resource_id: str, now: float) -> tuple[bool, str]:
        try:
            # Time claims are checked against the lab's explicit clock below, not the wall clock.
            c = jwt.decode(credential, self.pa_key, algorithms=["EdDSA"], audience=self.name,
                           options={"require": ["exp", "sid", "sub"], "verify_exp": False, "verify_iat": False})
        except jwt.InvalidTokenError as e:
            return False, f"invalid session credential: {type(e).__name__}"
        if c["exp"] <= now:
            return False, "session credential expired: return to the PA for a new decision"
        if c["sid"] in self.revoked:
            return False, "session revoked by the policy administrator"
        if (c["sub"], c["dev"], c["res"]) != (sub, device_id, resource_id):
            return False, "credential is bound to another subject, device or resource"
        return True, f"admitted session {c['sid']}"


class PolicyAdministrator:
    def __init__(self, pe: PolicyEngine, peps: dict[str, PolicyEnforcementPoint]):
        self.pe, self.peps = pe, peps
        self._key = Ed25519PrivateKey.generate()      # never leaves memory
        self.sessions: dict[str, dict] = {}
        for p in peps.values():
            p.configure(self._key.public_key())

    def request_access(self, sub: str, device_id: str, resource_id: str, src_ip: str, pep: str, now: float) -> dict:
        d = self.pe.decide(sub, device_id, resource_id, src_ip, now)
        if not d["allow"]:
            return {"granted": False, "reasons": d["reasons"], "obligations": d["obligations"]}
        sid = str(uuid.uuid4())
        cred = jwt.encode({"sub": sub, "dev": device_id, "res": resource_id, "sid": sid, "aud": pep,
                           "iat": int(now), "exp": int(now + d["session_ttl"])}, self._key, algorithm="EdDSA")
        self.sessions[sid] = {"sub": sub, "device": device_id, "resource": resource_id, "src_ip": src_ip, "pep": pep}
        return {"granted": True, "credential": cred, "sid": sid, "ttl": d["session_ttl"]}

    def reevaluate(self, sub: str, now: float) -> list[tuple[str, list]]:
        """A signal about `sub` arrived (Chapter 40): ask the PE again for each live session; revoke the denied ones."""
        torn = []
        for sid, s in list(self.sessions.items()):
            if s["sub"] != sub:
                continue
            d = self.pe.decide(sub, s["device"], s["resource"], s["src_ip"], now)
            if not d["allow"]:
                self.peps[s["pep"]].tear_down(sid)
                del self.sessions[sid]
                torn.append((sid, d["reasons"]))
        return torn
