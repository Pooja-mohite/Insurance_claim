output "ingestion_lambda_role_arn" {
  description = "ARN of the ingestion Lambda execution role."
  value       = aws_iam_role.ingestion_lambda.arn
}

output "ingestion_lambda_role_name" {
  description = "Name of the ingestion Lambda execution role."
  value       = aws_iam_role.ingestion_lambda.name
}

output "payout_lambda_role_arn" {
  description = "ARN of the payout Lambda execution role."
  value       = aws_iam_role.payout_lambda.arn
}

output "payout_lambda_role_name" {
  description = "Name of the payout Lambda execution role."
  value       = aws_iam_role.payout_lambda.name
}

output "coverage_lambda_role_arn" {
  description = "ARN of the coverage Lambda execution role."
  value       = aws_iam_role.coverage_lambda.arn
}

output "coverage_lambda_role_name" {
  description = "Name of the coverage Lambda execution role."
  value       = aws_iam_role.coverage_lambda.name
}

output "trigger_lambda_role_arn" {
  value = aws_iam_role.trigger_lambda.arn
}

output "step_functions_role_arn" {
  description = "ARN of the Step Functions execution role."
  value       = aws_iam_role.step_functions.arn
}

output "step_functions_role_name" {
  description = "Name of the Step Functions execution role."
  value       = aws_iam_role.step_functions.name
}
