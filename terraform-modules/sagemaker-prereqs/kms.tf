# The account's project KMS key (Stage 6 step 2.1).
#
# It encrypts the resources a blueprint provisions in this account that take a customer key -
# the per-project SageMaker AI domain's EBS volumes and its home EFS, the blueprint's own
# artifacts. It is not the account's data key: docs/GOVERNANCE.md §Encryption puts one data CMK
# per account (alias/awsds-<env>-data, D31) and the derived zone lives under it. A project's
# scratch volume and a governed copy of the lake are not the same blast radius, and the data
# key's policy is a control this module has no business widening.
#
# Two consumers name this key: Tooling's KmsKeyArn regional parameter in blueprints.tf - the
# wizard's optional "Data encryption" field, which the API-enabled configuration had silently
# left at the AWS managed key (aws-samples' SMUS-IaC Tooling block, 2026-08-22) - and the
# projects bucket's SSE in s3.tf.
#
# The policy is not the delegate-to-IAM default, because the first deploy to reach KMS
# validation died with "Could not resolve KMS key ... may not be accessible". The validator is
# the datazone service principal and the domain execution role, which lives in the domain
# account; neither passes through delegate-to-IAM, which only reaches this account's own IAM
# principals. The statements below are the documented contract for a CMK handed to the Tooling
# blueprint (adminguide/sagemaker-unified-studio-provisioned-resources-key-permissions.html),
# adapted: our role names for the doc's console names, this Region for its us-east-1, the
# category-1 roster for its full menu, and this organization's id on the doc's two statements
# for every principal. The Airflow CreateGrant statement is absent because the blueprint it serves,
# `Workflows`, is category 3. The Redshift one joins while var.redshift_serverless_enabled configures
# `RedshiftServerless` (Stage 21 decision 1 (b)), in the same switch as its blueprint (Lesson 14).
locals {
  # The IAM-delegation root statement the default policy had - kept first, because losing it
  # would orphan the key from its own account's administration.
  key_policy_iam_delegation = [
    {
      Sid       = "EnableIamPolicyDelegationInThisAccount"
      Effect    = "Allow"
      Principal = { AWS = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:root" }
      Action    = "kms:*"
      Resource  = "*"
    },
  ]

  # The domain-side principals: the datazone service principal always; the domain execution
  # role joins when the caller knows it (null before blueprints_enabled, like domain_id).
  smus_domain_principal = merge(
    { Service = ["datazone.amazonaws.com"] },
    var.domain_execution_role_arn != null ? { AWS = [var.domain_execution_role_arn] } : {}
  )

  key_policy_smus_domain = [
    # What the deploy-time validator and the domain's own operations need - DescribeKey is the
    # call the 2026-08-22 failure named ("resolve to its canonical ARN").
    {
      Sid       = "AllowKmsKeyUsageForSageMakerDomain"
      Effect    = "Allow"
      Principal = local.smus_domain_principal
      Action = [
        "kms:Encrypt",
        "kms:Decrypt",
        "kms:ReEncrypt*",
        "kms:GenerateDataKey*",
        "kms:DescribeKey",
        "kms:CreateGrant",
      ]
      Resource = "*"
    },
    {
      Sid       = "AllowSageMakerDomainKmsGrantPermissions"
      Effect    = "Allow"
      Principal = local.smus_domain_principal
      Action = [
        "kms:ListGrants",
        "kms:RevokeGrant",
      ]
      Resource = "*"
    },
    # CloudWatch Logs encrypts the blueprint-created log groups with this key. The doc's three
    # name patterns are kept: /aws/mwaa-serverless* matches the groups the serverless Workflows
    # surface creates (6d step 4), and airflow-* waits on the category-3 Workflows blueprint - a
    # log statement scoped by encryption context admits nothing until such a group exists.
    {
      Sid       = "AllowKmsPermissionsForCloudWatch"
      Effect    = "Allow"
      Principal = { Service = "logs.${var.region}.amazonaws.com" }
      Action = [
        "kms:Encrypt*",
        "kms:Decrypt*",
        "kms:ReEncrypt*",
        "kms:GenerateDataKey*",
        "kms:Describe*",
      ]
      Resource = "*"
      Condition = {
        ArnLike = {
          "kms:EncryptionContext:aws:logs:arn" = [
            "arn:${data.aws_partition.current.partition}:logs:${var.region}:${data.aws_caller_identity.current.account_id}:log-group:datazone-*",
            "arn:${data.aws_partition.current.partition}:logs:${var.region}:${data.aws_caller_identity.current.account_id}:log-group:airflow-*",
            "arn:${data.aws_partition.current.partition}:logs:${var.region}:${data.aws_caller_identity.current.account_id}:log-group:/aws/mwaa-serverless*",
          ]
        }
      }
    },
    # The provisioning role's two service paths that exist in category 1: Athena result
    # encryption (the Tooling workgroup) and EMR Serverless.
    {
      Sid       = "AthenaKmsPermissions"
      Effect    = "Allow"
      Principal = { AWS = module.provisioning_role.role_arn }
      Action    = "kms:GenerateDataKey"
      Resource  = "*"
      Condition = {
        StringEquals = {
          "aws:CalledViaLast"   = "athena.amazonaws.com"
          "aws:ResourceAccount" = "$${aws:PrincipalAccount}"
        }
      }
    },
    {
      Sid       = "EmrServerlessKmsPermissions"
      Effect    = "Allow"
      Principal = { Service = "emr-serverless.amazonaws.com" }
      Action = [
        "kms:Decrypt",
        "kms:GenerateDataKey",
      ]
      Resource = "*"
      Condition = {
        ArnLike = {
          "aws:SourceArn" = "arn:${data.aws_partition.current.partition}:emr-serverless:${var.region}:${data.aws_caller_identity.current.account_id}:/applications/*"
        }
      }
    },
    {
      Sid       = "EmrServerlessKmsPermissionsForProvisioning"
      Effect    = "Allow"
      Principal = { AWS = module.provisioning_role.role_arn }
      Action = [
        "kms:Decrypt",
        "kms:GenerateDataKey",
      ]
      Resource = "*"
    },
  ]

  # The project-role statements are scoped by the domain id in the encryption context and the
  # principal tag, so they cannot exist before the domain does - the same gate domain_id
  # already rides for the blueprint configurations.
  # Both name every principal, as the doc's do, and aws:PrincipalOrgID holds them to this
  # organization. The organization analyzer counts neither the encryption context nor the
  # principal tag as a limit on who calls, so without it the key reads as public (TM-21).
  # (comprehension-with-filter rather than a ternary: [] and a tuple of objects do not unify)
  key_policy_smus_project_roles = [for st in [
    {
      Sid       = "GrantKMSPermissionsForAllProjectRoles"
      Effect    = "Allow"
      Principal = { AWS = "*" }
      Action = [
        "kms:GenerateDataKey",
        "kms:Decrypt",
      ]
      Resource = "*"
      Condition = {
        StringEquals = {
          "aws:PrincipalOrgID"                          = data.aws_organizations_organization.current.id
          "aws:PrincipalTag/AmazonDataZoneDomain"       = var.domain_id
          "kms:EncryptionContext:aws:datazone:domainId" = var.domain_id
          "kms:ViaService"                              = ["datazone.${var.region}.amazonaws.com"]
        }
      }
    },
    {
      Sid       = "AllowCreateGrantForProjectRoles"
      Effect    = "Allow"
      Principal = { AWS = "*" }
      Action    = "kms:CreateGrant"
      Resource  = "*"
      Condition = {
        StringEquals = {
          "aws:PrincipalOrgID"                          = data.aws_organizations_organization.current.id
          "kms:EncryptionContext:aws:datazone:domainId" = var.domain_id
        }
        StringLike = {
          "kms:GrantConstraintType" = "EncryptionContextSubset"
        }
        Null = {
          "kms:GrantOperations" = "false"
        }
        "ForAllValues:StringEquals" = {
          "kms:GrantOperations" = [
            "Encrypt",
            "Decrypt",
            "ReEncryptFrom",
            "ReEncryptTo",
            "GenerateDataKey",
            "GenerateDataKeyWithoutPlaintext",
            "DescribeKey",
            "RetireGrant",
            "CreateGrant",
          ]
        }
      }
    },
  ] : st if var.domain_id != null]

  # The page's RedshiftCreateGrantKmsPermissions, verbatim but for the principal (read 2026-11-18,
  # Stage 21 1.3), while var.redshift_serverless_enabled is on. The RedshiftServerless template
  # encrypts the namespace and its managed admin secret with the key passed as kmsKeyArn, and the
  # provisioning role's managed policy (v86) allows kms:CreateGrant through airflow, neptune-graph and
  # s3vectors alone.
  key_policy_redshift = [for st in [
    {
      Sid       = "RedshiftCreateGrantKmsPermissions"
      Effect    = "Allow"
      Principal = { AWS = module.provisioning_role.role_arn }
      Action    = "kms:CreateGrant"
      Resource  = "*"
      Condition = {
        StringEquals = {
          "aws:ResourceAccount" = "$${aws:PrincipalAccount}"
        }
        StringLike = {
          "kms:ViaService" = ["redshift-serverless.*.amazonaws.com"]
        }
      }
    },
  ] : st if var.redshift_serverless_enabled]

  # The Bedrock IDE's knowledge base on S3 Vectors: the provisioning role creates the vector bucket
  # under this key, and S3 Vectors refuses the index unless the key lets its indexing principal decrypt
  # (SUP-410, measured 2026-11-22, Stage 17 7.4a). The statement is the S3 Vectors encryption page's
  # (read 2026-11-22), with the bucket narrowed to the IDE's names, amazon-bedrock-ide-<project id>-
  # <environment id>; AWS's key-permissions page for the Tooling blueprint names none. It rides the
  # knowledge-base blueprint's switch (Lesson 14).
  key_policy_s3vectors_indexing = [for st in [
    {
      Sid       = "AllowS3VectorsIndexingOfTheBedrockIdesVectorBuckets"
      Effect    = "Allow"
      Principal = { Service = "indexing.s3vectors.amazonaws.com" }
      Action    = "kms:Decrypt"
      Resource  = "*"
      Condition = {
        ArnLike = {
          "aws:SourceArn" = "arn:${data.aws_partition.current.partition}:s3vectors:${var.region}:${data.aws_caller_identity.current.account_id}:bucket/amazon-bedrock-ide-*"
        }
        StringEquals = {
          "aws:SourceAccount" = data.aws_caller_identity.current.account_id
        }
        "ForAnyValue:StringEquals" = {
          "kms:EncryptionContextKeys" = ["aws:s3vectors:arn", "aws:s3vectors:resource-id"]
        }
      }
    },
  ] : st if contains(local.configured_blueprints, "AmazonBedrockKnowledgeBase")]

  # An application's vector buckets under this key (Stage 17 step 10.7), the same statement for the
  # buckets var.s3vectors_bucket_names names, each by its ARN and its indexes' ARNs. A Sid of its own,
  # so the IDE's statement above stays as it is in Sandbox's policy.
  key_policy_s3vectors_applications = [for st in [
    {
      Sid       = "AllowS3VectorsIndexingOfTheApplicationsVectorBuckets"
      Effect    = "Allow"
      Principal = { Service = "indexing.s3vectors.amazonaws.com" }
      Action    = "kms:Decrypt"
      Resource  = "*"
      Condition = {
        ArnLike = {
          "aws:SourceArn" = flatten([
            for b in var.s3vectors_bucket_names : [
              "arn:${data.aws_partition.current.partition}:s3vectors:${var.region}:${data.aws_caller_identity.current.account_id}:bucket/${b}",
              "arn:${data.aws_partition.current.partition}:s3vectors:${var.region}:${data.aws_caller_identity.current.account_id}:bucket/${b}/*",
            ]
          ])
        }
        StringEquals = {
          "aws:SourceAccount" = data.aws_caller_identity.current.account_id
        }
        "ForAnyValue:StringEquals" = {
          "kms:EncryptionContextKeys" = ["aws:s3vectors:arn", "aws:s3vectors:resource-id"]
        }
      }
    },
  ] : st if length(var.s3vectors_bucket_names) > 0]

  # The Bedrock IDE's guardrail: DataZone calls CreateGuardrail as the provisioning role with this key,
  # and Bedrock refuses it unless that role may kms:CreateGrant on the key, which the role's managed
  # policy allows through airflow, neptune-graph and s3vectors alone (SUP-417, measured 2026-11-22,
  # Stage 17 7.4). The statement is Bedrock's PermissionsForGuardrailsCreators (read 2026-11-22), with
  # the principal narrowed to the provisioning role and no condition, as on the page: the refused call
  # carried no request parameters to read a kms:ViaService from. It rides the guardrail blueprint's
  # switch (Lesson 14).
  key_policy_bedrock_guardrail = [for st in [
    {
      Sid       = "AllowGuardrailCreationByTheProvisioningRole"
      Effect    = "Allow"
      Principal = { AWS = module.provisioning_role.role_arn }
      Action = [
        "kms:Decrypt",
        "kms:GenerateDataKey",
        "kms:DescribeKey",
        "kms:CreateGrant",
      ]
      Resource = "*"
    },
  ] : st if contains(local.configured_blueprints, "AmazonBedrockGuardrail")]
}

module "project_key" {
  # checkov:skip=CKV_TF_1:pinned by git TAG by convention (conventions §6, Stage 3 step 1.1a) - a repository-internal tag only the repo owner can move
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/kms-key?ref=kms-key-v0.2.0"

  alias_name  = "awsds-${var.env}-project"
  description = "SMUS project resources in this account - blueprint-provisioned volumes and artifacts (Stage 6). NOT the data CMK."

  policy = jsonencode({
    Version = "2012-10-17"
    Id      = "awsds-project-key-smus"
    Statement = concat(
      local.key_policy_iam_delegation,
      local.key_policy_smus_domain,
      local.key_policy_smus_project_roles,
      local.key_policy_redshift,
      local.key_policy_s3vectors_indexing,
      local.key_policy_s3vectors_applications,
      local.key_policy_bedrock_guardrail,
    )
  })
}
