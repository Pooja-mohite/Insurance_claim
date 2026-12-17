module "iam" {
  source = "./modules/iam"

  env     = var.env
  project = var.project
}

module "s3" {
  source = "./modules/s3"

  env     = var.env
  project = var.project
}

module "lambda" {
  source = "./modules/lambda"

  env                       = var.env
  project                   = var.project
  ingestion_lambda_zip_path = var.ingestion_lambda_zip_path
  coverage_lambda_zip_path  = var.coverage_lambda_zip_path
  payout_lambda_zip_path    = var.payout_lambda_zip_path
  trigger_lambda_zip_path   = var.trigger_lambda_zip_path
  ingestion_lambda_role_arn = module.iam.ingestion_lambda_role_arn
  coverage_lambda_role_arn  = module.iam.coverage_lambda_role_arn
  payout_lambda_role_arn    = module.iam.payout_lambda_role_arn
  trigger_lambda_role_arn   = module.iam.trigger_lambda_role_arn
  s3_bucket_name            = module.s3.bucket_name
}

module "step_functions" {
  source = "./modules/step_functions"

  env                     = var.env
  project                 = var.project
  step_functions_role_arn = module.iam.step_functions_role_arn
  definition = templatefile("${path.module}/../step_functions/claims-processing.asl.json", {
    ingestion_lambda_arn = module.lambda.ingestion_lambda_arn
    payout_lambda_arn    = module.lambda.payout_lambda_arn
    coverage_lambda_arn  = module.lambda.coverage_lambda_arn
  })
}

data "aws_partition" "current" {}

resource "aws_lambda_permission" "s3_trigger" {
  statement_id  = "AllowExecutionFromS3ClaimsBucket"
  action        = "lambda:InvokeFunction"
  function_name = module.lambda.trigger_lambda_arn
  principal     = "s3.amazonaws.com"
  source_arn    = "arn:${data.aws_partition.current.partition}:s3:::${module.s3.bucket_name}"
}

resource "aws_s3_bucket_notification" "claims" {
  bucket = module.s3.bucket_name

  lambda_function {
    lambda_function_arn = module.lambda.trigger_lambda_arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "appicenter/claim"
    filter_suffix       = ".pdf"
  }

  depends_on = [aws_lambda_permission.s3_trigger]
}
