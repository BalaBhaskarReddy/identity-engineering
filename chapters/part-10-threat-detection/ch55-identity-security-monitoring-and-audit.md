---
chapter: "55"
title: "Identity Security Monitoring and Audit"
part: "X"
status: COMPLETE
version: 1.0.1
standards_checked: 2026-11-24
depth: Focused
omitted_template_sections:
  - "Detection rules: Chapter 53"
  - "Regulatory frameworks in full (scope, applicability, governance): Chapter 61"
  - "Governance metrics and audit readiness programme: Chapter 62"
enterprise_one_elements: [C-01, C-02, C-03, C-06, C-10, C-11, C-13, C-26, C-29, C-30, C-34, C-37, C-38, TB-2W, TB-7, TB-8, TB-9, AF-06, AF-07, AZ-08, AZ-09, LF-01, LF-03, AP-08]
labs: ["44"]
code: [labs/lab-44-identity-telemetry/src/pipeline.py, labs/lab-44-identity-telemetry/fixtures/generate.py]
structure: ten-part
editorial_rules: 2026-11-23
independent_review: "passed 2026-11-24"
---

# Chapter 55 — Identity Security Monitoring and Audit

## Chapter overview

Chapter 53 asked what identity logs can *detect*. This chapter asks what they can *prove*. The same record — AD FS event 1203 for a sprayed account, a broker login for a forged assertion, a denied agent tool call — serves three readers: the detection engineer who writes a rule over it, the incident responder who reconstructs a timeline from it, and the auditor or supervisor who asks whether Enterprise One's controls operated. Each reader needs different things from the record: speed, completeness, integrity, retention, privacy.

The chapter builds Enterprise One's identity telemetry: what each component must log, a common schema (OCSF), collection through OpenTelemetry, tamper evidence, retention and privacy, and the mapping from records to audit evidence under PCI DSS v4.0.1, SOC 2, Sarbanes–Oxley, DORA and NIS2. The Halyard case from Chapter 53 becomes an evidence trail and a regulatory timeline.

> **Precision note.** Control numbers below were checked against the sources named in Section 55.10 and the research register; where a requirement is paraphrased, its official text governs. Which regime applies to which Enterprise One entity is a legal determination (Chapter 61), not an engineering one.

## Learning objectives

After studying this chapter you will be able to:

1. List the identity events Enterprise One must log by category, with the fields that make each record usable as evidence.
2. Normalise vendor logs to a common schema and explain what normalisation loses.
3. Make an identity log store tamper-evident and prove it to an auditor.
4. Map identity records to PCI DSS v4.0.1 Requirement 10 and related requirements, SOC 2 common criteria, SOX Section 404 testing, DORA and its RTS on ICT risk management, and NIS2 Article 21 and 23.
5. Design retention and pseudonymisation that satisfy both evidence and data-protection obligations.
6. Run an incident from first alert to regulatory reporting deadlines with evidence preserved.

## 55.1 Why

### 55.1.1 The problem: accountability needs records that hold up

Every control in this book makes a promise — only approved people hold privileged roles, leavers lose access within minutes, high-risk agent actions need approval — and every promise is worthless to an auditor, a regulator or a court unless it can be shown to have operated. Identity records are how it is shown. They are also how an incident is reconstructed: when the Cyber Safety Review Board examined the Storm-0558 intrusion, the State Department's detection of anomalous mail access on 15 June 2023 started the response, and Microsoft's additional logs showed the intrusion began on 15 May or earlier — logs that, as reported, covered only the preceding 30 days (Section 55.10.3). What was not retained could not be reconstructed.

### 55.1.2 What came before, and its limits

**Per-system audit logs.** Every product wrote its own audit trail, in its own format, kept for its own default period. *Limit:* reconstructing one sign-in across an IdP, a broker and an application meant three exports, three time zones and three vocabularies, usually after the shortest retention had expired.

**Syslog to a central server.** Central collection solved access, not meaning. *Limit:* records arrived as text; fields were parsed by fragile patterns; integrity depended on administrators not editing files.

**Compliance-driven logging.** Logs were enabled to satisfy a checklist item and never queried. *Limit:* the first real query happened during an incident, and found gaps.

Modern identity telemetry treats logs as a product: specified events, a common schema, guaranteed delivery, integrity, retention by data class, and queries that are tested before they are needed.

### 55.1.3 Problems being solved

1. **Completeness:** every identity control emits a record of its decision (AP-08).
2. **Meaning:** one schema across products, so detections and evidence queries are written once.
3. **Integrity:** records that administrators cannot silently alter.
4. **Retention with restraint:** long enough for investigations and regulation, no longer than purpose allows.
5. **Evidence on demand:** control operation shown by a query with integrity proof, not by screenshots.

## 55.2 Foundations

### 55.2.1 Where this sits

<!-- html-figure: ch55-where -->
<!-- static-only -->
![Figure 55.0 — Where identity monitoring and audit evidence sit in the enterprise identity platform (CD-8)](../../diagrams/canonical/CD-8.svg)

Highlighted in the interactive edition: Workforce IdP (C-01); Customer IdP / AS (C-03); Federation broker (C-06); Directory (AD) (C-02); PAM (C-13); IGA / CIEM (C-11); SCIM services (C-37); HSM / KMS (C-26); AWS IAM (C-10); MCP gateway (C-34); Logging pipeline (C-38); SIEM / ITDR (C-29); Shared Signals (C-30).
<!-- /static-only -->

*Figure 55.0 — Where identity monitoring and audit evidence sit in the enterprise identity platform (CD-8).*

In canonical diagram CD-8 the logging pipeline C-38 sits beneath every capability layer. It receives authentication records from C-01, C-03 and C-02 (Chapters 16, 44), federation records from C-06 (AF-06; Chapter 17), token-issuance and refresh records from C-03 and C-07 (Chapters 13, 34), lifecycle and certification records from C-11 and C-37 (LF-01…LF-03; Chapters 41, 42), privileged-session records and approvals from C-13 (AF-07, AZ-08; Chapter 43), key-usage records from C-26 (TB-9; Chapter 35), cloud identity records from C-10 (Chapter 58) and agent decisions from C-34 (AZ-09; Chapter 52A). C-38 normalises them, delivers them to C-29 for detection (Chapter 53) and to the evidence store, and C-30 records the Shared Signals events Enterprise One sends and receives (Chapter 40A). What crosses each edge is a log record over an authenticated transport; what leaves the evidence store is a query result with an integrity proof.

### 55.2.2 Before you read

- **Chapter 53** — what the records are used to detect.
- **Chapter 42** — access governance and certification, whose evidence this chapter stores.
- **Chapter 43** — privileged access and session recording.
- **Chapter 51** — privacy engineering, pseudonymisation and minimisation.

### 55.2.3 Key terms

| Term | Meaning |
|---|---|
| Audit log | A record of an action or decision, attributable to a principal, kept as evidence. |
| Telemetry | All machine-generated observations; audit logs are the subset kept as evidence. |
| OCSF | Open Cybersecurity Schema Framework: a vendor-neutral event schema with classes such as Authentication (3002). |
| Normalisation | Mapping a vendor record to the common schema; lossy by design. |
| Hash chain | Each record's hash includes the previous hash; altering one breaks all later links. |
| Seal | A signed statement of the chain head at a point in time. |
| Evidence pack | A query result per control with counts, sample record hashes and an integrity proof (Lab 44). |
| Legal hold | Suspension of deletion for records relevant to an incident or dispute. |
| Pseudonymisation | Replacing identifiers with values that need additional information to re-identify (GDPR Art 4(5)). |

*Table 55.1 — Monitoring and audit terms.*

## 55.3 Mental models

### 55.3.1 A record is evidence only if it is five things

A log record proves something only if it is **complete** (the event class is always logged), **accurate** (correct time, correct principal), **attributable** (to an individual, not a shared account), **protected** (cannot be altered undetectably) and **retrievable** (still exists, and can be found, when asked for). Each property has its own failure: a disabled diagnostic setting, a drifting clock, a generic administrator account, a writable log share, a 30-day retention.

**Rule:** design each identity log stream for all five properties, and test each one.
### 55.3.2 One schema, many dialects

Entra, Okta, Keycloak, AD FS and Windows describe a failed sign-in in five dialects. A common schema lets one query answer "invalid logical access attempts" across all of them. Normalisation always loses detail, so the raw record is kept alongside, at least for the hot period.

**Rule:** normalise for queries, keep the raw record for disputes.
### 55.3.3 Identity logs are personal data

Every identity record names a person, where they were and what they did. Data-protection law applies to the logs as much as to the systems they describe. Retention must have a purpose; access must be limited; analytics should use pseudonyms.

**Rule:** log everything the purpose requires and nothing it does not; keep it only as long as the purpose lasts.
### 55.3.4 Evidence is a query, not a folder

Auditors traditionally receive screenshots and exports. Each is a one-off, unverifiable artefact. An evidence pack generated by a reviewed query over a sealed store is repeatable: the same query next quarter, with a proof that the records were not altered.

**Rule:** express each control's evidence as a versioned query with an integrity proof.
### 55.3.5 Missing evidence is a finding, not a gap to explain away

When a source stops sending, the honest evidence pack says "no evidence" for the controls it supported. That is uncomfortable and correct; Lab 44's pack does exactly this when the MFA adapter's enrolment events disappear.

**Rule:** report the absence of evidence explicitly and treat it as a control failure.
## 55.4 Mechanics

### 55.4.1 What to log, by category

| Category | Events (examples) | Sources at Enterprise One | Essential fields |
|---|---|---|---|
| Authentication | success, failure, MFA challenge and result, method, step-up | C-01, C-03, C-02, partner IdPs, C-08 | principal, time (UTC), result and reason, method/AAL, source address, device, client application, session ID |
| Authorization | permit/deny with policy version; consent grants | C-15, C-18, C-21, C-34, C-01 (consent) | subject, action, resource, decision, policy revision, request ID |
| Federation | assertion or token accepted from an external issuer; metadata and key changes | C-06, C-01 | issuer, subject, audience, assertion ID, signing key ID, partner tenant |
| Token issuance | issue, refresh, revoke, exchange, introspection | C-03, C-07, C-17 | client, subject, audience, scopes, `jti` or token family, binding (`cnf`) |
| Certificate | issuance, revocation, renewal, failures | C-25, C-28, C-22 | subject, issuer CA, serial, profile, requester, validity |
| Privileged access | elevation request, approval, session start and end, recording reference | C-13, C-09 | requester, approver, ticket, target, time window |
| Lifecycle | joiner, mover, leaver, provisioning, deprovisioning, certification decisions | C-12, C-11, C-37 | identity, entitlement, action, actor, approval, campaign |
| Key usage | sign, decrypt, key creation, rotation, deletion | C-26 | key ID, operation, caller, purpose |
| Agent actions | tool decision, approval, delegated subject | C-34, C-35 | agent identity, human subject, tool, parameters hash, approval ID |

*Table 55.2 — Identity events Enterprise One logs, by category.*

Two principles govern the table. Every *decision* is logged by the component that makes it — not reconstructed later from side effects. And every record carries an identifier that links it to the next hop (session ID, `jti`, assertion ID, request ID), so a request can be followed across components.

### 55.4.2 A common event schema

Enterprise One normalises to the Open Cybersecurity Schema Framework (OCSF). OCSF 1.7.0 places identity events in the Identity & Access Management category (3), with classes Account Change (3001), Authentication (3002), Authorize Session (3003), Entity Management (3004), User Access Management (3005) and Group Management (3006); agent tool calls and cloud API calls fit Application Activity's API Activity (6003); detections are Findings' Detection Finding (2004). Authentication's `activity_id` distinguishes Logon (1), Logoff (2), Authentication Ticket (3), Service Ticket Request (4), Service Ticket Renew (5) and Preauth (6); `auth_protocol_id` distinguishes NTLM (1), Kerberos (2), OpenID (4), SAML (5) and OAuth 2.0 (6), among others; `status_id` is Success (1) or Failure (2).

Lab 44's normaliser maps six synthetic sources: AD FS events 1203/1202/1200 to Authentication failures, successes and an "Other: Token Issued" activity; push-MFA events to Authentication with `is_mfa`; factor registration to Account Change "MFA Factor Enable" (activity 10, as verified in the OCSF 1.3.0 enumeration; confirm it against the 1.7.0 schema the lab targets before relying on it); Windows event 4769 to Authentication "Service Ticket Request" with the ticket encryption type kept in `unmapped`; broker events to Authentication with SAML or OAuth 2.0; and agent decisions and CloudTrail calls to API Activity. Normalisation is lossy on purpose: the encryption type has no OCSF field and survives only in `unmapped`, and AD FS's "token issued" has no exact activity. Unknown shapes raise errors rather than being dropped (Lab 44 `test_unknown_record_shape_is_refused_not_dropped`).

### 55.4.3 Collection and transport

C-38 is an OpenTelemetry Collector deployment fed by agents on Enterprise One hosts and by API pullers for SaaS sources (Entra diagnostic settings, partner feeds). Transport is authenticated with mutual TLS (Chapter 31) and buffered, so a SIEM outage delays rather than loses records. Lab 44 emits each normalised event through the real OpenTelemetry Python SDK as a log record whose attributes carry the OCSF class and the Enterprise One component; the in-memory exporter stands in for OTLP to the collector (recorded deviation).

Sources must be complete. For Microsoft Entra, Enterprise One streams the diagnostic categories that carry identity evidence — `SignInLogs`, `NonInteractiveUserSIgnInLogs`, `ServicePrincipalSignInLogs`, `ManagedIdentitySignInLogs`, `AuditLogs`, `ProvisioningLogs`, `RiskyUsers`, `UserRiskEvents`, `MicrosoftGraphActivityLogs` — because sign-in and audit categories alone miss token replay and Graph abuse. For Keycloak, both user events and admin events are enabled. For AD FS, auditing of events 1200–1207 is enabled on every farm, including partners' that are federated in.

### 55.4.4 Integrity

PCI DSS v4.0.1 states the intent precisely: audit log files are protected to prevent modifications by individuals (10.3.2), promptly backed up to a central server or media that is difficult to modify (10.3.3), and watched by file integrity monitoring or change detection so that existing log data cannot be changed without generating alerts (10.3.4). Enterprise One meets this in three layers: write-once object storage with retention locks for the archive; a hash chain over each day's records, with an hourly seal signed by a KMS-held key (Lab 44 uses an in-memory Ed25519 key); and separation of duties — the identity administrators who generate records cannot alter the store.

*Listing 55.1 — Verifying the chain and seals (excerpt of `labs/lab-44-identity-telemetry/src/pipeline.py`; Python 3.13, cryptography 50.0.1; teaching code).*

```python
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
```

The chain detects edits (Lab 44 `test_hash_chain_detects_modification`); the seals detect truncation — deleting the newest records, which a chain alone cannot see (`test_seal_detects_truncation`).

### 55.4.5 Time

Correlation and evidence both depend on time. PCI DSS v4.0.1 10.6.1–10.6.3 require time synchronisation technology, designated central time servers receiving time from industry-accepted sources based on TAI or UTC, and protection of time settings. Enterprise One records every event in UTC with millisecond precision, keeps both event time and receipt time, and monitors per-source clock offset; Lab 44's `clock_findings()` flags a source drifting beyond two seconds (illustrative tolerance).

### 55.4.6 SIEM integration and dashboards

C-29 receives the normalised stream for detection (Chapter 53). Dashboards serve three audiences: the SOC (alert queues, case status, source health), the identity platform team (authentication methods in use, legacy protocol use, MFA coverage, leaver latency), and governance (control evidence status per period). A dashboard is never evidence by itself; the query behind it is.

### 55.4.7 Detection engineering and alert correlation

Detection engineering consumes the schema: rules are written against OCSF fields, tested on fixtures, and versioned (Section 53.8.2). Correlation joins records by the linking identifiers of Section 55.4.1. Two schema decisions make correlation possible: every record carries the principal in a consistent form (Lab 44 maps `HALDEN\user042` to `user042@halden.example`), and every federation record carries the partner tenant.

### 55.4.8 Audit evidence: mapping records to controls

Table 55.3 maps Enterprise One's identity records to the controls they evidence. Paraphrases are short; the official texts govern.

| Framework | Control | What it asks (paraphrase) | Identity evidence at Enterprise One |
|---|---|---|---|
| PCI DSS v4.0.1 | 10.2.1 | Audit logs enabled and active for all system components and cardholder data | Source-health report for every in-scope identity component |
| | 10.2.1.1 | All individual user access to cardholder data | Authorization records from CDE services (AZ-02) |
| | 10.2.1.2 | All actions by individuals with administrative access, including interactive use of application or system accounts | C-13 session records and approvals; high-risk agent actions (Lab 44 control `PCI-10.2.1.2`) |
| | 10.2.1.3 | All access to audit logs | Evidence-store access log |
| | 10.2.1.4 | All invalid logical access attempts | Authentication failures across sources (Lab 44: 293 on the Halyard day) |
| | 10.2.1.5 | All changes to identification and authentication credentials, including creation of accounts, elevation of privileges, changes to administrative accounts | Account Change records; C-11 grants; C-13 elevations |
| | 10.2.1.6, 10.2.1.7 | Initialisation, stopping or pausing of audit logs; creation and deletion of system-level objects | Diagnostic-setting changes; collector start/stop |
| | 10.2.2 | Per event: user identification, type, date and time, success or failure, origination, affected component | Required OCSF fields (Lab 44 field completeness) |
| | 10.3.1–10.3.4 | Read access limited; protection from modification; prompt central backup; change detection | Store permissions; hash chain and seals; WORM archive |
| | 10.4.1, 10.4.1.1 | Daily review of security events and critical components; automated mechanisms for reviews | C-29 detections and case records |
| | 10.5.1 | Retain audit log history at least 12 months, with the most recent three months immediately available | Retention policy `cde_auth` (Table 55.4) |
| | 10.6.1–10.6.3 | Time synchronisation and protection | Clock-offset monitoring |
| | 10.7.2 | Failures of critical security control systems (including logical access controls and audit logging) detected, alerted and addressed promptly | Source-silence and collector-failure alerts |
| | 7.2.4; 8.2.6 | Review user accounts and privileges at least every six months; remove or disable inactive accounts within 90 days | C-11 certification records; inactivity reports |
| SOC 2 (TSC 2017, points of focus revised 2022) | CC6.1, CC6.2, CC6.3 | Logical access security; registering and authorising users before access; role-based access with least privilege and separation of duties | Lifecycle records LF-01…LF-03; certifications; RBAC assignments (Chapter 42) |
| | CC7.2, CC7.3 | Monitoring components for anomalies; evaluating security events to determine incidents | Detection coverage; case records (Chapter 53) |
| SOX | Section 404 | Management's assessment of internal control over financial reporting; auditor attestation | Access-control evidence for financial applications: provisioning approvals, certifications, privileged access, change records |
| DORA (Regulation (EU) 2022/2554) | Art 9(4)(c), (d) | Policies limiting physical or logical access to information and ICT assets; policies and protocols for strong authentication mechanisms | Access-policy records; authentication-method coverage |
| | Art 10(1) | Mechanisms to promptly detect anomalous activities | Detection coverage and case records |
| | Art 12; Art 19 | Backup and restoration; reporting of major ICT-related incidents | Recovery drills (Chapter 60); incident timeline (Section 55.5.3) |
| RTS (Commission Delegated Regulation (EU) 2024/1774) | Art 20; Art 21 | Identity management; access control: need-to-know and least privilege, no unjustified generic accounts, privileged and emergency access on need-to-use, withdrawal without undue delay, access-right reviews at least yearly and at least every six months for systems supporting critical or important functions, strong authentication for remote, privileged and critical access | Certification cadence; break-glass records (Chapter 60); leaver latency |
| NIS2 (Directive (EU) 2022/2555) | Art 21(2)(i), (j) | Human resources security, access control policies and asset management; multi-factor or continuous authentication | Access-policy records; MFA coverage |
| | Art 23(4) | Early warning within 24 h of awareness; incident notification within 72 h; final report within one month of the notification | Incident timeline |

*Table 55.3 — Identity evidence for selected controls. PCI DSS text as quoted in Microsoft's Entra PCI DSS mapping; DORA, RTS and NIS2 from EUR-Lex; SOC 2 criterion titles from secondary renderings of the AICPA criteria.*

Lab 44's `evidence_pack()` implements four rows — PCI 10.2.1.2, 10.2.1.4, 10.2.1.5 and SOC 2 CC7.2 — as queries over the sealed store, with the chain verification result and three sample record hashes per control. An auditor can recompute any sample hash from the record.

### 55.4.9 Retention and privacy

Retention is set per data class, not per source.

| Data class | Hot (immediately available) | Total | Basis |
|---|---|---|---|
| CDE authentication and access (`cde_auth`) | 90 days | 12 months | PCI DSS 10.5.1 minimum |
| Workforce identity (`workforce_auth`) | 90 days | ~13 months | Annual audit cycle plus investigation margin |
| Pseudonymised analytics | 30 days | 180 days | UEBA baselines (Chapter 53) |
| Raw debug traces | 7 days | 7 days | Troubleshooting only; may contain tokens |
| Records under legal hold | — | until released | Incident or dispute |

*Table 55.4 — Retention at Enterprise One (illustrative policy).*

The GDPR's data-minimisation principle (Art 5(1)(c)) and storage limitation apply to identity logs. Enterprise One's analytics tier holds pseudonymised copies: users replaced by keyed HMAC pseudonyms, IPv4 addresses truncated to /24 (Lab 44 `pseudonymise()`); rotating the pseudonymisation key per period unlinks old analytics from new. The SOC tier keeps identities, with access limited to cases. Debug traces are the danger zone: they capture headers, and headers carry tokens — the Okta incident's HAR files contained session tokens (Chapter 54). Enterprise One redacts `Authorization`, `Cookie`, `DPoP` and SAML response bodies at collection.

### 55.4.10 Incident forensics

When a case opens, three things happen to its records. A **legal hold** suspends deletion for the case's entities and time range, overriding Table 55.4. A **snapshot** exports raw and normalised records with their chain positions and the covering seals, so that later analysis can prove it worked on unaltered data. A **timeline** is built from normalised records ordered by event time, annotated with receipt time where they differ. Chain of custody records who exported what, when, and with which hash.

## 55.5 End-to-end flows

### 55.5.1 From raw record to evidence

Figure 55.1 is interactive in the HTML edition: the normal pipeline, a tampering attempt and a silent source.

<!-- html-figure: ch55-evidence -->
<!-- static-only -->
*Figure 55.1 — From raw identity log to audit evidence: normal, tampering, a silent source. Interactive in the HTML edition.*

| Step | Normal | Tampering | Silent source |
|---|---|---|---|
| 1 | Collect raw records | Insider edits record 40 | MFA adapter stops sending enrolments |
| 2 | Normalise to OCSF | Auditor runs verify() | Evidence pack: 10.2.1.5 NO EVIDENCE |
| 3 | Append to chain; hourly seal | Chain broken at record 40 | Source-silence alert (10.7.2 intent) |
| 4 | Detections on the same records | — | — |
| 5 | Evidence pack with integrity proof | — | — |
<!-- /static-only -->

### 55.5.2 An evidence request

Figure 55.2 shows a quarterly evidence request from Enterprise One's governance function, including the failure path in which the store fails verification.

```mermaid
sequenceDiagram
    participant GRC as Governance (C-11 evidence owner)
    participant Store as Evidence store (C-38)
    participant KMS as Seal key (C-26)
    participant Aud as External auditor
    GRC->>Store: run evidence query v3 for PCI 10.2.1.4, period Q4
    Store->>Store: recompute hash chain for period
    Store->>KMS: verify seal signatures over chain heads
    KMS-->>Store: signatures valid
    Store-->>GRC: pack with counts, sample hashes, chain verified
    GRC->>Aud: pack plus query text plus seal public key
    Aud->>Store: recompute sample record hashes independently
    alt chain broken or seal missing
        Store-->>GRC: verification failed at record n
        GRC->>GRC: raise control failure, open incident (Chapter 56)
    end
```
<!-- html-figure: ch55-mmd-1 -->

*Figure 55.2 — An evidence request: query, chain and seal verification, independent recomputation, and the failure path.*

### 55.5.3 Halyard: from alerts to evidence and deadlines — a complete walkthrough

This walkthrough continues Chapter 53's Halyard case (Section 53.5.2) after the correlation at 04:14 UTC on 7 November 2026 (synthetic). It follows the records, not the containment (Chapter 56).

1. **Preservation (C-29 → C-38).** The case's entities — `user042`, `user101`, `emp031`, `tenant:halden`, the six source address ranges — and the window 00:00–06:00 are placed under legal hold. C-38 exports the 1,808 normalised records of the day with their chain positions and the covering seals; the export's SHA-256 is recorded in the case with the exporter's identity.
2. **Raw retrieval (C-38 → sources).** The raw AD FS, MFA-adapter and domain-controller records from Halden are pulled from the collector's raw archive (hot period). Halden's own AD FS servers keep their event logs only as long as the local log size allows; because C-38 collected them from day one of the acquisition, the issuance-correlation evidence for ITDR-05 exists. Had Halden not been connected, the forged-assertion finding would rest on the absence of records nobody could prove were ever collected.
3. **Integrity proof (C-38, C-26).** `verify()` recomputes the chain and checks every seal for the period: verified. This statement goes into the case record before any analysis, so that later findings can be shown to rest on unaltered data.
4. **Timeline (C-29).** The responders build the timeline of Figure 53.1 from normalised records ordered by event time, and annotate where receipt time differs (illustrative values: the partner feed arrives up to 40 seconds late; the clock offset of Halden's domain controllers is 0.3 s, within tolerance).
5. **Classification (incident team, legal).** The team assesses the incident against DORA's classification criteria for ICT-related incidents: a partner-facing service was accessed with forged credentials, settlement reports for Halden merchants were viewed, no payment was altered. Assume, for this walkthrough, that it is classified as major at 09:30.
6. **Initial notification (legal, CISO).** Commission Delegated Regulation (EU) 2025/301 Article 5 requires the initial notification within four hours of classification and no later than 24 hours from becoming aware of the incident: here, by 13:30 on 7 November (awareness at 04:14 sets the 24-hour outer bound at 04:14 on 8 November). Evidence attached: the case summary and timeline, not raw records.
7. **Intermediate report.** Within 72 hours of the initial notification. By then Chapter 56's recovery is under way; the report includes containment actions, each referenced to its log records (trust disabled at C-06, sessions revoked through C-30, AD FS isolated).
8. **Final report.** No later than one month after the latest intermediate report: root cause (weak service-account password, software-held token-signing key, push MFA without number matching), the evidence pack, and remediation.
9. **Audit trail of the response itself (C-13, C-38).** Every privileged action during response — disabling the broker trust, resetting `krbtgt`, rotating keys — runs through C-13 and is logged; the incident's own administrative actions are evidence for PCI 10.2.1.2 and for the RTS's privileged-access requirements.
10. **Final state.** A sealed, held record set; an evidence pack per affected control; a regulatory timeline met with timestamps; and a list of evidence gaps found (below).

**Failure branch — the partner source was never connected.** Suppose C-38 had not collected Halden's AD FS logs. ITDR-05 could not run, and the forged `user101` session would look like a normal partner login. During the investigation, Halden's local logs have rolled over. The final report then states that the forged-assertion hypothesis is inferred from the stolen key and the attacker's capabilities, not demonstrated from records — a materially weaker statement to a supervisor, and a finding against Enterprise One's own control "partner IdPs with privileged roles share issuer logs" (Section 53.8.3).

**Failure branch — tampering.** Suppose an attacker with Halden domain administrator rights had cleared the domain controllers' Security logs at 03:00. The records already collected by C-38 are unaffected; the event "audit log cleared" itself is evidence (PCI 10.2.1.6 intent), and the gap in the source's sequence is visible as source silence.

## 55.6 Failure modes

### 55.6.1 Operational failure modes

| Failure | Cause | Consequence | Mitigation |
|---|---|---|---|
| Source silent | Diagnostic setting removed; agent stopped; API credential expired | Missing evidence; blind detections | Heartbeats; expected-volume alerts; credential expiry monitoring |
| Retention shorter than investigation | Vendor default retention; cost cuts | Incident cannot be reconstructed | Retention by data class in C-38, not at sources |
| Clock drift | Unmanaged time source | Correlation errors; disputed timelines | 10.6 controls; offset monitoring |
| Schema drift | Vendor changes field names | Queries return nothing silently | Parser tests; refuse unknown shapes |
| Sensitive data in logs | Debug traces with tokens | Logs become an attack target | Redaction at collection; short retention for debug |
| Store not verifiable | Seal key lost | Integrity cannot be proven | Seal key in KMS with backup; seals replicated |
| Evidence query wrong | Query changed without review | Wrong evidence presented | Versioned, reviewed queries; test fixtures |

*Table 55.5 — Operational failure modes of identity monitoring.*

### 55.6.2 Common mistakes

- **Screenshots as evidence.** Unrepeatable, unverifiable.
- **Logging tokens.** Access tokens, refresh tokens and SAML responses in logs turn the log store into a credential store.
- **Shared administrator accounts.** Records cannot be attributed (PCI 8.2.2; RTS Art 21 on generic accounts).
- **Retention set by the SIEM licence.** The licence is a cost; the retention requirement is a control.
- **Only enabling interactive sign-in logs.** Most token use is non-interactive.

## 55.7 Trade-offs

### 55.7.1 Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| Store | SIEM only; SIEM + data lake; data lake with SIEM for hot data | Lake for retention and evidence, SIEM for 90-day detection at Enterprise One | Two systems; consistency between them |
| Schema | Vendor-native; OCSF; in-house | OCSF where it covers the event; `unmapped` for the rest | Mapping effort; lossy fields |
| Raw retention | Keep raw for full retention; raw hot only | Raw for the hot period, normalised for the rest, except legal holds | Disputes after 90 days rely on normalised records |
| Integrity | WORM storage only; hash chain + seals; both | Both for evidence classes | Seal key management |
| Pseudonymisation | None; analytics tier only; everywhere | Analytics tier | Re-identification needs a controlled process |

*Table 55.6 — Monitoring and evidence decisions.*

### 55.7.2 Comparison with alternatives

A SIEM alone is the simplest design and the most expensive at 12-month retention, because SIEM pricing usually follows ingested and retained volume. A data lake alone is cheap and slow for detection. Most regulated estates, Enterprise One included, split hot detection from cold evidence. OCSF versus a vendor schema is a lock-in question: a SIEM's own schema is convenient until the SIEM changes.

### 55.7.3 When not to use it

- **Hash chains for high-volume debug telemetry.** Integrity machinery costs; debug traces kept for seven days do not need it. Use it for evidence classes only.
- **Normalisation as the only copy during an investigation's hot period.** Disputes turn on raw details; keep raw records while they matter.
- **Pseudonymisation in the SOC tier.** Analysts investigating a case need identities; pseudonymise analytics, not cases.
- **Collecting everything "in case".** Unbounded collection of personal data without purpose is a data-protection failure and a breach liability. Collect per Table 55.2 and justify additions.
- **Building a bespoke evidence platform when the GRC tool can run the queries.** The pattern (versioned query, integrity proof) matters, not the product.

## 55.8 Production reality

### 55.8.1 Architecture at Enterprise One

C-38 runs OpenTelemetry Collectors per Region (E1-A2) and on premises (E1-A3), with persistent queues. Records flow to the SIEM (hot, 90 days) and to object storage with retention locks (archive), with a daily hash chain per stream and hourly seals signed by a KMS key in a separate security account (TB-9). Evidence queries live in a repository with fixtures; quarterly packs are generated automatically and reviewed by the control owners before release to auditors.

### 55.8.2 Operations

Source health is a dashboard and an alert: every expected source has an expected volume band per hour. New identity components are not production-ready until their log stream is in C-38 and has passed parser tests. Subsidiaries and partners with privileged roles connect to C-38 on day one (Chapter 53, Section 53.8.3).

### 55.8.3 Cost

Identity logs are high volume but small per record; the cost drivers are SIEM ingestion and long hot retention. Enterprise One reduces cost by filtering low-value records before the SIEM (keeping them in the lake), by normalising before ingestion, and by keeping only 90 days hot. Costs are reviewed against the evidence requirements, never in place of them.

## 55.9 Security

| Category | Content |
|---|---|
| Assets | Identity records (personal data and evidence); seal keys; evidence queries; legal holds |
| Threat actors | Attacker covering tracks; insider altering records; curious employee browsing colleagues' activity; external party seeking logs for intelligence |
| Entry points | Source diagnostic settings; collectors; storage permissions; query interfaces |
| Trust boundaries | TB-2W/TB-2C to SECOPS; TB-7 partner feeds; TB-9 seal keys |
| Attack scenarios | Disable or reduce logging (Repudiation); edit or delete records (Tampering); inject false records (Spoofing); read logs for reconnaissance or surveillance (Information disclosure); flood collectors (Denial of service) |
| Preventive controls | Logging configuration via PAM with two-person approval; mutual TLS from collectors; WORM storage; least-privilege query access with case-based justification; redaction of secrets |
| Detective controls | Diagnostic-setting change alerts; chain verification; access-to-logs logging (PCI 10.2.1.3); volume anomalies |
| Recovery | Restore configuration from code; replay from collector queues; document gaps in evidence honestly |

*Table 55.7 — Threat model of the identity monitoring system.*

## 55.10 Practice

### 55.10.1 Practical implementation: Lab 44

Lab 44 (`labs/lab-44-identity-telemetry/`) generates the synthetic Halyard and benign days, normalises six sources to OCSF classes, ships them through the real OpenTelemetry SDK, seals them in a hash-chained store, pseudonymises an analytics copy, applies retention and produces an evidence pack. Its 12 tests cover refusal of unknown and non-synthetic records, transport fidelity, modification and truncation detection, pseudonymisation, PCI 10.5.1 retention, clock drift, and honest reporting of missing evidence. Deviation (recorded): the collector and OpenSearch are replaced by the SDK's in-memory exporter and a Python store.

### 55.10.2 Exercises

1. Add `PCI-10.2.1.3` (access to audit logs) to `evidence_pack()`: what must the store log about its own readers?
2. Extend the normaliser to Keycloak admin events (realm and identity-provider changes) and write the evidence query for "federation configuration changes in the period".
3. Design the pseudonymisation key rotation: who holds the key, when is it rotated, and how does an analyst request re-identification for a case?
4. A regulator asks for all sign-ins of a former employee from 14 months ago. Which data classes still hold them under Table 55.4, and what would you answer?

### 55.10.3 Investigation: Storm-0558 and the logs that were there

Read the Cyber Safety Review Board's "Review of the Summer 2023 Microsoft Exchange Online Intrusion" (published April 2024) [INC-2024-CSRB-M365]. The report sets out that the State Department's security operations centre noticed anomalous mail access on 15 June 2023; Microsoft later provided additional logs showing the intrusion began on 15 May or earlier; those logs covered only the preceding 30 days; the Board found the intrusion "preventable" and Microsoft's security culture "inadequate".

Questions: (a) Which of Section 55.3.1's five properties did the State Department's logs have that made detection possible, and which property limited the reconstruction? (b) Write Enterprise One's requirement for SaaS providers' audit-log retention and export in one paragraph. (c) What evidence would you need to distinguish "token signed by the right key for the wrong audience" from "token never issued"? (d) Which records in Table 55.2 would Enterprise One need from Microsoft, as a customer, to answer that?

### 55.10.4 Architecture challenge

Design the evidence architecture for Halden's migration period (Chapter 60): two identity providers (Halden AD FS and C-01) serve the same users for the length of the migration (14 weeks in Chapter 60's plan; design for it stretching to six months). Specify how records from both are normalised to one principal, how the evidence pack for SOC 2 CC6.2 (registration and authorisation) covers users who exist in both, and how you will prove to an auditor that no Halden account existed only in AD FS after the cutover date.

### 55.10.5 Review questions

1. Name the five properties a log record needs to be evidence, and one failure for each.
2. Why is normalisation lossy, and what does Enterprise One keep to compensate?
3. What does a seal detect that a hash chain alone does not?
4. Which PCI DSS v4.0.1 requirement sets the 12-month/three-month retention, and how does Table 55.4 meet it?
5. Under Commission Delegated Regulation (EU) 2025/301, when are the initial notification, intermediate report and final report due?
6. Why are debug traces the most dangerous identity logs?

## Key takeaways

- Identity records serve detection, investigation and audit; design them for all three.
- One schema (OCSF) for queries, raw records for disputes; refuse unknown shapes instead of dropping them.
- Integrity is a chain plus signed seals plus separation of duties; prove it before analysis.
- Map controls to versioned queries with integrity proofs: evidence is a query, not a folder.
- Retention is per data class and has a purpose; pseudonymise analytics, not cases.
- Missing evidence is a finding; connect subsidiaries and partners before you need their logs.

## Further reading

- OCSF schema documentation (1.7.0) — the Identity & Access Management category and Authentication class.
- Microsoft, "Microsoft Entra ID and PCI-DSS Requirement 10" — requirement-by-requirement mapping that quotes the requirement text.
- Cyber Safety Review Board, "Review of the Summer 2023 Microsoft Exchange Online Intrusion" (2024) — detection and logging lessons at scale.
- Commission Delegated Regulation (EU) 2024/1774 (RTS on ICT risk management framework) — Articles 20 and 21 on identity management and access control.

## Official references

- PCI Security Standards Council, PCI DSS v4.0.1 (June 2024) — Requirements 7, 8 and 10 (text as quoted at https://learn.microsoft.com/entra/standards/pci-requirement-10; accessed 2026-11-24).
- AICPA, 2017 Trust Services Criteria (revised points of focus, 2022) — CC6.1–CC6.3, CC7.2–CC7.3.
- Regulation (EU) 2022/2554 (DORA), Articles 9, 10, 12, 19 — https://eur-lex.europa.eu/eli/reg/2022/2554/oj (accessed 2026-11-24).
- Commission Delegated Regulation (EU) 2024/1774, Articles 20, 21 — https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj (accessed 2026-11-24).
- Commission Delegated Regulation (EU) 2025/301, Article 5 — https://eur-lex.europa.eu/eli/reg_del/2025/301/oj (accessed 2026-11-24).
- Directive (EU) 2022/2555 (NIS2), Articles 21(2)(i)–(j), 23(4) — https://eur-lex.europa.eu/eli/dir/2022/2555/oj (accessed 2026-11-24).
- Regulation (EU) 2016/679 (GDPR), Articles 4(5), 5(1)(c) — https://eur-lex.europa.eu/eli/reg/2016/679/oj.
- OCSF 1.7.0 classes — https://schema.ocsf.io/ (class UIDs as rendered at docs.tenzir.com/reference/ocsf/1-7-0/classes; accessed 2026-11-24).
- Microsoft, Entra diagnostic settings log categories — https://learn.microsoft.com/entra/identity/monitoring-health/concept-diagnostic-settings-logs-options (accessed 2026-11-24).
- OpenTelemetry Python SDK 1.45.2 — https://opentelemetry.io/docs/languages/python/.
