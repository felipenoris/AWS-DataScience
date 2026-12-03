# The state bucket, its encryption and the policy that names its readers, and nothing else - Stage 2
# step 2.1.
#
# This slice consumes no module (step 2.3). terraform-modules/s3-bucket and kms-key arrive at step
# 7, and docs/plan/conventions.md requires modules to be consumed by git tag, which cannot exist
# before the module does. Beyond the ordering, bootstrap is the slice that makes every other slice
# possible, and a dependency on the tree it bootstraps is how a repository acquires a cycle nobody
# can unwind at 23:00. Plain resources, and they stay that way after step 7 exists.
#
# Layer [P] (D11). Nothing here is destroyed between sessions and `make down` cannot reach it: the
# bucket holds its own state, so destroying it is a two-phase operation in reverse, which is what
# prevent_destroy says.

data "aws_caller_identity" "current" {}

data "aws_partition" "current" {}

# ------------------------------------------------------------------- the former state key
#
# No state object is written under this key any more: the bucket's default is the AWS managed key
# aws/s3 (below, Stage 12 decision due 6), and the backend names no key (scripts/tfhygiene/
# backend.py). The key stays while objects written under it remain, and leaves once Stage 12 step
# 11.3 has rewritten every one of them. It bills USD 1.00 a month until then.

resource "aws_kms_key" "tfstate" {
  # checkov:skip=CKV_AWS_7:automatic rotation off by Stage 12 decision due 5; docs/plan/runbooks/kms-rotation.md rotates by hand
  description = "Terraform state encryption - ${var.env}"

  enable_key_rotation     = false
  deletion_window_in_days = 30

  # Delegates to the account's IAM, the policy the key was created with; written out because checkov
  # requires it.
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EnableIamPolicyDelegationInThisAccount"
        Effect    = "Allow"
        Principal = { AWS = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
      }
    ]
  })

  tags = {
    Name = "awsds-${var.env}-tfstate"
  }
}

resource "aws_kms_alias" "tfstate" {
  name          = "alias/awsds-${var.env}-tfstate"
  target_key_id = aws_kms_key.tfstate.key_id
}

# ------------------------------------------------------------------------- the state bucket

# The checkov suppressions, decided here rather than discovered at the keyboard (step 6.5). A state
# bucket trips each of them by construction, and each reason is structural:
#
#   CKV_AWS_18  server access logging would be a SECOND bucket in this account holding a
#               record of every read of the state - the same secrets, one governance layer
#               thinner (Lesson 1). CloudTrail already records the API calls that matter and
#               Stage 11 owns S3 data events.
#   CKV_AWS_144 cross-region replication is a Stage 12 item with no line in
#               docs/plan/cost-model.md, and it would put a readable copy of every state file
#               outside the single Region this organization is confined to (1d step 12).
#   CKV2_AWS_62 event notifications have no consumer: there is no queue, no topic and no
#               function in this account, and Stage 12 is where "who is told when state
#               changes" becomes a question with an answer.
#
# The skips are inside the resource because that is where checkov reads them: above the block they
# are ordinary comments and the check fails anyway, measured on this slice's first run.
resource "aws_s3_bucket" "tfstate" {
  # checkov:skip=CKV_AWS_18:access logging = a second bucket with the same secrets (see above)
  # checkov:skip=CKV_AWS_144:replication is Stage 12, and it would copy state out of Region
  # checkov:skip=CKV2_AWS_62:no consumer for the notifications exists in this account
  bucket = "awsds-${var.env}-tfstate"

  # Both halves of docs/plan/conventions.md §5.1 rule 1, and they say different things:
  # force_destroy refuses to empty the bucket, prevent_destroy refuses to plan its removal.
  force_destroy = false

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id

  # SSE-KMS under the AWS managed key aws/s3 (Stage 12 decision due 6), named by its alias: the
  # provider holds kms_master_key_id as optional and computed, so a configuration without it keeps
  # the key already set (SUP-492). An alias resolves in the caller's account, and the bucket policy
  # admits this account's roles alone. The key bills no monthly fee, and S3 creates it on its first
  # use in the account. Its policy (read 2026-12-02 in Production) lets every principal of this
  # account use it through S3, so the key does not decide who reads the state: the bucket policy's
  # DenyObjectsToAllButTheStateRoles does. What the key keeps is the record. S3 decrypts through a
  # forward access session carrying the caller's identity (measured 2026-08-16: userIdentity = the
  # SSO role, invokedBy = fas.s3.amazonaws.com), so every read of a state object leaves a
  # kms:Decrypt event naming who read it: who and when, never the plaintext, whose data key KMS
  # logs as null. The backend sends no encryption header, so this default is what applies; the one
  # exception is production/pki/, whose backend names D36's key (pki-key.tf).
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = "alias/aws/s3"
    }

    # S3 Bucket Keys - docs/plan/cost-model.md. Without this, every object write is its own
    # kms:GenerateDataKey call at USD 0.03/10k; with it, one call covers many objects. A state
    # file is written on every apply, so this is not theoretical.
    #
    # The price is audit granularity, paid in CloudTrail. A bucket key derives the per-object keys,
    # so the KMS calls carry the bucket's encryptionContext ("aws:s3:arn":
    # "arn:aws:s3:::awsds-<env>-tfstate") where an object key would have carried
    # "<bucket>/<account>/<slice>/terraform.tfstate" - measured 2026-08-16 on the first applies.
    # Every slice of this account shares this bucket and its key, so the trail says "something in
    # this bucket was decrypted" rather than "the foundation state was read". S3 data events would
    # close the gap and are off by default; turning them on is Stage 11's, priced there.
    #
    # A cost/audit trade accepted at lab scale. D36's PKI state keeps its own key, so there the key
    # is the object.
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_public_access_block" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Two denies. TLS-only, written rather than inherited: checkov demands it at step 6.5 anyway, and a
# policy the linter adds for you is a policy nobody read; it denies the transport, not the
# principal, and closes the one case where a state file could cross a network in clear text.
#
# And the state's readers, by name (Stage 12 decision due 6): the infrastructure user's permission
# set, which applies every slice; the deploy roles, which read the keys their state_read_keys name;
# and the deploy runner's role, which reads production/registry/'s state (Stage 8 decision 14).
# Every other principal is refused the objects whatever its IAM allows, AWSAdministratorAccess and
# the Control Tower roles included. The list is CloudTrail's: from 2026-10-26 to 2026-12-02 the
# Decrypt events on Staging's state key name InfrastructureAccess and awsds-deploy-staging alone
# (Stage 12 step 11.3 reads the other accounts). The deny names object actions only, so the
# bucket's configuration, this policy included, stays with whoever IAM allows to change it
# (Lesson 18).
resource "aws_s3_bucket_policy" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  policy = data.aws_iam_policy_document.tfstate.json

  # The public access block must be in place before a bucket policy is attached, or S3 can reject
  # the policy as public-granting on a bucket that is not yet closed. Terraform cannot infer this
  # from the arguments: both resources only reference the bucket.
  depends_on = [aws_s3_bucket_public_access_block.tfstate]
}

data "aws_iam_policy_document" "tfstate" {
  statement {
    sid    = "DenyInsecureTransport"
    effect = "Deny"

    principals {
      type        = "AWS"
      identifiers = ["*"]
    }

    actions = ["s3:*"]

    resources = [
      aws_s3_bucket.tfstate.arn,
      "${aws_s3_bucket.tfstate.arn}/*",
    ]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }

  statement {
    sid    = "DenyObjectsToAllButTheStateRoles"
    effect = "Deny"

    principals {
      type        = "AWS"
      identifiers = ["*"]
    }

    actions = ["s3:GetObject*", "s3:PutObject*", "s3:DeleteObject*"]

    resources = ["${aws_s3_bucket.tfstate.arn}/*"]

    condition {
      test     = "ArnNotLike"
      variable = "aws:PrincipalArn"
      values = [
        "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/aws-reserved/sso.amazonaws.com/*AWSReservedSSO_InfrastructureAccess_*",
        "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/awsds-deploy-*",
        "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/awsds-*-runner-deploy",
      ]
    }
  }
}

# Every apply writes a version, and a lifecycle rule added later does not reach what has already
# accumulated, which is why this is here on day one rather than at Stage 12. The retention is a
# cost choice (step 2, decision 3), not a compliance one.
resource "aws_s3_bucket_lifecycle_configuration" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id

  rule {
    id     = "expire-noncurrent-state-versions"
    status = "Enabled"

    filter {}

    noncurrent_version_expiration {
      noncurrent_days = var.state_noncurrent_version_days
    }
  }

  rule {
    id     = "abort-incomplete-multipart-uploads"
    status = "Enabled"

    filter {}

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }

  # The bucket must be versioned before a noncurrent-version rule means anything.
  depends_on = [aws_s3_bucket_versioning.tfstate]
}
