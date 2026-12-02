package e1.customer_api_test

import data.e1.customer_api

acct := {"type": "Account", "id": "a-100", "owner": "c-1", "delegates": ["c-2"], "frozen": false, "branch": "b-12", "transfer_limit": 5000}

asha := {"type": "Customer", "id": "c-1"}

ravi := {"type": "Customer", "id": "c-2"}

mallory := {"type": "Customer", "id": "c-9"}

adviser := {"type": "Employee", "id": "e-7", "roles": ["customer-adviser"], "branch": "b-12"}

req(p, a, r, c) := {"principal": p, "action": a, "resource": r, "context": c}

test_owner_reads if customer_api.allow with input as req(asha, "read", acct, {})

test_delegate_reads if customer_api.allow with input as req(ravi, "read", acct, {})

test_stranger_cannot_read if not customer_api.allow with input as req(mallory, "read", acct, {})

test_owner_transfers_within_limit if customer_api.allow with input as req(asha, "transfer", acct, {"amount": 5000, "acr": "aal2"})

test_transfer_over_limit_denied if not customer_api.allow with input as req(asha, "transfer", acct, {"amount": 5001, "acr": "aal3"})

test_transfer_at_aal1_denied if not customer_api.allow with input as req(asha, "transfer", acct, {"amount": 10, "acr": "aal1"})

test_delegate_cannot_transfer if not customer_api.allow with input as req(ravi, "transfer", acct, {"amount": 10, "acr": "aal2"})

test_frozen_forbids_transfer if {
	frozen := object.union(acct, {"frozen": true})
	not customer_api.allow with input as req(asha, "transfer", frozen, {"amount": 10, "acr": "aal2"})
	customer_api.allow with input as req(asha, "read", frozen, {})
}

test_missing_frozen_flag_forbids_transfer if {
	partial := object.remove(acct, ["frozen"])
	not customer_api.allow with input as req(asha, "transfer", partial, {"amount": 10, "acr": "aal2"})
}

test_adviser_reads_for_customer_service_in_branch if {
	customer_api.allow with input as req(adviser, "read", acct, {"purpose": "customer-service"})
	not customer_api.allow with input as req(adviser, "read", acct, {"purpose": "marketing"})
	not customer_api.allow with input as req(adviser, "read", object.union(acct, {"branch": "b-99"}), {"purpose": "customer-service"})
}

test_adviser_cannot_transfer if not customer_api.allow with input as req(adviser, "transfer", acct, {"amount": 10, "acr": "aal3"})

test_missing_amount_denied if not customer_api.allow with input as req(asha, "transfer", acct, {"acr": "aal2"})
