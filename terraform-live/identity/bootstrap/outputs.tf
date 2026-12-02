# Outputs - Stage 2 step 2.
#
# No slice reads these through terraform_remote_state, and none should: the backend literals come
# from scripts/tfhygiene/backend.py (step 2.5), the one place that knows how to build them. These
# exist so the apply ends by printing what it created - the values the log entry records, and the
# values `./aws/tf-backends.py` is then checked against.

output "state_bucket" {
  description = "The state bucket this account's slices use as their backend."
  value       = aws_s3_bucket.tfstate.bucket
}

output "state_bucket_arn" {
  description = "ARN of the state bucket."
  value       = aws_s3_bucket.tfstate.arn
}

output "state_kms_key_arn" {
  description = "ARN of the former state key, kept until Stage 12 step 11.3 has rewritten every object under it."
  value       = aws_kms_key.tfstate.arn
}

output "state_kms_alias" {
  description = "The former state key's alias, which backend.hcl named until Stage 12 decision due 6."
  value       = aws_kms_alias.tfstate.name
}
