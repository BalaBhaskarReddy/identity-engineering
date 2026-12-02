// Lab 14 - AZ-02 customer API authorization in Cedar (the same policy is written in Rego in Lab 13).
// Cedar semantics: deny unless some permit applies and no forbid applies.

@id("customer-read")
permit (principal is Customer, action == Action::"read", resource is Account)
when { resource.owner == principal || resource.delegates.contains(principal) };

@id("owner-transfer")
permit (principal is Customer, action == Action::"transfer", resource is Account)
when {
  resource.owner == principal &&
  context has amount && context.amount <= resource.transfer_limit &&
  context has acr && ["aal2", "aal3"].contains(context.acr)
};

@id("adviser-read")
permit (principal is Employee, action == Action::"read", resource is Account)
when {
  principal.roles.contains("customer-adviser") &&
  principal.branch == resource.branch &&
  context has purpose && context.purpose == "customer-service"
};

@id("frozen-no-transfer")
forbid (principal, action == Action::"transfer", resource is Account)
when { resource.frozen };
