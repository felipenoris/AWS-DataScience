# Stage 6 step 9.1 - the log group, created here rather than by the service.
#
# A service that creates its own log group creates it with no retention - "Never expire" - and
# nobody is told (Lesson 17 in its cheapest form: the bill grows monotonically and the finding
# is a line item years later). Declaring it here fixes its name and its retention, at the same
# 30 days Stage 3 chose for the flow logs. Two different subsystems agreeing on a retention is
# worth more than each being individually optimal.
#
# A declared group is not a used one. Read 2026-09-12 (EXC-10): the apps log to AWS's default
# `/aws/sagemaker/studio`, which never expires, and this group receives nothing. The repair taken
# is an account-level retention policy on the name prefixes (6d decision 12), which waits on the
# AWS provider.
#
# Encryption is the account default, the same call Stage 3 made for the flow logs: a CMK on a
# log group costs a key-month and buys separation from nobody, since the only readers are
# principals this account already trusts.

resource "aws_cloudwatch_log_group" "studio" {
  # checkov:skip=CKV_AWS_158:default (AWS-managed) encryption, the same call Stage 3 made for the flow logs - a CMK here costs a key-month and separates this account's logs from nobody
  # checkov:skip=CKV_AWS_338:retention is 30 days, matching Stage 3 decision 3 and the flow logs beside it - two subsystems agreeing beats each being individually optimal
  name              = "/awsds/${var.env}/studio"
  retention_in_days = var.log_retention_days
}
