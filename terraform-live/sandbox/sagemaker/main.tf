# The blueprint PREREQUISITES for this account (Stage 6 step 2.1), layer [P].
#
# This slice is thin, the same argument sandbox/data/ makes: everything in it is the same design in
# every account that calls the module (staging/studio/ and production/studio/ too) - and in every
# business unit's Sandbox once D35's N passes 1 - so the design lives in
# terraform-modules/sagemaker-prereqs/ and what changes per account is which account. A setting
# that lives here instead of in the module will differ between accounts by accident (Lesson 14).
#
# A project environment is not here and will never be. DataZone owns those, and a Terraform resource
# for one would fight the blueprint (conventions §6). The running apps a project leaves behind are
# the [E] half and are deleted by scripts/down-studio-apps.py through SageMaker, never through
# DataZone, which owns no compute (Stage 6 step 8.3).
#
# The apply happens in two sittings, separated by a console act this repository cannot perform:
#
#   1. terraform apply                       roles, boundary, key (blueprints_enabled = false)
#   2. (console) request the SMUS account association for this account from the domain account's
#      console - it auto-accepts (measured 2026-08-21: org-scoped RAM share, no invitation) - then
#      add its row to SMUS_ASSOCIATED in scripts/tfhygiene/backend.py and regenerate the tfvars
#   3. terraform apply                       the blueprint configurations, one grant each
#
# Step 2 answers verification (iv) - is there any API path at all? - and is where Lesson 16 applies
# hardest: record every field the console asks for.

locals {
  # The lake's Lake Formation-registered locations - raw and curated (Stage 5a pass 1). The drop-box
  # is not among them: files land there by IAM and are catalogued afterwards, which is what makes
  # D18's write possible. `artifacts` and `logs` are not registered either and are not the
  # boundary's business.
  lake_registered_bucket_arns = [
    data.terraform_remote_state.lake.outputs.bucket_arns["raw"],
    data.terraform_remote_state.lake.outputs.bucket_arns["curated"],
  ]

  # The one sanctioned direct write - the same expression identity/sso/locals.tf builds for the
  # persona (INT-10's identity half, mirrored: the persona set governs humans, the boundary governs
  # the roles the blueprint writes).
  lake_dropbox_write_arn = format(
    "%s/%s/*",
    data.terraform_remote_state.lake.outputs.bucket_arns["dropbox"],
    data.terraform_remote_state.lake.outputs.dropbox_prefix,
  )
}

module "sagemaker_prereqs" {
  # checkov:skip=CKV_TF_1:pinned by git TAG by convention (conventions §6, Stage 3 step 1.1a) - a repository-internal tag only the repo owner can move
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/sagemaker-prereqs?ref=sagemaker-prereqs-v0.18.0"

  env    = var.env
  region = var.region

  vpc_id             = data.terraform_remote_state.foundation.outputs.vpc_id
  private_subnet_ids = data.terraform_remote_state.foundation.outputs.private_subnet_ids

  lake_registered_bucket_arns = local.lake_registered_bucket_arns
  lake_dropbox_write_arn      = local.lake_dropbox_write_arn
  lake_data_key_arn           = data.terraform_remote_state.lake.outputs.data_key_arn

  allowed_instance_types = var.allowed_instance_types

  # app-genai's vector bucket in its `dev` project, under the project key, which sandbox/bedrock/'s
  # knowledge-base.tf creates after this slice (Stage 17 step 10.7): the key's policy lets S3 Vectors
  # index it (SUP-410). The name is that file's; a rename there is a rename here.
  s3vectors_bucket_names = ["datascience-${var.env}-app-genai-vectors"]

  blueprints_enabled          = var.blueprints_enabled
  redshift_serverless_enabled = var.redshift_serverless_enabled
  # The domain account is read rather than pasted (v0.3.3): the lake and the domain share the Data
  # Governance account, the lake state is read unconditionally (unlike governance/, which is gated),
  # and its data-key ARN carries the account id in field 4 - so the trust correction needs no new
  # provider, no new gate and no literal.
  domain_account_id = element(split(":", data.terraform_remote_state.lake.outputs.data_key_arn), 4)
  domain_execution_role_arn = (
    var.blueprints_enabled
    ? data.terraform_remote_state.governance[0].outputs.domain_execution_role_arn
    : null
  )
  domain_id = (
    var.blueprints_enabled
    ? data.terraform_remote_state.governance[0].outputs.domain_id
    : null
  )
  root_domain_unit_id = (
    var.blueprints_enabled
    ? data.terraform_remote_state.governance[0].outputs.root_domain_unit_id
    : null
  )
}
