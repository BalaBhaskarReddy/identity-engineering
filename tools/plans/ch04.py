PLAN = {
 "file": "chapters/part-01-foundations/ch04-identity-architecture-and-ecosystem.md",
 "ch": "4", "version": "0.3.0", "status": "TECHNICAL REVIEW",
 "front": ["4.1", "4.2"], "back": ["4.19", "4.20", "4.21"],
 "parts": [
  ["4.3", "4.4"],
  ["NEW:found", "4.5"],
  ["NEW:models"],
  ["4.6=", "4.7:intro", "4.7.1", "4.7.3", "4.8:intro", "4.8.1"],
  ["4.7.2", "4.8.2"],
  ["4.13", "4.8.3", "4.15"],
  ["4.14", "4.16"],
  ["4.9", "4.12"],
  ["4.10="],
  ["4.11", "4.17", "NEW:practice", "4.18"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 2** — the five functions of the access chain; this chapter assigns them to components.
- **Chapter 3** — identity types and the planes that issue them.
- **Chapter 4A** (read alongside) — keys and signatures, which every trust relationship here depends on.
""",
"models": """
### Roles, not products

A product such as Entra ID or Keycloak plays several logical roles at once: verifier, IdP, authorization server, directory, policy administration point. Reasoning about roles shows what a product failure or misconfiguration actually breaks.

**Rule:** draw the architecture in roles first and map products onto it second.

### Trust is a directed graph with keys on the edges

Every "A trusts B" is concretely "A accepts something signed by a key B controls". Following the keys shows how a single compromise propagates.

**Rule:** for every trust edge, name the key, where it lives and how fast it can be rotated.

### Decide in the control plane, enforce in the data plane

Policy decision points decide; enforcement points apply decisions on every request, often long after the decision was made.

**Rule:** keep enforcement close to the resource and decisions short-lived.

### Design for bounded failure

Identity components fail — outages, bad configuration, stolen keys. Good architecture limits how far each failure spreads.

**Rule:** for each component, know its blast radius and the failure domain that contains it (Figure 4.4).
""",
"practice": """
### Investigation

Read the US Cyber Safety Review Board's 2024 report on the Storm-0558 compromise of a Microsoft signing key. Map the attack onto this chapter's roles and trust graph: which key, which trust edges it was accepted on, and which design rule in Section {{4.3}} would have bounded the damage.

### Architecture challenge

Enterprise One plans to replace its Keycloak customer IdP (C-03) with a managed service without downtime for 4 million customers. Using the roles and trust relationships of this chapter, design the migration: which roles move first, how relying parties are moved, how signing keys are trusted across both issuers during the transition, and how you would roll back.
""",
 },
}
