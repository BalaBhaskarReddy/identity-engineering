# ADR-004: Separate workforce and customer identity planes; one workforce OP, broker for partners only

| Field | Value |
|---|---|
| Status | Accepted (Chapter 57, 2026-11-24; independent review passed 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 57 (applied in 4, 17, 60) |
| Enterprise One elements | C-01, C-03, C-06, TB-2W, TB-2C, TB-7, AP-02 |

## Context

Enterprise One serves 10,000 employees, 2,000,000 customers and 500 partner organisations. AP-02 requires separate administrative, failure and breach domains per population. ENTERPRISE_ONE §12 left open whether the workforce IdP is a single OP or sits behind the federation broker.

## Problem statement

How many identity planes, and where does the federation broker sit?

## Options considered

1. One IdP for all populations. 2. Separate workforce (C-01) and customer (C-03) planes; workforce applications trust C-01 directly; the broker C-06 serves only partner users and partner IdPs. 3. Separate planes with the broker in front of every application, including workforce.

## Decision

Option 2. C-01 (bought, Entra ID) is the single OP for workforce applications; C-03 (Keycloak on EKS) for customers; C-06 (Keycloak realm) for partner federation only. No shared administrators, signing keys or logs between planes.

## Rationale

A single plane couples a customer-facing breach with the workforce (and the reverse). A broker in front of every workforce application adds a hop and a second session layer for 10,000 users without adding control: C-01 already enforces conditional access. For partners the broker isolates 500 external IdPs from internal applications (Halyard, Chapters 53–56, showed the value of a single cut point).

## Consequences

Two administrative teams and two incident playbooks; partner and subsidiary IdPs reach applications only through C-06; subsidiaries migrate onto C-01 (Chapter 60).
