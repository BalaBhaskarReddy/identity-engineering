# Chapter 1 — Independent technical review

**Chapter reviewed:** `ch01-introduction-to-digital-identity.md` v0.2.0 · **Review date:** 2026-11-12 · **Reviewer:** independent (did not draft the chapter)
**Scope:** chapter text, Figures 1.1–1.5 (Mermaid and static fallbacks), HTML interactive figures `publication/html/figures/ch01-*.html`, consistency with `ENTERPRISE_ONE.md`, `TABLE_OF_CONTENTS.md`, `EDITORIAL_GUIDELINES.md`, `LAB_STRATEGY.md`, `RESEARCH_REGISTER.md`.
**Perspectives:** (1) identity/standards, (2) security/attacker, (3) cryptography, (4) software engineering, (5) cloud/platform, (6) operations/SRE, plus copy-edit.

**Method note.** Primary sources were checked by web fetch where reachable (rfc-editor.org, datatracker, w3.org, csrc/nvlpubs.nist.gov, pages.nist.gov, openid.net, cisa.gov, sec.okta.com, Google Cloud/GTIG, Microsoft, Verizon, CrowdStrike, Palo Alto Networks, FIDO Alliance, uber.com, sec.gov) and, for IETF/MCP drafts, by cloning the public GitHub source repositories. A few pages failed to load (CISA AA21-008A page, the full MDDR 2025 PDF, the full DBIR 2026); those claims are listed under "could not verify".

---

## 1. Summary verdict

**REVISION REQUIRED.**

The chapter is well-structured. Its historical dates, standards statuses and most incident descriptions check out against primary sources, which is a strong result for a chapter this dense. It should still not pass yet, for three reasons:

1. **The central argument contradicts the chapter's own data.** Section 1.5.3 says every incident in Table 1.1 exploited a step *other than authentication*. Figure 1.1 and the HTML heat view instead map three of the eight incidents to authentication (step 5), and Uber to authentication only. Section 1.3.3 says "only some" involved defeating a login. This is the thesis of the chapter, so it must be internally consistent.
2. **Three statistical or security-property statements go beyond their sources:**
   - The MFA effectiveness figure is stronger than the source supports.
   - The claim that attackers "overwhelmingly operate as legitimate identities" is inferred from a malware-free detection rate.
   - The statement that the FIDO private key "never leaves" the device is wrong for synced passkeys.

   Learning objective 2 is about using statistics correctly, so the chapter has to model that itself.
3. **Citation and figure problems:**
   - MGM is attributed to a CISA advisory that does not name MGM.
   - The HTML layers figure blurs ID tokens and access tokens, which is a mandatory distinction under editorial guidelines §2.1.

Counts: **Critical 1 · Major 6 · Minor 24 · Nit 8**.

---

## 2. Findings

| ID | Sev. | Persp. | Location | Finding | Evidence | Recommended fix |
|---|---|---|---|---|---|---|
| R1-01 | **Critical** | Security / copy-edit | §1.5.3 para after list; §1.3.3 para after Fig 1.1; Fig 1.1 static table; `ch01-incidents.html` heat panel | §1.5.3 says "Every incident in Table 1.1 exploited a weakness at one of these steps other than authentication itself". That contradicts (a) Figure 1.1, which maps Uber to step 5 only and Midnight Blizzard and Snowflake to step 5 among others; (b) §1.3.3, "Only some of these incidents involved defeating a login"; and (c) the HTML heat view, "Authentication (step 5) was the weak point in three of the eight incidents". The heat panel also says "even in those the damage flowed through other steps", which is false for Uber as mapped (step 5 only). | Internal: lines 90–97, 100, 228; heat-panel text in `ch01-incidents.html`. Uber's own update describes repeated MFA prompts until one was accepted, which is an authentication-step failure (uber.com/newsroom/security-update, updated 19 Sep 2022). | Rewrite §1.5.3 to match the data. Suggested wording: "Three of the eight incidents began with a weak authentication step; in five, the decisive weakness lay elsewhere in the lifecycle…" Then align the §1.3.3 wording and the heat panel, and either add a post-authentication step to Uber (e.g. 9 monitoring) or drop "even in those". |
| R1-02 | Major | Cryptography / identity | §1.4.3, FIDO sentence | "a device holds a private key that never leaves it" is presented as a FIDO property. It is false for synced (multi-device) passkeys, which the same paragraph introduces: their private keys are exported to and synced through a credential provider. The chapter itself says in §1.9 that syncable keys are excluded from AAL3 because AAL3 requires non-exportable keys. This also conflicts with the GLOSSARY entry for passkey ("synced… or bound to a single device"). | pages.nist.gov/800-63-4/sp800-63b §2.3.2: syncable authenticators SHALL NOT be used at AAL3 because they require exportable private keys. GLOSSARY.md "Passkey". | Say that the private key is never revealed to the relying party and is never sent in the ceremony. State that device-bound authenticators keep it in hardware, while synced passkeys replicate it, end-to-end encrypted, through a credential provider. Define passkey per the glossary (synced or device-bound), not as "multi-device FIDO credentials". |
| R1-03 | Major | Security (statistics) | §1.3.2 para 3 | "MFA blocks well over 99 percent of identity-based attacks" [MS-MDDR-2025]. The Microsoft MDDR 2025 announcement I could reach says *phishing-resistant* MFA prevents "up to 99 percent" of these attacks. That is a weaker number, about a narrower control. The ">97% password spray or brute-force" wording also differs from Microsoft's "mass password-guessing attempts". | news.microsoft.com MDDR 2025 release (7 Jan 2026): "Over 97 percent of identity attacks originate from mass password-guessing attempts"; phishing-resistant MFA "has proven to prevent up to 99 percent". Data period Jul 2024–Jun 2025 (matches §1.15). | Quote the exact MDDR wording, with page number, from the full report. If the report really says "over 99%", cite the page. Otherwise write "phishing-resistant MFA prevents up to 99 percent". Use Microsoft's own description of the password-attack share. |
| R1-04 | Major | Security (statistics) | §1.3.2 bullet 2; §1.8 row 6; §1.13 bullet 3 | The chapter infers that once inside, attackers "overwhelmingly operate as legitimate identities… rather than with malware" and calls this "the consistent finding". None of the three cited datasets measures that. CrowdStrike's 82% is the share of detections that were *malware-free*, which also covers hands-on-keyboard activity and living-off-the-land tooling, not only valid-account use. The valid-account figure is 35% of *cloud* incidents. DBIR reports credential abuse at 13% of initial access. | crowdstrike.com 2026 GTR findings blog: "82% of detections were malware-free"; "valid account abuse accounted for 35% of cloud incidents". | Downgrade to what the data supports. For example: "a large and growing share of intrusion activity uses no malware, and valid-account abuse is a leading technique in cloud intrusions". Or add a source that measures post-compromise identity use directly. Apply the same change in §1.8 and §1.13. |
| R1-05 | Major | Identity / security (citation) | Table 1.1 row "Scattered Spider, including MGM Resorts (2023)" | MGM is named, and its help-desk vector stated, with CISA/FBI AA23-320A as the official source. The advisory does not name MGM or any victim in its body; MGM appears only in a reference to a press article. The help-desk account of MGM rests on attacker statements and press reporting. Table 1.1 is introduced as "drawn from official reports". | cisa.gov AA23-320A: TTP is to "convince IT help desk personnel to reset passwords and/or MFA tokens"; no victim named in the body. Revision history confirms the July 2025 update (CISA alert of 29 Jul 2025). | Either remove "including MGM Resorts" and present the row as the Scattered Spider TTP from AA23-320A, or keep MGM with a separate source labelled for what it is (e.g. MGM's SEC filing for the fact of the incident, plus a clearly labelled press/attacker-claim source for the vector). |
| R1-06 | Major | Identity (terminology) | `ch01-layers.html`, steps 3–4 | Step 3 says token services "issue an ID token or access token". Step 4 then says "The request reaches a gateway or service (layer 5) with the token". This implies an ID token may be presented to an enforcement point or API, which editorial guidelines §2.1 forbid ("must never be sent to an API as authorization"). | EDITORIAL_GUIDELINES.md §2.1 Access token / ID token row. | Step 3: "issues an ID token to the client and an access token for the API". Step 4: "…with the access token". |
| R1-07 | Major | Identity / statistics | §1.3.2 para 2 | DBIR headline numbers are confirmed: exploitation 31%, phishing 16%, credential abuse 13%, pretexting 6%. Two sub-claims are not supported by the primary executive summary. (a) "Verizon notes that without the new pretexting category, credential abuse would have been about 16 percent" is supported only by a vendor blog. (b) "pretexting tracked separately at 6 percent" is a figure the executive summary gives for pretexting "in all breaches", which may not be an initial-access share. The sentence also lists 13% before 16%, which implies a ranking that is wrong: phishing is second. The data period is not stated. | verizon.com 2026 DBIR executive summary: exploitation 31% "most common way attackers gain initial access"; phishing "remained at 16%"; pretexting "In all breaches, it reached 6%"; dataset Oct 2024–Nov 2025, more than 22,000 confirmed breaches. Descope blog: "Measured like last year, credential abuse would've landed at 16%" (secondary). | Verify (a) and (b) in the full DBIR and cite page or figure numbers, or delete them. Reorder to "exploitation 31%, phishing 16%, credential abuse 13%". Add the period (Oct 2024–Nov 2025) and the population (confirmed breaches). |
| R1-08 | Minor | Copy-edit / identity | LO 1; §1.4 intro; Fig 1.2; Table 1.2; §1.13 bullet 2; HTML timeline title | The number of evolution stages is inconsistent. LO 1, §1.4 and the figure say *four* stages (host, network, web-federated, cloud-native). §1.4.5 adds a newest stage (agentic). §1.13 lists *five*. Table 1.2 has *six* rows, adding Passwordless. | Internal. | Pick one model, e.g. five stages with passwordless as a sub-stage of web, and apply it everywhere, including the HTML lane names. |
| R1-09 | Minor | Security | §1.5.3 vs Fig 1.1 | Snowflake is mapped inconsistently: the text says "rotation and termination (steps 10 to 13)", while Figure 1.1 says steps 5 and 10. Steps 11–13 are not evidenced by Mandiant. | cloud.google.com Mandiant UNC5537 (10 Jun 2024): no MFA; credentials "had not been rotated"; no network allow lists. | Text: "authentication without MFA and absent rotation (steps 5 and 10)". |
| R1-10 | Minor | Security | Table 1.1 Storm-0558 row | Correct as written. It omits that the key-acquisition path remains undetermined: Microsoft's crash-dump hypothesis was walked back. That is a central lesson of the CSRB report for key custody. | CSRB report (cover date 20 Mar 2024): Microsoft has not determined how the key was obtained; key created 2016, intended for retirement March 2021; flaw in Exchange Online token validation. | Add "(how the key was obtained remains undetermined — CSRB)". |
| R1-11 | Minor | Security | Table 1.1 Okta row | Accurate. Okta presents the personal-Google-account exposure as the "most likely avenue", not as established. Scale is useful context: 134 customers' files were accessed and 5 customers' sessions were hijacked. | sec.okta.com RCA, 3 Nov 2023. | Add "most likely" and the scale figures. Title and date confirmed (closes the self-review follow-up). |
| R1-12 | Minor | Security | Table 1.1 Salesloft row | Accurate. Two gaps: (a) GTIG's assessed objective was harvesting secrets (AWS keys, Snowflake tokens) from the exported data, which is a strong NHI lesson; (b) the Aug 28 update widened scope to Drift Email OAuth tokens for Google Workspace. "Analysed in 52" (AI agents) is a weak fit; 28 (delegation/consent) or 48 (B2B) fits better. | cloud.google.com GTIG, 26 Aug 2025, updated 28 Aug: activity 8–18 Aug 2025; actor searched exported data for AKIA keys and passwords; revocation of Drift access and refresh tokens 20 Aug. | Add the secrets-harvesting point and revise the chapter mapping. |
| R1-13 | Minor | Security (citation) | Table 1.1 Midnight Blizzard row | The "2023–2024" start (late Nov 2023) is not in the cited 25 Jan 2024 post, which gives only detection on 12 Jan 2024. | microsoft.com Security blog, 25 Jan 2024. | Cite Microsoft's 19 Jan 2024 MSRC post or 8-K for the start date, or say "detected January 2024". |
| R1-14 | Minor | Statistics | §1.3.1 para 2 and 4; §1.8 row 5 | Unsupported generalizations: "the majority of interactions… never traverse a corporate network"; "no organization that has counted… finds that people are the majority"; non-human identities are "a leading source of incidents". None has a cited source. | Internal; editorial §1 (no unsupported claims). | Cite, qualify ("in most enterprises"), or remove. |
| R1-15 | Minor | Statistics | §1.3.1; §1.15 [CYBERARK-2026] | The 109:1 ratio and n = 2,930 are confirmed. The report is now published under Palo Alto Networks "Idira" branding, and respondents are described as "cybersecurity leaders". The ratio explicitly includes AI agents. | paloaltonetworks.com/idira identity-security-landscape-report: "outnumber human identities 109:1"; "2,930 global cybersecurity leaders surveyed". | Update the publisher and title as published, and note that AI agents are included in the ratio. |
| R1-16 | Minor | Identity | §1.4.5; timeline | "published its 2026-07-28 revision with a hardened OAuth-based authorization model" misattributes emphasis. The OAuth authorization model dates from 2025-03-26 and 2025-06-18, and CIMD was added in 2025-11-25. In 2026-07-28 the authorization changes are listed as minor changes: `iss` validation per RFC 9207, issuer-bound client credentials, DCR deprecated in favour of CIMD. The major changes are the stateless protocol: handshake and session removal. | MCP repo `docs/specification/2026-07-28/changelog.mdx` (Major changes 1–9 are statelessness/transport; Minor 7–9 and Deprecated 4 are authorization). The revision is labelled "latest" in docs.json. | E.g.: "…whose OAuth 2.1-based authorization profile (since 2025) was tightened again in revision 2026-07-28, which also made the protocol stateless." |
| R1-17 | Minor | Cryptography | §1.9 PQC bullet | Hybrid ML-KEM key agreement (RFC 10024) protects *confidentiality* against harvest-now-decrypt-later. It does nothing for the "long-lived signing keys and certificate hierarchies" named in the next clause, which need PQ *signatures* (ML-DSA). Juxtaposing the two may lead readers to think RFC 10024 addresses identity signing. | rfc-editor.org/info/rfc10024: PQ/T hybrid key agreement, Proposed Standard, Aug 2026. | Separate the two clauses: transport key exchange (RFC 10024) versus signatures and PKI (ML-DSA identifiers; Chapter 60A). Optionally note that IR 8547 points to earlier federal deadlines (EO 14412 / OMB M-26-15), after verifying them. |
| R1-18 | Minor | Cryptography / standards | §1.4.1 | "still requires that stored passwords be salted and hashed… whose cost factor is as high as practical". Salting and hashing are SHALL, but the cost-factor clause is SHOULD. | pages.nist.gov 800-63B §3.1.1.2: cost factor "SHOULD be as high as practical without negatively impacting verifier performance". | "requires… salted and hashed…, and recommends a cost factor as high as practical". |
| R1-19 | Minor | Operations / SRE | Fig 1.3 (static + `ch01-staleness.html`) | The CAEP row ("None"; "Seconds") assumes the API is an SSF receiver that can map a `session-revoked` event to the tokens it holds (needs session or subject correlation). It also assumes event delivery succeeds. For a *disabled account*, RISC `account-disabled` is the closer event. There is no mention of the backstop: token lifetime still bounds exposure if the stream fails. The cache caveat appears only in the HTML note, not in the print caption. The 5-minute design also trades off refresh load on the authorization server. | openid.net SSF 1.0 final (29 Aug 2025); internal. | State the assumptions in the caption (receiver at the enforcement point, delivered event, caches), add "token TTL remains the backstop", and consider RISC account-disabled or both events. |
| R1-20 | Minor | Copy-edit | `ch01-timeline.html` vs Mermaid Fig 1.2 | The print and HTML figures carry different milestone sets. HTML adds Athena 1983, BeyondCorp 2014 (placed in the cloud-native lane), SP 800-207 2020 and SP 800-63-4 2025 (with a 15-character rule). It drops RADIUS 1997, SAML 1.0 2002 and STS 2011. It also gives CTSS as **1962**, whereas the text says "early 1960s" (common sources say 1961). Editorial §8.1 requires that figures state nothing the chapter does not. | Internal; EDITORIAL_GUIDELINES §8.1. | Make the milestone lists identical, use "early 1960s" or a cited year, and move BeyondCorp to the network/Zero Trust lane or drop it. |
| R1-21 | Minor | Software | `ch01-layers.html` vs Mermaid Fig 1.4 | The HTML figure omits the L1→L4 (lifecycle → authorization) and L3→L7 (token services → telemetry) edges that exist in the Mermaid source. Token issuance logging is therefore missing from the interactive version. | Internal. | Add both edges, or remove them from Mermaid, so the two editions agree. |
| R1-22 | Minor | Software | Mermaid Fig 1.2 | Mermaid `timeline` renders sections left to right, so the "Cloud-native" section (2010–2011) appears after the 2022 items and reads as later. The guidelines' `diagrams/ch01-*.mmd` sources are absent (`diagrams/` is empty). | EDITORIAL_GUIDELINES §8. | Add a caption note that the eras overlap, or reorder. Commit the `.mmd` sources. |
| R1-23 | Minor | Cloud / architecture | Fig 1.5 | Agents connect only to workload identity. AP-11 and the reference architecture's AF-15/AF-16 require a delegated token from the workforce or customer plane, which is not shown. No TB-x labels appear, although the metadata lists TB-0, TB-2W, TB-2C, TB-4 and TB-7, and editorial §8 asks for TB-labelled subgraphs and element IDs in captions. | ENTERPRISE_ONE.md §5 (agents: SVID plus delegated token via token exchange), §6. | Add a "delegated token" edge from WIDP/CIAM to agents, and label subgraphs with TB identifiers. |
| R1-24 | Minor | Cloud | §1.4.4 | Fine in substance. "introduced IAM in 2010" refers to a preview; general availability was May 2011, and temporary federation credentials came in Aug 2011. "Kubernetes… moved… to bound, time-limited tokens" has no version or citation. | aws.amazon.com What's New: IAM preview 2 Sep 2010; IAM GA 3 May 2011; IAM identity federation 3 Aug 2011. | "(preview 2010, GA 2011)". Add the Kubernetes release in which bound tokens and no-auto-generated secrets became defaults, with a citation, or defer to Chapter 33. |
| R1-25 | Minor | Identity / standards | §1.4.2 | NTLM shipping with NT 3.1 is backed only by [MS-ADTS], which specifies AD, not NTLM. RADIUS RFC 2865 is said to formalize AAA, but accounting is RFC 2866. | Spec scope. | Cite MS-NLMP for NTLM, and say "RFC 2865 (with accounting in RFC 2866)". |
| R1-26 | Minor | Identity | §1.9 bullet 2 heading | "Wallets and verifiable credentials are standardized" overstates. The bullet itself notes that SD-JWT VC is a draft; Token Status List is not yet an RFC. | SD-JWT VC repo tags: draft-ietf-oauth-sd-jwt-vc-24 (4 Nov 2026), still a draft. | "…are largely standardized". |
| R1-27 | Minor | Standards / copy-edit | §1.9; §1.15 | Citation hygiene. RFC 9901, RFC 10024, SSF/CAEP/RISC, OpenID4VCI/VP, HAIP, VCDM 2.0, RFC 1510/1487/2058/5849/6750, the Jericho Forum and Kindervag are cited in the text but have no §1.15 key. RFC 9901 has no status label. §1.15 has no URLs or access dates (editorial §7). The chapter's own §1.10.3 promises a status and check date for every specification. | EDITORIAL_GUIDELINES §6–7. | Add the entries with status labels, URLs and access dates. |
| R1-28 | Minor | Copy-edit | Throughout | Acronyms are not expanded at first use: W3C (l.163), OASIS (l.157), PCI DSS (l.308), CI/CD (l.306), TLS (l.392), NIST IR (l.392). SSF/CAEP/RISC first appear at l.219/278 but are expanded only at l.389. The self-review states OASIS and SSF/CAEP/RISC were fixed. | EDITORIAL_GUIDELINES §2.3. | Expand at first prose or table use. |
| R1-29 | Minor | Copy-edit | §1.6.1 layer table, §1.8, §1.10.2, §1.15 | Four tables have no number or caption (Gate 9). | QUALITY_CHECKLIST Gate 9. | Number and caption them (Tables 1.4–1.7), or merge the layer table into Figure 1.4. |
| R1-30 | Minor | Copy-edit | Cross-references throughout | All chapter references use *authoring* numbers (4A, 12A, 52A, 64). TABLE_OF_CONTENTS §3 says publication numbers differ from 4A onwards (for example, authoring 64 is publication 70). `publication/html/build.py` does no renumbering. The cross-references themselves resolve correctly against the authoring TOC. | TABLE_OF_CONTENTS.md §3; build.py. | Decide the published numbering scheme and add a renumbering pass. Until then, flag the issue in CROSS_REFERENCES. |
| R1-31 | Minor | Operations | §1.10.3 | "three optional laboratories use a costed, disposable AWS account" does not match LAB_STRATEGY §5.3. That section lists two cloud labs (22, 42) plus optional parts of 25, 33 and 58. | labs/LAB_STRATEGY.md §5.3. | Align the count and wording. |
| R1-32 | Nit | Identity | §1.4.4 | The WG name is "Workload Identity in Multi System Environments" (no hyphen). | draft-ietf-wimse-arch source: `workgroup: "Workload Identity in Multi System Environments"`. | Match the official name. |
| R1-33 | Nit | Identity | §1.15 [NIST-NCCOE-AGENT-2026] | The CSRC path marks this as an initial public draft (`…/2026/02/05/…/ipd`). | csrc.nist.gov listing. | Label it "concept paper, initial public draft for comment". |
| R1-34 | Nit | Copy-edit | §1.11 Ex 1 | Asks for "every category of principal in Table 1.2's 'characteristic credential' column". That column lists credentials, not principals. | Internal. | Reword, or point to Chapter 3's taxonomy. |
| R1-35 | Nit | Copy-edit | §1.12 Q10 | Asks for the status of OAuth 2.1, which the chapter never states. RESEARCH_REGISTER #1 (rev -15) is stale: the WG repository tags show -16 (2 Sep 2026) and -17 (30 Oct 2026). | oauth-wg/oauth-v2-1 git tags. | State its status in §1.9, or drop it from Q10. Update the register. |
| R1-36 | Nit | Security | §1.5.1 | "placed identity as the first of the five pillars" could be read as a priority ranking. | CISA ZTMM v2.0. | "…lists identity among its five pillars (Identity, Devices, Networks, Applications and Workloads, Data)". |
| R1-37 | Nit | Copy-edit | §1.4.1 | "Forty-six years later" depends on the exact 63B-4 date (2025). It will read oddly on a 2027 reprint. | — | Use "In 2025, NIST…". |
| R1-38 | Nit | Statistics | §1.4.3 FIDO figures | Confirmed. The 36% comes from the Passkey Index page; the 7 billion figure appears in the 15 Oct 2026 blog post, not on the index page. | fidoalliance.org Passkey Index 2026; "7 billion passkeys and counting" (15 Oct 2026). | Cite both URLs separately. |
| R1-39 | Nit | Cloud | §1.3.1 | "An IP address identifies a workload for minutes, not years" is rhetorical. | — | "…can identify a workload for minutes…". |

---

## 3. Claims verified as correct

| Claim | Source checked |
|---|---|
| WebAuthn Level 3 W3C Recommendation, 25 Aug 2026 | w3.org/TR/webauthn-3 ("This version" REC-webauthn-3-20260825) |
| NIST IR 8547 final 27 Oct 2026; quantum-vulnerable algorithms deprecated after 2030 and disallowed after 2035 (applies to all strengths, not only 112-bit) | csrc.nist.gov/pubs/ir/8547/final; nvlpubs PDF Tables 2 and 4 |
| RFC 10024, PQ/T hybrid key agreement for TLS 1.3, Proposed Standard, Aug 2026 (X25519MLKEM768 etc.) | rfc-editor.org/info/rfc10024 |
| SD-JWT is RFC 9901; SD-JWT VC still an Internet-Draft | draft-ietf-oauth-sd-jwt-vc-24 normatively cites RFC9901 (GitHub source) |
| SSF 1.0 dated 29 Aug 2025 (final URL) | openid.net/specs/openid-sharedsignals-framework-1_0-final.html |
| HAIP 1.0 Final (Dec 2025); OpenID4VCI 1.0 Final approved | openid.net spec page and announcement titles |
| WIMSE architecture is draft-ietf-wimse-arch-08, 6 Jul 2026, WG document, Informational | datatracker; GitHub tag dates |
| Transaction Tokens not an RFC (rev -11, 30 Jul 2026, waiting for write-up) | datatracker |
| MCP revision 2026-07-28 exists and is labelled latest (see R1-16 on characterization) | MCP spec repository |
| NIST NCCoE agent identity concept paper, 5 Feb 2026 | csrc.nist.gov listing; NIST news item |
| SP 800-63B-4 §3.1.1.2 password verifiers (salt and hash SHALL); §2.3.2 syncable authenticators SHALL NOT be used at AAL3 and AAL3 requires a non-exportable key | pages.nist.gov/800-63-4/sp800-63b |
| DBIR 2026: exploitation 31%, credential abuse 13%, phishing 16%, pretexting 6% | verizon.com 2026 DBIR executive summary |
| CrowdStrike 2026 GTR: 82% of detections malware-free; valid account abuse 35% of cloud incidents; calendar 2025 | crowdstrike.com 2026 GTR findings blog |
| MDDR 2025 data period Jul 2024–Jun 2025; >97% of identity attacks are password-guessing | news.microsoft.com MDDR 2025 release |
| 109:1 machine-to-human ratio, n = 2,930 | paloaltonetworks.com/idira landscape report |
| FIDO: ~7 billion passkeys estimated (15 Oct 2026); Passkey Index from 15 services; 36% of successful sign-ins | fidoalliance.org (blog and Passkey Index 2026) |
| CSRB report dated 20 Mar 2024; 2016 consumer MSA key; Exchange Online token-validation flaw | CSRB report PDF (cisa.gov) |
| Okta RCA title and date 3 Nov 2023; service-account credentials in personal Google profile; HAR session tokens | sec.okta.com |
| Midnight Blizzard post 25 Jan 2024; password spray against a legacy test-tenant account without MFA; legacy OAuth app with elevated access; malicious OAuth apps; full_access_as_app | microsoft.com Security blog |
| Mandiant UNC5537 10 Jun 2024; infostealer credentials from as early as Nov 2020; no MFA, no rotation, no allow lists | Google Cloud / Mandiant blog |
| GTIG UNC6395 title, 26 Aug 2025, updated 28 Aug | Google Cloud / GTIG blog |
| CISA AA23-320A released 16 Nov 2023, updated 29 Jul 2025; help-desk reset TTP | cisa.gov advisory and 29 Jul 2025 alert |
| Uber update (19 Sep 2022 revision) filed as Exhibit 99.1 to Form 8-K; MFA-fatigue sequence | uber.com newsroom; sec.gov EDGAR ex99-1 |
| SPIFFE/SPIRE CNCF graduation 2022 (20 Sep 2022) | cncf.io announcement |
| AWS IAM 2010 (preview), STS temporary credentials 2011 | aws.amazon.com What's New |
| Enterprise One figures (Table 1.3), AP-01/02/04/08/11 wording, "eleven principles" | reference-architecture/ENTERPRISE_ONE.md §1, §2, §5 |
| All chapter cross-references resolve to TOC chapters with matching subjects (authoring numbering) | TABLE_OF_CONTENTS.md |
| Figure 1.3 arithmetic (38 min; 3 min) and HTML/static agreement; figure numbering 1.1–1.5 consistent across editions | internal |

## 4. Claims I could not verify

- **CISA AA21-008A** title, date and the "control of on-premises federation servers" wording: the page failed to load. The claim is consistent with my background knowledge but was not checked.
- **MDDR 2025 "MFA blocks well over 99 percent"**: not found in the accessible Microsoft material, which says the opposite (see R1-03). The full report was not reachable.
- **DBIR 2026** "credential abuse would have been 16% without pretexting", and whether the 6% pretexting figure is an initial-access share (R1-07): the full report was not reachable.
- **NIST SP 800-63-4 publication date** (register: 31 Jul 2025): the pages.nist.gov page does not state it.
- **Historical items** that are consistent with standard references but were not re-fetched: the CTSS anecdotes (correctly labelled as oral history); Morris & Thompson in CACM 22(11); RFC 1510/1487/2058/2865/4120/4511 dates and statuses; SAML 2.0 March 2005; OIDC Core 26 Feb 2014; WebAuthn L1 4 Mar 2019; passkey commitment 5 May 2022; IRSA Sep 2019; EKS Pod Identity Nov 2023; Jericho Forum 2004; Kindervag 2010; BeyondCorp *;login:* Dec 2014; SP 800-207 Aug 2020; M-22-09 26 Jan 2022; ZTMM v2 Apr 2023; Liberty Alliance 2001; FIDO formed 2012 and launched 2013; NTLM in NT 3.1 1993.
- **OpenID4VP 1.0 Final (Jul 2025)**: not separately fetched.
- **EO 14412 / OMB M-26-15 PQC deadlines**: mentioned in IR 8547 per the fetched PDF, but not checked at source. They are not currently cited by the chapter.

---

## Fix verification (2026-11-12)

**Checked:** chapter v0.3.0 against v0.2.0 (`archive/ch01-v0.2.0/`); the four HTML figures; `diagrams/ch01-figure-1-{2,4,5}.mmd`, which are byte-identical to the chapter's Mermaid blocks; the disposition table in `ch01-review.md`; and BIBLIOGRAPHY.md. New citations were checked against rfc-editor.org, the MCP spec repository, Palo Alto Networks and The Open Group. Forrester could not be checked directly; see V-11.

**Verdict after fixes: APPROVE WITH MINOR REVISIONS.**
- All Critical and Major findings are resolved.
- 35 of 39 findings are RESOLVED, 4 are PARTIAL (all Minor), and none is NOT RESOLVED.
- The revision introduced 1 new Minor finding and 10 Nits (V-01 to V-11).
- None of the new findings is Critical or Major.

### Status of R1-01 to R1-39

| ID | Status | Evidence |
|---|---|---|
| R1-01 | RESOLVED | §1.3.3, §1.5.3, Fig 1.1 and the heat panel now agree: 3 incidents involve step 5, Uber is the only login-only case, 5 have no login step. The remaining issue with the Okta mapping is raised separately as V-01. |
| R1-02 | PARTIAL | §1.4.3 now separates device-bound keys from synced ones. It still says "multi-device FIDO credentials, now called passkeys", which conflicts with the GLOSSARY definition (a passkey may also be device-bound). |
| R1-03 | RESOLVED | Now reads "*phishing-resistant* MFA prevents up to 99 percent" and "mass password-guessing attempts", which matches Microsoft's wording. |
| R1-04 | RESOLVED | "Overwhelmingly" is gone from §1.3.2, §1.8 and §1.13. The text now says "most detections… are malware-free" and gives valid-account abuse as a leading pattern in cloud incidents. |
| R1-05 | RESOLVED | MGM no longer appears in the chapter or in any figure (grep finds no matches). |
| R1-06 | RESOLVED | Layers figure, steps 3–4: "an ID token to the client and an access token for the API… never the ID token". |
| R1-07 | RESOLVED | Ranking is now 31/16/13; pretexting is given as "6 percent of breaches"; the vendor-blog 16% is removed. See V-08 for a wording nit. |
| R1-08 | RESOLVED | LO 1, §1.4, Fig 1.2 (five sections), Table 1.2 (passwordless shown as a phase of web), §1.13 and the HTML lanes all use five stages. |
| R1-09 | RESOLVED | §1.5.3 now gives Snowflake as steps 5 and 10, matching Fig 1.1. |
| R1-10 | RESOLVED | Table 1.1 and HTML: "how it was obtained remains undetermined". |
| R1-11 | RESOLVED | "most likely" added, with 134 customers' files accessed and 5 customers' sessions hijacked. Both figures match the Okta RCA of 3 Nov 2023. |
| R1-12 | RESOLVED | Secrets-harvesting sentence added; chapters now 15, 28, 29, 48 in both the table and the figure. |
| R1-13 | RESOLVED | Now "detected January 2024", with a 12 Jan 2024 note in §1.15. |
| R1-14 | RESOLVED | Now "many interactions" and "far outnumber people in most surveys"; the universal claim is removed. |
| R1-15 | PARTIAL | Body text is correct: Palo Alto Networks completed its CyberArk acquisition on 11 Feb 2026 (paloaltonetworks.com press release). §1.15, however, says "Palo Alto Networks (formerly CyberArk)", which is wrong because Palo Alto Networks was never CyberArk. BIBLIOGRAPHY still reads "CyberArk (Palo Alto Networks)". |
| R1-16 | RESOLVED | Now "used OAuth-based authorization since 2025; 2026-07-28 mainly makes the protocol stateless". MCP repo: 2025-03-26 changelog "Added a comprehensive authorization framework based on OAuth 2.1". See V-07. |
| R1-17 | RESOLVED | §1.9 now separates key agreement (RFC 10024) from signatures (ML-DSA). |
| R1-18 | RESOLVED | Now "recommends a cost factor as high as practical". |
| R1-19 | RESOLVED | Print caption and HTML now state the receiver assumption, the token-lifetime backstop, caches, refresh load, and the RISC account-disabled event. |
| R1-20 | RESOLVED | **Print and HTML timelines carry the same 19 milestones.** The only difference is that print merges "SP 800-63-4 final" and "SSF/CAEP/RISC final" into one 2025 entry. CTSS is "Early 1960s"; BeyondCorp, SP 800-207 and IR 8547 are removed. Residual wording issue in V-09. |
| R1-21 | RESOLVED | `life2` (L1→L4) and `issueLog` (L3→L7) paths added and used in steps 2 and 5. |
| R1-22 | RESOLVED | Caption explains the overlap; three `.mmd` files exist and match the chapter. |
| R1-23 | RESOLVED | Figure 1.5 has dashed "delegated tokens" edges from WIDP and CIAM to AGT, TB labels in the subgraph titles, and C-IDs in the caption; C-19 added to the metadata. |
| R1-24 | RESOLVED | "preview in 2010… generally available in 2011… later that year" matches AWS What's New. Kubernetes releases deferred to Chapter 33. |
| R1-25 | RESOLVED | [MS-NLMP] and [RFC2866] added. RFC 2866 confirmed as Informational, June 2000 (rfc-editor.org). See V-10. |
| R1-26 | RESOLVED | "largely standardized"; Token Status List added as still a draft. |
| R1-27 | PARTIAL | §1.15 rows added with status labels and an access date. URLs are still missing, and several new keys are absent from BIBLIOGRAPHY.md (see V-02). |
| R1-28 | RESOLVED | W3C, OASIS, PCI DSS, CI/CD, TLS, IR, CAEP/RISC/SSF are now expanded at first prose or table use. New gap: ML-DSA (V-06). |
| R1-29 | RESOLVED | Tables 1.4–1.7 are numbered and captioned. |
| R1-30 | PARTIAL | §1.10.3 now tells readers that chapter numbers are authoring numbers. The renumbering pass is deferred to the Phase 6 build, which is acceptable for this stage. |
| R1-31 | RESOLVED | "two laboratories, and optional parts of three others" matches LAB_STRATEGY §5.3. |
| R1-32 | RESOLVED | Now "Workload Identity in Multi System Environments". |
| R1-33 | RESOLVED | Now "initial public draft for comment". |
| R1-34 | RESOLVED | Exercise 1 now asks for categories of principal and uses the credential column only as a prompt. |
| R1-35 | RESOLVED | §1.9 OAuth 2.1 bullet added; RESEARCH_REGISTER C2-10 records -17. |
| R1-36 | RESOLVED | Now "listed identity among the five pillars", with the five named. |
| R1-37 | RESOLVED | Now "In 2025…". |
| R1-38 | RESOLVED | [FIDO-2026] now names the blog post of 15 Oct 2026 and the separate Passkey Index. |
| R1-39 | RESOLVED | Now "may identify a workload for only minutes". |

### New findings introduced by the revision

| ID | Sev. | Location | Finding | Evidence | Fix |
|---|---|---|---|---|---|
| V-01 | Minor | §1.3.3, §1.5.3, Fig 1.1, heat panel | The new count ("five exploited no login weakness at all") puts Okta in that group. But Okta's attacker logged into the support system with a stolen service-account username and password. That is the same pattern that maps Snowflake (stolen passwords) and Midnight Blizzard (sprayed password) to step 5. The mapping criterion is therefore inconsistent. | sec.okta.com RCA: the service-account credentials were saved in a personal Google profile and then used by the attacker. | Either add step 5 to Okta (giving "four began with a weak or stolen login credential") or state the criterion, e.g. that a step counts only where an authentication control was missing or defeated. Then align the text, Fig 1.1 and the heat panel. |
| V-02 | Nit | §1.15 lead-in; BIBLIOGRAPHY.md | §1.15 now says "Full entries, with URLs, are in the bibliography", which is not yet true. BIBLIOGRAPHY.md has no entries for MS-NLMP, RFC5849, RFC6750, RFC1510, RFC1487, JERICHO-2004, Kindervag2010, W3C-VCDM-2 or the OpenID4VC keys, and existing entries lack URLs. This is the open part of R1-27. | grep of BIBLIOGRAPHY.md. | Add the entries and URLs, or soften the sentence until they exist. |
| V-03 | Nit | §1.15 [CYBERARK-2026]; BIBLIOGRAPHY | "Palo Alto Networks (formerly CyberArk)" is inaccurate, and the label disagrees with the bibliography. CyberArk remains a standalone platform within Palo Alto Networks. | Palo Alto Networks press release, 11 Feb 2026. | Use "CyberArk (a Palo Alto Networks company)" in both places. |
| V-04 | Nit | §1.15 [RFC1510]/[RFC1487] | "Historical" is not the RFC Editor term ("Historic"), and editorial §6 asks that the replacement be named. | rfc-editor.org: RFC 1510 is Historic, obsoleted by RFC 4120 and RFC 6649. RFC 1487 is Historic, obsoleted by RFC 1777. The new RFC 2865 note ("obsoletes 2138, which obsoleted 2058") is correct. | Use "Historic (obsoleted by RFC 4120 / RFC 1777)". |
| V-05 | Nit | §1.9 OAuth bullet | RFC 9700 has no status label and no Table 1.7 entry. | rfc-editor.org: RFC 9700, *Best Current Practice for OAuth 2.0 Security*, Jan 2025, BCP 240. | Write "(RFC 9700, BCP 240)" and add the Table 1.7 entry. |
| V-06 | Nit | §1.9 PQC bullet | ML-DSA is not expanded. | Editorial §2.3. | Expand as Module-Lattice-Based Digital Signature Algorithm (ML-DSA, FIPS 204). |
| V-07 | Nit | §1.4.5; HTML timeline | "OAuth-based authorization since 2025" is verified (2025-03-26). However, MCP makes authorization optional, so readers may assume every MCP server uses OAuth. | MCP 2026-07-28 `basic/authorization`: "Authorization is **OPTIONAL** for MCP implementations." | Write "has defined an optional OAuth-based authorization profile since 2025". |
| V-08 | Nit | §1.3.2 | "so its credential-abuse figure is not directly comparable with earlier editions" states a causal link that the primary executive summary does not make. | Verizon 2026 DBIR executive summary. | Write "may not be directly comparable", or cite the DBIR page that says so. |
| V-09 | Nit | `ch01-timeline.html` panels | Two panel texts still state things the chapter does not (editorial §8.1). WebAuthn L3 "standardizes passkey features browsers had already shipped" is unsourced. EKS Pod Identity "without a per-cluster OIDC trust" is accurate but absent from §1.4.4. | Internal. | Remove these two statements, or add the Pod Identity point to §1.4.4. |
| V-10 | Nit | §1.4.2 [MS-NLMP] | MS-NLMP supports the NTLM protocol citation. I could not confirm that it states that NTLM shipped with Windows NT 3.1 in 1993. | MS-NLMP pages reviewed list no product versions. | Keep the citation for the protocol and add a source for the date, or drop the date. |
| V-11 | Nit | §1.5.1 [JERICHO-2004], [Kindervag2010] | The Kindervag title (*No More Chewy Centers: Introducing the Zero Trust Model of Information Security*, Forrester, 2010) matches secondary listings, and ISC2 attributes the term to a 2010 Forrester report by Kindervag. The Forrester page itself was not checked. For the Jericho Forum, The Open Group's 2013 sunset post implies the work began around 2003. "Founded in 2004" (its formal launch) is the commonly cited date and is acceptable. | isc2.org "15 Years of Zero Trust"; blog.opengroup.org, 29 Oct 2013. | Optional: write "launched in 2004". Add the Forrester report date and URL in the bibliography. |

### Requested spot-checks

| Item | Result |
|---|---|
| Kindervag 2010 Forrester report title | Matches secondary sources; the year is confirmed by ISC2. Forrester primary not accessible (V-11). |
| Jericho Forum, 2004, The Open Group | Acceptable. It operated as a forum within The Open Group; work began around 2003 (V-11). |
| MS-NLMP | It is the right specification for NTLM; the 1993 date is not supported by it (V-10). |
| RFC 2866 | Correct: RADIUS Accounting, June 2000, Informational. |
| RFC 5849 status | Correct: Informational, April 2010. It was obsoleted by RFC 6749, which the row could mention. |
| RFC 1487 "since obsoleted" | Correct: Historic, obsoleted by RFC 1777. The label wording needs fixing (V-04). |
| Okta 134 / 5 | Correct (Okta RCA, 3 Nov 2023). |
| "Palo Alto Networks (which acquired CyberArk)" | Correct in the body text (completed 11 Feb 2026). The §1.15 label is wrong (V-03). |
| MCP OAuth-authorized since 2025 | Correct: the OAuth 2.1-based framework was added in 2025-03-26. Authorization is optional (V-07). |
| Print and HTML timelines identical | Yes: the same 19 milestones (R1-20). |
| Lifecycle step names "rotation" and "revocation" (§1.5.3) | Consistent with the figures and the heat panel. Wider scope noted (credentials and keys; credentials, sessions, tokens and delegations). |

---

## Delta review (2026-11-21)

**Chapter reviewed:** v0.4.0 (ten-part restructure of v0.3.1) · **Reviewer:** independent (did not draft or restructure the chapter) · **Scope:** new text in 1.2 Foundations, 1.3 Mental models, 1.4/1.5 bridging text, 1.6.1, 1.7 Trade-offs, 1.9.1, 1.10.2–1.10.3; integrity of the restructure (section, figure and table references, ordering, orphaned or duplicated text) against `archive/ch01-v0.3.1/`; interactive figures.

**Method.** Paragraph-level comparison of v0.4.0 with v0.3.1: every paragraph of v0.3.1 survives unchanged apart from headings and renumbered references, so no text was lost or duplicated. Figures 1.1–1.5 and Tables 1.1–1.7 are numbered in document order. Mermaid: 3 blocks parse. No listings, no labs. No ◐ claims in the chapter text; the only open ◐ items are bibliography URLs for some reports (BIBLIOGRAPHY §2.7, a Phase 6 copy-edit item, not load-bearing).

**Verdict: APPROVE WITH MINOR REVISIONS.** Counts: Critical 0 · Major 0 · Minor 4 · Nit 1.

| ID | Sev. | Location | Finding | Required fix |
|---|---|---|---|---|
| D1-01 | Minor | "The future of digital identity" (unnumbered, after 1.10); Figure 1.2 caption | The restructure left the former §1.9 as an unnumbered section between Practice and Key takeaways, outside the ten-part structure (EDITORIAL_GUIDELINES §3 allows only overview, objectives, takeaways, reading and references as unnumbered matter). The Figure 1.2 caption still says "post-quantum milestones in Section 1.9", which is now the Security part. | Make it §1.1.5 (it continues the evolution story of 1.1.4) and point the caption at Section 1.1.5. |
| D1-02 | Minor | 1.3.4 "Roles, not products" | The only mental model without a bold **Rule:** (EDITORIAL_GUIDELINES §3). | Add a rule. |
| D1-03 | Minor | 1.7.1 closing sentence | "Every chapter ends its Trade-offs part with a decision table of this shape: the options, when to choose each, and what each costs" — the table above it has columns Decision / Typical options / Where treated, not that shape. | Say that later chapters carry the fuller decision table. (The pointer table is appropriate for an introductory chapter.) |
| D1-04 | Minor | `publication/html/figures/ch01-timeline.html` note | The interactive figure was not updated by the restructure: "Sections 1.4.1–1.4.5; Zero Trust … Section 1.5.1 … post-quantum … Section 1.9". | Sections 1.1.4.1–1.1.4.5, 1.3.5.1, 1.1.5. |
| D1-05 | Nit | 1.2.1 | "Every later chapter opens with a list like this one" — 1.2.1 is a note, not a list, and later chapters carry it in Foundations. | Reword. |

Checked and correct: 1.5.1 worked request (matches the layers in Table 1.4 and Chapter 4's walk-through); 1.6.1 examples are illustrative and consistent with Table 1.1; 1.9.1 attack surface matches Table 1.1 except that no proofing incident is listed ("for each" softened to "most of these stages", folded into D1-03's fix set); the investigation and architecture challenge reference sections that exist (1.1.3, 1.4.1, 1.8.3). Every new mental-model rule is sound security guidance.

**Claims verified:** none new (the new text introduces no new external facts). **Claims not verifiable:** none.
