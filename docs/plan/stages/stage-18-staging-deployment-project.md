# Stage 18 — A deployment-only SageMaker project in Staging, measured and unwound

| | |
|---|---|
| **Status** | **DONE 2026-10-22: D41 item 2 kept** (decision 7, the user's, on 8.9's recommendation; [log](../../log/log-stage-18-staging-deployment-project.md)). From 2026-10-19 to 2026-10-22 `Staging` held AWS's default shape for a deployment account: the account associated to `awsds-studio`, the project profile `deployment` (`Tooling` with `enableSpaces` locked `false`, `DataLake` on demand), the project `deploy-staging` owned by the identities that deploy, and `app-etl` deployed and run by the CI/CD CLI 1.0.9 from its `v0.2.1` bundle, from the laptop (4.2) and from the deploy runner as `awsds-deploy-staging` (4.3). Questions i to xi are answered below. Pass 8 returned Staging to 0.3's reading: no association, profile, project or `staging/studio/`, the `Workloads` document without the carve-out (`EXC-20` and `EXC-21` closed), Lake Formation's settings as before. Left outside that reading: the domain's `IAM` user profiles of the project role and of `awsds-deploy-staging`, the deploy role's group profile `9bead345-…` and 44 lineage events, which no delete API reaches; the five processing jobs SageMaker keeps; `AWSServiceRoleForAmazonMWAAServerless`, Stage 10's; the project key, deletion date 2026-11-21. `awsds/app-etl`'s protected refs read `main` and `v*` alone on 2026-10-26, `stage-18-staging` gone from them ([Stage 7's log](../../log/log-stage-07-gitlab-runners-ecr.md)). [Stage 19](stage-19-smus-native-data-product.md) decision 6 (b) reopened item 2 on 2026-10-31 and built a deployment project per target on this stage's recipe and measured price |
| **Prerequisites** | **[Stage 8](stage-08-cicd-pipelines.md)**: `awsds-deploy-staging` and the deploy runner (pass 1), the deploy image `v0.2.0` with the CLI 1.0.9, and `app-etl`'s stored release bundle (2.5, 2.5a), `v0.2.1` (tagged 2026-10-19), whose `process` task carries the `VolumeKmsKeyId` that `DenySageMakerJobsWithoutVolumeEncryption` requires. Two changes of other stages' later passes, applied by the user on 2026-10-19 for 4.4's run, each re-planning `No changes`: Stage 8 step 3.0's first half, `APP_REGISTRY_CONSUMERS` gaining `staging` with its alias and identity read in `production/registry/`, so the job's role pulls `awsds-prod-ecr-app-etl` through the service ([6i](stage-06i-sandbox-orchestration.md)); and [Stage 10](stage-10-orchestration-promotion.md) step 1.2's bump of `staging/foundation/` to `vpc-v0.4.0`, which adds `mwaa-serverless-code-files-*-<region>-prod` to the S3 gateway endpoint's policy, the bucket a worker reads a workflow's `Code` object from, without which the workflow fails at environment preparation (6i decision 7). **[6a](stage-06a-unified-studio.md)**: the domain `awsds-studio` and `data-governance/governance/`'s profile machinery. **[6b](stage-06b-development-becomes-staging.md) pass 1**: the unwinding order pass 8 repeats. **[6c](stage-06c-networking-hub.md)**: Staging's private routing and its endpoints. **[Stage 9](stage-09-deployment-targets.md) pass 1's `Workloads` document**, attached 2026-10-18 at 19:54Z, under which this stage's processing jobs ran; Stage 9 pass 5 (`staging/data/`) ran after this stage |
| **Consumes** | [D7](../decisions/D07-orchestration.md), [D11](../decisions/D11-lab-lifecycle.md), [D12](../decisions/D12-budget-ceiling.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D18](../decisions/D18-data-scientist-access.md), [D20](../decisions/D20-staging-account.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), [D41](../decisions/D41-sagemaker-application.md) |
| **Proves** | — (no `INT-nn` row: the association is [INT-12](../integrations.md)'s shape on an account INT-12 leaves out, and pass 8 removed it). It exercised [INT-23](../integrations.md) once, a subscription from Staging to Sandbox over sample data (7.2, decision 5), and answered for Stage 10 how much of its steps 1.1, 2.4 and 4.2 a `deploy --targets staging` from the bundle does (4.5) |

*Read with [`docs/SMUS.md`](../../SMUS.md) ("A deployment project in a `Workloads` account", the blueprint
table, the CI/CD CLI), D41's "Where production runs", which carries the comparison the verdict rests on, and
6b pass 1, whose order pass 8 repeated. The report this stage answers, in Portuguese, is
`discussoes/runtime-sagemaker.md` in the Claude project's library.*

---

**Objective:** one project in `Staging`, created from a deployment-only project profile, whose only members
are the identities that deploy, holding applications the CI/CD CLI deployed from their bundles; read for what
the blueprint creates in a `Workloads` account, what the CLI's `deploy` and `run` do there, what a person can
and cannot do in it, and what lineage and the catalog gain from it; then every piece removed. The verdict says
whether D41 item 2 holds (no project in Staging or Production, the pipeline deploying the bundle itself) or
its alternative replaces it (a project in each deployment account, the CLI deploying every stage).

**Why Staging.** It carries Production's SCP document (`Workloads`), holds sample or synthetic data only
(D20), and was an associated account until 6b (2026-09-06), so the association and its removal were paths
already measured on it. Production was not touched.

## The questions

Items i to vii come from the report of 2026-10-16, viii to x from the user's three lines of 2026-10-17, and xi
from Stage 6f's reading of the domain unit's policies. The log holds each reading.

| # | Question | Step |
|---|---|---|
| i | Does a project live in a `Workloads` account with spaces and apps still denied (`DenyInteractiveSageMakerSurface` refuses `CreateDomain`)? **Yes, measured 2026-10-19 at 3.2**: a `Tooling` environment whose profile locks `enableSpaces` `false`, a parameter the blueprint marks not editable, creates no SageMaker AI domain (decision 1, `SUP-160`), and the project provisioned with no `CreateDomain` and no refusal from the SCP or the boundary | 3.2 |
| ii | What does the blueprint create in a deployment account, and which principals call `datazone:*` there? **Read 2026-10-19 at 3.3, completed 2026-10-20.** Thirteen stack resources: three roles under the D13 boundary, a security group, two Glue connections, two Athena workgroups, a log group, the `dev/` prefix registered in Lake Formation and a schedule group; nine connections, no data source and no RAM share of its own. Outside the stack the provisioning seated the two SMUS roles as Lake Formation admins, created the S3 Access Grants instance `default` with a location covering the project's prefix, and `AWSServiceRoleForAmazonAthena` (`SUP-170`). The one principal calling `datazone:` in Staging was InfrastructureAccess. 7.2's `DataLake` environment adds a Glue database, its Lake Formation grants and a daily Glue data source | 3.3 |
| iii | What does `deploy --targets staging` from `app-etl`'s release bundle write, as which identity, and how much of Stage 10's steps 1.1, 2.4 and 4.2 does it do? **Answered 2026-10-19 at 4.5, the identity 2026-10-21 at 4.3.** The deploy writes the bundle's files under the project's `shared/` and a code copy under `operatorFiles/`, and creates or updates the workflow with the project's network, key and role, as the caller. It does 1.2 and 4.2, 1.1 outside Terraform's state and 2.4 without a release-versioned home; the chain, the failure rule, the production gate and D28's per-workflow role stay to be built, the last impossible with one role per project. `awsds-deploy-staging`, a `PROJECT_OWNER` by its session group, deployed and ran with three inline documents, refused only the `cloudformation:DescribeStacks` and `datazone:GetGroupProfile` 4.2 also met | 4.2-4.5 |
| iv | Does a membership designation give a person a view of the workflows and their runs with no write? **No, answered 2026-10-20 and 2026-10-21 at 6.1.** The V2 domain refuses the three catalog designations (`SUP-161`) and admits `PROJECT_CONTRIBUTOR`, which acts as the project role; with spaces off the portal shows no workflow and no run, and the contributor's folder and querybook landed | 6.1 |
| v | Does a profile with `enableSpaces` false and not editable give a project with no spaces, in which the CLI still deploys with the project's network and key? **Yes, measured 2026-10-19.** At 3.2 the stack's `enableSpaces` reads `false` and no domain or space exists; at 4.2 the workflow was created with the project's two subnets, security group and key, which the CLI 1.0.9 resolved from the `Tooling` environment through its IAM connection fallback | 3.2, 4.2 |
| vi | Does a boundary on the project role deny a person's session while the workers' sessions run the tasks, and which session key tells the two apart? **`aws:SourceIdentity`, read 2026-10-21 at 6.2** (`SUP-194`): DataZone sets it on every session it opens on the project role (a person's, an IAM principal's such as a deploying identity's, its own `SYSTEM`), and no worker carries it. The deny (decision 11) refused the person's folder and querybook compute; at 4.3's run the MWAA Serverless, Glue and SageMaker sessions met no deny, and DataZone's eight sessions for the deploy role called `athena:GetWorkGroup` alone, none refused. With spaces off the portal offers no editor and no run button | 6.2 |
| vii | Does a role that is not a member of the project find a CLI-made workflow by its composed name and start it, as Stage 10's chain role must? **Yes, measured 2026-10-19 at 0.4** (`SUP-258`): the service authorized the start by IAM alone, plus the starter's own `kms:Decrypt` and `kms:GenerateDataKey` on the workflow's key | 0.4 |
| viii | Do two applications share one project cleanly, does removing one leave the other, and what does one project per application cost? **Measured 2026-10-19 at 5.1-5.3, the cost read at 5.4.** Applications whose workflows have distinct names share it, apart by the workflow name `<application>_<project>_<workflow>`, the tag `Pipeline` and their prefixes, and destroying one left the other's workflow, runs, files and Glue job. A workflow name or DAG id shared across applications does not: the CLI 1.0.9 scans the whole shared root (`SUP-287`), the copy took and rewrote `app-etl`'s file, and its `destroy` plan held `app-etl`'s Glue job. One project per application costs near nothing at rest, a prefix and a role per project, and removes the collision by construction | 0.1, 5.1-5.4 |
| ix | Does the CLI's `run` start anything but a workflow? **No, measured 2026-10-19 at 4.4**, as the code read at 0.1 says: `run` listed the account's workflows, found the composed name and called `StartWorkflowRun` with the stage's five variables as `OverrideParameters`, and nothing else; `--workflow` is required, so a manifest with no workflow gives it nothing to start | 0.1, 4.4 |
| x | Does a Glue job the Staging project runs post lineage that the domain shows, and does a Sandbox project's subscription to an asset the Staging project publishes become a Lake Formation grant across the two accounts? **Yes to both.** At 7.1 (2026-10-19) the job posts its own events as the project role, which already holds `PostLineageEvent`, through a `datazone` endpoint in Staging's VPC, without which each post failed *"Network is unreachable"* (`SUP-097`); the portal draws no graph, since no node is an asset. At 7.2 (2026-10-22) the approval's fulfilment granted `SELECT` from Staging to Sandbox's `IAMPrincipals` under the subscribing project's context, with a RAM share of Staging's whole catalog and three per-resource Glue policies naming Sandbox's account (`SUP-195`), each side acting as its project role, and `test-experimentation`'s query editor read the table through a resource link | 7.1, 7.2 |
| xi | Do the domain unit's policies keep people out of the project: who may create a project from the deployment profile, add a member, or take ownership? **Answered 2026-10-21 at 6.1**: the root unit grants `CREATE_PROJECT_FROM_PROJECT_PROFILE` for `deployment` to Staging's InfrastructureAccess session group alone, and the person's `CreateProject` was refused though the wizard lists the profile; a contributor is offered no member or role control, and `OVERRIDE_PROJECT_OWNERS` is granted to nobody | 6.1 |

## What this stage built, and in which accounts

Pass 8 removed every row at the step the last column names.

| Where | What | Removed at |
|---|---|---|
| `identity/org-policies/` | the carve-out of `Staging Account` from `DenyDataZoneEntirely` by `aws:PrincipalAccount` against the placeholder `<ACCOUNT_ID_STAGING>`, and the battery's rows | 8.7 |
| Data Governance, console | the association of `Staging Account` to `awsds-studio` | 8.4 |
| `scripts/tfhygiene/backend.py` | the `staging` rows of `SMUS_ASSOCIATED` and of `SMUS_DEPLOYMENT_MEMBERS`, the list 2.3 wrote for an associated account no person works in | 8.2, the list kept empty |
| `staging/studio/` | the blueprint prerequisites through `terraform-modules/sagemaker-prereqs/` (the provisioning and manage-access roles, the D13 boundary for the project role, the project key, the projects bucket, the log group); the `Tooling` and `DataLake` configurations with their grants; `sandbox/workflows/`'s grant on the project role (`workflows.tf`, 4.4), the Glue manage-access policy (`manage-access.tf`, 7.2) and `awsds-staging-person-session-deny` (`person-session.tf`, 6.2) | 8.1 (the role's attachments), 8.3, 8.6 |
| `data-governance/governance/` | the project profile `deployment` and its create grant | 8.2 |
| The domain | the project `deploy-staging` and its environments `Tooling` and `DataLake`; the user and group profiles DataZone creates at an identity's first call | 8.1; the profiles stay |
| Staging, by the provisioning | the Lake Formation admin seats and `AllowFullTableExternalDataAccess`, the S3 Access Grants instance `default` and its location, `AWSServiceRoleForAmazonAthena`, the Glue databases of 7.2's environments | 8.1, 8.6 |
| `staging/foundation/` | three inline documents on `awsds-deploy-staging` in `deploy-role.tf` (4.3) | 8.8 |
| `staging/egress/` | `datazone` in `extra_services` (7.1) | 8.8 |
| `awsds/app-etl`, the laptop | the measurement branch `stage-18-staging` (4.1, 4.3's job, 7.2's table change), protected for the window and never merged; the example manifests `orchestration-demo` and `dagid-copy` (5.1, 5.2), never committed | 8.8 |

**Not built**: `staging/orchestration/`, a chain or a schedule, the Glue job's declaration in a Staging
slice (D41 item 9), anything in Production. **Why `staging/studio/` and not `staging/sagemaker/`**:
conventions §6 keeps `staging/sagemaker/` for Stage 9 step 4.3's job roles, and a slice destroyed whole at
8.6 cannot share a folder with one that stays.

## Steps

The sitting of 2026-10-21 and 2026-10-22 ran 4.3 and 7.2 as the log's B1 to B8, and pass 8 as C1 to C5.

### 0. Preflight

- **0.1** The CLI 1.0.9's code, read 2026-10-17 and 2026-10-18 from its sdist, nothing executed; the log
  records the file and line of each answer.
  - **A stage names its project** by name, or with `create`, `profileName`, `owners`, `contributors` and
    `role`, and its domain by id, name or tags with a region and no account (`application_manifest.py`).
    The CLI calls AWS with the caller's credentials in that region and assumes no role, and a `deploy`
    takes the first stage `--targets` names, so one call deploys one stage in one account.
  - **With `create: false` a missing project stops the deploy**; with `create: true` it calls
    `CreateProject` and its `destroy` deletes the project (`SUP-284`). `role.policies` without an ARN
    creates an IAM role, `smus-<project>-role` unless `role.name` names it. It never enables a blueprint
    (`project_manager.py`).
  - **Two applications in one project** differ by the workflow name `<application>_<project>_<workflow>`
    and the tag `Pipeline`; the tag `Target` names the project. Their files share the project's storage
    root with no application prefix, which `workflow.create` scans whole (`SUP-287`, measured at 5.2). The
    copies under `operatorFiles/` are never pruned (`SUP-487`); a bundle lookup falls back to any zip in its
    folder; a name keeps only letters, digits and `_` at creation while `run` and `destroy` map only `-`
    (`SUP-281`), so an application's name stays within letters, digits and `-`.
  - **`destroy` removes what the manifest declares**, never what a deploy recorded: the workflows by name;
    the S3 prefix `<root>/<targetDirectory>` with no trailing slash, so `exemplos/demo` also covers
    `exemplos/demo-x/` [inferred]; every catalog object the project owns, manual ones included, when the
    stage declares `deployment_configuration.catalog` without `disable: true`; the whole project when
    `project.create` is true. It deletes no IAM role (`destroy_validator.py`, `destroy_executor.py`).
  - **`run` starts the workflow `--workflow` names in each stage `--targets` lists**, in every stage of the
    manifest when it lists none (`StartWorkflowRun`, the stage's variables as overrides), and returns
    without waiting; its `--command` reaches the Airflow CLI on provisioned MWAA only. Nothing in the code
    starts a notebook, a pipeline, a training job or an endpoint, and `destroy` knows only the
    `GlueJobOperator`'s job (`run.py`, `operator_registry.py`). The CLI's own ML examples train and deploy
    inside workflow tasks: `ml/training`, `ml/deployment` and `genai` through `SageMakerNotebookOperator`,
    which this estate's lint refuses (6d decision 14 (b)), and `mlops` from a processing job that creates
    the endpoint.
- **0.2** The Sandbox project's `Tooling` environment as the before (ii), read 2026-10-18: each project's
  stack `DataZone-Env-<environment>` holds the same 14 resources, created by the provisioning role as
  `datazone.amazonaws.com`: three roles under the D13 boundary, a `VpcOnly` SageMaker AI domain, a security
  group with every egress open, two Glue network connections, two Athena workgroups, the project's `dev/`
  prefix registered in Lake Formation under the project role, a log group at 731 days under the project key,
  and a schedule group. Outside the stack a model-package data source runs daily at the project's creation
  minute (`EXC-11`, `SUP-167`).
- **0.3** Staging as it was, read 2026-10-18, the state pass 8 returned to: `./aws/studio.py`'s `US-6`
  passing (`datazone` reads denied in `Workloads`); CloudTrail's `datazone` events over 30 days the
  infrastructure user's `ListDomains`, refused; the attached `Workloads` document, Stage 9 pass 1's
  statements included, equal to `main`'s, `DenyDataZoneEntirely` with no condition; no Lake Formation admin
  and no registered location. Of the actions `awsds-deploy-sandbox-test` holds for the CLI,
  `awsds-deploy-staging` held `ec2:DescribeVpcEndpoints` alone and its ceiling denies none of the others, so
  4.3 amended the identity policy alone.
- **0.4** Question vii in Sandbox, with no Staging project, as `awsds-infra-sandbox-1`. Read 2026-10-18:
  `InfrastructureAccess` is not a member of `test`, whose `list-project-memberships` answers it anyway, and
  as a non-member it lists and reads `houseprice_etl_test_experimentation_houseprice_etl`. Run 2026-10-19
  as that non-member, `SUCCESS` from 18:32:41Z to 18:35:01Z, nothing refused (`SUP-258`): the start's only
  other authorization is KMS, `GenerateDataKey` and `Decrypt` on the project key in the starter's session,
  and a `Decrypt` at each `get-workflow-run`. The run took the workflow's `SUBNET_AZ1` and `SUBNET_AZ2` as
  `OverrideParameters`, which the YAML reads with no default.
- **0.5** The battery's phase `ou` as it stood, the before for 1.3: run 2026-10-18 at 19:55 UTC after Stage
  9's `Workloads` apply and recorded in Stage 9's log, Staging's `datazone:ListDomains` `DENY-SCP`.

### 1. The carve-out (D17, D26)

`DenyDataZoneEntirely` refused every call this stage made from Staging: the blueprint configuration is
written from the member account, and the CLI reads the project and its connections as the identity that
deploys.

- **1.1** The carve-out, written 2026-10-19 (decision 2): `DenyDataZoneEntirely` in
  `awsds-org-scp-ou-workloads.json` gained `"Condition": {"StringNotEquals": {"aws:PrincipalAccount":
  "<ACCOUNT_ID_STAGING>"}}`, the placeholder resolved in `locals.tf` and `render.py` by the exact vended name
  `Staging Account` with `status == "ACTIVE"`, the way `identity_account_id` is, so no id enters a tracked
  file, and a precondition in `policies.tf` refusing a placeholder that survives the rendering.
  `CreateDomain` stayed in `DenyInteractiveSageMakerSurface`, since decision 1 creates no SageMaker AI
  domain. Production stayed under the whole deny, and IAM granted nothing in Staging that the carve-out
  opened (`EXC-20`).
- **1.2** The battery's rows in `aws/probes/probes.py`, written 2026-10-19: Staging's `ListDomains` reads
  `allow` for the window, Production's keeps the deny, and a Staging `CreateSpace` row reads that the rest of
  the document still binds the account. An amended per-OU document follows the runbook's phase 4b,
  re-probed in the OU's own accounts with nothing parked on `Policy Test`.
- **1.3** Applied 2026-10-19 by the user from Claude's saved plan, as `awsds-infra-identity` (the auto-mode
  classifier refused the apply to Claude, *Protected-Scope IaC Apply*): one in-place update of the
  `Workloads` document, re-plan `No changes`, `./aws/org-policies.py` passing. At 03:52Z Staging's
  `list-domains` answered an empty list while Production's `list-domains` and Staging's `CreateSpace` were
  refused by the SCP; the battery's phase `ou` read Staging's `ListDomains` `ALLOWED` and nothing unexpected.

### 2. The association, the blueprint and the profile (D26)

- **2.1** `Staging Account` associated by the user in the console on 2026-10-19, as the infrastructure user
  in Data Governance with `InfrastructureAccess`: Amazon DataZone → View Domains → `awsds-studio` → Account
  associations → request the association. RAM dates the share's new principal at 04:03:13Z, with no
  invitation under org-wide RAM.
- **2.2** Read back 2026-10-19 from 04:05Z: from Staging, `datazone list-environment-blueprint-configurations`
  exits 0 with `{"items": []}` where it read `UnauthorizedException` before the association (`SUP-152`);
  RAM's `DataZone-EXTENDED_ACCESS-…-ORG-ONLY` share `ACTIVE`, Staging and Sandbox its principals, its
  permission `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess` at version 10, the default;
  `./aws/studio.py`'s `US-2` reading Staging with the shared domain and none of its own. The domain held an
  `ACTIVATED` IAM user profile for Staging's InfrastructureAccess role.
- **2.3** `SMUS_DEPLOYMENT_MEMBERS`, written in `backend.py` on 2026-10-18 beside `SMUS_ASSOCIATED`, with a
  guard refusing an account in both lists at import: Staging was the first account associated and no
  person's workspace, and four readers of `SMUS_MEMBERS` mean "an account people work in" (Lesson 51; the
  reasoning is `backend.py`'s comment). The `staging` rows went in on 2026-10-19, `SMUS_ASSOCIATED`'s first,
  since a deployment row ahead of it flips `profiles_enabled` false and the next `governance/` apply
  destroys `experimentation`. They changed `staging/studio/`'s `blueprints_enabled` and `governance/`'s
  `members` alone, refusal 8 unchanged, and `sandbox/foundation/`, `production/tooling/` and
  `staging/foundation/` re-planned `No changes`.
- **2.4** `staging/studio/`, a `[P]` slice for the stage's life, written 2026-10-19: `sandbox/sagemaker/`'s
  shape through `terraform-modules/sagemaker-prereqs/` at `sagemaker-prereqs-v0.6.0`, `blueprints_enabled`
  from `SMUS_ASSOCIATED`, `blueprint_names` defaulting to `["Tooling"]` (decision 1), the D13 boundary field
  set; the rank `studio` and its `[P]` row in `layers.py`, the `studio` emission in `backend.py`, its rows in
  conventions §6 and `NETWORK.md` §2.1.
- **2.5** Applied twice by the user as `awsds-infra-staging` on 2026-10-19, each from Claude's saved plan and
  re-planned `No changes`: the prerequisites, 14 added (the two roles with their managed-policy attachments,
  the boundary, the key and its alias, the bucket with its five settings, the log group), the roles created
  at 03:47:52Z; then, after 2.3's `SMUS_ASSOCIATED` row, 2 added and 1 changed: the `Tooling` configuration,
  created at 04:31:00Z with the boundary, the two roles and Staging's network, its
  `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant to `CONTRIBUTOR` projects of the root unit, and the project key's
  policy gaining the domain execution role and the two project-role statements the module writes once a
  domain id exists. The configuration's boundary reads back through DataZone's own API, not through Cloud
  Control (`SUP-150`).
- **2.6** The profile `deployment` in `governance/`, written 2026-10-19 behind the switch
  `deployment_profile_enabled`: `Tooling` alone, `ON_CREATE`, `experimentation`'s Tooling overrides plus
  `enableSpaces` `"false"` locked, and its `CREATE_PROJECT_FROM_PROJECT_PROFILE` grant to Staging's
  InfrastructureAccess role (decision 3), never to `sso-group-data-scientists`. `profiles.tf` took each
  profile's blueprint list and overrides from the profile, under a precondition holding `Tooling` first and
  category 1 only. 7.2 added `DataLake`, on demand.
- **2.7** `governance/` applied by the user as `awsds-infra-data` on 2026-10-19, after Stage 17 1.3's applies,
  by the rule that two stages never share one apply. The profile was created at 05:47:08Z (`ENABLED`,
  `Tooling` `ON_CREATE` in Staging, `enableSpaces` `false` locked) and the grant refused, *"Group profile
  already exists for the given User profile"*: a role's ARN as a user resolves to one session's user
  profile, a member of the role's `IAM_ROLE_SESSION_GROUP` profile (`SUP-158`). The grant now names that
  group, its id read by `awscc_datazone_group_profile` from `<domain>|<role ARN>`, applied at 05:58:00Z;
  re-plan `No changes`.

### 3. The project

- **3.1** `deploy-staging` created from `deployment` on 2026-10-19 at 06:05:28Z with `datazone create-project`
  as `awsds-infra-staging` (decision 3), its one member Staging's InfrastructureAccess session group as
  `PROJECT_OWNER`. The CLI's newer options `--project-execution-role`, `--resource-tags` and
  `--membership-assignments` were left out, so the measurement is AWS's default shape.
- **3.2** Provisioned (i, v), read 2026-10-19: the stack `CREATE_COMPLETE` at 06:06:38Z, 55 s after it began,
  the project `SUCCESSFUL` and `Tooling` `ACTIVE` by 06:07:27Z, its parameters reading `enableSpaces` `false`
  (`SUP-160`). Every refused call was the provisioning role's or the project role's own IAM (*"no
  identity-based policy allows"*): probes before a create, a first `CreateSecurityGroup` that its retry
  passed, and the project role's `s3:CreateAccessGrantsLocation` before the account had an Access Grants
  instance. None came from the SCP or the boundary.
- **3.3** What the blueprint created (ii), read 2026-10-19: the thirteen resources of 0.2's Sandbox list but
  the SageMaker AI domain. The provisioning role made the CloudFormation, EC2, Glue, Logs, Lake Formation,
  Scheduler, Athena and KMS calls, the DataZone service assumed the roles, and the one principal calling
  `datazone:` in Staging was InfrastructureAccess, the list a permanent carve-out by principal would name
  (decision 2). The provisioning role's `PutDataLakeSettings` at 06:05:34Z set Staging's Lake Formation
  admins, empty until then, to itself and the manage-access role, and set `AllowFullTableExternalDataAccess`
  `true` where no call before had (`SUP-106`, `SUP-170`); `./aws/datalake.py`'s `DL-13` reads the lake's
  accounts alone, so 8.6 read them back by hand.

### 4. The deploy and the run (D28, D41)

- **4.1** A `staging` stage on `app-etl`'s manifest, written 2026-10-19 on `awsds/app-etl`'s measurement
  branch `stage-18-staging`, cut from `main` at `v0.2.0`: the stage `STAGING`, the domain, `deploy-staging`,
  its variables named `STAGING_*` apart from the Sandbox stages' (`SUBNET_AZ1`, `SUBNET_AZ2`, `PROJECT_SG`
  and `PROJECT_KEY_ARN` from the project, `JOB_IMAGE_URI` by digest), `workflow.create` and no
  `workflow.run`.
- **4.2** Deployed from the laptop on 2026-10-19 as `awsds-infra-staging`, `deploy --targets staging
  --skip-validation --no-events` (D41's flags). With `--bundle-archive-path` and a checkout of the branch,
  the CLI wrote the checkout's files and none of the bundle's, then stopped at `workflow.create` on the
  `code/app-etl.zip` the checkout lacks: it reads every local content item from the manifest's folder
  (`SUP-286`). From `v0.2.1`'s bundle extracted, the branch's manifest beside it, it wrote the seven files
  and created `app_etl_deploy_staging_app_etl`: `manual_only`, one version, the project role, the project's
  network and key (v), a log group with no retention (`SUP-254`, `EXC-21`), the tag `STAGE=STAGING`, and no
  Glue job. CloudTrail read the deploy's calls by InfrastructureAccess, 4.3's input: DataZone reads,
  `airflow-serverless:CreateWorkflow`, `GetWorkflow` and `TagResource`, `logs:CreateLogGroup`, and KMS
  calls on the project key made in the caller's session by MWAA Serverless (`CreateGrant`,
  `GenerateDataKey`, `Decrypt`), S3 (`GenerateDataKey`, `Decrypt`) and Logs (`DescribeKey`);
  `cloudformation:DescribeStacks` and `datazone:GetGroupProfile` refused, both benign.
- **4.3** The same deploy from the deploy runner as `awsds-deploy-staging` (decision 4), done 2026-10-21. The
  role gained the actions 4.2's list adds, three inline documents in `staging/foundation/deploy-role.tf`
  (applied by the user 2026-10-20); without `datazone:GetEnvironment`, `ListEnvironmentBlueprints`,
  `ListEnvironments` and `ListConnections` the CLI creates the workflow in the service's default network
  under a service-managed key, printing one line, and MWAA Serverless offers no condition key an SCP could
  require a network with (`SUP-285`). The job `stage-18-deploy` (below) ran on the measurement branch,
  protected for the window, since the deploy runner takes protected refs only (Lesson 67); a pipeline
  created before the protection stays unprotected (`gitlab.md`, the deploy runner). Job #246 read
  `v0.2.1`'s bundle with the runner's own role, its SHA256 `OK`, and, the role no member yet, stopped at
  the five storage items on `ListConnections`, 0 files and the workflow untouched, since the CLI processes
  the bootstrap actions only once every storage item deployed. A non-member lists the domain's projects by
  name, so the job's own lookups passed, and DataZone created the role's `IAM_ROLE_SESSION_GROUP` profile
  `9bead345-…` at that first call (`SUP-159`). The user made it a `PROJECT_OWNER` by `groupIdentifier`
  (`create-project-membership` as `awsds-infra-staging`; the classifier refuses Claude a membership grant),
  and the retry #247 deployed (`CreateWorkflow` answering `ConflictException`, then `UpdateWorkflow` with the
  project's two subnets, security group and key, and `TagResource`) and ran `I3A52lFlgpcaxpN`, `SUCCESS` in
  762 s, its four tasks `SUCCESS`, followed by the job's own `get-workflow-run` loop, since `run` returns
  once `StartWorkflowRun` answers (ix). After the membership the only refusals were the CLI's
  `cloudformation:DescribeStacks` and `datazone:GetGroupProfile`, as at 4.2.
- **4.4** Run (ix) on 2026-10-19, once the Prerequisites' two applies landed. The first run,
  `7MMhwSySe5SOWd1`: the worker came up in Staging's AZ1 private subnet with the project's security group,
  past the environment preparation `vpc-v0.4.0` admits, and `transform` was refused `glue:GetJob` through
  Staging's `glue` endpoint, *"because no identity-based policy allows the glue:GetJob action"*
  (`SUP-267`). The project role carried the blueprint's three managed policies and none of
  `sandbox/workflows/`'s grant, which every Sandbox project role holds (`serverless-workflows.md` §G), so
  `staging/studio/workflows.tf` attached the same three statements as `awsds-staging-workflows` for the
  stage's life. The second run, `JSSr2Br9Zsf2b26`, `SUCCESS` in 808 s after the user's apply: the operators
  created the Glue job `app-etl-<project id>` with the project tag and the processing job
  `app-etl-20261019T205205` on `ml.t3.medium`, Staging's first, which no statement of the `Workloads`
  document refused, its image pulled by digest from `awsds-prod-ecr-app-etl` in the role's `SageMaker`
  session; `report.json` read the sample's ten rows. The worker's calls left the AZ1 private subnet through
  Staging's `glue`, `sagemaker.api`, `kms` and `logs` endpoints, its `kms:Decrypt` direct through `kms`; the
  Glue and SageMaker sessions of the same role called from AWS's own addresses (`SUP-096`). The run created
  three log groups with no retention, `/aws/sagemaker/ProcessingJobs` (no CMK) and the Glue job's
  `datazone-<project>-dev/error` and `/output`, and SageMaker lineage entities, all removed at 8.1. The
  deploy identity's start ran at 4.3.
- **4.5** Stage 10's steps read against the CLI's deploy (iii) on 2026-10-19, from 4.2, 4.4, pass 5 and 7.1's
  measurements; 4.3 added the deploy identity's half on 2026-10-21.

#### Stage 10's steps against the CLI's deploy

| Stage 10 step | What D41's design builds | What the CLI's deploy into `deploy-staging` did (2026-10-19) | Verdict |
|---|---|---|---|
| 1.1, the workflow resource | `awscc_mwaaserverless_workflow` per application, its definition and code pinned by S3 version, the execution role, a log group `/awsds/<env>/wf/<app>` at 90 days, in Terraform's state | `workflow.create` called `CreateWorkflow`, then `UpdateWorkflow` at each redeploy (versions 1 to 3), with the project key; the log group `/aws/mwaa-serverless/<domain>-<project>/<workflow>` with no retention; a new `operatorFiles/<workflow>-<ms>.zip` per deploy, never pruned | Done outside Terraform's state, with a log group that never expires (`EXC-10`'s shape); `destroy`'s plan, read from the manifest and the service, stands where a Terraform plan would |
| 1.2, the network | `network_configuration` always, the two private subnets, the endpoint set | The CLI read the project's two subnets, security group and key from the `Tooling` environment and set them; the worker called through Staging's `glue`, `sagemaker.api`, `kms` and `logs` endpoints | Done by the CLI, from the project; the deploy role needs 4.3's DataZone reads for it |
| 1.3, the execution role | `awsds-<env>-wf-<app>`, enumerated permissions, `awsds-<env>-app-boundary`; the jobs under `awsds-<env>-job-exec` (D28) | The project role is every workflow's execution role and the Glue and processing jobs' role, carrying AWS's three managed policies and, added here, `sandbox/workflows/`'s grant, without which the first run was refused `glue:GetJob` | Not D28: one role per project, its permissions AWS's to change (Lesson 72), shared by every application in the project |
| 2.4, the definitions home | the rendered YAML and code under `workflows/<app>/<tag>/` of the account's outputs bucket, their `VersionId`s pinned, read back against the release's manifest | The files land under the project's `shared/<targetDirectory>/`, resolved in place at each deploy, no tag in the path and no version pinned; the lookups scan the whole `shared/` root (5.2) | Partly: a home with no release in its path and no isolation between applications; the bundle's SHA256 is Stage 8's `store-bundle`, and a stored bundle deploys only extracted beside a manifest (4.2) |
| 4.2, the API rung | `CreateWorkflow` and `UpdateWorkflow` from the release job, a workflow outside Terraform's state | The CLI is that rung: `CreateWorkflow`, then `UpdateWorkflow`, the service calling `kms:CreateGrant` and `GenerateDataKey` on the project key and `logs:DescribeLogGroups` in the caller's session (`SUP-257`) | Done, with DataZone reads Stage 10's rung does not need |
| D41 item 9, the Glue job | declared by the application slice in Staging and Production; the role holds no `glue:CreateJob` | Created by the operator at the first run, tagged with the project, its settings updated at each run (`update_config`), 7.1's included | Not item 9's Staging and Production form: the operator owns the job, as in `dev` and `test` |
| 3.1, the failure rule | an EventBridge rule on `aws.airflow-serverless` failures to the alerts topic | nothing | To build either way |
| 3.2, the diagnosis path | the service's APIs and the log group | The same APIs read 4.4's two runs (`get-task-instance`, its `LogStream`, the log group under the project key) | The same either way |
| 3.3, lineage | decision 9, Production's lineage | The Glue job posts its own events as the project role, through a `datazone` endpoint in the VPC (7.1) | Available in the project shape; Production needs the endpoint and a way past `DenyDataZoneEntirely` |
| 3.4 to 3.7, the chain layer | a state machine and a schedule per chain, the chain roles, the chain's failure rule | nothing: `run` starts one workflow and returns (ix); a non-member starts the workflow by IAM alone, with `kms:GenerateDataKey` and `Decrypt` on the workflow's key (0.4, vii) | To build either way; the chain role takes KMS on the project key, the workflow's key |
| Stage 8 3.5, the production gate | a blocking manual job before the Production leg | nothing: `deploy --targets <stage>` deploys the stage it is named | The pipeline's job either way |

#### The job `stage-18-deploy`

4.3's job on `stage-18-staging`'s `.gitlab-ci.yml`: manual, `needs: []` (the branch's workflow lint failed
since 7.1, and a failed stage skips every later job, manual ones included), `tags: [awsds-deploy]`,
`resource_group: app-etl-staging`, `timeout: 45m`. It read `v0.2.1`'s stored bundle with the deploy runner's
own role (`awsds-prod-runner-deploy`, Stage 8 decision 20) and checked it with `sha256sum -c`, extracted it
with the branch's manifest and workflow beside it, and read Staging's account, private subnets, the
project's security group (`datazone-<project id>-dev`) and key (`alias/awsds-staging-project`) at run time
as `awsds-deploy-staging`, so no account value sat in the file or in a CI/CD variable. It ran `deploy
--targets staging --skip-validation --no-events`, failed when the deploy's log named no network from the
`Tooling` environment (the line `Tooling VPC config`), then ran `run --workflow app-etl` and a
`get-workflow-run` loop to a terminal state, keeping `deploy.log`, `run.log` and `run.json` as artifacts. 7.2
added the branch's Glue script beside the manifest and the `DataLake` environment's `glueDBName`, read with
`list-environments` and `get-environment`, as `STAGING_TABLE_DATABASE`. Stage 19 step 4.9's legs and
`scripts/deploy-application.py` carry the recipe since.

### 5. Several applications in one project

- **5.1** `orchestration-demo`, an awsds-workflows example with a Python task (`demo-python-operator`),
  deployed into `deploy-staging` on 2026-10-19 from its own extracted bundle: it created
  `orchestration_demo_deploy_staging_demo_python_operator` under `orchestration-demo/python/`, its tag
  `Pipeline=orchestration-demo`, and changed none of `app-etl`'s files or its workflow.
- **5.2** The shared DAG id, 2026-10-19: `dagid-copy`, its workflow named `app-etl` with `dag_id: app-etl`,
  read and rewrote `app-etl/workflows/app-etl.yaml` (a byte-identical new version) and was created from
  `app-etl`'s definition: the scan covers the whole shared root, since it reads `target_directory` where the
  manifest's model carries `targetDirectory`, and the first file in listing order wins a name or a DAG id,
  `app-etl/` listing before `dagid-copy/` (`SUP-287`). `app-etl`'s redeploy read its own file and took
  version 2.
- **5.3** `destroy --targets staging` on `orchestration-demo`'s manifest (`project.create: false`, the catalog
  declared only with `disable: true`), 2026-10-19: its plan held its workflow and its two prefixes, and
  `--force` deleted those three, the catalog skipped; `app-etl`'s workflow, runs, Glue job and files
  survived, and the demo's `operatorFiles/` copy and log group stayed. `dagid-copy`'s plan held `app-etl`'s
  Glue job, read from the copy's definition, so decision 8 removed the copy's workflow and its `dagid-copy/`
  prefix by direct calls (21:34Z), its `operatorFiles/` copy and log group left as `destroy` would leave
  them.
- **5.4** One project per application (decision 6), answered 2026-10-19 by reading. AWS publishes 1,000
  projects and 1,000 environments per account and Region in SageMaker Unified Studio (*"the depletion of
  resource quotas in one project can affect all other projects within the account"*) and 1,000 environments
  per DataZone domain; MWAA Serverless allows 100 workflows, 50 versions of each (`SUP-266`), 100 concurrent
  runs and 76,800 MB of code storage per account and Region, which every application spends whatever the
  project count. Staging's quotas, read 2026-10-18, are AWS's defaults, Service Quotas lists no project
  quota, and SageMaker's `Total domains` read 10 against a default of 2. The `deployment` profile creates no
  SageMaker AI domain, so 1,000 environments per domain bounds it rather than the domain quota. Each project
  adds 3.3's thirteen stack resources, of which only the log group's storage bills at rest, and its own
  `shared/` prefix and role, both named by the project id, so one project per application removes pass 5's
  collision by construction and gives each application a role of its own, the nearest this shape comes to
  D28's per-workflow role. Unmeasured, by decision: whether a second project's provisioning rewrites
  Staging's Lake Formation admins, which the first set through `PutDataLakeSettings`, a full-replace API
  (Lesson 60).

### 6. A person in the project (D18)

- **6.1** The data scientist as a member (iv, xi), 2026-10-20 and 2026-10-21, with the environment down
  (decision 9). `PROJECT_CATALOG_VIEWER`, the narrowest designation the API lists, was refused, *"Project
  member with designation PROJECT_CATALOG_VIEWER cannot be added to project in V2 domain"*, as were
  `PROJECT_CATALOG_CONSUMER` and `PROJECT_CATALOG_STEWARD` (decision 10, `SUP-161`); AWS's guide names two
  project roles, Contributor and Owner, both on the project's credentials. The Data Scientist User joined as
  `PROJECT_CONTRIBUTOR` and signed in from a separate browser profile, since a CLI login answered in a
  browser holding a portal session ends that session. The portal showed the project, its members and both
  Glue databases; Workflows answered *"This tool is not available for this project: Spaces are not enabled
  in this project profile."* (`SUP-160`), so no workflow and no run shows in a `deployment` project. The
  writes, 2026-10-21: `CreateProject` from `deployment` refused (`AccessDenied`, the wizard listing the
  profile all the same), the root domain unit granting it to Staging's InfrastructureAccess session group
  alone and `OVERRIDE_PROJECT_OWNERS` to nobody; a folder in the project's storage and a querybook
  (`CreateNotebook`, `CreateCell`) created, both as the project role in a session named
  `<profile id>@<environment id>` (`SUP-189`); the querybook's `StartNotebookCompute` refused on the
  account's quota of 0 `sc.t3.medium` querybooks (`SUP-182`); no member or role control offered. The
  membership was deleted and read gone at 00:15:51Z.
- **6.2** The boundary on the project role (vi), read and applied 2026-10-21 (decision 11). DataZone assumes
  the project role for the person's portal session with her DataZone profile id as `aws:SourceIdentity` and
  `datazone:userId` as a session tag, the session's calls coming from the browser's public address, and the
  workers' sessions (`AmazonMWAAServerless`, the Glue and SageMaker ones) carry neither (`SUP-194`).
  `staging/studio/person-session.tf`, `awsds-staging-person-session-deny` on the project role, held four Deny
  statements conditioned on `aws:SourceIdentity` (the projects bucket's objects, the workflows, the jobs and
  tables, the notebooks), applied by the user at 00:39Z; the person's folder `teste-6.2` and the querybook's
  compute were then refused *"with an explicit deny in an identity-based policy"* naming it. DataZone sets
  the source identity on every session it opens on the project role, a person's being one case: at 4.2's and
  7.1's deploys it opened them for InfrastructureAccess's `IAM` user profile, each calling
  `athena:GetWorkGroup` alone, and for a data source's run it opens `SYSTEM@<environment>`, source identity
  `SYSTEM`, which called `glue:GetDatabase`, `GetTables` and `lakeformation:GetResourceLFTags`, none refused.
  The deny binds those sessions and no worker's; the subscription fulfilment's `AWSDataZone-Subscriptions`
  sessions carry no source identity, so their `glue:PutResourcePolicy` passed on 2026-10-22. A call those
  DataZone sessions make that the deny names, an object written to the projects bucket or a Glue or
  SageMaker write, is refused for a member's or a `SYSTEM` operation as for a person's.

### 7. Lineage and the catalog (D26)

- **7.1** Lineage from a Staging Glue job (x), 2026-10-19. The job is Glue 6.0 and the project role already
  held `datazone:PostLineageEvent` through `SageMakerStudioProjectUserRolePolicy` v75, so the OpenLineage
  settings SageMaker Unified Studio documents for a Glue job went into `app-etl`'s workflow alone (the job's
  `--conf`: `spark.extraListeners=io.openlineage.spark.agent.OpenLineageSparkListener`, transport
  `amazon_datazone_api`, the domain id, `spark.glue.accountId`), the settings
  `examples/app-etl/workflows/app-etl.yaml` carries. Run A, with no endpoint: the job succeeded and every
  post failed *"Network is unreachable"*, no event and no CloudTrail call in either account (`SUP-097`).
  `staging/egress/` then gained `datazone`. Run B: 12 events `SUCCESS` (4 `START`, 4 `RUNNING`, 4
  `COMPLETE`), posted by the role's `GlueJobRunnerSession` through the new endpoint, S3 dataset nodes and
  job-run nodes the domain links, the same 12 read again after a delay; no graph in the portal, since no node
  is an asset. The workflow lint wants every variable a workflow names defined in every stage, so an
  application posting its lineage defines the account (`ACCOUNT_ID`) in each stage.
- **7.2** A subscription across accounts (x, decision 5), 2026-10-20 to 2026-10-22, revoked at 8.1. AWS's
  pages, read 2026-10-17, set the publishing side's terms: the table Lake Formation-managed, its location
  registered in Lake Formation or hybrid mode with no `IAMAllowedPrincipals`, the publishing project's role
  holding `DESCRIBE` and `SELECT` with the grant option, and no LF-TBAC; the subscriber gets `SELECT`, and a
  resource link cannot be subscribed to, so the subscriber cannot republish what it receives. Every path those
  pages document puts a project in the table's account. Staging held no Glue database and its Lake Formation
  admins were the two SMUS roles alone, so no principal this repository writes could create the table; the
  user chose path A, `DataLake` in the `deployment` profile on demand, whose provisioning role, a Lake
  Formation admin, creates the project's database and its grants. The first environment, `c2ej62w956q2a8`,
  failed on `lakeformation:CreateLakeFormationOptIn`, which `AmazonDataZoneSageMakerManageAccessRolePolicy`
  does not grant; `staging/studio/manage-access.tf` attached `AmazonDataZoneGlueManageAccessRolePolicy`, at
  its `service-role/` path, to the manage-access role (`SUP-173`), which gives that seat `GrantPermissions`,
  `RevokePermissions` and `RegisterResource` on `*`. The second, `d6ogysnx78dguo`, was `ACTIVE` at 02:02:28Z
  on 2026-10-20: the database `glue_db_d6ogysnx78dguo`, `LocationUri` `…/dev/data/catalogs/`, the
  project-conditioned grants and the manage-access role's grantable ones, and a Glue data source scheduled
  daily at 02:02 UTC. The failed environment's database survived its deletion (`SUP-172`).
  1. **The table**, 2026-10-22. On the measurement branch the Glue task gained `--enable-glue-datacatalog` and
     wrote its result with `saveAsTable` when the run names `--TABLE_DATABASE` and `--TABLE_NAME`; since
     `v0.2.1`'s script writes no table, 4.3's job copied the branch's beside the manifest. The run
     `yOhIv1kI8QInkMp` made one `glue:CreateTable` by the project role's `GlueJobRunnerSession`, no source
     identity and no error: `trades`, a `MANAGED_TABLE` at `…/d1veybt5oak4uo/dev/data/catalogs/trades`. The
     provisioning role's `CREATE_TABLE` on the database, conditioned on `context.datazone.projectId`,
     admitted the Glue job's session, which carries no session tag, so decision 14's fallback did not run:
     the conditioned entries match a session of the role that carries no tag [inferred], as the data
     source's `SYSTEM` session did on the same database. `glue get-table` reads no existence for a table
     (`SUP-110`).
  2. **The asset**, 2026-10-22: `start-data-source-run` (the source publishes nothing on import), `SUCCESS`
     in 2 s with one asset, `trades`, the run's `SYSTEM` session of the project role calling
     `glue:GetDatabase`, `GetTables` and `lakeformation:GetResourceLFTags`; the listing published as the
     project's owner, `ACTIVE` 9 s after `create-listing-change-set`. The schedule's first run, on
     2026-10-21 at 02:09:39Z, started seven minutes past its cron minute and ended `SUCCESS` with no asset
     over the empty database.
  3. **The subscription**, 2026-10-22: requested from `test-experimentation`, whose `DataLake` environment is
     the target on that side, by the Data Scientist User, its owner, and approved with
     `accept-subscription-request` by Staging's InfrastructureAccess, the project's owner, at 00:41:38Z. The
     grant read `COMPLETED` at 00:42:53Z with Staging at `CROSS_ACCOUNT_VERSION` 1, since DataZone's grant
     carries version 5 in its own parameters (decision 12). Both `DataLake` targets name their project's role
     as the manage-access role and `abac:CURRENT_PROJECT` as the authorized principal, so the fulfilment
     acted as each side's project role, in `AWSDataZone-Subscriptions` sessions with no source identity, and
     took no Lake Formation seat. In Staging it granted `SELECT` on `trades` to Sandbox's `IAMPrincipals`
     under `test-experimentation`'s `context.datazone.projectId`, created the RAM share
     `LakeFormation-V5-SZM42MYX4P` of Staging's `catalog`, `database/*` and `table/*/*`, and put three
     per-resource Glue policies naming Sandbox's account (`SUP-195`); in Sandbox it created the resource link
     `trades` and granted `DESCRIBE` on it under the project's context. Both accounts' Data Catalog
     encryption is `DISABLED`, so the rule against sharing a catalog under Glue's service-managed key did not
     apply.
  4. **The read** (decision 13), 2026-10-22: `test-experimentation`'s query editor, as the Data Scientist
     User, read `trades` through the resource link with no space and no compute: `sqlworkbench:ExecuteQuery`
     as the project role, then Athena in the project's workgroup and Lake Formation's `GetDataAccess` in both
     accounts, no error, Sandbox's environment down.
- **7.3** Redshift is read, not measured: Staging has no warehouse, and a Sandbox project reading a governed
  Redshift table is INT-24's. AWS's pages, read 2026-10-17: a subscription to a Redshift asset across accounts
  adds a datashare that the producer side authorizes and the consumer side associates, with both accounts
  associated, both warehouses encrypted and RA3 or Serverless, and the subscribed tables appear as views in
  the consumer's warehouse; a direct datashare, with no DataZone, gives a database of `SELECT` only. The pages
  name no Lake Formation step on either path.

### 8. The unwinding, then the verdict

Pass 8 ran on 2026-10-22 with the environment down (decision 18): the reverse of passes 1 to 3 in 6b pass 1's
order, each step read back before the next. The project went before its configuration and the configuration
before the association, since an incomplete configuration pins its projects both ways (Lesson 39). The log's
batches are C1 for 8.1, C2 for the applies of 8.2 and 8.3 and the disassociation, C3 for 8.5, the bucket and
Lake Formation's settings, C4 for the applies of 8.6 to 8.8, and C5 for the readings. Every plan regenerated
its tfvars first, since `blueprints_enabled` follows the tree that generated it (`terraform-changes.md`).

- **8.1** What the project held, then the project, 01:06Z to 01:13Z, Claude's calls authorized ahead (decision
  15). The user's apply of the first unwinding commit had emptied `project_roles` in `staging/studio/`, so the
  workflows grant and the person-session deny left the role before the project's deletion and the stack
  deleted a role carrying only its own policies. In order, each read back:
  - 7.2's subscription revoked with `revoke-subscription --no-retain-permissions`, read gone on both sides in
    about a minute: no table in Sandbox's database, no Lake Formation row and no RAM share there,
    `LakeFormation-V5-SZM42MYX4P` `DELETED`, and the per-resource policies removed by three
    `glue:DeleteResourcePolicy` 39 s after the call, which `glue get-resource-policy` cannot show (`SUP-195`,
    `SUP-099`); the listing unpublished, the asset and the data source deleted.
  - The application by direct calls, the CLI's `destroy` having been read at 5.3: `mwaa-serverless
    delete-workflow` and `glue delete-job`.
  - SageMaker's lineage for the five processing jobs, the 20 associations before the five trial components and
    four artifacts; the jobs themselves stay, as SageMaker keeps them.
  - The project, with `delete-project --skip-deletion-check`: both environments' stacks deleted the project
    role, the security group, the Glue connections, the Athena workgroups, the schedule group and the Access
    Grants location, and left the log group and both Glue databases (`SUP-165`, `SUP-172`, `SUP-174`).
  - The databases: Staging's InfrastructureAccess joined the Lake Formation admins by a `PutDataLakeSettings`
    keeping the two SMUS roles and every other field, its seat the role's ARN with the
    `aws-reserved/sso.amazonaws.com/` path, the form Sandbox's settings hold; it granted itself `DROP` on each
    database and deleted both, each then `EntityNotFoundException` (`SUP-110`).
  - The rest: the Access Grants instance `default`; `AWSServiceRoleForAmazonAthena` with
    `delete-service-linked-role` (decision 17); seven log groups with no retention, the three
    `/aws/mwaa-serverless/…`, `/aws/sagemaker/ProcessingJobs`, `datazone-<project>-dev` and its `/error` and
    `/output`, which closed `EXC-21`. `AWSServiceRoleForAmazonMWAAServerless` stayed for Stage 10's
    verification iii.
  - The domain keeps what no delete API reaches, read and recorded: the `IAM` user profiles of the project
    role and of `awsds-deploy-staging`, the deploy role's group profile `9bead345-…` and 44 lineage events.
- **8.2** The `deployment` profile and its grant left `governance/` in one edit with the `SMUS_ASSOCIATED`
  and `SMUS_DEPLOYMENT_MEMBERS` rows (one list alone flips `profiles_enabled`, 6b step 1.6), the switch, the
  `staging` alias and its two data sources, and `./aws/studio.py`'s `WINDOW_PROFILE_NAMES`; applied by the
  user as `awsds-infra-data`, 2 destroyed, `experimentation` unchanged. `SMUS_DEPLOYMENT_MEMBERS` stayed,
  empty.
- **8.3** `Tooling`'s and `DataLake`'s configurations and their grants destroyed in `staging/studio/` by the
  user as `awsds-infra-staging` while the association existed, since only the member deletes them: 4
  destroyed, and the project key's policy changed in place as the domain's statements left.
- **8.4** `Staging Account` disassociated by the user in the console, 2.1's path → Disassociate (6b step 1.4).
- **8.5** Read back: from Staging, `list-environment-blueprint-configurations` answers
  `UnauthorizedException` (`SUP-152`), Staging receives no RAM share, and the domain's
  `DataZone-EXTENDED_ACCESS-…-ORG-ONLY` names Sandbox alone; `./aws/studio.py` passing, `US-2` seeing no
  domain from Staging.
- **8.6** The rest of `staging/studio/`. The projects bucket comes from `terraform-modules/s3-bucket`, which
  fixes `prevent_destroy = true` and `force_destroy = false`, so `terraform destroy` refuses the slice and a
  bucket holding objects refuses the apply: the bucket's 108 versions and delete markers were deleted first,
  and the slice was applied from the working tree with its resource files moved out, 6b step 1.7's form
  (`terraform-changes.md`, Recipe G), 17 destroyed. The folder, its `layers.py` rank and row, its `backend.py`
  emission and its rows in conventions §6 and `NETWORK.md` §2.1 went with the third unwinding commit. Before
  the destroy, Staging's Lake Formation settings were put back by a `PutDataLakeSettings` carrying every field
  (a full replace, Lesson 60): no admin, `CROSS_ACCOUNT_VERSION` 1 and `SET_CONTEXT` `TRUE` as before the
  stage, both default lists empty, and `AllowFullTableExternalDataAccess` back to `false`. The project key
  entered `kms-key-v0.1.0`'s 30-day window, deletion date 2026-11-21.
- **8.7** The SCP restored: the fourth unwinding commit reversed `0af41075`'s hunks (the condition, the
  placeholder, its resolution and precondition, the README, the battery's rows) and `POLICIES.md`'s row; the
  user's apply updated the `Workloads` document in place, 2,571 to 2,499 characters. The battery's phase `ou`
  at 01:53:42Z read nothing unexpected, Staging's `datazone:ListDomains` `DENY-SCP`, and ran Stage 9 3.5's
  seven instance-preference rows for the first time, each as expected (`SUP-245`); `./aws/org-policies.py`
  and `./aws/studio.py` passing, `US-6` reading Staging's `datazone` reads denied. `EXC-20` closed.
- **8.8** The repositories closed: the fifth unwinding commit removed `awsds-deploy-staging`'s three inline
  documents from `staging/foundation/` (3 destroyed by the user's apply) and `datazone` from
  `staging/egress/`'s `extra_services`, with `layers.py`'s `staging/egress` row, `PRICING.md` §3's Staging
  row and `NETWORK.md`'s paragraph on the endpoint. The user deleted `stage-18-staging` in GitLab once 7.2's
  last run was read (decision 16); the local branch `claude/stage-18-unwind` was deleted, and the two clones
  under `$HOME/tmp/` read gone on 2026-11-21. `data-governance/governance/`, `staging/foundation/`,
  `sandbox/foundation/`, `production/tooling/` and `identity/org-policies/` re-planned `No changes`.
- **8.9** The verdict (decision 7), taken 2026-10-22 by the user on Claude's recommendation: **D41 item 2
  kept**, the pipeline deploying the bundle itself, no project in Staging or Production. The alternative
  works (i, v, vii, x), and its price falls on the controls this estate treats as load-bearing: the project
  role, AWS's managed policies shared by every application, in place of D28's per-workflow role (iii); the
  workflow outside Terraform's state and its Glue job owned by the operator (4.5); one shared root between
  applications (viii); `datazone:*` carved out of `Workloads` for good, the SMUS roles seated as Lake
  Formation admins and `AllowFullTableExternalDataAccess` turned on (ii); no read-only member (iv, vi); a
  subscription sharing the producer's whole catalog (x, `SUP-195`); residues at every teardown (8.1). What it
  gives is reachable on D41's path: the network resolution and the API rung are calls the release job makes
  (Stage 10 1.2, 4.2), following a run is a `get-workflow-run` loop (4.3), and a non-member starts a
  workflow by IAM and the workflow key alone (vii). D41's section "Where production runs" carries the
  comparison row by row and why item 2 was kept; `SMUS.md`, `POLICIES.md` and Stage 10 carry the verdict.
  The trigger that reopens item 2 is `DenyDataZoneEntirely`'s own, the first time Production must publish a
  data product of its own, with x and ii its measured price; Stage 19 decision 6 (b) reopened it on 2026-10-31,
  accepting that price. Two readings for a deployment profile: it carries the blueprints the applications use
  at run time, not the experimentation profile's developer tools, so every blueprint whose connections or
  resources the manifests and workflows name (`Tooling` for 4.2 and 4.4, `DataLake` for 7.2's table), since
  the CLI fills `{proj.connection.X}` from the target project's connections (its code, read 2026-10-20; what
  it does when one is missing is unmeasured); and with spaces off no person sees the workflows or their runs
  in the portal, diagnosis going through the console and the APIs, while the portal's Workflows would cost a
  SageMaker AI domain in the account and a `CreateDomain` carve-out in `Workloads` (decision 1).

## Cost

The stage's spend, read from Cost Explorer on 2026-10-22 (Staging, 2026-10-17 to 2026-10-21, estimated):
USD 1.52, of which AWS Config 0.71 (the configuration items of the stage's creates and deletes), VPC 0.44
(the endpoints of the sittings), KMS 0.19, Glue 0.06, MWAA Serverless 0.06 and DataZone 0.02. At rest a
deployment account bills the project key, one customer-managed key, and each project its log group's storage
(5.4); a `DataLake` data source bills each completed run in compute units. The rates are `PRICING.md`'s.

## Decisions due while executing

1. **The base blueprint** (1.1, 2.4, 3.1). Taken 2026-10-19 by 2.5's second apply and 2.7, revising the
   recommendation of 2026-10-17 (`ToolingLite` first) on the two templates: **`Tooling`, with `enableSpaces`
   false and not editable in the `deployment` profile**. `ToolingLite`'s template
   (`ToolingLiteDefault-prod-20260723`) creates `AWS::SageMaker::Domain` with no condition and no project role
   (`executionRoleArn` is a parameter), no log group and no Lake Formation registration, so it needs the
   `CreateDomain` carve-out and brings less. `Tooling`'s (`ToolingDefault-prod-20260918`) creates the
   SageMaker AI domain only under `sageMakerDomainRequired`, `isDefaultTooling` and `enableSpaces ==
   "true"`; with spaces off it creates the project role under the configuration's boundary, the log group,
   the security group, the Glue connections and the Lake Formation registration of the project prefix,
   exports the VPC, subnets, security group and key the CLI reads, and calls no `CreateDomain` (`SUP-160`);
   with spaces on it needs the carve-out, and Staging's quota admits ten such domains (5.4). **A custom
   Tooling blueprint is a third candidate since 2026-10-09**: a CloudFormation template this repository
   writes, registered with `CreateEnvironmentBlueprint --blueprint-category TOOLING` (no CloudFormation type,
   so a hand object). The guide's minimum template for an Identity Center domain holds a bucket, a log group,
   the project role and the three default connections and no SageMaker AI domain, so it needs no
   `CreateDomain` carve-out; it must expose `privateSubnets`, `securityGroup` and `kmsKeyArn`, from which the
   CLI 1.0.9 takes a workflow's subnets, security group and key, or the workflow is created outside the VPC
   under a service-managed key.
2. **The carve-out's form** (1.1). Taken 2026-10-19 as recommended: **by account, for the stage's window**,
   since which principals call `datazone:*` in a deployment account is what 3.3 measures. A carve-out by
   principal, from 3.3's list, is the form a permanent one would take. Moving Staging out of `Workloads` is
   refused: it would drop every job-settings deny with it.
3. **Who creates the project, and who owns it** (2.6, 3.1). Taken 2026-10-19 by 2.7's applies:
   **`awsds-infra-staging`, with `datazone create-project`, and no manifest says `project.create: true`**,
   since with `create: true` the CLI's `destroy` deletes the whole project (0.1), so removing one application
   could take the other's project with it, and AWS's rollback guide calls `create: false` the typical
   production setup. The profile's grant names that role's session group; `awsds-deploy-staging` joined as an
   owner at 4.3, and no person was a member outside 6.1.
4. **Whether 4.3 runs as `awsds-deploy-staging`** (4.3). Taken 2026-10-19 by the user: **yes**, since the
   variant under test is a project the pipeline deploys into with no person in it, and the actions the role
   gains are the price of adopting it. Its cost, a protected branch in `awsds/app-etl` for the window and an
   amendment of the deploy role, was removed at 8.8.
5. **Whether 7.2's subscription runs** (7.2). Taken 2026-10-19 by the user: **yes, on sample data only**:
   INT-23 was unexercised, and the user's third line asks whether a Sandbox project reads what a production
   project publishes. Its path, taken 2026-10-20: `DataLake` in the `deployment` profile, the project's own
   database (path A).
6. **A second project for 5.4** (5.4). Taken 2026-10-19 by the user: **read only**, the role, the storage and
   the stack being per project by construction and the quota and the cost readings; the Lake Formation admins
   under a second provisioning left unmeasured.
7. **The verdict** (8.9). Taken 2026-10-22 by the user to the recommendation (*"Decisão 7: mantenho o item 2
   da D41, como recomendado."*): **D41 item 2 kept**, 8.9's reasoning. The alternative was item 2 reopened, a
   project in each deployment account, Stage 10's 1.1, 2.4 and 4.2 rewritten around the CLI, and the
   permanent carve-out by principal from 3.3's list.
8. **How `dagid-copy` is removed** (5.3). Taken 2026-10-19 by the user: **the copy's workflow and its
   `dagid-copy/` prefix removed by direct calls**, `mwaa-serverless delete-workflow` and `s3 rm`, which reach
   nothing of `app-etl`'s. The copy's `destroy` plan, read from its definition, which is `app-etl`'s, already
   showed `app-etl`'s Glue job; running it would have deleted that job and its run history to repeat the
   reading.
9. **When 6.1 runs** (6.1). Taken 2026-10-20 by the user: **with the environment down, before 4.3**, since 6.1
   needs the portal and the control plane alone, both reached by identity (D39), and decisions 3 and 4 want
   4.3 in a project with no person in it, so 6.1 ends with the membership deleted and read gone. Adding and
   deleting the membership are the owner's writes, the user's while the classifier refuses Claude a
   membership grant (*Permission Grant*).
10. **The designation 6.1 continues with** (6.1), after the domain refused `PROJECT_CATALOG_VIEWER`. Taken
    2026-10-20 by the user: **`PROJECT_CATALOG_CONSUMER`, then `PROJECT_CATALOG_STEWARD`, each refused the same
    way, then `PROJECT_CONTRIBUTOR`**, the narrowest the domain admits, so whatever write the person's
    project credentials land is 6.1's measurement and 6.2's trigger. D18 gives the person no write in Staging;
    the membership suspended that for 6.1's minutes.
11. **The deny on a person's session** (6.2). Taken 2026-10-21 by the user: **written then in
    `staging/studio/`**, an identity policy on the project role beside `awsds-staging-workflows` denying, when
    `aws:SourceIdentity` is present, the writes a person's session can make: objects under the project's
    prefix, the workflow's and its jobs' writes (`airflow-serverless`, `glue`, `sagemaker`), and DataZone's
    notebook and cell writes. The alternative left the deny to the verdict, which needs it only if D41 item 2
    is reopened.
12. **Staging's cross-account version at the approval** (7.2 step 3). Staging's Lake Formation read
    `CROSS_ACCOUNT_VERSION` 1, the value 6b's unwinding wrote on 2026-09-06; Lake Formation needs version 3 to
    share with an IAM principal in another account, and AWS's DataZone pages name no version. Taken
    2026-10-21 by the user: **approve at version 1 and read the fulfilment**, a refusal being the measurement,
    with version 4 by a `PutDataLakeSettings` carrying every other field (Lesson 60) as the fallback. The
    fulfilment passed at 1 (7.2 step 3).
13. **The door of 7.2's read** (7.2 step 4). Taken 2026-10-21 by the user: **`test-experimentation`'s query
    editor**, as the Data Scientist User, reading the subscribed table as the project role through SQL
    Workbench, Athena and Lake Formation with Sandbox's environment down. The alternative, a notebook in a
    space, also crosses the space's endpoints and the proxy, at the price of `make up ENV=sandbox` and a
    running space.
14. **A refused `CreateTable`** (7.2 step 1). The provisioning role's `CREATE_TABLE` on the database is
    conditioned on `context.datazone.projectId`, then unmeasured for a Glue job's session. Taken 2026-10-21
    by the user: **on a refusal, InfrastructureAccess joins Staging's Lake Formation admins and grants the
    project role `CREATE_TABLE` on the database and `DATA_LOCATION_ACCESS` on the project's `dev/` prefix with
    no condition, both gone with the databases at 8.1**. The `CreateTable` passed, so it did not run.
15. **Claude's writes, authorized ahead** (passes 7 and 8). Taken 2026-10-21 by the user: **Claude's writes
    of 7.2 and pass 8, and the battery at the end of pass 8, authorized in chat before the sitting**, as the
    infrastructure user in `Staging Account` with `InfrastructureAccess` (`awsds-infra-staging`); the applies
    and the membership stayed the user's, as the classifier requires.
16. **8.8's GitLab half in the sitting** (8.8). Taken 2026-10-21 by the user: **yes**, `stage-18-staging`
    deleted in `awsds/app-etl` once 7.2's last run was read, ending the deploy runner's reach to that branch
    (Lesson 67) the same day.
17. **The Athena service-linked role and the stage's log groups** (8.1). Taken 2026-10-21 by the user:
    **both deleted**: `AWSServiceRoleForAmazonAthena` was created by the provisioning and never used, and a
    service creates its service-linked role again when needed; the log groups held the sample runs' logs
    alone, and their deletion closed `EXC-21`.
18. **When pass 8 runs** (8.1 to 8.8). Taken 2026-10-21 by the user: **the sitting's day, with the environment
    down**, since the data source billed each completed daily run until 8.1, `EXC-20`'s carve-out held until
    8.7, and `main` takes the unwinding commits right after their applies.
