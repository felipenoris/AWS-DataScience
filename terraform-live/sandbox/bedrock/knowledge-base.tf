# app-genai's knowledge base in its `dev` project (Stage 17 step 10.7, decisions 12 and 25 (b)): the S3
# Vectors store and the knowledge base's service role, which a task must not write, and the statements
# of app-genai-dev's role for the calls its tasks make. The shape is the targets' genai.tf (staging/studio/
# and production/studio/), statement for statement, so `dev`'s first run reads what a target's runs:
# what differs is where the project key, the boundary and the projects bucket come from, read here by
# name from sandbox/sagemaker/, and the guardrail the role may apply, which Sandbox creates only for a
# sitting (application.tf's account_guardrail_enabled).
#
# sandbox/sagemaker/ names the bucket below in its s3vectors_bucket_names, which writes the key
# statement S3 Vectors' indexing needs (SUP-410), so that slice is applied before this one: its rank, 46,
# is below this slice's 52. A rename here is a rename there.
#
# The knowledge base and its data source are no resource here: the task `knowledge_base` creates them,
# naming the role and the index from the stage variables KB_ROLE_ARN and VECTOR_INDEX_ARN, which the
# developer exports as DEV_KB_ROLE_ARN and DEV_VECTOR_INDEX_ARN (examples/app-genai/README.md).

# The project key and the boundary, by name: both are sandbox/sagemaker/'s module's.
data "aws_kms_alias" "project" {
  name = "alias/awsds-${var.env}-project"
}

data "aws_iam_policy" "boundary" {
  name = local.boundary_name
}

data "aws_s3_bucket" "projects" {
  bucket = "awsds-${var.env}-smus-projects"
}

locals {
  # Titan Text Embeddings V2, In-Region; Sandbox's interactive SCP admits its foundation model (Stage 17
  # decision 11).
  app_genai_embeddings_model_arn = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}::foundation-model/amazon.titan-embed-text-v2:0"

  # S3 Vectors refuses a vector bucket name beginning with `aws` (SUP-501), so the project name is
  # spelled out, as in Parameter Store's paths (docs/plan/conventions.md, "Naming").
  app_genai_vector_bucket_name = "datascience-${var.env}-app-genai-vectors"
  app_genai_knowledge_bases    = "arn:${data.aws_partition.current.partition}:bedrock:${var.region}:${data.aws_caller_identity.current.account_id}:knowledge-base/*"

  # The documents the bundle carries, under every project's shared prefix of the projects bucket.
  app_genai_docs = "${data.aws_s3_bucket.projects.arn}/*/shared/app-genai/docs/*"

  # The stage that creates them, over the slice's default CostCenter.
  stage_17_tags = { CostCenter = "stage-17" }
}

resource "aws_s3vectors_vector_bucket" "app_genai" {
  vector_bucket_name = local.app_genai_vector_bucket_name

  encryption_configuration = [{
    sse_type    = "aws:kms"
    kms_key_arn = data.aws_kms_alias.project.target_key_arn
  }]

  tags = local.stage_17_tags
}

# The targets' index: Titan V2 at 1,024 dimensions, float32, cosine, and both Bedrock keys
# non-filterable (SUP-411). Every setting is create-only.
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

# A task passes this role, so it carries the project boundary, as in the targets.
resource "aws_iam_role" "app_genai_kb" {
  name                 = "awsds-${var.env}-app-genai-kb"
  description          = "app-genai knowledge base service role: reads the bundle's documents, invokes the embeddings model and writes the index. Stage 17 step 10.7."
  assume_role_policy   = data.aws_iam_policy_document.app_genai_kb_trust.json
  permissions_boundary = data.aws_iam_policy.boundary.arn

  tags = local.stage_17_tags
}

# The targets' statements, with the account's guardrails for the one guardrail the targets name.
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
    resources = [local.guardrails, local.guardrail_versions]
  }

  statement {
    sid       = "ListTheProjectsBucket"
    effect    = "Allow"
    actions   = ["s3:ListBucket"]
    resources = [data.aws_s3_bucket.projects.arn]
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
    resources = [data.aws_kms_alias.project.target_key_arn]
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

# The targets' project-role statements, attached to application_roles. AWS's
# SageMakerStudioProjectUserRolePolicy v77 already gives app-genai-dev's role every call but the create
# and the pass on a knowledge base tagged with its project (simulated 2026-11-24), so in `dev` a call
# may be allowed by either policy; the targets' boundary leaves this one alone.
resource "aws_iam_policy" "app_genai_knowledge_base" {
  name        = "awsds-${var.env}-app-genai-knowledge-base"
  description = "app-genai's knowledge base: create one with the caller's project tag, list the account's, keep and retrieve from one of the caller's project, and pass its service role to Bedrock. Stage 17 step 10.7."
  policy      = data.aws_iam_policy_document.app_genai_knowledge_base.json

  tags = local.stage_17_tags
}

data "aws_iam_policy_document" "app_genai_knowledge_base" {
  # checkov:skip=CKV_AWS_356:CreateKnowledgeBase, ListKnowledgeBases and AssociateThirdPartyKnowledgeBase take no resource type, so only "*" matches them; the create is bound by its request tag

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

  statement {
    sid       = "AuthorizeTheKnowledgeBasesDependentCheck"
    effect    = "Allow"
    actions   = ["bedrock:AssociateThirdPartyKnowledgeBase"]
    resources = ["*"]
  }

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
  for_each = toset(var.application_roles)

  role       = data.aws_iam_role.application[each.value].name
  policy_arn = aws_iam_policy.app_genai_knowledge_base.arn

  lifecycle {
    # A role outside the D13 boundary is not a project role this estate governs, whatever its name.
    precondition {
      condition     = try(data.aws_iam_role.application[each.value].permissions_boundary, "") == data.aws_iam_policy.boundary.arn
      error_message = "${each.value} does not carry the ${local.boundary_name} permissions boundary. A SMUS project role always does (INT-15); a role that does not is not one."
    }
  }
}
