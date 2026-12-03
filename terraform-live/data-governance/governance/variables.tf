# Inputs. All of them arrive from the generated, untracked terraform.auto.tfvars
# (./scripts/gen-tfvars.py data-governance governance).

variable "region" {
  description = "AWS region for this slice. No region literal ever appears in a .tf file (docs/plan/architecture.md 4.1). The domain and IAM Identity Center must share it (Stage 6 step 1.1) and neither can move afterwards."
  type        = string
  nullable    = false
}

variable "env" {
  description = "The <env> name token of docs/plan/conventions.md - what goes into a resource name."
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

variable "members" {
  description = "The accounts a project profile may provision into (SMUS_MEMBERS and SMUS_DEPLOYMENT_MEMBERS in scripts/tfhygiene/backend.py - D26/D35's decision, and Stage 18's for the second). Keyed by account folder, carrying the profile an aliased provider resolves the account id from. Production is absent by design (D28), and Staging outside Stage 18's window."
  type        = map(object({ profile = string, env = string }))
  nullable    = false
}

variable "identity_profile" {
  description = "The CLI profile for the Identity account, used by one read-only aliased provider: resolving the sso-group-* names in local.project_profiles to the group ids the CREATE_PROJECT_FROM_PROJECT_PROFILE grants take. IdC is delegated to Identity (Stage 2 step 5), so the directory cannot be read from Data Governance; the value arrives from the generated tfvars (profiles in scripts/tfhygiene/backend.py), never as a literal here."
  type        = string
  nullable    = false
}

variable "profiles_enabled" {
  description = "false until every member account's association has been accepted (SMUS_ASSOCIATED in backend.py). true is the pass 2c apply: the two project profiles, whose environment configurations name blueprints that must already be configured in the target account."
  type        = bool
  default     = false
}

variable "lake_publishing_enabled" {
  description = "Stage 6f step 11's switch, from backend.LAKE_PUBLISHERS: true adds the `lake-publishing` profile, which provisions Tooling into this account (6f decision 1, shape (b)), and its create grant to the Governance Manager's group. Needs the data-governance/publishing/ slice, deleted at step 11.12, restored and applied first."
  type        = bool
  default     = false
}

variable "redshift_serverless_enabled" {
  description = "Stage 21 decision 1 (b), for one sitting: true appends an ON_DEMAND RedshiftServerless configuration to the `experimentation` profile, its base and maximum capacity locked at 4 RPU (locals.tf). Applied after sandbox/sagemaker/'s own switch has configured the blueprint in Sandbox, and turned off before it. false between sittings."
  type        = bool
  default     = false
  nullable    = false
}

variable "domain_name" {
  description = "The SMUS domain name. One domain for the whole design (D26) - the plural is the thing INT-12's forbidden fallback would create."
  type        = string
  default     = "awsds-studio"
}

variable "idle_timeout_minutes" {
  description = "Stage 6 step 8.1 - the idle timeout a new space starts with, which a member changes per space within min_idle_timeout_minutes and max_idle_timeout_minutes. An open JupyterLab bills at ~USD 0.050/h whether anyone is typing in it (docs/PRICING.md 8), so the default is the platform's floor."
  type        = number
  default     = 60
}

# The SageMaker API takes IdleSettings' three timeouts from 60 to 525600 minutes, and the
# SageMakerAIDomain template declares the same MinValue and MaxValue. CreateProjectProfile and
# UpdateProjectProfile validate no parameter against the template (Lesson 39), so the range is
# checked here, before a value reaches a project's stack.
variable "min_idle_timeout_minutes" {
  description = "The shortest idle timeout a member may give a space: 60, the SageMaker API's floor and both blueprints' default. Locked in the profile, so every project offers the same range."
  type        = number
  default     = 60

  validation {
    condition     = var.min_idle_timeout_minutes >= 60 && var.min_idle_timeout_minutes <= 525600
    error_message = "min_idle_timeout_minutes must be within the SageMaker API's 60 to 525600 minutes."
  }
}

variable "max_idle_timeout_minutes" {
  description = "The longest idle timeout a member may give a space: 525600 minutes (365 days), the SageMaker API's ceiling and both blueprints' default, so a member picks any interval the platform accepts (the user's decision of 2026-11-22). Locked in the profile, so no project narrows it. A space idle that long bills its instance until make down ENV=sandbox's app sweep deletes it (D11)."
  type        = number
  default     = 525600

  validation {
    condition     = var.max_idle_timeout_minutes >= 60 && var.max_idle_timeout_minutes <= 525600
    error_message = "max_idle_timeout_minutes must be within the SageMaker API's 60 to 525600 minutes."
  }
}

variable "max_ebs_volume_size_gb" {
  description = "The per-space EBS ceiling (Stage 6 step 1.5). A stopped app still bills its volume, monthly, which is why this is locked rather than defaulted."
  type        = number
  default     = 100
}

variable "sandbox_dev_env_version" {
  description = "The house image version the SageMakerAIDomain blueprint pins in Sandbox's profile (6d decision due 15): terraform-live/sandbox/dev-env/'s awsds-sandbox-dev-env, whose versions the release pipeline registers (dev-env.md §B). Moved at a release, with an Update project per project."
  type        = number
  default     = 12
}

variable "form_type_owners" {
  description = "The projects that may create metadata form types in the root domain unit (Stage 19 decision 4), keyed by the service's project id, each with the designation the grant admits. The projects are the portal's, not this slice's, so they are named here rather than looked up."
  type        = map(string)
  nullable    = false
  default = {
    # eighth-experimentation, D41's dev project and Stage 19's producer, read 2026-11-09: one owner.
    avhvbqn37ty7m8 = "OWNER"
  }

  validation {
    condition     = alltrue([for designation in values(var.form_type_owners) : contains(["OWNER", "CONTRIBUTOR"], designation)])
    error_message = "A designation is OWNER or CONTRIBUTOR."
  }
}

# Stage 19 step 4.5 - the projects the CI/CD CLI imports a bundle's catalog into, each a deployment
# project (grants.tf). Written by hand once a project exists, as form_type_owners is.
variable "catalog_import_projects" {
  description = "The deployment projects whose owners hold the three grants the CI/CD CLI's catalog import checks on the root domain unit, by project id, with the designation that holds them."
  type        = map(string)

  # deploy-staging and deploy-production, created 2026-11-11 (Stage 19 step 4.6). OWNER is the
  # designation the CLI names when it adds a missing grant itself, and the one the deploy role holds.
  default = {
    "5ido8bej1zoeq8" = "OWNER"
    "d7qcazihvr3s7k" = "OWNER"
  }

  validation {
    condition     = alltrue([for id in keys(var.catalog_import_projects) : can(regex("^[a-z0-9]{14}$", id))])
    error_message = "A key is a DataZone project id, 14 lowercase alphanumerics, as `datazone list-projects` prints it."
  }

  validation {
    condition     = alltrue([for designation in values(var.catalog_import_projects) : contains(["OWNER", "CONTRIBUTOR"], designation)])
    error_message = "A designation is OWNER or CONTRIBUTOR."
  }
}

variable "enable_trusted_identity_propagation" {
  description = "Stage 6 decision 2, and the recommendation is follow the grain stage 5a chose. Stage 5a decision 6 put the entitlement grain at the assumable role/project (docs/GOVERNANCE.md §'The grain'), and TIP's documented cost is that remote access stops working - so false is the setting that matches the grain already decided. Flipping it to true is a decision that re-opens Stage 5a decision 6, not a tuning knob."
  type        = bool
  default     = false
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
  default     = "stage-06"
}
