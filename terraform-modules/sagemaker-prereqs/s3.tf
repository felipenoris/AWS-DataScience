# The projects bucket - the wizard's "Amazon S3 bucket for projects", which the API-enabled
# configuration never had.
#
# The third rung of the same ladder: every field the console's Enable-Tooling wizard fills and
# PutEnvironmentBlueprintConfiguration does not require is validated at environment deployment -
# and at teardown - not at Put. After the policy grants and the manage-access role, the next
# project died with "Invalid S3 path provided null", and the stuck first project could not be
# deleted for the same reason. This bucket, wired into Tooling's regional parameters
# (blueprints.tf), is what "null" was.
#
# What lands here: project artifacts and the portal's per-project shared storage, under the path
# the service owns - <bucket>/<domain-id>/<project-id>/<scope>/ (docs/SMUS.md §S3). The project
# role reaches that path through its principal tags, never by the bucket's name:
# SageMakerStudioProjectUserRolePolicy's DomainS3BucketPermissions allows object reads and writes on
# ${aws:PrincipalTag/DomainBucketName}/${aws:PrincipalTag/AmazonDataZoneDomain}/${aws:PrincipalTag/AmazonDataZoneProject}/*
# (v77, read 2026-12-04). So the bucket name is free and follows the house convention rather than
# the wizard's amazon-sagemaker-* one.
#
# aws-samples' SMUS-IaC bucket is versioning + BPA + SSE-KMS + TLS-only-policy + Retain;
# terraform-modules/s3-bucket is that set with prevent_destroy instead of Retain, so the sample
# is evidence the shape suffices, not a second design. No expiration rule on current objects
# (the module default): since D19's revision this bucket is the derived zone, and its expiry is
# open question 25.
#
# The key is the project CMK, and this is its first consumer: the bucket's SSE and Tooling's
# KmsKeyArn parameter hand the blueprint-provisioned surface - artifacts here, volumes there -
# to the key that was cut for it at pass 1.
module "projects_bucket" {
  # checkov:skip=CKV_TF_1:pinned by git TAG by convention (conventions §6, Stage 3 step 1.1a) - a repository-internal tag only the repo owner can move
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/s3-bucket?ref=s3-bucket-v0.3.0"

  bucket_name = "awsds-${var.env}-smus-projects"
  kms_key_arn = module.project_key.key_arn
}
