# Lab 22 — EKS workload identity (Chapter 33). Illustrative account IDs and names; no credentials in code.
# State backend: configure an S3 backend with locking in a real deployment (omitted: this module is validated, not applied).
terraform {
  required_version = ">= 1.16.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
}
