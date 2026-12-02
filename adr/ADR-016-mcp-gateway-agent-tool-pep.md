# ADR-016: MCP gateway as the enforcement point for agent tool access

| Field | Value |
|---|---|
| Status | Accepted (Chapter 52A, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 52A (Table 52A.3; Sections 52A.7.3 and 52A.8.1); enforcement point in Chapter 52 (Table 52.4) |
| Enterprise One elements | C-01, C-11, C-15, C-17, C-34, C-35, C-38, TB-10, AF-17, AZ-09, AP-11, R-10 |

## Context

Agents reach tools through the Model Context Protocol (MCP): internal servers, vendors' servers, and partner agents over agent-to-agent (A2A) protocols. Without one enforcement point, each agent host would make its own decisions about which tools exist, which token goes downstream and what is logged. ADR-015 fixes how agents obtain authority; this ADR fixes where that authority is enforced.

## Decision

- **Topology:** the MCP gateway C-34 is the only path from agent hosts (C-35) to MCP servers, for all enterprise traffic (Table 52A.3). The agent sandbox (TB-10) allows egress only to C-34 and the model endpoint (Section 52.8.1).
- **Gateway functions (Section 52A.8.1):**
  - acts as an OAuth resource server with RFC 9728 metadata;
  - defends against DNS rebinding;
  - pins the protocol version;
  - admits tools only after human review, with hash pinning and run-time filtering;
  - takes AZ-09 decisions from C-15;
  - exchanges a token at C-17 for every downstream call (token passthrough is forbidden);
  - logs every decision to C-38.
- **Client registration:** first-party assistants are pre-registered at C-01. Third-party clients use Client ID Metadata Documents (CIMD) with a domain allow-list. Dynamic client registration is used only for legacy servers.
- **External servers used by the workforce:** enterprise-managed authorization through ID-JAGs from C-01, with group-based policy governed by C-11. Customers give per-user consent instead.
- **Partner agents (A2A):** registered per partner and per contract, with sender-constrained tokens. Signed Agent Cards are checked against the partner registry.
- **Local MCP servers:** not allowed on managed endpoints, except for an approved developer set with local authentication and Host and Origin checks.

## Rationale

One gateway gives a single place for tool admission, per-call policy, token exchange and evidence. The APIs still check money and data themselves (Table 52.4), so the gateway is not the only line of defence.

## Alternatives rejected

- **Direct client-to-server connections.**
- **Token passthrough.**
- **Per-user consent for workforce use of vendor servers:** access would no longer follow IGA or be revoked centrally.
- **STDIO servers from unreviewed packages on employee machines.**
- **MCP for an internal tool used by one service:** the service calls the API directly with workload identity and transaction tokens (Section 52A.7.3).

## Consequences

The gateway adds latency and an operations burden, and token exchange adds load at C-17. Tools must be reviewed before admission. Policy at C-34 and checks at the APIs must be kept aligned.
