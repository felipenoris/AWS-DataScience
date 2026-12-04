# production/workloads-egress/ - VPC-Workloads' [E] endpoint slice (Stage 6c step 1.3a): the
# interface endpoints a Production job calls, and the DNS Firewall (Stage 9 step 3.3a).
#
# There is no NAT gateway here, and none anywhere in the estate: under D38 a spoke reaches the
# internet as a client of the explicit proxy in VPC-Networking rather than through a route, and this
# VPC's plane (`production-workloads`) refuses everything by decision. An application image built
# `FROM base` carries no proxy variable and an isolated job container has no network at all, so a
# call with no endpoint here never comes back as a proxy 403: it fails at the firewall, in about 2 s
# (`errno 16`, 6i), and without the firewall it resolves and hangs.
#
# foundation/'s [P] facts arrive through terraform_remote_state - never pasted (Lesson 3). Here the
# state read is `workloads`, not `foundation`: this slice's VPC is VPC-Workloads.

data "terraform_remote_state" "workloads" {
  backend = "s3"

  config = {
    bucket = "awsds-${var.env}-tfstate"
    key    = "${var.account_folder}/workloads/terraform.tfstate"
    region = var.region
  }
}

module "egress" {
  # checkov:skip=CKV_TF_1:pinned by git TAG by convention (conventions §6, Stage 3 step 1.1a) - a repository-internal tag only the repo owner can move
  source = "git::git@github.com:felipenoris/AWS-DataScience.git//terraform-modules/vpc-egress?ref=vpc-egress-v0.20.0"

  env    = var.env
  vpc_id = data.terraform_remote_state.workloads.outputs.vpc_id

  name_suffix = "workloads"

  # No `egress_mode`, `nat_public_subnet_id` or `private_route_table_ids`: under D38 the estate has
  # one internet exit - an explicit proxy in the hub - and no VPC carries a default route, so there
  # is no mode to select and no route table for this slice to write to. What it builds is endpoints
  # and the DNS Firewall.
  endpoint_subnet_id         = data.terraform_remote_state.workloads.outputs.private_subnet_ids[var.zone_ids[0]]
  endpoint_security_group_id = data.terraform_remote_state.workloads.outputs.endpoints_security_group_id

  # The job-facing set of Stage 9 step 3.3a, at ~0.010/h each. `core_services` is overridden here and
  # in staging/egress/, which carries the same set (4.3a): the module's core eight are what a notebook
  # or a runner cannot work without, and neither VPC holds one. `sts`, `logs`, `kms` and `glue` stay. `ecr.api` and
  # `ecr.dkr` leave, because a SageMaker job pulls its image as its role through the service and
  # never through this VPC (step 3.1).
  #
  # `athena` is here for app-dbt's transform task (Stage 20 decision 15 (a)), as in staging/egress/:
  # dbt queries Athena from the deployment project's subnets, which have no route out (D38).
  #
  # `lakeformation` is here for decision 12 (a), taken 2026-10-22: a Glue job runs on the connection
  # production/sagemaker/ declares, inside this VPC, and vends its Lake Formation credentials from it:
  # Stage 9 2.4's proof job's `GetDataAccess` calls carried this endpoint as `vpcEndpointId` on
  # 2026-10-23 (Stage 10 step 0.5).
  #
  # `datazone` is here for the deployment project (Stage 19 step 4.4), as in staging/egress/: the
  # publishing task's worker and the Glue job's lineage posts call the domain from inside this VPC.
  #
  # `secretsmanager` is not, as in staging/egress/: across the 8 sessions from 2026-09-07 to
  # 2026-11-24 it carried no connection (`AWS/PrivateLinkEndpoints`, read 2026-12-01). A job that
  # reads a secret fails here until the name joins both slices.
  #
  # Session Manager's three stay out: 6c step 5.5 asks for them in an instance-bearing spoke, and
  # this VPC holds no instance.
  core_services  = ["sts", "logs", "kms", "glue", "lakeformation", "athena"]
  extra_services = ["sagemaker.api", "datazone"]

  # Per apply, from `make up ENV=production GROUPS=…` (variables.tf): `redshift` for a job that calls
  # the governed warehouse's API from inside this VPC (Stage 9 step 9.1), `bedrock-base` for a sitting
  # that runs app-genai (Stage 17 step 10.6), with `bedrock-agent` once it runs its knowledge base
  # (step 10.7), `sagemaker-runtime` for app-ml's endpoint (step 9.8), nothing otherwise.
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
  # wherever code runs, with or without a route: `dig secret-payload.evil.example` leaves through
  # the resolver one label at a time.
  dns_firewall = true

  # TRUST, as in the two other firewalled VPCs: every entry below is an AWS namespace, so AWS points
  # the chain beneath it.
  firewall_domain_redirection_action = "TRUST_REDIRECTION_DOMAIN"

  # AWS namespaces only (step 3.3a). Each endpoint answers for
  # `<service>.<region>.amazonaws.com` and its `.api.aws` twin, plus `streaming-logs` for `logs`
  # (measured on Sandbox's endpoints, 2026-09-09), and the S3 gateway's names are under
  # `amazonaws.com` too. The apex sits beside each wildcard because a domain-list wildcard never
  # matches the apex, and every entry carries the trailing dot of EXC-04's repair.
  #
  # The estate's private zones are not here, so `gitlab.awsds.internal`, `proxy.awsds.internal` and
  # every `prod.awsds.internal` name answer NXDOMAIN in this VPC: GitLab sits in VPC-SharedServices,
  # which this VPC has no peering to, and the proxy refuses this plane everything. A name a job
  # needs under `prod.awsds.internal` joins the list with it.
  #
  # The module names the query log group `/awsds/<env>/dns-firewall`, without the suffix;
  # production/egress carries no firewall, so the name is free in this account.
  dns_firewall_allow_domains = [
    "amazonaws.com.", "*.amazonaws.com.",
    "api.aws.", "*.api.aws.",
  ]
}
