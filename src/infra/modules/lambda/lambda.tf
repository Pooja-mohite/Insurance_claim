resource "aws_lambda_function" "ingestion" {
  function_name    = "${var.project}-${var.env}-ingestion"
  role             = var.ingestion_lambda_role_arn
  filename         = var.ingestion_lambda_zip_path
  source_code_hash = filebase64sha256(var.ingestion_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"
  timeout          = 900

  environment {
    variables = {
      S3_BUCKET = var.s3_bucket_name
    }
  }
}

resource "aws_lambda_function" "payout" {
  function_name    = "${var.project}-${var.env}-payout"
  role             = var.payout_lambda_role_arn
  filename         = var.payout_lambda_zip_path
  source_code_hash = filebase64sha256(var.payout_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"
  timeout          = 180
}

data "aws_caller_identity" "current" {}

data "aws_partition" "current" {}

data "aws_region" "current" {}

resource "aws_lambda_function" "trigger" {
  function_name    = "${var.project}-${var.env}-trigger"
  role             = var.trigger_lambda_role_arn
  filename         = var.trigger_lambda_zip_path
  source_code_hash = filebase64sha256(var.trigger_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      STATE_MACHINE_ARN = "arn:${data.aws_partition.current.partition}:states:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:stateMachine:${var.project}-${var.env}-claims-processing"
    }
  }
}

resource "aws_lambda_function" "coverage" {
  function_name    = "${var.project}-${var.env}-coverage"
  role             = var.coverage_lambda_role_arn
  filename         = var.coverage_lambda_zip_path
  source_code_hash = filebase64sha256(var.coverage_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"
  memory_size      = 512
  timeout          = 180

  environment {
    variables = {
      S3_BUCKET = var.s3_bucket_name
    }
  }

  lifecycle {
    ignore_changes = [environment[0].variables["GEMINI_API_KEY"]]
  }
}
