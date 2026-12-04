locals {
  # The one data lake administrator (decision 5): InfrastructureAccess alone. one() fails on
  # zero and on two - both are findings, neither may become an empty admins list.
  infrastructure_access_role_arn = one(data.aws_iam_roles.infrastructure_access.arns)

  # The governance manager (step 6, pass 2) - resolved the same way and for the same reason,
  # and not an admin by decision 5: it holds the specific grants in governance.tf instead.
  # one() failing here means the set is not provisioned in this account, which would make
  # every grant below aim at nothing - a loud failure rather than a silent no-op.
  governance_manager_role_arn = one(data.aws_iam_roles.governance_manager.arns)

  # The three catalog databases, as the grant targets of step 6. Built from the resources so
  # a fourth database cannot be added without deciding whether the governance manager sees
  # it - the alternative, a literal list, is the same set written twice (Lesson 14).
  governed_databases = {
    raw     = aws_glue_catalog_database.raw.name
    curated = aws_glue_catalog_database.curated.name
    dropbox = aws_glue_catalog_database.dropbox.name
  }

  # The consumer accounts of step 7's read shares. Staging reads by Stage 9 decision 3, the share 6b
  # step 2.3 revoked returning for the read alone, and Production's read rides beside its governed
  # write (shares.tf). The ids come from the aliased providers, so no account id enters a tracked
  # file, and an account that cannot be read fails by name here.
  consumer_accounts = {
    sandbox    = data.aws_caller_identity.sandbox.account_id
    staging    = data.aws_caller_identity.staging.account_id
    production = data.aws_caller_identity.production.account_id
  }

  # The five buckets. A name is permanent in this account - DenyLakeDeletionAndDeregistration
  # denies s3:DeleteBucket unconditionally (stage callout at 1.2) - so they are built from the
  # env token exactly as docs/GOVERNANCE.md prints them, and from nothing else.
  bucket_keys  = ["raw", "curated", "artifacts", "logs", "dropbox"]
  bucket_names = { for k in local.bucket_keys : k => "awsds-${var.env}-${k}" }
  bucket_arns  = { for k, n in local.bucket_names : k => "arn:${data.aws_partition.current.partition}:s3:::${n}" }

  # INT-05's allow-list branch, read live from [P] state - never pasted.
  consumer_vpce_ids = [
    for k, s in data.terraform_remote_state.consumer_vpc : s.outputs.s3_gateway_endpoint_id
  ]
  trusted_vpce_ids = sort(distinct(local.consumer_vpce_ids))

  # The peer account roots the cross-account statements hang off. A bucket policy validates
  # its Principal, so a role that does not exist when the policy is applied cannot be a
  # Principal - the account root is, and the ArnLike condition narrows it to the one role
  # (awsds-prod-job-exec, Stage 9's contract). The same idiom covers the writer, the Sandbox
  # persona.
  sandbox_root    = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.sandbox.account_id}:root"
  production_root = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.production.account_id}:root"

  # D18's writers: the data-scientist persona in each Interactive account. The path is the
  # reserved-SSO one and the suffix is minted per account, so both are patterns. No project role
  # is a writer: the derived zone's re-homing left Stage 5a step 9.3's extension point unconsumed
  # (Stage 6a 2.6).
  # Staging holds no writer: `DataScientistStagingAccess` carries `DenyEveryWrite`, and a pattern
  # matching a role that cannot write reads like a live grant.
  writer_role_patterns = [
    local.data_scientist_writer_pattern,
  ]

  # The data-scientist persona in Sandbox: the one principal the drop-box admits from any network
  # (D39), and the first of the writers above.
  data_scientist_writer_pattern = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.sandbox.account_id}:role/aws-reserved/sso.amazonaws.com/*/AWSReservedSSO_DataScientistAccess_*"

  # Stage 9 step 3's contract - the exact name deploytargets.py reads from both sides.
  prod_job_exec_pattern = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.production.account_id}:role/awsds-prod-job-exec"

  # The maintenance role's crawler reads the drop-box under this prefix; writers write under it,
  # dated by convention (incoming/<yyyy>/<mm>/<dd>/...). The policy scopes the prefix; the date
  # is a convention a policy cannot spell.
  dropbox_prefix = "incoming"
}
