# Chapter 59 — Review record

**Chapter version reviewed:** 0.1.0 · **Date:** 2026-11-24 · **Status after review:** TECHNICAL REVIEW (self-review); COMPLETE after the independent review below

| Gate | Result | Notes |
|---|---|---|
| 1 Completeness | Pass (Focused) | Spec topics: identity model 59.4.1; SA security 59.4.3; workload identity 59.4.4; EKS, IRSA, Pod Identity 59.4.5; SPIFFE/SPIRE, Istio, Envoy 59.4.6; certificates 59.4.7; External Secrets 59.4.8; mTLS 59.4.6; policy enforcement/admission 59.4.9; Terraform 59.4.10; operations 59.8. |
| 2 Technical accuracy | Pass (self) | C59-01…C59-06 ✔. |
| 3 Standards | Pass | Kubernetes features with versions; Istio 1.32 per C36-01. |
| 4 Diagrams | Pass | Figure 59.0 (ch59-where, CD-6); interactive 59.1 (ch59-pod stepper); Mermaid 59.2 sequence (check.mjs OK; ch59-mmd-1). |
| 5 Implementation | Pass | Lab 42 (12 tests, 1 skipped); Listings 59.1 and 59.2 are the complete YAML files, inserted programmatically. |
| 6 Security | Pass | Table 59.5 threat model. |
| 7 Operations | Pass | Table 59.3; 59.8. |
| 8 Cross-references | Pass | Ch 4, 8, 13–17, 19, 25–27, 29–36, 41–46, 52A, 53–56, 58–60A. |
| 9 Editorial | Pass | Tables 59.1–59.5. |
| 10 Independent review | **Not yet run** | — |

**Gate 11 self-check (editorial rules 2026-11-23)**

| Item | Result |
|---|---|
| Rule 1 — why, problem, predecessors | 59.1.2 static kubeconfigs → long-lived SA secrets → node credentials → --oidc flags, with limits. |
| Rule 1 — use / not | Table 59.4; 59.7.3 When not to use it (five cases). |
| Rule 2 — Where this sits | 59.2.1 Figure 59.0 (CD-6) + paragraph naming C-20, C-22, C-23, C-28, C-21, C-25, C-27, C-01, C-13, C-33, C-38; TB-4; what crosses. |
| Rule 2 — E1 flow before isolation; neighbours say what crosses | 59.5.2 walkthrough across C-33, C-20, SPIRE, C-23, C-21, C-27, C-28, C-01, C-13. |
| Rule 3 — canonical diagrams | CD-6 highlight; Figure 59.2 is a sequence. |
| Rule 4 — complete walkthrough + failure branch | 59.5.2 eleven steps; failure branch (pod without identity) and attack branch (group injection). |
| Rule 4 — flagship | Extends FS-06 (owner Ch 33) and passes through FS-05 (owner Ch 30). |
| Rule 5 — When not to use it; conditional claims | 59.7.3. |
| Rule 5 — belief corrections | Mesh-not-always-required consistent (59.7.3 third bullet); mTLS-not-authorization consistent (59.4.6). |

**Open ◐ items:** None in chapter text.

**Self-review notes:** Pod Identity sequence shows the SDK calling the node agent (no unverified API names).

## Independent review (2026-11-24)

**Reviewer:** independent single agent (did not draft the chapter). **Verdict:** APPROVE WITH MINOR REVISIONS — Critical 0, Major 1; all findings dispositioned below. Pre-review copy: `archive/ch59-v0.1.0-prereview/`. **Status after review: COMPLETE (v1.0.0).**

Gates 1–11 re-run: all pass after the fixes below. Gate 11: Rule 1 (59.1 many identities, one cluster; static kubeconfigs, long-lived SA tokens and webhook-only policy as predecessors; Table 59.4; 59.7.3); Rule 2 (NN.2.1 Where this sits with Figure 59.0 built by `where()` on CD-6; neighbours named by C-/TB-/AF-/AZ- IDs, all verified against ENTERPRISE_ONE; AP-xx used only as principles; metadata matches the text); Rule 3 (only the canonical highlight depicts architecture; other figures are sequences, timelines or comparisons); Rule 4 (59.5.2 payments-api from commit to call (eleven steps; FS-06 extended, FS-05 at step 8); failure branch (pod without identity) and attack branch (group injection)); Rule 5 (When not to use it, at least three cases with alternatives; claims conditional). Ten-part structure present (NN.1–NN.10, five mental models each ending in a rule). Illustrative values labelled; no realistic-looking credentials; code and Terraform/YAML labelled teaching or illustrative, not production-ready.

| # | Finding | Disposition |
|---|---|---|
| 1 | **Major** — Listing 59.1 maps `username.expression: "'oidc:' + claims.email"` without referencing `claims.email_verified`; the Kubernetes documentation (re-fetched) requires `claims.email_verified` in the username expression, an extra mapping or a claim validation rule in that case, so the API server would reject the configuration. **Fixed**: claim validation rule `!has(claims.email_verified) \|\| claims.email_verified == true` (the documented semantics, written with `has()` because cel-python lacks optional syntax) in the lab file and the listing; explanatory paragraph added (the IdP may not emit the claim; email must be IdP-controlled; `oid` is the UID); new Lab 42 test `test_unverified_email_refused` (13 tests, 1 skipped). Pre-change files archived. | fixed |
| 2 | Minor — investigation 59.10.3 named no incident (it asked the reader to find one). **Fixed**: replaced with a verified, sourced case, IngressNightmare CVE-2025-1974 (Kubernetes blog, 24 March 2025: CVSS 9.8, exploitable from the Pod network, ingress-nginx can read all Secrets cluster-wide, fixed in v1.12.1/v1.11.5, mitigation by disabling the admission webhook), with questions on service-account RBAC, VAP versus webhook, audit-log detection and descendant rotation. | fixed |
| 3 | Nit — ClusterSPIFFEID selector written as `tier: prod`; the manifests use `enterprise-one.example/tier: prod`. **Fixed**. YAML header comment named `src/authn.py`; the file is `src/reference.py`. **Fixed** (lab and listing). | fixed |
| 4 | Spot-checks ✔: structured authentication stable since v1.34, first available v1.29, 64 authenticators, MatchAny rule (kubernetes.io); pod certificates GA in v1.37, 24 h / 91 days, no core signer (Kubernetes blog, 28 Aug 2026); VAP GA in 1.30. | accepted with note |

Checks after the fixes: `python3 publication/html/build.py` OK; runpage 0 errors on ch53–ch60a and canonical.html; balanced `<div>` on all 68 site pages; canonical.py and mmdfigs.py `--check` clean; tools/listing.py OK (Python listings); YAML/HCL listings 58.1, 59.1 and 59.2 diffed by hand against their lab files (verbatim); Mermaid check OK (Chapters 55, 59); headless-Chrome screenshots of ch54, ch55, ch58, ch60 and canonical.html (CD-6) inspected. Labs re-run: 35 (11), 43 (15), 44 (12), 45 (19), 41 (12), 42 (13, 1 skipped) — all pass; fixtures synthetic (3,332 records, all `_synthetic`); no private keys in the tree outside `.generated/`. Deferred to pending items: CROSS_REFERENCES §3 entries (book-wide Phase 6 item).

## Local validation finding (2026-11-24, v1.0.1)

| # | Finding | Disposition |
|---|---|---|
| LV05-1 | **Major.** On a real kube-apiserver (Kubernetes v1.37.0, kind; author's machine, LOCAL_VALIDATION LV-05) Listing 59.1 was refused at startup: `jwt[0].claimMappings.groups.expression ... compilation failed: expression of type 'any' cannot be range of a comprehension (must be list, map, or dynamic)`. Claim values are typed `any` in the API server's CEL environment. cel-python (Lab 42's evaluator) does not type-check, so the lab and both reviews missed it. | **Fixed:** `dyn(claims.groups).map(g, 'oidc:' + g)` in the lab file and the verbatim listing, a YAML comment, and one sentence in §59 prose explaining why and how it was found. Lab 42 tests pass. v1.0.0 archived in `archive/ch59-v1.0.0-pre-lv05/`. Re-run of LV-05 on Kubernetes v1.37.0: **9 passed, 0 failed** (2026-11-24) — the API server loads Listing 59.1 and accepts/refuses all seven tokens as the chapter describes. |
