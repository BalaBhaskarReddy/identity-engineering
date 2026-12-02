variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "account_id" {
  type    = string
  default = "111111111111" # illustrative
}

variable "cluster_name" {
  type    = string
  default = "prod-a"
}

variable "oidc_issuer_url" {
  description = "EKS cluster OIDC issuer URL (IRSA only)"
  type        = string
  default     = "https://oidc.eks.eu-west-1.amazonaws.com/id/EXAMPLE0000000000000000000000000" # illustrative
}

variable "oidc_thumbprint" {
  description = "Thumbprint of the issuer's TLS certificate chain, as required by the IAM API for OIDC providers"
  type        = string
  default     = "0000000000000000000000000000000000000000" # illustrative
}

variable "namespace" {
  type    = string
  default = "payments"
}

variable "service_account" {
  type    = string
  default = "ledger"
}

variable "statements_bucket" {
  type    = string
  default = "e1-prod-statements" # illustrative
}

variable "github_org" {
  type    = string
  default = "enterprise-one"
}

variable "github_repo" {
  type    = string
  default = "payments-infra"
}

variable "deploy_environment" {
  type    = string
  default = "production"
}
