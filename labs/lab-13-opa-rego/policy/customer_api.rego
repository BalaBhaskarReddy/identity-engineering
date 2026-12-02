# Lab 13 - AZ-02 customer API authorization in Rego v1 (the same policy is written in Cedar in Lab 14).
# Forbid-wins with default deny, written explicitly. Illustrative values.
package e1.customer_api

default allow := false

allow if {
	some_permit
	not any_forbid
}

# --- permits ---------------------------------------------------------------------------------------------------
some_permit if {
	input.principal.type == "Customer"
	input.action == "read"
	input.resource.type == "Account"
	customer_related
}

some_permit if {
	input.principal.type == "Customer"
	input.action == "transfer"
	input.resource.type == "Account"
	input.resource.owner == input.principal.id
	is_number(input.context.amount)
	input.context.amount <= input.resource.transfer_limit
	input.context.acr in {"aal2", "aal3"}
}

some_permit if {
	input.principal.type == "Employee"
	input.action == "read"
	input.resource.type == "Account"
	"customer-adviser" in input.principal.roles
	input.principal.branch == input.resource.branch
	input.context.purpose == "customer-service"
}

customer_related if input.resource.owner == input.principal.id

customer_related if input.principal.id in input.resource.delegates

# --- forbids ---------------------------------------------------------------------------------------------------
# A missing frozen flag counts as frozen: a forbid must not be defeated by absent data. object.get with a default
# is used because `not is_boolean(input.resource.frozen)` does not fire when the value is undefined (OPA v1.22.4).
any_forbid if {
	input.action == "transfer"
	object.get(input.resource, "frozen", true) != false
}
