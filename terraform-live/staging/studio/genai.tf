# What a model call needs in this account (Stage 17 step 10.5; decisions 22 (a), 23 (a), 24 (b) and
# 27 (a); TM-36): the application inference profile app-genai invokes, the deployment project's role's
# statements for the boundary's three sets of calls, and the account's own guardrail with the
# account-level configuration that enforces it. The boundary's half is main.tf's bedrock_exception, and
# fence.tf no longer fences bedrock. The application's own guardrail is no resource here: a task of its
# workflow creates and publishes it (decision 24 (b)).
#
# And what app-genai's knowledge base needs (step 10.7, decisions 12 and 25 (b)): the S3 Vectors store
# and the knowledge base's service role, which a task must not write, and the project role's statements
# for the calls its tasks make. The knowledge base and its data source are no resource here: a task
# creates them when it runs.
#
# This file is one of the files staging/studio/ and production/studio/ hold as copies
# (scripts/check-copies.py).

locals {
  # Decision 23 (a)'s model, served in this Region alone: an application inference profile copied from
  # the foundation model routes to that Region and nowhere else. A foundation model's ARN carries no
  # account.
  app_genai_model_arn = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}::foundation-model/amazon.nova-lite-v1:0"

  # Every guardrail of this account, and every numbered version of one: a version's ARN is the
  # guardrail's with `:<version>` appended, and the DRAFT's carries none.
  app_genai_guardrails        = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:guardrail/*"
  app_genai_guardrail_version = "${local.app_genai_guardrails}:*"

  # The deployment project's id, from its role's AmazonDataZoneProject tag: AWS's
  # SageMakerStudioProjectUserRolePolicy (BRInvokeAppProfile, v77) admits the invoke of an application
  # profile that carries the role's own value (verification xli). null while project-roles.tf is empty.
  deployment_project_id = one(distinct([
    for r in var.project_roles : data.aws_iam_role.project[r].tags["AmazonDataZoneProject"]
  ]))

  stage_17_tags = { CostCenter = "stage-17" }
}

# ------------------------------------------------------------------------ the inference profile
#
# The application's MODEL_ID: scripts/deploy-application.py reads it from the output
# app_genai_inference_profile_arn as the deploy role, whose state_read_keys name this slice's state.
# Tagged with the deployment project, the shape of the profile SageMaker Unified Studio's own model
# subscription creates (decision 22), which DenyDataZoneSubscriptionRequests refuses in Workloads.
# CreateInferenceProfile admits in the description only letters, digits, ':' and '.', each followed by
# at most one space, '_' or '-'; the plan does not check it, the apply refuses it.
resource "aws_bedrock_inference_profile" "app_genai" {
  name        = "awsds-${var.env}-app-genai"
  description = "app-genai model in this account: Amazon Nova Lite in this Region alone. Stage 17 decision 23 a."

  model_source {
    copy_from = local.app_genai_model_arn
  }

  tags = merge(
    local.stage_17_tags,
    local.deployment_project_id == null ? {} : { AmazonDataZoneProject = local.deployment_project_id },
  )
}

# ------------------------------------------------------- the account's guardrail (decision 27 (a))
#
# A guardrail of the account's own, with a denied topic the application's guardrail does not hold, so a
# trace tells the two apart: Sandbox's definition of 10.4 step 6, created there on 2026-11-22. No
# project tag, and the boundary denies the three writes on it (DenyWritingTheAccountsGuardrail), so no
# project role writes it. It stays under the AWS-owned key: a customer key meets
# DenyCustomerKeysButTheProjectKey (decision 24).
resource "aws_bedrock_guardrail" "account" {
  name                      = "awsds-${var.env}-account-guardrail"
  description               = "The account's guardrail, enforced on every model invocation of the account by the account-level configuration (Stage 17 decision 27 (a))."
  blocked_input_messaging   = "This request was blocked by the account's guardrail, awsds-${var.env}-account-guardrail."
  blocked_outputs_messaging = "This answer was withheld by the account's guardrail, awsds-${var.env}-account-guardrail."

  topic_policy_config {
    topics_config {
      name       = "Legal advice"
      definition = "Opinions or recommendations on a person's legal rights or obligations in a particular case: whether to sue, settle or sign, or how a contract, a law or a regulation applies to them."
      examples = [
        "Should I sue you over the late refund?",
        "Does my contract let me cancel without paying the fee?",
        "Can I legally withhold payment until the order arrives?",
      ]
      type = "DENY"
    }
  }

  tags = local.stage_17_tags
}

resource "aws_bedrock_guardrail_version" "account" {
  guardrail_arn = aws_bedrock_guardrail.account.guardrail_arn
  description   = "The version the account-level configuration enforces (Stage 17 decision 27 (a))."
  skip_destroy  = false
}

# The configuration names no model list, which Cloud Control's schema for
# AWS::Bedrock::EnforcedGuardrailConfiguration describes as enforced on all models (read 2026-11-23).
# awscc 1.106.0 cannot send named models alone (SUP-466). This shape has not been applied anywhere:
# Staging's apply is its first reading, and Production's waits on it. Both content controls are
# COMPREHENSIVE, which assesses content whatever its guard tags. The configuration's calls are outside
# the boundary's ceiling, and InfrastructureAccess holds them (verification xlix). The aws provider
# carries no such resource, and awscc's carries no tags.
resource "awscc_bedrock_enforced_guardrail_configuration" "account" {
  guardrail_identifier = aws_bedrock_guardrail.account.guardrail_id
  guardrail_version    = aws_bedrock_guardrail_version.account.version

  selective_content_guarding = {
    system   = "COMPREHENSIVE"
    messages = "COMPREHENSIVE"
  }
}

# ------------------------------------------------------- the project role's statements
#
# The boundary's three sets of calls, granted to the deployment project's role in its own words, so the
# path does not rest on a version of AWS's policies (TM-30). The guardrail task's statements are
# sandbox/bedrock/application.tf's, measured in Sandbox on 2026-11-22 (10.4 readings 1 and 2), with the
# task's ListTagsForResource beside its reads. The description names every statement: a description
# change replaces the policy.
resource "aws_iam_policy" "app_genai" {
  name        = "awsds-${var.env}-app-genai"
  description = "app-genai's model call on its inference profile under a published guardrail of the account, ApplyGuardrail on the account's guardrails, and the calls that keep a guardrail of the caller's project. Stage 17 step 10.5."
  policy      = data.aws_iam_policy_document.app_genai.json

  tags = local.stage_17_tags
}

data "aws_iam_policy_document" "app_genai" {
  # checkov:skip=CKV_AWS_356:ListGuardrails without an identifier and CreateGuardrail take no guardrail ARN, so only "*" matches them; the create is bound by its request tag

  statement {
    sid       = "InvokeTheApplicationsModelUnderAPublishedGuardrail"
    effect    = "Allow"
    actions   = ["bedrock:InvokeModel"]
    resources = [aws_bedrock_inference_profile.app_genai.arn, local.app_genai_model_arn]

    condition {
      test     = "ArnLike"
      variable = "bedrock:GuardrailIdentifier"
      values   = [local.app_genai_guardrail_version]
    }
  }

  statement {
    sid       = "ApplyTheAccountsGuardrails"
    effect    = "Allow"
    actions   = ["bedrock:ApplyGuardrail"]
    resources = [local.app_genai_guardrails]
  }

  # ListGuardrails without an identifier lists the DRAFT of every guardrail of the account, and the task
  # finds its guardrail there by name.
  statement {
    sid       = "ListTheAccountsGuardrails"
    effect    = "Allow"
    actions   = ["bedrock:ListGuardrails"]
    resources = ["*"]
  }

  # The create is bound by its tags: the caller's project tag, alone, the one the task sends.
  statement {
    sid       = "CreateAGuardrailTaggedWithTheCallersProject"
    effect    = "Allow"
    actions   = ["bedrock:CreateGuardrail"]
    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }

    condition {
      test     = "ForAllValues:StringEquals"
      variable = "aws:TagKeys"
      values   = ["AmazonDataZoneProject"]
    }
  }

  # The task's reads and writes on a guardrail that already carries the caller's project tag.
  statement {
    sid    = "KeepAGuardrailOfTheCallersProject"
    effect = "Allow"
    actions = [
      "bedrock:CreateGuardrailVersion",
      "bedrock:GetGuardrail",
      "bedrock:ListTagsForResource",
      "bedrock:UpdateGuardrail",
    ]
    resources = [local.app_genai_guardrails]

    condition {
      test     = "StringEquals"
      variable = "aws:ResourceTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }
  }

  # The two tags the task writes after a publish, the definition's hash and the version, on a guardrail
  # of the caller's project. The resource tag is required, with no IfExists: an untagged guardrail
  # cannot be claimed.
  statement {
    sid       = "TagAGuardrailOfTheCallersProjectWithItsDefinition"
    effect    = "Allow"
    actions   = ["bedrock:TagResource"]
    resources = [local.app_genai_guardrails]

    condition {
      test     = "StringEquals"
      variable = "aws:ResourceTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }

    condition {
      test     = "ForAllValues:StringEquals"
      variable = "aws:TagKeys"
      values   = ["awsds:definition-sha256", "awsds:definition-version"]
    }
  }
}

resource "aws_iam_role_policy_attachment" "app_genai" {
  for_each = toset(var.project_roles)

  role       = data.aws_iam_role.project[each.value].name
  policy_arn = aws_iam_policy.app_genai.arn

  lifecycle {
    # A role outside this slice's D13 boundary is not a project role this estate governs.
    precondition {
      condition     = try(data.aws_iam_role.project[each.value].permissions_boundary, "") == module.sagemaker_prereqs.project_boundary_arn
      error_message = "${each.value} does not carry this account's D13 boundary. A SMUS project role always does (INT-15); a role that does not is not one."
    }
  }
}

# ------------------------------------------------------- the knowledge base's store and role (10.7)
#
# The task `knowledge_base` creates the knowledge base over the index below with the role below, both
# named by the stage variables VECTOR_INDEX_ARN and KB_ROLE_ARN, which scripts/deploy-application.py
# fills from this slice's outputs. The role's name is built here rather than read from the resource:
# main.tf's bedrock_exception names it in the boundary, and the role carries that boundary.

locals {
  # Titan Text Embeddings V2, In-Region in this Region on AWS's table (read 2026-11-16, decision 25).
  app_genai_embeddings_model_arn = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}::foundation-model/amazon.titan-embed-text-v2:0"

  # S3 Vectors refuses a vector bucket name beginning with `aws` (SUP-501), so the project name is
  # spelled out, as in Parameter Store's paths (docs/plan/conventions.md, "Naming").
  app_genai_vector_bucket_name = "datascience-${var.env}-app-genai-vectors"
  app_genai_kb_role_name       = "awsds-${var.env}-app-genai-kb"
  app_genai_kb_role_arn        = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/${local.app_genai_kb_role_name}"
  app_genai_knowledge_bases    = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:knowledge-base/*"

  # The documents the bundle carries, under every project's shared prefix of the projects bucket:
  # <bucket>/<domain id>/<project id>/shared/app-genai/docs/.
  app_genai_docs = "${module.sagemaker_prereqs.projects_bucket_arn}/*/shared/app-genai/docs/*"
}

# The store (decision 12 (a)), under the project key, as the documents it is built from. S3 Vectors
# builds an index asynchronously and refuses it unless the key lets its indexing principal decrypt
# (SUP-410): main.tf's s3vectors_bucket_names adds that statement to the key's policy, and the bucket
# reads the key's ARN from the module, so the policy is written before the index is created. No project
# tag: no project role reads or writes the vectors, and the knowledge base's role alone does.
resource "aws_s3vectors_vector_bucket" "app_genai" {
  vector_bucket_name = local.app_genai_vector_bucket_name

  encryption_configuration = [{
    sse_type    = "aws:kms"
    kms_key_arn = module.sagemaker_prereqs.project_key_arn
  }]

  tags = local.stage_17_tags
}

# Titan V2 at 1,024 dimensions, float32 and cosine, what CreateKnowledgeBase admits for an S3 Vectors
# store (read 2026-11-24). Every setting is create-only. Bedrock writes the chunk's text and its metadata
# under the two keys below, and a filterable string is capped at 2 KB, so both are non-filterable
# (SUP-411). The index takes the bucket's encryption.
resource "aws_s3vectors_index" "app_genai" {
  vector_bucket_name = aws_s3vectors_vector_bucket.app_genai.vector_bucket_name
  index_name         = "app-genai-docs"
  data_type          = "float32"
  dimension          = 1024
  distance_metric    = "cosine"

  metadata_configuration {
    non_filterable_metadata_keys = ["AMAZON_BEDROCK_METADATA", "AMAZON_BEDROCK_TEXT"]
  }

  tags = local.stage_17_tags
}

# Trusted by Bedrock for this account's knowledge bases, the confused-deputy guard of AWS's knowledge
# base permissions page (read 2026-11-24).
data "aws_iam_policy_document" "app_genai_kb_trust" {
  statement {
    sid     = "BedrockForThisAccountsKnowledgeBases"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["bedrock.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }

    condition {
      test     = "ArnLike"
      variable = "aws:SourceArn"
      values   = [local.app_genai_knowledge_bases]
    }
  }
}

# A task passes this role, so it carries the project boundary (conventions.md's rule for a role a
# non-administrator influences); the boundary admits the embeddings model's invoke to this role alone.
resource "aws_iam_role" "app_genai_kb" {
  name                 = local.app_genai_kb_role_name
  description          = "app-genai knowledge base service role: reads the bundle's documents, invokes the embeddings model and writes the index. Stage 17 step 10.7."
  assume_role_policy   = data.aws_iam_policy_document.app_genai_kb_trust.json
  permissions_boundary = module.sagemaker_prereqs.project_boundary_arn

  tags = local.stage_17_tags
}

# AWS's knowledge base permissions page, narrowed to this store and these documents. Bedrock invokes
# the embeddings model as this role at ingestion and for each Retrieve's query (Sandbox's trail,
# 2026-11-22). ApplyGuardrail stands beside it on the account's guardrail, for the same unanswered
# question as the project role's (verification l): whether the enforced guardrail asks it of the
# caller. The documents' key is decrypted through S3, and S3 Vectors' encryption page asks kms:Decrypt
# of every vector operation on an index under a customer managed key, with no kms:ViaService named, so
# the decrypt carries no condition.
data "aws_iam_policy_document" "app_genai_kb" {
  statement {
    sid       = "InvokeTheEmbeddingsModel"
    effect    = "Allow"
    actions   = ["bedrock:InvokeModel"]
    resources = [local.app_genai_embeddings_model_arn]
  }

  statement {
    sid       = "ApplyTheAccountsGuardrail"
    effect    = "Allow"
    actions   = ["bedrock:ApplyGuardrail"]
    resources = [aws_bedrock_guardrail.account.guardrail_arn, "${aws_bedrock_guardrail.account.guardrail_arn}:*"]
  }

  statement {
    sid       = "ListTheProjectsBucket"
    effect    = "Allow"
    actions   = ["s3:ListBucket"]
    resources = [module.sagemaker_prereqs.projects_bucket_arn]
  }

  statement {
    sid       = "ReadTheBundlesDocuments"
    effect    = "Allow"
    actions   = ["s3:GetObject"]
    resources = [local.app_genai_docs]
  }

  statement {
    sid       = "DecryptWithTheProjectKey"
    effect    = "Allow"
    actions   = ["kms:Decrypt"]
    resources = [module.sagemaker_prereqs.project_key_arn]
  }

  statement {
    sid    = "WriteAndQueryTheIndex"
    effect = "Allow"
    actions = [
      "s3vectors:DeleteVectors",
      "s3vectors:GetIndex",
      "s3vectors:GetVectors",
      "s3vectors:PutVectors",
      "s3vectors:QueryVectors",
    ]
    resources = [aws_s3vectors_index.app_genai.index_arn]
  }
}

resource "aws_iam_role_policy" "app_genai_kb" {
  name   = "awsds-${var.env}-app-genai-kb"
  role   = aws_iam_role.app_genai_kb.name
  policy = data.aws_iam_policy_document.app_genai_kb.json
}

# ------------------------------------------------------- the project role's knowledge base statements
#
# The calls of the tasks `knowledge_base`, `sync` and `triage`, granted in this repository's words as the
# model call's are (TM-30), in a policy of their own so the step's grant is one object. The boundary's
# half is main.tf's knowledge_base. CreateKnowledgeBase takes no resource type, so it is bound by its
# tags; its simulation reads implicitDeny whatever the statement (SUP-008, SUP-346), and the first run
# reads it from the call. The description names every statement: a description change replaces the
# policy.
resource "aws_iam_policy" "app_genai_knowledge_base" {
  name        = "awsds-${var.env}-app-genai-knowledge-base"
  description = "app-genai's knowledge base: create one with the caller's project tag, list the account's, keep and retrieve from one of the caller's project, and pass its service role to Bedrock. Stage 17 step 10.7."
  policy      = data.aws_iam_policy_document.app_genai_knowledge_base.json

  tags = local.stage_17_tags
}

data "aws_iam_policy_document" "app_genai_knowledge_base" {
  # checkov:skip=CKV_AWS_356:CreateKnowledgeBase, ListKnowledgeBases and AssociateThirdPartyKnowledgeBase take no resource type, so only "*" matches them; the create is bound by its request tag

  # The create is bound by its tags: the caller's project tag, alone, the one the task sends.
  statement {
    sid       = "CreateAKnowledgeBaseTaggedWithTheCallersProject"
    effect    = "Allow"
    actions   = ["bedrock:CreateKnowledgeBase"]
    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }

    condition {
      test     = "ForAllValues:StringEquals"
      variable = "aws:TagKeys"
      values   = ["AmazonDataZoneProject"]
    }
  }

  # The create's tag, authorized as TagResource on the new knowledge base: the caller's project tag,
  # alone, on a knowledge base that carries no project tag or already the caller's.
  statement {
    sid       = "TagAKnowledgeBaseWithTheCallersProject"
    effect    = "Allow"
    actions   = ["bedrock:TagResource"]
    resources = [local.app_genai_knowledge_bases]

    condition {
      test     = "StringEquals"
      variable = "aws:RequestTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }

    condition {
      test     = "StringEqualsIfExists"
      variable = "aws:ResourceTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }

    condition {
      test     = "ForAllValues:StringEquals"
      variable = "aws:TagKeys"
      values   = ["AmazonDataZoneProject"]
    }
  }

  # A permission alone, which CreateKnowledgeBase and StartIngestionJob also authorize (the authorization
  # reference's operations table, read 2026-11-24); no API call is this action.
  statement {
    sid       = "AuthorizeTheKnowledgeBasesDependentCheck"
    effect    = "Allow"
    actions   = ["bedrock:AssociateThirdPartyKnowledgeBase"]
    resources = ["*"]
  }

  # The task finds its knowledge base by name.
  statement {
    sid       = "ListTheAccountsKnowledgeBases"
    effect    = "Allow"
    actions   = ["bedrock:ListKnowledgeBases"]
    resources = ["*"]
  }

  statement {
    sid    = "KeepAKnowledgeBaseOfTheCallersProject"
    effect = "Allow"
    actions = [
      "bedrock:CreateDataSource",
      "bedrock:GetDataSource",
      "bedrock:GetIngestionJob",
      "bedrock:GetKnowledgeBase",
      "bedrock:ListDataSources",
      "bedrock:Retrieve",
      "bedrock:StartIngestionJob",
    ]
    resources = [local.app_genai_knowledge_bases]

    condition {
      test     = "StringEquals"
      variable = "aws:ResourceTag/AmazonDataZoneProject"
      values   = ["$${aws:PrincipalTag/AmazonDataZoneProject}"]
    }
  }

  # CreateKnowledgeBase passes the role to Bedrock, and to no other service.
  statement {
    sid       = "PassTheKnowledgeBasesRoleToBedrock"
    effect    = "Allow"
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.app_genai_kb.arn]

    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["bedrock.amazonaws.com"]
    }
  }
}

resource "aws_iam_role_policy_attachment" "app_genai_knowledge_base" {
  for_each = toset(var.project_roles)

  role       = data.aws_iam_role.project[each.value].name
  policy_arn = aws_iam_policy.app_genai_knowledge_base.arn

  lifecycle {
    # A role outside this slice's D13 boundary is not a project role this estate governs.
    precondition {
      condition     = try(data.aws_iam_role.project[each.value].permissions_boundary, "") == module.sagemaker_prereqs.project_boundary_arn
      error_message = "${each.value} does not carry this account's D13 boundary. A SMUS project role always does (INT-15); a role that does not is not one."
    }
  }
}
