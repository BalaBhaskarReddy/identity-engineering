# Lab 11 - ABAC policy for Enterprise One (AZ-05 data classification, AZ-13 payment approval).
# Rego v1 syntax (OPA 1.x). Illustrative thresholds and attribute values.
package e1.abac

default allow := false

clearance_rank := {"public": 0, "internal": 1, "confidential": 2, "restricted": 3}

# --- shared conditions -------------------------------------------------------------------------------------
active_subject if input.subject.employment_status == "active"

managed_device if {
	input.context.device.managed == true
	input.context.device.compliant == true
}

# --- AZ-05: read a classified dataset ----------------------------------------------------------------------
cleared if clearance_rank[input.subject.clearance] >= clearance_rank[input.resource.classification]

device_ok if input.resource.classification in {"public", "internal"}

device_ok if {
	input.resource.classification in {"confidential", "restricted"}
	managed_device
}

purpose_ok if input.resource.classification != "restricted"

purpose_ok if {
	input.resource.classification == "restricted"
	input.context.purpose in input.resource.allowed_purposes
	input.context.network_zone == "corp"
}

allow if {
	input.action.name == "read"
	input.resource.type == "dataset"
	active_subject
	cleared
	device_ok
	purpose_ok
}

# --- AZ-13: approve a payment (attributes from the payment record, never from the request) -------------------
# Written positively: "not high_value" would be true when the amount is missing, and fail open.
strong_enough if input.subject.acr == "aal3"

strong_enough if {
	is_number(input.resource.amount_eur)
	input.resource.amount_eur < 25000
}

approval_base if {
	input.action.name == "approve"
	input.resource.type == "payment"
	active_subject
	"payments-approver" in input.subject.roles
	input.subject.id != input.resource.initiator
}

allow if {
	approval_base
	strong_enough
}

# --- explanation: reasons and obligations ----------------------------------------------------------------------
reasons contains "subject not active" if not active_subject

reasons contains "clearance below classification" if {
	input.resource.type == "dataset"
	not cleared
}

reasons contains "unmanaged or non-compliant device" if {
	input.resource.type == "dataset"
	not device_ok
}

reasons contains "purpose or network not permitted for restricted data" if {
	input.resource.type == "dataset"
	not purpose_ok
}

reasons contains "approver role missing" if {
	input.resource.type == "payment"
	not "payments-approver" in input.subject.roles
}

reasons contains "initiator may not approve" if {
	input.resource.type == "payment"
	input.subject.id == input.resource.initiator
}

reasons contains "AAL3 required at or above 25000 EUR" if {
	input.resource.type == "payment"
	not strong_enough
}

# The only failing condition is authentication strength: tell the PEP how to cure it.
obligations contains "step_up:aal3" if {
	approval_base
	not strong_enough
}

decision := {"allow": allow, "reasons": reasons, "obligations": obligations}
