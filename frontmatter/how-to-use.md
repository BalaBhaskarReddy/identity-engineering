# How to use this book

The book can be read from beginning to end as a textbook, or entered at any chapter as a reference. Each chapter says
what to read first (in its *Before you read* section) and links to everything it builds on.

## Reading paths

Read in order if identity is new to you: Parts I to IV build every later part. Otherwise, start from your role.

| If you are… | Start with | Then |
|---|---|---|
| New to identity, or using the book as a course | Part I (Chapters [1](ch01.html)–[4A](ch04a.html)) | Parts II–IV in order, then any part |
| An identity or IAM architect | [1](ch01.html), [4](ch04.html), [37](ch37.html), [57](ch57.html) | Parts III, IV and VII; [64](ch64.html) as the capstone |
| A software or API engineer | [2](ch02.html), [12A](ch12a.html), [13](ch13.html)–[16](ch16.html) | [45](ch45.html), [46](ch46.html), [21](ch21.html), [27](ch27.html) |
| A platform, cloud or DevSecOps engineer | [4A](ch04a.html), [29](ch29.html)–[36](ch36.html) | [58](ch58.html), [59](ch59.html), [60](ch60.html), [60A](ch60a.html) |
| A security engineer or consultant | [10](ch10.html), [14](ch14.html), [38](ch38.html)–[40A](ch40a.html) | Part X ([53](ch53.html)–[56](ch56.html)), [52A](ch52a.html) |
| Responsible for governance or compliance | [41](ch41.html)–[43](ch43.html), [55](ch55.html) | [61](ch61.html), [62](ch62.html) |
| A technology leader | [1](ch01.html), [37](ch37.html), [57](ch57.html) | [62](ch62.html), [63](ch63.html), [64](ch64.html) |

*Table 0.2 — Suggested reading paths.*

The [Detailed contents](contents.html) lists every section; the [Subject index](subject-index.html) finds a term
across chapters.

## How each chapter is built

Every chapter follows the same ten parts, in the same order, so that you always know where to look:

1. **Why** — the problem, its history and the forces behind it.
2. **Foundations** — *Where this sits* (Figure N.0), what to read first, key terms.
3. **Mental models** — the few ideas that make the mechanics easy to remember.
4. **Mechanics** — how it works, from first principles to the details that matter.
5. **End-to-end flows** — at least one flagship scenario walked through completely, including what happens when a step
   fails.
6. **Failure modes** — operational failures and common mistakes.
7. **Trade-offs** — the decisions, the options, and **when not to use it**.
8. **Production reality** — operations, scale, vendors and migration.
9. **Security** — threats and controls.
10. **Practice** — the laboratory, exercises, an investigation of a real incident and an architecture challenge. Chapter 64, the capstone, is the exception: the whole architecture is its exercise, so it closes with a scoring rubric instead of exercises and an architecture challenge.

**Where this sits.** Figure N.0 of every chapter highlights the part of one of nine *canonical diagrams* that the
chapter is about. The canonical diagrams (CD-1 to CD-9) are collected in [Appendix B](canonical.html).

**Flagship scenarios.** Ten scenarios recur across the book; each is walked through end to end by an *owner* chapter
and extended by others.

| Scenario | What happens | Owner |
|---|---|---|
| FS-01 | A new employee joins (HR record to first sign-in) | [19](ch19.html) |
| FS-02 | Passkey sign-in | [8](ch08.html) |
| FS-03 | Accessing an enterprise SaaS application through federation | [17](ch17.html) |
| FS-04 | A mobile app calls a backend API | [14](ch14.html) |
| FS-05 | Service-to-service call with workload identity | [30](ch30.html) |
| FS-06 | A Kubernetes workload obtains identity and calls an external service | [33](ch33.html) |
| FS-07 | An authorization engine evaluates a request | [27](ch27.html) |
| FS-08 | An employee leaves and access is revoked everywhere | [19](ch19.html) |
| FS-09 | A compromised refresh token is detected and revoked | [10](ch10.html) |
| FS-10 | An AI agent acts for a user under delegated permissions | [28](ch28.html) |

*Table 0.3 — The ten flagship scenarios and the chapters that own them. [Chapter 64](ch64.html) traces all ten through
the final architecture.*

## Enterprise One

All examples are set in one fictional organization, Enterprise One, described completely in
[Appendix A](appendix-a.html). Chapters refer to its parts by identifier:

| Prefix | Meaning | Example |
|---|---|---|
| C- | Component | C-01 workforce identity provider, C-18 API gateway |
| AP- | Architecture principle | AP-04 no long-lived credentials for workloads |
| AF- | Authentication flow | AF-04 customer web and app sign-in |
| AZ- | Authorization flow | AZ-02 fine-grained business authorization for customer APIs |
| LF- | Lifecycle flow | LF-01 employee joiner |
| TB- | Trust boundary | TB-3 identity plane ↔ runtime plane |
| R- | Identity risk | R-01 adversary-in-the-middle phishing of workforce credentials |
| CD- | Canonical diagram | CD-5 authorization decision and enforcement |
| FS- | Flagship scenario | FS-10 an agent acts for a user |

*Table 0.4 — Enterprise One identifiers.*

## Interactive figures

Figures marked *Interactive* can be stepped through, played or explored: sequence diagrams step message by message,
some figures switch between normal and attack modes, others let you trace a scenario across the architecture. Every
interactive figure has a resting state that shows its full content without interaction, and a print form.

## Running the labs

The laboratories are in the book's companion repository,
<https://github.com/BalaBhaskarReddy/identity-engineering>, under `labs/`, one folder per lab; the
[Laboratory index](lab-index.html) lists them with their chapters. They run on Linux (including WSL2 on Windows) with
Python 3.12 or later.

```sh
sudo apt-get install -y python3-venv          # once, on Ubuntu/Debian
make -C labs setup                            # creates ~/.venvs/identity-engineering, installs labs/requirements.txt
make -C labs test                             # runs every lab, one summary line per lab
make -C labs lab LAB=lab-16-api-authorization # one lab
```

A few labs need system packages (a software TPM and FreeRADIUS for Lab 36, OpenLDAP for Lab 49), Terraform for the
two Terraform checks, and Docker with kind for the optional checks against real Kubernetes, Istio and OpenSSL; each
lab's README says what it needs and records where it uses a teaching model instead of the real product.

**What the labs are.** The labs are written in Python, so that every reader can run all of them on one workstation
without a cloud account. Most are *teaching models*: small implementations of the protocol or control the chapter
teaches, with tests that show each attack refused for a stated reason. Where the production engine matters, the lab
runs it — Keycloak, OPA, OpenFGA, Cedar, OpenLDAP, a software TPM with FreeRADIUS, and Kubernetes and Istio on a local
kind cluster. The application stack the chapters discuss is Java with Spring Security; the labs make the same
decisions in Python. `labs/README.md` in the repository lists which lab runs which engine.

## Notation and conventions

**Chapter numbers.** Chapters are numbered 1 to 64, with six inserted chapters numbered 4A, 12A, 31A, 40A, 52A and
60A. Numbers are stable: tables, figures and listings are numbered within their chapter (Table 45.5 is the fifth table
of Chapter 45), and Figure N.0 is always the chapter's *Where this sits* figure.

**References.** "Chapter 14", "Section 14.4", "Figure 14.2", "Table 14.3", "Listing 14.1", "Lab 5". Every internal
reference was checked mechanically against the chapters before publication.

**Verification markers.** In the [Standards index](standards.html), **✔** means the status was verified against the
primary source (the RFC, the specification, the regulator's or vendor's own documentation) on the date given; **◐**
means it comes from consistent secondary sources or was not re-checked; **⚠** marks a volatile item — an
Internet-Draft, a specification under active revision, or a status not confirmed from a primary source — to re-check
before relying on it. The chapters cite their sources in each chapter's references and the
[Bibliography](bibliography.html); the book states standards status as of November 2026.

**Illustrative values.** Keys, tokens, certificates, account numbers, domains (`*.example`) and organization data are
illustrative. Where a value could be mistaken for a real credential it is marked *Illustrative value — not a real
credential*.

**Code.** Listings are excerpts of the laboratory sources, labelled with their file. `...` marks lines left out, and
a caption saying *abridged* means comments or argument lists were shortened. All code is teaching code: tested, but
not production-ready.

**Incidents.** Each chapter's investigation uses a real, published incident, or is clearly labelled as a constructed
exercise or a trace you capture yourself.
