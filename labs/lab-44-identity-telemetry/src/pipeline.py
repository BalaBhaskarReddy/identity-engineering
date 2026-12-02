"""Lab 44 — identity telemetry pipeline (Chapter 55).

Raw identity logs -> OCSF-shaped events (class UIDs per OCSF 1.7.0) -> OpenTelemetry log records (real SDK,
in-memory exporter standing in for OTLP -> search cluster) -> tamper-evident store (hash chain + signed seals)
-> retention plan and audit evidence pack.

Teaching code: the normaliser covers only the fields the book's detections use; it is not a complete OCSF
mapping. Inputs are the SYNTHETIC fixtures in ../fixtures (see generate.py).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from opentelemetry._logs import LogRecord
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import InMemoryLogRecordExporter, SimpleLogRecordProcessor
from opentelemetry.sdk.resources import Resource

# OCSF class UIDs (OCSF 1.7.0) and the activity IDs used here
AUTHENTICATION, ACCOUNT_CHANGE, API_ACTIVITY, DETECTION_FINDING = 3002, 3001, 6003, 2004
LOGON, SERVICE_TICKET, OTHER = 1, 4, 99
MFA_FACTOR_ENABLE = 10
SAML, OAUTH2, KERBEROS = 5, 6, 2               # auth_protocol_id values
SUCCESS, FAILURE = 1, 2

SOURCES = {  # source file -> (Enterprise One component, product label)
    "adfs": ("PARTNER-IDP", "Halden AD FS (partner IdP, synthetic)"),
    "mfa": ("PARTNER-IDP", "Halden push MFA adapter (synthetic)"),
    "dc": ("PARTNER-DC", "Halden domain controllers (synthetic)"),
    "broker": ("C-06", "Federation broker (Keycloak-style events, synthetic)"),
    "mcp": ("C-34", "MCP gateway decision log (synthetic)"),
    "cloudtrail": ("C-10", "AWS CloudTrail (synthetic)"),
}


def _ev(cls, activity, t, src, user=None, status=SUCCESS, **extra):
    comp, product = SOURCES[src]
    e = {"class_uid": cls, "activity_id": activity, "time": int(t * 1000), "status_id": status,
         "metadata": {"product": {"name": product}, "version": "1.7.0", "labels": ["synthetic"]},
         "x_enterprise_one": {"component": comp, "source": src}}
    if user:
        e["user"] = {"name": user}
    e.update(extra)
    return e


def _sam_to_upn(user_id: str) -> str:
    return user_id.split("\\", 1)[1] + "@halden.example" if "\\" in user_id else user_id.lower()


def normalise(src: str, raw: dict) -> dict:
    """Map one raw record to an OCSF-shaped event. Unknown shapes raise, so silent data loss is impossible."""
    if src == "adfs":
        upn = _sam_to_upn(raw["UserId"])
        common = dict(src_endpoint={"ip": raw["IpAddress"]}, service={"name": raw["RelyingParty"]}, auth_protocol_id=SAML)
        if raw["EventID"] == 1203:
            return _ev(AUTHENTICATION, LOGON, raw["TimeCreated"], src, upn, FAILURE, status_detail=raw.get("ErrorCode"), **common)
        if raw["EventID"] == 1202:
            return _ev(AUTHENTICATION, LOGON, raw["TimeCreated"], src, upn, SUCCESS, status_detail="fresh_credential", **common)
        if raw["EventID"] == 1200:
            return _ev(AUTHENTICATION, OTHER, raw["TimeCreated"], src, upn, SUCCESS, activity_name="Token Issued", **common)
    if src == "mfa":
        if raw["event"] == "factor_registered":
            return _ev(ACCOUNT_CHANGE, MFA_FACTOR_ENABLE, raw["ts"], src, raw["user"], src_endpoint={"ip": raw["ip"]},
                       unmapped={"device": raw.get("device")})
        status = {"push_sent": SUCCESS, "push_approved": SUCCESS, "push_denied": FAILURE}[raw["event"]]
        return _ev(AUTHENTICATION, OTHER, raw["ts"], src, raw["user"], status, is_mfa=True, activity_name=raw["event"],
                   src_endpoint={"ip": raw["ip"]})
    if src == "dc" and raw["EventID"] == 4769:
        return _ev(AUTHENTICATION, SERVICE_TICKET, raw["TimeCreated"], src, raw["TargetUserName"].split("@")[0] + "@halden.example",
                   auth_protocol_id=KERBEROS, service={"name": raw["ServiceName"]}, src_endpoint={"ip": raw["IpAddress"]},
                   unmapped={"ticket_encryption_type": raw["TicketEncryptionType"]})
    if src == "broker":
        t, d = raw["time"] / 1000, raw.get("details", {})
        common = dict(service={"name": raw["clientId"]}, src_endpoint={"ip": raw["ipAddress"], "asn": d.get("asn")})
        if raw["type"] == "IDENTITY_PROVIDER_LOGIN":
            return _ev(AUTHENTICATION, LOGON, t, src, raw["userId"], SUCCESS, auth_protocol_id=SAML,
                       unmapped={"identity_provider": d.get("identity_provider")}, **common)
        if raw["type"] in ("REFRESH_TOKEN", "REFRESH_TOKEN_ERROR"):
            ok = raw["type"] == "REFRESH_TOKEN"
            return _ev(AUTHENTICATION, OTHER, t, src, raw["userId"], SUCCESS if ok else FAILURE, auth_protocol_id=OAUTH2,
                       activity_name="Token Refresh", status_detail=None if ok else d.get("reason", raw.get("error")),
                       unmapped={"token_family": d.get("token_family"), "family_revoked": d.get("family_revoked", False)}, **common)
    if src == "mcp":
        return _ev(API_ACTIVITY, 3 if raw["tool"].startswith("update") else 2, raw["ts"], src, raw["sub"],
                   SUCCESS if raw["decision"] == "permit" else FAILURE, status_detail=raw["reason"],
                   api={"operation": raw["tool"]}, actor={"app_name": raw["agent"]},
                   unmapped={k: raw.get(k) for k in ("risk", "approval", "source_ticket", "ticket_author")})
    if src == "cloudtrail":
        return _ev(API_ACTIVITY, OTHER, raw["eventTime"], src, raw["userIdentity"].get("userName"),
                   FAILURE if raw.get("errorCode") else SUCCESS, api={"operation": raw["eventName"]},
                   src_endpoint={"ip": raw["sourceIPAddress"]}, cloud={"account": {"uid": raw["recipientAccountId"]}})
    raise ValueError(f"unmapped record from {src}: {sorted(raw)}")


def load(fixture_dir: Path) -> list[dict]:
    events = []
    for path in sorted(Path(fixture_dir).glob("*.jsonl")):
        src = path.stem
        for line in path.read_text().splitlines():
            raw = json.loads(line)
            if not raw.get("_synthetic"):
                raise ValueError(f"{path.name}: refusing a record not marked synthetic")
            events.append(normalise(src, raw))
    events.sort(key=lambda e: e["time"])
    return events


# ------------------------------------------------------------------ transport (real OpenTelemetry SDK)
def ship(events: list[dict]) -> list:
    """Emit each event as an OpenTelemetry log record; return what the exporter received.
    The in-memory exporter stands in for OTLP to the collector C-38 (recorded deviation)."""
    exporter = InMemoryLogRecordExporter()
    provider = LoggerProvider(resource=Resource.create({"service.name": "c-38-identity-pipeline"}))
    provider.add_log_record_processor(SimpleLogRecordProcessor(exporter))
    logger = provider.get_logger("enterprise-one.identity")
    for e in events:
        logger.emit(LogRecord(timestamp=e["time"] * 1_000_000, body=json.dumps(e, sort_keys=True),
                              attributes={"ocsf.class_uid": e["class_uid"], "e1.component": e["x_enterprise_one"]["component"]}))
    provider.shutdown()
    return exporter.get_finished_logs()


# ------------------------------------------------------------------ tamper-evident store
def canonical(e: dict) -> bytes:
    return json.dumps(e, sort_keys=True, separators=(",", ":")).encode()


@dataclass
class EvidenceStore:
    """Append-only hash chain with periodic signed seals (PCI DSS 10.3.2 and 10.3.4 intent).
    The sealing key is generated per run and never written to disk."""
    records: list = field(default_factory=list)
    seals: list = field(default_factory=list)
    _key: Ed25519PrivateKey = field(default_factory=Ed25519PrivateKey.generate, repr=False)

    def append(self, e: dict) -> str:
        prev = self.records[-1][0] if self.records else "0" * 64
        h = hashlib.sha256(prev.encode() + canonical(e)).hexdigest()
        self.records.append((h, e))
        return h

    def seal(self) -> dict:
        head = self.records[-1][0]
        s = {"count": len(self.records), "head": head, "sig": self._key.sign(head.encode()).hex()}
        self.seals.append(s)
        return s

    def verify(self) -> tuple[bool, str]:
        prev, pub = "0" * 64, self._key.public_key()
        for i, (h, e) in enumerate(self.records):
            if hashlib.sha256(prev.encode() + canonical(e)).hexdigest() != h:
                return False, f"chain broken at record {i}"
            prev = h
        for s in self.seals:
            if s["count"] > len(self.records) or self.records[s["count"] - 1][0] != s["head"]:
                return False, "sealed head missing: records were removed or rewritten"
            try:
                pub.verify(bytes.fromhex(s["sig"]), s["head"].encode())
            except (InvalidSignature, ValueError):                  # a bad seal is a result, not a crash
                return False, f"seal over record {s['count'] - 1} has an invalid signature"
        return True, "ok"


# ------------------------------------------------------------------ privacy and retention
def pseudonymise(e: dict, key: bytes) -> dict:
    """Analytics-tier copy: keyed pseudonym for the user, IPv4 truncated to /24. The SOC tier keeps originals."""
    out = json.loads(json.dumps(e))
    if "user" in out:
        out["user"] = {"uid": hmac.new(key, out["user"]["name"].encode(), "sha256").hexdigest()[:16]}
    ip = out.get("src_endpoint", {}).get("ip")
    if ip and ip.count(".") == 3:
        out["src_endpoint"]["ip"] = ".".join(ip.split(".")[:3]) + ".0"
    return out


RETENTION = {  # data class -> (hot days, total days). Illustrative Enterprise One policy; see Table 55.4.
    "cde_auth": (90, 365),        # PCI DSS 10.5.1: at least 12 months, three months immediately available
    "workforce_auth": (90, 400),
    "analytics_pseudonymised": (30, 180),
    "debug_raw": (7, 7),
}


def retention_tier(data_class: str, age_days: float) -> str:
    hot, total = RETENTION[data_class]
    return "hot" if age_days <= hot else "archive" if age_days <= total else "delete"


def clock_findings(events: list[dict], reference_ms: dict[str, int], tolerance_ms: int = 2000) -> list[str]:
    """Flag sources whose clock differs from the reference time source (PCI DSS 10.6 intent)."""
    return [src for src, offset in reference_ms.items() if abs(offset) > tolerance_ms]


# ------------------------------------------------------------------ audit evidence
CONTROLS = {
    # control id -> (description, predicate over an event)
    "PCI-10.2.1.4": ("Invalid logical access attempts are logged",
                     lambda e: e["class_uid"] == AUTHENTICATION and e["status_id"] == FAILURE),
    "PCI-10.2.1.5": ("Changes to identification and authentication credentials are logged",
                     lambda e: e["class_uid"] == ACCOUNT_CHANGE),
    "PCI-10.2.1.2": ("Actions by individuals with administrative access are logged",
                     lambda e: e["class_uid"] == API_ACTIVITY and (e.get("unmapped") or {}).get("risk") == "high"),
    "SOC2-CC7.2": ("System components are monitored for anomalies (detection inputs present)",
                   lambda e: e["class_uid"] in (AUTHENTICATION, ACCOUNT_CHANGE, API_ACTIVITY)),
}
REQUIRED_FIELDS = ("time", "class_uid", "activity_id", "status_id")      # PCI DSS 10.2.2 intent (with user/source/target)


def evidence_pack(store: EvidenceStore, period: str) -> dict:
    ok, why = store.verify()
    pack = {"period": period, "integrity": {"verified": ok, "detail": why, "seals": len(store.seals),
                                            "head": store.records[-1][0] if store.records else None},
            "controls": {}, "field_completeness": {}}
    events = [e for _, e in store.records]
    for cid, (desc, pred) in CONTROLS.items():
        hits = [h for h, e in store.records if pred(e)]
        pack["controls"][cid] = {"description": desc, "events": len(hits), "sample_record_hashes": hits[:3],
                                 "status": "evidence present" if hits else "NO EVIDENCE"}
    missing = [i for i, e in enumerate(events) if any(f not in e for f in REQUIRED_FIELDS)
               or ("user" not in e and e["class_uid"] != DETECTION_FINDING)]
    pack["field_completeness"] = {"records": len(events), "incomplete": len(missing)}
    return pack


def new_pseudonym_key() -> bytes:
    return secrets.token_bytes(32)
