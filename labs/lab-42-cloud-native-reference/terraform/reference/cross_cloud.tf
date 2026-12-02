# Cross-cloud workload federation (Chapter 58). Illustrative.
# 1. Google Cloud trusts the AWS role of the reporting job: Workload Identity Federation with an AWS provider
#    (the workload presents a signed GetCallerIdentity request).
resource "google_iam_workload_identity_pool" "aws_prod" {
  project                   = var.gcp_project
  workload_identity_pool_id = "aws-prod"
  display_name              = "Enterprise One AWS prod"
}

resource "google_iam_workload_identity_pool_provider" "aws_prod" {
  project                            = var.gcp_project
  workload_identity_pool_id          = google_iam_workload_identity_pool.aws_prod.workload_identity_pool_id
  workload_identity_pool_provider_id = "aws-111111111111"
  attribute_mapping = {
    "google.subject"     = "assertion.arn"
    "attribute.aws_role" = "assertion.arn.extract('assumed-role/{role_name}/')"
  }
  attribute_condition = "assertion.arn.startsWith('arn:aws:sts::111111111111:assumed-role/prod-reporting-export/')"
  aws {
    account_id = var.aws_account_id
  }
}

# 2. Microsoft Entra trusts the EKS service account token of the same workload: a federated identity credential
#    on a user-assigned managed identity. Issuer, subject and audience must match the token exactly.
resource "azurerm_user_assigned_identity" "reporting" {
  name                = "id-reporting-export"
  resource_group_name = "rg-identity-prod"
  location            = "westeurope"
}

resource "azurerm_federated_identity_credential" "eks_reporting" {
  name                      = "eks-prod-a-reporting"
  user_assigned_identity_id = azurerm_user_assigned_identity.reporting.id # azurerm 5.x; 4.x used parent_id + resource_group_name
  issuer                    = var.eks_oidc_issuer
  subject                   = "system:serviceaccount:reporting:reporting-export"
  audience                  = ["api://AzureADTokenExchange"]
}
