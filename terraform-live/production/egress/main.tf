# production/egress/ - the [E] metered network of Production (Stage 3 pass 3): step 8's Production
# endpoint list, step 9's org policy on every entry. Lifecycle belongs to `make up ENV=production`
# / `make down ENV=production` (D11), never to a by-hand apply (runbook, "What you never do");
# `./aws/egress.py` 6 is the burn meter.
#
# foundation/'s [P] facts arrive through terraform_remote_state - never pasted (Lesson 3).
#
# Not here yet, each with its trigger (8.7): `states` + `scheduler` under D7(B) when Stage 8 builds
# orchestration. `secretsmanager` arrived at Stage 7 step 1.7 (2026-10-12). No internal ALB joins
# this slice: Stage 7 decision 1 terminates TLS on GitLab's own nginx.

data "terraform_remote_state" "foundation" {
  backend = "s3"

  config = {
    bucket = "awsds-${var.env}-tfstate"
    key    = "${var.account_folder}/foundation/terraform.tfstate"
    region = var.region
  }
}

module "egress" {
  # checkov:skip=CKV_TF_1:pinned by git TAG by convention (conventions §6, Stage 3 step 1.1a) - a repository-internal tag only the repo owner can move
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/vpc-egress?ref=vpc-egress-v0.17.0"

  env    = var.env
  vpc_id = data.terraform_remote_state.foundation.outputs.vpc_id

  # Single-AZ resources land in the first authored zone (D9) - a selection, not an anchor.
  name_suffix = "shared"

  # No `egress_mode`, `nat_public_subnet_id` or `private_route_table_ids`: under D38 the estate has
  # one internet exit - an explicit proxy in the hub - and no VPC carries a default route, so there
  # is no mode to select and no route table for this slice to write to. What it builds is endpoints
  # and, where it applies, the DNS Firewall.
  endpoint_subnet_id         = data.terraform_remote_state.foundation.outputs.private_subnet_ids[var.zone_ids[0]]
  endpoint_security_group_id = data.terraform_remote_state.foundation.outputs.endpoints_security_group_id

  # No SageMaker endpoint (Stage 7 decision 9, 2026-10-12): nothing in this VPC calls SageMaker.
  # Stage 9 puts the job-facing set in VPC-Workloads, and the deploy runner's model-registry calls
  # (Stage 10) are control-plane calls the open build plane carries through the proxy; the stage
  # that wants them private adds `sagemaker.api` here.
  #
  # The core is overridden for this VPC's role: GitLab and its runners pull images through `ecr.*`
  # (56.9 GB through `ecr.dkr`), and call no data plane. `athena` and `lakeformation` carried no
  # connection in 27 sessions, 2026-09-07 to 2026-11-24 (`AWS/PrivateLinkEndpoints`, read
  # 2026-12-01): Production's Lake Formation calls are its jobs', in VPC-Workloads.
  core_services = ["sts", "logs", "kms", "ecr.api", "ecr.dkr", "glue"]

  # The Session Manager trio arrives at step 5.5 (2026-09-06). Session Manager does not work
  # through an HTTPS proxy listener, so with no default route in this VPC the shell is these three
  # endpoints or nothing - and the shell that reads the proxy's own access log must not depend on
  # the proxy (Lesson 24).
  #
  # They precede their first user by one step. This VPC held zero instances when they were added
  # (measured 2026-09-06 - Production's only two are in VPC-Networking, and those reach SSM through
  # the IGW); GitLab and the build runner arrived at Stage 7. The slice is `[E]`, so nothing is
  # billed until a `make gitlab-up`.
  extra_services = [
    "ssm",
    "ssmmessages",
    "ec2messages",

    # Stage 7 step 1.7. The GitLab host's first boot reads its two leaf keys and restores or
    # pushes gitlab-secrets.json (1.5), and every [E] runner reads its registration token (6.1):
    # Secrets Manager calls that must take an endpoint, since this VPC has no default route and
    # a call that left by the proxy would be a public one: 71 connections in 20 of the 21 sessions
    # it stood in (`AWS/PrivateLinkEndpoints`, read 2026-12-01).
    "secretsmanager",
  ]
}
