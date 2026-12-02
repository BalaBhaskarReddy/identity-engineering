# Identity Engineering

**The Complete Guide to Modern Authentication, Authorization, Digital Identity, Federation and Zero Trust**

**Read the book:** <https://balabhaskarreddy.github.io/identity-engineering/>

> **This book is AI generated. Use with caution.** It was produced with an AI model (Claude, by Anthropic) under human
> direction and review, and can contain errors. Check anything you rely on against the primary sources it cites.

Seventy chapters in twelve parts, from the foundations of digital identity to a complete enterprise identity
architecture: authentication and passkeys, OAuth 2.0 and OpenID Connect, SAML and federation, authorization models and
policy engines, machine and workload identity, Zero Trust, identity governance, distributed and multi-tenant identity,
decentralized identity and AI agents, threat detection and response, enterprise implementation, and standards. One
fictional but realistic organization, Enterprise One, runs through every chapter, and every chapter ends with
exercises, an investigation of a real incident and an architecture challenge.

## What is in this repository

| Path | Contents |
|---|---|
| `docs/` | The published HTML edition (served by GitHub Pages) |
| `chapters/` | Chapter manuscripts in Markdown, by part |
| `frontmatter/`, `backmatter/`, `appendices/` | Preface, protocol primer, indexes, Appendices A–C |
| `labs/` | 51 laboratories with automated tests — start with [`labs/README.md`](labs/README.md) |
| `reference-architecture/` | The Enterprise One reference architecture (published as Appendix A) |
| `adr/`, `ARCHITECTURE_DECISIONS.md` | The 22 architecture decision records (published as Appendix C) |
| `terraform/`, `kubernetes/`, `code/` | Infrastructure and code used by the chapters and labs |
| `publication/`, `tools/` | The build pipeline that turns the Markdown into the HTML edition |
| `BIBLIOGRAPHY.md`, `STANDARDS_CATALOGUE.md`, `RESEARCH_REGISTER.md` | Sources, standards status and the research log behind the text |
| `PROGRESS.md`, `LOCAL_VALIDATION.md` | Project records: change log and checks run on real systems |

## Running the labs

```bash
make -C labs setup     # Python 3.12+ virtual environment with pinned dependencies
make -C labs test      # every lab
```

Linux or WSL2 is required; some labs optionally use Docker, kind, Terraform or system packages. See
[`labs/README.md`](labs/README.md).

## Building the HTML edition

```bash
python3 tools/book_index.py && python3 tools/book_matter.py && python3 publication/html/build.py
```

The output goes to `publication/html/site/`; copy it to `docs/` to publish.

## Important notices

- Every key, token, certificate, password, account number and domain in the book and the labs is **illustrative**.
  None is a real credential. Laboratory keys are generated locally and are never committed.
- The laboratory and listing code is **teaching code**: tested, but not production-ready.
- Statements about standards and regulations are as checked in November–December 2026 and are not legal or audit advice.
- Enterprise One and its subsidiaries are fictional.

Licence: fully open — everything in this repository is dedicated to the public domain under
[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) (see `LICENSE`).
