# staging/egress/ - Staging's [E] metered network (Stage 3 pass 3, re-cut by Stage 9 step 4.3a): the
# interface endpoints a job and a worker call, with step 9's org policy on every entry, and the DNS
# Firewall. Lifecycle belongs to the user's `make up ENV=staging` / `make down ENV=staging` (D11), never
# to the promotion pipeline, which reads this slice before its Staging leg and raises nothing (Stage 8
# decision 27, scripts/check-egress.py), and never to a by-hand apply (runbook, "What you never do");
# `./aws/egress.py` 6 is the burn meter.
#
# There is no NAT gateway here, and none anywhere in the estate: under D38 a spoke reaches the
# internet as a client of the explicit proxy in VPC-Networking rather than through a route, and this
# VPC's plane (`staging-foundation`) refuses everything by decision. A job's container under the
# Workloads OU's settings has no network, and a MWAA Serverless worker carries no proxy setting, so a
# call with no endpoint here never comes back as a proxy 403: it fails at the firewall, in about 2 s
# (`errno 16`, 6i), and without the firewall it resolves and hangs.
#
# foundation/'s [P] facts arrive through terraform_remote_state - never pasted (Lesson 3).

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
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/vpc-egress?ref=vpc-egress-v0.20.0"

  env    = var.env
  vpc_id = data.terraform_remote_state.foundation.outputs.vpc_id

  # Single-AZ resources land in the first authored zone (D9) - a selection, not an anchor. No AZ pin
  # beyond it: 6i measured MWAA Serverless workers in both AZs reaching Sandbox's single-AZ endpoints,
  # and a job's VpcConfig names both subnets.
  #
  # No `egress_mode`, `nat_public_subnet_id` or `private_route_table_ids`: they went with the NAT at
  # `vpc-egress-v0.6.0` (6c step 5.1), and under D38 there is no route table for this slice to write to.
  endpoint_subnet_id         = data.terraform_remote_state.foundation.outputs.private_subnet_ids[var.zone_ids[0]]
  endpoint_security_group_id = data.terraform_remote_state.foundation.outputs.endpoints_security_group_id

  # VPC-Workloads' set (production/workloads-egress/, step 3.3a), so the Staging leg runs on the network
  # the Production leg runs on (D20): an endpoint a job lacks fails here, before the gate. Read against
  # this account's own run of 2026-10-19 (Stage 18 4.4, CloudTrail): the worker called `glue`,
  # `sagemaker.api`, `kms` and `logs` through these endpoints, and the job's image pull (`ecr.*`) and
  # Glue's job runner called from AWS's own addresses, through none of them. So `ecr.api`, `ecr.dkr`,
  # `athena`, `sagemaker.runtime` and `sagemaker.studio` leave the 2026-09-06 set, and
  # `lakeformation` stays for decision 12 (a): a Glue job runs on staging/sagemaker/'s
  # connection, inside this VPC, and vends its Lake Formation credentials from it. A change joins both
  # slices or carries its reason here:
  #   monitoring     when Stage 10's verification xvi reads the workers' metrics refused
  #
  # `athena` is here for app-dbt's transform task (Stage 20 decision 15 (a)): dbt queries Athena from
  # the deployment project's subnets, which have no route out (D38).
  #
  # `datazone` is here for the deployment project (Stage 19 step 4.4): the publishing task's worker
  # and the Glue job's lineage posts call the domain from inside this VPC, and without the endpoint a
  # post read "Network is unreachable" (Stage 18 7.1, 2026-10-19).
  #
  # `secretsmanager` is not: in the 10 sessions it stood in, 2026-10-19 to 2026-11-23, it carried no
  # connection, and none of the account's 227 Secrets Manager calls in 90 days passed it (CloudTrail
  # and `AWS/PrivateLinkEndpoints`, read 2026-12-01). A job that reads a secret fails here, the plane
  # refusing everything, until the name joins both slices.
  core_services  = ["sts", "logs", "kms", "glue", "lakeformation", "athena"]
  extra_services = ["sagemaker.api", "datazone"]

  # Per apply, from `make up ENV=staging ONLY=egress GROUPS=…` (variables.tf): `bedrock-base` for a
  # sitting that runs app-genai (Stage 17 step 10.6), with `bedrock-agent` once it runs its knowledge
  # base (step 10.7), `sagemaker-runtime` for app-ml's endpoint (step 9.8), nothing otherwise.
  optional_service_groups = var.optional_service_groups

  # The doors of the `bedrock-base` group, narrowed to what app-genai's tasks call (Stage 17 step 10.5),
  # binding only in an apply whose groups create the endpoints: Converse, authorized as
  # bedrock:InvokeModel, through `bedrock-runtime`, and the `guardrail` task's seven calls through
  # `bedrock`, read in Sandbox on 2026-11-22 (10.4). bedrock:ApplyGuardrail is the `triage` task's own
  # call from app-genai v0.2.0 (Stage 17 step 10.7), granted too by the boundary and the role's
  # statements (studio/'s genai.tf); whether a guarded invoke also asks it of the caller for the
  # account's enforced guardrail is verification l, unanswered. A call absent from a list traverses no
  # endpoint, whatever IAM allows, and nothing else in this VPC calls Bedrock. A change joins both
  # slices.
  endpoint_action_scopes = {
    "bedrock-runtime" = [
      "bedrock:ApplyGuardrail",
      "bedrock:InvokeModel",
    ]
    "bedrock" = [
      "bedrock:CreateGuardrail",
      "bedrock:CreateGuardrailVersion",
      "bedrock:GetGuardrail",
      "bedrock:ListGuardrails",
      "bedrock:ListTagsForResource",
      "bedrock:TagResource",
      "bedrock:UpdateGuardrail",
    ]

    # The `bedrock-agent` group's doors, for app-genai's knowledge base (Stage 17 step 10.7): the
    # `knowledge_base` and `sync` tasks' eight calls through `bedrock-agent`, beside the three
    # CreateKnowledgeBase is also authorized as (bedrock:TagResource for its tag,
    # bedrock:AssociateThirdPartyKnowledgeBase and iam:PassRole), the set studio/'s genai.tf grants
    # the role; and the `triage` task's Retrieve through `bedrock-agent-runtime`. Whether the service
    # asks the endpoint policy for the three is unmeasured, so the list carries them.
    "bedrock-agent" = [
      "bedrock:AssociateThirdPartyKnowledgeBase",
      "bedrock:CreateDataSource",
      "bedrock:CreateKnowledgeBase",
      "bedrock:GetDataSource",
      "bedrock:GetIngestionJob",
      "bedrock:GetKnowledgeBase",
      "bedrock:ListDataSources",
      "bedrock:ListKnowledgeBases",
      "bedrock:StartIngestionJob",
      "bedrock:TagResource",
      "iam:PassRole",
    ]
    "bedrock-agent-runtime" = [
      "bedrock:Retrieve",
    ]

    # The `sagemaker-runtime` group's door, for app-ml-endpoint's invoke task (Stage 17 step 9.8):
    # the endpoint's control plane is `sagemaker.api`, which stays unscoped.
    "sagemaker.runtime" = [
      "sagemaker:InvokeEndpoint",
    ]
  }

  # The firewall closes the VPC resolver as an exfiltration channel (6c step 5.7), which exists
  # wherever code runs, with or without a route: `dig secret-payload.evil.example` leaves through the
  # resolver one label at a time.
  dns_firewall = true

  # TRUST, as in the two other firewalled VPCs: every entry below is an AWS namespace, so AWS points
  # the chain beneath it.
  firewall_domain_redirection_action = "TRUST_REDIRECTION_DOMAIN"

  # AWS namespaces only, VPC-Workloads' list. Each endpoint answers for
  # `<service>.<region>.amazonaws.com` and its `.api.aws` twin, plus `streaming-logs` for `logs`
  # (measured on Sandbox's endpoints, 2026-09-09), and the S3 gateway's names are under
  # `amazonaws.com` too. The apex sits beside each wildcard because a domain-list wildcard never
  # matches the apex, and every entry carries the trailing dot of EXC-04's repair.
  #
  # `sagemaker.aws`, `app.aws` and `on.aws` left with the `sagemaker.studio` and `ecr.dkr` endpoints
  # whose names they covered (6d step 8.8). The estate's private zones left too: nothing in this VPC
  # is a proxy client or reaches GitLab, so `proxy.awsds.internal`, `gitlab.awsds.internal` and every
  # `staging.awsds.internal` name answer NXDOMAIN here while the slice is up. A name a job needs joins
  # the list with it.
  dns_firewall_allow_domains = [
    "amazonaws.com.", "*.amazonaws.com.",
    "api.aws.", "*.api.aws.",
  ]
}
