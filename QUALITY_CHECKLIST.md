# QUALITY CHECKLIST — Chapter quality gates

**Status:** PROPOSED (Phase 1) · **Version:** 0.2.0 · **Date:** 2026-11-12 · Gate 11 (editorial rules) added 2026-11-23

A chapter moves to **COMPLETE** only when every applicable gate passes (Gates 1–11) and the independent technical review has no open Blocking or Major findings (`BOOK_PLAN.md` §E.4). Text having been generated is never a reason to mark a chapter complete.

Copy this checklist into `chapters/<part>/chNN-review.md` for each chapter and record the result of every item.

---

## Gate 1 — Completeness

- [ ] Every subject section listed for the chapter in `TABLE_OF_CONTENTS.md` is covered.
- [ ] All applicable sections of the 30-section template are present; omissions are justified in the metadata block.
- [ ] Owned topics (per `CROSS_REFERENCES.md` §2) receive the full §3.1 treatment: why it exists, problem solved, history, architecture, components, protocol operation, data structures, message formats, cryptographic foundations, trust model, security properties, limitations, vulnerabilities, implementation, operations, alternatives, interoperability.
- [ ] For identity types covered, the 14-step lifecycle (§3.2 of the instruction) is addressed or explicitly delegated to the owning chapter.

## Gate 2 — Technical accuracy

- [ ] Every protocol flow matches the normative specification (section numbers recorded in the research register).
- [ ] Every parameter, claim, header and configuration field name is checked against the specification or the pinned product version's documentation.
- [ ] The required concept distinctions (`EDITORIAL_GUIDELINES.md` §2.1) are preserved throughout.
- [ ] No vendor-specific concept is presented as a universal standard.

## Gate 3 — Standards

- [ ] Every cited specification has its identifier, title, status label and check date, consistent with `STANDARDS_CATALOGUE.md`.
- [ ] Status was re-verified against the official source within the chapter's research window.
- [ ] Internet-Drafts are cited as work in progress with draft name and revision; no RFC number is assumed for unpublished work.
- [ ] Discrepancies between authoritative sources are explained in the text.

## Gate 4 — Diagrams

- [ ] At least one architecture diagram and one sequence diagram per major protocol.
- [ ] Sequence diagrams include all participants, methods, important parameters, cryptographic verification steps and at least one error path.
- [ ] Trust boundaries use `TB-x` identifiers consistent with the reference architecture.
- [ ] All Mermaid sources render with the pinned Mermaid version.
- [ ] Interactive figures follow `EDITORIAL_GUIDELINES.md` §8.1, are complete at rest, and run without script errors; every control exercised once.
- [ ] Every Mermaid block is followed by its generated `<!-- html-figure: chNN-mmd-K -->` directive and the generated figure was regenerated after the last edit of the block (`mmdfigs.py --check` reports no stale figures).

## Gate 5 — Implementation

- [ ] Every listing is an excerpt of a file in the repository that builds and passes its tests.
- [ ] No incomplete code is presented as production-ready; deliberately vulnerable code carries the laboratory banner.
- [ ] No real secrets; all illustrative values are labelled (`EDITORIAL_GUIDELINES.md` §5).
- [ ] Library and product versions match `labs/LAB_STRATEGY.md` §2.

## Gate 6 — Security

- [ ] Threat-model table (assets, actors, entry points, boundaries, scenarios, preventive, detective, recovery) present for each major technology.
- [ ] STRIDE categories assigned; ATT&CK and ASVS identifiers added where relevant.
- [ ] The explicit threats list of §10 of the instruction is addressed where applicable (credential theft, session hijacking, token theft, replay, signing-key compromise, certificate compromise, privilege escalation, authorization bypass, spoofing, federation attacks, supply chain, workload impersonation, agent privilege escalation).
- [ ] Attack material is defensive and demonstrated only in the isolated lab.

## Gate 7 — Operations

- [ ] Production deployment, monitoring and observability, performance and scalability, and failure modes sections are substantive.
- [ ] Rotation, revocation, expiry and recovery procedures are given for every credential type introduced.
- [ ] Fail-open/fail-closed behaviour stated for every enforcement point introduced.

## Gate 8 — Cross-references

- [ ] Every owned concept used from another chapter cross-references the owner.
- [ ] Forward references listed in `CROSS_REFERENCES.md` §1.3 are present.
- [ ] New cross-references recorded in `CROSS_REFERENCES.md` §3.
- [ ] Enterprise One elements introduced or refined are recorded in `reference-architecture/ENTERPRISE_ONE.md`.

## Gate 9 — Editorial

- [ ] Acronyms expanded on first use in the chapter and present in `ACRONYMS.md`.
- [ ] New terms added to `GLOSSARY.md`.
- [ ] Prose-first; no section consisting only of bullets; no padding or repeated summaries.
- [ ] Figures, tables and listings are numbered and captioned.

## Gate 10 — Independent review

- [ ] Review performed by a reviewer that did not draft the chapter.
- [ ] All six perspectives covered (identity, security, cryptography, software, cloud, operations).
- [ ] All Blocking and Major findings resolved and re-checked.
- [ ] Lab executed end-to-end from a clean environment, including cleanup.

## Gate 11 — Editorial rules (adopted 2026-11-23; `EDITORIAL_GUIDELINES.md` §3A)

A chapter **fails** this gate — and cannot be COMPLETE — if any item below is unchecked. Reviewers record each item with the section number where it is satisfied, or as a Major finding where it is not.

**Rule 1 — reason to exist**
- [ ] NN.1 states why the topic exists, the problem it solves, and what the industry used before together with the limitations of that predecessor.
- [ ] Fundamental concepts (NN.2/NN.3), internal workings (NN.4), interactions with the rest of identity (NN.2.1, NN.8), where to use it (NN.7 decision table) and where not to use it (NN.7 "When not to use it") are all present and findable.

**Rule 2 — no islands**
- [ ] NN.2 opens with **NN.2.1 Where this sits**: a highlight variant of the relevant canonical diagram (Figure NN.0) plus one paragraph naming connected components by `C-xx`/`TB-x`/`AF-xx`/`AZ-xx` and the chapters that cover each neighbour.
- [ ] The chapter's technology is shown inside at least one Enterprise One flow before it is shown in isolation.
- [ ] Every neighbouring technology mentioned says what crosses between them (token, assertion, certificate, event); `enterprise_one_elements` metadata matches what the chapter depicts.

**Rule 3 — canonical diagrams**
- [ ] No new architecture picture of Enterprise One is drawn; architecture context uses a canonical diagram (CD-1 … CD-9) highlight variant.
- [ ] Any component the chapter needed and the canonical set lacked was added to `canonical.py` and recorded in `ENTERPRISE_ONE.md` §13 — not drawn in a local variant.
- [ ] Other figures depict only sequences, data structures, decision trees, timelines, state machines, comparisons or attack walk-throughs, using Enterprise One names.

**Rule 4 — end-to-end flows**
- [ ] NN.5 contains at least one complete numbered walkthrough crossing every involved component from trigger to final state (token or assertion per hop, check per verifier, decision, enforcement, audit or signal), naming the acting component at each step.
- [ ] At least one failure or attack branch is walked through.
- [ ] If the chapter owns a flagship scenario (FS-01 … FS-10, `EDITORIAL_GUIDELINES.md` §3A.4), that scenario's complete walkthrough is present; if it applies one, it links to the owner instead of repeating it.

**Rule 5 — honest trade-offs**
- [ ] NN.7 ends with **When not to use it**: situations where the technology is the wrong choice (at least three where they exist), each with what to use instead and why.
- [ ] Benefits are stated with their conditions and costs; no unconditional superiority claims.
- [ ] Any mandatory belief correction assigned to this chapter (§3A.5 table) is present, and none is contradicted.

---

## Lab acceptance (applies to every laboratory)

- [ ] Objective, prerequisites, architecture, required software, directory structure, complete configuration, source code, commands, expected output, validation, security checks, troubleshooting and cleanup sections are present.
- [ ] Runs locally in containers, or on documented cloud infrastructure with cost estimate and teardown.
- [ ] Pinned versions; reproducible from a clean checkout.
- [ ] Validation step is automated (script exits non-zero on failure).
- [ ] Cleanup leaves no billable resources and no persisted secrets.
