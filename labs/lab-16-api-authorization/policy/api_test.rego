package e1.api_test

import data.e1.api

tok := {"sub": "cust-1", "scope": ["accounts:read", "accounts:write", "payments:initiate"], "roles": [],
	"acr": "aal1", "auth_time": 0}

own := {"owner": "cust-1", "delegates": []}

test_owner_reads if api.allow with input as {"route": "GET /accounts/{id}", "token": tok, "resource": own}

test_bola_denied if {
	not api.allow with input as {"route": "GET /accounts/{id}", "token": tok, "resource": {"owner": "cust-2", "delegates": []}}
}

test_delegate_reads if {
	api.allow with input as {"route": "GET /accounts/{id}", "token": object.union(tok, {"sub": "cust-9"}),
		"resource": {"owner": "cust-2", "delegates": ["cust-9"]}}
}

test_bfla_denied if {
	d := api.deny with input as {"route": "POST /admin/accounts/{id}/freeze",
		"token": object.union(tok, {"scope": ["accounts:admin"]}), "resource": own}
	"function requires a workforce operator role (BFLA)" in d
}

test_bopla_denied if {
	d := api.deny with input as {"route": "PATCH /accounts/{id}", "token": tok, "resource": own,
		"body": {"nickname": "x", "overdraft_limit": 50000}}
	"property overdraft_limit is not writable (BOPLA)" in d
}

test_step_up_required if {
	d := api.deny with input as {"route": "POST /accounts/{id}/payments", "token": tok, "resource": own,
		"body": {"amount": 4900}, "now": 1000}
	"payment above threshold needs step-up (acr aal2, auth_time < 300 s)" in d
}

test_step_up_fresh if {
	api.allow with input as {"route": "POST /accounts/{id}/payments", "resource": own, "body": {"amount": 4900},
		"token": object.union(tok, {"acr": "aal2", "auth_time": 900}), "now": 1000}
}

test_unknown_route if not api.allow with input as {"route": "DELETE /accounts/{id}", "token": tok, "resource": own}

test_missing_scope if {
	d := api.deny with input as {"route": "PATCH /accounts/{id}", "resource": own, "body": {"nickname": "y"},
		"token": object.union(tok, {"scope": ["accounts:read"]})}
	"missing scope accounts:write" in d
}

# Regression (review of Listing 45.2): with the owner missing, the old negative rule was undefined and allowed access.
test_missing_owner_denied if {
	not api.allow with input as {"route": "GET /accounts/{id}", "token": tok, "resource": {"delegates": []}}
}
