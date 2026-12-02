# Lab 27 - Enterprise One policy engine (PE) trust algorithm for workforce access (NIST SP 800-207 Section 3.3).
# Criteria-based and contextual: every criterion must hold, and recent history (denials, impossible travel) counts.
# Teaching policy; thresholds and resource names are illustrative.
package e1.zt

import rego.v1

default allow := false

sensitivity_rank := {"internal": 1, "confidential": 2, "restricted": 3}

required_aal := {"internal": 2, "confidential": 2, "restricted": 3}

# Session lifetime the PA gives the PEP for an allowed session, by resource sensitivity (seconds).
session_ttl := {"internal": 3600, "confidential": 1800, "restricted": 900}

rank := sensitivity_rank[input.resource.sensitivity]

# Conditions are written positively ("not <fact holds>") so an absent attribute adds a reason instead of
# leaving the rule undefined and the request allowed (Chapters 23 and 26: negative conditions fail open).
reasons contains "subject is not an active employee" if not input.subject.hr_status == "active"

reasons contains "subject lacks the resource's entitlement" if {
	not input.resource.required_group in input.subject.groups
}

reasons contains "unknown resource sensitivity" if not sensitivity_rank[input.resource.sensitivity]

reasons contains "device is not managed" if {
	rank >= 2
	not input.device.managed
}

reasons contains "device is not compliant" if {
	rank >= 2
	input.device.managed
	not input.device.compliant
}

posture_fresh if input.now - input.device.posture_as_of <= 3600

reasons contains "device posture is stale or missing" if not posture_fresh

reasons contains "device certificate is not valid" if {
	rank >= 3
	not input.device.cert_valid
}

reasons contains "source address is on a threat-intelligence block list" if {
	input.env.ip_reputation == "malicious"
}

# Contextual criterion: recent history of the subject, from activity logs.
reasons contains "too many recent denials for this subject" if input.env.recent_denials >= 5

reasons contains "impossible travel since the previous session" if input.env.impossible_travel

allow if {
	count(reasons) == 0
	input.subject.aal >= required_aal[input.resource.sensitivity]
}

obligations contains "step_up:aal3" if {
	count(reasons) == 0
	input.subject.aal < required_aal[input.resource.sensitivity]
}

decision := {
	"allow": allow,
	"reasons": reasons,
	"obligations": obligations,
	"session_ttl": object.get(session_ttl, input.resource.sensitivity, 0),
}
