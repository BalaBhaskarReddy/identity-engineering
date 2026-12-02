# Chapter 38 — Independent technical review

**Chapter reviewed:** `ch38-nist-zero-trust-and-beyondcorp.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 38.0 (`ch38-where`, CD-7), interactive Figure 38.2 (`ch38-pe-pa-pep`) and static table; Listings 38.1 (Rego) and 38.2 (Python); Lab 27 (8 Rego + 10 Python tests); register C37-01, C38-01…C38-05; ENTERPRISE_ONE §13 C-19 SSH gateway; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** The PE/PA/PEP roles, the PDP, control and data planes, the PEP split into client and resource sides, the five trust-algorithm input categories, the eight information sources (Table 38.2 matches SP 800-207 §3.1's list), the three approaches and four deployment models (§3.2), and the BeyondCorp 2014 component list (Table 38.4) match their sources; the Cloudflare November 2023 investigation is accurate to Cloudflare's 1 February 2024 post. Listing 38.1 is verbatim from `zt.rego` (checked by script; listing.py checks Python only) and Listing 38.2 verbatim (listing.py OK). Counts: **Critical 0 · Major 0 · Minor 2 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R38-01 | Minor | §38.5.3 steps 2–3 | The access client presents "her current ID token" to the SSH gateway. An ID token is addressed to the client that requested it and is not an access credential for another component (Chapter 16's rule); the gateway needs a token whose audience is the gateway. | Access token issued by C-01 to the access client with the gateway as audience; gateway validates signature, issuer, audience, expiry. |
| R38-02 | Minor | §38.5.3; ENTERPRISE_ONE §4 and §13; canonical.py | The C-19 SSH gateway was recorded in §13 but not in the C-19 inventory row or the CD-1 node description, and nothing separated it from the PAM session gateway C-13 (Chapter 43 proxies SSH for privileged sessions) — a reader could take a shared host account reached through C-19 for privileged access. | `svc-batch-ops` stated as an unprivileged operations account; root/administrative access to enclave hosts goes through C-13 (AF-07, AZ-08). ENTERPRISE_ONE C-19 row and canonical CD-1 description updated; §13 records the boundary. |
| R38-03 | Nit | Front matter | AF-03 listed but not depicted. | Removed. |

Probe points: Table 38.3's agent/gateway row and §38.5.3 now agree with ENTERPRISE_ONE §13 (C-19 SSH gateway; enclave SSH CA key in C-26); OpenSSH user certificates carry the identity in the key ID and the account in principals, and hosts trust the CA via a trusted-CA list rather than `authorized_keys` — described correctly; Google's commercial product names are deliberately not stated (acceptable). Listing 38.1 length (46 lines) is justified — it is the whole trust algorithm the text discusses. Tables 38.1–38.7 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| SP 800-207 components, information sources, approaches, deployment models, trust algorithm | ✔ (C37-01, C38-04) | nvlpubs.nist.gov |
| SP 1800-35 final June 2025, 19 builds, 24 collaborators | ✔ (C38-02) | nist.gov news, 11 Jun 2025 |
| SP 800-207A, September 2023 | ✔ | STANDARDS_CATALOGUE |
| BeyondCorp papers, principles, access proxy as web proxy and SSH gateway | ✔ (C38-01) | Google BeyondCorp archive; research.google |
| BeyondCorp 2014 components | ✔ (C38-05) | USENIX ;login: Dec 2014 |
| Cloudflare 14–24 Nov 2023 incident details | ✔ (C38-03) | blog.cloudflare.com, 1 Feb 2024 |

## 4. Claims not verifiable

None outstanding.
