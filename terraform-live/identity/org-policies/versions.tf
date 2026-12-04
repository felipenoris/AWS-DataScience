# Version pin - Stage 2 step 1. The same constraint every slice carries.
#
# Terraform has no repository-wide pin: it belongs to each root module, so the four lines are
# repeated per slice (Lesson 14). scripts/check-provider-locks.py compares required_version and
# the hashicorp/aws constraint against sandbox/foundation's, in every slice; the byte-for-byte
# comparison in check-bootstrap-parity.py is the five bootstrap copies only, and this is not one.
#
# Two of this stage's verifications depend on the pin:
#
#   (ii)  `DECLARATIVE_POLICY_EC2` must be a value this provider's `type` validator accepts.
#         Measured in the 6.60.0 binary, in the same enum as the two known-good types. `type`
#         is ForceNew, so a provider that did not know the value would plan a destroy and a
#         create on a document attached to the root.
#   (iv)  `aws_organizations_organizational_unit_descendant_organizational_units` must exist.
#         data.tf consumes it to turn an authored OU name into an id at any depth.
#
# The constraint admits a range; the exact build is pinned in the committed
# .terraform.lock.hcl, which carries darwin_arm64, linux_amd64 and linux_arm64 (step 6.3). The
# offline gates (.github/workflows/offline-gates.yml) init every folder on linux_amd64 and fail
# on a lock that lacks that platform's checksum.

terraform {
  required_version = "~> 1.15"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.60"
    }
  }
}
