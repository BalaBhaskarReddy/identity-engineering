---
appendix: canonical
title: "Appendix B — Canonical diagrams"
status: DRAFTING
version: 0.1.0
---

# Appendix B — Canonical diagrams

Nine canonical diagrams recur throughout this book (editorial Rule 3, `EDITORIAL_GUIDELINES.md` §3A.3). Each is drawn once, with the stable Enterprise One identifiers of Chapter 4 and `reference-architecture/ENTERPRISE_ONE.md` (components `C-xx`, trust boundaries `TB-x`). Chapters do not draw their own architecture pictures: each chapter's "Where this sits" figure (Figure NN.0, in Section NN.2.1) is one of these diagrams with the chapter's region highlighted. In the interactive edition, hovering over or selecting a component shows its role and its connections; the layer buttons highlight one layer at a time.

## CD-1 — Enterprise identity ecosystem

All Enterprise One identity components, trust boundaries and principal populations on one page — the map every other diagram zooms into. (37 elements, 25 connections.)

<!-- html-figure: canon-cd1 -->
<!-- static-only -->
![CD-1 — Enterprise identity ecosystem](../diagrams/canonical/CD-1.svg)
<!-- /static-only -->

*Canonical diagram CD-1 — Enterprise identity ecosystem.*

## CD-2 — Human identity lifecycle

The fourteen lifecycle steps of Section 1.3.5.3 and the systems that perform them for an employee, from the HR record to revocation and audit. (26 elements, 27 connections.)

<!-- html-figure: canon-cd2 -->
<!-- static-only -->
![CD-2 — Human identity lifecycle](../diagrams/canonical/CD-2.svg)
<!-- /static-only -->

*Canonical diagram CD-2 — Human identity lifecycle.*

## CD-3 — Authentication architecture

From a person and an authenticator, through the client and the verifier, to a session and tokens for relying parties and APIs. (15 elements, 14 connections.)

<!-- html-figure: canon-cd3 -->
<!-- static-only -->
![CD-3 — Authentication architecture](../diagrams/canonical/CD-3.svg)
<!-- /static-only -->

*Canonical diagram CD-3 — Authentication architecture.*

## CD-4 — Federation trust architecture

Who trusts whose assertions — workforce, partner and customer federation, and wallet credentials from external issuers — and the signing keys, metadata and trust lists that trust rests on. (20 elements, 20 connections.)

<!-- html-figure: canon-cd4 -->
<!-- static-only -->
![CD-4 — Federation trust architecture](../diagrams/canonical/CD-4.svg)
<!-- /static-only -->

*Canonical diagram CD-4 — Federation trust architecture.*

## CD-5 — Authorization decision and enforcement architecture

Central policy, distributed enforcement: token services, PEPs, the PDP, PIPs, policy administration and decision logs. (16 elements, 15 connections.)

<!-- html-figure: canon-cd5 -->
<!-- static-only -->
![CD-5 — Authorization decision and enforcement architecture](../diagrams/canonical/CD-5.svg)
<!-- /static-only -->

*Canonical diagram CD-5 — Authorization decision and enforcement architecture.*

## CD-6 — Machine identity architecture

How devices, workloads, pipelines, on-premises servers and partner systems obtain credentials without long-lived secrets, including federation into other clouds (node OCLOUD, added 2026-11-24 for Chapter 58). (20 elements, 18 connections.)

<!-- html-figure: canon-cd6 -->
<!-- static-only -->
![CD-6 — Machine identity architecture](../diagrams/canonical/CD-6.svg)
<!-- /static-only -->

*Canonical diagram CD-6 — Machine identity architecture.*

## CD-7 — Zero Trust reference architecture

NIST SP 800-207's logical components mapped to Enterprise One, with the perimeter controls that remain. (12 elements, 12 connections.)

<!-- html-figure: canon-cd7 -->
<!-- static-only -->
![CD-7 — Zero Trust reference architecture](../diagrams/canonical/CD-7.svg)
<!-- /static-only -->

*Canonical diagram CD-7 — Zero Trust reference architecture.*

## CD-8 — Enterprise identity platform

The identity platform as layered capabilities, each owned and operated as a product. (40 elements, 6 connections.)

<!-- html-figure: canon-cd8 -->
<!-- static-only -->
![CD-8 — Enterprise identity platform](../diagrams/canonical/CD-8.svg)
<!-- /static-only -->

*Canonical diagram CD-8 — Enterprise identity platform.*

## CD-9 — Identity attack surface

Fourteen identity attack entry points and the components they target, with the chapters that defend against them. (28 elements, 14 connections.)

<!-- html-figure: canon-cd9 -->
<!-- static-only -->
![CD-9 — Identity attack surface](../diagrams/canonical/CD-9.svg)
<!-- /static-only -->

*Canonical diagram CD-9 — Identity attack surface.*
