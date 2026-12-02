package e1.abac_test

import data.e1.abac

analyst := {"id": "u-2001", "employment_status": "active", "clearance": "confidential", "roles": ["analyst"]}

managed := {"managed": true, "compliant": true}

dataset(cls) := {"type": "dataset", "id": "ds-1", "classification": cls, "allowed_purposes": ["fraud-investigation"]}

approver := {"id": "u-1001", "employment_status": "active", "roles": ["payments-approver"], "acr": "aal3"}

payment(amount, initiator) := {"type": "payment", "id": "pay-889", "amount_eur": amount, "initiator": initiator}

test_confidential_from_managed_device_allowed if {
	abac.allow with input as {"subject": analyst, "action": {"name": "read"}, "resource": dataset("confidential"), "context": {"device": managed}}
}

test_confidential_from_unmanaged_device_denied if {
	not abac.allow with input as {"subject": analyst, "action": {"name": "read"}, "resource": dataset("confidential"), "context": {"device": {"managed": false, "compliant": true}}}
}

test_clearance_below_classification_denied if {
	r := abac.reasons with input as {"subject": analyst, "action": {"name": "read"}, "resource": dataset("restricted"), "context": {"device": managed, "purpose": "fraud-investigation", "network_zone": "corp"}}
	"clearance below classification" in r
}

test_restricted_requires_purpose if {
	s := object.union(analyst, {"clearance": "restricted"})
	not abac.allow with input as {"subject": s, "action": {"name": "read"}, "resource": dataset("restricted"), "context": {"device": managed, "purpose": "marketing", "network_zone": "corp"}}
	abac.allow with input as {"subject": s, "action": {"name": "read"}, "resource": dataset("restricted"), "context": {"device": managed, "purpose": "fraud-investigation", "network_zone": "corp"}}
}

test_unknown_classification_denied if {
	not abac.allow with input as {"subject": analyst, "action": {"name": "read"}, "resource": dataset("top-secret"), "context": {"device": managed}}
}

test_missing_attributes_denied if {
	not abac.allow with input as {"subject": {"id": "u-2001"}, "action": {"name": "read"}, "resource": dataset("internal"), "context": {}}
}

test_leaver_denied if {
	s := object.union(analyst, {"employment_status": "terminated"})
	not abac.allow with input as {"subject": s, "action": {"name": "read"}, "resource": dataset("public"), "context": {"device": managed}}
}

test_approval_allowed if {
	abac.allow with input as {"subject": approver, "action": {"name": "approve"}, "resource": payment(25000, "u-1002"), "context": {}}
}

test_initiator_cannot_approve if {
	d := abac.decision with input as {"subject": approver, "action": {"name": "approve"}, "resource": payment(100, "u-1001"), "context": {}}
	not d.allow
	"initiator may not approve" in d.reasons
	count(d.obligations) == 0
}

test_high_value_at_aal2_denied_with_step_up_obligation if {
	s := object.union(approver, {"acr": "aal2"})
	d := abac.decision with input as {"subject": s, "action": {"name": "approve"}, "resource": payment(25000, "u-1002"), "context": {}}
	not d.allow
	d.obligations == {"step_up:aal3"}
}

test_low_value_at_aal2_allowed if {
	s := object.union(approver, {"acr": "aal2"})
	abac.allow with input as {"subject": s, "action": {"name": "approve"}, "resource": payment(24999, "u-1002"), "context": {}}
}

test_unknown_action_denied if {
	not abac.allow with input as {"subject": approver, "action": {"name": "delete"}, "resource": payment(10, "u-1002"), "context": {}}
}

test_missing_amount_does_not_fail_open if {
	s := object.union(approver, {"acr": "aal2"})
	not abac.allow with input as {"subject": s, "action": {"name": "approve"}, "resource": {"type": "payment", "id": "pay-889", "initiator": "u-1002"}, "context": {}}
}
