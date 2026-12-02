# Chapter 6 — Independent technical review

**Chapter reviewed:** `ch06-passwords-and-passwordless-authentication.md` v0.2.0 · **Review date:** 2026-11-21 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 6.1 (Mermaid); Listing 6.1 and Lab 02 (`labs/lab-02-password-auth`, 10 tests); ◐ items in `ch06-review.md` and register C6-01.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** Every parameter in §6.4.1 matches the current OWASP Password Storage Cheat Sheet and every NIST rule in §6.4.2 matches the primary SP 800-63B-4 text. Lab 02 implements what the chapter claims (NFKC normalization, HMAC pepper before Argon2id, upgrade on sign-in, k-anonymity prefix check, per-account exponential delay after five failures and a 20-failure per-source budget, dummy hash, one generic failure message); 10 tests pass; Listing 6.1 is verbatim. Counts: **Critical 0 · Major 0 · Minor 3 · Nit 3**.

## 2. Findings

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| R6-01 | Minor | Chapter overview | "more than 97% … were password spraying or brute force" restates the MDDR 2025 figure in vendor-blog terms. Chapter 1's independent review (R1-03) established Microsoft's own wording: "over 97 percent of identity attacks originate from mass password-guessing attempts". | Use Microsoft's wording, consistent with Chapter 1. |
| R6-02 | Minor | §6.5.2 table, smart cards row | Points to Chapter 31A (device identity). User certificate and smart-card sign-in belongs to Chapter 31 (PKI, X.509 and mutual TLS), which Chapter 5 §5.4.3 already cites for the same mechanism. | Chapter 31. |
| R6-03 | Minor | Back matter | No *Further reading* section. | Add. |
| R6-04 | Nit | §6.4.2 | "Password managers and pasting are allowed" merges a SHALL (password managers and autofill) with a SHOULD (paste). | Distinguish. |
| R6-05 | Nit | §6.2.2, §6.4.1, §6.5.2, §6.6.1, §6.7.1, §6.8.1, §6.9 | Uncaptioned tables. | Phase 6 renumbering. |
| R6-06 | Nit | §6.9 | Threat/control table rather than the full threat-model table; acceptable at Focused depth. | None required. |

Probe points from the self-review: (1) PBKDF2/scrypt/bcrypt minimums — confirmed; (2) NIST on paste and password managers — confirmed, wording refined (R6-04); (3) Entra ID banned-password list — "vendor's banned-password list plus Enterprise One terms" correctly describes Entra Password Protection's global list plus a custom banned-password list. Security advice is sound throughout (no fail-open on the hash path; breach-API outage fails open only to a local blocklist with later re-check, which is a reasonable availability choice for registration).

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| Argon2id m = 19 MiB, t = 2, p = 1; scrypt N = 2^17, r = 8, p = 1; bcrypt ≥ 10 and 72-byte input limit; PBKDF2-HMAC-SHA-256 600,000 | ✔ | cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html |
| 15/8-character minimums; ≥ 64-character maximum SHOULD; no composition rules; no periodic change SHALL NOT; no hints or KBA SHALL NOT; normalization SHOULD; managers/autofill SHALL, paste SHOULD | ✔ | pages.nist.gov/800-63-4/sp800-63b/authenticators/ |
| RFC 9106 recommended settings (t = 1, 2 GiB; t = 3, 64 MiB, p = 4) and dates of RFC 9106/7914/8018 | ✔ (RFC Editor records; consistent with catalogue) | rfc-editor.org |

## 4. Claims not verifiable

None outstanding.
