# identity/sso/moved.tf - Stage 6b step 4.6.
#
# `local.assignments` is keyed `<persona>@<account folder>`, and that key is the resource address
# of an aws_ssoadmin_account_assignment. Stage 6b renamed the account folder `development` to
# `staging`, and Terraform reads a moved key as a different resource: it would destroy each
# assignment and create it again, revoking access for everyone in the group while the create half
# runs. With these blocks the rename is a bookkeeping change in state and nothing in IAM Identity
# Center.
#
# This file goes when nothing in this repository refers to the old folder name any more: a moved
# block whose `from` address can no longer exist anywhere is dead weight.

# `aws_ssoadmin_account_assignment.infrastructure` for_eaches over `local.accounts`, whose
# `development` key was renamed too. Without this block the plan read `1 to add, 0 to change, 1
# to destroy`: InfrastructureAccess revoked on the account and re-granted, the assignment the
# operator running the apply is signed in through.
moved {
  from = aws_ssoadmin_account_assignment.infrastructure["development"]
  to   = aws_ssoadmin_account_assignment.infrastructure["staging"]
}

moved {
  from = aws_ssoadmin_account_assignment.persona["data-scientist@development"]
  to   = aws_ssoadmin_account_assignment.persona["data-scientist-staging@staging"]
}

moved {
  from = aws_ssoadmin_account_assignment.persona["deployment-manager@development"]
  to   = aws_ssoadmin_account_assignment.persona["deployment-manager@staging"]
}
