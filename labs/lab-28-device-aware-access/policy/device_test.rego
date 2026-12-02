package e1.device_test

import rego.v1

import data.e1.device

good := {
	"now": 1800000000,
	"device": {
		"managed": true, "compliant": true, "disk_encrypted": true, "edr_healthy": true, "os_patch_age_days": 5,
		"attested": true, "posture_as_of": 1799999000,
	},
	"user": {"aal": 2, "risk": "low"},
	"resource": {"tier": "sensitive"},
}

test_healthy_device_allowed if device.decision.effect == "allow" with input as good

test_unencrypted_disk_denied_for_sensitive if {
	d := device.decision with input as object.union(good, {"device": {"disk_encrypted": false}})
	d.effect == "deny"
	"disk is not encrypted" in d.reasons
}

test_unmanaged_device_limited_for_standard if {
	d := device.decision with input as object.union(good, {"device": {"managed": false, "compliant": false}, "resource": {"tier": "standard"}})
	d.effect == "limited"
	"device is not managed" in d.reasons
}

test_stale_posture_is_unknown if {
	d := device.decision with input as object.union(good, {"device": {"posture_as_of": 1799980000}})
	d.effect == "deny"
	"device posture is stale" in d.reasons
}

test_privileged_needs_attestation_and_aal3 if {
	d1 := device.decision with input as object.union(good, {"resource": {"tier": "privileged"}, "device": {"attested": false}})
	"device identity is not hardware-attested" in d1.reasons
	d2 := device.decision with input as object.union(good, {"resource": {"tier": "privileged"}})
	d2.effect == "step_up"
	d2.acr_values == "aal3"
}

test_medium_risk_steps_up if {
	d := device.decision with input as object.union(good, {"user": {"risk": "medium"}})
	d.effect == "step_up"
}

test_high_risk_denied_everywhere if {
	d := device.decision with input as object.union(good, {"user": {"risk": "high"}, "resource": {"tier": "standard"}})
	d.effect == "deny"
}

test_unknown_tier_denied if {
	d := device.decision with input as object.union(good, {"resource": {"tier": "secret"}})
	d.effect == "deny"
	"unknown resource tier" in d.reasons
}
