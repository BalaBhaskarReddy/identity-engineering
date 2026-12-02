"""Lab 28 - device posture as an authorization input (teaching code, Python 3.13).

Device management (C-31) reports posture per device; a hardware-attested device identity (Chapter 31A, Lab 36) sets
`attested`. The PEP builds the policy input from these records - never from claims the client sends about itself -
and asks the real OPA binary for data.e1.device.decision. Any error or undefined result is a deny.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
POLICY = LAB / "policy" / "device.rego"
DENY = {"effect": "deny", "reasons": ["no decision from the policy engine"], "acr_values": None}


def opa_binary() -> str:
    for cand in (os.environ.get("OPA"), str(Path.home() / ".cache/identity-engineering/bin/opa"), shutil.which("opa")):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("OPA not found: run labs/_engines/fetch.sh or set OPA=/path/to/opa")


class Uem:
    """Illustrative device-management inventory: posture reports and attestation results per device id."""

    def __init__(self, records: dict):
        self.records = records

    def posture(self, device_id: str | None) -> dict:
        r = self.records.get(device_id or "")
        if r is None:                                 # unknown device: everything false, posture time zero
            return {"managed": False, "compliant": False, "disk_encrypted": False, "edr_healthy": False,
                    "os_patch_age_days": 10_000, "attested": False, "posture_as_of": 0}
        return dict(r)


def decide(uem: Uem, device_id: str | None, user: dict, tier: str, now: float, client_claims: dict | None = None) -> dict:
    """client_claims (what the client says about its own posture) is accepted for logging only and never trusted."""
    inp = {"now": now, "device": uem.posture(device_id), "user": user, "resource": {"tier": tier}}
    try:
        out = subprocess.run([opa_binary(), "eval", "--format", "json", "--stdin-input", "-d", str(POLICY),
                              "data.e1.device.decision"], input=json.dumps(inp), capture_output=True, text=True, timeout=20)
        res = json.loads(out.stdout).get("result")
        d = res[0]["expressions"][0]["value"] if res else None
    except Exception:
        d = None
    if not isinstance(d, dict) or d.get("effect") not in ("allow", "limited", "step_up", "deny"):
        return dict(DENY)
    d["reasons"] = sorted(d["reasons"])
    return d
