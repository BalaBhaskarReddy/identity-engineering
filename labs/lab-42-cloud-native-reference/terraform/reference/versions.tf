# Lab 42 — illustrative Terraform for Chapters 58 and 59. NOT production-ready: no state backend, no
# tagging policy, no SCP/RCP guardrails. Checked offline with python-hcl2 (no terraform binary available).
# Resource arguments were checked on 2026-11-24 against the provider documentation at tags aws v6.74.0,
# google v8.12.0 and azurerm v5.15.0 (website/docs/r/*.html.markdown); `terraform validate` was not run.
terraform {
  required_version = ">= 1.9.0"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 6.0" }
    google  = { source = "hashicorp/google", version = "~> 8.0" }
    azurerm = { source = "hashicorp/azurerm", version = "~> 5.0" }
  }
}
