# Lab 16 - fine-grained API authorization for Enterprise One's accounts API (Chapter 45). OPA 1.22.4, Rego v1.
# The gateway (src/gateway.py) has already validated the token (AZ-01); this policy is the service-level decision
# (AZ-02): object level (API1:2023), function level (API5:2023) and property level (API3:2023), plus step-up.
# Teaching policy: identifiers and the 1,000 EUR threshold are illustrative.
package e1.api

default allow := false

allow if count(deny) == 0

# --- function level: which scope and role each operation needs ---------------------------------------------------
routes := {
	"GET /accounts/{id}": {"scope": "accounts:read", "admin": false},
	"PATCH /accounts/{id}": {"scope": "accounts:write", "admin": false},
	"POST /accounts/{id}/payments": {"scope": "payments:initiate", "admin": false},
	"POST /admin/accounts/{id}/freeze": {"scope": "accounts:admin", "admin": true},
}

deny contains "unknown route (deny by default)" if not routes[input.route]

deny contains sprintf("missing scope %s", [routes[input.route].scope]) if {
	routes[input.route]
	not routes[input.route].scope in input.token.scope
}

deny contains "function requires a workforce operator role (BFLA)" if {
	routes[input.route].admin
	not "ops-account-admin" in input.token.roles
}

# --- object level: the account must belong to the subject, or be shared with it ----------------------------------
# Access is stated as positive facts, so a missing owner (or subject) grants nothing and the denial below fires.
object_access if input.resource.owner == input.token.sub

object_access if input.token.sub in input.resource.delegates

deny contains "object not owned by or shared with the subject (BOLA)" if {
	not routes[input.route].admin
	not object_access
}

# --- property level: only these fields may be written by customers ---------------------------------------------------
writable := {"nickname", "statement_language"}

deny contains sprintf("property %s is not writable (BOPLA)", [p]) if {
	input.route == "PATCH /accounts/{id}"
	some p, _ in input.body
	not p in writable
}

# --- step-up: payments above the threshold need a fresh AAL2 authentication -----------------------------------------
deny contains "payment above threshold needs step-up (acr aal2, auth_time < 300 s)" if {
	input.route == "POST /accounts/{id}/payments"
	input.body.amount > 1000
	not fresh_aal2
}

fresh_aal2 if {
	input.token.acr == "aal2"
	input.now - input.token.auth_time < 300
}

# --- response filtering: properties a reader may see (excessive data exposure) --------------------------------------
visible_fields := {"id", "nickname", "balance", "currency", "statement_language"}
