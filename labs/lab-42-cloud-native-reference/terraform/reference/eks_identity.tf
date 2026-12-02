# EKS Pod Identity for payments-api (AF-10). Trust: the EKS Pod Identity service principal, with session tags
# narrowed to one namespace and service account.
data "aws_iam_policy_document" "payments_trust" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole", "sts:TagSession"]
    principals {
      type        = "Service"
      identifiers = ["pods.eks.amazonaws.com"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/kubernetes-namespace"
      values   = ["payments"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/kubernetes-service-account"
      values   = ["payments-api"]
    }
  }
}

resource "aws_iam_role" "payments_api" {
  name                 = "prod-payments-api"
  assume_role_policy   = data.aws_iam_policy_document.payments_trust.json
  max_session_duration = 3600
}

resource "aws_eks_pod_identity_association" "payments_api" {
  cluster_name    = var.cluster_name
  namespace       = "payments"
  service_account = "payments-api"
  role_arn        = aws_iam_role.payments_api.arn
}
