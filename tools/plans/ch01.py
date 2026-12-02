PLAN = {
 "file": "chapters/part-01-foundations/ch01-introduction-to-digital-identity.md",
 "ch": "1", "version": "0.4.0", "status": "TECHNICAL REVIEW",
 "front": ["1.1", "1.2"], "back": ["1.9", "1.13", "1.14", "1.15"],
 "parts": [
  ["1.3=", "1.4"],
  ["NEW:found", "1.10"],
  ["NEW:models", "1.5"],
  ["NEW:mech", "1.6="],
  ["NEW:flow"],
  ["NEW:fail", "1.8"],
  ["NEW:trade"],
  ["1.7="],
  ["NEW:sec"],
  ["1.11", "NEW:practice", "1.12"],
 ],
 "new": {
"found": """
### Before you read

This is the first chapter; it assumes general familiarity with web applications, APIs and cloud platforms, but no prior identity knowledge. Terms are defined where they first appear and collected in the glossary. Every later chapter opens with a list like this one, naming the chapters it builds on.
""",
"models": """
Four ideas recur in every part of the book. Section {{1.3.5}} develops the first in depth.

### Identity is a control plane

Identity systems decide who may act; the rest of the estate enforces those decisions later and elsewhere.

**Rule:** protect the systems that mint tokens, sign assertions and issue certificates as the highest-value assets you run.

### Every principal is an identity — not only people

Services, devices, workloads, API clients and AI agents authenticate and act. They outnumber people and fail in the same ways.

**Rule:** put human and non-human identities through the same lifecycle discipline: owner, issuance, rotation, revocation, audit.

### Authentication is a moment; access is a continuing decision

A login proves something at one instant. Tokens, sessions and keys carry that proof forward until they expire or are revoked.

**Rule:** for every credential, know how long it lives and how quickly you can kill it.

### Roles, not products

An identity provider product bundles several logical roles (verifier, token issuer, directory, policy). Architecture is about separating and trusting those roles deliberately.
""",
"mech": """
This chapter introduces the mechanics only at the level of architecture layers; Parts II to V take each layer apart.
""",
"flow": """
### One request through the layers

A treasury user at Enterprise One approves a payment. The workforce IdP authenticates her with a passkey (credentials and authentication layer) and issues tokens (federation and token services); the payments API's gateway asks the policy engine whether she may approve this amount (authorization decisions) and enforces the answer (enforcement); the signing keys behind every token sit in an HSM (key and trust custody); and the whole exchange is logged, correlated and watched for anomalies (telemetry and detection). Interactive Figure 1.4 lets you trace this request layer by layer; Chapter 4 follows the same request through Enterprise One's actual components.
""",
"fail": """
### How identity programmes fail

Identity failures are rarely exotic cryptography. They are stale access that nobody revoked, a service account with a password set in 2016, a recovery path weaker than the login, a token that outlived the employee, a signing key in the wrong place. Section {{1.1.3}} shows the incident record; the misconceptions below explain why these failures persist.
""",
"trade": """
### The decisions this book equips you to make

| Decision | Typical options | Where it is treated |
|---|---|---|
| Centralise or federate identity | One IdP · brokered federation · many IdPs | Chapters 4, 17 |
| How strong authentication must be | AAL1–3, phishing-resistant or not | Chapters 5–8 |
| Where tokens and sessions live | Browser · BFF · device-bound | Chapters 10, 14 |
| Which authorization model | RBAC · ABAC · ReBAC · policy engines | Part IV |
| How workloads authenticate | Static secrets · workload identity federation · SPIFFE | Part V |
| How much to build versus buy | Products configured as code · in-house services | Chapters 4, 57 |

Every chapter ends its Trade-offs part with a decision table of this shape: the options, when to choose each, and what each costs.
""",
"sec": """
### The identity attack surface

Attackers target every stage of the identity lifecycle: proofing (synthetic identities), enrollment and recovery (help-desk social engineering), authentication (phishing, MFA fatigue), sessions and tokens (cookie theft), the control plane itself (stolen signing keys, Golden SAML), and non-human credentials (leaked integration tokens). Table 1.1 in Section {{1.1.3}} lists incidents for each. From Chapter 2 onwards every chapter has a Security part with a threat model for its own subject; Part X brings them together in detection and incident response.
""",
"practice": """
### Investigation

Choose one incident from Table 1.1. From public reporting, reconstruct which identity lifecycle stage the attacker exploited first, which credential type was involved (human or non-human), and how long the stolen credential or session remained valid. Identify the part of this book that addresses each failure.

### Architecture challenge

Sketch Enterprise One's identity architecture on one page using the layers of Section {{1.4.1}}: for each layer, name the component (from Section {{1.8.3}}), who owns it, and the single failure that would hurt most. Keep the sketch; you will revise it at the end of Part I and again in Chapter 64.
""",
 },
}
