# Chapter 44 — Independent technical review

**Chapter reviewed:** `ch44-directory-services-and-enterprise-identity.md` v0.1.0 · **Review date:** 2026-11-23 · **Reviewer:** independent (did not draft the chapter)
**Scope:** full chapter; Figure 44.0 (`ch44-where`, CD-8), Mermaid Figure 44.1, interactive Figure 44.2 (`ch44-ad-paths`) and static table; Listing 44.1 (generated slapd configuration); Lab 49 (20 tests incl. 8 against a real slapd 2.6.10); register C44-01…C44-07 and the two ◐ Active Directory statements; Gate 11.

## 1. Verdict

**APPROVE WITH MINOR REVISIONS.** AD DS structure, Kerberoasting, Entra ID's role, LDAP specifications (RFC 4510–4519, June 2006), RFC 4513 unauthenticated binds, RFC 4515 escaping, Cloud Sync's architecture, the three hybrid sign-in methods and Microsoft's PHS recommendation, the tier model and enterprise access model, and the Zerologon investigation (Secura; CVSS 10.0; phases 11 Aug 2020 and 9 Feb 2021; `FullSecureChannelProtection`; ED 20-04 of 18 Sep 2020 with the 21 September deadline) match their sources. Both ◐ statements are confirmed and made precise. Listing 44.1 matches the configuration `directory.py` generates (TLS directives precede the ACLs, as shown). Counts: **Critical 0 · Major 0 · Minor 3 · Nit 1**.

## 2. Findings

| ID | Sev. | Location | Finding | Fix |
|---|---|---|---|---|
| R44-01 | Minor | §44.4.1 (◐) | "accounts with directory replication rights can retrieve password material" — true but vague and unverified. | Verified (MITRE ATT&CK T1003.006): DCSync imitates DC replication to retrieve current and historical hashes, including KRBTGT; by default administrators and DC accounts hold the rights; text names "Replicating Directory Changes" and related rights; ◐ → ✔. |
| R44-02 | Minor | §44.4.8 (◐) | "AdminSDHolder-style protection objects" — vague and unverified. | Verified (Microsoft Learn, AD DS Appendix C): SDProp copies AdminSDHolder's permissions to protected accounts and groups every 60 minutes by default; text now states this and the persistence consequence; ◐ → ✔. |
| R44-03 | Minor | §44.7.3 | "federation or B2B guest models for partners" contradicts Chapter 17 (§17.7.3), which rules out guest accounts in the workforce directory, and Enterprise One's AF-06 (partner broker C-06). | Partners through C-06 (AF-06); guest accounts explicitly excluded; AF-06 added to metadata. |
| R44-04 | Nit | §44.4.6 | Separation of production and non-production forests attributed to AP-02, which separates populations (workforce, customer, partner), not environments. | Reworded as the reasoning of AP-02 applied to environments. |

Probe points: '31 applications' is illustrative; §44.5.3 step 4's proxy Kerberos delegation is labelled product-specific, consistent with Chapter 18; the help-desk refusal is described as Lab 49's OpenLDAP behaviour (AD returns the same LDAP result code for an access-denied write); Figure 44.2's static table matches the cards; Tables 44.1–44.4 in reading order.

## 3. Claims verified

| Claim | Outcome | Source |
|---|---|---|
| DCSync: replication API abuse, hashes incl. KRBTGT, default holders | ✔ verified 2026-11-23 (RV7-03) | attack.mitre.org/techniques/T1003/006 |
| AdminSDHolder template permissions; SDProp every 60 min on the PDC emulator; inheritance disabled on protected objects | ✔ verified 2026-11-23 (RV7-04) | learn.microsoft.com AD DS security best practices, Appendix C |
| Enterprise access model | ✔ (C44-01) | learn.microsoft.com |
| Cloud Sync | ✔ (C44-02) | learn.microsoft.com |
| Azure AD → Entra ID, 11 July 2023 | ✔ (C44-03) | news.microsoft.com |
| Zerologon and ED 20-04 | ✔ (C44-04) | secura.com; support.microsoft.com; cisa.gov |
| PHS/PTA/federation; PHS recommendation | ✔ (C44-05) | learn.microsoft.com |
| RFC 4510–4519 | ✔ (C44-06) | rfc-editor.org |
| OpenLDAP behaviour in Lab 49 | ✔ observed (C44-07) | slapd 2.6.10 |

## 4. Claims not verifiable

None outstanding.
