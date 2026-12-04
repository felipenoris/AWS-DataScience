output "json" {
  description = "The rendered document, never attached directly: the persona sets and the project boundary compose it through source_policy_documents, and identity/org-policies/ compares the Workloads OU SCP's copy with it. There is no aws_iam_policy resource here on purpose: this module describes an intent, and the objects that carry it are a permission-set inline policy, a permissions boundary and an SCP, in different accounts."
  value       = data.aws_iam_policy_document.this.json
}

output "sids" {
  description = "The Sids this fragment contributes, so a caller can assert what it composed. The first two are contracts with ./aws/studio.py (US-9)."
  value       = [for s in jsondecode(data.aws_iam_policy_document.this.json).Statement : s.Sid]
}
