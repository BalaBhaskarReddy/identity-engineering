"""Lab 14 - Cedar authorization for the AZ-02 customer API through cedarpy (Python bindings to the Rust Cedar engine).

Teaching harness: builds Cedar entities from the decision table shared with Lab 13, validates policies against the
schema, and returns decisions with the @id annotations of the policies that determined them.
"""
import json
from pathlib import Path

import cedarpy

LAB = Path(__file__).resolve().parents[1]
POLICIES = (LAB / "policy" / "customer_api.cedar").read_text()
SCHEMA = (LAB / "policy" / "customer_api.cedarschema").read_text()
TABLE = json.loads((LAB.parent / "lab-13-opa-rego" / "tests" / "decision_table.json").read_text())


def uid(etype: str, eid: str) -> dict:
    return {"__entity": {"type": etype, "id": eid}}


def entities(table: dict = TABLE) -> list:
    ents = []
    for pid, p in table["principals"].items():
        attrs = {"roles": p["roles"], "branch": p["branch"]} if p["type"] == "Employee" else {}
        ents.append({"uid": {"type": p["type"], "id": pid}, "attrs": attrs, "parents": []})
    for aid, a in table["accounts"].items():
        ents.append({"uid": {"type": "Account", "id": aid}, "parents": [], "attrs": {
            "owner": uid("Customer", a["owner"]), "delegates": [uid("Customer", d) for d in a["delegates"]],
            "frozen": a["frozen"], "branch": a["branch"], "transfer_limit": a["transfer_limit"]}})
    return ents


def validate(policies: str = POLICIES) -> cedarpy.ValidationResult:
    return cedarpy.validate_policies(policies, SCHEMA)


def decide(principal: str, action: str, account: str, context: dict, policies: str = POLICIES, schema: str | None = SCHEMA,
           table: dict = TABLE) -> dict:
    ptype = table["principals"][principal]["type"]
    r = cedarpy.is_authorized({"principal": {"type": ptype, "id": principal}, "action": {"type": "Action", "id": action},
                               "resource": {"type": "Account", "id": account}, "context": context},
                              policies, entities(table), schema=schema)
    ids = r.diagnostics.id_annotations_by_reason
    return {"allow": r.allowed, "policies": sorted(ids.get(p, p) for p in r.diagnostics.reasons),
            "errors": [str(e) for e in r.diagnostics.errors]}
