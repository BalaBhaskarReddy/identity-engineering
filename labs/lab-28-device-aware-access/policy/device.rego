# Lab 28 - device-aware access policy for Enterprise One workforce applications (teaching policy, Rego v1).
# Effects: allow, limited (browser-only, no downloads), step_up (re-authenticate at a higher AAL), deny.
# Posture older than four hours counts as unknown. Thresholds are illustrative.
package e1.device

import rego.v1

max_posture_age := 14400

max_patch_age_days := {"standard": 60, "sensitive": 30, "privileged": 14}

fresh if input.now - input.device.posture_as_of <= max_posture_age

healthy if {
	fresh
	input.device.managed
	input.device.compliant
	input.device.disk_encrypted
	input.device.edr_healthy
	input.device.os_patch_age_days <= max_patch_age_days[input.resource.tier]
}

posture_reasons contains "device posture is stale" if not fresh

posture_reasons contains "device is not managed" if not input.device.managed

posture_reasons contains "device is not compliant" if {
	input.device.managed
	not input.device.compliant
}

posture_reasons contains "disk is not encrypted" if not input.device.disk_encrypted

posture_reasons contains "endpoint protection is not healthy" if not input.device.edr_healthy

posture_reasons contains "operating system patches are too old" if {
	input.device.os_patch_age_days > max_patch_age_days[input.resource.tier]
}

posture_reasons contains "device identity is not hardware-attested" if {
	input.resource.tier == "privileged"
	not input.device.attested
}

# Deny conditions that no re-authentication can fix.
deny_reasons contains "user risk is high" if input.user.risk == "high"

deny_reasons contains "unknown resource tier" if not max_patch_age_days[input.resource.tier]

deny_reasons contains r if {
	input.resource.tier in {"sensitive", "privileged"}
	some r in posture_reasons
}

needed_aal := {"standard": 2, "sensitive": 2, "privileged": 3}

step_up_reasons contains "authentication assurance below the resource's requirement" if {
	input.user.aal < needed_aal[input.resource.tier]
}

step_up_reasons contains "user risk is medium" if {
	input.user.risk == "medium"
	input.resource.tier != "standard"
}

effect := "deny" if count(deny_reasons) > 0

else := "step_up" if count(step_up_reasons) > 0

else := "limited" if {
	input.resource.tier == "standard"
	count(posture_reasons) > 0
}

else := "allow"

reasons := deny_reasons if effect == "deny"

else := step_up_reasons if effect == "step_up"

else := posture_reasons if effect == "limited"

else := set()

# RFC 9470 step-up parameter for the PEP's challenge. object.get keeps the decision defined for unknown tiers:
# an undefined decision would reach the PEP as "no result", which it must also treat as deny.
acr_values := "aal3" if {
	effect == "step_up"
	object.get(needed_aal, input.resource.tier, 0) == 3
} else := "aal2" if effect == "step_up"

else := null

decision := {"effect": effect, "reasons": reasons, "acr_values": acr_values}
