# EKS Pod Identity (AF-10): the EKS Auth service assumes the role for the pod and tags the session.
data "aws_iam_policy_document" "pod_identity_trust" {
  statement {
    sid     = "AllowEksAuthToAssumeRoleForPodIdentity"
    effect  = "Allow"
    actions = ["sts:AssumeRole", "sts:TagSession"]
    principals {
      type        = "Service"
      identifiers = ["pods.eks.amazonaws.com"]
    }
    # Documented condition keys: the session tags EKS Pod Identity requests restrict which namespace and
    # service account can use the role, even if another association were created for it by mistake.
    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/kubernetes-namespace"
      values   = [var.namespace]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/kubernetes-service-account"
      values   = [var.service_account]
    }
  }
}

resource "aws_iam_role" "ledger_pod_identity" {
  name               = "prod-a-payments-ledger"
  assume_role_policy = data.aws_iam_policy_document.pod_identity_trust.json
}

# Least privilege, and ABAC on the session tags EKS Pod Identity adds.
data "aws_iam_policy_document" "ledger_permissions" {
  statement {
    sid       = "ReadOwnPrefix"
    effect    = "Allow"
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.statements_bucket}/ledger/*"]
    condition {
      test     = "StringEquals"
      variable = "aws:PrincipalTag/kubernetes-namespace"
      values   = [var.namespace]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:PrincipalTag/kubernetes-service-account"
      values   = [var.service_account]
    }
  }
}

resource "aws_iam_role_policy" "ledger" {
  name   = "ledger-read-statements"
  role   = aws_iam_role.ledger_pod_identity.id
  policy = data.aws_iam_policy_document.ledger_permissions.json
}

resource "aws_eks_pod_identity_association" "ledger" {
  cluster_name    = var.cluster_name
  namespace       = var.namespace
  service_account = var.service_account
  role_arn        = aws_iam_role.ledger_pod_identity.arn
}
