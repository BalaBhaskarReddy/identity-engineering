variable "cluster_name" {
  type    = string
  default = "prod-a"
}
variable "eks_oidc_issuer" {
  description = "Issuer URL of the EKS cluster's service account tokens (illustrative)."
  type        = string
  default     = "https://oidc.eks.region-a.amazonaws.com/id/EXAMPLE0000000000000000000000000"
}
variable "aws_account_id" {
  type    = string
  default = "111111111111"
}
variable "gcp_project" {
  type    = string
  default = "enterprise-one-analytics"
}
