# ADR-015: How AI agents obtain delegated permissions

| Field | Value |
|---|---|
| Status | Accepted (Chapter 52, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 52 (Tables 52.2 and 52.4; Sections 52.7.2, 52.7.3 and 52.8.1); Chapter 28 (Section 28.5.3, flagship scenario FS-10; Section 28.8.1) |
| Enterprise One elements | C-03, C-11, C-15, C-17, C-22, C-34, C-35, TB-10, AF-15, AF-16, AZ-08, AZ-09, AZ-13, LF-10, AP-11, R-10, E1-A7 |

## Context

Enterprise One runs internal assistants for employees and a customer-facing support agent (E1-A7). AP-11 says agents are principals, never proxies of unlimited user power. The question is which subject an agent's token names, and how far the agent's authority reaches.

## Decision

- **Acting for a person:** delegation with an actor. The token's subject is the user and `act` names the agent. The agent's authority is the intersection of the user's rights, the user's consent, the agent's ceiling and policy (Table 52.2). C-17 performs the RFC 8693 token exchange and keeps consent records per user and per agent (Section 52.8.1).
- **System tasks with no human principal:** the agent acts on its own narrow, documented authority, with no invented "system user" as subject.
- **Impersonation:** never.
- **Agent identity:** SPIFFE IDs under `/agent/`, issued as SVIDs only after attestation that includes the image digest (C-22). No API keys and no client secrets.
- **Tokens:** per call or per task, five minutes at most. Delegation chains are limited to two actors, that is, one sub-agent (Table 52.4).
- **Human approval:** required for high-risk and irreversible actions.
- **Non-delegable decisions:** payment approval (AZ-13), privileged elevation (AZ-08) and access certification stay with humans, and the APIs enforce this as well.
- **Registry:** C-35, governed by C-11, records owner, purpose, ceiling, risk tier, image and model versions, and review dates. An agent is suspended when its owner leaves (LF-10).
- **Customer-facing agent (AF-16):** consent and step-up per FS-10 (Chapter 28).

## Rationale

A service account loses three things: the delegating human, the scope of the task and accountability (Section 52.7.2). Impersonation makes the agent's actions indistinguishable from the person's and gives the agent the person's full power.

## Alternatives rejected

- **Agent as a service account.**
- **Impersonation.**
- **Per-agent OAuth clients with long-lived secrets:** secrets in an agent's environment are one prompt away from disclosure.
- **Unbounded multi-agent chains.**

## Consequences

Every task adds token exchange load at C-17, and a consent store has to be run. Approvals bring a risk of approval fatigue. Enforcement happens at the MCP gateway (ADR-016) and also at the APIs for money and data, which leaves two policies to keep aligned (Table 52.4).
