resource "aws_sfn_state_machine" "this" {
  name       = "${var.project}-${var.env}-claims-processing"
  role_arn   = var.step_functions_role_arn
  definition = var.definition
}
