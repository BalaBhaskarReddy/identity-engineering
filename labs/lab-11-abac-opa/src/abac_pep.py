"""Lab 11 - ABAC enforcement point with a policy information point, evaluated by OPA (teaching code, Python 3.13).

The PEP builds the OPA input from systems of record (the PIP), not from the caller's request body, rejects stale
attributes, and asks a real OPA 1.x binary (`opa eval`) for data.e1.abac.decision. Production PEPs call a long-running
OPA or the decision service of Lab 15 over HTTP instead of starting a process per decision.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
POLICY = LAB / "policy" / "abac.rego"


def opa_binary() -> str:
    for cand in (os.environ.get("OPA"), str(Path.home() / ".cache/identity-engineering/bin/opa"), shutil.which("opa")):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("OPA not found: run labs/_engines/fetch.sh or set OPA=/path/to/opa")


class AttributeError_(Exception):
    """Attributes missing or too old to decide on."""


class Pip:
    """Policy information point over illustrative systems of record, each attribute with an as-of time."""

    def __init__(self, hr: dict, devices: dict, catalogue: dict, payments: dict, max_age_s: dict):
        self.hr, self.devices, self.catalogue, self.payments, self.max_age_s = hr, devices, catalogue, payments, max_age_s

    def _fresh(self, source: str, record: dict, now: float) -> dict:
        if record is None:
            raise AttributeError_(f"no {source} record")
        if now - record["as_of"] > self.max_age_s[source]:
            raise AttributeError_(f"{source} attributes are stale")
        return {k: v for k, v in record.items() if k != "as_of"}

    def subject(self, sub: str, token_claims: dict, now: float) -> dict:
        hr = self._fresh("hr", self.hr.get(sub), now)
        # Authentication context comes from the validated token; job attributes come from HR.
        return {"id": sub, "roles": token_claims.get("roles", []), "acr": token_claims.get("acr"), **hr}

    def resource(self, rtype: str, rid: str, now: float) -> dict:
        source = {"dataset": ("catalogue", self.catalogue), "payment": ("payments", self.payments)}[rtype]
        return {"type": rtype, "id": rid, **self._fresh(source[0], source[1].get(rid), now)}

    def device(self, device_id: str, now: float) -> dict:
        return self._fresh("devices", self.devices.get(device_id), now)


def decide(pip: Pip, sub: str, token_claims: dict, action: str, rtype: str, rid: str, request_ctx: dict, now: float) -> dict:
    """Build the input from the PIP and ask OPA. Any attribute problem or engine error is a deny (fail closed).

    request_ctx stands for what the PEP itself observed about the connection (device identifier from the mTLS or
    device certificate, network zone from the ingress) plus the declared purpose; device posture is still looked
    up in device management. Resource attributes are never taken from it.
    """
    try:
        opa_input = {
            "subject": pip.subject(sub, token_claims, now),
            "action": {"name": action},
            "resource": pip.resource(rtype, rid, now),  # never from request_ctx: the caller does not choose the amount
            "context": {"device": pip.device(request_ctx.get("device_id", ""), now),
                        "purpose": request_ctx.get("purpose"), "network_zone": request_ctx.get("network_zone")},
        }
    except (AttributeError_, KeyError) as e:
        return {"allow": False, "reasons": [f"attributes: {e}"], "obligations": []}
    try:
        out = subprocess.run([opa_binary(), "eval", "--format", "json", "--stdin-input", "-d", str(POLICY),
                              "data.e1.abac.decision"], input=json.dumps(opa_input), capture_output=True,
                             text=True, timeout=10, check=True)
        d = json.loads(out.stdout)["result"][0]["expressions"][0]["value"]
    except (subprocess.SubprocessError, KeyError, IndexError, json.JSONDecodeError, FileNotFoundError) as e:
        return {"allow": False, "reasons": [f"engine error: {type(e).__name__}"], "obligations": []}
    return {"allow": d["allow"] is True, "reasons": sorted(d["reasons"]), "obligations": sorted(d["obligations"])}
