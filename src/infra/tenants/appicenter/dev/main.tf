terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
    }
  }
}

provider "aws" {
  region = var.region
}

module "infra" {
  source = "../../../"

  env                       = var.env
  project                   = var.project
  region                    = var.region
  ingestion_lambda_zip_path = var.ingestion_lambda_zip_path
  coverage_lambda_zip_path  = var.coverage_lambda_zip_path
  payout_lambda_zip_path    = var.payout_lambda_zip_path
  trigger_lambda_zip_path   = var.trigger_lambda_zip_path
}
