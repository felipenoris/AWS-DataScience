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
