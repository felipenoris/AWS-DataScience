# Inputs. Everything that differs between one member account and the next, and nothing else:
# the design lives here so that one member account cannot drift from the next (Lesson 14), and each
# caller says which account, never what.

variable "env" {
  description = "The <env> name token (docs/plan/conventions.md) - what every name below is built from. Never *the* sandbox: a Sandbox is one per business unit (D35)."
  type        = string
  nullable    = false
}

variable "region" {
  description = "AWS region. No region literal ever appears in a .tf file (docs/plan/architecture.md 4.1)."
  type        = string
  nullable    = false
}

# ------------------------------------------------------------------- the network parameters
#
# What the blueprint configuration is pointed at (Stage 6 step 1.4). Read from this account's
# own foundation/ state by the caller, never pasted: an id in a .tf file is a copy of another
# slice's state that nothing keeps in step.

variable "vpc_id" {
  description = "The account's VPC - the aws:SourceVpc anchor every project app runs inside under VpcOnly."
  type        = string
  nullable    = false
}

variable "private_subnet_ids" {
  description = "The private subnets, keyed by AZ zone ID (never a name, never a list position - Stage 3 step 1.5). Project apps attach ENIs here; the map is flattened for the blueprint's Subnets parameter and its keys become the AZs parameter."
  type        = map(string)
  nullable    = false

  validation {
    condition     = length(var.private_subnet_ids) > 0
    error_message = "at least one private subnet is required - VpcOnly has nowhere to attach otherwise."
  }
}

# ----------------------------------------------------------------------- the lake's surface
#
# The D13 exclusion is built from these. They arrive from the lake account's state, through
# the caller's cross-account read, so a bucket renamed on the producer side is a plan diff
# here rather than a deny that quietly stops matching anything.

variable "lake_registered_bucket_arns" {
  description = "The bucket ARNs Lake Formation has registered (raw and curated today). The boundary denies s3:* on these and on everything under them - D13's whole content: a project role that could read the objects directly would make Lake Formation decorative."
  type        = list(string)
  nullable    = false
}

variable "lake_dropbox_write_arn" {
  description = "The one sanctioned direct write into the lake (D18, docs/GOVERNANCE.md §Drop-box): the dated-prefix object ARN pattern the drop-box bucket policy admits. Mirrors the persona's WriteIngestionDropBox statement - the identity half of a two-sided rule (INT-10)."
  type        = string
  nullable    = false
}

variable "lake_data_key_arn" {
  description = "The lake account's data CMK. The boundary lets a project role use it only through S3 (kms:ViaService), mirroring UseLakeDataKeyViaS3 and the key policy's own condition - each side scoping the other."
  type        = string
  nullable    = false
}

# ------------------------------------------------- the fence around a project role (TM-30)
#
# AWS's managed policies on a project role allow sts:AssumeRole on every role, kms through S3 on
# every key and S3 through Access Grants on every bucket of the role's account, and AWS moves those
# policies. In an account that holds more than its projects, the boundary names what a project role
# never touches there, so the denies bind whatever version the role carries (Stage 19 decision 21).
# Each is off by default: an account whose only tenants are its projects needs none.

variable "fenced_bucket_names" {
  description = "This account's buckets no project role touches, by name: s3:* is denied on each and on its objects. A new bucket of the account joins the list in the commit that creates it (./aws/deploytargets.py DT-14 reads the account's buckets against it)."
  type        = list(string)
  default     = []
  nullable    = false

  validation {
    condition     = !contains(var.fenced_bucket_names, "awsds-${var.env}-smus-projects")
    error_message = "The projects bucket is the project roles' own: fencing it stops every project."
  }
}

variable "fence_customer_keys" {
  description = "Deny every KMS action on this account's customer managed keys but the project key, told apart by alias. AWS managed keys (alias/aws/*) stay usable, and a key of another account is outside the statement."
  type        = bool
  default     = false
  nullable    = false
}

variable "fenced_secret_names" {
  description = "Name patterns of this account's secrets no project role reads or writes: secretsmanager:* is denied on each. A project's own connection secrets carry other names."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "fence_role_assumption" {
  description = "Deny sts:AssumeRole to the project roles on every role but var.assumable_role_arns. A trust policy is otherwise the one layer between a project role and another role."
  type        = bool
  default     = false
  nullable    = false
}

variable "assumable_role_arns" {
  description = "The roles a project role may still assume while var.fence_role_assumption is on: a connection's access role, added by the decision that creates it."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "fenced_repository_names" {
  description = "This account's ECR repositories no project role reads: ecr:* is denied on each."
  type        = list(string)
  default     = []
  nullable    = false
}

variable "fenced_services" {
  description = "IAM service prefixes denied whole to the project roles, for services the account's projects have no use for (bedrock-agentcore, for example)."
  type        = list(string)
  default     = []
  nullable    = false

  validation {
    condition     = alltrue([for s in var.fenced_services : can(regex("^[a-z0-9-]+$", s))])
    error_message = "Each entry is an IAM service prefix: lowercase letters, digits and hyphens, with no colon and no action."
  }
}

# The boundary's one opening for Bedrock (Stage 17 decision 22 (a), TM-36): where it is set, the ceiling
# leaves bedrock:* out and boundary.tf admits three sets of calls in its place. A model call on the named
# inference profile and the model behind it, under a published guardrail of the account. ApplyGuardrail on
# the account's guardrails. The calls an application's task makes to keep its own guardrail (decision
# 24 (b)), with a deny of the three writes on the account's guardrail (decision 27 (a)). Where
# knowledge_base is set (Stage 17 step 10.7), an application's knowledge base calls, and the embeddings
# model's invoke for the knowledge base's service roles alone, each named by ARN: the roles carry this
# boundary, so an ARN read from the role resource would be a dependency cycle. Every other Bedrock
# action, the account-level enforcement's calls and one AWS adds later included, is outside the ceiling.
# null keeps the document as it was.
variable "bedrock_exception" {
  description = "Stage 17 decision 22 (a): the inference profile and the foundation models behind it that a project role may invoke under a published guardrail of the account, and the account's own guardrail, which no project role writes. knowledge_base (step 10.7) adds a knowledge base's calls and the embeddings models its service roles invoke. null, the default, keeps bedrock:* inside the ceiling."
  type = object({
    inference_profile_arn = string
    foundation_model_arns = list(string)
    account_guardrail_arn = string
    knowledge_base = optional(object({
      service_role_arns     = list(string)
      embeddings_model_arns = list(string)
    }))
  })
  default = null

  validation {
    condition     = var.bedrock_exception == null || !contains(var.fenced_services, "bedrock")
    error_message = "bedrock is in fenced_services: DenyServicesNoProjectUsesHere would refuse every call the exception admits, since an explicit deny wins over the allows."
  }

  validation {
    condition     = var.bedrock_exception == null || try(length(var.bedrock_exception.foundation_model_arns) > 0, false)
    error_message = "The exception names at least one foundation model: a call through an inference profile is authorized on the profile and on the model it routes to (SUP-300)."
  }

  validation {
    condition = (
      try(var.bedrock_exception.knowledge_base, null) == null
      || try(length(var.bedrock_exception.knowledge_base.service_role_arns) > 0 && length(var.bedrock_exception.knowledge_base.embeddings_model_arns) > 0, false)
    )
    error_message = "knowledge_base names at least one service role and one embeddings model: an empty list writes an invoke statement that admits nobody, and the ingestion fails on the boundary."
  }
}

# An application's S3 Vectors buckets under the project key (Stage 17 step 10.7), by bucket name: the key
# policy lets S3 Vectors' indexing principal decrypt for them, without which the index is refused
# (SUP-410). The buckets are the caller's own resources, created in its slice after this key.
variable "s3vectors_bucket_names" {
  description = "The S3 Vectors buckets of this account that are encrypted under the project key and whose indexes S3 Vectors builds asynchronously, by name. Empty, the default, adds no statement."
  type        = list(string)
  default     = []
  nullable    = false

  validation {
    condition     = alltrue([for b in var.s3vectors_bucket_names : can(regex("^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", b))])
    error_message = "Each entry is a vector bucket name: 3 to 63 lowercase letters, digits and hyphens, never an ARN or a pattern."
  }
}

# ------------------------------------------------------------------------ the cost ceiling
variable "allowed_instance_types" {
  description = "Pass-through to terraform-modules/sagemaker-denies, which owns the list (Lesson 33 - structure and values are both one copy). null, the default, means \"whatever the shared module says\" - which is what every caller should want: identity/sso/ composes the same fragment for the persona sets, and a second list here is the divergence the shared module exists to prevent."
  type        = list(string)
  default     = null
}

variable "log_retention_days" {
  description = "Retention on /awsds/<env>/studio (Stage 6 step 9.1). 30 matches Stage 3's flow-log decision - the value is not the interesting part, agreeing with the other subsystem is."
  type        = number
  default     = 30
}

# ------------------------------------------------------------- the second apply (pass 2b)
#
# The account association has no public API (Stage 6 step 1.3), so the blueprint configuration
# cannot be created in the same apply as the roles it names: a domain has to exist and this
# account has to have accepted an invitation to it. Both halves ride on one flag, emitted from
# backend.SMUS_ASSOCIATED - a table whose rows are measurements, not intentions.

variable "blueprints_enabled" {
  description = "false until this account's SMUS association exists (it auto-accepts - no invitation; backend.SMUS_ASSOCIATED). true creates the blueprint configurations and their grants - the pass 2b apply."
  type        = bool
  default     = false
}

variable "domain_id" {
  description = "The DataZone V2 domain id, read from data-governance/governance/'s state. null while blueprints_enabled is false."
  type        = string
  default     = null
}

variable "domain_account_id" {
  description = "The domain account id - the value aws:SourceAccount must carry on both service-role trusts (roles.tf, v0.3.3): the service assumes them on behalf of the domain, so the guard names the domain's account, never this one. Known before the domain exists (it is the Data Governance account), so not gated."
  type        = string
  nullable    = false
}

variable "domain_execution_role_arn" {
  description = "The domain execution role (data-governance/governance/'s output) - a principal in the project CMK's key policy (kms.tf, the SMUS statements). null while blueprints_enabled is false drops it from the policy; the datazone service principal stays either way."
  type        = string
  default     = null
}

variable "root_domain_unit_id" {
  description = "The domain's root domain unit - the scope of grants.tf's project principal. Read from data-governance/governance/'s state; null while blueprints_enabled is false."
  type        = string
  default     = null
}

# Decision 5's category 1, by API name. Three names that do not exist in the API -
# `EMRServerless`, `EMRonEC2`, and `AmazonBedrockGenerativeAI`, a console grouping the API
# expands into seven - were measured against the live domain 2026-08-21 after step 1.4's plan
# failed on them (Lesson 38).
#
# The same list lives in three places (Lesson 14, and locals.tf says so too): here, in
# data-governance/governance/locals.tf, and in ./aws/studio.py's US-3 constant. A category change
# moves all three in one commit.
variable "blueprint_names" {
  description = "Decision 5's category 1, by API name (docs/SMUS.md is the reference table; ./aws/studio.py US-3 holds the same list). A category-2 blueprint joins both in the same commit that enables it (Lesson 14)."
  type        = list(string)
  default = [
    # The base environment, first: it provisions the project's SageMaker AI domain, roles and
    # security groups, and nothing else works without it. The governance slice's profiles read each
    # environment's `deployment_order` from their own copy of this list (its locals.tf).
    "Tooling",
    # ToolingLite is absent - category 3 since 2026-08-21 (the user's decision). Step 1.5's apply
    # measured what no page documents: it is a base variant, not a capability - the service
    # refuses it ON_DEMAND in a project profile ("ToolingLite environment blueprint configuration
    # must have deployment mode ON_CREATE") - and a second base beside Tooling would
    # double-provision every new project with a shape nobody measured. Category 3 means disabled:
    # re-enabling starts by amending the decision.
    # Storage and catalog.
    "DataLake",
    "S3Bucket",
    "S3TableCatalog",
    # LakehouseAdmin is absent - category 2 since 2026-08-21. It is a provisioning template whose
    # own description is an account-wide automatic ingest-and-catalog, and not Lake Formation's
    # data lake administrator (different objects, similar names). A comment saying "measure it at
    # 2.4 first" is an intention, not a control (Lesson 5), so the measurement is the enabling
    # trigger instead. It joins this list when step 2.4 has read what the environment provisions
    # and what the D13 boundary actually stops - or when a blueprint here proves to depend on it.
    # Compute.
    "EmrServerless",
    # The generative-AI surface: `AmazonBedrockGenerativeAI` is a console grouping with no API
    # identifier (measured 2026-08-21 - `list-environment-blueprints` returns seven
    # `AmazonBedrock*` blueprints and no aggregate). AmazonBedrockKnowledgeBase, the seventh, is
    # last in the list.
    "AmazonBedrockChatAgent",
    "AmazonBedrockEvaluation",
    "AmazonBedrockFlow",
    "AmazonBedrockFunction",
    # kms.tf's guardrail-creation statement comes with it, measured at Stage 17 7.4 (SUP-417).
    "AmazonBedrockGuardrail",
    "AmazonBedrockPrompt",
    # Experiment tracking, out of category 2 at Stage 17 pass 1 (decision 2, taken 2026-10-12): a
    # serverless MLflow App per project, which reaches a space through vpc-egress's `mlflow` group.
    # MLExperiments, the tracking server the same capability arrives as, stays category 2: it bills
    # per hour while it exists. No kms.tf statement comes with it, since AWS's key-permissions page
    # for the Tooling blueprint names none for MLflow (read 2026-10-12).
    "MLflowApp",
    # The knowledge base, out of category 2 at Stage 17 step 7.0a (decision 1, taken 2026-10-12):
    # the portal opens its Generative AI menu only when the profile carries all seven Bedrock
    # blueprints (read from the portal's code 2026-10-19). Its vector store is the one Bedrock
    # shape that can bill while it exists, chosen per knowledge base (Stage 17 decision 12). AWS's
    # key-permissions page names no statement for a knowledge base (read 2026-10-19 and 2026-11-22);
    # kms.tf's S3 Vectors indexing statement comes with it, measured at Stage 17 7.4a (SUP-410).
    "AmazonBedrockKnowledgeBase",
    # The SageMakerAIDomain blueprint, released 2026-10-20 and out of `undefined` at 6d decision due
    # 15 (taken 2026-10-30 by the user as (b): the pilot on `experimentation`; RStudio given up the
    # same day, on the Posit licence's price). A standalone SageMaker AI domain per project beside
    # Tooling's, whose spaces' images, idle settings, hidden instance types and volume ceiling are
    # the profile's parameters (governance/locals.tf). No kms.tf statement comes with it: the
    # domain uses the Tooling key, whose statements AWS's key-permissions page already names (read
    # 2026-10-30).
    "SageMakerAIDomain",
  ]
}

# The RedshiftServerless blueprint, category 3 in docs/SMUS.md, configured for one Sandbox sitting by
# Stage 21 decision 1 (b) (taken 2026-11-17): a consumer project's own workgroup, the target AWS's pages
# deliver a subscribed Redshift asset to. It stays out of var.blueprint_names, which the other callers
# pass whole, and out of US-3's allow-list, which reads red while this is on. The profile in
# data-governance/governance/ locks the workgroup's capacity.
variable "redshift_serverless_enabled" {
  description = "Stage 21 decision 1 (b): true configures RedshiftServerless beside var.blueprint_names, with its grant, the project CMK's RedshiftCreateGrantKmsPermissions statement (kms.tf) and AWS's Redshift manage-access policy (roles.tf). false between sittings."
  type        = bool
  default     = false
  nullable    = false
}
