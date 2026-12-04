# The D13 permissions boundary - awsds-<env>-project-boundary (name contract: ./aws/studio.py
# US-8). The one mechanism in this stage least likely to be overwritten by the thing it
# constrains.
#
# A boundary rather than a policy: D26 moved the authorship of the project execution roles to a
# blueprint (Lesson 11), and editing what the blueprint wrote is a change the next
# reconciliation may undo, silently. A boundary caps what the role can ever be granted, whoever
# writes the grant, and it is delivered by the blueprint configuration itself
# (environment_role_permission_boundary, blueprints.tf, 2026-08-21), so the service imposes it
# while creating the role rather than us racing it afterwards. INT-15's question survives the
# change and gets narrower: does the boundary stay attached across a reconciliation (Stage 6
# step 2.5, verification (v))?
#
# The first statement is Allow * on *, because a permissions boundary is a ceiling, not a grant:
# a principal's effective permissions are the intersection of its identity policies and this
# document. A boundary containing only Deny statements has an empty allow set and would stop the
# project role doing anything at all, including the work SMUS provisioned it for. So a
# deny-shaped ceiling is a total allow with the exclusions written under it, and the exclusions
# are the content:
#
#   1. D13         no direct S3 on Lake Formation-registered prefixes. This is why the object
#                  exists (Stage 6 decision 3's own wording: "the boundary stays for the job it
#                  exists for").
#   2. D18         the drop-box is carved out of that deny, because the one sanctioned direct
#                  write has to remain possible (docs/GOVERNANCE.md §Drop-box, INT-10).
#   3. the lake    the lake's data CMK is usable only through S3 - the same kms:ViaService
#      key        condition the key policy carries, each side scoping the other.
#   4. Stage 6     the step 3 pair, mirrored: jobs off the VPC, and the instance ceiling. The
#      step 3     persona set governs humans; this governs the roles the blueprint writes.
#   5. Stage 19    the fence, where a caller asks for it: the account's own buckets, keys,
#      decision   secrets, roles and repositories a project role never touches, and the services
#      21         its projects have no use for. AWS's policies on the role reach each of them
#                 by IAM (TM-30), and the boundary binds whatever version the role carries.
#   6. Stage 17    the Bedrock exception, where a caller sets var.bedrock_exception: the ceiling
#      decision   becomes every action but bedrock:*, and three sets of Bedrock calls are allowed
#      22 (a)     back by name (TM-36); with its knowledge_base, a fourth, an application's
#                 knowledge base, and the embeddings model's invoke for its service role alone.
#
# Absent: an Athena Spark clause. Decided 2026-08-19 by the user - an OU SCP reaches every IAM
# principal in this account, project roles included, so the clause would deny nothing the SCP
# does not, and where two policies deny one call only one is ever proven, the other reading as
# coverage while merely attached (Lesson 20). Revision trigger: the first principal in these
# accounts an OU SCP does not reach.

# The step 3 pair (and the three hardening statements beside them) come from the shared
# fragment, not from a copy: terraform-modules/sagemaker-denies/ is the one document, composed
# here and in terraform-live/identity/sso/ (Lesson 33). A relative source, because a git-sourced
# module clones the whole repository and its submodules resolve inside that clone; the pin is
# therefore this module's tag - a change to the denies is a new tag here too.
module "denies" {
  source = "../sagemaker-denies"

  allowed_instance_types = var.allowed_instance_types
}

data "aws_iam_policy_document" "project_boundary" {
  # The nine suppressions below are one finding, and a false one: checkov reads any policy
  # document as a grant, and this document is a permissions boundary. The two are opposite in
  # sign - a grant's `Allow *` hands out everything, a boundary's `Allow *` hands out nothing
  # and merely declines to narrow what the identity policy already granted. Every rule below
  # fires on the same statement, `CeilingIsEverythingTheIdentityPolicyGrants`, for the same
  # reason, and the header above is the argument. checkov has no `boundary` context to tell it
  # apart, so the judgement is recorded here (the runbook's rule: judge before suppressing).
  #
  # What would make these real: this document being attached as a policy to any principal. It
  # is attached in exactly one place - environment_role_permission_boundary on the blueprint
  # configuration (blueprints.tf) - and `./aws/studio.py` US-8 reads back that every
  # blueprint-provisioned project role carries it as a boundary. The day something attaches it
  # with aws_iam_role_policy_attachment, these nine stop being suppressions and become a bug.
  # checkov:skip=CKV_AWS_1:permissions BOUNDARY, not a grant - a total allow is the only shape a deny-shaped ceiling can have (header)
  # checkov:skip=CKV_AWS_49:idem - the "*" action IS the ceiling; the content is the Deny statements under it
  # checkov:skip=CKV_AWS_107:idem - no credential is exposed by a ceiling that grants nothing
  # checkov:skip=CKV_AWS_108:idem - the exfiltration control here is D13's s3:* deny, in this same document
  # checkov:skip=CKV_AWS_109:idem
  # checkov:skip=CKV_AWS_110:idem - a boundary can only reduce privilege, never escalate it
  # checkov:skip=CKV_AWS_111:idem
  # checkov:skip=CKV_AWS_356:idem
  # checkov:skip=CKV2_AWS_40:idem
  source_policy_documents = [module.denies.json]

  # ---------------------------------------------------------------- the ceiling itself
  #
  # With the Bedrock exception set, the ceiling is every action but Bedrock's, and the exception's
  # statements at the end of the document allow its calls back by name.
  statement {
    sid         = "CeilingIsEverythingTheIdentityPolicyGrants"
    effect      = "Allow"
    actions     = var.bedrock_exception == null ? ["*"] : null
    not_actions = var.bedrock_exception == null ? null : ["bedrock:*"]
    resources   = ["*"]
  }

  # ------------------------------------------------------------------------------- D13
  #
  # The ARN list is the bucket and its contents, both forms: `s3:ListBucket` is authorized
  # against the bucket arn and `s3:GetObject` against the object arn, so a deny naming only
  # one of the two leaves the other standing.
  statement {
    sid       = "DenyDirectS3OnLakeFormationRegisteredPrefixes"
    effect    = "Deny"
    actions   = ["s3:*"]
    resources = concat(var.lake_registered_bucket_arns, [for a in var.lake_registered_bucket_arns : "${a}/*"])
  }

  # ------------------------------------------------------------------------------- D18
  #
  # Not an exception to the deny above - the drop-box is a different bucket, and it is not
  # Lake Formation-registered: files land by IAM and are catalogued afterwards. The statement
  # is here because the boundary has to admit the write for the identity half of INT-10 to be
  # possible at all, and because a reader arriving at the deny above needs to find the
  # carve-out beside it rather than infer it.
  #
  # Open question 19 rides on this: the write is measured working and nothing catalogues what
  # lands there - the crawlers admit no principal that can start them. Granting the write is
  # not the same as the pipeline existing.
  statement {
    sid       = "AllowIngestionDropBoxWrite"
    effect    = "Allow"
    actions   = ["s3:PutObject"]
    resources = [var.lake_dropbox_write_arn]
  }

  statement {
    sid       = "DenyLakeDataKeyExceptThroughS3"
    effect    = "Deny"
    actions   = ["kms:*"]
    resources = [var.lake_data_key_arn]

    condition {
      test     = "StringNotEquals"
      variable = "kms:ViaService"
      values   = ["s3.${var.region}.amazonaws.com"]
    }
  }

  # ------------------------------------------------- the fence (Stage 19 decision 21, TM-30)
  #
  # What a project role never touches in an account that holds more than its projects. Each
  # statement exists only when its variable names something, so a caller that sets none renders
  # the document it rendered before.

  # The bucket and its objects, both forms, as D13's statement above.
  dynamic "statement" {
    for_each = length(var.fenced_bucket_names) > 0 ? [1] : []

    content {
      sid     = "DenyTheAccountsOwnBuckets"
      effect  = "Deny"
      actions = ["s3:*"]
      resources = concat(
        [for n in var.fenced_bucket_names : "arn:${data.aws_partition.current.partition}:s3:::${n}"],
        [for n in var.fenced_bucket_names : "arn:${data.aws_partition.current.partition}:s3:::${n}/*"],
      )
    }
  }

  # Every customer managed key of this account whose aliases are neither the project key's nor an
  # AWS managed key's. ForAllValues is true over a key with no alias, so an unaliased key is
  # denied too. The resource names this account's keys, so the lake's key keeps its own statement.
  dynamic "statement" {
    for_each = var.fence_customer_keys ? [1] : []

    content {
      sid       = "DenyCustomerKeysButTheProjectKey"
      effect    = "Deny"
      actions   = ["kms:*"]
      resources = ["arn:${data.aws_partition.current.partition}:kms:*:${data.aws_caller_identity.current.account_id}:key/*"]

      condition {
        test     = "ForAllValues:StringNotLike"
        variable = "kms:ResourceAliases"
        values   = ["alias/awsds-${var.env}-project", "alias/aws/*"]
      }
    }
  }

  dynamic "statement" {
    for_each = length(var.fenced_secret_names) > 0 ? [1] : []

    content {
      sid     = "DenyTheAccountsOwnSecrets"
      effect  = "Deny"
      actions = ["secretsmanager:*"]
      resources = [
        for n in var.fenced_secret_names :
        "arn:${data.aws_partition.current.partition}:secretsmanager:*:${data.aws_caller_identity.current.account_id}:secret:${n}"
      ]
    }
  }

  # With no role excepted the statement names every role; with some, every role but those.
  dynamic "statement" {
    for_each = var.fence_role_assumption && length(var.assumable_role_arns) == 0 ? [1] : []

    content {
      sid       = "DenyAssumingAnyRole"
      effect    = "Deny"
      actions   = ["sts:AssumeRole"]
      resources = ["*"]
    }
  }

  dynamic "statement" {
    for_each = var.fence_role_assumption && length(var.assumable_role_arns) > 0 ? [1] : []

    content {
      sid           = "DenyAssumingAnyRoleButTheNamedOnes"
      effect        = "Deny"
      actions       = ["sts:AssumeRole"]
      not_resources = var.assumable_role_arns
    }
  }

  dynamic "statement" {
    for_each = length(var.fenced_repository_names) > 0 ? [1] : []

    content {
      sid     = "DenyTheAccountsOwnRepositories"
      effect  = "Deny"
      actions = ["ecr:*"]
      resources = [
        for n in var.fenced_repository_names :
        "arn:${data.aws_partition.current.partition}:ecr:*:${data.aws_caller_identity.current.account_id}:repository/${n}"
      ]
    }
  }

  dynamic "statement" {
    for_each = length(var.fenced_services) > 0 ? [1] : []

    content {
      sid       = "DenyServicesNoProjectUsesHere"
      effect    = "Deny"
      actions   = [for s in var.fenced_services : "${s}:*"]
      resources = ["*"]
    }
  }

  # ------------------------------ the Bedrock exception (Stage 17 decision 22 (a), TM-36)
  #
  # What the ceiling's NotAction left out, allowed back by name. Each statement exists only where
  # var.bedrock_exception is set.

  # The model call, on the named profile and on each model behind it: a call through a profile is
  # authorized on both (SUP-300), and a guarded Converse carries bedrock:GuardrailIdentifier on both
  # passes (SUP-463). ArnLike on guardrail/*:* matches a numbered version of any guardrail of this
  # account; the DRAFT's ARN carries no version and an absent key matches nothing, so neither is
  # admitted. The guardrail's id is left open because a task creates it (decision 24 (b)).
  dynamic "statement" {
    for_each = var.bedrock_exception == null ? [] : [var.bedrock_exception]

    content {
      sid       = "AllowTheApplicationsModelUnderAPublishedGuardrail"
      effect    = "Allow"
      actions   = ["bedrock:InvokeModel"]
      resources = concat([statement.value.inference_profile_arn], statement.value.foundation_model_arns)

      condition {
        test     = "ArnLike"
        variable = "bedrock:GuardrailIdentifier"
        values   = ["${local.guardrails_of_the_account}:*"]
      }
    }
  }

  # ApplyGuardrail on every guardrail of the account. A guarded Converse asked no ApplyGuardrail of
  # the caller (verification xxxviii); whether an enforced account guardrail does is verification l.
  dynamic "statement" {
    for_each = var.bedrock_exception == null ? [] : [var.bedrock_exception]

    content {
      sid       = "AllowApplyingTheAccountsGuardrails"
      effect    = "Allow"
      actions   = ["bedrock:ApplyGuardrail"]
      resources = [local.guardrails_of_the_account]
    }
  }

  # The calls an application's guardrail task makes (decision 24 (b)), as Sandbox's trail recorded
  # them on 2026-11-22. ListGuardrails without an identifier and CreateGuardrail take no guardrail
  # ARN, so only "*" matches them; the identity statements carry the project-tag conditions.
  dynamic "statement" {
    for_each = var.bedrock_exception == null ? [] : [var.bedrock_exception]

    content {
      sid       = "AllowListingAndCreatingAGuardrail"
      effect    = "Allow"
      actions   = ["bedrock:CreateGuardrail", "bedrock:ListGuardrails"]
      resources = ["*"]
    }
  }

  dynamic "statement" {
    for_each = var.bedrock_exception == null ? [] : [var.bedrock_exception]

    content {
      sid    = "AllowKeepingAGuardrailOfTheAccount"
      effect = "Allow"
      actions = [
        "bedrock:CreateGuardrailVersion",
        "bedrock:GetGuardrail",
        "bedrock:ListTagsForResource",
        "bedrock:TagResource",
        "bedrock:UpdateGuardrail",
      ]
      resources = [local.guardrails_of_the_account, "${local.guardrails_of_the_account}:*"]
    }
  }

  # The account's own guardrail, which the account-level configuration enforces, takes none of the
  # three writes (decision 27 (a)). Its versions are named beside it.
  dynamic "statement" {
    for_each = var.bedrock_exception == null ? [] : [var.bedrock_exception]

    content {
      sid       = "DenyWritingTheAccountsGuardrail"
      effect    = "Deny"
      actions   = ["bedrock:CreateGuardrailVersion", "bedrock:TagResource", "bedrock:UpdateGuardrail"]
      resources = [statement.value.account_guardrail_arn, "${statement.value.account_guardrail_arn}:*"]
    }
  }

  # An application's knowledge base (Stage 17 step 10.7), where var.bedrock_exception.knowledge_base is
  # set: a task creates the knowledge base and its data source, starts and reads an ingestion job, and
  # retrieves. CreateKnowledgeBase, ListKnowledgeBases and AssociateThirdPartyKnowledgeBase take no
  # resource type (Service Reference v1.5), so only "*" matches them. The create also authorizes
  # TagResource on the new knowledge base and AssociateThirdPartyKnowledgeBase, which StartIngestionJob
  # authorizes too (the authorization reference's operations table, read 2026-11-24). The identity
  # statements carry the project-tag conditions.
  dynamic "statement" {
    for_each = local.knowledge_base == null ? [] : [local.knowledge_base]

    content {
      sid    = "AllowCreatingAndListingAKnowledgeBase"
      effect = "Allow"
      actions = [
        "bedrock:AssociateThirdPartyKnowledgeBase",
        "bedrock:CreateKnowledgeBase",
        "bedrock:ListKnowledgeBases",
      ]
      resources = ["*"]
    }
  }

  dynamic "statement" {
    for_each = local.knowledge_base == null ? [] : [local.knowledge_base]

    content {
      sid    = "AllowKeepingAKnowledgeBaseOfTheAccount"
      effect = "Allow"
      actions = [
        "bedrock:CreateDataSource",
        "bedrock:GetDataSource",
        "bedrock:GetIngestionJob",
        "bedrock:GetKnowledgeBase",
        "bedrock:ListDataSources",
        "bedrock:Retrieve",
        "bedrock:StartIngestionJob",
        "bedrock:TagResource",
      ]
      resources = [local.knowledge_bases_of_the_account]
    }
  }

  # The embeddings model's invoke, for the knowledge base's service role alone. The role carries this
  # boundary, since a project role passes it (conventions.md's rule for a role a non-administrator
  # influences), and Bedrock invokes the model as that role at ingestion and for each Retrieve's query
  # (Sandbox's trail, 2026-11-22). aws:PrincipalArn keeps the project role, which carries the same
  # boundary, outside the statement.
  dynamic "statement" {
    for_each = local.knowledge_base == null ? [] : [local.knowledge_base]

    content {
      sid       = "AllowTheKnowledgeBasesEmbeddingsModel"
      effect    = "Allow"
      actions   = ["bedrock:InvokeModel"]
      resources = statement.value.embeddings_model_arns

      condition {
        test     = "ArnEquals"
        variable = "aws:PrincipalArn"
        values   = statement.value.service_role_arns
      }
    }
  }
}

locals {
  # Every guardrail of this account; a numbered version's ARN is the guardrail's with `:<version>`.
  guardrails_of_the_account = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:guardrail/*"

  # Every knowledge base of this account, and the exception's knowledge base half, null where unset.
  knowledge_bases_of_the_account = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:knowledge-base/*"
  knowledge_base                 = try(var.bedrock_exception.knowledge_base, null)
}
