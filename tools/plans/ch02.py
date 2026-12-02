PLAN = {
 "file": "chapters/part-01-foundations/ch02-identity-authentication-authorization-accountability.md",
 "ch": "2", "version": "0.3.0", "status": "TECHNICAL REVIEW",
 "front": ["2.1", "2.2"], "back": ["2.24", "2.25", "2.26"],
 "parts": [
  ["2.3", "2.4"],
  ["NEW:found", "2.5"],
  ["NEW:models", "2.7"],
  ["2.6=", "2.8"],
  ["2.9", "2.10"],
  ["2.18", "2.20"],
  ["2.19", "2.21"],
  ["2.12", "2.16", "2.17"],
  ["2.13", "2.14", "2.15"],
  ["2.11", "2.22", "NEW:practice", "2.23"],
 ],
 "new": {
"found": """
### Before you read

- **Chapter 1** — identity as a control plane and the identity lifecycle.
- No cryptography is needed yet; Section {{2.4.9}} touches signatures and points to Chapter 4A.
""",
"models": """
### Five functions, never one

Identification, authentication, authorization, enforcement and accountability are different questions answered by different components at different times. Merging them in code or in thinking is the root of most access-control bugs.

**Rule:** for any access decision, be able to name which component performed each of the five functions — and which evidence it used.

### Assurance is three numbers, not one

How sure we are of who someone is (IAL), of who is at the keyboard now (AAL), and of the assertion that carried it (FAL) are independent.

**Rule:** state all three for every application, and never let a strong login hide weak proofing.

### Every action has a subject and an actor

When software acts for a person, both must stay visible — or the system becomes a confused deputy.

**Rule:** tokens and logs carry the actor as well as the subject.

The access chain below is the chapter's central model; Figure 2.1 lets you break each link and see what fails.
""",
"practice": """
### Investigation

Pick a published confused-deputy or authorization bypass (for example an OAuth redirect misuse or an IDOR in a financial API). Identify which of the five functions failed, which component should have performed it, and what evidence that component lacked.

### Architecture challenge

For Enterprise One's corporate payment approval, write the full access chain: who identifies the user, which authenticator and AAL authenticate her, where the authorization decision is made and on which attributes, where it is enforced, and what is logged for accountability — including the case where a scheduling agent submits the payment on her behalf.
""",
 },
}
