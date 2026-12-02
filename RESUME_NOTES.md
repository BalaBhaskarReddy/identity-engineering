# Resume notes — 2026-11-13 (evening)

Part II is in progress. The author asked for no parallel agents and minimal usage.
- Chapter 5 v0.1.0 (Focused): TECHNICAL REVIEW.
- Chapter 6 v0.1.0 (Focused) and Lab 02 (Python, 10 tests): TECHNICAL REVIEW.

Next, in order:
- Chapter 7: done (v0.1.0, Lab 03, 8 tests).
- Chapter 8: done (v0.1.0, Lab 04, 14 tests; L3 feature details ◐ per register C8-03).
- Chapter 9: done (v0.1.0, 3 interactive figures + Mermaid; ◐ items in register C9-01..06).
- Chapter 10: done (v0.1.0, retitled "...After Login"; Lab 09, 14 tests; ◐ items C10-06).
- Chapter 11: done (v0.1.0; facts from research report; ◐ items C11-02/03/04/12). Part II drafted.
- Chapter 12 (SAML 2.0): done 2026-11-21 (v0.1.0, Lab 07, 15 tests). Published 2026-11-21 (artifact 1795236851-abd2). The artifact is PUBLIC by the author's choice; republish with shared_live=public and artifact_title='Identity Engineering'. The author will also host the site on GitHub Pages. Next: Chapter 12A (JWT and JOSE).

Pending:
- Independent reviews of Chapters 5–11 are deferred until the author asks.
- Chapter 4 is blocked on the author running the Lab 01 compose path.
- The extended research run was unavailable for lack of usage; Part II facts are verified with targeted searches and recorded in RESEARCH_REGISTER §2.8.

The artifact is at version 1795504385-11d6 (public; see the latest dated section below).


## 2026-11-21 — ten-part restructure
- Author adopted the ten-part philosophy (EDITORIAL_GUIDELINES §3) for all books; all chapters 1–12 restructured; pre-restructure versions in archive/. New chapters must be written in this structure from the start.
- Tools: tools/restructure.py (plans in tools/plans/), tools/fix_numbering.py, tools/section-map.json. The cross-file reference rewrite has ALREADY been applied (tools/.refs-rewritten) — do not run it again.
- Chapters 1, 2, 3, 4A were COMPLETE; now TECHNICAL REVIEW pending a delta review of the new parts.
- Author asked to stop new chapters (12A deferred) until further notice. (Superseded: author later asked for Part III to be completed — done 2026-11-21, see below.)


## 2026-11-21 — Part III drafted (Chapters 12A–20)
- Chapters 12A, 13, 14, 15, 16, 17, 18, 19, 20 drafted v0.1.0 (TECHNICAL REVIEW, Focused; 18 and 19 shorter), ten-part structure, single agent.
- Labs (all Python, recorded deviations, all passing): 38 JOSE (20 tests), 05 OAuth core + hardening (27), 50 token exchange/chaining (16), 06 OIDC RP (16), 08 broker (13), 49 Kerberos/LDAP teaching model (12), 46 SCIM + JML (16; Ch 41 to extend), 31 OpenID Federation (11). Lab 18 is introduced inside Lab 05 (Private Key JWT); Ch 34 should extend it.
- New tooling: publication/html/figures/src/figgen.py (stepper and cards generators) + part3_figs.py (all Part III interactive figure data; run `python3 publication/html/figures/src/part3_figs.py chNN`); tools/listing.py inserts `@@LISTING path :: first line @@` markers and verifies listings are verbatim.
- Records: register C12A-01..C20-03; bibliography, glossary, acronyms, catalogue refreshed; review records chNN-review.md for each chapter.
- Published as artifact version 1795242606-a38f (public).

Next steps:
- Independent reviews of Part III (and the deferred ones for Chapters 5–12) when the author asks.
- Re-verify ◐ items listed in each chNN-review.md and register rows C12A-02, C13-02, C14-01/02, C15-04, C16-01, C17-01, C18-05, C19-03, C20-03.
- CROSS_REFERENCES.md and TABLE_OF_CONTENTS.md were not updated for Part III cross-references (pending).
- Part IV (Chapter 21 onward) not started.


## 2026-11-21 — independent reviews of Chapters 1–20 (single agent)
- All 22 chapter files reviewed. Chapters 1, 2, 3, 4A: delta reviews of the ten-part restructure (appended to their existing chNN-independent-review.md). Chapter 4: full review appended. Chapters 5–20 (incl. 12A): first independent reviews in new chNN-independent-review.md files. Dispositions appended to every chNN-review.md.
- Verdicts: all APPROVE WITH MINOR REVISIONS; no Critical or Major findings; all Minor findings fixed. Status: 21 chapters COMPLETE (1, 2, 3, 4A, 5–12, 12A, 13–20); Chapter 4 stays TECHNICAL REVIEW until the author runs the Lab 01 Docker Compose path.
- Versions: Ch 1 0.4.1; Ch 2, 3, 4, 4A 0.3.1; Ch 5–8, 10–12 0.2.1; Ch 9 0.2.2; Ch 12A–20 0.1.1. Pre-review copies in archive/chNN-v<old>-prereview/ (Ch 9 also archive/ch09-v0.2.1-prefix/).
- Factual corrections from the ◐ pass: composite ML-DSA is RFC 10073 (Nov 2026); SCIM events = RFC 9967 and device schema = RFC 9944 (May 2026); RFC 6265bis still a draft in the RFC Editor queue; FIDO Alliance formed July 2012; FIDO biometric BioLevel thresholds; logout tokens require `exp`; RFC 10070 does not recommend rejecting untyped client assertions and its sole-audience MUST is for client authentication only; FAL definitions per SP 800-63C-4; FAPI 2.0 SP excludes public clients and refresh rotation; RFC 8414 issuer rule; unverified AMLA RTS quotation removed.
- Code changes (behaviour): Lab 06 now rejects logout tokens without a valid `exp`. Comment/README only: Lab 05 typed-assertion policy. Generators: ch03_types.py, ch04_data.py, ch05_data.py (stale section/table references); figures regenerated. ch01-timeline.html note fixed by hand (no generator).
- Cross-cutting conventions recorded: new restructure tables left uncaptioned → Phase 6 renumbering (D3-06); AZ-13 is workforce payment approval only — customer payment step-up is AF-05.
- Remaining ◐ (all peripheral, listed in each review): FIPS 206 draft status; iOS/Windows platform API notes (Ch 9); DBSC macOS version (Ch 10); ISO/IEC 25456, ETSI deadline, AMLA RTS wording (Ch 11); JWT header-size limits (Ch 12A); refresh grace periods (Ch 13); NTLMv1 details and proxy KCD (Ch 18); FAPI Attacker Model/Message Signing scope and a few historical items (Ch 20); OIDC4IDA Final month (Ch 16); bibliography report URLs (Ch 1).
- Published as artifact version 1795264233-1b44 (public).

Next steps:
- Author: run the Lab 01 compose path; then Chapter 4 can be marked COMPLETE without further review.
- Optional follow-ups: a Lab 06 regression test for logout tokens without `exp`; Phase 6 table/figure renumbering; CROSS_REFERENCES.md and TABLE_OF_CONTENTS.md for Part III (still pending from drafting).
- Part IV (Chapter 21 onward) not started.


## 2026-11-23 — Part IV drafted (Chapters 21–28, single agent)
- Chapters 21–28 drafted v0.1.0 (TECHNICAL REVIEW, Focused, ten-part); self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing; recorded deviations in each README and LAB_STRATEGY): 10 RBAC teaching engine (14 tests); 11 ABAC with real OPA v1.22.4 (13 Rego + 9 Python); 12 ReBAC with the real OpenFGA engine via `fga model test` 0.9.0 (6 model tests / 15 checks + 5 Python incl. a labelled consistency-token teaching model); 13 OPA/Rego with signed bundles (12 Rego at 100% coverage + 9 Python); 14 Cedar via cedarpy 4.12.2 (9; shared 14-case decision table with Lab 13); 15 AuthZEN-shaped decision service, Cedar primary + OPA shadow, PEP fail modes (14).
- Engines: `labs/_engines/fetch.sh` installs pinned OPA, OpenFGA CLI and cedarpy into ~/.cache/identity-engineering/bin (outside the repo). Run `make tools` in any Part IV lab first.
- Figures: publication/html/figures/src/part4_figs.py (ch21–ch28; one interactive each) + 7 Mermaid. figgen.cards now honours custom tag labels (ch17-topologies regenerated).
- Records: register C21-01..C28-05; bibliography, glossary, acronyms, catalogue (§2.12 engines, SP 800-162/205, XACML, GNAP, UMA, transaction-tokens -11).
- Published as artifact version 1795425046-10fe (public).
- Remaining ◐ (peripheral; listed per chapter review): INCITS 359 function semantics; Zanzibar internals; OPA status/discovery/partial evaluation; XACML profiles and combining-algorithm list; Topaz; UMA 2.0 Recommendation month; FAPI grant management; Biscuit; SP 800-178 date.
- Next: independent reviews of Chapters 21–28 when the author asks; Part V (Chapter 29) not started.

## 2026-11-23 — independent reviews of Part IV (single agent, done)
- Batch 1 done: Chapters 21–24 APPROVE WITH MINOR REVISIONS, minors applied, COMPLETE at v0.1.1; pre-review copies in archive/chNN-v0.1.0-prereview/ (Ch 22 also the Lab 10 source, Ch 23 the Lab 11 PEP).
- Key corrections: INCITS 359 DeassignUser leaves active sessions to the implementation; XACML obligations predate 3.0 and PEP/PDP come from RFC 2753; OpenFGA origin per CNCF; Lab 10 refused hierarchy edits no longer persist.
- Batch 1 published as artifact version 1795426258-5c7b.
- Batch 2 done: Chapters 25, 27, 28 APPROVE WITH MINOR REVISIONS, 26 APPROVE; all COMPLETE at v0.1.1. Corrections: Cedar template-linked policies follow template edits; XACML Indeterminate cells of Figure 25.2; CAEP 1.0 has no grant-revocation event (Ch 28 now uses an Enterprise One-defined SSF event + CAEP session-revoked); Lab 15 PEP rejects non-object PDP responses (15 tests). Ch 23 §23.3.3 amended after the Ch 26 review.
- Part IV fully reviewed: Chapters 21–28 COMPLETE v0.1.1. Published as artifact version 1795426655-24b5 (public).
- Remaining ◐ in Part IV: only OPA 1.0 release month (register C23-04; not stated in any chapter).
- Next: Part V (Chapter 29) not started; Phase 6 renumbering and CROSS_REFERENCES/TOC updates for Parts III–IV still pending.

## 2026-11-23 — Part V drafted (Chapters 29–36 incl. 31A, single agent)
- All nine chapters v0.1.0, TECHNICAL REVIEW, ten-part; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): 20 CA/CRL/OCSP (11), 19 mTLS (10), 36 device identity with real swtpm/tpm2-tools/tpm2-openssl/FreeRADIUS/eapol_test (12), 21 SPIRE teaching model (11; real SO_PEERCRED attestation, py-spiffe validation), 23 SVID mTLS + Txn-Tokens (11), 22 Terraform EKS Pod Identity/IRSA/GitHub OIDC with hcl2 checks (9, 1 skipped without terraform), 17 client credentials over HTTPS (11), 18 Private Key JWT rotation extending Lab 05 (7), 25 rotation with overlap (9), 24 Istio manifests + teaching model (12). Deviations recorded in each README and in LAB_STRATEGY "Recorded deviations".
- Figures: publication/html/figures/src/part5_figs.py (ch29–ch36, one interactive each; run `python3 publication/html/figures/src/part5_figs.py chNN`) + 10 Mermaid.
- ADR-003 accepted (single production trust domain, nested SPIRE servers). Chapter 36 records the sidecar-vs-ambient choice in text; ADR-012 not yet written.
- Records: register §2.9 (C29-01…C36-05), bibliography, glossary, acronyms, catalogue (RFC 9773 ARI and RFC 9711 EAT resolved; WIMSE -09; SPIRE, Istio, Txn-Token rows).
- Published as artifact versions 1795428983-9a47 (29–31), 1795430105-cc15 (31A–33) and 1795431128-ac0d (34–36; public).
- Environment notes: github.com release downloads, proxy.golang.org and releases.hashicorp.com are blocked; pip, npm and apt (after `apt-get update`) work. Lab 36 needs `apt-get install swtpm swtpm-tools tpm2-tools tpm2-openssl freeradius eapoltest` (IE_LAB36=1 make tools). The authoring records helper lives outside the repo (/tmp/ierec/records.py) and is not needed to resume.
- Remaining ◐ (peripheral; listed per chapter review): SPIRE 1.16.0 release date; ESO current maturity/versions; OpenBao 2.7 date; IRSA/Pod Identity launch years; EAT claim names; RFC 5758 §3.2 wording; Envoy/Istio/Vault origin years; DigiNotar bankruptcy month; RFC 9421/BeyondProd dates.
- Next: independent reviews of Chapters 29–36 when the author asks; Part VI (Chapter 37) not started; closure of lab deviations when SPIRE/terraform/Istio/Keycloak can run (see LAB_STRATEGY).

## 2026-11-23 — quality upgrade phase 1 (editorial rules, canonical diagrams, Mermaid figures; single agent)
- **Editorial rules** adopted by the author: EDITORIAL_GUIDELINES §3A (v0.3.0; old copy archive/EDITORIAL_GUIDELINES-pre-rules-2026-11-23.md) and QUALITY_CHECKLIST Gate 11 (v0.2.0). Operational requirements: NN.2.1 "Where this sits" (canonical highlight, Figure NN.0, + one paragraph of neighbours by C-/TB-/AF-/AZ- IDs); NN.5 complete numbered walkthrough + failure branch; NN.7 ends with "When not to use it"; flagship scenarios FS-01…FS-10 and mandatory belief corrections with owner chapters (tables in §3A.4 and §3A.5). Retrofitted chapters add `editorial_rules: 2026-11-23` to their metadata.
- **Canonical diagrams** (publication/html/figures/src/canonical.py; renderer diagram.py; runtime `Book.graphFig` in assets/book.js, styles `.gf-*` in book.css). CD-1 ecosystem (37 nodes), CD-2 human lifecycle (26), CD-3 authentication (15), CD-4 federation (20 since 2026-11-23: wallet branch EXTISS, WALLET, C-36, TLIST), CD-5 authorization (16), CD-6 machine identity (19), CD-7 Zero Trust (12), CD-8 platform (40), CD-9 attack surface (28). Outputs: figures/canon-cdN.html, diagrams/canonical/CD-N.svg (print), reference page site/canonical.html built from appendices/canonical-diagrams.md (build.py "Reference" nav entry).
  - **How to add a chapter's "Where this sits" figure (one line):** in canonical.py, section "Chapter Where this sits figures", add
    `where("chNN-where", "NN.0", "CD-k", [node IDs...], "Where <topic> sits in the <diagram>", notes={"C-xx": "chapter-specific note"})`;
    list IDs with `python3 publication/html/figures/src/canonical.py --list CD-k`; run `python3 publication/html/figures/src/canonical.py` (and `--check`); then in the chapter's NN.2.1 put `<!-- html-figure: chNN-where -->`, a `<!-- static-only -->` block with `![...](../../diagrams/canonical/CD-k.svg)` (print), and the caption `*Figure NN.0 — ... (CD-k).*`. Edges between two highlighted nodes highlight automatically; pass `edges=["A>B"]` for others. Missing component? Add it to the diagram in canonical.py (and ENTERPRISE_ONE §13), never a local copy.
  - All registered variants are placed (phase 2: ch01–ch28 incl. ch04a, ch12a).
- **Mermaid figure pipeline** (HTML edition only; Mermaid remains the print source and the single source of truth):
  1. `MMD_NODE_MODULES=/tmp/mmd/node_modules node publication/html/figures/src/mmd_extract.mjs` (needs `npm i mermaid jsdom` in /tmp/mmd; parses with Mermaid's own parser, lays out flowcharts with dagre) → figures/src/mermaid_figs.json (committed).
  2. `python3 publication/html/figures/src/mmdfigs.py` renders figures/chNN-mmd-K.html (K = block index in the chapter) and inserts `<!-- html-figure: chNN-mmd-K -->` after any block lacking one; `--check` reports stale or missing figures (QUALITY_CHECKLIST Gate 4). Per-figure layout: figures/src/mmd_layout.json (dagre options; `place` hand coordinates; `sides`/`routes`/`labels`/`text` per edge "FROM>TO"; `curves`). Hand-placed: ch01-mmd-3, ch03-mmd-1, ch04-mmd-1, ch13-mmd-1, ch21/25/29-mmd-1. The Chapter 13 state diagram is hand-authored in mmdfigs.py (STATE_FIGS).
  3. Figures keep the Mermaid figure's number (badge from the caption line after the block); the caption stays in the chapter. The three earlier hand-made figures (ch01-timeline, ch01-layers, ch03-classify) are unchanged.
  - After editing any Mermaid block: re-run steps 1 and 2, rebuild, check the page.
- Chapter 1 v0.4.2: Section 1.2.3 (now 1.2.4 after the phase-2 renumbering) lists the nine canonical diagrams (status unchanged; v0.4.1 archived). Mermaid sources of Figures 31A.1 and 34.1: `#` written as `#35;` (Mermaid treats `#` as a comment start in sequence messages).
- Published as artifact version 1795438947-116d (public; adds canonical.html).
- **Next:** phase 2 — retrofit Chapters 1–28 to the five rules (Where this sits figures via `where()`, walkthroughs, When not to use it) and review the parked Chapter 4; phase 3 — independent review of Part V (29–36 incl. 31A) and its retrofit. Phase 6 numbering: Figure NN.0 is reserved for "Where this sits", so existing numbers do not change.

## 2026-11-23 — quality upgrade phase 2 (rules retrofit of Chapters 1–28; single agent) — DONE
- Helper scripts used (outside the repo, not needed to resume): /tmp/ret/apply.py (archive, renumber NN.2.k, insert NN.2.1 Where this sits, append NN.7 When not to use it, bump version, register `where()`), /tmp/ret/review.py, /tmp/ret/prog.py, /tmp/ret/divcheck.py.
- Batch 1 done: Chapters 1 (0.5.0), 2, 3, 4, 4A (0.4.0). Chapter 4 fully reviewed 2026-11-23 (approve with minor revisions); compose path still not runnable here. Published 1795440169-b3ff.
- batch 2 (Chapters 5–9) done; published 1795440647-92db.
- batch 3 (Chapters 10, 11, 12, 12A, 13) done; published 1795441086-7df0.
- batch 4 (Chapters 14–18) done; published 1795441461-7433.
- batch 5 (Chapters 19–23) done; published 1795441823-8be7.
- batch 6 (Chapters 24–28) done; published 1795442196-6f03.
- **Result:** all 30 chapter files 1–28 (incl. 4A, 12A) carry `editorial_rules: 2026-11-23`: NN.2.1 Where this sits (Figure NN.0; 30 `where()` lines in canonical.py; former NN.2.x renumbered +1, references fixed by hand), a complete numbered walkthrough with failure branch in NN.5, and NN.7 "When not to use it". Flagships written: FS-02 §8.5.3, FS-09 §10.5.3, FS-04 §14.5.3, FS-03 §17.5.3, FS-01 §19.5.3, FS-08 §19.5.4, FS-07 §27.5.3, FS-10 §28.5.3 (FS-05 Ch 30 and FS-06 Ch 33 are phase 3). Belief corrections placed: passkeys-not-magic (8; also 6, 11), JWT-vs-opaque (12A; noted 13, 15), RBAC-not-obsolete (22), ABAC-not-always-simpler (23), agent-not-a-service-account (28; owner 52), OAuth-not-universal-for-machines (noted 13; owner 34). Each chNN-review.md has a "Rules retrofit (2026-11-23)" section; pre-retrofit copies in archive/chNN-v<old>-rules/. Versions: Ch 1 0.5.0; 2, 3, 4, 4A, 5–12 0.4.0/0.3.0 (minor bump); 12A–28 0.2.0. RESEARCH_REGISTER §2.10 (RR-01 KBA, RR-02 MS-SFU, RR-03 OpenFGA consistency — a correction to Ch 24).
- Consistency fixes made while retrofitting: payments APIs introspect (Ch 12A walkthrough moved to the accounts API); leaver objectives 1 min (CAEP receivers) vs 15 min (all sessions and tokens) both stated in FS-08; Ch 12A.8.1 now says services re-validate signature and audience. Pre-rules architecture pictures kept but captioned against the canonical view: Figures 1.5, 4.2, 13.1, 19.1, 23.1.
- Not done in phase 2: CROSS_REFERENCES.md §3 entries for the new cross-references (Phase 6, recorded as R4C-06); TABLE_OF_CONTENTS untouched.
- **Next: phase 3** — independent review of Part V (Chapters 29–36 incl. 31A) and their rules retrofit (Where this sits mostly CD-6; FS-05 owner Ch 30, FS-06 owner Ch 33; mandatory corrections: OAuth-not-universal-for-machines Ch 34 (also 29, 30), mTLS-does-not-solve-authorization Ch 31 (also 30, 36), mesh-not-always-required Ch 36, agent-not-a-service-account also Ch 29). Same helper approach; do not run tools/restructure.py --rewrite-refs.

## 2026-11-23 — quality upgrade phase 3 (Part V independent review + rules retrofit; single agent) — DONE
- Chapters 29, 30, 31, 31A, 32, 33, 34, 35, 36: independent reviews in `chapters/part-05-machine-identity/chNN-independent-review.md`; dispositions and "Rules retrofit (2026-11-23)" sections appended to each chNN-review.md; pre-review copies in `archive/chNN-v0.1.0-prereview/`. All **COMPLETE v0.2.0** with `independent_review: "passed 2026-11-23"` and `editorial_rules: 2026-11-23`.
- Verdicts: all APPROVE WITH MINOR REVISIONS; one Major (Ch 31 Figure 31.1: services issuing CA had pathLenConstraint 0 although SPIRE's root and nested servers are CAs below it — now 2; fix verified). Factual corrections from the ◐ pass: OpenBao 2.7.0 = 23 Sep 2026 (not November); SCEP "two decades" removed; SPIFFE start year removed (CNCF sandbox Mar 2018 used); Roles Anywhere certificates only from the dedicated CA (Ch 33); partner certificates from the partner's own CA in a separate trust store (Ch 34; no "partner CA" in Enterprise One's PKI); Figure 32.1 identifier (C-14 → service catalogue LF-06); AZ-10 → AZ-02 (Ch 34). All other ◐ verified; register §2.11 (RV-01…RV-27). No ◐ remains in Part V chapter text.
- Retrofit: Where this sits — CD-6 for 29–35 (incl. 31A), CD-5 for 36 (CD-6 does not depict the mesh); `where()` lines ch29…ch36 in canonical.py (39 variants). Flagships written: **FS-05 §30.5.3**, **FS-06 §33.5.3**; FS-05 extended in §31.5.3 (PKI beneath the hop), §32.5.3 (issuance), §36.5.3 (proxies). Belief corrections: mTLS-not-authorization (owner 31; 30, 36), OAuth-not-universal (owner 34; 29, 30), mesh-not-always-required (owner 36), agent-not-a-service-account (29). N.5 prose before→after: 29 280→1033, 30 71→956, 31 218→909, 31A 134→884, 32 140→759, 33 83→848, 34 76→828, 35 131→717, 36 113→694.
- Mermaid edits: Figures 31.1 and 32.1 (re-extracted with mmd_extract.mjs, mmdfigs.py regenerated; `--check` up to date, 47 blocks).
- Labs: 17 (11), 18 (7), 19 (10), 20 (11), 21 (11), 22 (9, 1 skipped: no terraform), 23 (11), 24 (12), 25 (9), 36 (12, real swtpm/tpm2-tools/tpm2-openssl/FreeRADIUS/eapol_test) — all pass; no lab code changed.
- Published: 1795443428-3518 (29–31, also ch01/ch04 pages rebuilt from phase-2 sources), 1795443839-8e48 (31A–33), 1795444291-f06a (34–36). Only changed pages were sent (patch mode keeps the rest).
- Helper scripts (outside the repo, not needed to resume): /tmp/ret3/where.py (insert NN.2.1 + renumber), wblock.py (static block from a where() line), n5words.py, divcheck.py.
- **Next: Part VI (Chapter 37 onward) not started.** Open: ADR-012 (sidecar vs ambient; decision recorded in Table 36.3); Phase 6 renumbering/CROSS_REFERENCES/TOC; Chapter 4 parked (below).

## 2026-11-23 — Part VI drafted (Chapters 37–40A, single agent)
- v0.1.0 TECHNICAL REVIEW, written with the editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): 26 IAP (10), 27 PE/PA/PEP with OPA (8 Rego + 10), 28 device-aware OPA policy (8 Rego + 8), 29 session re-evaluation (8), 30 mesh/NetworkPolicy generator on Lab 24's model (7), 39 SSF transmitter/receiver over TLS (13).
- Figures: publication/html/figures/src/part6_figs.py (ch37…ch40a) + Mermaid 37.1, 39.1, 40.1, 40A.1; where() lines ch37…ch40a (CD-7; CD-2 for 40A). Register §2.12. Records helper outside the repo: /tmp/ierec6/rec.py (not needed to resume).
- Published 1795449015-215e (all pages).

## 2026-11-23 — Part VII drafted (Chapters 41–44, single agent) — Parts VI–VII drafted
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): Lab 46 extended (`src/lifecycle.py`, 25 tests); Lab 47 JIT PAM (9); Lab 49 extended with a **real OpenLDAP slapd 2.6.10** (`src/directory.py`, 20 tests; `make tools` apt-installs slapd/ldap-utils and pip-installs ldap3 2.9.1; skipped if slapd absent).
- Figures: publication/html/figures/src/part7_figs.py (ch41…ch44) + Mermaid 41.1, 42.1, 44.1; where() lines ch41…ch44 (CD-2 for 41–42, CD-8 for 43–44); 48 variants. mmd_layout.json now sets rankdir TB for ch37/39/41/42/44-mmd-1.
- Records: register §2.12 (Part VI) and §2.13 (Part VII); bibliography, glossary, acronyms, catalogue, LAB_STRATEGY deviations, ENTERPRISE_ONE §13 (C-19 SSH gateway).
- Open ◐: C39-01 (SDP single packet authorization), C40A-05 (RISC expansion differs between BIBLIOGRAPHY and ACRONYMS — records only), C42-04 (Sarbanes–Oxley wording), Ch 44 AD replication-rights/AdminSDHolder statements (prior knowledge).
- Published 1795450210-b75a (public; all pages).
- **Next:** independent review of Chapters 37–44 (incl. 40A); then Parts VIII–IX (Chapter 45 onward). Phase 6 renumbering and CROSS_REFERENCES/TOC still pending.

## 2026-11-23 — Part IX drafted (Chapters 49–52A, single agent) — Parts VIII–IX drafted
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): 32 DID resolution + SD-JWT VC with the real `sd-jwt` 0.10.4 library, OpenID4VCI/VP shapes, Token Status List (13); 33 agent registry + attestation-gated SVIDs on Lab 21's model (8); 34 delegation on Lab 50's AS + consent + tool gateway (10); 40 real MCP Python SDK 2.3.0 server as OAuth RS + gateway/CIMD/ID-JAG checks (14). `labs/_engines/fetch.sh` now pip-installs sd-jwt and mcp. Ch 51 exercises.
- Figures: publication/html/figures/src/part9_figs.py (ch49–ch52a) + Mermaid 50.1, 52A.1; where() ch49/ch50 (CD-4), ch51 (CD-3), ch52 (CD-1), ch52a (CD-5) — 57 variants. **CD-4 extended** with the wallet branch (EXTISS, WALLET, C-36, TLIST; ENTERPRISE_ONE §13; appendix text updated).
- Belief corrections placed: decentralized-identity-does-not-eliminate-trust (owner 49, also 50); agent-not-a-service-account (owner 52). FS-10 extended in 52.5.3 and 52A.5.3.
- Register §2.15 (Part VIII) and §2.16 (Part IX). Open ◐: C46-05 Apple AASA path; C49-05 did:key version; DID Resolution maturity; C50-08 ARF v3.0.0/CIR 2025/848 (secondary); 18013-5 2nd edition year; C51-01 GDPR Art 4(5)/5(1)(c)/9(1) not re-fetched; C52A-01 Mcp-Name header (SDK behaviour).
- Published **1795454903-1eae** (public; all site pages + assets).
- **Next:** independent review of Chapters 45–52A (incl. 52A); then Parts X–XI (Chapter 53 onward). Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–IX; ADR-012.

## 2026-11-24 — Part X drafted (Chapters 53–56, single agent)
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- One synthetic incident, **Halyard**, runs through Part X: fictional subsidiary Halden Payments (AD FS + push MFA, federated into C-06; ENTERPRISE_ONE §13). Fixtures: `labs/lab-44-identity-telemetry/fixtures/generate.py` (seeded; every record `_synthetic`); regenerate with `make fixtures` in Lab 44, then rerun Lab 35.
- Labs (all passing): 44 telemetry (real OpenTelemetry SDK 1.45.2; 12), 35 ITDR rules ITDR-01…08 + correlation + CAEP/RISC (11), 43 in-process attack range reusing Labs 05/07/22/35/38 (15), 45 key-compromise drill part one (11). `labs/_engines/fetch.sh` now pins opentelemetry-sdk 1.45.2, cel-python 0.5.0 and cryptography 50.0.1 (ML-KEM/ML-DSA via bundled OpenSSL 4.0.2).
- Figures: publication/html/figures/src/part10_figs.py (7 interactive) + Mermaid 55.2 (ch55-mmd-1). where() ch53/ch55 (CD-8), ch54/ch56 (CD-9) — 61 variants. Note: mmdfigs.py inserts the `html-figure` directive directly after the closing fence; put it there yourself to avoid duplicates.
- Register §2.18. Records helper outside the repo: /tmp/ie10/ (rec.py, review.py; not needed to resume).
- Published **1795493690-8e35** (public; all site pages + assets).
- Forward references to fix if Chapter 60 numbering changes: 56 cites Sections 60.4.6 (scheduled rotation) and 60.4.10 (break-glass).

## 2026-11-24 — Part XI drafted (Chapters 57–60A, single agent) — Parts X–XI drafted
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): 41 PQC workbench with real ML-KEM-768/ML-DSA (cryptography 50.0.1 bundles OpenSSL 4.0.2; system OpenSSL 3.0.13 has no ML-KEM, so the RFC 10024 handshake is a byte-exact model; 12); 42 reference architecture as code (structured authentication evaluated with cel-python 0.5.0, VAP, SPIRE/Istio/ESO/cert-manager manifests, Terraform for Pod Identity + Google WIF + Entra FIC; invariants RA-01…RA-24; 12, 1 skipped); 45 part two `operations.py` (+8; 19 total). Lab 43's AiTM blob split fixed (was flaky).
- **CD-6 extended** with node OCLOUD (Other clouds) and edge ledger → OCLOUD (ENTERPRISE_ONE §13; appendices/canonical-diagrams.md). where() ch57/ch60/ch60a (CD-8), ch58/ch59 (CD-6) — 66 variants.
- ADRs written and accepted: ADR-004, ADR-010, ADR-019, ADR-020 (adr/). ENTERPRISE_ONE §12 items closed (broker placement, IGA/PAM/SIEM sourcing, CIAM multi-Region).
- Figures: part11_figs.py (8 interactive) + Mermaid 59.2 (ch59-mmd-1). YAML/HCL listings in Ch 58/59 are complete files inserted verbatim by script (tools/listing.py checks only Python fences).
- Register §2.19 (C58-01…C60A-12). Open ◐: C55-06 SOC 2 wording; C58-05 Terraform arguments vs google 8.x/azurerm 5.x; C60A-05 COSE KEM successor revision; C60A-06 FIPS 206 (no draft found); C60A-10 ML-DSA authenticators; C60A-11 XML-DSig ML-DSA URIs; C60A-12 RFC 6265 cookie minimum (not re-fetched).
- Published **1795495211-51da** (public; all site pages + assets).
- **Next:** independent review of Chapters 53–60A; Part XII (Chapter 61 onward) not started. Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–XI; ADR-012.

## 2026-11-24 — independent review of Parts X–XI (single agent) — DONE
- Chapters 53, 54, 55, 56, 57, 58, 59, 60, 60A: APPROVE WITH MINOR REVISIONS (Critical 0; Major 2, both fixed) → **COMPLETE v1.0.0**, `independent_review: "passed 2026-11-24"`. Dispositions in each chNN-review.md ("Independent review (2026-11-24)"); pre-review copies in archive/chNN-v0.1.0-prereview/ (ch58 also lab42-cross_cloud.tf, lab42-versions.tf; ch59 also lab42-authentication-config.yaml, lab42-test_reference.py).
- Majors: azurerm 5.x FIC argument `user_assigned_identity_id` (Lab 42 + Listing 58.1); Kubernetes requires `claims.email_verified` when username uses `claims.email` (Lab 42 + Listing 59.1; new test, Lab 42 = 13 tests, 1 skipped).
- ◐ resolved: C58-05, C60A-05, C60A-06, C60A-10, C60A-11 (corrected: individual draft-eastlake-rfc9231bis-xmlsec-uris-11 proposes ML-DSA URIs), C60A-12. Remaining: C55-06 SOC 2 criterion text (AICPA sign-in) accepted with note. Register §2.20 (RV10-01…13).
- Figures regenerated: part10_figs.py (Figure 53.1 labels), canonical.py (ch54-where adds AT-06/C-13; CD-6 OCLOUD widened, edge label moved). Labs 35, 41, 42, 43, 44, 45 pass.
- Egress: releases.hashicorp.com and curl to rfc-editor.org are blocked (WebFetch works for rfc-editor.org); Terraform docs read from raw.githubusercontent.com at provider tags.
- Published **1795496375-1514** (public; all site pages + assets).
- **Next:** Part XII (Chapter 61 onward) not started. Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–XI; ADR-012; Lab 22/42 `terraform validate` when a binary is available.

## 2026-11-24 — Part XII drafted (Chapters 61–64, single agent) — all 70 chapters drafted
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md (Gate 11 self-check); independent reviews not yet run. Exercises only (Ch 64: capstone project over all labs).
- Figures: **publication/html/figures/src/part12_figs.py** (run `python3 publication/html/figures/src/part12_figs.py [chNN]`) adds two generators used only in Part XII: `board()` (filterable status board: 61.1 standards map, 63.1 horizon, 64.2 roadmap) and `radar()` (62.1 maturity radar); plus `cards` 61.2 (with a post-processed neutral "not mapped" style) and `stepper` 63.2 and 64.1 (blueprint explorer, ten FS modes). Mermaid 61.3 (sequence) and 62.2 (flowchart) through the usual pipeline. where() ch61/ch63 (CD-1), ch62 (CD-8), ch64 (CD-8, all 40 nodes) — 70 variants. Ch 64 §64.4.1 places the nine canonical figures `canon-cd1`…`canon-cd9` directly.
- Screenshot tip: anchor URLs (`chNN.html#fig-…`) give blank headless screenshots; render a figure standalone instead (a tiny page that links site/assets/book.css and book.js and inlines figures/<name>.html).
- Records: register §2.21 (C61-01…C63-04); catalogue v0.2.4 (CTAP 2.2/2.3, CXF/CXP, SPICE, RFC 9865, PSD3/PSR, AMLR, RBI, DPDP, Kantara rows; §2.16 resolved; previous copy archived); ENTERPRISE_ONE §11 R-13 (governance decay) and §13 log (previous copy archived); bibliography, glossary, acronyms. No earlier chapter changed: Chapter 61's status checks found no conflicts. Chapter 11 shows customers onboarded in the EU, India and the US, so Chapter 61 covers RBI/DPDP/US CIP.
- Remaining ◐: C61-07 (ISO/IEC 27002 control titles), C61-17 (standards-process descriptions), C61-18 (ISO 27001/27002, PSD2 RTS identifier, GDPR date reused from catalogue ◐ rows), C62-01 (CISA pillar name "Networks").
- Published **1795503122-2255** (public; all site pages + assets).
- **Next:** independent review of Chapters 61–64. Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–XII; ADR-012 and the other 14 Planned ADRs (Chapter 64's roadmap phase 0); Lab 22/42 `terraform validate` when a binary is available.

## 2026-11-24 — independent review of Part XII (single agent) — DONE; all 70 chapters COMPLETE
- Chapters 61, 62, 63, 64: APPROVE WITH MINOR REVISIONS (Critical 0, Major 0, Minor 11, Nit 2; all applied) → **COMPLETE v1.0.0**, `independent_review: "passed 2026-11-24"`. Dispositions in each chNN-review.md ("Independent review (2026-11-24)"); pre-review copies in archive/chNN-v0.1.0-prereview/ (ch63 also part12_figs.py); ACRONYMS pre-change copy archive/ACRONYMS-pre-part12-review-2026-11-24.md; catalogue v0.2.4 archived.
- Key corrections: PSR/PSD3 Council first-reading position 29 Oct 2026 (Parliament second reading and OJ pending at 24 Nov 2026); W3C Process (no PR stage); RBI KYC wording; Ch 63 classification (BBS drafted; MCP/A2A/pod certificates labelled); Ch 64 FS-01/FS-03 traces and roadmap wave wording. Register §2.22 (RV12-01…11). Remaining ◐: DPDP Gazette day (accepted with note, RV12-03); C55-06 SOC 2 text (sign-in).
- **LOCAL_VALIDATION.md** (project root, not a site page): the author's local checks — LV-00 rerun loop + LV-01 (done) + 6 P1 (Lab 22/42 terraform validate; Lab 42 VAP on kind; Lab 42 structured authentication and Lab 24 Istio — need tooling; SOC 2 text), 9 P2, 11 P3. Items marked "needs tooling" were NOT built.
- Screenshot tip refined: in a standalone figure page load assets/book.js in <head> (figure scripts call the runtime immediately).
- All 51 labs `make test`: 630 tests pass, 2 skipped (no terraform). Superseded 2026-11-24: labs run via `make -C labs setup && make -C labs test` in a venv (requirements.txt); 631 tests (Lab 23 regression test).
- Published **1795504385-11d6** (public; all site pages + assets).
- **Next:** results from LOCAL_VALIDATION.md when the author runs them; Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–XII; ADR-012 and the other 14 Planned ADRs.

## Pending items (parked by the author, 2026-11-23)
- ~~Chapter 4 parked~~ — CLOSED 2026-11-23: author ran the Lab 01 compose path (15/15 live, 13/13 offline); Chapter 4 COMPLETE v0.4.1.
- Remaining ◐ items listed in each chNN-independent-review.md (peripheral).
- Local checks for the author's machine: `LOCAL_VALIDATION.md` (2026-11-24). Done: LV-00–06, LV-09. Parked by the author 2026-11-24: LV-07/LV-08 (SOC 2 / PCI DSS texts; side-by-side sheet `LOCAL_VALIDATION-LV07-LV08-sheet.md` ready). Remaining: LV-10–LV-16 (P2), LV-17–LV-27 (P3).
- ~~Phase 6: table numbering/captions; CROSS_REFERENCES.md and TABLE_OF_CONTENTS.md~~ — CLOSED 2026-11-24 (`tools/number_tables.py`, `tools/book_index.py`; run `python3 tools/book_index.py --check` after edits: must report 0 unresolved).
- ~~Front matter; back matter; appendices; 15 Planned ADRs; Lab 06 / Lab 46 fixes~~ — DONE 2026-11-24. Regenerate with `python3 tools/book_index.py && python3 tools/book_matter.py`, then the Mermaid pipeline (it now also reads appendices/app?-*.md), then build.py. Check all internal links after building (87 pages).
- Author placeholders: Preface author's note; Copyright page (author, ISBN, licences, repository).
- Open author decisions (found writing ADRs 005, 018, 022): (1) C-03/C-07 signing-key custody — Table 4A.6 (+Ch 9, 12A, 16, 20) Keycloak key provider vs Ch 34, 35, 56, 60 KMS/C-26; and C-01 rotation owner (Table 4A.6 vendor vs §60.4.6); (2) partner token format — Table 45.5 opaque vs §34.5.3 / Table 34.6 JWT; (3) break-glass test cadence — Ch 43 twice a year vs Ch 60 quarterly.
- Optional editions: PDF, EPUB (BOOK_PLAN: possible secondary outputs).
- Artifact: 1795544326-eebf (2026-11-24, all 87 pages + assets).

- Page check after every build (2026-11-23): besides runpage.mjs (jsdom), verify balanced `<div>` tags outside scripts on every site page and screenshot at least one changed page in headless Chrome — jsdom did not catch the stray-</div> bug. Artifact now 1795444291-f06a (end of phase 3).
- Full resync publish after phases 1–3: artifact 1795444422-87b8 (all pages + assets). When publishing, send ALL site pages, not only changed ones. Current artifact version: 1795455774-5e2f (Parts VIII–IX independently reviewed, COMPLETE).
- Artifact 1795446308-8dcc (Chapter 4 COMPLETE).

## 2026-11-23 — independent review of Parts VI–VII (single agent) — DONE
- Chapters 37, 38, 39, 40, 40A, 41, 42, 43, 44: all APPROVE WITH MINOR REVISIONS (Critical 0, Major 0; Minor 22, Nit 8; all applied) → **COMPLETE v0.1.1**, `independent_review: "passed 2026-11-23"`. Reviews in chNN-independent-review.md; dispositions appended to chNN-review.md; pre-review copies in archive/chNN-v0.1.0-prereview/. Register §2.14 (RV6-01…RV6-06, RV7-01…RV7-04); C37-03, C39-01, C40A-05, C42-04 updated.
- ◐ resolved: C39-01 SDP single packet authorization ✔ (secondary sources); C40A-05 RISC = "Risk Incident Sharing and Coordination", spec title "OpenID RISC Profile Specification 1.0" (BIBLIOGRAPHY fixed; ACRONYMS was right); C42-04 Sarbanes–Oxley Section 404 ✔ (GAO); Ch 44 DCSync ✔ (MITRE T1003.006) and AdminSDHolder/SDProp ✔ (Microsoft Learn). No ◐ remains in Parts VI–VII.
- Factual corrections: DoD ZT target/advanced split differs by source (91 vs 92) — now stated; 802.1X is not tenet-2 traffic protection; strict location enforcement (Entra CAE) is preview; back-channel logout is optional; IAM Identity Center role sessions outlive assignment removal (deny policy).
- Consistency corrections: ID token not used as gateway credential (38); C-19 SSH gateway only for unprivileged accounts, privileged via C-13 (ENTERPRISE_ONE §4 C-19 row and new §13 line; canonical.py CD-1 C-19 description); contractor in 39.5.3 is a sponsored workforce identity (not a partner guest) and partners go through C-06 everywhere (39, 41, 44); FS-01 group names (41); mover rule applied in 42.5.3; break-glass accounts vs PAM emergency activation (43, Figure 43.2).
- Regenerated: canonical figures (C-19 description), Mermaid 39.1 and 40.1 (mmd_extract + mmdfigs), part7_figs ch41 and ch43. Labs 26–30, 39, 46, 47, 49 pass; no lab code changed.
- Published 1795451133-fb0d (Part VI) and **1795451458-1c35** (Part VII; all site pages + assets).
- **Next: Parts VIII–IX (Chapter 45 onward) not started.** Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–VII; ADR-012.

## 2026-11-23 — Part VIII drafted (Chapters 45–48, single agent)
- v0.1.0 TECHNICAL REVIEW, editorial rules from the start; self-reviews in chNN-review.md; independent reviews not yet run.
- Labs (all passing): 16 API gateway PEP + real OPA policy (9 Rego + 16 Python); 48 BFF on Labs 05/09 + RFC 8252 checks (13); 51 multi-tenant with real OpenFGA model tests (5 tests/18 checks) + 12 Python. Ch 47 exercises.
- Figures: publication/html/figures/src/part8_figs.py (ch45–ch48) + Mermaid 46.1; where() ch45 (CD-5), ch46 (CD-3), ch47 (CD-1), ch48 (CD-4). Register §2.15. Records helper outside the repo: /tmp/ie8/ (not needed to resume).
- Ch 45 decided ENTERPRISE_ONE §12 "JWT vs opaque per API class" (Table 45.5, §13 row).
- Published 1795453405-7d94 (public; all site pages).

## 2026-11-23 — independent review of Parts VIII–IX (single agent) — DONE
- Chapters 45, 46, 47, 48, 49, 50, 51, 52, 52A: APPROVE WITH MINOR REVISIONS (Critical 0, Major 0) → **COMPLETE v1.0.0**, `independent_review: "passed 2026-11-23"`. Dispositions in each chNN-review.md ("Independent review (2026-11-23)"); pre-review copies in archive/chNN-v0.1.0-prereview/ (ch45 also lab16-gateway.py, ch52a also lab40-mcp_secure.py).
- All ◐ in Parts VIII–IX chapter text resolved from primary sources (register §2.17: RV8-01…03, C49-06, C50-10, C52A-11, C52A-12, RV9-01; rows C46-05, C47-01, C49-01, C49-05, C50-04/05/08, C51-01, C52A-01 updated). Only C52-03 (OWASP LLM Top 10, not used in text) stays ◐.
- Lab changes: Labs 16 and 40 accept `typ` `application/at+jwt` (RFC 9068 §4); Lab 16 now 9 Rego + 17 Python tests; Lab 40 15 tests (Mcp-Name mismatch → 400/-32020 from the real SDK). Labs 48, 51, 32, 33, 34 re-run unchanged and passing.
- Screenshot command used: `timeout 90 google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1280,2400 --virtual-time-budget=5000 --screenshot=/tmp/shots/chNN.png file://$PWD/chNN.html` (from publication/html/site).
- Published **1795455774-5e2f** (public; all site pages + assets).
- **Next:** Parts X–XI (Chapter 53 onward) not started. Still pending: Phase 6 renumbering; CROSS_REFERENCES/TOC updates for Parts III–IX; ADR-012.

