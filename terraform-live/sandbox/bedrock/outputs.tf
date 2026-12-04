# What this slice publishes.
#
# Nothing here is read by another slice today. The outputs exist so the state answers the two
# questions an operator asks without reading the plan: what the policy is called, and which
# projects currently hold it.

output "policy_arn" {
  description = "The Bedrock grant. Named in the runbook's aws CLI equivalent, so the two forms attach the same policy rather than two copies of one."
  value       = aws_iam_policy.bedrock_assistant.arn
}

output "attached_project_roles" {
  description = "The project roles that hold the grant right now. An empty list is legal: a fresh account has no project yet."
  value       = sort(var.project_roles)
}

output "application_policy_arn" {
  description = "The application grant (application.tf): an application's own guardrail, and the deny behind application_guardrail_required."
  value       = aws_iam_policy.bedrock_application.arn
}

output "attached_application_roles" {
  description = "The project roles that hold the application grant right now."
  value       = sort(var.application_roles)
}

output "account_guardrail" {
  description = "The account's guardrail and the version the account-level configuration enforces, while account_guardrail_enabled is true; null otherwise."
  value = var.account_guardrail_enabled ? {
    arn     = aws_bedrock_guardrail.account[0].guardrail_arn
    version = aws_bedrock_guardrail_version.account[0].version
  } : null
}

output "scoped_model_arns" {
  description = "The resources the grant names, both groups. The Interactive OU's DenyBedrockInvocationOutsideTheScopedModels is written against the same two lists (Stage 6e decision 15); the endpoint policy of step 4 names no model (4.4)."
  value = {
    inference_profiles = sort(local.profile_arns)
    foundation_models  = sort(local.foundation_model_arns)
  }
}

output "app_genai_knowledge_base_role_arn" {
  description = "app-genai's knowledge base service role in its dev project (knowledge-base.tf): the developer's DEV_KB_ROLE_ARN."
  value       = aws_iam_role.app_genai_kb.arn
}

output "app_genai_vector_index_arn" {
  description = "app-genai's S3 Vectors index in its dev project (knowledge-base.tf): the developer's DEV_VECTOR_INDEX_ARN."
  value       = aws_s3vectors_index.app_genai.index_arn
}
