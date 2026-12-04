# Inputs, from the generated, untracked terraform.auto.tfvars (./scripts/gen-tfvars.py <account>
# data): region and env for Stage 2's standing reasons, and the lake map because profile names live
# in the PROFILES table of scripts/tfhygiene/backend.py and may be a literal in no .tf file
# (Lesson 14).

variable "region" {
  description = "AWS region for this slice. No region literal ever appears in a .tf file (docs/plan/architecture.md 4.1)."
  type        = string
  nullable    = false
}

variable "env" {
  description = "The <env> name token of docs/plan/conventions.md - what goes into a resource name. Never *the* sandbox: a Sandbox is one per business unit (D35)."
  type        = string
  nullable    = false

  validation {
    condition     = contains(["sandbox", "dev", "data", "staging", "prod", "org"], var.env)
    error_message = "env must be one of the six name tokens in docs/plan/conventions.md."
  }
}

variable "environment_tag" {
  description = "The Environment tag value - the third vocabulary."
  type        = string
  nullable    = false

  validation {
    condition     = contains(["sandbox", "development", "data", "staging", "production", "org"], var.environment_tag)
    error_message = "environment_tag must be one of the six tag values in docs/plan/conventions.md."
  }
}

variable "lake" {
  description = "The account that owns the lake (DATA_LAKE in scripts/tfhygiene/backend.py) - keyed by account folder, carrying the profile and the env token its state bucket name is built from. Consumed twice: an aliased provider that resolves the catalog id live, and a terraform_remote_state read of data-governance/data/ for the shared database names. A map rather than a scalar so it renders through the same emission every other cross-account read in this tree uses."
  type        = map(object({ profile = string, env = string }))
  nullable    = false
}

# ------------------------------- the data transfer role's key statement (Stage 21 step 4.5)
variable "data_transfer_key_statement_enabled" {
  description = "Stage 21 decision 3 (b), for one sitting: true adds GenerateDataKeyDecryptDataTransferRole to the account data key's policy, admitting sandbox/warehouse/'s data transfer role through S3 (main.tf). Applied after that slice's data_transfer_role_enabled creates the role, and false again before the role is removed. false between sittings."
  type        = bool
  default     = false
  nullable    = false
}

variable "project" {
  description = "Project tag. Fixed by docs/plan/conventions.md and by 1c's tag policy."
  type        = string
  default     = "AWS-DataScience"
}

variable "owner" {
  description = "Owner tag - an sso-group-* group, never a person (docs/plan/conventions.md)."
  type        = string
  default     = "sso-group-infrastructure"
}

variable "cost_center" {
  description = "CostCenter tag - the stage that created the resource."
  type        = string
  default     = "stage-05"
}
