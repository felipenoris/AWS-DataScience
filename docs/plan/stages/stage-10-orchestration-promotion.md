# Stage 10 — Workflow orchestration and promotion

| | |
|---|---|
| **Status** | **Done 2026-11-23**, closed on the user's direction (*"Sim, siga"*, [`promotion.md`](../runbooks/promotion.md) §N.6 item 12; [the log](../../log/log-stage-10-orchestration-promotion.md)). The estate's one orchestrator is MWAA Serverless (D7 amended), with D41's chain layer above it: one Step Functions state machine per chain starts the workflows and waits on each run, one EventBridge Scheduler schedule starts the machine, and failure rules mail the account's `awsds-<env>-alerts`. INT-14 was answered on 2026-10-24, the pipeline applying the `awscc` workflow under both deploy roles' boundaries (verification ii); the schedules started the chains unattended on 2026-10-25 (6.1); the model chain ran end to end the same day (step 5), Staging training and serving its own model and Production registering, approving and serving the version under `awsds-deploy-prod` (verification x); and `DenyProvisionedMwaa` refuses the provisioned form at the root since 2026-10-18 (4.3). Release T's Terraform path, which this stage built, is retired since [Stage 19](stage-19-smus-native-data-product.md)'s release F (decision 6 (b), 2026-11-16; item 31, applied 2026-11-17): the workflows are the CI/CD CLI's, created in each target's deployment project, and the chains are `staging/chains/` and `production/chains/`, `[P]`, on `orchestration-v0.3.1`, every schedule `DISABLED` between sittings. R2 deployed `app-etl`, `app-dbt`, `app-ml` and `app-genai` into both targets on 2026-11-23, each chain starting the workflows the CLI made (Stage 8's log), and `OR-8` passed on each target's registry the same day. Step 5 and verification x retired on 2026-11-23 with `app-etl`'s model half (Stage 17 step 9.11); 5.3's rule stays for `app-ml`. `OR-2`'s failures on the CLI's log groups are `EXC-25`'s, accepted by Stage 19 decision 27 until its (d). **What the stage left waiting** is in [`promotion.md`](../runbooks/promotion.md) §N.5 since 2026-11-23: the chain's order and xxv (decision 18) under *An application whose chain consumes another's marker*; xvi's metrics clause under *A `monitoring` endpoint*; decision 11's `GetTaskInstance` and its `GetWorkflowRun` on a workflow the CLI made under *A Deployment Manager's read in a trail window*; xviii and xxviii's inbox marker under *No step provokes them yet* |
| **Prerequisites** | Stage 8 (the deploy runner and `awsds-deploy-prod`, the gates file the lint joins, the alarm target of its decision 5; its pass 4, the promotion, ran with this stage's passes 1 and 2 by its decision 23). Stage 9 (`awsds-<env>-job-exec`, the job role in both targets by Stage 8 2.5; the registry and its resource policies; the outputs buckets and their key policies; the job settings where its decision 9 put them; `VPC-Workloads`' endpoint slice). **[6i](stage-06i-sandbox-orchestration.md)**: the authoring surface, and `PythonOperator`, `BashOperator` and a SageMaker processing job measured on Sandbox's private shape. 6b (Staging exists). 6c (`VPC-Workloads` and its two private subnets in two AZs). **[D41](../decisions/D41-sagemaker-application.md)**: the application format, the CI/CD CLI in the `dev` project, the chain layer. **[Stage 18](stage-18-staging-deployment-project.md)**: its verdict on D41 item 2 (the user's, 2026-10-22) kept 1.1, 2.4 and 4.2 |
| **Consumes** | [D7](../decisions/D07-orchestration.md), [D11](../decisions/D11-lab-lifecycle.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D20](../decisions/D20-staging-account.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), **[D38](../decisions/D38-single-egress-hub.md)** (the workers are its first named exception, 1.2), **[D41](../decisions/D41-sagemaker-application.md)** (the application format, the CLI in Sandbox's `dev` project, the chain layer) |
| **Proves** | [INT-14](../integrations.md). **Exercises, without re-proving:** INT-03 (the workflow's jobs write through Stage 9's share) and INT-07's registry half, which absorbed INT-04 at 6b (the model chain consumes Stage 9 step 3's policies as built) |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

---

**Objective:** explore deploying a workflow developed in SageMaker to production, as `objectives.md` puts
it, with a scheduled run there as the measure, and close the notebook-to-production gap for models as well
as for ETL. D7 was settled by measurement on 2026-09-05, before this stage ran: **MWAA Serverless only**, at
USD 0.088 per task-hour with no standing fee, against USD 0.29/h for the smallest provisioned environment.
Design B (EventBridge Scheduler + Step Functions) is the layer above the workflows since D41 (2026-10-15):
a state machine per chain starts them and a schedule starts the machine (step 3); no DAG is ported to ASL.
The Studio's *Workflows* tool is MWAA (open question 15), so the workflow a data scientist authors in a
Sandbox project and the one promoted are one artifact: the application repository holds it, the CI/CD CLI
deploys it to the `dev` project, and the pipeline bundles and promotes it (D41; Stage 19 decision 19 (c)).

## What this stage built, and in which accounts

| Where | What | Layer |
|---|---|---|
| `terraform-modules/orchestration/` | Written 2026-10-22 and tagged `orchestration-v0.1.0` (`26bfc15d`); `v0.2.0` gave the execution role `GenerateDataKey` (2026-10-23), `v0.2.1` fixed the schedule's input (3.5, 2026-10-25). Release T's module held per workflow the `awscc_mwaaserverless_workflow`, its execution role, log group and failure rule, and the workers' group `awsds-<env>-wf-workers` (1.1-1.3, 3.1), with the chain layer (3.4-3.7). Since release F it holds the chain layer and a failure rule per workflow over the CLI's workflows (its `main.tf` header) | — |
| `staging/orchestration/`, `production/orchestration/` | the module with each account's VPC, alerts topic, job role, data key, application ceiling and release (its tag and S3 `VersionId`s). Staging's first applied by hand on 2026-10-23 (Stage 8 3.8), then by #68's retried `staging-deploy` on 2026-10-24, INT-14's Staging half; both by `v0.3.3`'s pipeline #71 the same day, Production's first (INT-14, verification ii). Retired with release T's path (Stage 19 item 31) | `[E]` |
| `staging/chains/`, `production/chains/` | the module's callers since release F (Stage 19 step 4.11): one chain per workflow, each definition in `definitions/<chain>.asl.json`, every schedule `DISABLED` (Staging's by decision 19, Production's between sittings) | `[P]` |
| `production/workloads-egress/`, `staging/egress/` | nothing of this stage's: Stage 9's job-facing sets carry `logs` and `kms`, so `vpc-egress`'s `mwaa` group stays empty in the targets (1.2, decision 3). The group carries `airflow-serverless` since `vpc-egress-v0.19.0` (2026-10-26), for the CLI in a Sandbox space (2.1) | `[E]` |
| `production/workloads/`, `staging/foundation/` | `vpc-v0.4.0`: the S3 gateway endpoint's policy admits `mwaa-serverless-code-files-*` (1.2) | `[P]` |
| `production/sagemaker/` | `awsds-prod-model-approval` (5.3) | `[P]` |
| `production/data/`, `staging/data/` | `awsds-staging-outputs` (decision 17); on each outputs bucket the notification to EventBridge (3.6), decision 12's deny on `applications/*` and the release role's principal branch (2.4); in each data key's policy the deploy role, the workflow and chain roles, the Deployment Manager (decision 11) and CloudWatch Logs (2.4). The statements as they stand: [`terraform-live/production/data/README.md`](../../../terraform-live/production/data/README.md) | `[P]` |
| `identity/sso/` | `DeploymentManagerAccess`'s `airflow-serverless:` reads and the decrypt carve-out (decision 11) | `[P]` |
| `identity/org-policies/` | `DenyProvisionedMwaa` on the root (4.3) | `[P]` |
| the `app-etl` repository (GitLab) | the SageMaker application (D41): `manifest.yaml`, `workflows/app-etl.yaml` in the CI/CD CLI's notation, the Python and Bash tasks' code package from `code/` (D28 class 2b), the processing task's `src/` beside the `Dockerfile` that builds the lock's dependencies into the application image (class 2d), the Glue scripts in `glue/` (class 2c). The D28 promotion lint is a command of `awsds-workflows` (Stage 8 decision 9). No ASL lives there | — |
| `scripts/` | `layers.py`'s and `backend.py`'s `orchestration` rows (1.4), retired with release T's slices; `model-chain.py` (5.2, 5.4), the approval alone since Stage 17 pass 9 | — |

**Contracts.** Release T's names, which `./aws/orchestration.py` read until release F: the workflow
`awsds-<env>-wf-app-etl` (the resource, its execution role and its failure rule), the log group
`/awsds/<env>/wf/app-etl`, the workers' group `awsds-<env>-wf-workers`, the definitions home
`s3://awsds-<env>-outputs/applications/<app>/<tag>/` (decisions 1 and 17), the bridge rule
`awsds-<env>-inbox-<app>` and its role `awsds-<env>-chain-events`. The chain layer's, which stand: the
state machine, schedule and failure rule `awsds-<env>-chain-<chain>`, the schedule group
`awsds-<env>-chains`, the log group `/aws/vendedlogs/states/awsds-<env>-chains`, the roles
`awsds-<env>-chain-exec` and `awsds-<env>-chain-scheduler`; and the model-approval rule
`awsds-prod-model-approval`. Since Stage 19's cut-over (decision 6 (b), 2026-11-16) the workflows are the
CI/CD CLI's, `<application>_<project>_<workflow>` in each account's deployment project, run as the
project's role, logging to the service's `/aws/mwaa-serverless/` group, their definitions and code in the
project's `shared/<app>/`, which the project role can rewrite (Stage 19 decision 28, `TM-32`); each chain
starts one workflow. The current names are `terraform-modules/orchestration/main.tf`'s header and
`./aws/orchestration.py`'s ([`aws/INDEX.md`](../../../aws/INDEX.md)). Each step and decision below says
where release F changed it.

---

## Steps

The stage ran in passes, which other files cite: pass 0 is step 0; pass 1, step 2, the artifact set; pass
2, steps 1 and 3, the slices applied by the pipeline in Staging, then Production, INT-14's proof; pass 3,
step 5, the model chain; pass 4, step 6. Step 4 is the fallback ladder, read only on a refusal. Passes 1
and 2 ran with Stage 8's pass 4 (its decision 23) on 2026-10-23 and 2026-10-24, and pass 3 on 2026-10-24
and 2026-10-25, once the training quotas were raised (Stage 9 3.5). Pass 2 landed in Staging first, where
a failure costs nothing. An account's first `CreateWorkflow` creates its service-linked role: Staging's at
Stage 18's first CLI deploy on 2026-10-19, Production's at pipeline #71's (verification iii).

### 0. Preflight readings

- **0.1** `./aws/cicd.py` and `./aws/deploytargets.py`, read 2026-10-18: every `CI-*` check passed, and
  `DT-3`, `DT-4`, `DT-5` and `DT-11` passed after Stage 9's pass 1.
- **0.2** INT-14's surface, the `awscc` half; the CLI half is [6i](stage-06i-sandbox-orchestration.md)
  step 0.2's. `awscc_mwaaserverless_workflow` takes a workflow with Python or Bash tasks from v1.99.0, where
  `code` first appears (2026-08-28); read 2026-10-18 on v1.106.0 with `code`, `definition_s3_location` (with
  `version_id`), `network_configuration`, `logging_configuration`, `encryption_configuration` and
  `trigger_mode`. The orchestration slices locked v1.107.0 with `aws` 6.70.0 (2026-10-22). The classic
  provider carries only scaffolding (PR #45256; issue #45254 open on 2026-08-16).
  `AWS::MWAAServerless::Workflow` in the CloudFormation registry keeps `Name` and `EncryptionConfiguration`
  create-only and `TriggerMode` a free string, and its handlers list the calls Cloud Control makes in the
  caller's session, which 1.5's grant carried.
- **0.3** The service-linked role's baseline: `AWSServiceRoleForAmazonMWAAServerless` read `NoSuchEntity`
  in Production and Staging on 2026-10-18, Sandbox holding it since 2026-08-27 from 6i's portal workflows.
  Each account's first `CreateWorkflow` created it, and verification iii enumerates it (Lesson 17).
- **0.4** Moved to [6i](stage-06i-sandbox-orchestration.md) steps 2.1 and 3.1. The toggle half was
  answered at [6d](stage-06d-unified-studio-remainder.md) step 4.1 (2026-09-09): nothing enables the
  serverless surface, and the blueprint configurations already provide it. The **OnDemand Workflows
  blueprint** stays off: it provisions a fee-bearing MWAA environment, the D7 shape this stage rejects.
- **0.5** The `lakeformation` endpoint question 6d left here (its step 3.7, decision due 11). On 2026-09-12
  no Lake Formation call in Sandbox's 90-day trail had come through the endpoint: each arrived
  service-side or from an operator's laptop. **Answered 2026-10-23** by Stage 9 2.4's proof job,
  `awsds-prod-producer-proof`, a Glue job inside `VPC-Workloads` that vends its own Lake Formation
  credentials: its four `GetDataAccess` carry `vpcEndpointId`, the `lakeformation` endpoint of
  `production/workloads-egress/`, its `GetTable` calls the `glue` endpoint's, and the firewall saw neither
  name (Stage 9's log). An engine that vends inside a VPC with no default route takes the endpoint, and a
  Glue job or session a Sandbox project runs on the lake share is that engine. Removing Sandbox's endpoint
  would also cost a house-image release, since the image's `NO_PROXY` literal names
  `lakeformation.<region>.amazonaws.com` and a bypassed name with no endpoint behind it times out
  ([`dev-env.md`](../runbooks/dev-env.md) §E). Taken by the user 2026-10-24, as recommended: the Sandbox
  endpoint stays (USD 0.010 per AZ-hour, in sessions only).

### 1. The workflow slice — one design, two accounts (D7, D28, INT-14)

`orchestration/` was one module called from Staging and Production and applied by the pipeline, because
the pipeline's apply is INT-14: `awscc` resources under a deploy role's permissions boundary. The
workflow's **execution role is an orchestrator credential**: it starts and observes jobs, holds no lake
data permission and no lake S3 (D13 one level up), and every data-touching step runs under
`awsds-<env>-job-exec` (Stage 9). The workflow is free at rest; the run meters, plus the `[E]` endpoint set
while tasks run in the VPC. Since release F the CLI creates the workflow and the deployment project's role
runs it (Stage 19 item 31), so 1.1, 1.3's execution role, 1.4, 1.5 and 1.6 record release T; 1.2's network
shape still holds.

- **1.1** The workflow resource, `awscc_mwaaserverless_workflow` `awsds-<env>-wf-app-etl`, written
  2026-10-22 in the module's `workflows.tf`: the definition at `applications/<app>/<tag>/workflows/<name>.yaml`
  and the code package at `.../code/<name>.zip`, each pinned by the `VersionId` the release job's write
  returned (2.4); `role_arn` the execution role; an explicit log group `/awsds/<env>/wf/app-etl` retained 90
  days (D28 item 5), never the service's own group, which nobody expires (`SUP-254`);
  `encryption_configuration` per decision 2; `trigger_mode` `manual_only`, the literal the service writes
  when no schedule is given (`SUP-281`). With no release recorded the slice created nothing. An update
  replaces the workflow whole (`SUP-250`, Lesson 60), so the resource declares every attribute the service
  accepts, relies on no value `get-workflow` does not return (it returns no `EnvironmentVariables`), and is
  read back after each apply; a replacement is a new ARN, the service appending a random suffix
  (`SUP-253`), and loses the run history, so a plan proposing one is read before it is applied. A break
  (3.2) and a pause (6.1) go through the slice, never a hand `update-workflow`. Since release F the CLI's
  `workflow.create` makes each target's workflow (4.2), and the module's `workflows.tf` holds the failure
  rules alone.
- **1.2** `network_configuration` is always set, on AWS's documented private-routing shape. Omitted, the
  worker runs in the service's own network, outside every endpoint policy and flow log (`SUP-278`), which
  is why `OR-3` reads it. The shape's constraints, read against 6i's measurements:
  1. **Two private subnets in two AZs**, the documented minimum, which every VPC in the estate has. The
     workers cannot be pinned to one AZ: one 6i run placed tasks in `usw2-az1` and `usw2-az2`.
  2. **No route to a NAT device or an internet gateway**, in AWS's words. MWAA Serverless is therefore not
     D38's NAT contingency candidate (D38 §1 amended): the two NAT gateways belong to the public-routing
     shape on the same page (Lesson 41).
  3. **Interface endpoints**: the vendor names `logs`, `monitoring` and `kms`. Stage 9's job-facing sets
     (`sts`, `logs`, `kms`, `glue`, `sagemaker.api`, `secretsmanager`, and `lakeformation` by its decision
     12 (a)) carry `logs` and `kms` (read 2026-10-22), so `vpc-egress`'s `mwaa` group stays empty in the
     targets, every set single-AZ (decision 3). Workers in both AZs reached the `usw2-az1` endpoints, and
     the runs succeeded with no `ecr.*` and no `monitoring` endpoint (verification xvi): a SageMaker job
     pulls its image through the service and stages S3 through the gateway.
  4. **The S3 gateway policy** admits `mwaa-serverless-code-files-*-<region>-prod`, the service bucket a
     worker reads a task's `Code` from as `airflow-serverless.amazonaws.com` (`SUP-270`); a refusal
     surfaces only as *"Execution environment preparation failed due to an internal server error"* (6i
     decision 7). `vpc-v0.4.0` carries it beside `prod-<region>-starport-layer-bucket`: `staging/foundation/`
     took the bump on 2026-10-19 in Stage 18's window, `production/workloads/` on 2026-10-22 with Stage 9's
     passes (PR #245), the gateway endpoint's policy changed in place and its id, the INT-05 anchor, kept.
     The trail that named the bucket, 6i's `sandbox/endpoint-audit/`, is recoverable from `c0baddd`.
  5. **A security group**, `awsds-<env>-wf-workers`, with a self-referencing inbound rule and an
     all-traffic outbound rule; a service-linked role's interface still attached holds the group back at a
     destroy.

  The service takes no proxy setting, which makes the workers the first named exception to D38's single
  egress, one with no internet path at all: a task's dependencies arrive in its code package or its
  container image. Behind Stage 9's DNS Firewall a reach fails at resolution in about 2 s (`SUP-272`);
  without it the name resolves and the connection hangs. The guide's private-shape NACL was not copied
  (verification xiv). **The network negative**, provoked once in Staging on 2026-10-26: a workflow created
  without the configuration ran its worker from `10.1.11.134` through `airflow-serverless.amazonaws.com`,
  against `10.50.x` through the estate's endpoints for a configured run (`SUP-278`).
- **1.3** The execution role, `awsds-<env>-wf-<workflow>`: trusted by `airflow-serverless.amazonaws.com`
  with `aws:SourceAccount`, bounded by `awsds-<env>-app-boundary`, which the deploy role's ceiling requires
  on every role it creates or whose policies it writes (`DenyRoleChangesOutsideTheApplicationCeiling`,
  `terraform-modules/deploy-role/main.tf`); the boundary is `[P]`, the infrastructure user's (Stage 8 step
  3.0). Its grant held, per workflow, only what its entry asked (`workflows.tf`, 2026-10-22):
  - Glue: `GetJob`, `StartJobRun`, `GetJobRun`, `GetJobRuns` and `BatchStopJobRun` on the jobs it names.
    `GlueJobOperator` reads the job before it starts it (`SUP-268`), and with no `glue:CreateJob` a name
    the application slice did not declare fails closed (verification xx).
  - SageMaker: `CreateProcessingJob`, `StopProcessingJob`, `DescribeProcessingJob` on a name not yet
    taken, `CreateTrainingJob`, `DescribeTrainingJob`, `StopTrainingJob`, and `AddTags`, since a create
    with tags is also authorized as `AddTags`; `kms:CreateGrant` on the volume key for
    `sagemaker.amazonaws.com`; `iam:PassRole` of `awsds-<env>-job-exec` conditioned
    `iam:PassedToService = sagemaker.amazonaws.com`. The operators read a job's name before they create it,
    and the training operator also heads each input channel's bucket and reads its job's log group while
    `print_log` holds (`SUP-268`); its `action_if_job_exists: timestamp`, the default, starts a second job
    on a retry under the same name, where `fail` fails the task. The role's `Decrypt` through `logs` at that
    read, refused six times per training run in both accounts (2026-10-26), is CloudWatch Logs trying the
    reader's identity first, and the events return (`SUP-059`): no grant is owed. Neither operator nor
    `SageMakerHook` calls `StopTrainingJob` or `StopProcessingJob`, so a task that fails while it waits, or
    meets the 3600 s cap, leaves its job running (read in the provider's code at `providers-amazon/9.32.0`,
    2026-10-20).
  - `logs:CreateLogStream` and `PutLogEvents` on its own group; no `ecs:` action (decision 8).
  - S3 in its account's outputs bucket, never a lake bucket: `PutObject` on its application's prefix (the
    result file and its `_SUCCESS` marker) and on the inbox prefixes it writes, `GetObject` and
    `ListBucket` on the markers its sensors read, `DeleteObject` on its own inbox (decision 10), and
    `kms:GenerateDataKey` and `Decrypt` through S3. The data key delegates nothing to IAM (Stage 9 1.1), so
    its policy names `awsds-<env>-wf-*` by `aws:PrincipalArn`, never the `[E]` role's ARN, whose unique id
    the next role does not carry.
  - `UseTheKeyForItsWorkflow`: `kms:Decrypt`, and `GenerateDataKey` since `orchestration-v0.2.0`
    (2026-10-23), on what carries its own workflow's ARN as encryption context, the ten-character suffix
    matched by ten `?` so that a role cannot read a workflow whose name extends its own. The worker
    decrypts directly through the `kms` endpoint and encrypts each XCom a task pushes with its own
    `GenerateDataKey` (`SUP-276`).

  The role calls every `Create*Job` the workflow makes, so the job settings bind it (Stage 9 3.5, Lesson
  66): `VpcConfig` with the job subnets, `EnableNetworkIsolation: true` (left to a processing job since
  [Stage 20](stage-20-dbt-lineage.md) decision 13, the template and the lint keeping it),
  `EnableInterContainerTrafficEncryption: true`, a `VolumeKmsKeyId` and an instance type inside the
  ceiling, which the lint checks on a processing job (Stage 8 5.6), since a run-time refusal names the
  policy and never the statement. A processing job's outputs also need `ProcessingOutputConfig.KmsKeyId`,
  or they land under `aws/s3` (`SUP-248`, `EXC-22`, closed by the template's `v0.4.6` on 2026-10-25 and
  2026-10-26). A Python or Bash task runs with this role's credentials, session `AmazonMWAAServerless`
  (`SUP-249`), the second reason it holds no lake permission: a Python task is orchestration code, never a
  data path. The definition and the code package are read at save time in the saver's session (1.5), so
  the role holds no read on them (verification xvii).

  **The chain roles** (3.4, 3.6) carry the same boundary and touch no data: `awsds-<env>-chain-exec`,
  which Step Functions assumes to start and poll the workflows, with `kms:GenerateDataKey` and `Decrypt` on
  the workflow's key, which the service calls in the starter's and the reader's session (`SUP-258`,
  `SUP-264`); `awsds-<env>-chain-scheduler`, `states:StartExecution` for the Scheduler; and release T's
  `awsds-<env>-chain-events`, the same grant for the inbox rules. Since release F a workflow runs as its
  deployment project's role, and no `awsds-<env>-wf-*` role exists in any slice
  ([`promotion.md`](../runbooks/promotion.md) §N.5).
- **1.4** The machinery rows, written 2026-10-22: `RANKS["orchestration"]` 59, between `app/app-etl` (58)
  and `probes` (60), so `make down` removes the trigger before what it triggers; two `[E]` `SLICES` rows at
  `usd_per_hour` 0.0, the runs being what meters; `backend.py`'s account folder and zone ids for an
  `orchestration` slice. Refusal 7 held the slice from `make up`, since it needs a pinned definition
  version `make up` does not have. Retired with release T's slices: the chain layer's `chains` rows rank 61,
  `[P]` (`scripts/tfhygiene/layers.py`).
- **1.5** INT-14's proof: a deploy job applied `staging/orchestration/` as `awsds-deploy-staging`, then
  `production/orchestration/` as `awsds-deploy-prod`, with `-input=false`. Answered in both accounts on
  2026-10-24 (verification ii); the by-hand parity (Stage 8 3.8's rule) ran in Staging on 2026-10-23 and in
  Production with `orchestration-v0.2.1` on 2026-10-25. **The deploy role is the saver**: the service reads
  the definition and the code package at save time in the saver's session (6i measured the archive read as
  a `Decrypt` through S3), and at creation calls the workflow's key there, `CreateGrant` for the service,
  `GenerateDataKey` and `Decrypt` (decision 2; Stage 18 4.2 and 4.3). **The grant**, written by Stage 8 in
  each `*/foundation/` (its 4.1, PR #244) as two customer-managed policies,
  `awsds-<env>-deploy-orchestration-resources` and `-access`, since it measured 7,836 characters in
  Staging, above the 6,144 a managed policy holds; applied 2026-10-22 at 19:27Z. Read against the
  registry's handlers for `AWS::MWAAServerless::Workflow` and the module's resources:
  - Cloud Control: `cloudformation:CreateResource`, `GetResource`, `UpdateResource`, `DeleteResource`,
    `GetResourceRequestStatus` and `ListResources` on `*`, the API's IAM prefix and its only resource;
  - the workflow: `airflow-serverless:CreateWorkflow` and `ListWorkflows` on `*`; `GetWorkflow`,
    `UpdateWorkflow`, `DeleteWorkflow`, `TagResource`, `UntagResource`, `ListTagsForResource` and
    `ListWorkflowVersions` on `workflow/awsds-<env>-wf-*`, and the tag-on-create as
    `TagTheWorkflowsAtCreation` (`SUP-261`); `logs:CreateLogGroup` on `/awsds/<env>/wf/*` and
    `DescribeLogGroups` on `*` (`SUP-257`);
  - the saver's reads and the release job's copy: `s3:GetObject`, `GetObjectVersion` and `PutObject` on
    `awsds-<env>-outputs/applications/*`, `PutObject` on `inbox/*` (decision 20 (d)), `ListBucket` with
    `s3:prefix` `applications/*`; `kms:Decrypt` and `GenerateDataKey` on the data key through
    `s3.<region>.amazonaws.com`;
  - the workflow's key: `kms:Decrypt` and `GenerateDataKey` with
    `kms:EncryptionContext:aws:airflow-serverless:workflow-arn` like `workflow/awsds-<env>-wf-*`,
    `kms:CreateGrant` with `kms:GrantIsForAWSResource`, and `kms:DescribeKey`;
  - the roles: `iam:CreateRole` with `iam:PermissionsBoundary` = `awsds-<env>-app-boundary`, and the role
    reads and policy writes on `role/awsds-<env>-wf-*` and `role/awsds-<env>-chain-*`, scoped by name
    because the ceiling evaluates `iam:PermissionsBoundary` for six actions alone; `iam:PassRole`, one
    statement per service (`wf-*` to `airflow-serverless`, `chain-exec` to `states`, `chain-scheduler` to
    `scheduler`, `chain-events` to `events`); `iam:CreateServiceLinkedRole` on the service's role with
    `iam:AWSServiceName`, in both accounts (`SUP-260`);
  - the log groups' lifecycle, retention, key and tag actions on `/awsds/<env>/wf/*` and the chains' group,
    and the machines' log delivery actions on `*`; the `states:`, `scheduler:` and `events:` actions on
    `stateMachine:awsds-<env>-chain-*`, `schedule-group/awsds-<env>-chains` and its schedules, and
    `rule/awsds-<env>-wf-*`, `-chain-*` and `-inbox-*`; the workers' group by its `Name` tag, with
    `ec2:CreateTags` within `ec2:CreateAction` and the `ec2:Describe*` reads on `*`; the slice's lookups
    (`kms:DescribeKey`, `kms:ListAliases`, `sts:GetCallerIdentity`) and the state keys it reads;
  - Staging alone (decision 19): `states:StartExecution`, `DescribeExecution` and `GetExecutionHistory` on
    its chains;
  - `states:ValidateStateMachineDefinition` on `*`, which the `aws` provider calls while it plans a
    definition (`SUP-320`).

  **The legs' calls replayed, 2026-10-24**: every call of Stage 8 3.8's by-hand leg in Staging's trail
  went through `iam simulate-principal-policy` as both deploy roles, 161 simulations in Staging and 129 in
  Production, with the calls no management event shows added by hand. Every call was allowed but
  `ValidateStateMachineDefinition`, refused to both, and Staging's `CreateServiceLinkedRole`; both were
  written in `*/foundation/` and applied at 02:52 and 02:53 UTC. The simulator reads no key policy and sees
  no call the leg never made: the pipeline's legs met one, the tag-on-create. The grant retired with
  release T's path: no `*/foundation/` slice holds the two policies, and the CLI form's grant is
  `*/foundation/deploy-project.tf`.
- **1.6** The first `CreateWorkflow`'s record: in Production on 2026-10-24, `awsds-prod-wf-app-etl` at
  version 1 of 50 (`OR-7`) and the service-linked role (verification iii). Every save spends one of a
  workflow's 50 versions, a description-only edit included, and no prune API is documented (`SUP-256`,
  `SUP-266`); the count is verification xii's.

### 2. The workflow artifact, from the application repository through git (D21, D26, D28, D41)

What crosses the gate is repository content (D28): a definition that references anything portal-scoped
runs only where the portal exists, and only Sandbox has one (D17). The application repository's YAML
carries the CI/CD CLI's variables (`{proj.id}`, `{proj.iam_role_arn}`,
`{proj.connection.default.s3_shared.s3Uri}`, `{domain.region}`), which the CLI resolves per project at
deploy, and which release T's release job rendered per account (decision 6). The first such deploy ran in
the lab on 2026-10-15 (D41).

- **2.1** The authoring loop: the workflow is authored in the application repository and deployed to the
  `dev` project from a space as the project role (Stage 8 decision 22), `aws-smus-cicd-cli deploy
  --manifest manifest.yaml --targets dev --skip-validation --no-events`, through the template's
  `scripts/dev-cli.sh` ([`sagemaker-application.md`](../runbooks/sagemaker-application.md) §D steps 6 and
  7). `deploy` syncs the manifest's `storage` content into the project's S3 with no `--delete`
  (`SUP-348`), and `workflow.create` resolves the variables, rewrites the YAML at the same key and calls
  `CreateWorkflow` as the project role with the project's subnets, security group and key, no
  `TriggerMode`, the log group `/aws/mwaa-serverless/<domain>-<project>/<name>` with no retention
  (`SUP-254`), and six tags (`AmazonDataZoneProject`, `AmazonDataZoneDomain`, `Target`,
  `CreatedBy=SMUS-CICD`, `STAGE`, `Pipeline`), which `monitor` and `logs` filter by; the name is
  `<application>_<project>_<workflow>` (`SUP-281`). `--skip-validation` is needed (`SUP-280`), and each
  deploy spends a version (1.6, Stage 8 verification xxiii). A Sandbox run tests the workflow's shape, not
  its jobs: every task runs as the project role against the project's `shared/` storage, the lake share is
  read-only there, and Stage 9's Glue jobs exist in Production alone, so Staging is the first real run. No
  task is a portal *Notebook task* (6d decision due 14 (b)), nor is a Visual ETL flow or a query book
  scheduled from the portal ([`docs/SMUS.md`](../../SMUS.md), the workflow surface). A task runs
  `PythonOperator`, `BashOperator` or a SageMaker processing job, the shapes 6i measured on Sandbox's
  private shape (its steps 4 and 5, verifications viii-x). The portal reads a CLI-made workflow and never
  saves it: a save replaces it whole and writes a second copy under `dev/workflows/`
  ([`serverless-workflows.md`](../runbooks/serverless-workflows.md) §A).

  **Run from a space on 2026-10-26** after three findings: the SageMaker Distribution's own CLI, 1.0.8,
  comes first on a space's `PATH` and refuses the manifest's `code` field (`SUP-227`); the CLI 1.0.9 looks
  the domain up with `ListDomains`, which DataZone refuses to a project's role (`SUP-162`), so the session
  answered the lookup with the manifest's domain id; and the API's only name,
  `airflow-serverless.<region>.api.aws`, was refused by the compute plane's proxy (`SUP-263`), so
  `vpc-egress-v0.19.0` filled the `mwaa` group with its endpoint, applied with `GROUPS=mwaa`. The deploy
  then created both workflows `READY` under the project's role, network and key with the six tags, each
  definition byte-identical to its resolved YAML and the `Code` object to its zip, and the run reached
  `SUCCESS` in 11 min 34 s: the Glue job, the processing job on the release's image by digest
  (`ml.t3.medium`, network-isolated) and the report, both outputs under the project key. The remedy, taken
  by the user the same day: `scripts/dev-cli.sh`, which answers the lookup with `DOMAIN_ID` and calls the
  house CLI by its path (`$AWSDS_PYTHON_ENV/bin/aws-smus-cicd-cli`); [issue
  413](https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/413) upstream, opened by the user;
  and the house environment's `bin` first on `PATH` through the base environment's activation hook in
  `default-v0.10.0` (Sandbox's version 11, built 2026-10-26).
- **2.2** The bundle: on the release tag, once the image is built (Stage 8 step 2.5), `bundle` packs the
  checkout and the files the tag pipeline built from it, its workflows with their variables unresolved.
  Since Stage 19 decision 19 (c) (2026-11-11) the pipeline's `bundle` job runs `bundle --targets dev` as
  `awsds-deploy-sandbox-test`, which reads the `dev` project and writes nothing, and the release's first
  run anywhere is Staging's leg; the `test` project's deploy and run retired with that stage. The
  manifest's `content.storage` items name no connection, so `bundle` reads each from the checkout and
  `deploy` from the manifest's folder (verification xxvii, `SUP-286`); an item naming a connection is read
  from the stage's project (`SUP-374`). A value no project holds, the image by digest first, reaches the
  run as a stage variable: `{env.VAR}` becomes `{{ params.VAR }}`, and `workflow.run` passes the stage's
  `environment_variables` as the run's `OverrideParameters` (`SUP-282`, verification xxix). No workflow
  promoted to Staging or Production carries a `schedule`, since a chain starts every one (decision 13),
  and the lint refuses one. The validated parameter set: `retries` ≤ 3 and set explicitly (the service
  retries once by default, `SUP-266`), `retry_delay` ≤ 300 s, `execution_timeout` ≤ 3 600 s. The service
  ignores `catchup`, callbacks, `trigger_rule`, `deferrable`, `render_template_as_native_obj`,
  `do_xcom_push` and `is_paused_upon_creation`, and renders templates in a short context (`SUP-269`):
  `macros`, `ti`, `params`, `ds` and `ts`, no `dag_run`, `ts_nodash` midnight on a manual run, a templated
  list arriving as a string (6i decision 4). Python callables live as modules in `code/`. A Visual ETL
  flow graduates as the script its editor generates, into `glue/` as a Glue job of the application (D28
  class 2c), its project connections turned into job arguments; the `.vetl` and its portal schedule stay in
  the project. A Python or Bash task runs on a 1 vCPU / 3 GiB x86_64 worker on Python 3.12, against a
  pre-installed Airflow 3.0.6 and Amazon provider that win over any bundled version (the vendor page,
  2026-10-10; `SUP-274`), so heavy work belongs in Glue or SageMaker. AWS's
  `python-to-yaml-dag-converter-mwaa-serverless` converts Python, AWS-provider operators only and no
  dynamic task mapping, if authoring ever produces it (verification viii).
- **2.3** The D28 promotion lint, authored once at Stage 8 step 5.6, ran on each rendered copy in the
  promoted mode: `lint <file> --promoted --prefix s3://<outputs bucket>/applications/<app>/<tag>/`, with
  `--image-repository` and one `--instance-type` per type of the ceiling (the `allowed_instance_types` of
  `terraform-modules/sagemaker-denies`); without those two options the promoted mode refuses neither a
  `dev-env` image nor an instance type outside the ceiling (read 2026-10-24). It refuses a CLI variable or
  placeholder left in the copy, a domain resource (project connections, portal-scoped ids), a container
  named by anything but an **ECR URI and digest**, a definition over **50 KB**, a hard-coded `start_date`,
  an operator outside MWAA Serverless's supported list (the Amazon provider's, plus `PythonOperator` and
  `BashOperator`, added 2026-08-17 by the guide's history), a task past the **3600 s** cap, and a
  `schedule` in a workflow a chain starts (decision 13). It reads no `VersionId`, a field of the
  `CreateWorkflow` call (Stage 8 5.6 (d)). Wired 2026-10-22 into release T's release job
  (`release-application.py --lint`, the pipeline's `IMAGE_REPO` and `LINT_INSTANCE_TYPES`, an empty one
  failing the job, Lesson 71): on `v0.2.1`'s bundle the rendered copy read `ok: 1 arquivo(s)` and a
  `dev-env` image was refused, *"ImageUri do repositório awsds-prod-ecr-dev-env, e não de
  awsds-prod-ecr-app-etl"*. **The rules this stage owns** in `awsds-workflows`: (2c) and (6) at `ff25eae`
  (its PR #23, merged 2026-10-24), and 5.1's `treino` at `d60e1ad` (`d856982c` since MR !9). Rule (2c),
  `awsds-workflows lint-plan <plan.json> --prefix <s3://…>`, reads a saved plan's JSON and, in each
  `aws_glue_job` the apply leaves, refuses a script, or an `--extra-py-files`, `--extra-jars`,
  `--extra-files` or `--additional-python-modules` item, outside the release's prefixes, a PyPI name no
  job subnet can fetch, and a `script_location` computed at the apply; a plan with no Glue job prints `ok:
  0 job(s) do Glue: -`, which the legs' wrapper failed, since such an apply destroys the job (Lesson 71).
  Rule (6) refuses, in the promoted mode, a Glue task that keeps `create_job_kwargs`, `script_location`,
  `iam_role_arn`, `update_config` or `job_desc`, which the render dropped because the job was the
  application slice's (decision 20). Both read on 2026-10-24 (Stage 8 verification xiv); the command's
  output is [`serverless-workflows.md`](../runbooks/serverless-workflows.md) §T, and no leg runs
  `lint-plan` since Stage 19 item 31 retired the application slices. Class 2d's rule is 5.6's (h); the
  comparison of a processing job's code input with the release's manifest was 2.4's read-back, not the
  lint's. The code package carries the no-internet constraint (1.2): its dependencies are vendored for
  Linux x86_64 and Python 3.12, and CI builds it and imports every `python_callable` with networking off,
  which turns a run-time import failure into a CI failure (verification xi).

  **A processing task's code is a different artifact**: by decision 7 (D41 item 7) the application image
  carries the dependencies, built from the lock, and the project's `src/` is the job's code input (D28
  class 2d), copied by the CLI in `dev` and written by release T's release job under the release's prefix,
  kept by decision 12's statement and checked by rule (h). No CI job builds 6i's folder
  ([`serverless-workflows.md`](../runbooks/serverless-workflows.md) §J1) for an application.
- **2.4** The versioned home, release T's (decision 1). In each leg the release job downloaded the tag's
  bundle from `awsds-prod-releases` with the deploy runner's own role (Stage 8 decision 20), checked its
  SHA256 against the value Stage 8 step 2.5's third job passed down the pipeline, never against anything
  the bucket keeps beside the file, rendered each workflow's YAML for its account (decision 6) and wrote
  the tree under `s3://awsds-<env>-outputs/applications/<app>/<tag>/` (`workflows/<name>.yaml`,
  `code/<name>.zip`, `src/`, `glue/`), recording each `VersionId` 1.1 pins. Every object was written with
  `--checksum-algorithm SHA256`, and `MANIFEST.sha256` last (each key, size, SHA256 and the bundle's SHA256
  of the same file, sorted, so a reader sees that only the rendered YAML differs); the job then listed the
  prefix and read each `ChecksumSHA256` with `s3api head-object --checksum-mode ENABLED`, failing on a key
  missing, a key the manifest lacks or a checksum that differs, with nothing downloaded since S3 computes
  the checksum on the write. That read is the check of a processing job's code input against the
  manifest, which the lint lacks (Stage 8 5.6 (h)). Glue reads a script at every run and pins no version,
  so decision 12 keeps `glue/` from changing. The release job wrote from the deploy runner in
  `VPC-SharedServices`, whose gateway endpoint the perimeter leaves out by name (Stage 9 1.1), under a key
  that delegates nothing to IAM. **The statements**, Stage 9's `production/data/` and `staging/data/`:
  decision 12's `Deny` of `s3:PutObject` and `s3:DeleteObject` on `applications/*` to every principal but
  the deploy role and `InfrastructureAccess`; a principal branch admitting those two to `PutObject`,
  `GetObject`, `GetObjectVersion` and `ListBucket` (`applications/`) from outside the gateway endpoint, the
  shape of `DataScientistProdAccess`'s branch (D39), with `InfrastructureAccess` exempted, or Stage 8 3.8's
  by-hand parity is refused; the notification to EventBridge; and in the data key's policy the deploy
  role's calls through S3 and for the workflow (decision 2), `awsds-<env>-chain-exec`'s and the
  `awsds-<env>-wf-*` pattern's under the workflow's ARN as context, the pattern's calls through S3 and its
  `CreateGrant` through SageMaker for a job's volume, and `logs.<region>.amazonaws.com` for the module's
  groups (`kms:EncryptionContext:aws:logs:arn`). The statements as they stand are the rows of
  [`terraform-live/production/data/README.md`](../../../terraform-live/production/data/README.md). Since
  release F the CLI writes an application's files to the deployment project's `shared/<app>/`, which the
  project role can rewrite (Stage 19 decision 28, `TM-32`).

### 3. Schedule, retry, alerting, and the chain layer (D28 item 5, D41)

A standalone workflow's cron lives in its YAML (EventBridge Scheduler underneath, `TriggerMode` pausing
it, one version holding the active schedule); a chain's cron lives in the Scheduler schedule that starts
its state machine (3.5), and no production workflow keeps the first form (decision 13). The service has no
dependency between workflows: a workflow starts by its cron, by a call or by nothing, `outlets` are
ignored, and the worker reaches no API, so the state machine orders the workflows (3.5) and a contract on
S3 carries data between them (3.6).

- **3.1** The failure rule `awsds-<env>-wf-app-etl-failed`, on source `aws.airflow-serverless`, detail
  types **`MWAA Serverless Workflow Run Failed`** and **`MWAA Serverless Workflow Run Timeout`** (every
  type carries the `MWAA Serverless ` prefix, read 2026-10-22, `SUP-259`), matching the workflow's exact
  ARN in `detail.workflowArn`, targets the account's `awsds-<env>-alerts` (Stage 8 decision 5). Delivery
  is documented durable, duplicates tolerated. `OR-4` fails a rule whose pattern lacks either type. A
  silent success is not covered: a sensor with `soft_fail` ends an empty-inbox run `SUCCESS` (`SUP-275`),
  so "nothing arrived" needs its own signal. A chain has its own rule (3.7), so a workflow failure inside a
  chain fires both. Since release F the module writes one rule per workflow of `var.applications`,
  `awsds-<env>-wf-<application>-<workflow>-failed`, matching the ARN up to the suffix the service
  generates (`terraform-modules/orchestration/workflows.tf`).
- **3.2** The diagnosis path: with no environment to log into, what the service reports is the whole
  operational surface: `list-workflow-runs`, `list-task-instances`, `get-task-instance` (its
  `LogStream`), the log group and the console page. A run's `RunState` lags its task instances
  (`SUP-273`), so the diagnosis reads the task instances and the alert is 3.1's rule, never a poll; a
  failed task is retried once and its attempts are listed out of order; a task's `DurationInSeconds` is
  the number to read, never the run's; a name the DNS Firewall blocks fails as `errno 16` (`SUP-272`). The
  state machine's history says which workflow failed, the workflow's APIs which task; who reads them is
  decision 11. **Closed 2026-10-25 by the user's decision, (b)**: `v0.4.5`'s planted drift (pipeline #87,
  Stage 8 verification ix), promoted by the pipeline, failed the Glue job inside
  `awsds-staging-chain-app-etl`; both failure rules fired once (06:03 and 06:04 UTC) and two
  notifications arrived. The diagnosis is #77's unplanted break of 2026-10-24 (verification vi). A Glue
  task naming an undeclared job is verification xx.
- **3.3** Lineage, handed over from [6f](stage-06f-data-governance.md) step 6.2 (2026-09-18). DataZone
  captures lineage automatically from Glue and Redshift databases added to the domain, from Spark ETL job
  runs in AWS Glue 5.0 and higher, and from anything that posts to its OpenLineage-compatible API. The
  automatic half is no blueprint setting and no Terraform declares it: each Sandbox project's `LAKEHOUSE`
  and `IAM` connections carry `glueLineageSyncEnabled: true` from creation, and its Redshift connection a
  `lineageSync` job (6f and 6h, read 2026-10-18), reaching Sandbox's data sources alone. **MWAA Serverless
  emits nothing of its own** (verification xix, 2026-10-25). A Glue 6.0 job carrying the OpenLineage
  settings posts its own events as its role, and only through a `datazone` interface endpoint in its VPC
  (Stage 18 7.1, 2026-10-19, `SUP-097`). Under release T Production could not post at all: the `Workloads`
  OU denied `datazone:*` (`DenyDataZoneEntirely`), and decision 9 kept Production without lineage.
- **3.4** The chain layer's base, per account (D41; decision 15), the module's `chains.tf`, written
  2026-10-22: the schedule group `awsds-<env>-chains`; the state machines' log group
  `/aws/vendedlogs/states/awsds-<env>-chains`, retained 90 days under the account's data key, on the
  documented `/aws/vendedlogs/` prefix, which keeps every state machine inside one CloudWatch Logs resource
  policy; `awsds-<env>-chain-exec`, trusted by `states.amazonaws.com` with `aws:SourceAccount`, with
  `airflow-serverless:StartWorkflowRun` and `GetWorkflowRun` on the account's workflows by pattern (the ARN
  carries a ten-character suffix the service appends), `kms:GenerateDataKey` and `Decrypt` on the
  workflow's key conditioned on the workflow's ARN as encryption context (the service calls them in the
  caller's session at a start and at each `GetWorkflowRun`, `SUP-258`, `SUP-264`), and the ten documented
  `logs:` delivery actions on `*`, nothing on jobs or S3; and `awsds-<env>-chain-scheduler`, trusted by
  `scheduler.amazonaws.com`, with `states:StartExecution` on `stateMachine:awsds-<env>-chain-*`. Both carry
  `awsds-<env>-app-boundary` (1.3). The base is `terraform-reference/`'s `modules/orchestration/` without
  the EMR, crawler, SNS and X-Ray grants that estate's role carries. Sandbox gets none of it: a chain exists
  where a workflow is promoted. Since release F the machine finds its workflow by name
  (`airflow-serverless:ListWorkflows`), reads the stage variables the deploy leg recorded
  (`ssm:GetParameter`), and uses the deployment project's key (`chains.tf`).
- **3.5** A chain: `aws_sfn_state_machine` `awsds-<env>-chain-<chain>`, type Standard (Express has no
  `.sync` pattern and a five-minute cap), its definition a JSONata template the module renders (decision
  14): `startWorkflowRun` through `arn:aws:states:::aws-sdk:mwaaserverless:startWorkflowRun` (verification
  xxii) with a `ClientToken` of the execution's name, the run id kept in a variable, a 60 s `Wait`,
  `getWorkflowRun`, and a `Choice` on `RunDetail.RunState`: `SUCCESS` ends the chain, `FAILED`, `TIMEOUT`
  and `STOPPED` reach a `Fail`, any other state waits again. Each call is retried three times, and the
  machine times out at 4 h, past four tasks at the service's 3600 s cap. A `Parallel` branch runs
  workflows that do not depend on each other. The schedule, `aws_scheduler_schedule`
  `awsds-<env>-chain-<chain>` in the group, is a UTC cron with `flexible_time_window` `OFF`, the machine its
  target through the Scheduler role, and its `state`, `ENABLED` or `DISABLED`, is the pause lever (6.1). A
  chain of one workflow is still a chain (decision 13). **The scheduled time**: the input `{"chain",
  "scheduledTime"}` reached the first scheduled execution (2026-10-25) with the literal
  `<aws.scheduler.scheduled-time>`, since Terraform's `jsonencode` stores the angle brackets escaped and the
  Scheduler substitutes none of it (`SUP-060`); `orchestration-v0.2.1` encodes the input from a template,
  applied in Production at 14:39 the same day, and the substitution read on 2026-10-26 at a firing a
  commit turned on, `"scheduledTime":"2026-10-26T00:42:00Z"`. No chain forwards the field to a run.
  Staging's schedules are `DISABLED` (decision 19), and Production's `DISABLED` between sittings since
  2026-10-25 (6.1). Since release F a chain starts its workflow with the application's recorded stage
  variables as `OverrideParameters` (`terraform-modules/orchestration/main.tf`), and its definition is
  `<env>/chains/definitions/<chain>.asl.json`.
- **3.6** How one workflow depends on another (D41). Inside a chain the machine's order is the dependency,
  and a data contract guards it: the producing workflow's last task, the S3 operator task of D41 item 10,
  writes a `_SUCCESS` marker under its application's prefix of the outputs bucket once its output is
  complete, and the consuming workflow's `S3KeySensor`, without `soft_fail`, fails the run when the marker
  is missing, so no chain reads a partial output and no execution role reads the lake. Between chains, or
  when an event starts a chain, the inbox `inbox/<app>/` of the account's outputs bucket, outside the
  `applications/*` prefix decision 12 locks, takes a marker the producer's `S3CreateObjectOperator` writes
  and the consumer's `S3KeySensor` reads and empties (decision 10). The bridge of decision 16 is
  `aws_s3_bucket_notification` with `eventbridge = true` on the bucket (both outputs buckets read
  `EventBridgeConfiguration` present on 2026-10-26) and the rule `awsds-<env>-inbox-<app>` on `aws.s3`
  `Object Created` under `inbox/<app>/`, whose target is the consuming chain's machine through
  `awsds-<env>-chain-events`, a role apart from the Scheduler's so that CloudTrail tells an inbox start
  from a scheduled one. MWAA Serverless is not a rule target, so the machine is the target in every form;
  a Lambda would need a network of its own; two objects start two executions, the `ClientToken`
  protecting one execution only (verification xxv). The service's own events (fifteen detail types since
  2026-06-11, the run's success `MWAA Serverless Workflow Run Succeeded`) serve 3.1, and the form "A
  succeeded" only when B reads none of A's data. The model-approval rule (5.3) gains the serving chain's
  machine as a target, through the same role, when that chain exists. No application yet consumes
  another's marker (decision 18). Since release F the module holds no events role and no bridge rule; the
  bucket notification stands (`*/data/buckets.tf`).
- **3.7** The chain's failure rule `awsds-<env>-chain-<chain>-failed`, on source `aws.states`, detail type
  `Step Functions Execution Status Change`, statuses `FAILED`, `TIMED_OUT` and `ABORTED`, to the account's
  alerts topic. `./aws/orchestration.py`'s `OR-9` reads the layer: the group, the log group, the chain
  roles, each machine with its schedule's state and its rule; it fails a chain role trusting another
  service, carrying another ceiling, or allowing an `s3:`, `glue:`, `sagemaker:`, `lakeformation:` or
  `iam:PassRole` action. **Proven 2026-10-25**: #87's planted drift fired
  `awsds-staging-chain-app-etl-failed` once, beside #77's chain rule of 2026-10-24 (verification vi).

### 4. The fallback ladder — documented, not built (INT-14)

The ladder ordered what would be tried if 1.5's apply were refused, each rung's denial wording recorded
before the next. The `awscc` apply passed (verification ii), so no rung ran.

- **4.1** Rung one, the CloudFormation wrapper: `aws_cloudformation_stack` wrapping
  `AWS::MWAAServerless::Workflow`, the same resource through a different provider path, which would tell a
  Cloud Control refusal from the boundary's.
- **4.2** Rung two, the terminal one: `CreateWorkflow`, and `UpdateWorkflow` on a later release, called by
  the deploy role from the pipeline, the CI/CD CLI's own form. Measured in the lab on 2026-10-15 under a
  project role, and on 2026-10-21 under `awsds-deploy-staging`'s ceiling, where a redeploy's
  `CreateWorkflow` answered `ConflictException` and the CLI called `UpdateWorkflow` (Stage 18 4.3). The
  workflow then lives outside Terraform's state, and `OR-1` reads it from the service. D7 chose against a
  second orchestrator while a supported path exists. Design B left the ladder on 2026-10-15 (D41): it is
  the chain layer above the workflows (3.4-3.7) and replaces nothing. Since release F every target's
  workflow is born this way, by the CLI's `deploy` in the deployment project (Stage 19 decision 6 (b)).
- **4.3** Provisioned MWAA (`aws_mwaa_environment`, `mw1.micro`) left the ladder: USD 0.29/h, about USD 212
  a month standing against the USD 50 ceiling (D12). A preventive control replaces it: `DenyProvisionedMwaa`
  (`airflow:CreateEnvironment`) on the root SCP, with its own battery probe, because the SMUS provisioning
  role's AWS-managed policy grants that action. `OR-6` is an absence check, `airflow list-environments`
  empty in every account, and the price stays in `PRICING.md` as the record of why. **Applied
  2026-10-18**: the battery's `root` row, run in Production, read `DENY-SCP` (the call authorizes before it
  validates, `SUP-279`), and `OR-6` passed in every account it read.

### 5. The model chain — registry consumed, approval gated, served through Staging (D17, D20, D28 item 6)

Stage 8 promotes containers; the other thing this environment produces is a model. The registry and its
resource policies are Stage 9 step 3's, consumed unchanged: the workflow ends at the artifact and the
pipeline registers, so registration and approval stayed `awsds-deploy-prod`'s alone. Production's
retraining ran where D17 puts it, in Production under `awsds-prod-job-exec`, submitted by the
orchestrator; Interactive-account training never produces a registered version (D21). The steps record
`app-etl`'s chain as built and run, each target training its own model (decision 22 as taken on
2026-10-24). **Step 5 and verification x are retired since 2026-11-23** (Stage 17 decision 28 (a), step
9.11): `app-etl`'s `v0.7.0` (pipeline #153) went through both targets with none of 5.1 to 5.4's jobs, and
9.11's estate removed the chain `app-etl-train` from both `chains/` slices, the group
`awsds-prod-model-app-etl` and its policy, the deploy roles' statements for the training jobs, the model
and the transform job, and the training pair of both `studio/` slices; the version
`awsds-prod-model-app-etl/1` was deleted by hand on 2026-11-23 (Stage 17's log). 5.3's rule stays: it
hears `app-ml`'s versions. Decision 22 as revised on 2026-11-17 gives the next model another shape: it is
trained once, in the application's `dev` project, and the trained model is promoted
([Stage 17](stage-17-sandbox-machine-learning.md) pass 9, `app-ml`).

- **5.1** The training step, a second workflow of `app-etl`'s manifest, `awsds-<env>-wf-app-etl-train`,
  with a chain of its own (decision 18's shape): every type inside the ceiling had a training quota of 0 in
  Staging and Production on 2026-10-22 (Stage 9 3.5), so a training task in `app-etl`'s workflow would have
  failed the Staging leg at `CreateTrainingJob` and held the application's promotion on a quota. Written
  2026-10-24, the quotas raised: `train` on AWS's XGBoost 3.0-5 by digest (decision 21,
  `*/sagemaker/training-image.tf`) under `awsds-<env>-job-exec`, then `evaluate`, a Python task writing
  `models/app-etl/<job>/evaluation.json`, SageMaker's model-quality statistics with the validation RMSE
  and the batch's row count. The training sets were what `app-etl`'s Glue job writes under `work/train/`,
  so the train chain ran after `app-etl`'s (`cron(0 7 * * ? *)` in Production): a SageMaker job reads no
  governed data (Stage 9 3.1). `OutputDataConfig` names the account's data key, documented as required for
  cross-account deployment. **The rule `treino`** in `awsds-workflows` (`d60e1ad`, `d856982c` since MR !9),
  in the promoted mode, since Stage 8 5.6 (f) reads a processing job's settings alone and its image rule
  reads `ImageUri` keys: a `SageMakerTrainingOperator` task's `config` carries `VpcConfig` with the job
  subnets and a security group, `EnableNetworkIsolation: true`, `EnableInterContainerTrafficEncryption:
  true`, `ResourceConfig.VolumeKmsKeyId` and `OutputDataConfig.KmsKeyId` (the data key), an instance type
  among `--instance-type`'s, `OutputDataConfig.S3OutputPath` under `models/<app>/` of the outputs bucket,
  every channel's `S3Uri` in that bucket, and `StoppingCondition.MaxRuntimeInSeconds`; the task sets
  `action_if_job_exists: fail` (1.3). `AlgorithmSpecification.TrainingImage` is read under `imagem`: an
  application image by digest under `--image-repository`, or AWS's repository admitted by
  `--algorithm-repository`, the image addressed through the provider's table of prebuilt images so no
  account id is written.
- **5.2** Registration and approval in the promotion pipeline, under `awsds-deploy-prod`, written
  2026-10-24: `scripts/model-chain.py register` made `CreateModelPackage` in `awsds-prod-model-app-etl`
  with `PendingManualApproval` from the newest completed `app-etl-train` job, carrying what D28 item 6 asks
  recorded: its evaluation as `ModelMetrics.ModelQuality`, and the tag, the job and its RMSE in
  `CustomerMetadataProperties`. `approve` ran `UpdateModelPackage` → `Approved` as a blocking manual job
  (`when: manual` under `rules:`, Stage 8 3.5's CE shape), rejection the same job answering `Rejected`. The
  template's `production-register` and `production-approve` followed `production-deploy`; registration was
  manual because Production's training ran outside the pipeline, started by its chain or an operator.
  `register` retired with the chain; the script approves `app-ml`'s version since Stage 17 pass 9.
- **5.3** The approval-notification rule `awsds-prod-model-approval`, in `production/sagemaker/`'s
  `registry.tf`: source `aws.sagemaker`, detail type **`SageMaker Model Package State Change`**, every
  approval flip heard (duplicates tolerated, the documented caveat), to `awsds-prod-alerts` through
  `foundation/`'s state; `OR-4` reads it `ENABLED`. Written ahead of pass 3, since nothing in it depends on
  another pass, and applied 2026-10-18 at 23:19:10Z as `awsds-infra-prod`, *"Resources: 2 added, 0
  changed, 0 destroyed"*. It fired first on 2026-10-25 at 01:28 and 01:29 UTC, on version 1's registration
  and approval, one notification each. It stays for `app-ml`'s versions.
- **5.4** Serving, by **batch transform** (decision 4). In Staging, the model Staging trained, served
  before the Production deploy step, since Staging reads nothing of Production's outputs, model archives
  included (Stage 9 decision 1, decision 22). In Production, `CreateModel` with `Containers =
  [{ModelPackageName: <approved version ARN>}]`, the documented shape, under `awsds-prod-job-exec`, and the
  same transform. `scripts/model-chain.py transform`, run by the template's `staging-model` and
  `production-transform`, failed unless every row of `work/train/batch/batch.csv` came back as one number,
  and deleted its model after. The job settings bind both calls whoever makes them (Stage 9 3.5):
  `CreateModel` carries `VpcConfig` and `EnableNetworkIsolation: true`, `CreateTransformJob` a
  `VolumeKmsKeyId`. A `CreateModel` from a package describes the package as the model's execution role and
  goes on when refused (`SUP-247`). **Run 2026-10-25**: Staging's half in `v0.4.2`'s `staging-model` (the
  model of `app-etl-train-20261025T003320`, 30 predictions, one per row); Production's in
  `production-transform`, `CreateModel` as `awsds-deploy-prod` naming `awsds-prod-model-app-etl/1`,
  network-isolated, 30 predictions; each model deleted.
- **5.5** The gate from the far side, run by the user on 2026-10-25: from Sandbox, as the reader Stage 9
  decision 10 named, `DescribeModelPackage` on `awsds-prod-model-app-etl/1` answered with the whole record,
  and `UpdateModelPackage` was refused *"because no resource-based policy allows the
  sagemaker:UpdateModelPackage action"*, Stage 9 step 3.4's proof read on a real version.

### 6. The end-to-end, and the boundary sweep

- **6.1** The scheduled end-to-end: tag → Stage 8's chain (Staging leg, gate) → the orchestration slice in
  both accounts → the schedule fires with nobody at the keyboard. **Read 2026-10-25** (verification xxiv):
  `scheduler.amazonaws.com` started the app-etl chain at 06:30:17 and the train chain at 07:00:36, both
  `SUCCEEDED`, each workflow run `ON_DEMAND`, the type a `StartWorkflowRun` gets, read with
  `get-workflow-run` (`SUP-251`); the run read `curated.trades` through the share, four `GetDataAccess` to
  `awsds-prod-job-exec`, and wrote `app_outputs.trades_notional`, the governed write being Stage 9 2.4's
  producer job; the failure rules stayed quiet; the warehouse chain, `DISABLED` through the slice, did not
  fire at 07:30. A table is read by a principal holding `DESCRIBE` on it or in CloudTrail, never by `glue
  get-table` from one holding no grant (`SUP-110`). **The pause lever** is the schedule's `state`, changed
  through the slice; no production workflow has a cron of its own (decision 13). A run needs
  `production/workloads-egress/`'s endpoints, `[E]`, so the schedules are `DISABLED` between sittings since
  2026-10-25, the user's decision, and a sitting that wants a scheduled run raises the endpoints and turns
  its schedule on by a commit.
- **6.2** The negatives from a data-science Production session, as the Data Scientist User through
  `awsds-scientist-prod`, run by the user on 2026-10-23 with the environment down: `StartWorkflowRun`,
  `ListWorkflows`, `states:StartExecution` and `scheduler:CreateSchedule` each refused *"no identity-based
  policy allows"*, the implicit deny of a set that names none of those actions (decision 11 gave the reads
  to the approver), on a workflow ARN that does not exist, which the service authorized before resolving;
  `sns:Publish` on the alerts topic the same. A persona's start or read of a Production run is refused.
  `airflow:CreateEnvironment` was refused one layer before `DenyProvisionedMwaa`, by the set's own implicit
  deny, since IAM names an SCP's explicit deny only to a principal whose identity policy allows the action
  (Lesson 20); the statement's proof stays the battery's `root` row (4.3). The role-side negative is
  `OR-3`'s reading, not an attempt (Lesson 22). The CLI's command is `mwaa-serverless`;
  `airflow-serverless` is the IAM prefix and the ARN's service, never a CLI command (*"Found invalid
  choice 'airflow-serverless'"*). The commands, `<Production>` being the account id the laptop's config
  carries:

  ```bash
  aws mwaa-serverless start-workflow-run --workflow-arn "arn:aws:airflow-serverless:us-west-2:<Production>:workflow/awsds-prod-wf-app-etl-0000000000" --profile awsds-scientist-prod --region us-west-2
  aws mwaa-serverless list-workflows --profile awsds-scientist-prod --region us-west-2
  aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-app-etl" --profile awsds-scientist-prod --region us-west-2
  aws scheduler create-schedule --name awsds-canary-probe --schedule-expression 'rate(1 day)' --flexible-time-window Mode=OFF --target '{"Arn":"arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-app-etl","RoleArn":"arn:aws:iam::<Production>:role/awsds-prod-chain-scheduler"}' --profile awsds-scientist-prod --region us-west-2
  aws mwaa create-environment --name awsds-canary-probe --dag-s3-path dags --execution-role-arn "arn:aws:iam::<Production>:role/awsds-prod-job-exec" --source-bucket-arn arn:aws:s3:::awsds-prod-outputs --network-configuration SecurityGroupIds=sg-00000000000000000,SubnetIds=subnet-00000000000000000,subnet-00000000000000001 --profile awsds-scientist-prod --region us-west-2
  aws sns publish --topic-arn "arn:aws:sns:us-west-2:<Production>:awsds-prod-alerts" --message probe --profile awsds-scientist-prod --region us-west-2
  ```
- **6.3** The run-history disposition, written 2026-10-24 from Staging's teardown (Lesson 4): a run's
  history lives in the service against the workflow, and a machine's executions against the machine.
  Release T's workflow and chain log groups were the module's, inside the `[E]` slice, and a destroy
  deleted them with the runs and the executions, while the task logs survive in `sagemaker/`'s `[P]`
  groups at 30 days and a leg's artifacts for a year. Since release F the chains are `[P]`, and a CLI-made
  workflow logs to the service's group, which outlives the workflow (`SUP-254`).

---

## Decisions due while executing

Every decision is taken: 6, 7, 10 and 13 to 18 by 2026-10-16; 1 to 5, 8, 9, 11, 12, 19 and 20 on
2026-10-22; 21 and 22 on 2026-10-24, and 22 was revised on 2026-11-17. Each entry says where release F
changed it.

1. **The definitions home** (2.4). Taken by the user 2026-10-22, revised: a deploy to Staging and
   Production reproduces the CI/CD CLI's mechanism, the bundle being the one promoted artifact. The bundle
   stays intact in `awsds-prod-releases/<app>/<tag>/` (Stage 8 decision 20), checked by its SHA256 in each
   leg; each leg extracts it into **`awsds-<env>-outputs/applications/<app>/<tag>/`** with the bundle's
   tree (`workflows/<name>.yaml`, `code/`, `src/`, `glue/`), the prefix named for the whole content rather
   than `workflows/`; the rendered YAML is the only file that differs from the bundle, which
   `MANIFEST.sha256` shows; and 1.1's `VersionId` pin holds. The bucket is versioned, CMK-protected and
   perimeter-branched, and the perimeter passed both the copy and the saver's read (verification iv).
   Amended 2026-11-11 by Stage 19 decision 19 (c): the stored bundle is the pipeline's `bundle` job's, and
   Staging's leg runs it first. Release T's: since release F an application's files are the deployment
   project's `shared/<app>/`.
2. **The encryption configuration** (1.1). Taken by the user 2026-10-22, as recommended:
   **`CUSTOMER_MANAGED_KEY` with each account's data key** (`alias/awsds-prod-data`,
   `alias/awsds-staging-data`), D31's argument: what the approvers cannot decrypt stays expressible.
   Neither key delegates to IAM, so each policy names the calls the service makes in its caller's session
   (Stage 18 4.2 and 0.4): the saver's at creation (`CreateGrant` for the service, `GenerateDataKey`,
   `Decrypt`) and the starter's and reader's at each start and `GetWorkflowRun` (`GenerateDataKey`,
   `Decrypt`), so the deploy role (1.5) and the chain role (3.4) are named, and CloudWatch Logs for the
   encrypted groups. `EncryptionConfiguration` is create-only in `AWS::MWAAServerless::Workflow`, so a
   fallback to `AWS_MANAGED_KEY` replaces the workflow: a new ARN, no run history. The module took the
   choice as `workflow_encryption`, default `CUSTOMER_MANAGED_KEY`. **Read 2026-10-23 in Staging** (Stage 8
   3.8's by-hand leg): two `CreateGrant` and three `GenerateDataKey` in the saver's session at
   `CreateWorkflow` with the context `aws:airflow-serverless:workflow-arn`; `awsds-staging-chain-exec`'s
   `GenerateDataKey` and `Decrypt` at the chain's start, the same context; then the worker's own
   `Decrypt`, session `awsds-staging-wf-app-etl/AmazonMWAAServerless` with no `invokedBy`, the execution
   role's direct grant exercised on the data key. Since release F a workflow is encrypted with its
   deployment project's key (`chains.tf`'s `UseTheProjectKeyForThoseWorkflows`).
3. **The endpoint set's AZs** (1.2). Taken by the user 2026-10-22, as recommended: **single-AZ, like every
   other endpoint set in the estate**. 6i's workers landed in both AZs and reached Sandbox's single-AZ
   endpoints, and the module places every interface endpoint in one subnet, so a per-AZ split would be a
   module change made for a reading that shows an endpoint refused from the second AZ; none has
   (verification xvi). Stage 9's job sets carry `logs` and `kms`, so the decision concerns those sets' AZ.
4. **The serving mechanism** (5.4). Taken by the user 2026-10-22, as recommended: **batch transform**, idle
   cost zero and VPC-capable. Serverless inference is documented as supporting no VPC configuration, and
   `DenySageMakerServerlessInference` refuses it in Staging and Production (Stage 9 step 3.7, applied
   2026-10-18); a standing real-time endpoint is declined on D12's arithmetic, its idle instance-hours.
5. **The slice's layer** (6.3). Taken by the user 2026-10-22, as recommended: **`[E]`**, the schedule
   existing only while the slice is applied, a session property under D11. A scheduled run also needs
   `production/workloads-egress/`'s `[E]` endpoints, so a schedule that outlived the session would start
   runs that fail on the missing endpoints: the layer followed the endpoints'. Since release F the chains
   are `[P]` (`<env>/chains/`), their schedules `DISABLED` between sittings (6.1).
6. **How one definition reaches two accounts** (1.1, 2.4). Taken by the user 2026-10-15, as recommended:
   **render per environment, each copy in its own account**. The definition names per-account things (the
   job role, the subnets and security group, the data key, the prefixes), and one YAML cannot name both.
   The release job rendered the release's YAML with the account's values, read from the slices that own
   them before the `orchestration/` slice applied, never from a SMUS project's. The render is a
   translation, not a value per variable (`houseprice-etl`'s YAML and the CLI's 1.0.9 code, read
   2026-10-15): one `{proj.connection.default.s3_shared.s3Uri}` names the code, the input and the output;
   the names DataZone generates for a project (the Glue network connections, the log prefix, the
   `AmazonDataZoneProject` tag) have no counterpart; a Glue task drops its creation arguments, the job
   being the application slice's (D41 item 9); and an `{env.VAR}` becomes the account's literal or stays a
   `{{ params.VAR }}` the machine fills. So the application keeps a fixed layout under the project's
   `s3Uri`, one prefix per class, the render holds the table that maps each class and each variable to its
   place in the account (below), and the promoted lint refuses a `{proj.*}` the table does not know. Each
   copy is written by its account's deploy role, so a failed Staging leg leaves Production untouched and
   Staging reads nothing of Production's outputs (Stage 9 decision 1). The alternative, every copy in
   Production's bucket read by Staging through a grant, would have written into Production before the gate
   and needed a new `INT` row. `OR-5` read each account's definitions in its own bucket. Amended
   2026-11-11 by Stage 19 decision 19 (c): the CLI resolves a project's values in `dev` alone. Retired with
   release T's path: `scripts/render-workflow.py` no longer exists (Stage 19 step 4.11).
7. **Where a promoted processing job's dependencies come from** (2.3). Taken by the user 2026-10-15 (D41
   item 7), **as the alternative**: the application image carries the dependencies alone, built from the
   lock with no project, and the code is the job's input in every stage (D28 class 2d), the CLI copying
   `src/` into the project's storage and release T's release job writing it under the release's prefix,
   kept by decision 12's statement and checked by Stage 8 5.6's rule (h). The recommendation had been the
   job's own image, by digest, since the processing API pins no version on an input and an image digest is
   the one pin it honours. The image is built on the release tag alone, so an iteration in `dev` runs the
   last released image and a change of the lock first runs in Staging's leg (Stage 19 decision 19 (c),
   2026-11-11). The release's prefix is `src/`, the application folder's name (the user, 2026-10-16), so
   that `code/` names the worker's code package alone. The image pull is the cost to watch: about 7 of a
   processing task's 13 minutes in 6i.
8. **The container step: a SageMaker processing job or an ECS task** (1.3, 2.1). Taken by the user
   2026-10-22, as recommended: **the processing job**, the shape 6i measured. The job role's trust stays
   `sagemaker.amazonaws.com` and `glue.amazonaws.com`, the job settings bind it (Stage 9 3.5), the service
   pulls its image, and no `ecs` endpoint or task definition exists; the module grants no `ecs:` action and
   the application ceiling admits none. An ECS task comes back only for a workload a processing job cannot
   serve.
9. **Lineage from Production** (3.3). Taken by the user 2026-10-22, as recommended: **none for now**, the
   reading taken in Sandbox, since a Production event needed a carve-out from `DenyDataZoneEntirely` that
   belonged with 6f's decision on publishing Production's outputs through the lake. Changed under
   [Stage 19](stage-19-smus-native-data-product.md) decision 6 (b): `DenyDataZoneEntirely` excepts the
   deployment project's role (Stage 19 decision 13 (b),
   [`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md)), and the job's OpenLineage
   settings stay on in the targets, posting through the `datazone` endpoint Stage 19 4.4 adds (its decision
   10, amended 2026-10-31).
10. **A file-triggered workflow's own data permissions** (1.3). Taken by the user 2026-10-16, as
    recommended: **`ListBucket`, `GetObject` and `DeleteObject` on its own inbox prefix, outside the
    lake**, the shape 6i's Sandbox-only workflow used. Since D41 item 10 the execution role writes S3
    outside the lake anyway (the result file and the markers), so a Glue step that only empties an inbox
    would add a job and keep no permission that matters off the role.
11. **Who reads a run's status** (3.2, 6.2). Taken by the user 2026-10-22, as recommended:
    **`DeploymentManagerAccess` gains the `airflow-serverless:` reads** (`ListWorkflows`, `GetWorkflow`,
    `ListWorkflowRuns`, `GetWorkflowRun`, `ListTaskInstances`, `GetTaskInstance`) on `*`, beside its
    `states:` and `scheduler:` reads (`ReadOrchestrationExecutionStatus`): the person who approves a
    promotion reads why its run failed, which answers open question 2's second part. The service decrypts
    in the reader's session at each `GetWorkflowRun` (`SUP-264`), while the set's `DenyDataReadPaths`
    denied `kms:Decrypt` on `*`, so the grant took three statements: `kms:Decrypt` allowed when
    `kms:EncryptionContext:aws:airflow-serverless:workflow-arn` is present, `DenyDataReadPaths`' `Decrypt`
    narrowed to requests without that key, and each data key's policy naming the set's role. The carve-out
    reaches only what the workflow service encrypts, never an S3 object, whose context is the bucket's ARN,
    so D31's line, the approvers decrypt no output, holds. Approved by the user 2026-10-22 (*"Pode aprovar
    a exceção, conforme a recomendação."*) and written in `identity/sso/`'s `deployment_manager` (PR #244,
    `b35aae36`): `ReadWorkflowRunStatus`, `DecryptWhatTheWorkflowServiceEncrypts`,
    `DenyDecryptOutsideTheWorkflowService`, and `DenyDataReadPaths` without `kms:Decrypt`, provisioned in
    Sandbox, Staging and Production. **Read 2026-10-26** in Staging's trail: `GetWorkflowRun` decrypts, each
    poll paired with a `Decrypt` the same second, `invokedBy airflow-serverless.amazonaws.com`, under the
    workflow-ARN context; `GetWorkflow` and `ListWorkflowRuns` decrypt nothing; `GetTaskInstance` unread.
    The allow is narrowed by `kms:ViaService` = `airflow-serverless.<region>.amazonaws.com` (the user's
    option A, 2026-10-26), in the set and in both data keys' `AllowTheDeploymentManagerToReadWorkflowRuns`,
    applied 16:15 to 16:19 UTC; the Deployment Manager's `GetWorkflowRun` answered `SUCCESS` in Production
    the same day and in Staging on 2026-11-15, on `v0.4.7`'s run. `GetTaskInstance`, and `GetWorkflowRun`
    on a workflow the CI/CD CLI made under the deployment project's key, are in
    [`promotion.md`](../runbooks/promotion.md) §N.5, *A Deployment Manager's read in a trail window*.
12. **Where a Glue job's script lives, and who may write it** (1.3, 2.4; D28 class 2c). Taken by the user
    2026-10-22, as recommended, on decision 1's prefix: **the scripts under
    `applications/<app>/<tag>/glue/`, and a bucket-policy statement denying `PutObject` and `DeleteObject`
    on `applications/*` to every principal but the release's role and the account's
    `InfrastructureAccess`**, whose by-hand apply is Stage 8 3.8's parity proof. Glue reads a job's
    `ScriptLocation`, and every file its arguments name, from S3 when each run starts and pins no version,
    and its dependencies travel as wheels beside the script, since a PyPI name needs a route no job subnet
    has; `awsds-prod-job-exec` holds read and write on the outputs bucket (Stage 9 3.1), so without the deny
    the role that runs a script could rewrite it. The same statement serves decision 7 (`src/`) and keeps
    every definition and code package out of reach of the roles that run them; the alternative, a release
    bucket written by the deploy role alone, gives the same separation at the cost of a second bucket and
    its key policy. D41 fixes the owner: the application slice declares the job in the targets and the
    workflow's role holds no `glue:CreateJob`; in the `dev` project the operator creates and updates it
    (`update_config: true`, the whole `Command` in `create_job_kwargs`, the user, 2026-10-16), and
    `sandbox/workflows/` grants the `glue:GetJob` on a name not yet taken that the blueprint's policy
    refuses, narrowed to `<app>-<project id>` (applied 2026-10-16, 6i's log). The deny stands on both
    outputs buckets (`*/data/buckets.tf`, verification xxi), over a tree release F no longer writes (Stage
    19 decision 28).
13. **Whether every production workflow is started by a state machine** (3.5, 6.1). Taken by the user
    2026-10-15, as recommended: **yes, a chain of one included**. Every workflow carries `TriggerMode`
    `manual_only`, the cron lives in the Scheduler schedule, the pause is the schedule's `state`, and one
    mechanism answers 3.2's diagnosis and 6.1's proof, where a YAML `schedule` for a standalone workflow
    would make two mechanisms to read and to pause. The copy promoted carries no `schedule`, and the lint
    refuses one. It holds since release F: `production/chains/main.tf` starts each workflow from its own
    chain, and `OR-1` fails a workflow with a cron of its own.
14. **Where a chain's definition lives** (3.5). Taken by the user 2026-10-15, as recommended: **in the
    slice, `terraform-live/<env>/orchestration/chains/<chain>.asl.json`**, its cron in the slice's `chains`
    variable, since a chain names several applications' workflows and belongs to none of them. Since
    release F the file is `terraform-live/<env>/chains/definitions/<chain>.asl.json`.
15. **The chain layer's base slice** (3.4). Taken by the user 2026-10-15, as recommended: **the same `[E]`
    `orchestration/` slice**, since the group, the log group and the roles meter nothing and are recreated
    with the workflows. Since release F the base lives with the chains in the `[P]` `<env>/chains/` (Stage
    19 step 4.11).
16. **The bridge from an inbox write to a chain** (3.6). Taken by the user 2026-10-15, as recommended: **an
    EventBridge rule whose target is the consuming chain's state machine**, with the bucket's notification
    to EventBridge on; a Lambda calling `StartWorkflowRun` would need a network of its own in
    `VPC-Workloads` and a role, for the call the machine makes. Since release F the module holds no bridge
    rule; the notification stands on both outputs buckets.
17. **Staging's home for a workflow's objects** (2.4, 3.6; decision 6). Taken by the user 2026-10-15, as
    recommended: **`awsds-staging-outputs`** in `staging/data/`, Stage 9 1.1's `s3-bucket` call under
    `alias/awsds-staging-data`: versioned, the perimeter on Staging's `[P]` gateway endpoint, decision 12's
    statement, the notification to EventBridge, and the deploy and execution roles in the key policy, so
    the Staging leg runs under the statements Production runs under (D20). An S3 event reaches only the bus
    of the bucket's own account, so the inbox the bridge reads must be in Staging. Prefixes of
    `awsds-staging-data` would have put decision 12's statement on the bucket the sample seed (Stage 9 4.4)
    rewrites.
18. **The second workflow the chain proofs need** (3.5, 3.6, verification xxv). Taken by the user
    2026-10-16, **as the alternative**: wait for a second application rather than add
    `awsds-<env>-wf-app-etl-check` to `app-etl`'s manifest (an `S3KeySensor` on `app-etl`'s `_SUCCESS`
    marker and an S3 operator task). The chain's order and xxv moved 2026-11-23 to
    [`promotion.md`](../runbooks/promotion.md) §N.5, *An application whose chain consumes another's
    marker*: the applications R2 deployed consume no other's marker.
19. **Staging's schedule, and how the Staging leg starts a chain** (3.5, 6.1; Stage 8 step 3.3). Taken by
    the user 2026-10-22, as recommended: **the schedule `DISABLED` in Staging, the leg starting the chain's
    machine itself**: `states:StartExecution`, then `DescribeExecution` until it ends and
    `GetExecutionHistory` on a failure. The leg then tests the layer Production runs, the machine starting
    and polling the workflow as `awsds-staging-chain-exec`, and the deploy role gains three `states:`
    actions in Staging alone; a direct `StartWorkflowRun` from the leg would skip the machine and give the
    deploy role the workflow's start and key calls, a wider grant that tests less. Read 2026-10-23 in
    Staging: the schedule `DISABLED` on `cron(30 6 * * ? *)` UTC in `awsds-staging-chains`; the workflow
    `READY`, `manual_only`, at the release's `VersionId`, `CUSTOMER_MANAGED_KEY`, on two subnets in two AZs
    with the workers' group. It holds since release F (`staging/chains/main.tf`).
20. **The render's tool and the names it maps** (2.4, decision 6). The table below maps every value of
    `examples/app-etl/workflows/app-etl.yaml` the CLI resolves from a project. Taken by the user 2026-10-22,
    as recommended: (a) the Glue job `app-etl-{proj.id}` becomes **`awsds-<env>-app-etl`**, conventions
    §6's `<project>-<env>-<component>`, the name `<env>/app/app-etl/` declared and the execution role's
    `glue:` grant named. (b) and (c) follow Stage 9 decision 12 (a): the Glue task's `create_job_kwargs`
    drops with its two `datazone-glue-network-connection-*` connections and its log prefix, the application
    slice declaring the job on `glue_connection_name`, an output of `*/sagemaker/`, with no connection or
    group of its own, since an `[E]` group would break Stage 9 9.1's group-to-group `5439` rule at every
    teardown; and the processing job's `{env.PROJECT_SG}` becomes `job_security_group_id` of
    `*/sagemaker/`, the account's one job group for its Glue and SageMaker jobs. (d) The input,
    `{s3Uri}app-etl/inbox/`, becomes `s3://awsds-<env>-outputs/inbox/app-etl/`, 3.6's inbox, which the
    release job seeded from the bundle's `samples/` as the CLI does in `dev`: an explicit exception to Stage
    9 decision 3's rule that Staging holds no seeded or synthetic content, since the samples are `app-etl`'s
    own test input, a template with no producer, and a real application names its governed source in its
    release. (e) The tool, **`scripts/render-workflow.py`** in this repository, which the deploy jobs
    cloned (Stage 8 decision 2), reading each value from the state of the slice that owns it through the
    deploy role's `state_read_keys`, the table at its head. Retired with the render (decision 6).
21. **The model `app-etl-train` trains and serves** (5.1, 5.4). Taken by the user 2026-10-24, as
    recommended: **AWS's built-in XGBoost, version 3.0-5**, which trains and serves the batch transform
    from one image with no serving code of ours, pinned by digest, the lint admitting AWS's
    `sagemaker-xgboost` repository beside the application's; the application's own image would have needed
    a training entrypoint and a serving HTTP server of ours. The image serves `app-ml`'s model since Stage
    17 step 9.2 (`*/sagemaker/training-image.tf`).
22. **How Staging tests a model** (5.4). Taken by the user 2026-10-24, as recommended: **Staging retrains**
    from the governed data its share reads and serves its own model by a batch transform, since Stage 9
    decision 1 keeps Production's model archives out of its reach; Production trains, the pipeline
    registers `PendingManualApproval`, the manual gate approves and the transform serves the approved
    version. **Revised by the user on 2026-11-17 at 01:28 UTC**, in the message that took
    [Stage 17](stage-17-sandbox-machine-learning.md) decision 21 as (b), on the premise that every
    environment reads the governed data (*"hoje sabemos que todos os ambientes têm acesso aos dados
    governados, logo faz sentido treinar o modelo e promover para produção o modelo treinado"*): **a model
    is trained once, in the application's `dev` project in Sandbox, and the trained model is promoted**. A
    release's bundle carries the archive, a task registers it in each target's own group, Staging serves and
    scores the archive Production will serve, and Production serves it once a deployment manager approved
    its version; no target trains. The bundle that carries the model is the shape of the CI/CD CLI's
    `ml/training` and `ml/deployment` examples, and the brief names ML models among the artifacts a data
    scientist promotes ([`objectives.md`](../objectives.md)); a version in each target's registry and its
    approval are this estate's (Stage 17 decision 16). Stage 9 decision 1 stands, a model crossing
    environments as a release artifact. The premise holds with limits, read the same day: every consumer
    account reads the lake's `public` and `internal` tables through one share, a `restricted` or
    `personal` table reaches a principal by an explicit grant alone, and a Sandbox project reads a governed
    table once a subscription is fulfilled for it (Stage 17 decision 21). `app-etl`'s chain kept the shape
    of 2026-10-24 until it retired after `app-ml`'s first release (Stage 17 decision 28 (a), step 9.11).

### Decision 6's render table

Written 2026-10-22 against `examples/app-etl/workflows/app-etl.yaml` and its manifest, and retired with
the render at release F. The `dev` column is what the CLI resolves; the deployment column is what the
release job wrote, and the promoted lint refused any `{proj.*}`, `{env.*}` or `{domain.*}` left in it
(2.3).

| In the repository's YAML | `dev` | Staging, Production |
|---|---|---|
| `{proj.connection.default.s3_shared.s3Uri}app-etl/glue/` | the project's shared prefix | `s3://awsds-<env>-outputs/applications/app-etl/<tag>/glue/` (decisions 1 and 12) |
| `...app-etl/src/`, the processing job's code input | the same | `.../applications/app-etl/<tag>/src/` (decision 7) |
| the YAML itself, and the worker's `Code` package | `app-etl/workflows/`; `shared/operatorFiles/` | `.../applications/app-etl/<tag>/workflows/app-etl.yaml`, the one file rendered, and `.../code/app-etl.zip`, each pinned by `VersionId` (1.1) |
| `...app-etl/inbox/`, the input | `samples/`, copied by the CLI | `s3://awsds-<env>-outputs/inbox/app-etl/`, seeded from `samples/`, an exception for the template (decision 20 d) |
| `...app-etl/work/glue/`, `...app-etl/work/job/` | the same | `s3://awsds-<env>-outputs/app-etl/work/glue/` and `.../work/job/` |
| `...app-etl/outbox/report.json` | the same | `s3://awsds-<env>-outputs/app-etl/outbox/report.json` |
| `{proj.iam_role_arn}`, the processing job's `RoleArn` | the project role | `awsds-<env>-job-exec` (Stage 8 2.5) |
| `job_name: app-etl-{proj.id}` | `app-etl-<project id>` | `awsds-<env>-app-etl` (decision 20 a) |
| the Glue task's `job_desc`, `script_location`, `iam_role_arn`, `update_config`, `create_job_kwargs` | read by the operator, which creates the job | dropped: the application slice declares the job on `glue_connection_name` of `*/sagemaker/` (D41 item 9, Stage 9 decision 12 (a)) |
| the processing job's tag `AmazonDataZoneProject: {proj.id}` | the project id | dropped: no project in a deployment target (D41 item 2) |
| `{env.JOB_IMAGE_URI}` | the stage variable | the image by digest the release built (Stage 8 2.5) |
| `{env.SUBNET_AZ1}`, `{env.SUBNET_AZ2}` | Sandbox's private subnets | the account's private subnets by zone id, from `foundation/` or `workloads/` |
| `{env.PROJECT_SG}` | the project's group | `job_security_group_id` of `*/sagemaker/` (Stage 9 decision 12 (a)) |
| `{env.PROJECT_KEY_ARN}` | the project key | the account data key, `alias/awsds-<env>-data` (decision 2) |
| `{domain.region}` | the domain's Region | the account's Region |

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Moved to [6i](stage-06i-sandbox-orchestration.md) (its verification i). The toggle half is answered: nothing enables the surface (6d step 4.1), and the OnDemand blueprint stays off | 0.4 |
| ii | Does `awscc_mwaaserverless_workflow` apply under a deploy role's boundary (INT-14), in Staging first, and if not, which rung of step 4, on which wording? **Yes in both accounts, 2026-10-24**: pipeline #68's retried `staging-deploy` applied the slice as `awsds-deploy-staging`, 7 added, once `TagTheWorkflowsAtCreation` granted the workflow's tag-on-create, a check inside `CreateWorkflow` that no trail shows (`SUP-261`); #71's `production-deploy` applied it as `awsds-deploy-prod`, the workflow created in 5 s. The by-hand leg under `InfrastructureAccess` (Stage 8 3.8, 2026-10-23) created it in 7 s among 21 resources, and 1.5's replay found the two calls the grant lacked | 1.5 |
| iii | Does `AWSServiceRoleForAmazonMWAAServerless` appear at the first `CreateWorkflow`, absent in 0.3, present and enumerated afterwards (Lesson 17)? **Yes in both accounts.** Absent in Production and Staging on 2026-10-18. Staging's was created at 2026-10-19T20:09:32Z by Stage 18's first CLI `CreateWorkflow` (`app_etl_deploy_staging_app_etl`), `airflow-serverless.amazonaws.com` calling `CreateServiceLinkedRole` in the deploying `InfrastructureAccess` session (`SUP-260`), and its first act was the worker's network interface in `awsds-staging-private-usw2-az1`. Production's was created at 2026-10-24T21:33:58Z in `awsds-deploy-prod`'s session, at pipeline #71's first `CreateWorkflow`. **Enumerated 2026-10-20** as `awsds-infra-staging`: path `/aws-service-role/airflow-serverless.amazonaws.com/`; trust `airflow-serverless.amazonaws.com` alone (`sts:AssumeRole`, no condition); no boundary, tag or inline policy; one attached policy, `AmazonMWAAServerlessServiceRolePolicy`, version `v1` of 2025-11-15: one statement on `*` with no condition and eleven `ec2:` actions, `AttachNetworkInterface`, `CreateNetworkInterface`, `CreateNetworkInterfacePermission`, `DeleteNetworkInterface`, `DeleteNetworkInterfacePermission`, `DescribeDhcpOptions`, `DescribeNetworkInterfaces`, `DescribeSecurityGroups`, `DescribeSubnets`, `DescribeVpcs`, `DetachNetworkInterface` | 0.3, 1.5, 1.6 |
| iv | Does the release job's copy pass the outputs bucket's perimeter through 2.4's principal branch, and does the saver's definition read, made in the deploy role's session at save time, pass it, in each account's bucket (decisions 6, 17)? **Yes in both accounts, 2026-10-24**: pipeline #71's release jobs wrote and read back each account's tree from the deploy runner, and each deploy role's save created or updated its workflow on those objects, `READY` | 1.5, 2.4 |
| v | Moved to xxiv: decision 13 starts every production workflow from a chain, so the unattended run and the pause are the schedule's | 6.1 |
| vi | Does a broken step fire the failure rule, does the rule's `detail.workflowArn` match the run's event (3.1), and is the failure diagnosable from the service APIs alone? **Yes to all three, 2026-10-24**, on an unplanted break: `v0.4.1`'s train chain failed at `evaluate` in Staging, whose template met the training task's XCom as JSON text (`SUP-277`, fixed in `v0.4.2`); `awsds-staging-wf-app-etl-train-failed` and `awsds-staging-chain-app-etl-train-failed` each fired once, `awsds-staging-alerts` delivering two notifications; the cause read from the machine's `cause`, `list-task-instances`, `get-task-instance`'s `LogStream` and the workflow's log group, read before the teardown deleted it (6.3) | 3.1, 3.2 |
| vii | Which app-etl steps fit inside the **60-minute task cap**, a processing task's provisioning, image pull and teardown counted (about 13 minutes in 6i), and what of a step that does not? **Every step fits, 2026-10-25**, on Production's scheduled runs: the longest task, `process`, took 487 s with its processing job at 323 s from creation to end, `transform` 118 s, `train` 219 s; nothing needs fire-and-poll or a split at this data size. A job past about 45 minutes does not fit one task as a waiting operator | 2.2 |
| viii | What did the Python→YAML converter warn about or drop? **No subject**: the workflows are authored in YAML in the application repository (D41), and the converter never ran | 2.2 |
| ix | Do both execution roles read back with no lake S3, no `GetDataAccess`, `awsds-<env>-app-boundary` attached, and `NetworkConfiguration` set and private (`OR-3`)? **Yes in both accounts, 2026-10-25**: Production's three per-workflow roles at 07:16 and Staging's two at 23:21 UTC, with `v0.4.6`'s slices up, bounded, trusted by `airflow-serverless.amazonaws.com` alone, with no lake reach; each workflow on two subnets in two AZs with no default route and one group | 1.3, 6.2 |
| x | Does the model chain hold end to end: registration only under `awsds-deploy-prod`, the training `OutputDataConfig` carrying the CMK, the approved version served in Staging before Production? **Yes, 2026-10-25**: the version registered and approved under `awsds-deploy-prod` alone (CloudTrail's `CreateModelPackage` and `UpdateModelPackage`), both training jobs' output and volume under their account's data key, and Staging serving its own retrained model (decision 22) before Production's gate, Production serving the approved version after it. **Retired 2026-11-23** with step 5 (Stage 17 step 9.11) | 5.1-5.4 |
| xi | Does the lint reject a portal-scoped, non-ECR-URI or oversized definition, and a code package whose `python_callable` does not import offline? **Yes, 2026-10-25.** Offline at `d856982c`: four portal-scoped rendered definitions refused under `projeto`, an image by tag and a Docker Hub name under `imagem`, a definition past 50 KB under `limites` in both modes, and `build-task-code`'s import line failing with `ModuleNotFoundError` on a zip whose module imports what it lacks, the untouched zip passing. In CI: the branch `xi-portal-scoped`'s pipeline #101, its `test` red on `projeto` at line 42 of `workflows/app-etl.yaml` after ruff and the tests passed, nothing merged | 2.3 |
| xii | How many workflow versions exist against the 50-version quota after the stage's redeploys, and is the run-history disposition written before the first `make down` (Lesson 4)? **Read 2026-10-24 and 2026-10-25**: Staging's workflow reached version 2 before the user's `make down ENV=staging` deleted it with its runs; Production's three workflows read 2, 1 and 1 of 50 (`OR-7`); the disposition is 6.3's. A workflow's 50th version is Stage 8 xxiii's question, in [`promotion.md`](../runbooks/promotion.md) §N.5 | 1.6, 6.3 |
| xiii | Is `airflow list-environments` empty in every account, and does `airflow:CreateEnvironment` deny from a Production session (`OR-6`, `DenyProvisionedMwaa`)? **Yes, 2026-10-18**, for the infrastructure user: `OR-6` read no environment in any account with a profile (Management, Log Archive and Audit hold none and were not read), and the battery's `root` row in Production read `DENY-SCP` naming the baseline. 6.2's data-science session (2026-10-23) was refused by the set's own policy first, `DenyProvisionedMwaa` one layer behind it | 4.3, 6.2 |
| xiv | Does the private-routing NACL the guide describes work with the endpoints in front of it, or does its outbound deny-all break them? **Not copied, 2026-10-25**: `VPC-Workloads`' subnets and Staging's carry each VPC's default ACL, rule 100 allowing everything in and out, since the `vpc` module declares no network ACL (its step 2.3's decision: the control is the security groups); the workers reached the interface endpoints through it in every run from 2026-10-23 to 2026-10-25. Whether the guide's outbound deny-all breaks the endpoints stays unmeasured, and nothing here needs it | 1.2 |
| xv | Moved to [6i](stage-06i-sandbox-orchestration.md) (its verifications viii-x): the vendored package, the reach for PyPI and the task's identity are measured on Sandbox's private shape and consumed here. A processing job's vendored folder is its verification xvi, answered 2026-10-11 | 2.1, 2.3 |
| xvi | Do the workers in `VPC-Workloads` reach its single-AZ endpoints from both AZs, do their metrics arrive with no `monitoring` endpoint, read on the receiving side (Lesson 55), and does a worker's preparation succeed with no `ecr.api` or `ecr.dkr` endpoint? **Read 2026-10-23 in Staging and 2026-10-25 in Production**: the task hosts sat in both AZs' subnets, the AZ2 host's SageMaker and Glue calls going through the single-AZ endpoints in `usw2-az1`, and the worker's preparation and the processing job on the release's image succeeded with no `ecr.*` endpoint, SageMaker pulling the image. The logs arrive (`IncomingLogEvents` on each workflow's group), and no MWAA Serverless or Airflow metric namespace exists in Production, Staging or Sandbox (`SUP-262`): whether the service publishes metrics at all needs a `monitoring` endpoint as the positive control. **The metrics clause moved 2026-11-23** to [`promotion.md`](../runbooks/promotion.md) §N.5, *A `monitoring` endpoint* | 1.2 |
| xvii | Does the deploy role's save read the definition and the code package in its own session, and does a run need the execution role to read them again? **Yes, and no, 2026-10-25**: at each save `awsds-deploy-prod` (and `awsds-deploy-staging` in Staging) made the key calls `airflow-serverless.amazonaws.com` invoked under the workflow's ARN, a `CreateGrant` naming the service as grantee included, and an S3-forwarded `Decrypt` in the same session; at run time the execution role made no S3-forwarded `Decrypt` of the definition or the code, its `s3:GetObject` on them reads `implicitDeny` in the simulator, and the runs succeeded: the service reads them under the save's grant | 1.3, 1.5 |
| xviii | Does a `Create*Job` from the execution role without one of the five job settings fail, naming the policy Stage 9 decision 9 chose? **Not readable by the simulator, 2026-10-25**: `sagemaker:CreateProcessingJob` as `awsds-prod-wf-app-etl` reads `explicitDeny` by the organization with every setting in the context when a `processing-job/` ARN is the resource, and `AllowedByOrganizations` true with `*`; the infrastructure user's own role reads the same, whose real calls pass, so the artifact is the instrument's (Lesson 30) and the reading stays a real job's. **Moved 2026-11-23** to [`promotion.md`](../runbooks/promotion.md) §N.5, *No step provokes them yet*, the caller being the deployment project's role since Stage 19 item 31 | 1.3 |
| xix | What does the domain's `list-lineage-events` hold after a Sandbox workflow run, read twice with a delay between? **Read 2026-10-25, twice** (19:32 and 19:35 UTC): 44 events, the same ids both times, every one from Stage 18's Staging Glue job of 2026-10-19 and 2026-10-21, which carried the OpenLineage settings; none from the `test` project's nine workflow runs of 2026-10-24 and 25, whose Glue job and processing tasks carry none: the service emits nothing of its own, and a job posts only what it is configured to post | 3.3 |
| xx | Does a `GlueJobOperator` task start a job the application slice declared, with `GetJob` in the execution role's grant, and does an undeclared name fail rather than create a job? **Yes, both halves.** 2026-10-24: the chains' Glue tasks started `awsds-staging-app-etl` and `awsds-prod-app-etl`, both runs `SUCCEEDED`. No gate compares a task's `job_name` with the slice's job (read 2026-10-27 and 2026-10-28), and the simulator read `glue:GetJob` and `glue:CreateJob` `implicitDeny` on an undeclared name. 2026-11-15: `v0.4.8`'s pipeline #120, the undeclared name passing every gate to `staging-test`, `transform` refused at `GetJob` in 14 s, no `CreateJob` in the trail, both failure rules and two notifications fired, Production untouched | 1.3 |
| xxi | Under decision 12's statement, is a write to `applications/` refused to `awsds-prod-job-exec` by the bucket policy's explicit deny, while the release job's copy lands? **Yes, 2026-10-25, by the simulator** with the live bucket policy as resource policy: `PutObject` and `DeleteObject` on `applications/app-etl/` read `explicitDeny` for `awsds-prod-job-exec`, matched by `DenyWritesToApplicationsButTheReleaseRoles` alone, where its own policy allows the write; `allowed` on `app-etl/work/job/` for it and on `applications/` for `awsds-deploy-prod`. The release copy landed: twelve objects under `applications/app-etl/v0.4.2/` from 00:55:13 to 00:55:31, `MANIFEST.sha256` last | 2.4 |
| xxii | Which SDK integration name starts a workflow from a state machine, which `Status` values `getWorkflowRun` returns while a run is live, does the `ClientToken` make a repeated `startWorkflowRun` idempotent, and does `awscc` expose the version `WorkflowVersion` pins? **Read 2026-10-18** in the developer guide and the API model (PR #189): the integration is `arn:aws:states:::aws-sdk:mwaaserverless:startWorkflowRun`, listed since 2026-03-12; a run's status is one of `STARTING`, `QUEUED`, `RUNNING`, `SUCCESS`, `FAILED`, `TIMEOUT`, `STOPPING`, `STOPPED`; `ClientToken` is an idempotency token; `awscc` exposes `workflow_version`, computed. **Read 2026-10-22** by `ValidateStateMachineDefinition` as `awsds-infra-staging`, on `chains/app-etl.asl.json` rendered with a stand-in ARN: `OK`; the service misspelt (`mwaaserverlessX`), the action misspelt (`getWorkflowRunX`) or `RunId` removed each reads `SCHEMA_VALIDATION_FAILED`, the first two *"is not recognized … or the resource is not available in this region"*, the third *"The field 'RunId' is required but was missing"* | 3.5 |
| xxiii | Does the project role pull the application image from Production's ECR in a Sandbox run, and does the CLI's deploy copy a task's `Code` object as `workflow.create` copies the definition? **Both yes, 2026-10-25**: Sandbox's trail names `test-experimentation`'s project role pulling `awsds-prod-ecr-app-etl` by digest in the same second as each of nine `CreateProcessingJob` calls from 2026-10-24 19:08 to 2026-10-25 05:40, Production's trail holding the same pulls; the `test` project's `app-etl` workflow carries `Code` at `shared/operatorFiles/app-etl-<timestamp>.zip` (2,448 bytes, #87's `test-deploy`), byte-identical to `v0.4.5`'s bundle `code/app-etl.zip` | 2.1, 2.2 |
| xxiv | Does the schedule start the machine unattended, what `RunType` does the workflow run it started report, and does `state = DISABLED` stop the next execution? **Yes, `ON_DEMAND`, yes: 2026-10-25**: `scheduler.amazonaws.com` assumed `awsds-prod-chain-scheduler` and started the app-etl chain at 06:30:17 and the train chain at 07:00:36, both `SUCCEEDED`; each workflow run reads `RunType` `ON_DEMAND` (`SUP-251`); the warehouse chain, `DISABLED` through the slice at 01:15:54, started nothing at 07:30 while the two `ENABLED` schedules fired at theirs | 3.5, 6.1 |
| xxv | Do a `MWAA Serverless Workflow Run Succeeded` event and an `Object Created` under `inbox/<app>/` start the consuming chain, with what delay, and does a second object start a second execution? **Moved 2026-11-23** to [`promotion.md`](../runbooks/promotion.md) §N.5, *An application whose chain consumes another's marker* | 3.6, decision 18 |
| xxvi | Do `aws_sfn_state_machine` and `aws_scheduler_schedule` apply under the deploy role's boundary beside the `awscc` workflow, and does `OR-9` read the layer back? **Yes, 2026-10-24**: both created by `awsds-deploy-staging` in pipeline #68's retried `staging-deploy` and by `awsds-deploy-prod` in #71's `production-deploy`, the schedule `ENABLED`; `OR-9` read 2026-10-25 at 07:16 on the three chains, each role, schedule and failure rule as the layer declares, the warehouse's schedule `DISABLED` | 1.5, 3.7 |
| xxvii | Does `bundle` carry the checkout's YAML with its variables unresolved when the manifest's `content.storage` items name no connection, and a project's copy, resolved for that project, when one names a connection, and does `deploy` write the tag's files from the checkout, whatever bundle it is given? **Yes to all three clauses.** 2026-10-18, offline: `bundle --targets test` over a copy of `examples/app-etl/` at `28f340c`, with no credentials and fabricated stage values, made a bundle whose `workflows/app-etl.yaml` is byte-identical to the checkout's, its 25 CLI variables unresolved (`{proj.*}` 17, `{env.*}` 7, `{domain.region}` 1), since an item naming no connection is copied from the manifest's folder (`commands/bundle.py`). 2026-10-19, [Stage 18](stage-18-staging-deployment-project.md) step 4.2: `deploy --targets staging --bundle-archive-path` with `v0.2.1`'s bundle, run from a checkout, wrote the checkout's files and none of the bundle's (`SUP-286`). 2026-11-23, on the user's word: `app-ml`'s `model` item names `default.s3_shared` under the lint's `--model-item` ([Stage 17](stage-17-sandbox-machine-learning.md) 9.3), and `v0.1.0`'s `bundle` (pipeline #147, R2) carried `app-ml-dev`'s `app-ml/models/latest/`, which Staging's deploy wrote under `shared/app-ml/bundle/model/`, the candidate's SHA-256 `852032c5…` (Stage 17 lxii); a project role's `bundle` skips the item (`SUP-374`) | 2.2 |
| xxviii | Does the S3 operator task write the result file and an inbox marker as the execution role, admitted by the key policy's `aws:PrincipalArn` statement, while the same role's read of a lake bucket is refused? **Read 2026-10-25**: the result file `app-etl/outbox/report.json` (06:43:01) under the data key, after the execution role's S3-forwarded `GenerateDataKey`, the key policy's `AllowTheWorkflowRolesViaS3` and the role's `UseTheDataKeyThroughS3` matching in the simulator; the lake read refused, `GetObject` on the lake buckets, `ListBucket` and `GetDataAccess` reading `implicitDeny` for every execution role by its policy and its boundary. No task writes an inbox marker: **that clause moved 2026-11-23** to [`promotion.md`](../runbooks/promotion.md) §N.5, *No step provokes them yet* | 1.3, 3.6 |
| xxix | Does a run the CLI's `workflow.run` starts receive the stage's `environment_variables` as `OverrideParameters` and render them where the YAML reads `{{ params.VAR }}`, and what does a run started from the portal, without them, read? **Both halves, 2026-10-26**: the CLI's `run --targets dev` passed the stage's six variables as `OverrideParameters` beside the service's own `mwaa_serverless_workflow_id`; a run of the `test` project's workflow started from the portal carried that one key and failed at 05:34:25 UTC before any task, *"User template error: DAG template rendering failed: 'dict object' has no attribute 'SUBNET_AZ1'"* (`SUP-269`, `SUP-282`). A workflow the CLI made is read in the portal and never run from it | 2.2 |

## Risks

- **A workflow without `NetworkConfiguration` runs outside the VPC silently** (`SUP-278`), the shape of
  Athena Spark's non-VPC default (open question 12); the CLI's `workflow.create` makes one when its identity
  cannot read the project's network (`SUP-285`), and no SCP can require the configuration on
  `CreateWorkflow`, so `OR-3`'s reading is the check.
- **The hard caps bound what a workflow can do**: a task past 3600 s, a YAML over 50 KB, a fourth retry. A
  chain's machine runs no task, so there is no second orchestrator to fall to; the lint enforces the caps
  it can see, and a processing task's overhead counts against the task cap (verification vii).
- **Every save spends one of a workflow's 50 versions**, no prune API is documented, and deleting the
  workflow deletes its run history ([`promotion.md`](../runbooks/promotion.md) §N.5, *A workflow's 50th
  version*).
- **A workflow that writes the governed warehouse needs its compute up, and only a person can raise it**:
  the `[E]` workgroup is managed by `InfrastructureAccess` alone (Stage 9 9.4), the workers need the
  `redshift` endpoint group (and `redshift-data` if a task uses the Data API), and each role that creates
  tables owes its own `ALTER DEFAULT PRIVILEGES` (Stage 9 9.3). A scheduled run that meets a deleted
  workgroup fails, and 3.1's rule says so.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
