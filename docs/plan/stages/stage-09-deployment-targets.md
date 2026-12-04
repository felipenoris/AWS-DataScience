# Stage 9 — Deployment target platforms, producer path

| | |
|---|---|
| **Status** | **Done 2026-11-23**, closed on the user's direction ([`promotion.md`](../runbooks/promotion.md) §N.6 item 12; [the log](../../log/log-stage-09-deployment-targets.md)). Production holds the lake's governed write and the drop-box pickup (step 2), the Model Registry, the job role and the escape hatch (steps 3 and 6), and the governed Redshift warehouse, whose datashare Data Governance registers and a Sandbox project reads (step 9, INT-24). Staging holds its own catalog, buckets and key, and reads the governed lake in place, read-only (decision 3, D20 amended, `TM-25`). The `Workloads` OU document refuses a SageMaker job without its settings, whoever submits it (decision 9). R2 deployed four applications into both targets on 2026-11-23 (Stage 8's log), and `DT-8` passed the same day on each application's shape. Later stages changed what follows: since Stage 19 step 4.6 (2026-11-11) each target's Lake Formation administrators are three, the deployment project's two SMUS roles beside `InfrastructureAccess` (`SUP-170`); Stage 19 item 31 removed `app_outputs` with its grants (2026-11-17, `AWS_STATE.md`); since release F the applications' jobs run as each deployment project's role (Stage 19 decision 6 (b)), the warehouse load among them, and `awsds-prod-job-exec` keeps its Lake Formation grants and runs the producer proof; since Stage 17 step 9.11 (2026-11-23) the registry holds `app-ml`'s family alone, a task registers its versions as the deployment project's role, and no Staging principal reads it. **Owed**, moved 2026-11-23: verification xvii to [Stage 17](stage-17-sandbox-machine-learning.md) 9.8, whose endpoint increment (its decision 18 (b)) brings `sagemaker.runtime` back into both targets; to [`promotion.md`](../runbooks/promotion.md) §N.5, *No step provokes them yet*: vi's cancel, ix's `VPC-Workloads` branch and off-endpoint refusal, xv's deploy- and execution-role halves, xxiii's managed workgroup size and `CreateCluster` half, xxvii's cancel and xxviii's commit without `glue:UpdateTable` |
| **Prerequisites** | Stage 3: `production/foundation/` and `production/workloads/` with their `[P]` gateway endpoints. Stage 5a: the lake, the LF settings under `DL-5`'s guard, the drop-box statements written against this stage's role name. Stage 8 pass 1: step 3's resource policies name `awsds-deploy-prod` and `awsds-deploy-staging`, and a resource policy naming a principal that does not exist fails at put time; Stage 8's full chain for pass 5. 6b and 6c: Staging and the three Production VPCs. For step 9: [5b](stage-05b-redshift-serverless.md) (the warehouse slices and their readings, its verification (i) answered with two subnets) and [6h](stage-06h-redshift-connection.md) (the database users and grants measured through both doors). [Stage 18](stage-18-staging-deployment-project.md) ran on pass 1's `Workloads` document and its battery |
| **Consumes** | [D13](../decisions/D13-lake-formation-enforcement.md), [D14](../decisions/D14-supply-chain-account.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D18](../decisions/D18-data-scientist-access.md), [D19](../decisions/D19-derived-zone.md), [D20](../decisions/D20-staging-account.md), [D22](../decisions/D22-data-governance-account.md), [D25](../decisions/D25-drop-box-consumer.md), [D28](../decisions/D28-workflow-contract.md), [D31](../decisions/D31-approver-read.md), [D38](../decisions/D38-single-egress-hub.md), [D39](../decisions/D39-access-by-identity.md), [D40](../decisions/D40-redshift-warehouse.md) |
| **Proves** | [INT-03](../integrations.md) **the write share** (the two read shares are Stage 5a's); [INT-05](../integrations.md) (the Production branch, anchored on `VPC-Workloads`, and the persona's principal branch); [INT-06](../integrations.md); [INT-07](../integrations.md) **in part**, the model-registry read half, which absorbed INT-04 at 6b (the image half is Stage 8 step 3.2's), retired 2026-11-23 by Stage 17 step 9.11; [INT-10](../integrations.md) **the pickup half** (the writer and maintenance halves are Stage 5a's); [INT-24](../integrations.md), a Sandbox project reading a governed Redshift table that lives in Production |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

---

**Objective:** what Staging and Production need in order to run promoted artifacts, and the governed write
path through which Production becomes the lake's only producer (D22). Stage 8 built the promotion machinery
and ran its pass 4 on these platforms (its decision 23). **Scope (D14):** Production's networking is Stage
3's and 6c's, the registries Stage 7's and the deploy credential layer Stage 8's; this stage holds the data
platform, the SageMaker runtime and the sharing model.

## What this stage built, and in which accounts

| Where | What | Layer |
|---|---|---|
| `production/sagemaker/` | the Model Registry's package groups and their resource policies (D28 item 6); `awsds-prod-job-exec`; the escape hatch `awsds-prod-debug` and its alarm; the SageMaker and Glue job log groups, pre-created with a retention (3.1); the jobs' security group and Glue connection (decision 12); 2.4's proof job `awsds-prod-producer-proof`, its script under `proofs/` | `[P]` |
| `data-governance/data/` (amended) | the read shares to Production and Staging; Production's named governed write on `curated`, with grant option (INT-03); the trusted-network entries for Staging's and `VPC-Workloads`' gateway endpoints (1.4); `curated.trades` and its LF-Tags, declared before its first write (2.1); the warehouse datashare's association and federated database (9.5, `warehouse-share.tf`) | `[P]` |
| `production/data/` | the `consumer-data` call (the account data CMK `alias/awsds-prod-data`, the LF settings, the resource links, the regrants) and what `consumer-data-v0.6.0` does not supply: `awsds-prod-outputs`, the results bucket `awsds-prod-derived` and the enforced workgroup `awsds-prod-athena` (decision 11); the persona policy `awsds-prod-data-scientist` (`persona.tf`, 5.1). Its README indexes every `Sid` and grant | `[P]` |
| `staging/data/`, `staging/sagemaker/` | 1.1-1.3's shape without the write: the `consumer-data` call with the read share's links and read regrants under `alias/awsds-staging-data`, `awsds-staging-outputs` (Stage 10 decision 17), `awsds-staging-derived` and `awsds-staging-athena` (decision 11), no mirror (decision 3); `awsds-staging-job-exec`, its job log groups, security group and connection (4.3). Staging had no SMUS until Stage 19's deployment project (`staging/studio/`, 2026-11-11, its decision 6 (b)) | `[P]` |
| `production/workloads-egress/`, `staging/egress/` | the interface endpoints a job calls where there is no default route, one set for both VPCs, and the DNS Firewall in both (3.3a, 4.3a); each slice's `main.tf` holds the set and each entry's reason. Production's takes the optional `redshift` group (`redshift-serverless`; `redshift-data` only if a job inside the VPC uses the Data API) with `GROUPS=redshift` | `[E]` |
| `production/warehouse/` (rank 53) | the data half of D40's governed warehouse: the namespace `awsds-prod-warehouse` under `alias/awsds-prod-data`, its admin secret, the three audit log groups, the namespace role, the security group, the alarms, and the datashare's authorization (`datashare.tf`) | `[P]` |
| `production/warehouse-compute/` (rank 54) | the workgroup at `base_capacity = 4` in `VPC-Workloads`' private tier and its usage limit, in one apply. `[E]` because Redshift Serverless has no pause; RMS storage bills while it is down | `[E]` |
| `identity/sso/` | `awsds-prod-data-scientist` attached to `DataScientistProdAccess`, with `lakeformation:GetDataAccess` and the shared Redshift-deny fragment `redshift_denies` inline (5.1) | `[P]` |
| `identity/org-policies/` | the job settings and the serverless-inference deny in the `Workloads` OU document (3.5, 3.7), with their battery rows | `[P]` |
| `scripts/` | `backend.py`/`layers.py` rows: the data and sagemaker slices of both targets and `production/warehouse/` are `[P]`, refused by `make up`/`down`; `production/warehouse-compute/` is `[E]`, with `usd_per_hour = 1.44` as its ceiling | — |

**Contracts this stage fixes**, each read by `./aws/deploytargets.py` so a rename fails in a check rather
than in a later stage: the job role `awsds-prod-job-exec` (the exact name Stage 5a step 1.4's
reader-deleter statement and drop-box KMS grant carry), the workgroup `awsds-prod-athena`, the buckets
`awsds-prod-outputs` and `awsds-prod-derived` (`results/` is a prefix family in the derived bucket, never a
bucket of its own), the package groups `awsds-prod-model-<app>`, the debug role `awsds-prod-debug` with
rule `awsds-prod-debug-assume` (`DT-9`), Staging's `awsds-staging-job-exec`, `awsds-staging-athena`,
`awsds-staging-outputs` and `awsds-staging-derived`; and, from step 9, the namespace and workgroup
`awsds-prod-warehouse`, its role `awsds-prod-warehouse-exec`, the first database `warehouse` (`db_name`) and
the class container `governed`, with no prefix on anything ([Stage 5b](stage-05b-redshift-serverless.md)
2.1's class convention; `WH-6` reads it). The one project role that reaches the warehouse is
`deploy-production`'s, connecting as its own `IAMR:` user (9.4).

**The outputs other slices read**, by state key (`<account>/<slice>/terraform.tfstate` in
`awsds-<env>-tfstate`, the names Stage 8's `state_read_keys` list): `*/sagemaker/` gives `job_role_arn`,
`job_role_name`, `job_log_group_names`, `model_package_group_arns`, `job_security_group_id` and
`glue_connection_name` (decision 12), and Production's also `debug_role_arn`, `producer_proof_job_name` and
`producer_proof_script`; `*/data/` gives the `consumer-data` module's `data_key_arn`, `data_key_alias` and
`resource_link_names`, and `outputs_bucket_name`/`_arn`, `derived_bucket_name`/`_arn`, `workgroup_name`,
`lake_catalog_id`, `curated_database`, `curated_table` and `curated_bucket_name`. Each slice's `outputs.tf`
is the list.

```mermaid
flowchart LR
    subgraph DG["Data Governance (D22)"]
        LAKE["curated · Iceberg"]
        BOX["drop-box (D25)"]
    end
    subgraph PRD["Production · jobs in VPC-Workloads"]
        JOB["awsds-prod-job-exec [P]<br/>no S3 on lake prefixes (D13)"]
        REG["Model Registry [P]<br/>groups + resource policies"]
        WG["awsds-prod-athena [P]<br/>enforced · scan limit (decision 11)"]
        OUT["outputs + derived [P]<br/>own CMK (D31)"]
        DBG["awsds-prod-debug [P]<br/>closed by default · alarmed"]
        WH["awsds-prod-warehouse · step 9 · D40<br/>namespace [P] · compute [E] · usage limit<br/>datashare registered by Data Governance (decision 14)<br/>no project tag, no connection"]
    end
    subgraph STG["Staging"]
        MIR["own catalog · read share, no copy<br/>awsds-staging-job-exec only"]
    end
    MIR -.->|"LF read only · decision 3"| LAKE
    JOB ==>|"LF governed write · INT-03"| LAKE
    JOB ==>|"read + delete · INT-10"| BOX
    JOB --> OUT
    JOB ==>|"rows · step 9"| WH
    DS["data scientist (D18)"] -->|"Athena, read only"| WG
    DS -.->|"approved window only"| DBG
```

## Passes

Other files cite the passes; the step numbers are stable identifiers, not an order.

| Pass | Steps | What | Slice · layer | Done |
|---|---|---|---|---|
| **0** | 7 | Stage 8's credential layer and the preflight readings | readings, no build | 2026-10-18 |
| **1** | 3, 6 | the runtime: registry and resource policies, the job role, the escape hatch, the job log groups; the job settings in the `Workloads` OU document | `production/sagemaker/` `[P]`; `identity/org-policies/` `[P]` | 2026-10-18 |
| **2** | 2 | the share, grantor side: read and governed write to Production, Staging's read, the trusted list, the first table | `data-governance/data/` `[P]` | 2026-10-22 |
| **3** | 1, 2 | the consumer slice, then the producer proofs (the write pair, the pickup) | `production/data/` `[P]` | applied 2026-10-22, proofs 2026-10-23 |
| **4** | 5, 6, 8 | the persona layer and the boundary sweep | `identity/sso/` `[P]` and sessions | 2026-10-22 to 2026-10-30 |
| **5** | 4, 8 | the Staging platform, then the end-to-end promotion | `staging/data/`, `staging/sagemaker/` `[P]` | applied 2026-10-22, promotion 2026-10-25 |
| **6** | 9 | the governed warehouse and INT-24's cross-account read | `production/warehouse/` `[P]`, `production/warehouse-compute/` `[E]` | 2026-10-23 to 2026-10-26 |

Pass 1 precedes pass 2 because the grantor's regrant target and Stage 5a's drop-box statements name the job
role; pass 3 follows pass 2, since a resource link to a share that does not exist resolves nothing. Pass 6
needs the job role (pass 1), the data CMK's Redshift statement (pass 3) and the pipeline (pass 5), and
nothing needs it. Production becomes a Lake Formation account only at pass 3, when 1.3 seats its first
administrator, so pass 2's post-grant reading is a RAM reading, not a catalog one (2.2).

---

## Steps

### 1. `production/data/` — the consumer slice, layer `[P]`

Production's data platform: output buckets, the enforced Athena workgroup and its results bucket, and the
lake reached through resource links. The lake itself is never here (D22), so everything in this slice is
local output or a pointer to the share. The slice is the `consumer-data` module's second caller beside
`sandbox/data/`; since `consumer-data-v0.6.0` the module supplies the account data CMK, the LF settings, the
resource links and the regrants, and the results bucket and workgroup are this stage's (decision 11, D19
revised). **Applied 2026-10-22** as `awsds-infra-prod` by Recipe D: the settings alone (1 added, 19:52Z),
read back with the `InfrastructureAccess` seat alone, both create-default lists `[]`,
`CROSS_ACCOUNT_VERSION=4` and `SET_CONTEXT=TRUE`; then the rest (34 added, 19:56Z), re-planned `No changes`.
The roles the key and bucket policies name are matched by `aws:PrincipalArn` under the account root, which
validates nothing, so the plan stops on no object another stage creates and survives a role's re-creation
under its name.

- **1.1** `awsds-prod-outputs` (application outputs; model artifacts under `models/<app>/`, where step 3
  points the registry) from the `s3-bucket` module: versioning, `prevent_destroy`, BPA, SSE-KMS under
  `alias/awsds-prod-data` (decision 1, D31).
  - **The key policy is enumerated.** The account root keeps administration and holds no cryptographic
    action, so the key delegates nothing to IAM, and every user is named through the module's
    `additional_data_key_policy_statements`, with no module release. The job role and
    `DataScientistProdAccess` hold `kms:GenerateDataKey` and `kms:Decrypt` under `kms:ViaService =
    s3.<region>.amazonaws.com`, and `awsds-prod-debug` `Decrypt` alone. The services: Redshift Serverless
    (`AllowRedshiftServerlessViaServiceInThisAccount`, 9.1); SageMaker's grant on a job's volume key,
    created in the submitting session and invoked by `sagemaker.amazonaws.com` (6i); CloudWatch Logs for
    each group under the key; MWAA Serverless,
    which calls the key in its caller's session: `CreateGrant`, `GenerateDataKey` and `Decrypt` in the one
    creating a workflow, under the context `aws:airflow-serverless:workflow-arn`, `GenerateDataKey` and
    `Decrypt` in the one starting a run, and `Decrypt` at each `GetWorkflowRun` (Stage 18 4.2 and 0.4,
    `SUP-258`, `SUP-264`). Without the key's statement, the `kms:Decrypt` an identity holds reaches nothing
    (Lesson 28).
  - **The bucket policy.** Stage 5a step 1.3's perimeter branches as 6g left them: `aws:SourceVpce` =
    `production/workloads/`'s `[P]` gateway endpoint, the VPC the jobs run in, never
    `production/foundation/`'s, which is `VPC-SharedServices` (GitLab, the runners, an `open` proxy plane);
    the `aws:ViaAWSService` carve-out (Athena writes results as the caller); and a principal branch
    admitting `DataScientistProdAccess`'s read of the named prefixes from any network
    ([D39](../decisions/D39-access-by-identity.md), `DT-1`). [Stage 10](stage-10-orchestration-promotion.md)
    adds its own statements on these objects, the same in `staging/data/` (its decisions 12 and 16).
- **1.2** The results bucket `awsds-prod-derived`, `results/` its prefix family with a 30-day expiry, under
  the data CMK, and the workgroup `awsds-prod-athena` with `enforce_workgroup_configuration = true` (the
  console's *override client-side settings*, which replaces the client's result location, encryption and
  expected bucket owner with the workgroup's), result location `s3://awsds-prod-derived/results/`, SSE-KMS
  under the data CMK, `bytes_scanned_cutoff_per_query` 10 GB (decision 2). One enforced location, not one
  per principal: within-persona visibility of query results is a stated limit (risk 6, `TM-19`).
- **1.3** The LF plumbing: the account's `aws_lakeformation_data_lake_settings` (admins = this account's
  `InfrastructureAccess` role; create-default permissions emptied, Stage 5a step 5.2's kill; `parameters`
  carried from 1.5's reading), resource links to the shared `raw` and `curated`, and 2.3's regrants. A local
  database `app_outputs` held the applications' tables until Stage 19 item 31 removed it with its grants
  (2026-11-17). Since `consumer-data-v0.5.0` the module declares the admin list once, at creation, with
  `ignore_changes`, so the two SMUS roles each target's deployment project seated beside `InfrastructureAccess`
  on 2026-11-11 plan no change ([Stage 19](stage-19-smus-native-data-product.md) step 4.6, `SUP-170`): three
  administrators is the expected reading.
  `./aws/deploytargets.py` prints each target's seats beside `DT-5`'s parameters and create-default lists,
  and `./aws/datalake.py`'s `DL-13` reads Sandbox alone (`CONSUMER_PROFILES`). The module's
  `data_scientist_role_arn` is `DataScientistProdAccess`'s reserved role: the persona reads through Athena
  as itself (D18), so its `SELECT` regrants stay.

  > **The slice applies in two steps, and the plan cannot say why** (measured in Data Governance on
  > 2026-08-18, Stage 5a pass 1; `SUP-311`). Both `create_*_default_permissions` blocks are Computed and an
  > empty list is not expressible, and the defaults act at creation time: a resource link or database
  > created in the same apply as the settings is born deferring to IAM, and clearing the settings afterwards
  > does not reach it. So the settings are applied alone under `-target`, read back (`DT-5`),
  > `IAMAllowedPrincipals` revoked if still there, and only then the rest (Lesson 27; **Recipe D** in
  > [`terraform-changes.md`](../runbooks/terraform-changes.md)). The same holds for `staging/data/` (4.1)
  > and every account that gains the resource.
- **1.4** `backend.py`/`layers.py` rows for `production/data/` and `production/sagemaker/` (`[P]`, outside
  every `make up`/`down` path), and `DATA_CONSUMERS` holds Sandbox, Staging and Production, so each data
  slice receives its `lake` map. The lake's trusted networks read each consumer's `foundation/` for its
  gateway endpoint, and Production's `foundation/` is `VPC-SharedServices`, so `DATA_CONSUMER_VPC_SLICE`
  sends Production's read to `production/workloads/` through `terraform_remote_state`, never a pasted id:
  the job VPC is admitted and the build plane is not. A row read from the wrong slice fails INT-05 with the
  bucket's own deny and no word about which VPC it expected (Lesson 3). Written 2026-10-22.
- **1.5** Every settings apply is bracketed by `aws lakeformation get-data-lake-settings` before and after,
  and `parameters` are copied from that account's own reading, never from Data Governance's or from this
  file: the Interactive accounts carried `CROSS_ACCOUNT_VERSION=4`/`SET_CONTEXT=TRUE` set by nobody in this
  repository (2026-08-19), and an apply of the resource can reset them silently (INT-11's failure mode).
  `DT-5` reads every account's parameters since 2026-10-22. Production read on 2026-10-22 at 04:55Z: no
  administrator, both default lists `IAM_ALLOWED_PRINCIPALS` with `ALL` (AWS's defaults, so the two-step
  was load-bearing), `CROSS_ACCOUNT_VERSION=4`, `SET_CONTEXT=TRUE`; after the settings apply, the
  `InfrastructureAccess` seat alone, both lists `[]` and the same parameters (xiv).

### 2. The producer path (D22, D25, INT-03, INT-10)

Production holds the lake's read and governed write, the only path by which governed data is written (D22).
The drop-box pickup is the same path applied to a file a human dropped (D25), and runs here because Data
Governance's OU SCP denies compute. The grant is the two-step: the grantor grants to the **account** with
grant option, and Production's LF admin regrants to the job role locally.

**The local regrant is a pair** (measured at Stage 5a pass 4, 2026-08-19, in Sandbox and in Development,
now Staging): `DESCRIBE` on
the resource link, an ordinary local database object, and the permission on the target, addressed through
the owner's `catalog_id`. Without the first, the principal sees no database at all while holding every
permission on the target, so `list-permissions` is read after a grant rather than the code.

**The write ceiling** exists since 2026-08-20: the registration role `awsds-data-lf-registration`, the
session every LF-vended access to the registered locations runs as (`SUP-105`), carries
`registered-locations-write` (`s3:PutObject` and `s3:DeleteObject` on the registered prefixes,
`kms:GenerateDataKey`). A vended write refused naming those actions for an `AWSLF-…` session means the
ceiling regressed.

- **2.1** `data-governance/data/` grants the Production account, with grant option, `DESCRIBE, SELECT,
  INSERT, DELETE, ALTER` on `curated` and its tables, by named resource (`production_write_database`,
  `production_write_tables`). `ALTER` is required: an Iceberg commit rewrites table metadata, so a write
  without it fails at the commit. Every cross-account grant carries the grant option, since a receiving
  account's administrator passes on only what it received with it (`docs/GOVERNANCE.md` §Grants). The write
  is named rather than a TBAC expression because Stage 5a's `classification ∈ {public, internal}` alone
  matched the drop-box (Lesson 29); a single-database, single-account write is the recorded exception
  Stage 5a decision 5 reserves. Staging's read is `DESCRIBE` and `SELECT` with the grant option by the
  expression Sandbox's share uses, and no write (decision 3). The grant carries no `CREATE_TABLE`, so
  `curated.trades`, with the columns of `app-etl`'s input, and its LF-Tags are declared here
  (`aws_glue_catalog_table`, `aws_lakeformation_resource_lf_tags`) with `classification=internal`, the
  classification approved with the apply: a table without `classification` matches no expression and is
  invisible to every consumer. Applied 2026-10-22 (2.2); the five lake bucket policies gained Staging's
  and `VPC-Workloads`' gateway endpoints, and the settings stayed untouched.
- **2.2** Applied as `awsds-infra-data` on 2026-10-22, 19:35:58-19:36:25Z (8 added, 5 changed, re-planned
  `No changes`), inside `DL-5`'s bracket, `CROSS_ACCOUNT_VERSION=4` and `SET_CONTEXT=TRUE` before and
  after. From a fresh session (Lesson 24), Production's RAM held four `LakeFormation-V4-*` shares and
  Staging's two, each `ACTIVE`, with no invitation pending. A consumer's catalog stays empty until the
  account has a data lake administrator (`SUP-102`): a share the consumer's RAM does not hold is the INT-11
  failure, an empty catalog before 1.3 is not, and `DL-7` reports the two branches separately.
- **2.3** `production/data/lakeformation.tf`, applied 2026-10-22 with pass 3 as `awsds-infra-prod` (an LF
  admin since 1.3), grants the job role `DESCRIBE` on the resource links and `SELECT, INSERT, DELETE, ALTER,
  DESCRIBE` on the shared tables through them; `list-permissions` read none to `IAMAllowedPrincipals`.
- **2.4** The write pair (INT-03). The proof job `awsds-prod-producer-proof`
  (`production/sagemaker/producer-proof.tf`, the script `proofs/producer_proof.py`) is Glue 6.0, two
  `G.1X` workers, on `awsds-prod-jobs` (decision 12 (a)), running as the job role a script at
  `s3://awsds-prod-outputs/applications/stage-09-proofs/v0/glue/producer_proof.py`, which the infrastructure
  user uploads: the one principal the bucket's branch and the data key admit to `applications/*` from the
  laptop. Mode `producer` inserts the ten sample rows of `examples/app-etl/samples/trades.csv` into
  `curated.trades`, reads them back and attempts a direct put to the lake bucket, which fails the run if it
  lands; mode `pickup` is 2.5's. The write goes through Lake Formation's full-table-access mode, the one
  mode a Glue Spark job writes a registered table in: an Iceberg catalog `lake` over the lake account's Glue
  catalog (`glue.id` read from the lake state's key ARN), `glue.lakeformation-enabled` on, the data files
  read and written with vended credentials, so the job's own role touches no lake prefix (D13); the role
  holds `glue:UpdateTable` on `curated`'s tables (`CommitTheIcebergWrites`), the call an Iceberg commit ends
  in. A run, after `make up ENV=production ONLY=workloads-egress` (without `ONLY=` it applies `runners/`
  and destroys the build runner):

  ```bash
  aws glue start-job-run --job-name awsds-prod-producer-proof --arguments '{"--MODE":"producer"}' --profile awsds-infra-prod --region us-west-2
  ```

  A refusal names its layer: a Lake Formation wording is the grant or decision 13's flag, an IAM wording
  naming `glue:UpdateTable` the role, a timeout at the Glue or Lake Formation API the endpoint set. **Run
  2026-10-23**: the first run (21:43 UTC) was refused at the vend, *"Insufficient Lake Formation
  permissions. Verify the data lake settings for account"*, with Production's flag alone; with the lake's
  flag on (22:03), the second `SUCCEEDED` in 79 s, the insert committed at 22:06:11 and ten rows read back,
  and the direct put was refused by the lake's data key (`kms:GenerateDataKey`, *"no resource-based
  policies allow access"*), one layer before the S3 wording; the third, 2026-10-24 at 22:26 with
  Production's flag off, committed. The mode admits the writer without `ALL`, and the owner's flag is
  required while the engine's is not (`SUP-111`, decision 13, xxviii). The vends are `GetDataAccess`
  through the `lakeformation` endpoint, each carrying its `vpcEndpointId` (Stage 10 0.5).
- **2.5** The pickup (INT-10), the same job with `--MODE pickup`: it lists every `.csv` under the drop-box's
  `incoming/` as the job role (`ListTheDropBox`), fails the run when there is none, reads the rows with the
  role's own credentials under the lake key, inserts them into `curated.trades` through the share, deletes
  each consumed key and reads it gone (`404` on `head-object`). A drop is a CSV under
  `incoming/<yyyy>/<mm>/<dd>/`, written by the Data Scientist User from Sandbox
  (`awsds-scientist-sandbox`). The direct `GetObject` and `DeleteObject` reach the drop-box only through
  `VPC-Workloads`' gateway endpoint (1.4), while the vended reads and writes arrive as the registration
  role, which the lake's perimeter admits from any network (`aws:PrincipalAccount`,
  `data-governance/data/buckets.tf`). A refusal on the drop-box key surfaces as an S3 error naming the
  object, not the key (D25). **Run 2026-10-23 at 22:09 UTC**: `SUCCEEDED` in 97 s, one CSV, ten rows read
  as the role and curated, the table at 20, the key deleted (a delete marker over a version the bucket's
  90-day noncurrent rule expires). The pickup writes `curated` with no `raw` in between, the reading open
  question 19's third part weighs. `EXC-02`'s three non-CSV objects were passed over and removed by the
  infrastructure user on 2026-10-24, which retired the row.
- **2.6** The writer cannot read back what it dropped, read by the user on 2026-10-23 between the drop and
  the pickup: `aws s3 cp` from the drop-box refused as a bare `403` on `HeadObject` (`SUP-088`), and `aws
  s3api get-object` *"no identity-based policy allows the s3:GetObject action"*, Stage 5a pass 4d's
  implicit deny with the consumer existing.

### 3. `production/sagemaker/` — the runtime half of D17, layer `[P]`

The Model Registry and the job role; no domain, no user profiles, nothing interactive. The registry is the
promotion boundary: an approval sits on the far side of the gate from the person who trained the model, so
the groups live here, each with a resource policy (D28 item 6). Cross-account use is three resource
policies: the package group (`aws_sagemaker_model_package_group_policy`, `PutModelPackageGroupPolicy`, at
most 20,480 bytes), the inference image's ECR repository (Stage 8 step 3.0) and the artifacts' S3 and KMS
(1.1).

- **3.1** `awsds-prod-job-exec` trusts `sagemaker.amazonaws.com` and `glue.amazonaws.com` alone, never
  assumable interactively (D27's shape). It holds the Glue catalog read, `lakeformation:GetDataAccess`,
  CloudWatch Logs, read and write on 1.1's and 1.2's buckets, the drop-box read and delete with its KMS
  decrypt (the identity half of Stage 5a's statements; the drop-box is its own bucket, Stage 5a decision
  3), no `s3:*` on the four lake buckets (D13), and `glue:UpdateTable` on the lake's `curated` tables
  (`CommitTheIcebergWrites`, 2.4). What a SageMaker job in a VPC calls as its own role, read from 6i's
  processing job: the `ec2:` network-interface create, permission and delete calls and the `Describe*`
  reads; `ecr:GetAuthorizationToken`, `BatchGetImage` and `GetDownloadUrlForLayer` on the application
  repository, since the job pulls its image as this role through the service and never through the VPC
  (`SUP-241`); `kms:Decrypt`/`GenerateDataKey` through S3 and no `kms:CreateGrant`, whose refusal on the
  volume key is benign (`SUP-242`); both read again on Staging's `app-etl-20261021T235652` (2026-10-21,
  Stage 18's log). A Glue job with a network connection reads the connection as this role
  before it starts (`SUP-096`), granted by `ReadTheJobsConnection` (2026-10-22). Since release F the
  applications' jobs run as each deployment project's role ([Stage 19](stage-19-smus-native-data-product.md)
  decision 6 (b)); this role keeps its Lake Formation grants and the write on `curated`, and runs the
  producer proof.

  **A SageMaker job reads no governed data.** The platform stages a job's inputs and outputs with its role,
  which holds no S3 on a lake prefix, and Lake Formation vends to Glue, never to a SageMaker input. An
  isolated container has no network and no AWS credentials; a container without network isolation reads
  what the role is granted: a processing job since [Stage 20](stage-20-dbt-lineage.md) decision 13 (applied
  2026-11-17), a training job and a model since [Stage 11](stage-11-dlp.md) step 7.4 applied its decision 14
  on 2026-11-24. So the producer and the pickup are Glue jobs, and a SageMaker step reads what a Glue step
  staged into `awsds-prod-outputs` (Stage 10 step 5.1's shape).

  **The job log groups are pre-created** with a retention, here and in Staging (4.3): the first SageMaker
  job creates `/aws/sagemaker/ProcessingJobs` (and `TrainingJobs`, `TransformJobs`) with no retention and no
  CMK (`EXC-10`, `SUP-054`); Glue's job groups the same way. Each group is under the account data key since
  2026-10-22: `*/sagemaker/` reads the key's ARN from `*/data/`'s state with a null default, so a first build
  still applies the role before `data/`, and CloudWatch Logs uses the key under its
  `AllowCloudWatchLogsForTheJobAndWorkflowGroups`, scoped by each group's ARN, with no grant to either role.
  What a group held before the association keeps the AWS-owned key until its 30-day retention expires it.
  `DT-12` reads each group's key. The logs land under the key (read 2026-10-26), and a reader the key admits
  through no `logs` path still reads the streams, the trail pairing its refused `Decrypt` with the service's
  own (`SUP-059`): the infrastructure user, and the debug role in a window with `Decrypt` through S3 as its
  only key grant ([`promotion.md`](../runbooks/promotion.md) §N.7.2, 2026-10-26).
- **3.2** One package group per application or model family, `awsds-prod-model-<app>`, each with a resource
  policy: approve (`sagemaker:UpdateModelPackage`) for `awsds-deploy-prod` alone among the principals
  outside this account (inside it a resource policy
  constrains nobody an identity policy admits, so the infrastructure user can approve too), and read status
  for the Sandbox readers decision 10 names. A data scientist reaches AWS from Sandbox as two principals:
  the persona's reserved SSO role (`AWSReservedSSO_DataScientistAccess_*`) from a laptop or the console, and
  the project role (`datazone_usr_role_<project>_<env>`) from a space or a workflow; a condition on the
  reserved-SSO pattern alone refuses a notebook's call. The account comes from the D35 map in `backend.py`
  and the role is matched by `aws:PrincipalArn`, so the statement carries no `arn:aws:iam::*:`. Each
  cross-account reader also needs its own allow (Lesson 28). The first group was
  `awsds-prod-model-app-etl`, readable by `awsds-deploy-staging` (4.6); since Stage 17 step 9.11
  (2026-11-23) `registry.tf` declares `app-ml`'s family alone, its statements
  `ApproveAsTheProductionDeployRole` and `ReadTheStatusFromSandbox`, with no Staging reader. A task
  registers each version as the deployment project's role, by its identity policy
  (`production/studio/workflows.tf`, [Stage 17](stage-17-sandbox-machine-learning.md) decision 16 (b)).
- **3.3** The escape hatch: step 6's resources, in the same slice and apply.
- **3.3a** `production/workloads-egress/`, created empty by 6c, went from `vpc-egress-v0.11.1` to v0.17.0,
  the tag that carries the optional groups (`redshift`, and the `mwaa` group Stage 10 keeps empty) and
  `no_proxy_all_groups`, with `core_services` overridden to the job-facing set: `sts`, `logs`, `kms`,
  `glue`, `sagemaker.api` and `secretsmanager`, plus `lakeformation` by decision 12 (a), seven endpoints at
  0.070/h; `ecr.*` left, since a job pulls its image as its role through the service. The DNS Firewall is
  on, its list AWS namespaces only, since the resolver channel exists wherever code runs (6c 5.7). The set
  has moved since: `main.tf` carries it with each entry's reason. A missing endpoint here never fails as a
  proxy 403: the plane's proxy list refuses everything, an image built `FROM base` carries no proxy
  variable, and an isolated container has no network, so a blocked name fails at resolution in about 2 s
  (`errno 16`, `SUP-272`) and, without the firewall, resolves and hangs. Each Production `make up` raises
  the slice since 2026-10-23.
- **3.5** The job settings are enforced where `Create*Job` is called (decision 9).
  `terraform-modules/sagemaker-denies/` holds `DenySageMakerJobsOffVpc` (`VpcConfig` present, `CreateModel`
  included, which is how batch transform is bound), `DenySageMakerInstanceCeiling` (seven CPU types), the
  inter-container-encryption deny (sent even for one instance: the deny is `BoolIfExists`) and the
  volume-key deny; `DenySageMakerJobsWithoutNetworkIsolation` lost `CreateProcessingJob` on 2026-11-17
  ([Stage 20](stage-20-dbt-lineage.md) decision 13) and its other actions at `sagemaker-denies-v0.4.0`
  ([Stage 11](stage-11-dlp.md) decision 14). **The statements bind the caller, never the role the job runs
  as** (Lesson 66): in Sandbox the caller and the job's role are one project role, while in Staging and
  Production the callers are the deploy roles, the deployment project's role (Stage 19 item 31) and any role
  a pipeline creates, none of which a boundary on the job role binds. Decision 9 took (a), the `Workloads` OU
  SCP composed from the module's document (Lesson 33), which binds every principal in both accounts;
  applied 2026-10-18 at 19:54Z with 3.7's deny as `awsds-infra-identity`, the battery's `ou` phase reading
  each row as expected.
  - **Instance preferences.** A job may name up to five instance types in `InstancePreferences`
    (`ProcessingResources.ClusterConfig` for processing, `ResourceConfig` for training) in place of
    `InstanceType`, and the service fills `sagemaker:InstanceTypes` from every entry (`SUP-245`), read by
    `probes.py`'s `ou` rows on 2026-10-22 in Stage 18's 8.7 battery
    ([`scp-battery.md`](../runbooks/scp-battery.md) phase 4b): a list naming an off-ceiling type
    `DENY-SCP`, a list inside the ceiling authorized. An authorized deny row is a hole in the ceiling. The
    key's population is a property of the request, so the answer carries to the D13 boundary
    ([Stage 17](stage-17-sandbox-machine-learning.md) pass 2).
  - **Quotas.** SageMaker checks an instance quota after authorization (`SUP-243`), so an authorized row on
    a type at 0 reads `ResourceLimitExceeded`. The codes, read 2026-10-23 with `list-service-quotas` (the
    service's, the same in every account; in brackets AWS's default where it is not 0):

    | Type | Training | Transform | Processing |
    |---|---|---|---|
    | `ml.m5.large` | `L-611FA074` | `L-236AE59F` | `L-8541302D` |
    | `ml.m5.xlarge` | `L-CCE2AFA6` | `L-7939E4EC` | `L-0307F515` |
    | `ml.c5.xlarge` | `L-E2BB44FE` | `L-09C9B23C` | `L-486519E6` |
    | `ml.t3.large` | `L-B95AAE44` | none | `L-C076FA77` (4) |
    | `ml.t3.xlarge` | `L-823DAB46` | none | `L-DABA7ED5` (2) |
    | `ml.t3.medium` | none | none | `L-0CE343FE` (4) |

    A request is one call per code and account, its state read with
    `list-requested-service-quota-change-history --service-code sagemaker` on the same profile:

    ```bash
    for q in L-611FA074 L-236AE59F; do aws service-quotas request-service-quota-increase --service-code sagemaker --quota-code "$q" --desired-value 2 --profile awsds-infra-prod --region us-west-2; done
    for q in L-611FA074 L-236AE59F; do aws service-quotas request-service-quota-increase --service-code sagemaker --quota-code "$q" --desired-value 2 --profile awsds-infra-staging --region us-west-2; done
    ```

    The user requested `ml.m5.large` training and transform at 2 in both accounts on 2026-10-23. On
    2026-10-24 the applied quotas read above zero in both while the cases read `CASE_OPENED` (`SUP-057`),
    Sandbox's values: training 20 for `ml.m5.large`, `ml.m5.xlarge`, `ml.c5.xlarge` and `ml.m5.2xlarge` and
    1 for `ml.t3.large` and `ml.t3.xlarge`; transform 8, 4, 8 and 2 for the first four; processing 8, 8, 8
    and 4 for the first four, 10 for `ml.t3.medium` and `ml.t3.large`, 5 for `ml.t3.xlarge`. The cases read
    `CASE_CLOSED` on 2026-11-18. Staging's first SageMaker job ran on `ml.t3.medium`'s default on
    2026-10-19 ([Stage 18](stage-18-staging-deployment-project.md) 4.4).
- **3.6** `./aws/deploytargets.py` `DT-11` reads the job statements in the `Workloads` OU document and the
  document attached, passing since 2026-10-18. A boundary would be read with `get-role`, never
  `list-roles`, which omits `PermissionsBoundary` (`US-8`).
- **3.7** Serverless inference takes no `VpcConfig`. Taken 2026-10-16 as (b), before Stage 17's reading:
  `DenySageMakerServerlessInference` in the `Workloads` OU SCP. "Without a `VpcConfig`" cannot be written,
  since `CreateEndpointConfig` carries no VPC field and no VPC condition key, so the deny keys on
  `sagemaker:ServerlessMemorySize` being present (`SUP-244`); applied and probed 2026-10-18 (xvi). The
  rejected (a) was a named exception in `AWS_STATE.md`. [Stage 17](stage-17-sandbox-machine-learning.md)
  4.4's reading, a serverless endpoint configuration over a model with and without the project's
  `VpcConfig` under the Sandbox boundary, is the evidence of what the statement adds over the boundary and
  the service, and Stage 17 decision 8 records its outcome against this step.
- **3.4** Applied as `awsds-infra-prod` on 2026-10-18 at 19:59Z (16 added, re-planned `No changes`;
  `DT-3`, `DT-4` and `DT-9` passing), after 3.5-3.7, so the enforcement stood before any role could submit a
  job. **The registry gate** (verification v): from Sandbox, as the persona from a laptop (2026-10-23) and
  as the project role from a space (2026-10-26, through Sandbox's `sagemaker.api` endpoint),
  `DescribeModelPackageGroup` answered across the account boundary and `CreateModelPackage` was refused
  *"because no resource-based policy allows the sagemaker:CreateModelPackage action"*, the group policy's
  absence of a grant and no network condition (`SUP-246`). The laptop half, the group named by its ARN
  (`<app>` is `app-ml` since 3.2's change):

  ```bash
  aws sagemaker describe-model-package-group --model-package-group-name "arn:aws:sagemaker:us-west-2:<Production>:model-package-group/awsds-prod-model-<app>" --profile awsds-scientist-sandbox --region us-west-2
  aws sagemaker create-model-package --model-package-group-name "arn:aws:sagemaker:us-west-2:<Production>:model-package-group/awsds-prod-model-<app>" --model-package-description probe --inference-specification '{"Containers":[{"Image":"<Production>.dkr.ecr.us-west-2.amazonaws.com/awsds-prod-ecr-app-etl:v0.2.1"}],"SupportedContentTypes":["text/csv"],"SupportedResponseMIMETypes":["text/csv"]}' --profile awsds-scientist-sandbox --region us-west-2
  ```

  The approval under `awsds-deploy-prod` runs on the deploy runner, its trust's only principal, as a manual
  job of the promotion pipeline, never through a trust widened to a person
  (`DenyChangingTheDeployIdentities` keeps it fixed); version 1 was registered and approved that way on
  2026-10-25.

### 4. The Staging data platform (D20) — layer `[P]`

The environment the promotion's Staging leg deploys against: its own catalog, which each deploy fills from
the application's repository, a read-only share of the governed lake, and the job role. Code and artifacts
are promoted and data is not (decision 3): Staging reads the governed tables through the LF-Tag share
Sandbox holds, scoped by `classification`, writes only to its own catalog, buckets and key, and copies
nothing, so a staging run meets the real schemas under a real permission layer. A reproducible test pins an
Iceberg snapshot or reads by time travel; a test that needs Production's own outputs belongs in Production
behind the approval gate (decision 1). Decision 3 amends D20, and the residual is `TM-25`. An earlier
stand-in, a `staging` database inside Production, shared an IAM surface with what it de-risked and could
never catch a permission error (Lesson 2).

- **4.0** 6b delivered the bootstrap, `foundation/`, `egress/`, the tree and the SSO assignment; Stage 8
  step 4.1 `awsds-deploy-staging`; Stage 8 step 3.0's pull grant admits Staging to `app-etl`'s repository
  since 2026-10-19 (`APP_REGISTRY_CONSUMERS`); `awsds-<env>-app-boundary` stands in both `foundation/`
  slices (PR #244). This stage owns the account data CMK `alias/awsds-staging-data` (6b destroyed the old
  `dev`-named key rather than renaming it) and the `staging/{data,sagemaker}/` slices. `./aws/AZs.py` and
  `./aws/account-bpa.py` are the standing post-conversion readings: on 2026-10-18 the AZ mapping matched
  across the profiled accounts and account-level Block Public Access had all four flags in each.
- **4.1** `staging/data/` is 1.1-1.3's shape without the governed write (decision 3): the `consumer-data`
  call (`alias/awsds-staging-data`, the LF settings, the resource links to the read share and the read
  regrants to the job role, `DESCRIBE` and `SELECT` alone), and `awsds-staging-outputs` (Stage 10 decision
  17) with Production's statements; the application's tables lived in a local `app_outputs` until Stage 19
  item 31. Staging is in `DATA_CONSUMERS`, so the lake admits its `[P]` gateway endpoint, read from
  `staging/foundation/`. The settings follow 1.3's two-step and 1.5's bracket on Staging's own reading: no
  administrator, `CROSS_ACCOUNT_VERSION=1`, `SET_CONTEXT=TRUE`, both lists empty and
  `AllowFullTableExternalDataAccess` false, as Stage 18's pass 8 put them back on 2026-10-22 after its SMUS
  provisioning had seated two administrators and turned the flag on. **Applied 2026-10-22** as
  `awsds-infra-staging` by Recipe D: the settings alone (1 added, 19:57Z), read back with the
  `InfrastructureAccess` seat alone, both lists `[]` and `CROSS_ACCOUNT_VERSION` moved from 1 to 4; then the
  rest (33 added, 19:59Z), re-planned `No changes`. A resource link to Data Governance is the design and
  every Staging grant on the lake is `DESCRIBE` or `SELECT`, which `DT-8`'s isolation check reads (rewritten
  2026-10-22); since 2026-11-23 it notes a lake table's namesake in an application's product database,
  `app-dbt`'s `app_dbt.trades` (Stage 19 decision 22 (a)), rather than failing on it.
- **4.2** `awsds-staging-athena`, enforced, with a scan limit and its results location in
  `awsds-staging-derived` (decision 11), serves the integration tests and the deployed application, not
  people: `DataScientistStagingAccess` carries no Athena (Stage 2: a query writes its result somewhere, and
  the set writes nothing). An enforced workgroup cannot exist without an output location.
- **4.3** `staging/sagemaker/` has a `backend.py` row of its own (`READ_ONLY_TARGETS`, rank 46), since
  `elif slice_name == "sagemaker"` hands any `sagemaker` slice the blueprint prerequisites' inputs. It holds
  `awsds-staging-job-exec` (3.1's trust and permissions without the drop-box pickup, with
  `glue:GetConnection`, S3 on `awsds-staging-outputs` and `awsds-staging-derived` and none on a lake bucket,
  the image pulled cross-account from Production's repository under Stage 8 step 3.0's grant), decision
  12's security group, rules and Glue connection, and the job log groups pre-created under
  `alias/awsds-staging-data`; applied 2026-10-22 at 19:47Z (14 added). The job settings bind whoever submits
  (3.5), so the role carries none of them. A job can create `/aws/sagemaker/ProcessingJobs` before the slice,
  with no retention and no CMK (Stage 18 4.4's did on 2026-10-19), and a declaration over an existing group
  fails on `ResourceAlreadyExistsException`, so the slice reads `/aws/sagemaker/` and `/aws-glue/` before
  its first plan and imports what exists; `DT-12` names any group a job creates before the apply. Staging's
  registry is Stage 17 step 9.5's.
- **4.3a** `staging/egress/` was built for an Interactive account and migrated whole at 6b (the core eight
  plus `sagemaker.api`, `sagemaker.runtime` and `sagemaker.studio`, on `vpc-egress-v0.11.1`). Re-cut on
  2026-10-22 to `VPC-Workloads`' set (3.3a), so the Staging leg runs on the network the Production leg runs
  on (D20): `core_services` overridden, v0.17.0, the firewall's list AWS's namespaces alone. Staging's own
  run was the reading: on 2026-10-19 the worker called `glue`, `sagemaker.api`, `kms` and `logs` through
  the endpoints, and the job's image pull and Glue's job runner called from AWS's own addresses, through
  none ([Stage 18](stage-18-staging-deployment-project.md) 4.4), so `ecr.*`, `athena`, `lakeformation`,
  `sagemaker.runtime` and `sagemaker.studio` left, and `lakeformation` returned with decision 12 (a).
  Applied 2026-10-23 by the user's `make up ENV=staging ONLY=egress`: seven endpoints in `usw2-az1` and the
  firewall group `awsds-staging-egress`, 0.070 USD/h. A change joins both slices or carries its reason, and
  `main.tf` holds today's set. No AZ pin: 6i measured MWAA Serverless workers in both AZs reaching
  single-AZ endpoints, and a job's `VpcConfig` names both subnets. `staging.awsds.internal` holds no record
  (read 2026-10-22). As in 3.3a, a missing endpoint fails at the firewall or as a timeout, never as a 403.
- **4.4** Withdrawn by decision 3: Staging holds no seeded or synthetic stand-in for governed data. One
  exception, Stage 10 decision 20 (d) (2026-10-22): the release job seeds
  `s3://awsds-<env>-outputs/inbox/app-etl/` from the bundle's `samples/` in Staging and Production alike,
  since `app-etl` is a template with no producer; a real application names its governed source in its
  release.
- **4.5** Applied 2026-10-22 as `awsds-infra-staging`: `staging/sagemaker/` first, since Lake Formation
  refuses a grant to a missing role, then `staging/data/` by Recipe D; `DT-4`, `DT-5`, `DT-8` and `DT-12`
  passed for Staging.
- **4.6** Staging reads nothing of `awsds-prod-outputs` or its key (decision 1): a model reaches Staging as
  a release artifact, through the registry or the release bucket, or is retrained there from the governed
  data the share gives, its archive carrying its data's classification. The application image reaches a
  Staging job through the job's own role, in the session `SageMaker` and through the service (`SUP-241`),
  so the repository policy admits the account (Stage 8 step 3.0). INT-07's registry half,
  `awsds-deploy-staging`'s `DescribeModelPackage` of an approved version, answered on 2026-10-25 (xii) and
  was retired on 2026-11-23 by Stage 17 step 9.11.

### 5. The persona layer (D18) — `identity/sso/` amended

The allows `identity/sso/` recorded as owed by this stage, which creates their objects. Resource ARNs
interpolate the account id from the organization data source the slice already uses, never a literal id
or a wildcard account (conventions §6).

- **5.1** Inline, the allows took `DataScientistProdAccess` to 10,550 rendered characters against the
  slice's 10,240 ceiling, so they are the customer-managed policy `awsds-prod-data-scientist` of
  `production/data/` (`persona.tf`), every ARN that slice's own, attached by name in `identity/sso/` from
  `backend.py`'s `PERSONA_PRODUCTION_POLICY_NAME`. The read prefixes are `PERSONA_READ_PREFIXES`, one list
  generated into the bucket's principal branch and the policy alike (Lesson 33). The policy grants
  `athena:StartQueryExecution`, `GetQueryExecution`, `GetQueryResults` and `StopQueryExecution` on
  `awsds-prod-athena` alone; `s3:GetObject` on the enumerated output prefixes, read from any network (D39);
  the results-bucket calls Athena makes as the caller on `awsds-prod-derived` (`GetBucketLocation`,
  `ListBucket`, `PutObject`, `GetObject`); `kms:Decrypt` and `kms:GenerateDataKey` on the data key; and
  `sts:AssumeRole` on exactly `awsds-prod-debug`. Inline stay `lakeformation:GetDataAccess` with the LF-Tag
  reads, without which 2.3's regrants reach nothing (Lesson 28), and `redshift_denies`, the fragment both
  data-science sets compose: `DenyMintingARedshiftDatabaseSession` (the `redshift-data:` family,
  `GetClusterCredentials*`, `GetCredentials`) and `DenyRedshiftCostGuardAndCompute`, a deny rather than an
  omission because the Data API reaches a private workgroup from outside every VPC (`SUP-136`).
  `DenyProductionControlPlane` does not name `athena:StartQueryExecution`. A change to a shared fragment
  (`sagemaker-denies`, `redshift_denies`) lands in every set that composes it. `DT-10` reads the attached
  policy's document beside the inline one.
- **5.2** `DataScientistStagingAccess` read 2026-10-18 by `DT-10` (`DenyEveryWrite` present, no Athena) and
  its assignment, the one 6b made, by `./aws/list-identities.py` and CloudTrail (verification viii).
- **5.3** `production/data/` (the policy, and the key admitting `/aws/redshift/*` for 9.1's groups) applies
  before `identity/sso/`, since a set that references a missing policy fails to provision in that account.
  Applied in that order on 2026-10-22, 22:50 to 22:52 UTC, each re-planned `No changes`, `DT-10` passing.
- **5.4** The workgroup boundary and the negatives, as the Data Scientist User through
  `awsds-scientist-prod`, runnable with nothing up (D39):

  ```bash
  aws athena start-query-execution --work-group awsds-prod-athena --query-string 'SELECT count(*) AS n FROM curated.trades' --query-execution-context Database=curated --result-configuration OutputLocation=s3://awsds-prod-outputs/not-enforced/ --profile awsds-scientist-prod --region us-west-2
  aws athena get-query-execution --query-execution-id <id> --query 'QueryExecution.[Status.State,ResultConfiguration.OutputLocation,Statistics.DataScannedInBytes]' --output text --profile awsds-scientist-prod --region us-west-2
  aws sagemaker create-model-package-group --model-package-group-name awsds-canary-probe --profile awsds-scientist-prod --region us-west-2
  aws glue start-job-run --job-name awsds-prod-producer-proof --profile awsds-scientist-prod --region us-west-2
  aws redshift-data execute-statement --workgroup-name awsds-prod-warehouse --database warehouse --sql 'select 1' --profile awsds-scientist-prod --region us-west-2
  aws s3 ls s3://awsds-prod-outputs/app-etl/outbox/ --profile awsds-scientist-prod --region us-west-2
  aws s3 ls s3://awsds-prod-outputs/ --profile awsds-scientist-prod --region us-west-2
  aws s3 cp s3://awsds-prod-outputs/applications/stage-09-proofs/v0/glue/producer_proof.py - --profile awsds-scientist-prod --region us-west-2
  aws s3api get-object --bucket awsds-prod-outputs --key applications/stage-09-proofs/v0/glue/producer_proof.py /dev/null --profile awsds-scientist-prod --region us-west-2
  ```

  **Run by the user 2026-10-23**: the query asking for its own location `SUCCEEDED` with its result under
  `s3://awsds-prod-derived/results/`, the workgroup read back enforced with the 10 GB cutoff (vi);
  `CreateModelPackageGroup` and `StartJobRun` refused *"with an explicit deny in an identity-based
  policy"*, the set's `DenyProductionControlPlane`, a control-plane action the `Workloads` document does
  not name; `ExecuteStatement` validated before it authorized with no workgroup, *"Redshift endpoint doesn't
  exist in this region"* (`SUP-001`), and with the workgroup up was refused on 2026-10-26 by
  `DenyMintingARedshiftDatabaseSession` on the workgroup's ARN (vii). The named prefix answered; the root
  was refused by the bucket's `DenyThePersonaListingsOutsideTheNamedPrefixes` (*"an explicit deny in a
  resource-based policy"*); the release's tree was a bare `403` on `HeadObject`, and its `get-object`,
  before the script existed, was refused on `s3:ListBucket` by the listing deny (`SUP-088`), the read deny
  being `DenyThePersonaReadsOutsideTheNamedPrefixes`. The persona read `curated.trades` through the
  workgroup on 2026-10-24, 20 rows.

### 6. The production debugging escape hatch (D17)

`awsds-prod-debug` is a time-boxed role that reads job inputs, outputs and logs, assumable only while a
window the **deployment manager** approved is open, with an alarm on every assumption. Its shape is imposed:
`DenyInteractiveSageMakerSurface` (`awsds-org-scp-ou-workloads`) denies `CreateSpace`, `CreateApp`,
`StartSession` and `CreatePresignedDomainUrl` with no principal carve-out, so the role is read-by-API only,
and "a notebook in Production, just this once" has nowhere to go: the answer is to keep the shape, not to
amend the OU document. The builder is outside every claim here (Lesson 18); what watches the role is
detective, the alarm and CloudTrail.

- **6.1** Permissions: `s3:GetObject`/`ListBucket` on 1.1's buckets, logs read, `sagemaker:Describe*` and
  `List*`, `kms:Decrypt` on the data key through S3 (`AllowTheDebugRoleToDecryptViaS3`); no lake reach of
  any kind (no `GetDataAccess`, no 2.3 grant). Trust: `DataScientistProdAccess`'s reserved role, resolved
  in-account with `data.aws_iam_roles`, never a pasted suffix, under `DateLessThan aws:CurrentTime =
  var.debug_window_end`, whose default sits in the past, so the role exists and is unassumable at rest
  (decision 4). `max_session_duration` 1 hour.
- **6.2** The EventBridge rule `awsds-prod-debug-assume` on the CloudTrail `AssumeRole` event for the role,
  every assumption, targets `awsds-prod-alerts` (Stage 8 decision 5). The delivered event carries the new
  session's credentials (`SUP-049`), so the transformer's message names the rule, the time, the role, the
  caller and the session name and no credential. A refused `AssumeRole` records no `roleArn` (`SUP-044`), so
  the rule hears successes only, and a refusal is read from the trail by its `errorCode`.
- **6.3** A window: the deployment manager approves in writing (the log); the infrastructure user applies
  `production/sagemaker/` with `-var debug_window_end=<UTC timestamp>`, a plan that changes the trust alone
  while the slice's check warns that the window is open; the persona assumes the role through a laptop
  profile with the debug role's `role_arn`, `source_profile` `awsds-scientist-prod` and `region`
  `us-west-2`, so the call reaches the regional STS endpoint the trust pins; the closing apply without the
  variable re-plans `No changes`, and `DT-9` reads the window closed. After a window the refusal is read
  from a fresh `assume-role`, never through the profile, whose cached credentials outlive the window by up
  to an hour. **Run 2026-10-22**, approved by the user as deployment manager: open 23:09:55 to 23:35:09
  UTC, three assumptions each alarmed and mailed with no credential, the outputs listing and the job log
  groups read; a write was refused by the data key (*"kms:GenerateDataKey … because no resource-based policy
  allows"*), one layer before the bucket's `DenyThePersonaAndTheDebugRoleAnyWrite`, and `CreateSpace` by
  the role's own identity policy (*"no identity-based policy allows the sagemaker:CreateSpace action"*), one
  layer before `DenyInteractiveSageMakerSurface`, whose wording appears only to a principal whose identity
  policy allows the action (Lesson 20). On 2026-10-23 the closed trust refused the persona, *"not authorized
  to perform: sts:AssumeRole on resource: …role/awsds-prod-debug"*, recorded at 15:25:28 UTC as
  `AccessDenied` with `requestParameters` null. A second window on 2026-10-26 read a job's log stream (3.1).

### 7. Consumed from Stage 8 — readings, not builds

- **7.1** `./aws/cicd.py` read `CI-2`/`CI-3` green on 2026-10-18 for the four deploy roles (boundary and
  single-principal trust) before pass 1 named them.
- **7.2** `./aws/datalake.py` read `DL-5` green on 2026-10-18 and around each 2026-10-22 apply; the drop-box
  policy names `awsds-prod-job-exec` in `AllowProductionPickupReadDelete` and `AllowProductionPickupList`.
- **7.3** Cross-account ECR pulls need the repository policy only, no key grant: ECR decrypts through the
  grants it holds on the repository key, and the puller needs no `kms:Decrypt` (Lesson 7). Recorded
  2026-10-16 so nobody adds the absent grant later (Lesson 5's inverse).

### 8. Verify the boundary rather than declare it

Each cell is a test from the stated session, read by its wording, never its exit code.

- **8.1** From Sandbox. **The laptop half** (`awsds-scientist-sandbox`, run by the user 2026-10-23): the
  registry pair is 3.4's, the drop-box pair 2.5's drop and 2.6's read-back; the lake put was refused by the
  set's implicit deny, and the debug role at its trust, which names no Sandbox session:

  ```bash
  echo probe | aws s3 cp - s3://awsds-data-curated/warehouse/trades/probe.txt --profile awsds-scientist-sandbox --region us-west-2
  aws sts assume-role --role-arn "arn:aws:iam::<Production>:role/awsds-prod-debug" --role-session-name probe --profile awsds-scientist-sandbox --region us-west-2
  ```

  A put to a bucket another account owns answered S3's bare `Access Denied`, and the set holds no allow on
  such a bucket, so no laptop persona exercises `DenyS3ObjectWriteOutsideOrganization` by its wording (6g
  2.4's probe; `docs/plan/architecture.md`, *Data perimeter*); its proof stays 1c's inverted document. **The space
  half** (2026-10-30, the portal's query editor on Athena, nothing up, the project's read through 6f step
  11's subscription): `SELECT count(*) FROM curated.trades` answered 30 rows, and Lake Formation refused the
  `INSERT` at the vend, `GetDataAccess` for `INSERT` then `DELETE` answering *"Principal does not have any
  privilege on specified resource"* (`SUP-116`); nothing was written.
- **8.2** From a Production console session as the data scientist (INT-06, read 2026-10-23): the bucket list
  (`s3:ListAllMyBuckets`), the root listing (`s3:ListBucket`) and every Properties and Permissions panel
  refuse, Block Public Access showing the bucket policy's explicit deny; the listing at `app-etl/outbox/`,
  reached by the bucket's URL, opens with its downloads. One page works; `README.md` says so, and open
  question 8 is closed.
- **8.3** From the laptop with the tunnel down (INT-05's laptop half, D39), 5.4's prefix commands,
  2026-10-23: the named prefix answered, the root was refused naming the resource-based policy, and a read
  outside the prefixes is a bare `403` until 5.4's `get-object` names its policy.
- **8.4** From Staging as the data scientist (`DataScientistStagingAccess`): everything readable, nothing
  writable. The laptop's config gains a profile on the Data Scientist User's session:

  ```
  [profile awsds-scientist-staging]
  sso_session    = awsds-scientist
  sso_account_id = <Staging>
  sso_role_name  = DataScientistStagingAccess
  region         = us-west-2
  ```

  ```bash
  echo probe | aws s3 cp - s3://awsds-staging-outputs/probe.txt --profile awsds-scientist-staging --region us-west-2
  aws s3api delete-object --bucket awsds-staging-outputs --key probe.txt --profile awsds-scientist-staging --region us-west-2
  ```

  **Read 2026-10-23**: the catalog read answered and a Glue `StartJobRun` was refused by `DenyEveryWrite`;
  the put was refused by the data key first (*"kms:GenerateDataKey … no resource-based policy allows"*),
  S3 asking the key before deciding the put; the delete, which takes no key, was refused by the bucket's
  `DenyThePersonaAnyWrite`, named ahead of the set's deny (Lesson 20). Nothing writable, three layers deep.
- **8.5** The end-to-end promotion, Stage 8's pass 4 (its decision 23) and this stage's closing proof. The
  template's v0.4.0 (2026-10-24) reads `curated.trades` through the share on the application slice's
  `--SOURCE_TABLE`, writes and reads back the application's own table, inside the chain `staging-test`
  follows; a planted drift in `GOVERNED_COLUMNS` fails that leg and passes `test` (xiii). **Run
  2026-10-25**: `v0.4.2`'s Staging leg read 30 rows through Staging's share as `awsds-staging-job-exec`, and
  Production's chain read the same rows the next hour; the drift on `v0.4.5` stopped at Staging's governed
  read (Stage 8 ix). The reading is the Terraform path's alone (Stage 19 decision 22).

### 9. `production/warehouse/` — the governed class of database (D40)

The second half of D40's warehouse: a Redshift Serverless namespace in `VPC-Workloads`, the estate's first
governed schema, put under Lake Formation, and the pipeline's path for deploying what a Production workload
writes. The governed class lives here because its writer, its CMK and its deploy credential do; a namespace
in Sandbox would put governed data in the least-governed account (D22, D17). The specification is the
Sandbox code as built, `terraform-live/sandbox/warehouse/` and `warehouse-compute/`, with 9.1's differences.

> **This is the first governed store outside Data Governance, and D22 is the line it crosses.** D40 names
> the compensation: the warehouse's schemas reach readers only through Lake Formation (9.5). The Lake
> Formation grants keep one grantor, Data Governance, which registers the datashare and grants it beside
> `raw` and `curated` (decision 14); the `GRANT`s inside `governed` are Production's, in the register's
> Redshift half.

- **9.1** `production/warehouse/` and `production/warehouse-compute/`, the Sandbox slices' `[P]`/`[E]` split:
  the namespace holds the data, the users and the `GRANT`s and is never destroyed, and the workgroup is
  `[E]`. What differs from Sandbox:
  - **Network and key.** The subnets and the VPC come from `production/workloads/`, two private subnets in
    two AZs, never from `production/foundation/`. The namespace encrypts under `alias/awsds-prod-data`, read
    from `production/data/`'s state, whose key policy holds `AllowRedshiftServerlessViaServiceInThisAccount`
    (`kms:ViaService = redshift-serverless.<region>.amazonaws.com`); without it `CreateNamespace` fails and
    leaves an orphan admin secret (`SUP-121`, `SUP-127`, `EXC-12`), so a retry needs a new admin username.
  - **What stays behind.** Everything that exists for SageMaker projects: `projects`, `datazone_domain_id`,
    the project and access-role policies, the per-project `5439` rules and the `AmazonDataZoneProject` tags.
    Their absence is 9.3's control.
  - **The admin secret.** `manage_admin_password = true` with no `admin_password_secret_kms_key_id`, which
    the data key refuses; it rotates every 30 days with or without a workgroup, and the database follows
    (`SUP-129`, `EXC-13`).
  - **The databases.** `db_name = "warehouse"` adds a database beside `dev` (`SUP-125`) and `governed` is
    created in SQL (9.3), so `WH-6` expects exactly `governed`, `warehouse` and `dev`.
  - **The cost guards.** `base_capacity = 4`, `max_capacity = 8`, `price_performance_target` with
    `enabled = false` (the service turns it on, at Balanced, by default), `auto_mv` off, and the
    `serverless-compute` usage limit with `breach_action = deactivate` in the same apply, its amount
    decision 7. The limit's counter belongs to the usage-limit object, so each `make up` starts it near
    zero; `UsageLimitConsumed` rounds up; a second `deactivate` limit is refused (`SUP-123`).
    `max_query_execution_time` (Sandbox's 120 s) is set and not relied on (`SUP-137`).
  - **The provider.** `hashicorp/aws` 6.66.0 or later: an earlier one plans the service's undeclared
    `config_parameter` keys away on every plan (`SUP-124`).
  - **Logs.** The three audit groups pre-created with a 30-day retention under the data key (decision 8),
    so `EXC-10` stays at one.
  - **Alarms.** `ComputeCapacity` and `DataStorage` (`WH-4b`), publishing to `awsds-prod-alerts`, whose
    policy admits CloudWatch (`CloudWatchAlarmsOfThisAccount`).
  - **Ingress.** `5439/tcp` from the job's security group, group to group, never a CIDR, since the two
    subnets also hold the MWAA Serverless workers; the job group's matching egress is
    `jobs_to_warehouse_5439` (2026-10-25). The deploy runner has no path to `5439` (`VPC-SharedServices` and
    `VPC-Workloads` do not peer), so its door is the Data API (9.4).
  - **Machinery.** `layers.py` rows `warehouse` (`[P]`, 53) and `warehouse-compute` (`[E]`, 54), the
    compute's `usd_per_hour = 1.44`.

  The namespace was applied 2026-10-23 at 22:07 UTC (9 added): `AVAILABLE` with `warehouse` and `dev`, the
  audit groups at 30 days, the alarms `OK`, the role with no policy, the admin secret Redshift's at
  `rate(30 days)`. Production's free trial opened with it (`SUP-145`). The compute rises with `make up
  ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift`, which brings the `redshift`
  endpoint group with it, and `WH-15` names each account's own `make down`.
- **9.2** `awsds-prod-warehouse-exec` holds no policy (read 2026-10-25), and 9.5's shape needs none. A Glue
  or Lake Formation grant would turn the auto-mounted `awsdatacatalog` on over Production's resource links,
  with the engine reading as this role rather than as the caller: a second reader of the lake, bounded only
  by the role's own grants. If a shape ever needs the role, its grants are enumerated in the register and
  `WH-1b`, which fails on any attached policy, gets a Production rule; in every case the role holds no
  `s3:*` on a lake prefix (D13).
- **9.3** `governed`, the first governed schema and its grants, as 6h 1.1-1.5 did for `lab`. **Run
  2026-10-24, 00:27 to 00:29 UTC**, each statement `FINISHED` through the Data API as the namespace's admin
  (one `execute-statement` each, `--workgroup-name awsds-prod-warehouse --secret-arn <the namespace's admin
  secret>`, the database named per statement), the theme `trades` and its 1 TB quota the user's
  (2026-10-24). The rules:
  - **Ownership.** `AUTHORIZATION` takes a user, not a role (`SUP-132`). The owner is a non-login user
    (`PASSWORD DISABLE`), never the deployer's database user, which would give the pipeline owner rights on
    the schema.
  - **Quota.** A schema defaults to `UNLIMITED`. The range is 2,048–524,288,000 MB, a breach is refused at
    commit after the transaction has overshot, and the value cannot be read back (`SUP-131`; `WH-13` is a
    permanent note).
  - **`PUBLIC`.** Each database's ACL is read and `CREATE` revoked where it appears: before, `=UC/rdsdb`
    on `public` in each database and no database ACL; after, `=U/rdsdb` and the databases' ACLs without
    `PUBLIC`.
  - **Database users.** A role's database user is `IAMR:` plus the session's `RedshiftDbUser` tag, or
    `IAMR:<role name>` for a role without one (`SUP-206`). A user that `GetCredentials` creates holds
    nothing, so both users are created first, granted through a role, and `pg_user` is read after the first
    real connection (xxv).
  - **Two creators.** The deployer's user creates and owns the tables (9.4), and the writer's user writes
    rows into them. Redshift sets default privileges per creating user, with no `FOR ROLE`, no wildcard and
    no tag, so every creator owes its own `ALTER DEFAULT PRIVILEGES FOR USER` statement and a table that
    predates it a `GRANT`; `svv_default_privileges` is the only reader (`SUP-135`), and `WH-14` fails on a
    table no role can read.
  - **Role tags.** These roles are this repository's, so their `tags` can pin `RedshiftDbUser` and
    `RedshiftDbRoles`. Whether a Glue or SageMaker session overrides a role tag is unmeasured, and a
    `RedshiftDbRoles` value naming a missing role is ignored without an error (`SUP-202`).
  - **No project.** No connection and no `AmazonDataZoneProject` tag: D26 keeps deployment targets out of
    the domain (`DenyDataZoneEntirely` on `Workloads`), so 6h's three layers collapse to the `GRANT`, and
    `WH-7` reads no project tag. `objectives.md` makes the absence a requirement: a governed database is
    read through 9.5's shape and written by 9.4's pipeline, never connected to a project.

  The readings first, `select nspname, nspacl from pg_namespace where nspname = 'public'` in `warehouse`,
  `dev` and `governed`, then:

  ```sql
  -- in warehouse, then dev, then governed (after its CREATE): PUBLIC loses what every new database grants it
  REVOKE CREATE ON SCHEMA public FROM PUBLIC;
  REVOKE ALL ON DATABASE warehouse FROM PUBLIC;
  -- the class container (in warehouse)
  CREATE DATABASE governed;
  -- in governed: the owner, a non-login user; the schema, bounded; the two roles; the two database users
  CREATE USER gov_trades_owner PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
  CREATE SCHEMA trades AUTHORIZATION gov_trades_owner QUOTA 1 TB;
  CREATE ROLE gov_trades_rw;
  GRANT USAGE ON SCHEMA trades TO ROLE gov_trades_rw;
  CREATE ROLE gov_trades_ddl;
  GRANT USAGE, CREATE ON SCHEMA trades TO ROLE gov_trades_ddl;
  CREATE USER "IAMR:awsds-prod-job-exec" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
  CREATE USER "IAMR:awsds-deploy-prod" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
  GRANT ROLE gov_trades_rw TO "IAMR:awsds-prod-job-exec";
  GRANT ROLE gov_trades_ddl TO "IAMR:awsds-deploy-prod";
  -- what the deployer's user creates, the job role's role may write (per creating user, no FOR ROLE)
  ALTER DEFAULT PRIVILEGES FOR USER "IAMR:awsds-deploy-prod" IN SCHEMA trades GRANT SELECT, INSERT, DELETE ON TABLES TO ROLE gov_trades_rw;
  ```

  `./aws/warehouse.py awsds-infra-prod --sql` passed after the run, and the audit groups carried the
  admin's connection, its statements and the three `create` events (xxvi).
- **9.4** The deploy path: the repository holds the DDL and the load job, the pipeline runs the DDL, and a
  separate principal writes the rows (decision 6).
  - **The door.** The Data API with IAM authentication, the deploy runner's only path to the workgroup,
    never the admin secret: a pipeline holding it could grant itself anything, which is the register's
    whole content, and IAM leaves no standing credential (6h decision 2).
  - **The grant**, on `awsds-deploy-prod`'s `apply-application` in
    `production/foundation/deploy-anchors.tf`: `RunTheGovernedWarehouseDdl`
    (`redshift-data:ExecuteStatement` and `redshift-serverless:GetCredentials` on `workgroup/*`, since the
    workgroup id changes on every re-create) and `FollowItsOwnStatements` (`DescribeStatement`,
    `GetStatementResult` and `CancelStatement` on `Resource "*"` with
    `redshift-data:statement-owner-iam-userid` equal to `aws:userid`, since they authorize on no resource,
    `SUP-138`; added 2026-10-25 after v0.4.2's DDL job was refused following its own statement).
  - **The loop.** Poll `DescribeStatement` with a delay between polls (no waiter, and an unpaced poll reads
    empty, `SUP-136`), and cancel on timeout or failure: the Data API does not cancel a statement whose
    client stops polling (`SUP-137`).
  - **Idempotence.** A `GRANT` is state no plan sees, so every statement is `IF NOT EXISTS` or guarded
    (xxii).
  - **The compute is raised by hand.** `DenyRedshiftCostGuardTamperingExceptInfrastructure` exempts only
    `InfrastructureAccess`, so `awsds-deploy-prod` can neither destroy `production/warehouse-compute/` nor
    lift a breached limit. A breached limit leaves the workgroup `AVAILABLE` with leader-node queries
    answering, so a job reads a refused query, never the workgroup's status (`SUP-123`).
  - **The release**, from the template's v0.4.0 (2026-10-24): `warehouse/trades.sql`, `CREATE TABLE IF NOT
    EXISTS trades.trades_notional`, run by the Production leg's manual job `production-warehouse-ddl`
    through the Data API as `awsds-deploy-prod`, a read every 5 s and a cancel past 300 s; the load
    `glue/load_warehouse.py`, a Glue job that reads the application's table, takes temporary credentials
    for `governed` through the `redshift-serverless` endpoint (`ConnectToTheGovernedWarehouse`) and writes
    over JDBC on the workgroup's port, delete and insert in one transaction, with the driver Glue provides to
    its Spark jobs; and the workflow `app-etl-warehouse`, its chain at `cron(30 7 * * ? *)`, Production's
    alone (decision 15). The compute is raised before the DDL job and the chain's run, and the chain fails
    while it is down. Since Stage 19 decision 16 (b) (2026-10-31) the workflow is the deployment project's
    and its load runs as the project role, whose `IAMR:` user holds `gov_trades_rw` since 2026-11-16 and
    whose `ConnectToTheGovernedWarehouse` is in `production/studio/warehouse.tf`
    ([`sagemaker-application.md`](../runbooks/sagemaker-application.md) §G).
- **9.5** The namespace under Lake Formation by decision 5's shape, the requirement in `objectives.md`
  (*"the governance model does not fork"*). Shape (i), a federated catalog (`aws_glue_catalog` with its
  `federated_catalog` block) read by Athena, needs the Iceberg-engine switch (9.5a); shape (ii), the one
  taken, is a **Lake Formation-managed datashare**: the producer grants `USAGE ON DATASHARE … VIA DATA
  CATALOG`, the data lake administrator registers it and maps it to a federated database, and Lake
  Formation permissions decide the rest.

  > **Two hazards on whichever object is created.** It carries `create_database_default_permissions`, the
  > `IAMAllowedPrincipals` default that acts at creation time (1.3), and a federated database born deferring
  > to IAM is a governed schema governed by nothing: so it is created alone, read back, and
  > `IAMAllowedPrincipals` revoked if there before anything is created inside it (Recipe D, third
  > instance). And the mapping is *namespace → multi-level catalog, database → catalog, schema → database,
  > table → table*: a Redshift "database" is a Glue *catalog* and a Redshift "schema" is a Glue *database*,
  > so a grant written from intuition addresses the wrong level (Lesson 53).

  **The commands**, read on AWS's step pages 2026-10-24 (`docs/REFERENCES.md`) and run 2026-10-25, `<LF>`
  the Lake Formation account, Data Governance by decision 14. The datashare's ARN is
  `arn:aws:redshift:us-west-2:<Production>:datashare:<namespace id>/trades_lf`, existing after the first
  statement:
  1. **Production, the compute up, the Data API as the namespace's admin in `governed`**, one statement
     each: `CREATE DATASHARE trades_lf;`, `ALTER DATASHARE trades_lf ADD SCHEMA trades;`, `ALTER DATASHARE
     trades_lf SET INCLUDENEW = TRUE FOR SCHEMA trades;` (later tables join; an existing one needs `ADD ALL
     TABLES IN SCHEMA trades`), `GRANT USAGE ON DATASHARE trades_lf TO ACCOUNT '<LF>' VIA DATA CATALOG;`.
     `SYS_DATASHARE_CHANGE_LOG` records each.
  2. **Production, as `awsds-infra-prod`**: `aws redshift authorize-data-share --data-share-arn <ARN>
     --consumer-identifier DataCatalog/<LF>`, expected `AUTHORIZED`.
  3. **`<LF>`, its Lake Formation administrator**: `aws redshift describe-data-shares --data-share-arn
     <ARN>`; `aws redshift associate-data-share-consumer --data-share-arn <ARN> --consumer-arn
     arn:aws:glue:us-west-2:<LF>:catalog`, expected `ACTIVE`; `aws lakeformation register-resource
     --resource-arn <ARN>`, no role and no federation flag, read back by `describe-resource` (`SUP-115`);
     `aws glue create-database` with
     `FederatedDatabase` `{"Identifier": <ARN>, "ConnectionName": "aws:redshift"}` and
     `CreateTableDefaultPermissions` `[]`, no `Description` (`SUP-098`), read back by `list-permissions` for
     `IAM_ALLOWED_PRINCIPALS` before anything else; the LF-Tags `layer=curated` and
     `classification=internal` on the database, through which Sandbox's account reached it by its existing
     tag grants with no named grant. A federated database takes no write or metadata permission.
  4. **Sandbox, its Lake Formation administrator**: `DESCRIBE` and `SELECT` to the project's access role on
     `<LF>`'s database; a receiving account grants only to its own principals and cannot pass the share on.
     The project role is not the principal the door evaluates (9.7).
  5. **Sandbox, its workgroup up, the Data API as its admin**: `CREATE DATABASE governed_trades FROM ARN
     'arn:aws:glue:us-west-2:<LF>:database/governed_trades' WITH DATA CATALOG SCHEMA governed_trades;`, a
     statement of its own (no transaction), then `GRANT USAGE ON DATABASE governed_trades` to the project's
     database user once its first IAM connection has created it; a consumer grants on the whole database
     only, and `SELECT` is the only verb a shared object takes.

  What the sitting measured where the pages are silent (`SUP-139`): a password user is refused (*"not
  authenticated with IAM credentials"*), the consumer evaluates the session's IAM principal, the share's
  table needs `TEMP` on the session's database, and the share reads with the producer's workgroup gone.
  Redshift creates a `ds:` user and a `ds:` role in the producer database, absent from `pg_user`, which
  `WH-12` reads (`SUP-141`). The consumer pays its compute and the producer its storage; the producer's
  row- and column-level security does not travel, Lake Formation's filters do. **The adoption**, applied
  2026-10-25, 17:25 to 17:26 UTC, each slice re-planned `No changes`: `production/warehouse/datashare.tf`
  holds the authorization, `allow_writes` left undeclared since a declared `false` plans a replacement
  (`SUP-322`), and `data-governance/data/warehouse-share.tf` the association and the federated database,
  each brought in by an `import` block removed after the apply. The registration and the two LF-Tag
  assignments stay commands, recorded in `AWS_STATE.md`'s two registers: `aws_lakeformation_resource` has no
  importer and would send `UseServiceLinkedRole` (`SUP-321`), `aws_lakeformation_resource_lf_tags` documents
  none, and the Data OU SCP denies deregistering.
- **9.5a** The Iceberg-engine switch against `DenyRedshiftProvisionedClusters`, live at the root since 5b.
  AWS's page says the switch makes Glue create a managed Redshift cluster for the Iceberg engines,
  always-on in shape and under an AWS managed key unless a customer key is supplied, against `docs/GOVERNANCE.md`
  §Encryption's per-account CMK rule; Redshift reads a federated catalog without it. The options: **(a)**
  carve the Glue service principal out of the deny, reopening what the estate wanted closed; **(b)** take
  shape (ii), which needs no switch and therefore no cluster; **(c)** leave the switch off, which leaves a
  Sandbox project nothing to read. **Recommended: (b)**, taken as decision 5 on 2026-10-22. **Read
  2026-11-23 in Sandbox**, where Stage 21's pass 4 turned the switch on (`SUP-474`): no cluster, but a
  Redshift Serverless managed workgroup that Glue created through `CreateManagedWorkgroup` in the caller's
  session, under an AWS-owned key and at 128 RPU (`ComputeCapacity`, read 2026-12-04 for both of Stage 21's
  sittings), listed by `ListManagedWorkgroups` alone; the trail
  holds no `CreateCluster`. The path calls none of the deny's actions, so (a) has nothing to carve out. Its
  nine minutes charged 23,040 RPU-seconds, 2.30 USD, inside the free trial (xxiii). `WH-8` lists only
  serverless namespaces and workgroups, so it cannot see a provisioned cluster.
- **9.6** The governed pair under the job role, run 2026-10-25 after the job group's egress to the
  workgroup on 5439: the chain `awsds-prod-chain-app-etl-warehouse`, started with the compute up by its
  schedule or by `aws stepfunctions start-execution` as the infrastructure user, wrote 30 rows as
  `IAMR:awsds-prod-job-exec` into the table `IAMR:awsds-deploy-prod` created; the direct put to a lake
  bucket is 2.4's refusal, the role unchanged; `awsds-prod-warehouse-exec` holds no policy (read 02:41 UTC).
  Verifications xx and xxv.
- **9.7** INT-24: a Sandbox project reads a governed table through 9.5's shape with no network path.
  Sandbox does not peer with `VPC-Workloads`, and the absence is a control (`docs/NETWORK.md` §3). A
  cross-account connection on the project's Data page is excluded by `objectives.md` (2026-09-20): it would
  make a Redshift `GRANT` the control over governed data, the fork the brief forbids. A refusal on this
  path reads as Lake Formation's (*"Required Describe on <database>"*) or Glue's *"An unknown error
  occurred"*, attributed from CloudTrail's `errorMessage`, never from `eventName` (`SUP-043`); a table's
  *"Required Describe"* says nothing of its existence (`SUP-110`). **Read 2026-10-25**:
  `eighth-experimentation`'s Query editor, as the access role's database user, read 30 rows of
  `governed_trades.trades.trades_notional`, dated 2026-10-01 to 2026-10-05, and again with Production's
  workgroup destroyed. The door took three grants the pages did not name, all to the session's principal,
  the project's access role: its catalog read (`sandbox/warehouse/`'s `ReadTheGovernedShareCatalog`), its
  Lake Formation grant, and `TEMP` on `sandbox` for the database user
  ([`redshift-connection.md`](../runbooks/redshift-connection.md) §G). The share preserves the TBAC
  expressions the estate grants by: the lake's tag grant to Sandbox's account reached the federated
  database (xxi). Read a third time on 2026-10-26 with the project role's grant revoked: the access role's
  grant alone serves the door. A producer-side revoke leaves Lake Formation rows behind (`SUP-140`, xxiv).
- **9.8** The paperwork, carried by 2026-10-26: `AWS_STATE.md`'s Lake Formation and Redshift registers (Data
  Governance's grants on the federated database, `EXC-13`'s Production row, and the database users nobody
  created: `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>`, a superuser whenever `InfrastructureAccess`
  reaches the database by IAM (`SUP-134`), and the service's `rdsdb`); `docs/GOVERNANCE.md`'s Production
  row, the namespace and its datashare as things Lake Formation governs; `terraform-live/README.md`;
  `docs/NETWORK.md`'s rows and the job group's 5439 rule; `INT-24`'s measurement. `./aws/warehouse.py`
  reads Production; `WH-15` names each account's own `make down` since 2026-10-23, and `WH-16` reads the
  datashare's two associations since 2026-10-26 (xxiv). The audit export is read, never assumed
  (`SUP-144`, `EXC-16`): Production's groups held a user connection and a user statement (xxvi).

---

## Validation

`./aws/deploytargets.py` reads this stage's objects (the `DT-*` checks, [`aws/INDEX.md`](../../../aws/INDEX.md));
`./aws/datalake.py` reads `DL-5` after every `data-governance/data/` apply. `./aws/warehouse.py`, with
`--sql` for the database half, reads the warehouse: in Production `WH-1`, `WH-2`, `WH-3` and `WH-15` read
`note` unless the `[E]` compute is up, `WH-6`, `WH-12` and `WH-14` need a database session, and `WH-13` is
a permanent note. Its burn line is read beside `./aws/egress.py`'s: `ComputeSeconds` lands per half-hour
interval, so a reading taken at a session's end under-reports and is taken again after the next interval
(`SUP-142`).

## Cost

`production/warehouse-compute/` bills nothing at rest and 1.44 USD per hour while a query runs at
`base_capacity = 4` (2.88 at 8; 0.36 USD per RPU-hour, a 60-second minimum per query), and Redshift Managed
Storage bills with the workgroup down ([`docs/PRICING.md`](../../PRICING.md)). Production's free trial
opened with the namespace on 2026-10-23 and closes 2027-01-21 (`SUP-145`), 299.71 of 300.00 read on
2026-10-25; the trial draws on `ChargedSeconds`, not `ComputeSeconds` (`SUP-143`), and the later balances are
in the log and `promotion.md`.

## Decisions due while executing

Each was taken in the log, with a recommendation stated: 4, 9 and 10 and step 3.7 on 2026-10-16; 1 to 3, 5
to 8, 11 and 12 by the user on 2026-10-22, 13 on 2026-10-23 and 14 on 2026-10-24, each as recommended; 15
on 2026-10-24 against the recommendation.

1. **The Production data CMK, and what of Production's outputs Staging reads** (1.1, 4.6). Taken
   2026-10-22, as recommended: a dedicated key, `alias/awsds-prod-data` by `docs/GOVERNANCE.md`
   §Encryption, and Staging reads nothing of Production's outputs, model archives included. Code and
   artifacts are promoted and data is not: each environment writes only to its own catalog, buckets and
   key, and a model crosses as a release artifact, through the registry or the release bucket, or is
   retrained in Staging from the governed share, its archive carrying its data's classification. Stage 10
   decision 6 holds as written, and 1.1's policies carry no Staging statement. The `s3-bucket` module turns S3 Bucket Keys on in every tag from `v0.1.0` to `v0.4.0`, with no variable, so
   the encryption context is the bucket's ARN, not the object's, and no key condition reaches a prefix:
   D31's zero-cost variant, a key condition on the object's ARN, is unavailable on every bucket the module
   creates (read 2026-10-20 on Production's module buckets, PR #225).
2. **The scan limit** (1.2). Taken 2026-10-22: 10 GB per query, to be revised against real queries at Stage
   12 rather than set high and forgotten.
3. **Whether Staging keeps a mirror of the lake** (4.1, 4.4). Taken 2026-10-22, as recommended: no mirror.
   Staging reads the governed lake read-only through the LF-Tag share Sandbox holds and writes only to its
   own catalog, buckets and key; the application's schemas live in its repository and each deploy creates
   them; a reproducible test pins an Iceberg snapshot. The controls: no write grant outside Production on the
   governed catalog; the read scoped by `classification`, `restricted` excluded or filtered (Stage 11
   decision 12); Stage 11's data events auditing every read from outside Production. The residual, a
   governed table readable where unattended tests run, is `TM-25`. The rejected mirror needed one versioned
   schema source for both catalogs (a module input, not a sync script, Lesson 14) and an owner for its merge
   requests, which `docs/GOVERNANCE.md` names nowhere. What it changed: D20 amended and 6b 2.3's revocation
   reversed; `DATA_CONSUMERS` gained Staging and 2.1 its read; 4.1 became 1.1-1.3's shape without the
   write; 4.4 withdrawn; `DT-8` inverted to read that Staging's grants read and never write.
4. **The debug window mechanics** (6.1). Taken 2026-10-16, as recommended: the `DateLessThan` trust
   condition from a tfvars value defaulting to the past. Approval is a recorded apply, closure a revert, and
   no standing machinery exists to rot.
5. **How a Sandbox project reads a governed Redshift table** (9.5, 9.5a, 9.7, INT-24). The brief narrowed
   the field on 2026-09-20 to a mechanism Lake Formation governs: a federated catalog read by Athena, or a
   Lake Formation-managed datashare; the cross-account connection is excluded by the requirement. Taken
   2026-10-22, as recommended: the datashare, since the federated catalog's Iceberg-engine switch makes Glue
   create a managed resource this project did not choose (9.5a). **Read in Sandbox, the decision unchanged**
   ([Stage 21](stage-21-redshift-s3-data-products.md) passes 4 and 8, 2026-11-23 and 2026-12-04): over a federated
   catalog of the Sandbox namespace, Redshift read a table by `"<database>@<catalog>"` from an IAM session once
   `AWSServiceRoleForRedshift` held Lake Formation's read-only seat (`SUP-475`); Athena read it through data lake
   access, whose managed workgroup runs at 128 RPU and billed each statement a minute, 0.77 USD (`SUP-474`), and
   its `INSERT` was refused by KMS (`SUP-518`); Spark read it through neither endpoint (`SUP-516`, `SUP-517`).
   Redshift mounts such a catalog only in the account that holds it, so Sandbox keeps Production's rows through
   the datashare.
6. **What a governed database is in D28's terms, and who creates its tables** (9.3, 9.4). Taken
   2026-10-22, as recommended: the DDL and the load job in the repository as ordinary application code (a
   load job Glue runs is D28's class 2c), the pipeline the only runner of the DDL, and the deployer's
   database user the only creator, with `ALTER DEFAULT PRIVILEGES FOR USER` granting the writer's rights
   through a role. A schema outside the repository leaves Staging's deploy nothing to create it from; DDL
   run as the job role keeps one creator and gives up the separation.
7. **The governed warehouse's cost guards** (9.1). Taken 2026-10-22, as recommended: the usage limit at
   Sandbox's 10 RPU-hours, the counter restarting with each workgroup, and `auto_mv` off, since a schema
   written by one load job gains nothing from views the service builds and refreshes on a 1.44 USD/hour
   meter.
8. **The governed warehouse's audit logs** (9.1). Taken 2026-10-22, as recommended: 30 days and the
   account data CMK on the three groups, with 1.1's CloudWatch Logs statement, since `useractivitylog`
   carries SQL text and in Production carries governed values.
9. **Where the job settings are enforced** (3.5). Taken 2026-10-16, as recommended: (a), the `Workloads` OU
   SCP composed from `sagemaker-denies`, binding every submitter. The rejected (b), the module as the
   permissions boundary of every submitting role, needed an `Allow *` ceiling beside the denies and
   `iam:PermissionsBoundary` on the deploy roles' `CreateRole`, and a condition attached to every submitter
   by hand will be missing from one (Lesson 14).
10. **Who reads model status from Sandbox** (3.2). Taken 2026-10-16, as recommended: both the persona from
    a laptop and the project role from a space, by `aws:PrincipalArn`; a notebook comparing its model with
    the approved one is the project role. Both own-side allows already exist: the persona's
    `ReadSageMakerStatus` and the project role's `SageMakerCrossAccountPermissions` in AWS's managed policy.
11. **Where each deployment target's query results land** ([D19](../decisions/D19-derived-zone.md)'s
    re-decision, 1.2, 4.2). Taken 2026-10-22, as recommended: each account's data slice authors both,
    `awsds-prod-derived` (`results/` at a 30-day expiry) and `awsds-prod-athena` in Production,
    `awsds-staging-derived` and `awsds-staging-athena` in Staging, since neither `consumer-data-v0.6.0` nor
    any service in a deployment target supplies them, and the names are the ones `./aws/deploytargets.py`,
    `identity/sso/README.md` and Stage 11 read.
12. **The Glue job's network, and who owns the job security group** (2.4, 2.5, 4.3, 9.1). Taken
    2026-10-22, as recommended: (a), a Glue network connection in each target's private tier and one job
    security group per account, both `[P]` in `*/sagemaker/` (`network.tf`, `awsds-<env>-jobs`), Glue's
    workers reaching each other through a self-referencing rule; the application slice reads
    `job_security_group_id` and `glue_connection_name` from the outputs rather than declaring them (Stage
    10 decision 20 (b)), and `lakeformation` joined both egress slices. The rejected: (c), no connection,
    refuses 2.5, since the pickup's direct reads reach the drop-box only through `VPC-Workloads`' gateway
    endpoint (`DenyOutsideTrustedNetworks`); (b), the objects `[E]` in the application slice, breaks 9.1's
    group-to-group `5439` rule at every teardown.
13. **Whether, and where, `AllowFullTableExternalDataAccess` is turned on for the governed write** (2.4,
    2.5). AWS's page names the flag as the full-table-access mode's first step (*"allow third-party query
    engines to access data without the IAM session tag validation"*) and does not say whose account's flag
    a cross-account vend reads. Taken 2026-10-23, as recommended: (a), Production's flag by the user's hand
    in the Lake Formation console (*Administration → Application integration settings*), bracketed by
    `DT-5`, Terraform keeping it through `ignore_changes`, the lake's resource to follow if the first run's
    wording named the mode. It did, so `data-governance/data/lakeformation.tf` gained
    `allow_full_table_external_data_access = true`, applied 2026-10-23 at 22:03 UTC under `DL-5`'s bracket;
    the third run, with Production's flag off, committed (2026-10-24): the owner's flag is required and the
    engine's is not (`SUP-111`). Production's flag was turned off for good on 2026-10-25, bracketed by
    `DT-5`; the flag reads `true` in Sandbox and Data Governance and unset in Production and Staging
    (`SUP-112`). The cost: with the flag on, a principal holding full-table permissions in that account can
    vend S3 credentials for a whole table outside an integrated engine (`GetTemporaryGlueTableCredentials`),
    the residual `TM-26` carries; its Production half closed with the flag. The console's settings page is
    refused in `us-east-2` by `CT.MULTISERVICE.PV.1`'s guardrail and answers in `us-west-2`. The rejected:
    (b) the flag as a `consumer-data` input in every consumer account; (c) the governed write through Athena,
    which leaves the pickup to a second job.
14. **The account that registers the datashare, and so grants it** (9.5, 9.7, INT-24). An LF-Tag created in
    one account cannot be put on a resource shared from another, and an account that receives a Lake
    Formation share cannot pass it on; AWS's own pattern puts a central governance account between producer
    and consumer. Taken 2026-10-24, as recommended: (a) Data Governance. Production grants the share `VIA
    DATA CATALOG` to the lake's account and authorizes `DataCatalog/<Data Governance>`; the lake's
    administrator associates it, registers it, creates the federated database, tags it with the lake's own
    `layer`, `businessunit` and `classification`, and grants Sandbox: one ontology and one grantor for every
    governed read. The registration is permanent, since `DenyLakeDeletionAndDeregistration` refuses
    `lakeformation:DeregisterResource` in the `Data` OU, so its removal is an SCP amendment. The
    administrator's calls (`redshift:AssociateDataShareConsumer`, `redshift:DescribeDataShares`,
    `glue:PassConnection` on `aws:redshift`) are inside `InfrastructureAccess`, and no organization policy
    denies them in the `Data` OU (read 2026-10-24). The rejected: (b) Production registering its own share,
    with a second ontology or named grants only; (c) Sandbox registering it, whose administrators include
    the SMUS roles (open question 24).
15. **Who starts the warehouse load** (9.4). Staging has no warehouse, so whatever starts the load runs in
    Production alone and nothing rehearses it. Recommended (a), a manual job of the Production leg after
    `production-deploy`. **Taken 2026-10-24: (b)**, a workflow of Production's own: `app-etl-warehouse`'s
    one task, its chain at `cron(30 7 * * ? *)`; a run with the compute down fails at `GetWorkgroup`, heard
    by the chain's failure rule. The DDL stays the pipeline's manual job (decision 6). Amended by
    [Stage 19](stage-19-smus-native-data-product.md) decision 16 (b), taken 2026-10-31: `app-etl-warehouse`
    joins the application's manifest, the `prod` stage's bootstrap alone creates it in `deploy-production`,
    and its load runs as that project's role, holding 9.3's warehouse grants for its own `IAMR:` user.

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Do the parameter readings bracket every LF-settings apply unchanged (`DT-5`, `DL-5`)? **Yes, 2026-10-22 to 2026-10-25**: pass 2's lake apply, Production's and Staging's Recipe D settings applies (Staging's version moved 1 to 4, the apply's own change) and each of decision 13's flag changes, each read with the administrator, the default lists and the parameters unchanged | 1.5, 2.2, 4.5 |
| ii | Does the write share arrive with a fresh session and no pending RAM invitation (INT-11's org path for the third consumer)? **Yes**: on the RAM side at 2.2, on the catalog side at 2.3, since Production has no data lake administrator in between (`SUP-102`) | 2.2, 2.3 |
| iii | Does the write pair hold: the LF write succeeds and the direct `PutObject` is denied on the identity side (D13)? **Yes, 2026-10-23 and 2026-10-24**: the inserts committed through the share (22:06:11 UTC, then 22:26:46); the direct put was refused by the lake's data key, *"not authorized to perform: kms:GenerateDataKey on this resource because the resource does not exist in this Region, no resource-based policies allow access, or a resource-based policy explicitly denies access"*, one layer before the S3 wording, the role's missing `s3:PutObject` attached and unexercised (Lesson 20) | 2.4 |
| iv | Does the pickup read, curate and delete, and does the drop-box KMS grant reach the exact 3.1 role name (Stage 5a's contract)? **Yes, 2026-10-23 at 22:09 UTC**: one CSV listed, its ten rows read under the lake key as `awsds-prod-job-exec` and curated, the key deleted | 2.5 |
| v | Is the registry gate real: the Sandbox readers decision 10 named read status only, and an approval lands only under `awsds-deploy-prod` (INT-07)? **Yes**: the persona's half 2026-10-23 and the project role's 2026-10-26, `DescribeModelPackageGroup` answered and `CreateModelPackage` refused *"because no resource-based policy allows the sagemaker:CreateModelPackage action"*; the approval half 2026-10-25, `production-register` and `production-approve` writing version 1 of `awsds-prod-model-app-etl`, CloudTrail's `CreateModelPackage` and `UpdateModelPackage` both by `awsds-deploy-prod` | 3.4 |
| vi | Does the enforced workgroup override a client-requested result location, and does the scan limit cancel? **The override yes, 2026-10-23**: a query asking for `s3://awsds-prod-outputs/not-enforced/` landed under `s3://awsds-prod-derived/results/`, the workgroup enforced with a 10,737,418,240-byte cutoff. The cancel waits for a table past 10 GB; moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5 | 5.4 |
| vii | Are the Production negatives denied naming the set's deny (D18)? **Three of three**: `CreateModelPackageGroup` (in place of `CreateTrainingJob`, which the `Workloads` document's job settings answer first) and `StartJobRun` by `DenyProductionControlPlane` (2026-10-23); `ExecuteStatement`, which validated before it authorized with no workgroup (`SUP-001`), by `DenyMintingARedshiftDatabaseSession` on the workgroup's ARN with the workgroup up (2026-10-26) | 5.4 |
| viii | Does `DataScientistStagingAccess` read back with `DenyEveryWrite` and no Athena, and is its assignment the one 6b made (Lesson 22)? **Yes to both, 2026-10-18**: `DT-10` reads `DenyEveryWrite` and no Athena allow; `./aws/list-identities.py` reads the set assigned in `Staging Account` to `sso-group-data-scientists` alone, and the Identity account's CloudTrail since 2026-08-20 holds one `CreateAccountAssignment` for it, at 2026-09-06T04:35:35Z, ten seconds after 6b step 2.1 deleted `DataScientistAccess` and `DevEnvStewardAccess` there, and no delete since | 5.2 |
| ix | Does INT-05 hold from both directions: the `VPC-Workloads` branch for workloads, the principal branch for the persona from any network, every other principal refused off the endpoint? **The principal branch yes, 2026-10-23** (8.3). The `VPC-Workloads` branch and the off-endpoint refusal moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5 | 1.4, 8.3 |
| x | What fraction of the S3 console works for the persona under 1.1's principal branch (INT-06, open question 8)? **One page, 2026-10-23**: the object listing under a named prefix reached by URL; the bucket list, the root and every bucket-level tab refuse; `README.md` told, the question closed | 8.2 |
| xi | Is the escape hatch closed at rest, open only in the window, alarmed on every successful assumption, and does a `CreateSpace` under it die on the OU policy? **Three of four answered, 2026-10-22 and 2026-10-23**: closed at rest (`DT-9`), open in the window, alarmed on each of three assumptions (the rule's `TriggeredRules` and one topic message per assumption); `CreateSpace` died on the role's own identity policy, one layer before the OU document, which the battery's infrastructure user is the principal to exercise (Lesson 20); the closed trust refused on 2026-10-23 | 6.3 |
| xii | Does the Staging role read an approved model version (INT-07's registry half)? **Yes, 2026-10-25**: the simulator read `awsds-deploy-staging`'s identity half, and `v0.4.6`'s `staging-model` read version 1 *Approved*, Production's trail holding the `DescribeModelPackage` at 23:46:03 UTC under that role. **Retired 2026-11-23** with INT-07's registry half ([Stage 17](stage-17-sandbox-machine-learning.md) step 9.11): no Staging principal reads Production's registry | 4.6 |
| xiii | Does the end-to-end promotion pass against the real catalogs, and does a schema drift planted in the application's schema source fail the integration tests, not the deploy? **Yes, 2026-10-25** (Stage 8's log): `v0.4.2` passed every leg (pipeline #80), and `v0.4.5`'s drift failed `staging-test` at the Glue job, *"lake.curated.trades lacks book"*, Production untouched (Stage 8 ix) | 8.5 |
| xiv | In Production and Staging, do both create-default lists read `[]` before the slice's first catalog object exists, and does no database carry an `IAMAllowedPrincipals` grant afterwards? **Yes in both, 2026-10-22**: Recipe D's first step read both lists `[]` (Production after `DT-5` had read one `IAMAllowedPrincipals` entry in each at 19:45Z), and after the rest no grant in either account names `IAM_ALLOWED_PRINCIPALS` | 1.3, 1.5, 4.1 |
| xv | Does a `Create*Job` without the settings fail when a role other than the job's own submits it, naming decision 9's policy, and does `DT-11` read the enforcement back? **For the infrastructure user yes, 2026-10-18**: each row `DENY-SCP` naming the `Workloads` document, `DT-11` passing. The simulator cannot separate the statements for a deploy or execution role (Stage 10 xviii: every variant `explicitDeny` by the organization). Both halves moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5, the execution role the deployment project's since Stage 19 item 31 | 3.5, 3.6 |
| xvi | Which shape did serverless inference take, and is it written into `AWS_STATE.md`? **The SCP deny, 2026-10-18**: applied and probed (`DENY-SCP` after, `ALLOWED` before), recorded in `AWS_STATE.md` section C | 3.7 |
| xvii | Does a job reach `sagemaker.runtime` from a subnet in the AZ its single-AZ endpoint is not in? **No subject since 4.3a** removed the endpoint; moved 2026-11-23 to [Stage 17](stage-17-sandbox-machine-learning.md) 9.8, the endpoint increment (its decision 18 (b)), which brings `sagemaker.runtime` back into both targets | 4.3a |
| xviii | Does the governed namespace read back at `base_capacity = 4` with its usage limit, `max_capacity = 8`, `price_performance_target` disabled, the `DataStorage` alarm and no project tag, and do its three log groups carry a retention, so `EXC-10` stays at one? **All, 2026-10-25 and 2026-10-26**: base 4, max 8 and the usage limit; no project tag (`WH-7`); both alarms `OK` (`WH-4b`); the audit groups at 30 days (`WH-4`); `price_performance_target` `DISABLED` three minutes after a workgroup's creation (`WH-2`) | 9.1 |
| xix | Does 9.5's Lake Formation object carry `IAMAllowedPrincipals` after creation (Recipe D, third instance)? **No, 2026-10-25**: `governed_trades` holds its creator's `ALL` alone and no grant to `IAM_ALLOWED_PRINCIPALS`, its `CreateTableDefaultPermissions` `[]`; Data Governance's default lists have been empty since Stage 5a | 9.5 |
| xx | Does the governed pair hold: a governed schema write under the job role succeeds, and its direct `PutObject` to a lake bucket is still denied? **Yes, 2026-10-25**: the load inserted 30 rows into `trades.trades_notional` as `IAMR:awsds-prod-job-exec`; the direct put is 2.4's refusal by the lake's data key | 9.6 |
| xxi | Which mechanism carries INT-24, and does a Lake Formation share of a federated resource preserve the TBAC expressions this estate grants by, where DataZone's Glue path refuses them (Stage 6f 3.2)? **Shape (ii), and yes, 2026-10-25**: the lake's tag grant reached the federated database in Sandbox, and a project read the governed table through it with no network path | 9.5a, 9.7 |
| xxii | Does the promotion pipeline's second run survive an existing schema? **Yes, 2026-10-25**: `production-warehouse-ddl`'s retry ran `CREATE TABLE IF NOT EXISTS` over the table its first run had created and read back `IAMR:awsds-deploy-prod` and 30 | 9.4 |
| xxiii | Does the Iceberg-engine switch create a managed Redshift cluster in the account, and does `DenyRedshiftProvisionedClusters` refuse it (its `CreateCluster` half's first exercise)? **No cluster, read 2026-11-23 in Sandbox** (9.5a, `SUP-474`): a Redshift Serverless managed workgroup, at 128 RPU by its `ComputeCapacity` (read 2026-12-04, Stage 21 8.15); the deny's `CreateCluster` half stays unexercised. Both moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5 | 9.5, 9.5a |
| xxiv | On the datashare path, does a producer-side revoke leave Lake Formation permissions behind, as documented, and does the register notice? **Yes, and no: read 2026-10-26** on [`promotion.md`](../runbooks/promotion.md) §N.4a (`SUP-140`). The revoke took the share out of both accounts' control plane (`InvalidDataShareFault` to the producer too), with the lake catalog's association and the federated table, and left the registration, `governed_trades`, its creator's `ALL`, its LF-Tag and Sandbox's named grants; Sandbox's read was refused by Glue (*"No glue catalog datashare is found"*), not by Lake Formation. No instrument noticed: `datalake.py` passed, and `WH-12` passed one user-role grant short. `data-governance/data/` could not plan until the re-grant, its data source reading null (`SUP-323`). `WH-16` reads the share's two associations since the same evening and fails on a revoke. The re-grant was the SQL and two applies, the authorization and the association, each re-planned `No changes`; the table's tag assignment came back with the table, and 9.7 read 30 rows again | 9.7 |
| xxv | Which database users do the job role's and the deploy role's sessions land on, and does the job role write a row into a table the deployer's user created? **2026-10-25**: `IAMR:awsds-prod-job-exec` and `IAMR:awsds-deploy-prod`, neither a superuser; the job role wrote 30 rows into `trades.trades_notional`, owned by the deployer's user | 9.3, 9.4 |
| xxvi | Do the Production audit groups hold a user connection and a user statement, logged while the workgroup was up (`EXC-16`)? **Yes, 2026-10-24 at 00:35**: `connectionlog` holds the admin's Data API session, `useractivitylog` its `CREATE SCHEMA trades …` statement and `userlog` three `create` events (`SUP-144`) | 9.8 |
| xxvii | Does the Data API job cancel its statement on a timeout, and does `DescribeStatement` read the cancellation? **The read half yes, 2026-10-25**, once `FollowItsOwnStatements` let the deploy role follow its own statements; no statement has run past the 300 s bound. The cancel moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5 | 9.4 |
| xxviii | Does the full-table-access mode admit the job role's write holding `INSERT`, `DELETE` and `ALTER` without `ALL`; is `AllowFullTableExternalDataAccess` needed in the engine's account, the lake's, or both; does the commit need `glue:UpdateTable`; does the vend carry `vpcEndpointId` (Stage 10 0.5)? **Answered 2026-10-23 and 2026-10-24 but one clause** (`SUP-111`): the writer is admitted without `ALL`; the owner's flag is required and the engine's is not; the vend is logged as `GetDataAccess` and carries the `lakeformation` endpoint's `vpcEndpointId`. The commit ran with `glue:UpdateTable` on the role; a run without it moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5 | 2.4, decision 13 |

## Risks still live

1. Every account with a `DataLakeSettings` resource can zero its own `Parameters` on any apply, and its
   create-default permissions act at creation time, so a catalog object created in the same apply as the
   settings, or the federated database 9.5 creates, is born deferring to IAM, permanently and invisibly.
   `DT-5` and `DL-5` are read after every apply, and Recipe D is the two-step (1.3, `SUP-311`).
2. The lake trusts a VPC by its gateway endpoint, and Production has three: a trusted-network entry read
   from `production/foundation/` admits the build plane and refuses the jobs, and the bucket's deny names
   neither (1.4).
3. A job's settings bind whoever submits it: written as a boundary on the job's own role they bind nothing,
   and the failure is silent, the job running off the VPC with a network (3.5).
4. Two contracts are spelled, not enforced: `awsds-prod-job-exec` (Stage 5a's statements name it) and
   Staging's read-share expression (2.1). A typo fails closed later, with an error naming a policy rather
   than the typo (Lesson 14); `deploytargets.py` reads both sides.
5. Staging reads governed data (decision 3, `TM-25`): a governed table is readable where unattended tests
   and the data scientists' Staging reads run. The read is scoped by `classification`, no grant outside
   Production writes, and Stage 11's data events audit every read from outside Production.
6. Query results are visible within the persona: one enforced result location per account lets any
   `DataScientistProdAccess` holder read another's query output (`TM-19`), a stated limit at lab scale (D31
   keeps it from the approvers and Staging); per-user isolation would need per-user workgroups, which the
   identity seam forbids as a resource per person.
7. The escape hatch is authored by the identity it cannot constrain (Lesson 18): the controls above it are
   detective, the alarm on every successful assumption and a trail its user cannot edit.
8. The warehouse bills per query-hour on a shared meter, and an idle one bills anyway through an open
   transaction, a connection pool's keep-alive, a cancelled query, or a Data API statement whose client
   stopped polling, which ran 6 h 33 min in Sandbox (`SUP-137`); a pipeline's connection is watched by
   nobody. The usage limit with `breach_action = deactivate` and `make down` are the guards, and the
   pipeline cannot take the compute down (9.4).
9. The register holds Production's Redshift `GRANT`s beside the lake's Lake Formation grants, and Redshift
   grants have no `list-permissions`: they are read from `SVV_*` inside a database session, a credential
   the other instruments do not need. `WH-12` reports the grants and always passes; `WH-14` fails on a
   table no role can read.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
