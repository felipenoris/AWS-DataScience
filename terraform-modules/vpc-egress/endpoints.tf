# The interface endpoints (step 8), ~USD 0.010/h each for every hour the slice is up. The list is
# core + per-role extras (8.1-8.3) + the optional groups named for the apply, in one AZ (D9, 8.5),
# with private DNS on (8.5: without it the SDKs resolve the public hostnames and the call leaves the
# VPC), behind foundation/'s endpoint security group (2.4).
#
# These ids anchor nothing (step 8.6, Lesson 3, INT-05): they are [E], new on every make up.
# The id a policy may name is foundation/'s gateway endpoint; the condition a policy may
# carry is aws:SourceVpc. The outputs repeat this warning.

data "aws_region" "current" {}

data "aws_organizations_organization" "current" {} # DescribeOrganization answers from any member account (measured, Stage 1b)

locals {
  # The optional groups, one map. Every name but `mlflow`'s was read from the Region's own catalog,
  # `describe-vpc-endpoint-services` in us-west-2 (5.2, from 2026-09-06), rather than copied from a
  # vendor page. The catalog caught `q`: the required list names it, and no such endpoint service
  # exists in this Region.
  #
  # Every `*-fips` sibling is excluded. The catalog carries `bedrock-fips`,
  # `bedrock-runtime-fips`, `elasticmapreduce-fips` and more; none of them is the endpoint the
  # SDKs resolve unless a client is configured for FIPS, and adding one by pattern-match would be
  # a cent an hour for a path nothing takes.
  optional_services = {
    # The Bedrock endpoints, two groups for two consumers. `bedrock-base` is the control plane and
    # the invocation path: `bedrock` resolves an alias to an inference profile
    # (ListInferenceProfiles, GetInferenceProfile) and authors the objects the AmazonBedrockGuardrail
    # and AmazonBedrockEvaluation blueprints create (CreateGuardrail, CreateEvaluationJob);
    # `bedrock-runtime` is InvokeModel. Stage 6e's assistant needs both in every session a space
    # runs, so such a session is `make up ENV=sandbox GROUPS=bedrock-base` (6e decision 12): a group
    # is per apply, and a `make up` without the flag destroys what a flagged one created.
    #
    # `bedrock-agent` is the control plane for agents, flows and prompts and `bedrock-agent-runtime`
    # invokes them; only the blueprints use them. Named without `bedrock-base` beside it, the group
    # creates two endpoints with no `bedrock` control plane to resolve a model through. Excluded and
    # named so nobody adds them by resemblance: bedrock-agentcore.gateway, bedrock-data-automation*,
    # bedrock-mantle.
    "bedrock-base"  = ["bedrock", "bedrock-runtime"]
    "bedrock-agent" = ["bedrock-agent", "bedrock-agent-runtime"]

    # AgentCore Runtime in VPC mode, `app-genai`'s agent (Stage 17 10.11). The Region's catalog offers
    # each with an endpoint policy (read 2026-11-24 and 2026-12-04):
    #
    #   bedrock-agentcore-control  here. The control plane: `deploy`'s CreateAgentRuntime,
    #                              UpdateAgentRuntime and GetAgentRuntime. usw2-az1 to usw2-az4.
    #   bedrock-agentcore          here. The data plane: `ask`'s InvokeAgentRuntime and
    #                              StopRuntimeSession. usw2-az1 to usw2-az3 alone; every caller's
    #                              endpoint subnet is its first zone id, usw2-az1.
    #   ecr.api, ecr.dkr           here. AWS's VPC-mode page requires both without internet access.
    #                              `ecr.dkr` also answers on `*.dkr-ecr.<region>.on.aws`, a family a
    #                              DNS Firewall allow-list has to carry, or the `served` precondition
    #                              fails at the apply that creates the endpoint.
    #   bedrock-agentcore.gateway  not here: a gateway stays outside the targets' ceiling.
    #
    # The service's code bucket, `acr-code-*`, is reached through the `vpc` module's S3 gateway.
    "bedrock-agentcore" = ["bedrock-agentcore", "bedrock-agentcore-control", "ecr.api", "ecr.dkr"]

    # EmrServerless, the enabled blueprint. All seven measured present in the Region.
    # `emr-containers` is EMR-on-EKS - a category 3 blueprint, not here - and `emrwal.prod`
    # belongs to EMR on EC2's write-ahead log.
    emr = [
      "emr-serverless",
      "emr-serverless-services.livy",
      "emr-serverless-services.sessions",
      "emr-serverless.dashboard",
      "emr-dashboard",
      "elasticmapreduce",
      "elasticmapreduce-services",
    ]

    # The MWAA Serverless API from the compute plane: the CI/CD CLI's `CreateWorkflow`,
    # `StartWorkflowRun` and reads when a space deploys to the `dev` project (Stage 10 step 2.1,
    # Stage 8 decision 22). The API has one name, `airflow-serverless.<region>.api.aws`, the endpoint
    # service's private DNS name (the Region's catalog, 2026-10-26); no `.amazonaws.com` name
    # resolves, and the compute plane's proxy refuses `.api.aws`, so without this endpoint a space
    # reaches the API by no path (the proxy's `403 TCP_DENIED` five times on 2026-10-26).
    #
    #   airflow-serverless     here.
    #   airflow.api/.env/.ops  not here: provisioned MWAA, denied at the root (`DenyProvisionedMwaa`).
    #   monitoring             not here: it joins only if a reading shows the workers' metrics
    #                          refused (Stage 10 verification xvi).
    #
    # The workers need none of it: configured runs succeed in every account without this endpoint
    # (Stage 10 step 1.2).
    mwaa = ["airflow-serverless"]

    # Stage 5b step 1.10 - the Redshift Serverless warehouse's API door. Without it a Redshift API
    # call from a space leaves through the proxy as a public request, which the compute plane's
    # `.amazonaws.com` entry admits: the wrong door Stage 6e found for `bedrock-runtime`.
    #
    # One token, and each exclusion is a reading. All six `redshift*` services exist in this Region
    # (measured 2026-09-20 from the Region's own catalog):
    #
    #   redshift-serverless        here. `GetCredentials` is layer 2 of Stage 6h and the whole
    #                              IAM-credentials path; `GetWorkgroup` and `ListTagsForResource`
    #                              ride with it. This design's API is `redshift-serverless`,
    #                              never `redshift`.
    #   redshift-data              not here: neither door of Stage 6h calls it. JDBC over 5439 does
    #                              not touch the Data API, and the Data page reaches the database
    #                              through `sqlworkbench` (6h 3.4, 2026-10-10). The repository's
    #                              instruments call the Data API from a laptop, which is not in
    #                              the VPC.
    #   redshift                   not here. The provisioned-cluster control plane, which 5b 3.1
    #                              denies organization-wide. AWS's own SMUS access-role sample
    #                              lists `redshift:GetClusterCredentials`/`DescribeClusters` beside
    #                              the serverless pair; CloudTrail read no provisioned-cluster call
    #                              while the portal created and used the connection (6h 3.5,
    #                              2026-10-10). An endpoint is 0.010/h for the whole session.
    #   the three *-fips siblings  not here, for the reason every other fips sibling is excluded.
    #
    # The 5439 data path needs no endpoint. The workgroup's own host resolves to its ENIs in the
    # compute VPC (measured 5b 1.9: `10.20.54.29` and `10.20.77.126`, replaced on every re-create),
    # so what admits a space is the warehouse's security group, not PrivateLink.
    #
    # The two names do not collide. The API's private name is
    # `redshift-serverless.<region>.amazonaws.com`; the workgroup's own host is
    # `<workgroup>.<account>.<region>.redshift-serverless.amazonaws.com`. The region sits before the
    # service token in one and after it in the other, so they are different subtrees and this
    # endpoint's private DNS does not shadow the workgroup's address.
    redshift = ["redshift-serverless"]

    # Stage 17 pass 1 - the MLflow App's door (Stage 17 decision 2). `sagemaker-mlflow`, the plugin
    # in the house image (0.5.0 in its lock), sends an `mlflow-app` ARN's tracking calls to
    # `https://mlflow.sagemaker.<region>.app.aws` (its `_get_endpoint`, read 2026-10-17), and the
    # interface endpoint AWS names for an MLflow App is `aws.sagemaker.<region>.mlflow`. The calls
    # are authorized as `sagemaker:CallMlflowAppApi` on `mlflow-app/*` (AWS's MLflow endpoint-policy
    # page, read 2026-10-17), which the endpoint policy below admits with its `Action = "*"` for an
    # organization principal.
    #
    # The only group name read from AWS's pages rather than from the Region's catalog. The catalog
    # reading is the first plan of any caller: no-proxy.tf looks up every group's service whatever
    # the apply names, so a name the Region does not offer fails that plan, and the names the plan
    # prints in `no_proxy_all_groups` say whether the endpoint answers for the plugin's host.
    #
    # One token, and each absence is a reading:
    #
    #   sagemaker.mlflow       here. The app's tracking API.
    #   sagemaker.experiments  not here. A tracking server's door, and `MLExperiments` stays in
    #                          category 2: Stage 17 decision 2 took the app over the server.
    #   sagemaker.api          not here: in sandbox/egress's always-on list, and the door of
    #                          `CreatePresignedMlflowAppUrl` and the app's control plane.
    #
    # The client's name is under `.app.aws`, which no compute plane admits, so a space whose
    # NO_PROXY lacks it reaches the proxy and gets a 403 naming the host (no-proxy.tf), group or no
    # group.
    mlflow = ["sagemaker.mlflow"]

    # The SageMaker AI runtime: `InvokeEndpoint` on a real-time endpoint, whose control plane is
    # `sagemaker.api`. A session that invokes a model names the group (Stage 17 pass 4, 9.8, 10.7).
    # As an always-on entry in Sandbox it carried no connection in 33 sessions, 2026-09-07 to
    # 2026-11-24 (`AWS/PrivateLinkEndpoints`, read 2026-12-01).
    "sagemaker-runtime" = ["sagemaker.runtime"]

    # S3 Tables' API, for the S3TableCatalog blueprint: the S3 gateway carries `s3` and `dynamodb`
    # alone, and `s3tables` is its own service in the Region's catalog (measured 2026-09-06). As an
    # always-on entry in Sandbox it carried six calls in the same 33 sessions, `ListTableBuckets`
    # refused to a project role on 2026-09-20 (CloudTrail, read 2026-12-01).
    s3tables = ["s3tables"]
  }

  services = distinct(concat(
    var.core_services,
    var.extra_services,
    flatten([for g in var.optional_service_groups : local.optional_services[g]]),
  ))

  # The same list with every optional group on, whatever this apply names. No endpoint exists for a
  # service only this list carries: no-proxy.tf reads it at plan time for the bypass list of a client
  # that outlives the apply.
  services_all_groups = distinct(concat(
    var.core_services,
    var.extra_services,
    flatten(values(local.optional_services)),
  ))

  # The service name is regional and almost uniform - `com.amazonaws.<region>.<token>` - with one
  # family of exceptions, `aws.sagemaker.<region>.<name>`: SageMaker Studio, measured
  # (verification (i), answered 2026-08-15 from the region's catalog, aws/egress.py 7), and the
  # MLflow App, read on AWS's interface-endpoint page (Stage 17, 2026-10-12). The same catalog run
  # measured that every service both lists carried supports an endpoint policy, so the document
  # below is attached unconditionally; AWS's MLflow endpoint-policy page documents one for the
  # app's endpoint too, and an apply that names `mlflow` is its measurement.
  #
  # The exceptions are listed by short name, never matched on a `sagemaker.` prefix:
  # `sagemaker.api` and `sagemaker.runtime` are `com.amazonaws.` names. Built over the wider list
  # and selected for the endpoints, so the exception is written once.
  aws_sagemaker_services = ["sagemaker.studio", "sagemaker.mlflow"]

  service_names_all_groups = {
    for s in local.services_all_groups :
    s => (
      contains(local.aws_sagemaker_services, s)
      ? "aws.sagemaker.${data.aws_region.current.region}.${trimprefix(s, "sagemaker.")}"
      : "com.amazonaws.${data.aws_region.current.region}.${s}"
    )
  }

  service_names = { for s in local.services : s => local.service_names_all_groups[s] }

  # Step 9's document for every interface endpoint, one copy (Lesson 14) - the
  # trusted-networks axis: this network path serves this organization's principals and the
  # AWS services acting as themselves, nobody else. The shapes are the
  # data-perimeter-policy-examples baseline (9.2). The second statement is the carve-out
  # everyone forgets: a service principal (a flow log delivering, a service writing logs)
  # carries no aws:PrincipalOrgID and would be denied by statement 1 alone.
  #
  # aws:ResourceOrgID is absent: through these endpoints pass calls whose resource is AWS-owned
  # and org-less - ECR pulls of public base images, SageMaker JumpStart artifacts - and the
  # resource axis has its own control where it is load-bearing, the S3 gateway policy with its
  # enumerated allow-list (9.3), in foundation/. EG-1 (aws/egress.py) accepts either key.
  #
  # Narrowing it per endpoint, on the action axis and no other (Stage 6e step 4.4). A caller may
  # name a short service in `endpoint_action_scopes` and the two statements below carry that list
  # instead of `*` for that endpoint alone: a second, independent statement of which calls may
  # traverse this door, under the same organization condition.
  #
  # Scope only a door whose purpose is unambiguous; the Bedrock pair is the worked example.
  # `bedrock-runtime` carries invocation and nothing else for any consumer, so a list of invoke
  # actions on it is a statement about the service rather than about one caller. `bedrock` is the
  # control plane: its API surface is long, it grows, and the seven SMUS AmazonBedrock* blueprints
  # call it for things a coding assistant never does. A list written for one of those consumers
  # silently refuses the other, with no denial that names this policy - which is why
  # `sandbox/egress` scopes the runtime endpoint and leaves the control plane open.
  #
  # The resource axis is not narrowed here. Scoping the endpoint to named model ARNs would be a
  # second copy of a list whose first copy is the IAM grant, in a different slice, with nothing
  # comparing them - one intent in two places, which diverges (Lesson 33), and the failure would be
  # an invocation refused at the network layer for a model somebody added to the grant. The action
  # list is a property of the service, not of this estate's choices, and it changes when AWS adds an
  # API rather than when a decision is taken here.
  #
  # An endpoint nobody named takes `local.endpoint_policy` itself - the same string rather than a
  # re-encoding of it - so its document stays byte-identical across a `make down` / `make up`, which
  # is what the D11 cycle compares (Stage 3's Validation). Emitting `"Action": ["*"]` there would be
  # a policy diff on every unscoped endpoint for a change that means nothing.
  #
  # The two documents are built separately and selected by `lookup`, never merged under a
  # conditional. A conditional has to unify `Action` across its branches - `"*"` on one side, a list
  # on the other - and the mismatch is invisible to `terraform validate`: a statement's type stays
  # dynamic until the keys of `local.service_names` are known, which happens at plan. Validate
  # answered `Success!` on the caller for both versions that shipped it (Lesson 54).
  scoped_policies = {
    for short, actions in var.endpoint_action_scopes :
    short => jsonencode({
      Version = "2012-10-17"
      Statement = [
        for st in jsondecode(local.endpoint_policy).Statement : merge(st, { Action = actions })
      ]
    })
  }

  endpoint_policies = {
    for short, _svc in local.service_names :
    short => lookup(local.scoped_policies, short, local.endpoint_policy)
  }

  endpoint_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AllowOrganizationPrincipals"
        Effect    = "Allow"
        Principal = "*"
        Action    = "*"
        Resource  = "*"
        Condition = {
          StringEquals = { "aws:PrincipalOrgID" = data.aws_organizations_organization.current.id }
        }
      },
      {
        Sid       = "AllowAWSServicePrincipals"
        Effect    = "Allow"
        Principal = "*"
        Action    = "*"
        Resource  = "*"
        Condition = {
          Bool = { "aws:PrincipalIsAWSService" = "true" }
        }
      },
    ]
  })
}

resource "aws_vpc_endpoint" "interface" {
  for_each = local.service_names

  vpc_id              = var.vpc_id
  service_name        = each.value
  vpc_endpoint_type   = "Interface"
  subnet_ids          = [var.endpoint_subnet_id]
  security_group_ids  = [var.endpoint_security_group_id]
  private_dns_enabled = true
  policy              = local.endpoint_policies[each.key]

  tags = {
    Name = "${local.name_prefix}-${each.key}"
  }
}
