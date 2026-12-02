package e1.zt_test

import rego.v1

import data.e1.zt

base := {
	"now": 1800000000,
	"subject": {"id": "u-2001", "hr_status": "active", "groups": ["ops-console"], "aal": 2},
	"device": {"id": "d-1", "managed": true, "compliant": true, "posture_as_of": 1799999400, "cert_valid": true},
	"resource": {"id": "ops-console", "sensitivity": "confidential", "required_group": "ops-console"},
	"env": {"ip_reputation": "clean", "recent_denials": 0, "impossible_travel": false},
}

test_allow_managed_compliant if zt.decision.allow with input as base

test_unmanaged_device_denied if {
	d := zt.decision with input as object.union(base, {"device": {"managed": false, "compliant": false, "posture_as_of": 1799999400}})
	not d.allow
	"device is not managed" in d.reasons
}

test_internal_resource_tolerates_unmanaged if {
	inp := object.union(base, {"device": {"managed": false, "compliant": false, "posture_as_of": 1799999400}, "resource": {"sensitivity": "internal"}})
	zt.decision.allow with input as inp
}

test_restricted_needs_aal3 if {
	d := zt.decision with input as object.union(base, {"resource": {"sensitivity": "restricted"}})
	not d.allow
	"step_up:aal3" in d.obligations
	count(d.reasons) == 0
}

test_stale_posture if {
	d := zt.decision with input as object.union(base, {"device": {"posture_as_of": 1799990000}})
	"device posture is stale or missing" in d.reasons
}

test_leaver if {
	d := zt.decision with input as object.union(base, {"subject": {"hr_status": "terminated"}})
	not d.allow
}

test_contextual_denials if {
	d := zt.decision with input as object.union(base, {"env": {"recent_denials": 5}})
	"too many recent denials for this subject" in d.reasons
}

test_unknown_sensitivity_fails_closed if {
	d := zt.decision with input as object.union(base, {"resource": {"sensitivity": "secret"}})
	not d.allow
	"unknown resource sensitivity" in d.reasons
}

# Regression (review of Listing 38.1): absent attributes must deny with a reason, not leave the rule undefined.
test_missing_hr_status_denied if {
	d := zt.decision with input as json.remove(base, ["subject/hr_status"])
	not d.allow
	"subject is not an active employee" in d.reasons
}

test_missing_posture_timestamp_denied if {
	d := zt.decision with input as json.remove(base, ["device/posture_as_of"])
	not d.allow
	"device posture is stale or missing" in d.reasons
}
