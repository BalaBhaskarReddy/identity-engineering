# Lab 40 — Securing an MCP server and an MCP gateway (Chapter 52A)

**Objective.** Run a real MCP server with the official MCP Python SDK as an OAuth resource server per the MCP 2026-07-28 authorization specification — RFC 9728 protected resource metadata, `401` with `resource_metadata`, audience-bound tokens (no token passthrough), required and tool-level scopes, DNS-rebinding protection — and implement the checks Enterprise One's MCP gateway C-34 and the authorization servers add: tool-description review and pinning against tool poisoning, rug pulls and shadowing; token exchange instead of passthrough; Client ID Metadata Document validation; and ID-JAG validation for enterprise-managed authorization.

**Structure.**

| Path | Content |
|---|---|
| `src/mcp_secure.py` | `MCPServer` (mcp 2.3.0) with a JWT token verifier, two tools, streamable HTTP app with Host/Origin allow-lists; gateway review/pinning/passthrough refusal; `validate_cimd`; `validate_id_jag` |
| `tests/test_mcp_secure.py` | 15 tests: 9 against the running ASGI app (incl. `Mcp-Name` header/body mismatch refused with `-32020`) (Starlette test client, MCP 2026-07-28 headers and `_meta`), 6 for gateway, CIMD and ID-JAG |

**Commands.** `make tools` (pip installs `mcp==2.3.0` if absent), `make test`, `make clean`.

**Security checks.**

| Check | Test |
|---|---|
| RFC 9728 document with `resource` and `authorization_servers` | `test_protected_resource_metadata` |
| `401` with `resource_metadata` without a token | `test_no_token_gets_401_with_resource_metadata` |
| Token for another resource refused (RFC 8707 audience; no passthrough) | `test_token_for_another_resource_refused` |
| Untyped JWT refused (`at+jwt`) | `test_untyped_token_refused` |
| Required scope → `403 insufficient_scope`; tool-level scope | `test_missing_required_scope_403`, `test_tool_level_scope` |
| DNS rebinding: wrong Host → 421, wrong Origin → 403 (the CVE-2025-49596 class) | `test_dns_rebinding_host_and_origin_refused` |
| Tool poisoning refused at review; rug pull and shadowing filtered | `test_poisoned_description_refused_at_review`, `test_rug_pull_removed_at_run_time` |
| Gateway never forwards the client's token | `test_no_token_passthrough` |
| CIMD: exact `client_id`, required fields, redirect URI, https URL with path, domain policy | `test_cimd_valid`, `test_cimd_mismatch_and_redirect_refused` |
| ID-JAG: `typ`, trusted issuer, exact audience, `client_id`, resource, replay | `test_id_jag_validation` |

**Limits.** No authorization server: tokens are minted in the tests with a per-run key. The description review is a keyword heuristic for teaching (Chapter 52A explains why review must be human and pinned, not pattern-based). The gateway is a library, not a proxy in front of the server. ID-JAG signature algorithms are limited to ES256/RS256.

**Deviation from the lab plan (recorded).** LAB_STRATEGY lists "MCP SDK, RFC 9728 metadata, gateway PEP". The SDK server is real; the gateway PEP is a teaching library rather than a deployed proxy (Lab 34's tool gateway shows the per-call decision).
