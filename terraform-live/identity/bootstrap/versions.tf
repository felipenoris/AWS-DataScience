# Version pin - Stage 2 step 1. The same constraint every slice carries.
#
# Terraform has no repository-wide pin: the constraint belongs to each root module, so these lines
# are repeated per slice (Lesson 14). scripts/check-provider-locks.py compares required_version and
# the hashicorp/aws constraint against sandbox/foundation's; a second provider is allowed and is
# not compared, which is why the copies are not byte-compared.
#
# The constraint admits a range; the exact build is pinned in the committed .terraform.lock.hcl,
# which carries darwin_arm64, linux_amd64 and linux_arm64 (step 6.3) so an init on a Linux runner
# does not fail with a checksum error that reads like an attack.
#
# No backend block here, in any slice. It lives in backend.tf as partial configuration (steps 2.5
# and 3.5); in bootstrap/ it is declared only after the first apply, because this slice creates the
# bucket that holds its own state: phase 1 runs local and phase 2 migrates (2.2).

terraform {
  required_version = "~> 1.15"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.60"
    }
  }
}
