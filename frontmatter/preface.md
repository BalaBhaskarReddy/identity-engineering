# Preface

Identity has become the control plane of the modern enterprise. A decade ago the network perimeter decided who could
reach what; today every request — from an employee's browser, a customer's phone, a partner's server, a pod in a
cluster or an AI agent acting for someone — is decided by an identity, a token and a policy. Yet the knowledge needed
to engineer that control plane is scattered across hundreds of specifications, vendor manuals and incident reports,
each describing one protocol or one product in isolation.

This book brings that knowledge together as engineering. It explains how authentication, authorization, federation,
machine identity, Zero Trust, identity governance, decentralized identity and agent identity actually work; how they
fit together in one enterprise; how they fail; and how to choose between them when the honest answer is "it depends".

## What makes it different

**One enterprise, from the first chapter to the last.** Every chapter is set in *Enterprise One*, a regulated
payments and lending organization with a workforce, two million customers, five hundred partners, two hundred
microservices on Kubernetes and its first AI agents. Protocols are never explained as islands: each one is placed in
the same architecture, with the same components and trust boundaries, so that the reader sees what it connects to and
what it must not be trusted to do. The architecture itself is in [Appendix A](appendix-a.html).

**Human and non-human identity as equals.** Workloads, devices, pipelines and agents outnumber people in a modern
estate. They have their own part of the book and appear in every other part.

**Every chapter is built the same way.** Each chapter answers ten questions in the same order — why the topic exists,
its foundations, the mental models that make it stick, the mechanics, a complete end-to-end flow, how it fails, the
trade-offs, what production really looks like, its security, and how to practise it. Each opens with a *Where this
sits* figure on one of nine canonical diagrams, walks through at least one of ten flagship scenarios end to end, and
says plainly **when not to use** what it teaches.

**Claims you can check.** Standards move. Every standard, RFC number, status and date in the book was checked during
writing, and the [Standards index](standards.html) marks which were verified against the primary source; the status
of everything is stated as of November 2026. Incidents are described from published sources, and allegations remain allegations.

**Code that runs.** Fifty-one laboratories accompany the chapters, with more than six hundred automated tests. They
use real engines where they can be installed — OPA, OpenFGA, Cedar, FreeRADIUS, a software TPM, OpenLDAP, the official
MCP SDK, post-quantum ML-KEM and ML-DSA — and clearly labelled teaching models where they cannot. Listings in the text
are taken from the lab sources and checked against them mechanically. The labs are written in Python so that they run
on any workstation without a cloud account; the application stack the chapters discuss is Java with Spring Security.
None of it is production code, and the book says so wherever it matters. The code is in the companion repository,
<https://github.com/BalaBhaskarReddy/identity-engineering>.

## Who it is for

The book is written for software, security, cloud, enterprise, identity, IAM, API-security, platform and DevSecOps
engineers and architects, for security consultants, and for technology leaders who have to decide what to build. It
is meant to work as an advanced textbook read from the beginning, as a reference consulted chapter by chapter, as an
implementation handbook, and as a design reference for architecture reviews. It assumes general engineering knowledge
but no prior expertise in identity protocols; [Prerequisites](prerequisites.html) says exactly what is assumed and
where the book fills the gaps.

## What it is not

It is not a product manual, a certification guide or a tutorial series. Products appear as examples of roles that
any of several products could play. Where the book recommends something, it gives the reasons and the conditions under
which the recommendation would be wrong.

## How to read it

[How to use this book](how-to-use.html) suggests reading paths by role, explains the structure of a chapter, the
notation, the Enterprise One identifiers and the verification markers, and shows how to run the laboratories.

> **[Author's note — to be written by the author.]** A personal paragraph: why this book, the experience it draws on,
> and acknowledgements. Left as a placeholder deliberately; it should be in the author's own words.
