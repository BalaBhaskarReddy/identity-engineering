# ADR-021: Session architecture for SPAs: BFF as default

| Field | Value |
|---|---|
| Status | Accepted (Chapter 46, recorded 2026-11-24) |
| Date | 2026-11-24 |
| Decided in | Chapter 46 (Table 46.5; Sections 46.7.3 and 46.8.1); applied in 14 (Section 14.8.1) |
| Enterprise One elements | C-01, C-03, C-06, C-30, TB-2C, AF-04, AF-06 |

## Context

A single-page application (SPA) that holds tokens in the browser exposes them to any script that runs in the page. RFC 10017 describes three architectures for browser-based apps: a backend-for-frontend (BFF), a token-mediating backend, and a browser-based public client. Web banking handles personal data and payments.

## Decision

- **Default:** a BFF for business, sensitive or personal-data SPAs. The browser-based public client (code with PKCE, short-lived access tokens, rotated refresh tokens) is kept for low-risk public SPAs with no personal data (Table 46.5; Section 46.7.3).
- **Web banking (Section 46.8.1):**
  - An SPA plus a BFF in each Region, on the application's own origin.
  - The BFF is a confidential client of C-03, using Private Key JWT and PAR, and tokens never reach the browser (Section 14.8.1).
  - The session store is replicated across zones.
  - Cookies use the `__Host-` prefix, with Device Bound Session Credentials (DBSC) where browsers support it.
  - A strict Content Security Policy (CSP) allows no third-party script on authenticated pages.
  - Logout revokes tokens and performs RP-initiated logout.
- **Partner web portals:** the BFF pattern via the federation broker C-06 (Chapter 48).
- **Scope:** server-rendered applications are already confidential clients and get no BFF. The mobile app stays a public client with DPoP (ADR-006).

## Rationale

DPoP in a browser prevents a stolen token from being replayed elsewhere. It does not prevent misuse from inside the page, so when the concern is cross-site scripting (XSS), the tokens must stay out of the browser (Section 46.7.3). Customer BFFs are also Shared Signals receivers (Section 40A.8.1; ADR-017).

## Alternatives rejected

- **A browser-based public client for sensitive applications.**
- **A token-mediating backend:** it keeps the refresh token but still hands access tokens to the browser (Section 46.4.3).
- **DPoP in the browser as the XSS defence.**

## Consequences

Each BFF is a stateful server and adds a hop. The cookie session needs CSRF defences at the BFF, and its CSRF refusals are monitored by origin (Section 46.8.2). A BFF that returns the access token to the SPA "for convenience" is a common mistake: it turns the BFF into a token-mediating backend (Section 46.6.2).
