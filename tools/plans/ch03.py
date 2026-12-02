PLAN = {
 "file": "chapters/part-01-foundations/ch03-types-of-digital-identity.md",
 "ch": "3", "version": "0.3.0", "status": "TECHNICAL REVIEW",
 "front": ["3.1", "3.2"], "back": ["3.19", "3.20", "3.21"],
 "parts": [
  ["3.3", "3.4"],
  ["NEW:found", "3.5"],
  ["NEW:models", "3.6.1"],
  ["3.6:intro", "3.6.2", "3.6.3", "3.6.4", "3.6.5", "3.6.6", "3.6.7", "3.6.8", "3.6.9", "3.6.10", "3.6.11", "3.6.12", "3.6.13", "3.7", "3.9"],
  ["3.8", "3.10"],
  ["NEW:fail", "3.16"],
  ["NEW:trade"],
  ["3.12", "3.15"],
  ["3.13", "3.14"],
  ["3.11", "3.17", "NEW:practice", "3.18"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 1** — human and non-human identities in one architecture.
- **Chapter 2** — identifiers, attributes, assurance and the identity lifecycle; this chapter applies them per identity type.
""",
"models": """
### A type is a bundle of lifecycle, credential and assurance decisions

Calling a principal "workforce", "workload" or "agent" is useful only because it predicts how it is created, how it authenticates, who owns it, how it is reviewed and how it ends.

**Rule:** classify a principal by how it behaves across its lifecycle, not by what the account is called.

### Every non-human identity needs a human owner

Service accounts, OAuth clients and agents act without a person present, but someone must answer for them.

**Rule:** no non-human identity without a named owner and an expiry or review date.

### The type decides which plane issues the credential

Workforce identities come from HR-driven directories, customers from consumer IdPs, workloads from platform identity (SPIFFE, cloud IAM). Mixing planes — a workload using an employee's account — breaks every downstream control.

**Rule:** issue each type's credentials from its own plane.

The dimensions below make these models concrete; Figure 3.1 places all twelve types on them.
""",
"fail": """
### How identity typing fails in practice

| Failure | Why it happens | Effect | Mitigation |
|---|---|---|---|
| Orphaned non-human identities | Owner leaves; nobody inherits the service account | Credentials live for years unreviewed | Owner field required; leaver process reassigns or disables |
| Misclassified accounts | A shared mailbox or bot runs under a workforce account | Joiner/mover/leaver and MFA policy misapplied | Classification at creation; periodic inventory reconciliation (Lab, Section {{3.10.1}}) |
| Privileged drift | Ordinary accounts accumulate admin rights | Privileged identities without privileged controls | Separate privileged accounts; just-in-time elevation (Chapter 44) |
| Agent identity reuse | AI agents run with a user's token | Unaccountable, over-privileged actions | Distinct agent identity with delegated scope (Chapter 52) |
| Inventory gaps | Identities created outside the IdP (cloud consoles, SaaS) | Unknown credentials | Discovery from cloud and SaaS APIs feeding the inventory |
""",
"trade": """
### Decisions

| Decision | Options | Choose when | Cost |
|---|---|---|---|
| One directory or several | Single directory with types · separate planes per population | Separate planes for workforce, customer and workload; shared governance | Integration and correlation effort |
| Partner access | Federate from partner IdP · local partner accounts | Federation when the partner has an IdP and joiner/leaver discipline | Trust in the partner's lifecycle |
| Privileged identity model | Separate admin accounts · elevation of normal accounts | Separate accounts plus just-in-time elevation | Users juggle two accounts |
| Workload credentials | Static secrets · workload identity federation · SPIFFE | Federation or SPIFFE wherever the platform supports it | Platform dependency |
| AI agent identity | User token pass-through · own identity with delegation | Own identity with delegation, always | New issuance and audit plumbing |
""",
"practice": """
### Investigation

Take a public incident involving a non-human credential (for example a leaked CI/CD or SaaS integration token). Classify the identity type, name its owner (or note that none existed), and identify which lifecycle stage — issuance, rotation, review or revocation — failed.

### Architecture challenge

Enterprise One is about to give 200 AI agents access to customer-service and payment tools. Using the twelve types and Figure 3.3, decide how agents are classified, which plane issues their identities, how their actions are attributed to the delegating user, and what the inventory must record so that an auditor can answer "which agent did this, for whom, under whose authority?"
""",
 },
}
