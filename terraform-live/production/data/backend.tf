# The backend - partial configuration (Stage 2 step 2.5), live from the first init: the
# account's state bucket exists since its bootstrap/ slice.
#
#   ./scripts/gen-backend-hcl.py production data   (writes the untracked backend.hcl)
#   ./scripts/gen-tfvars.py production data        (region, env, the lake map, the account folder)
#   terraform init -backend-config=backend.hcl
#
# The state is encrypted under the bucket's default, the AWS managed key aws/s3 (Stage 12
# decision due 6).

terraform {
  backend "s3" {}
}
