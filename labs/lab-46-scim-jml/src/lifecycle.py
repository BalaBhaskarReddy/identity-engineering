"""Lab 46, Chapter 41 extension - identity lifecycle engine over the SCIM service provider (teaching code, Python 3.13).

Adds what Chapter 19's HrSync leaves out:
  * states pre-hire -> active -> suspended (leave) -> terminated -> purged, driven by HR records and an explicit clock;
  * birthright access computed from (department, job) policy, applied as SCIM group memberships;
  * mover access deltas: new birthright added at once, old birthright removed at once, *requested* access tied to the
    old role kept only for a grace period unless re-approved (no silent accumulation);
  * access requests with approval (approver is the manager or the entitlement owner, never the requester) and
    separation-of-duty rules, each grant with an expiry;
  * leave of absence suspends without removing access; termination removes all access and schedules purge after a
    retention period; rehire before purge reactivates the same account with birthright only;
  * access certification: keep/revoke decisions, undecided items revoked (fail closed);
  * reconciliation: accounts without an HR record (orphans) and memberships nobody granted (drift).
Identifiers, policies and periods are illustrative.
"""
from dataclasses import dataclass, field

from scim_lab import ENTERPRISE, GROUP, PATCH, USER

DAY = 86400


@dataclass
class Grant:
    source: str                      # "birthright" or "request"
    approver: str | None = None
    expires: float | None = None
    role_context: str | None = None  # department/job the request was justified by


@dataclass
class Identity:
    emp: str
    scim_id: str
    state: str
    dept: str
    job: str
    manager: str | None
    grants: dict = field(default_factory=dict)
    purge_after: float | None = None
    history: list = field(default_factory=list)


class LifecycleError(Exception):
    pass


class Lifecycle:
    def __init__(self, sp, token, birthright: dict, owners: dict, sod: list, grace_days=14, retention_days=90):
        self.sp, self.token, self.birthright, self.owners, self.sod = sp, token, birthright, owners, sod
        self.grace, self.retention = grace_days * DAY, retention_days * DAY
        self.ids: dict[str, Identity] = {}

    # ---- SCIM helpers
    def _group(self, name):
        _, body = self.sp.handle("GET", "/Groups", self.token, query={"filter": f'displayName eq "{name}"'})
        if body["totalResults"]:
            return body["Resources"][0]
        return self.sp.handle("POST", "/Groups", self.token, {"schemas": [GROUP], "displayName": name})[1]

    def _member(self, ident, group, add):
        g = self._group(group)
        op = {"op": "add", "path": "members", "value": [{"value": ident.scim_id}]} if add else \
             {"op": "remove", "path": f'members[value eq "{ident.scim_id}"]'}
        self.sp.handle("PATCH", f"/Groups/{g['id']}", self.token, {"schemas": [PATCH], "Operations": [op]})

    def _active(self, ident, value):
        self.sp.handle("PATCH", f"/Users/{ident.scim_id}", self.token,
                       {"schemas": [PATCH], "Operations": [{"op": "replace", "path": "active", "value": value}]})

    def _grant(self, ident, ent, grant, now, why):
        if ent not in ident.grants:
            self._member(ident, ent, True)
        ident.grants[ent] = grant
        ident.history.append((now, "grant", ent, why))

    def _revoke(self, ident, ent, now, why):
        if ent in ident.grants:
            del ident.grants[ent]
            self._member(ident, ent, False)
            ident.history.append((now, "revoke", ent, why))

    def _birthright(self, dept, job):
        return set(self.birthright.get("*", [])) | set(self.birthright.get(dept, [])) | set(self.birthright.get(f"{dept}/{job}", []))

    # ---- HR-driven transitions
    def run(self, hr: list, now: float) -> list:
        events = []
        for r in hr:
            ident = self.ids.get(r["emp"])
            st = r["status"]
            if ident is None:
                if st in ("terminated",):
                    continue
                _, u = self.sp.handle("POST", "/Users", self.token, {
                    "schemas": [USER, ENTERPRISE], "userName": r["email"], "externalId": r["emp"], "active": False,
                    ENTERPRISE: {"employeeNumber": r["emp"], "department": r["dept"]}})
                ident = self.ids[r["emp"]] = Identity(r["emp"], u["id"], "pre-hire", r["dept"], r["job"], r.get("manager"))
                events.append(("joiner-created", r["emp"]))
            if ident.state == "purged":
                continue
            if st == "active" and now >= r["start"]:
                if ident.state in ("pre-hire", "suspended", "terminated"):
                    rehire = ident.state == "terminated"
                    ident.purge_after = None
                    ident.state = "active"
                    self._active(ident, True)
                    events.append(("rehire" if rehire else ("return" if ident.grants else "start"), r["emp"]))
                if (ident.dept, ident.job) != (r["dept"], r["job"]):
                    events += self._move(ident, r, now)
                for ent in self._birthright(ident.dept, ident.job):
                    if ent not in ident.grants:
                        self._grant(ident, ent, Grant("birthright"), now, "birthright")
            elif st == "leave" and ident.state == "active":
                ident.state = "suspended"
                self._active(ident, False)                     # sessions end via the SCIM provider's hook; access kept
                events.append(("suspended", r["emp"]))
            elif st == "terminated" and ident.state != "terminated":
                ident.state = "terminated"
                self._active(ident, False)
                for ent in list(ident.grants):
                    self._revoke(ident, ent, now, "leaver")
                ident.purge_after = now + self.retention
                events.append(("leaver", r["emp"]))
        return events

    def _move(self, ident, r, now):
        old = self._birthright(ident.dept, ident.job)
        ident.dept, ident.job, ident.manager = r["dept"], r["job"], r.get("manager")
        new = self._birthright(ident.dept, ident.job)
        for ent in old - new:
            self._revoke(ident, ent, now, "mover: birthright of previous role")
        for ent, g in list(ident.grants.items()):
            if g.source == "request":
                g.expires = min(g.expires or float("inf"), now + self.grace)   # re-approve within the grace period
                ident.history.append((now, "grace", ent, "mover: re-approval required"))
        self.sp.handle("PATCH", f"/Users/{ident.scim_id}", self.token, {"schemas": [PATCH], "Operations": [
            {"op": "replace", "path": f"{ENTERPRISE}:department", "value": ident.dept}]})
        return [("mover", ident.emp)]

    # ---- requests, approvals, separation of duties
    def request(self, emp: str, ent: str, approver: str, now: float, days: int = 90) -> str:
        ident = self.ids[emp]
        if ident.state != "active":
            raise LifecycleError("identity is not active")
        if approver == emp:
            raise LifecycleError("requester cannot approve their own access")
        if approver not in (ident.manager, self.owners.get(ent)):
            raise LifecycleError("approver is neither the manager nor the entitlement owner")
        held = set(ident.grants) | {ent}
        for a, b in self.sod:
            if {a, b} <= held:
                raise LifecycleError(f"separation of duties: {a} and {b} cannot be held together")
        self._grant(ident, ent, Grant("request", approver, now + days * DAY, f"{ident.dept}/{ident.job}"), now,
                    f"approved by {approver}")
        return "granted"

    def expire(self, now: float) -> list:
        out = []
        for ident in self.ids.values():
            for ent, g in list(ident.grants.items()):
                if g.expires is not None and g.expires <= now:
                    self._revoke(ident, ent, now, "expired")
                    out.append((ident.emp, ent))
            if ident.state == "terminated" and ident.purge_after and now >= ident.purge_after:
                self.sp.handle("DELETE", f"/Users/{ident.scim_id}", self.token)
                ident.state = "purged"
                out.append((ident.emp, "purged"))
        return out

    # ---- certification and reconciliation
    def certify(self, decisions: dict, reviewer: str, now: float) -> dict:
        """decisions: {(emp, ent): "keep" | "revoke"}; requested grants without a decision are revoked."""
        result = {"kept": [], "revoked": []}
        for ident in self.ids.values():
            for ent, g in list(ident.grants.items()):
                if g.source != "request":
                    continue
                if reviewer == ident.emp:
                    raise LifecycleError("reviewers cannot certify their own access")
                d = decisions.get((ident.emp, ent))
                if d == "keep":
                    g.approver, g.expires = reviewer, now + 180 * DAY
                    ident.history.append((now, "certified", ent, reviewer))
                    result["kept"].append((ident.emp, ent))
                else:
                    self._revoke(ident, ent, now, "certification: " + (d or "no decision"))
                    result["revoked"].append((ident.emp, ent))
        return result

    def reconcile(self, hr: list) -> dict:
        known = {r["emp"] for r in hr}
        _, users = self.sp.handle("GET", "/Users", self.token, query={"count": "1000"})
        orphans = sorted(u["userName"] for u in users["Resources"] if u.get("externalId") not in known)
        drift = []
        _, groups = self.sp.handle("GET", "/Groups", self.token, query={"count": "1000"})
        by_scim = {i.scim_id: i for i in self.ids.values()}
        for g in groups["Resources"]:
            for m in g.get("members", []):
                i = by_scim.get(m["value"])
                if i is None or g["displayName"] not in i.grants:
                    drift.append((g["displayName"], m["value"]))
        return {"orphans": orphans, "drift": sorted(drift)}
