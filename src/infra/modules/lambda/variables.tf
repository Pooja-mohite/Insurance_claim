variable "env" {
  type = string
}

variable "project" {
  type = string
}

variable "ingestion_lambda_zip_path" {
  type = string
}

variable "coverage_lambda_zip_path" {
  type = string
}

variable "payout_lambda_zip_path" {
  type = string
}

variable "ingestion_lambda_role_arn" {
  type = string
}

variable "coverage_lambda_role_arn" {
  type = string
}

variable "payout_lambda_role_arn" {
  type = string
}

variable "s3_bucket_name" {
  type = string
}

variable "trigger_lambda_zip_path" {
  type = string
}

variable "trigger_lambda_role_arn" {
  type = string
}
