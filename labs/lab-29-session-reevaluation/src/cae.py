"""Lab 29 - continuous access evaluation at a resource server (teaching code, Python 3.13).

Sessions are admitted with Lab 28's device-aware policy (real OPA) and then re-evaluated whenever something changes:
a CAEP-shaped event arrives (session-revoked, credential-change, device-compliance-change, risk-level-change,
assurance-level-change) or the request comes from a new IP address. Outcomes per request:
  200 allow / limited;  401 invalid_token (session ended);
  401 insufficient_user_authentication with acr_values (RFC 9470 step-up challenge).
Events older than the newest already applied for the same subject and type are ignored, so a delayed "compliant"
cannot undo a newer "not-compliant". Events here are dictionaries; Lab 39 carries them as signed SETs.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab-28-device-aware-access" / "src"))
from posture import Uem, decide  # noqa: E402

CAEP = "https://schemas.openid.net/secevent/caep/event-type/"


class ResourceServer:
    def __init__(self, uem: Uem, risk: dict, tier: str = "sensitive"):
        self.uem, self.risk, self.tier = uem, risk, tier
        self.sessions: dict[str, dict] = {}
        self.not_before: dict[str, float] = {}       # subject -> reject sessions authenticated before this time
        self.applied: dict[tuple, float] = {}        # (subject, event type) -> newest event_timestamp applied
        self.log: list[dict] = []

    def _evaluate(self, s: dict, now: float) -> dict:
        user = {"aal": s["aal"], "risk": self.risk.get(s["sub"], "low")}
        return decide(self.uem, s["device"], user, self.tier, now)

    def open_session(self, sid: str, sub: str, device: str, aal: int, ip: str, now: float) -> dict:
        s = {"sub": sub, "device": device, "aal": aal, "ip": ip, "auth_time": now, "state": "active"}
        d = self._evaluate(s, now)
        if d["effect"] in ("allow", "limited"):
            s["effect"] = d["effect"]
            self.sessions[sid] = s
        self.log.append({"t": now, "sid": sid, "what": "open", "effect": d["effect"], "reasons": d["reasons"]})
        return d

    def request(self, sid: str, ip: str, now: float) -> tuple[int, dict]:
        s = self.sessions.get(sid)
        if s is None or s["state"] != "active":
            return 401, {"WWW-Authenticate": 'Bearer error="invalid_token", error_description="session ended"'}
        if s["auth_time"] < self.not_before.get(s["sub"], 0):
            s["state"] = "ended"
            return 401, {"WWW-Authenticate": 'Bearer error="invalid_token", error_description="credentials changed"'}
        if ip != s["ip"]:                             # location change: re-evaluate now, as a resource-side trigger
            s["ip"] = ip
            return self._reevaluate(sid, s, now, "ip address changed")
        return 200, {"effect": s["effect"]}

    def _reevaluate(self, sid: str, s: dict, now: float, why: str) -> tuple[int, dict]:
        d = self._evaluate(s, now)
        self.log.append({"t": now, "sid": sid, "what": f"re-evaluate: {why}", "effect": d["effect"], "reasons": d["reasons"]})
        if d["effect"] == "deny":
            s["state"] = "ended"
            return 401, {"WWW-Authenticate": 'Bearer error="invalid_token", error_description="access re-evaluated: denied"',
                         "reasons": d["reasons"]}
        if d["effect"] == "step_up":
            s["state"] = "step_up"
            return 401, {"WWW-Authenticate": f'Bearer error="insufficient_user_authentication", acr_values="{d["acr_values"]}"',
                         "reasons": d["reasons"]}
        s["effect"] = d["effect"]
        return 200, {"effect": d["effect"]}

    def complete_step_up(self, sid: str, new_aal: int, now: float) -> tuple[int, dict]:
        s = self.sessions[sid]
        s.update(aal=new_aal, auth_time=now, state="active")
        return self._reevaluate(sid, s, now, "step-up completed")

    def receive(self, event_type: str, sub: str, claims: dict, now: float) -> list[tuple[str, int]]:
        """Apply one CAEP-shaped event; returns (sid, status) for every session of the subject that was re-evaluated."""
        ts = claims.get("event_timestamp", now)
        key = (sub, event_type)
        if ts < self.applied.get(key, float("-inf")):
            self.log.append({"t": now, "what": f"ignored stale {event_type}", "sub": sub})
            return []
        self.applied[key] = ts
        name = event_type.removeprefix(CAEP)
        if name == "session-revoked":
            out = []
            for sid, s in self.sessions.items():
                if s["sub"] == sub and s["state"] != "ended":
                    s["state"] = "ended"
                    out.append((sid, 401))
            return out
        if name == "credential-change" and claims.get("change_type") in ("revoke", "delete", "update"):
            self.not_before[sub] = ts
        elif name == "device-compliance-change":
            for s in self.sessions.values():
                if s["sub"] == sub:
                    self.uem.records[s["device"]]["compliant"] = claims["current_status"] == "compliant"
                    self.uem.records[s["device"]]["posture_as_of"] = ts
        elif name == "risk-level-change" and claims.get("principal") == "USER":
            self.risk[sub] = claims["current_level"].lower()
        elif name == "assurance-level-change" and claims.get("namespace") == "NIST-AAL":
            for s in self.sessions.values():
                if s["sub"] == sub:
                    s["aal"] = int(claims["current_level"].removeprefix("nist_aal").removeprefix("aal") or 0)
        out = []
        for sid, s in self.sessions.items():
            if s["sub"] == sub and s["state"] == "active":
                if s["auth_time"] < self.not_before.get(sub, 0):
                    s["state"] = "ended"
                    out.append((sid, 401))
                else:
                    out.append((sid, self._reevaluate(sid, s, now, name)[0]))
        return out
