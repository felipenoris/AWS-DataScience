# Pricing

Prices for region `sa-east-1`, with `us-west-2` alongside in every table: `us-west-2` is the region the
project deploys in (`CLAUDE.md`) and the region the estimates in `docs/plan/cost-model.md` were written
for, so the São Paulo premium is a measurement.

---

## 0. Method

Every number in this file was read from the AWS Price List bulk API. The endpoint is public and needs no
credentials:

```bash
curl -s 'https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonMWAA/current/sa-east-1/index.json' | jq '.products, .terms.OnDemand'
```

Substitute the service code (`AmazonEC2`, `AmazonVPC`, `AWSELB`, `awskms`, `AmazonS3`, …) and the region.
The full list of service codes is at `offers/v1.0/aws/index.json`; the regions a service is offered in are
at `offers/v1.0/aws/<service>/current/region_index.json` — which is also how the CodeArtifact gap in §9
was found.

Read on **2026-08-08**. The individual offer files carry their own publication dates (MWAA 2026-04-20,
VPC 2026-07-24, S3 2026-08-07); AWS republishes an offer file only when something in it changes, so a rate
can be a few months old without being stale. The EMR Serverless and DNS Firewall rows were read on
**2026-08-16** (offer files `ElasticMapReduce` 2026-07-17, `AmazonRoute53`), when the Stage 6 revision made
both services load-bearing: EMR Serverless is the VPC-capable replacement for the Athena Spark default the
stage disables, and DNS Firewall was egress design A's allowlist mechanism. Since 6c step 5.7 DNS Firewall
closes the **resolver channel** only (ten names); the internet filter moved to the proxy's source-scoped
lists.

The three `t3` rows read on 2026-08-21 came through a different door (`t3.xlarge`/`t3.2xlarge` in §8 and
§3, for the image build host: Stage 6's buildbox, then Stage 7's build runner `production/runners/`): the `AmazonEC2` bulk offer file
for one region is hundreds of megabytes, so those were read with **`aws pricing get-products`** — the
Price List *Query* API, same catalogue, filtered server-side on `instanceType`/`location`/
`operatingSystem=Linux`/`tenancy=Shared`/`preInstalledSw=NA`/`capacitystatus=Used`. It needs credentials
where the bulk endpoint does not. The `1.62` ratio they land on is the one every other `t3` row here
carries.

The prices are on-demand, list, pre-tax, in USD. They exclude the AWS Free Tier, any private pricing, and
Brazilian taxes, which are added on the invoice for accounts billed through AWS Brazil. Monthly figures use
**730 hours** unless stated otherwise.

The **ratio** column is `sa-east-1 ÷ us-west-2`. The premium is not uniform: it is **1.00** for KMS,
Config, CloudTrail, Security Hub, Network Firewall, Private CA, Lambda, public IPv4 and VPC peering, and 2x
for others.

---

## 1. MWAA and the D7 alternatives

D7 builds **MWAA Serverless** only (§1.3), since its amendment of 2026-09-05. The provisioned environment
(§1.1-1.2) stays priced as the record of why; alternative **(B)**'s unit prices (§1.4) price the chain
layer D41 builds above the workflows since 2026-10-15, a Step Functions state machine and a Scheduler
schedule per chain, with no Lambda or Fargate step.

### 1.1 MWAA environment fee

Charged **per hour the environment exists**, at one-second resolution, whether or not a DAG runs. It is not
per execution: an idle environment costs the same as a busy one.

| Environment class | `sa-east-1` USD/h | `us-west-2` USD/h | Ratio | `sa-east-1` /month (730 h) | `us-west-2` /month |
|---|---|---|---|---|---|
| `mw1.micro` | 0.498617 | 0.29 | 1.72 | **364.00** | **211.70** |
| `mw1.small` | 0.842490 | 0.49 | 1.72 | **615.02** | **357.70** |
| `mw1.medium` | 1.272332 | 0.74 | 1.72 | 928.80 | 540.20 |
| `mw1.large` | 1.702174 | 0.99 | 1.72 | 1 242.59 | 722.70 |
| `mw1.xlarge` | 3.404348 | 1.98 | 1.72 | 2 485.17 | 1 445.40 |
| `mw1.2xlarge` | 6.808696 | 3.96 | 1.72 | 4 970.35 | 2 890.80 |

The `~USD 350/month` quoted in `docs/GENERAL_PLAN.md` is `0.49 × 730 = 357.70` — `mw1.small` in
`us-west-2`. At 744 hours (a 31-day month) the same environment is USD 364.56, the source of the "USD 360"
figure. The ratio is a flat **1.72** across every class.

The unit of billing is the **environment** — the AWS resource created by `CreateEnvironment`
(`AWS::MWAA::Environment`), not the account, the user or the DAG. The figures above are for one
environment, in one account, in one Region, for one month.

| Does it multiply the fee? | | |
|---|---|---|
| **Users** | No | No per-seat charge. Airflow UI access is IAM/Identity Center; one data scientist or twenty cost the same |
| **DAGs / pipelines** | No | DAGs live in an S3 bucket the environment reads. 1 or 200 DAGs, same fee |
| **Executions** | No | A DAG that runs hourly and a DAG that never runs cost the same in environment fee. This is what makes MWAA bad for sporadic use |
| **Number of environments** | **Yes, linearly** | Quota: **10 per account per Region**, adjustable |
| **Environment class** | **Yes** | `mw1.micro` → `mw1.2xlarge`, §1.1 |
| **Concurrency** | **Yes** | Autoscaling adds *worker instances*, billed per hour at the rates in §1.2. Quota: 25 workers per environment |
| **Extra schedulers / web servers** | **Yes** | Billed per hour while configured, not per use. Quota: 5 web servers per environment |
| **Metadata database storage** | **Yes** | Per GB-month, per environment |

The base environment fee includes **1 worker, 2 schedulers and 2 web servers** — read off AWS's worked
example on the pricing page (Airflow 2.8.1); the composition can differ by Airflow version, so confirm it
for the version deployed. Everything beyond that is a separate hourly line. Volume reaches the bill through
**concurrency**, not quantity: 200 DAGs staggered through the day fit in the included worker; five DAGs
that all fire at 03:00 scale workers out. The environment scales back down to `MinWorkers` (default 1) when
the queue drains; the environment fee does not.

Consequence for the promotion chain (D20, D21): giving Development, Staging and Production each its own
Airflow means three environments, 3 × USD 357.70 = **USD 1 073/month** in `us-west-2`, or USD 1 845 in
`sa-east-1`. This plan does not do that: D7 removed the provisioned environment on 2026-09-05, and
`awsds-org-scp-baseline`'s `DenyProvisionedMwaa` refuses one in every account (Stage 10 step 4.3). MWAA
Serverless has no environment fee, so nothing multiplies (§1.3).

### 1.2 MWAA add-ons

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| Additional worker — small / medium / large (USD/h each) | 0.094565 / 0.189130 / 0.378261 | 0.055 / 0.11 / 0.22 | 1.72 |
| Additional scheduler — small / medium / large (USD/h each) | 0.094565 / 0.189130 / 0.378261 | 0.055 / 0.11 / 0.22 | 1.72 |
| Additional web server — small / medium / large (USD/h each) | 0.094565 / 0.094565 / 0.189130 | 0.055 / 0.055 / 0.11 | 1.72 |
| Metadata database storage (USD/GB-month) | 0.19 | 0.10 | 1.90 |

Auto-scaling adds worker hours on demand; extra schedulers and web servers are provisioned and billed for
the whole life of the environment, like the environment fee itself.

### 1.3 MWAA Serverless

GA November 2025. **No environment fee** — billed per task, for the task's duration, with a one-minute
minimum.

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| Managed task (USD per task-hour) | 0.104 | 0.088 | 1.18 |

**Runs measured in Sandbox** (Stage 6i, 2026-10-11, `us-west-2`). A processing workflow (a sensor, a
`SageMakerProcessingOperator` job on `ml.t3.medium`, a delete) costs about **0.029 per run**: about 15
task-minutes (0.022), because the processing task holds its worker for the whole job, and 450-485 s of
the job (0.006-0.007). Of the processing task's 13 minutes, about 3 are the instance's provisioning, 7
the 6.97 GB image pull and 2.5 the tail after the job ends; the command ran in one second. A workflow
whose work runs on the worker costs 0.003-0.0044 per run (two or three tasks at the one-minute minimum),
and a sensor that waits out its 10 minutes 0.015.

D7 tries this variant first: Airflow with the cost shape of alternative B, and the one place in this file
where the São Paulo premium nearly disappears (1.18x against 1.72x). Available in both `us-west-2` and
`sa-east-1`. Terraform: **`awscc_mwaaserverless_workflow`** (Cloud Control, from
`AWS::MWAAServerless::Workflow`); the classic `aws` provider has no Serverless resource yet (D28,
INT-14 of the plan).

What the price gives up, and what it gains:

| | MWAA Serverless | MWAA provisioned |
|---|---|---|
| Workflow definition | **YAML** (DAG-factory format), with a converter for Python definitions; `PythonOperator` and `BashOperator` tasks run code from a separate package, billed as managed tasks (added 2026-08-17) | Python DAGs, custom operators, plugins |
| Airflow version | v3, Python 3.12, fixed | Selectable |
| Airflow web UI | **None** — monitoring through logs | Full web interface |
| Execution identity | **One IAM role per workflow**, task-isolated compute | One environment role shared by every task |
| Scheduling | EventBridge Scheduler, internally | Airflow scheduler |
| Startup | Each task provisions compute first | Warm, when worker capacity exists |
| Networking | Tasks can run in your VPC | Environment lives in your VPC |

**One execution role per workflow** is a least-privilege property provisioned MWAA cannot offer, where
every task inherits the same environment role. Against the data-perimeter design in
`docs/plan/architecture.md` §4.2 that argues for Serverless independent of cost. The missing Airflow UI
argues the other way, and is a real loss for a data scientist debugging a DAG.

### 1.4 Alternative B — the unit prices

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| EventBridge Scheduler — scheduled invocations (USD per million) | 1.70 | 1.00 | 1.70 |
| EventBridge — custom events received (USD per million) | 1.00 | 1.00 | 1.00 |
| Step Functions **Standard** — per state transition (USD) | 0.0000375 | 0.000025 | 1.50 |
| Step Functions **Express** — per request (USD) | 0.000001 | 0.000001 | 1.00 |
| Step Functions **Express** — duration, first 3.6M GB-s (USD/GB-s) | 0.00001667 | 0.00001667 | 1.00 |
| Lambda — duration, x86, tier 1 (USD/GB-s) | 0.0000166667 | 0.0000166667 | **1.00** |
| Lambda — duration, ARM, tier 1 (USD/GB-s) | 0.0000133334 | 0.0000133334 | **1.00** |
| Lambda — requests (USD each) | 0.0000002 | 0.0000002 | **1.00** |
| Fargate — vCPU (USD/h) | 0.0696 | 0.04048 | 1.72 |
| Fargate — memory (USD/GB-h) | 0.0076 | 0.004445 | 1.71 |
| Fargate ARM — vCPU (USD/h) | 0.0557 | 0.03238 | 1.72 |
| Fargate ARM — memory (USD/GB-h) | 0.00612 | 0.00356 | 1.72 |

Lambda has no São Paulo premium; Fargate has the full 1.72x. Under design B the region choice barely
matters for the orchestration and matters entirely for the container steps.

### 1.5 Worked comparison — one nightly workflow

Assumptions: 10 tasks per run, 10 minutes each (≈1.67 task-hours per run), one run per day, 30 days;
containers on ARM Fargate at 1 vCPU / 2 GB; ~12 Step Functions state transitions per run.

| Implementation | `sa-east-1` USD/month | `us-west-2` USD/month |
|---|---|---|
| **B** — EventBridge + Step Functions + Fargate (ARM) | schedules 0.00005 + transitions 0.014 + 50 Fargate-h **3.40** ⇒ **≈ 3.41** | 0.00003 + 0.009 + **1.98** ⇒ **≈ 1.99** |
| **A** — MWAA Serverless (50 task-hours) | **≈ 5.20** | **≈ 4.40** |
| **A** — MWAA `mw1.micro`, environment left up | **≈ 364.00** + task compute | **≈ 211.70** + task compute |
| **A** — MWAA `mw1.micro`, `[E]`, 8 h per comparison run | **≈ 3.99** per run | **≈ 2.32** per run |

The last two rows carry the `[P]`/`[D]`/`[E]` argument: the same environment costs USD 364 or USD 4
depending only on whether anyone destroys it. The first two rows are close enough that the D7 comparison
will be decided by operational fit — DAG portability, retry semantics, how a failure is observed — not by
price.

---

## 2. The monthly floor (`docs/plan/cost-model.md`), re-priced

Paid every month even with the lab shut down. Same rows as `docs/plan/cost-model.md`, same assumptions, both regions.

| Item | Rate (`sa-east-1`) | Rate (`us-west-2`) | `sa-east-1` /month | `us-west-2` /month |
|---|---|---|---|---|
| Organization, accounts, Identity Center, VPC, subnets, IGW, security groups, IAM roles | — | — | **0** | **0** |
| GitLab EBS volume (20 GB gp3 since 2026-11-10, 50 before) | 0.152 USD/GB-mo | 0.08 USD/GB-mo | 3.04 | 1.60 |
| Elastic IP for WireGuard (idle or in use) | 0.005 USD/h | 0.005 USD/h | 3.65 | 3.65 |
| KMS customer-managed keys (one tfstate key per Terraform-managed account until 2026-12-04, plus one data CMK per account that holds data — the lake's `alias/awsds-data-data` and each Interactive account's (D31) — plus D36's second state key `alias/awsds-prod-tfstate-pki`, created by `production/bootstrap/` on 2026-08-15 and encrypting `production/pki/`'s state since that slice's apply on 2026-10-12 (Stage 7 pass 1) — plus the supply-chain key `alias/awsds-prod-registry` (`production/registry/`) and one project key per Interactive account, `alias/awsds-<env>-project` (`terraform-modules/sagemaker-prereqs/`), all three applied 2026-08-21; the encryption rule is `docs/GOVERNANCE.md` §Encryption) — plus, from Stage 6c step 4.11, the proxy access log's key `alias/awsds-prod-proxy-log` in `production/networking/`, the first key in this estate created for a log. Every other log group declined a CMK on the same arithmetic (USD 1/key-month against a debugging log); this one takes it because it records what left the estate. The proxy's key was applied at 6c pass 4 (14 keys); **Stage 7 step 1.1 adds `alias/awsds-prod-gitlab`** (`production/foundation/`, 2026-10-12), the key under GitLab's two buckets and its data volume, its own for D14's option-preservation reason; **Stage 9 passes 3 and 5 add `alias/awsds-prod-data` and `alias/awsds-staging-data`** (`production/data/`, `staging/data/`, 2026-10-22), the deployment targets' data keys; **Stage 6f step 11.2 adds `alias/awsds-data-project`** (`data-governance/publishing/`, 2026-10-26), the lake-publishing pilot's project key, destroyed on 2026-12-02 with the pilot's rollback, which deleted the slice; **Stage 19 step 4.4 adds `alias/awsds-staging-project` and `alias/awsds-prod-project`** (`staging/studio/`, `production/studio/`, 2026-11-11), the deployment projects' keys: 17 keys, counted on 2026-11-30 (Development's three left at Stage 6b). **Stage 12 decision due 6 removed eight** (step 11, 2026-12-02 to 2026-12-04): the proxy log's key, `awsds-prod-gitlab` folded into `awsds-prod-registry`, `awsds-data-project` with Stage 6f's 11.12, and the five `awsds-<env>-tfstate` keys, their buckets' default becoming the AWS managed key `aws/s3`, which bills no monthly fee; `-tfstate-pki` stays (D36). 9 keys since 2026-12-04 15:48 UTC | 1.00 USD/key-mo | 1.00 USD/key-mo | 9.00 since 2026-12-04 | 9.00 since 2026-12-04 |
| S3 data + state + backups (~25 GB Standard) | 0.0405 USD/GB-mo | 0.023 USD/GB-mo | ~1.50 | ~1.00 |

The KMS row's unit is a key **version**, not a key — read from AWS's KMS pricing and key-rotation pages
(`docs/REFERENCES.md`), not from the bulk API: the rate above is the API's, this paragraph is the
documentation's. A rotation-enabled CMK bills **1 version in its first year, 2 after its first rotation,
3 after its second, and is capped there**, a rotation on demand (`RotateKeyOnDemand`) counting as an
automatic one does. Every CMK in this design was created with `enable_key_rotation = true` and no
`rotation_period_in_days`, the 365-day default, measured live 2026-08-21, `True 365` on every key. Stage 12
decision due 5 turns automatic rotation off: 14 keys read `False` since 2026-12-02 and `awsds-staging-data`
and `awsds-prod-data` since 2026-12-03, before any rotation. Eight keys are pending deletion, billing nothing:
`awsds-data-project` and `awsds-prod-proxy-log` since 2026-12-02 (Stage 6f's 11.12, Stage 12 step 11.1),
`awsds-prod-gitlab` and the five `awsds-<env>-tfstate` keys since 2026-12-04 (steps 11.2.3 and 11.3.3).
Cost Explorer, read 2026-12-04, has Production's `us-west-2-KMS-Keys` line at 0.2258 USD a day on 2026-12-02
and 0.1935 on 2026-12-03, the day after the proxy log's key was scheduled. The same line, read on 2026-12-11
in every account with a profile, sums to 0.2903 USD a day on 2026-12-05 and 2026-12-09, nine keys at 1.00
a month in a 31-day month; Identity's, its one key scheduled at 15:46 UTC on 2026-12-04, bills 16 key-hours that
day and 0.00 from 2026-12-05. The `Estimated` days 2026-12-06 to 08 read 0.2782 to 0.2836, every key billed 23
hours but Production's on 2026-12-07, and `us-west-2-KMS-Requests` reads 7,244 requests and 0.00 from 2026-12-01
to 10 ([log](log/log-stage-12-observability-finops.md), 2026-12-11). With rotation
off, the count cell above is the monthly fee for as long as the keys exist, and only a rotation by hand
adds a version (`docs/plan/runbooks/kms-rotation.md` §R). Rotation off costs an inline `CKV_AWS_7` skip on
each `aws_kms_key` block, and, while the FSBP standard is on (paused since 2026-10-09, `EXC-14`), a failed
`KMS.4` per key whose suppression is a policy edit that turns `awsds-fsbp-only` custom (Stage 5a step
13.3). Fewer keys was decision due 6's lever, eight of them by 2026-12-04; D12's ceiling revised is the other.
| ECR images (~10 GB) | 0.10 USD/GB-mo | 0.10 USD/GB-mo | 1.00 | 1.00 |
| AWS Config, every governed account (**Management is the one not recorded — confirmed 2026-08-14**, verification (xiii)) | 0.003 USD/item | 0.003 USD/item | 2.50-5.00 | 2.50-5.00 → billed ~0.5 (2026-08) → **billed 10.88 (2026-09)**, nearly all of it `[E]` cycles, priced per cycle in §3 |
| Route 53 **private** hosted zones (**5 at N=1 since 6c** — the `awsds.internal` apex, its `sandbox.`/`staging.`/`prod.` children and `awsds-pages.internal`; `sandbox.internal` destroyed 2026-09-08 at 6c step 6.5, `prod.internal`/`pages.internal` 2026-09-07. Before 6c: 3) | 0.50 USD/zone-mo (global) | 0.50 USD/zone-mo | **2.50** | idem |
| Route 53 **public** hosted zone (D15 phase 2 — **Stage 13 only**) | 0.50 USD/zone-mo (global) | 0.50 USD/zone-mo | 0 → 0.50 | 0 → 0.50 |
| Public domain registration (D15 phase 2 — **Stage 13 only**) | registrar, region-independent | idem | 0 → ~1.00 | 0 → ~1.00 |
| ACM **imported** certificates (D15 phase 1 — the internal CA's leaves) | free | free | 0 | 0 |
| CodeArtifact | **not available — see §9** | 0.05 USD/GB-mo + 0.05/10k req | **n/a** | ~0.10 |
| Security Hub + IAM Access Analyzer (Security Hub **after its own 30-day free window**, closed 2026-09-20) | 0.001 USD/check (first 100k) | 0.001 USD/check | 1.00-2.00 | 1.00-2.00 → **billed ~13.5** (`USW2-PaidComplianceCheck`, ~0.45/day for the organization, Cost Explorer 2026-09-20..10-09) → **0 since 2026-10-09**, the FSBP pause (`EXC-14`, [runbook](plan/runbooks/security-hub.md) §P) |
| GuardDuty (after the 30-day free window) | 1.75 USD/GB, 0.000007 USD/event | 1.00 USD/GB, 0.000004 USD/event | 0 → 5.00-9.00 | 0 → 3.00-5.00 |
| WireGuard EBS (8 GB) + CloudWatch logs | 0.152 USD/GB-mo; logs 0.90 USD/GB | 0.08; logs 0.50 USD/GB | ~1.80 | ~1.00 |
| ~~EFS (shared filesystem + project storage, IA)~~ | **removed — the NFS requirement was withdrawn 2026-08-17 (D24 with it)** | | **0** | **0** |
| SageMaker unified domain — DataZone V2 metadata (D26) | 10.00/100k req + 0.40/GiB-mo (global) | idem | ~0.50 | ~0.50 |
| ~~Staging, Development, Data Governance at rest~~ | **removed — double count** | | **0** | **0** |
| **Floor** | | | **~USD 27-40** (central ~33) | **~USD 25-34** (central ~30) |

The São Paulo floor is roughly **1.25-1.4x** the Oregon one — less than the 1.72x of the metered services,
because so much of the floor is region-flat: KMS, Config, Route 53, Security Hub, the domain and the
Elastic IP are identical in both regions.

The low end of each range is the first thirty days, while GuardDuty is inside its free window; the high end
is an ordinary month with GuardDuty billing, Config at the top of its range and Security Hub at the top of
its.

A correction from a real bill, 2026-08-14 (Stage 1d step 10): the Config row projected USD 2.50-5.00/month
and the organization is billing **~USD 0.5**. The rate was right and the shape was wrong — the projection
treated configuration items as a rate per account per month, and they are an event per change. Nine
accounts recording once, at enrollment, cost USD 2.20 in a single day and then almost nothing. The row is
sensitive to churn, so it moves with the build-out and not with the account count; the range stays beside
the measurement, and Stage 12 step 6 re-reads it after Stages 2-3 rather than accepting ~0.5 as steady
state. `recordingFrequency: DAILY` is not the cheaper mode at this change rate (priced in §4): USD 0.012
per item-day against USD 0.003 per change puts the break-even at four changes per resource per day.

The second Config reading from the bill, 2026-10-14: **USD 10.88 in September** across the accounts with
a CLI profile (Cost Explorer read from each, `USW2-ConfigurationItemRecorded` the only usage type): Sandbox
7.27, Production 3.13, Staging 0.33, Data Governance 0.11, Identity 0.02, Policy Canary 0.02. Log Archive
and Audit hold no profile and are unread. Every recorder is `aws-controltower-BaselineConfigRecorder`,
`CONTINUOUS`, all supported types, no exclusion. The churn the first reading anticipated is the `[E]` layer:
Sandbox recorded 1,816 items from 2026-09-14 to 10-13 (CloudWatch `AWS/Config`
`ConfigurationItemsRecorded` by `ResourceType`), **1,487 of them inside the eight `sandbox/egress` cycles**
that CloudTrail's `CreateVpcEndpoint`/`DeleteVpcEndpoints` bound, and a day without a session records 0-4.
Five types are 71% of the window: `AWS::EC2::NetworkInterface` 510, `AWS::EC2::VPCEndpoint` 331,
`AWS::EC2::SecurityGroup` 176, `AWS::EC2::Subnet` 157, `AWS::EC2::VPC` 123, with
`AWS::Config::ResourceCompliance` 279 beside them. A VPC that never changes records 123 items because each
ENI created or deleted changes the relationship list of its VPC, subnet and security group. Production's
742 items in the same window follow the same shape (`ResourceCompliance` 172, ENI 148, endpoint 138,
instance 76). The per-cycle figure is §3's. Staging's cycle, read 2026-10-24 (CloudWatch `AWS/Config`
`ConfigurationItemsRecorded`, Staging): 107 items in the 20:00 UTC hour for one `staging-up` and two
`staging-deploy` attempts, about 0.32 USD, and a full `egress/` up/down cycle about 200 items, about 0.60
USD, paid by every pipeline run that raised it; Stage 8 decision 27 moved the cycle to the user's `make up`
/ `make down`, once per sitting.

Two corrections on 2026-08-08. The "Staging, Development, Data Governance at rest" row double-counted a
Config recorder and a KMS key for those accounts — the Config row already covers every governed account —
so ~USD 3 came out. The KMS row predated D20-D22: there is one customer-managed key per Terraform-managed
account plus the D31 data keys, so ~USD 3 went back in.

A third correction the same date restated the `us-west-2` floor from ~USD 24-30 to ~USD 25-34: the earlier
figure was carried over rather than summed, and adding this table's `us-west-2` column row by row gives
25.25 at the low end and 33.75 at the high end. The `sa-east-1` column was already consistent with its own
rows. These are list rates, not an invoice; the number to trust is the one Stage 12 step 4 measures against
the real bill.

---

## 3. Per hour of lab time (`docs/plan/cost-model.md`), re-priced

| Item | `sa-east-1` USD/h | `us-west-2` USD/h | Ratio |
|---|---|---|---|
| NAT Gateway (1) | 0.093 + 0.093/GB | 0.045 + 0.045/GB | 2.07 |
| Interface VPC endpoint (each, per AZ) | 0.021 + 0.01/GB | 0.010 + 0.01/GB | 2.10 |
| — *(until 6c)* Sandbox, **11** endpoints, single AZ (D9), design A (12 until 2026-08-17 when `elasticfilesystem` left with the NFS requirement; 11 until 2026-08-21 when `datazone` joined at Stage 6 step 4.2; **11 again since 2026-08-25, when it left — issue #39**) | 0.231 | 0.110 | 2.10 |
| — *(the 2026-08 projection)* Sandbox, 14 endpoints, design B — **11 + the two CodeArtifact + `datazone` back**, the one entry design B must re-add: with no NAT the app has no other path to DataZone (the 2026-08-25 removal is design A's, issue #39). B's own premise requires it; `VpcOnly` does not (Lesson 41), and the portal names it shadows belong to the client plane | 0.294 | 0.140 | (design B needs CodeArtifact — see §9) |
| — Sandbox **11** endpoints **as built** since `vpc-egress-v0.20.0` (2026-12-03, counted from the slice's plan: the core 6, `sagemaker.api`, `datazone`, the SSM trio). 18 and 0.180 from 6c step 5.2 until then, with `ecr.api`, `ecr.dkr`, `sagemaker.studio`, `sagemaker.runtime`, `s3tables`, `ec2` and `secretsmanager`; `sagemaker.runtime` and `s3tables` are optional groups from that version | 0.231 | **0.110** | 2.10 |
| — Staging **8** / `VPC-SharedServices` **10** / `VPC-Workloads` **8** since 2026-12-03, when `secretsmanager` left Staging and `VPC-Workloads` and `athena` and `lakeformation` left `VPC-SharedServices`, each idle in the sessions read on 2026-12-01; `athena` had joined Staging and `VPC-Workloads` on 2026-11-18 (Stage 20 decision 15 (a)), 9 each until then. Before that (6c step 5.5 counts; `VPC-SharedServices` 13 until Stage 7 step 1.7 added `secretsmanager` and decision 9 dropped the SageMaker pair; `VPC-Workloads` 0 until Stage 9 step 3.3a named the jobs' `sts`, `logs`, `kms`, `glue`, `sagemaker.api`, `secretsmanager`, and `lakeformation` joined both for decision 12 (a); Staging 11 until Stage 9 step 4.3a gave it the same set, written 2026-10-22 and applied by its next `make up`; `datazone` joined both on 2026-11-11 for the deployment projects, Stage 19 step 4.4, 7 and 0.070 until each slice's next `make up`) | 0.168 / 0.210 / 0.168 | **0.080 / 0.100 / 0.080** | 2.10 |
| AWS Config per Sandbox `[E]` cycle — **not hourly**: one `make up` + `make down` of `sandbox/egress` records 120-290 items, whatever the time between, 63-90% of them the endpoints, their ENIs, and the subnets, VPC and security groups those ENIs relate to (eight cycles measured 2026-09-14..10-12, §2) | 0.36-0.87 per cycle | **0.36-0.87 per cycle** | **1.00** |
| AWS Config per Staging `[E]` cycle — **not hourly**: one `make up` + `make down` of `staging/egress` about 200 items; 107 recorded in the 20:00 UTC hour of 2026-10-24 for one `staging-up` and two `staging-deploy` attempts (CloudWatch `AWS/Config` `ConfigurationItemsRecorded`, Staging). The user's cycle since Stage 8 decision 27, once per sitting, never per pipeline run | about 0.60 per cycle | **about 0.60 per cycle** | **1.00** |
| AWS Config per GitLab cycle — **not hourly**: one `make gitlab-up` + `make gitlab-down` with the runners and a hub start/stop recorded 70 items on 2026-10-14, 35 up and 35 down (CloudWatch `AWS/Config` `ConfigurationItemsRecorded`, Production). The endpoints' ENIs were absent from both halves at 21:17 UTC; in the previous cycle 17 of them landed 2-3 h after the destroy. The 2026-10-13 billing day carried 125 items (0.375) for a session whose applies removed two endpoints, replaced a runner and added one. Without the runners about 40 items, read from the per-type split (the GitLab session below) | 0.21-0.38 per cycle | **0.21-0.38 per cycle** | **1.00** |
| GitLab EC2 `t4g.large` | 0.1072 | 0.0672 | 1.60 |
| — `t3.large`, the x86 equivalent | 0.1344 | 0.0832 | 1.62 |
| The image build host `m8i.xlarge` (Stage 7's build runner `production/runners/`, `[E]`; the buildbox before it) — **measured 2026-09-11**, the family the 02:50-03:15 UTC build moved it to: the build saturated four burstable vCPUs while the proxy sat at 2.70% | 0.3374 | **0.2117** | 1.59 |
| — `t3.xlarge`, the burstable it replaced | 0.2688 | 0.1664 | 1.62 |
| Internal ALB | 0.034 + 0.011/LCU-h | 0.0225 + 0.008/LCU-h | 1.51 |
| SageMaker Studio JupyterLab / CodeEditor `ml.t3.medium` | 0.081 | 0.050 | 1.62 |
| SageMaker Studio JupyterLab / CodeEditor `ml.t3.large` — **measured 2026-09-07**, the remote-IDE floor (≥ 8 GB; `ml.t3.medium` is named unsupported for it) | 0.161 (JupyterLab; the offer has no Code Editor row for it there) | **0.100** | 1.61 |
| SageMaker Studio JupyterLab / CodeEditor `ml.m5.large` — measured 2026-09-07, the 8 GB general-purpose alternative | 0.184 | **0.115** | 1.60 |
| SageMaker Studio JupyterLab / CodeEditor `ml.t3.xlarge` — **measured 2026-09-11**, the size the first remote-IDE space was created at (6d step 7.3); twice the 8 GB floor above it | 0.323 | **0.200** | 1.62 |
| SageMaker Studio RStudio server app (`RStudio:RServer-ml.t3.medium`, Posit Workbench's server, one per domain) — **measured 2026-10-30** through the Query API, offer published 2026-10-29 | 0.000 | **0.000** | — |
| SageMaker Studio RStudio session `ml.t3.medium` (`RStudio:RSession-ml.t3.medium` and `RStudio:RSessionGateway-ml.t3.medium`, one rate; `ml.t3.large` **0.100**) — measured 2026-10-30; the Posit Workbench licence a session needs has no AWS rate (§11) | 0.081 | **0.050** | 1.62 |
| SageMaker processing job `ml.t3.medium` (2 vCPU, 4 GiB; `USW2-Processing:ml.t3.medium`) — `us-west-2` **measured 2026-10-10**, offer published 2026-10-09 | 0.066 | **0.050** | 1.32 |
| SageMaker processing job `ml.m5.large` (2 vCPU, 8 GiB) — `us-west-2` measured 2026-10-10 | — | **0.115** | |
| SageMaker Pipelines — no usage type of its own: none of the 42,868 `usagetype` values of `AmazonSageMaker` in the Price List names a pipeline (read 2026-11-22). A pipeline's steps bill as the processing and training jobs they create, the rows above | — | — | — |
| WireGuard EC2 `t3.nano` (`t4g.nano` at 0.0067 / 0.0042 until 2026-08-20) | 0.0084 | 0.0052 | 1.62 |
| Public IPv4 address (in use or idle) | 0.005 | 0.005 | **1.00** |
| VPC peering data (each way) | 0.01/GB | 0.01/GB | **1.00** |
| Internet data transfer out, first 10 TB (see §7 note) | 0.150/GB | 0.090/GB | 1.67 |
| Inter-region transfer to the other region | 0.16/GB out of São Paulo | 0.02/GB into São Paulo | asymmetric |

**Typical Sandbox hour, as built** (`us-west-2`): 11 endpoints 0.110 (`vpc-egress-v0.20.0`, 2026-12-03) +
one `ml.t3.medium` app 0.050 + the hub's two hosts 0.0260, the VPN's `t3.nano` and the proxy's `t3.small`,
≈ **0.19/h**; ≈ 0.26/h with 6c's 18 endpoints (0.0624 and ≈ 0.29/h while the VPN ran `t3.medium`, #353 to
#356), with no per-GB NAT
charge — an EC2 proxy bills nothing per gigabyte. A session adds the Config row above once, so a
four-hour session pays about 0.74 in hours and 0.36-0.87 in Config, and two short
sessions pay Config twice. The comparison 6c closed, kept as the record — typical Sandbox
hour (its endpoints + one Studio app + WireGuard, plus the NAT under design A): design A `sa-east-1`
**≈ 0.44/h**, `us-west-2` **≈ 0.22/h**; design B **≈ 0.40** and **≈ 0.20**. Both were up one endpoint
(`datazone`, Stage 6 step 4.2) from 2026-08-21; design A came back down on 2026-08-25 when it was removed,
by exactly one endpoint at the rate above. Design B keeps it: with no NAT there is no other path to
DataZone, so B's figures do not move.

**Full-stack hour** (a design-A Sandbox + GitLab + its ALB + Production's NAT and its endpoints):
`sa-east-1` **≈ 0.91/h**, `us-west-2` **≈ 0.47/h**.

Both figures rose on 2026-08-08, from 0.37/0.19 and 0.79/0.41, for two reasons recorded in
`docs/plan/cost-model.md`: the endpoint list was missing `athena`, `glue` and `lakeformation`, without which
D13's access path has no route at all under design B; and Production's endpoints were never counted in a
full-stack hour, only its NAT.

`docs/plan/cost-model.md` quotes NAT at USD 0.050/h in `us-west-2`; the measured gateway rate is **0.045**,
plus 0.005 for its public IPv4.

### The GitLab session, by category

A GitLab session runs from `make gitlab-up` to `make gitlab-down` ([runbook](plan/runbooks/gitlab.md) §U):
`production/egress/`'s endpoints applied, the `[D]` host started, `production/runners/`' hosts applied, the build
runner among them only with `BUILD=1` (Stage 7 decision 5). Read
2026-10-14 from the slices, from `describe-*` in Production and from Production's Cost Explorer for
2026-10-11..10-14, whose effective rates (cost ÷ quantity) equal this section's table: `t4g.large` 0.0672,
`m8i.xlarge` 0.2117, `t3a.small` 0.0188, endpoint-hour 0.010, gp3 0.08/GB-mo, snapshot 0.05/GB-mo, secret
0.40/mo, public IPv4 0.005/h, configuration item 0.003. A monthly charge is shown per hour at 730 h, and each
cell is rounded from the exact rate, so a subtotal can differ from the sum of its rounded cells by 0.0001.
As built there is no ALB and no NAT, so the full-stack hour above does not describe it. GitLab's data volume
is 20 GiB since 2026-11-10 (Stage 12 step 5.3); its 50 GiB before cost every column 0.0033 more. Its
endpoints are 10 since 2026-12-03, when `athena` and `lakeformation` left; the 12 before cost every column but
*Stopped* 0.0200 more. The key `alias/awsds-prod-gitlab` left on 2026-12-04 (Stage 12 step 11.2.3); its 1.00
USD a month cost every column 0.0014 more.

| Category | Item | Layer | `us-west-2` USD/h |
|---|---|---|---|
| VPC endpoints | 10 interface endpoints in one AZ: the slice's core, `sts`, `logs`, `kms`, `ecr.api`, `ecr.dkr` and `glue`, and `ssm`, `ssmmessages`, `ec2messages`, `secretsmanager` | `[E]` | 0.1000 |
| | the S3 and DynamoDB gateway endpoints | `[P]` | 0 |
| Compute | GitLab, `t4g.large` | `[D]` | 0.0672 |
| | the build runner, `m8i.xlarge` | `[E]` | 0.2117 |
| | the deploy and test runners, `t3a.small` each | `[E]` | 0.0376 |
| Storage | GitLab's volumes, 12 + 20 GiB gp3, billed stopped or running | `[D]` | 0.0035 |
| | the runners' root volumes, 64 + 30 + 30 GiB gp3 | `[E]` | 0.0136 |
| | the DLM snapshots (~1 GB, from 0.025 GB-mo billed on 2026-10-13) and GitLab's two buckets (1.4 MB) | `[D]`, `[P]` | 0.0001 |
| Other services | Secrets Manager: `gitlab-secrets`, the three runner tokens, the two TLS leaf keys | `[P]` | 0.0033 |
| | the private zone `awsds-pages.internal` | `[P]` | 0.0007 |
| | the CloudWatch alarm (inside the free ten), DLM, Session Manager, same-AZ peering (`DataTransfer-AZ-*` 9.20 GB each way on 2026-10-12, billed 0) | | 0 |

| Category | `BUILD=1` | Default | `RUNNERS=0` | Stopped |
|---|---|---|---|---|
| VPC endpoints | 0.1000 | 0.1000 | 0.1000 | 0 |
| Compute | 0.3165 | 0.1048 | 0.0672 | 0 |
| Storage | 0.0172 | 0.0102 | 0.0036 | 0.0036 |
| Other services | 0.0040 | 0.0040 | 0.0040 | 0.0040 |
| **Total** | **0.4376** | **0.2189** | **0.1747** | **0.0075** (5.51/month) |

Billed beside the hour:

- **Endpoint processing**, 0.01 USD/GB: 2.86 GB on 2026-10-12, the day of the first image build (0.029),
  and 0.21 GB on 2026-10-13.
- **AWS Config**, per cycle rather than per hour: the GitLab row of the table above, 0.21-0.38.
- **The hub**, when no other session holds it: 0.0310/h, the VPN's `t3.nano` 0.0052 (D4's size, the
  tracked file's again since #356, Stage 12 decision due 4; 0.0674/h while it ran `t3.medium` at 0.0416,
  #353), the `t3.small` 0.0208 and the proxy's public IPv4 0.005. The proxy sets
  `associate_public_ip_address`, billed while the host runs: `PublicIPv4:InUseAddress` read twice the
  hosts' running hours on 2026-10-12. The VPN's Elastic IP bills 0.005/h stopped or running, a floor line.
- **CPU credits**: neither slice sets `credit_specification`, so `t4g.large` and the `t3a.small` pair
  launch `unlimited`. A load above baseline bills 0.04 USD/vCPU-h on `t4g` and 0.05 on `t3a` (Price List
  Query API, `USW2-CPUCredits:*`, offer 2026-10-12); no `CPUCredits` usage type was billed 2026-10-11..10-14.

ECR storage is not in the table: it is `production/registry/`'s and exists with or without GitLab (0.96 GB-mo
billed on 2026-10-11, ~30 GB at 0.10, ~3.00/month).

Readings of the table:

- The build runner and its 64 GiB root are 50% of a `BUILD=1` session; the default leaves both out at
  0.2189, and `RUNNERS=0` takes the hour to 0.1747.
- Without the runners the endpoints are 57% of the hour. `athena` and `lakeformation` (0.020/h) left on
  2026-12-03, when the slice overrode the module's core: neither carried a connection in the 27 sessions
  from 2026-09-07 to 2026-11-24 (`AWS/PrivateLinkEndpoints`, read 2026-12-01). `glue` stays, carrying
  connections in three of the five sessions from 2026-10-30 to 2026-11-30.
- Always on, the session would bill 319.45/month with `BUILD=1`, 159.80 by default and 127.53 without
  runners, all above D12's 50.

### A Sandbox unit

What one more business unit's Sandbox adds (D35), the quantities counted in the hand-built unit on
2026-10-18 with the environment down: its customer-managed keys from `kms list-aliases` and
`describe-key` (the account's other four keys are AWS-managed), its private zones from `route53
list-hosted-zones`, and the endpoint set from this section's as-built row. Every rate is this file's.

| Item | Layer | Per unit | `sa-east-1` | `us-west-2` | Rate read in |
|---|---|---|---|---|---|
| KMS keys `alias/awsds-<env>-data`, `-project` | `[P]` | 2 keys, 1 version each, automatic rotation off (Stage 12 decision due 5); the state under `aws/s3` since Stage 12 step 11.3, no monthly fee | 2.00/month | **2.00/month** | §2, 1.00 per key version-month; Sandbox's KMS line billed 2.99 in September, the state key among its three (`cost-model.md`) |
| — the same keys with automatic rotation on, after their first and second yearly rotation | `[P]` | 2, then 3 versions each | 4.00, then 6.00 | **4.00, then 6.00** | §2's rotation rule, capped at 3 versions |
| The child zone `<env>.awsds.internal` | `[P]` | 1 private zone | 0.50/month | **0.50/month** | §2, §6 |
| **At rest** | | | **2.50/month** | **2.50/month** | |
| Interface endpoints, the Sandbox set, one AZ (D9) | `[E]` | 11 | 0.231/h | **0.110/h** | the as-built row above; 0.010-0.070/h more per optional group named |
| AWS Config, per `make up` + `make down` of the unit's `egress/` | `[E]` | its own recorder | 0.36-0.87 per cycle | **0.36-0.87 per cycle** | the Config row above |

What the row leaves out, and why:

- **The account** bills nothing (§10); what it costs is one slot of the account quota.
- **The hub** serves every unit, so a unit adds nothing to its 0.0310/h (the GitLab session's hub line
  above); the peering
  and zone rows a vend adds there are free.
- **What the unit's people run**: a space at 0.050/h on `ml.t3.medium` (above) and its volume at 0.112
  per GB-month with every app stopped (§8). Unit 1 also carries Stage 5b's warehouse, which a second
  unit's slices would not: 0.40/month for its admin secret (§6) and 1.44 per query-hour at 4 RPU (§5).
- **Stage 12's `observability/`**, if a unit gets its own: 0.10 per alarm-month and 3.00 per
  dashboard-month past a free tier counted once per bill (§6, inferred there).
- **Config at rest**: Sandbox records 0-4 items a day without a session (§2), at most 0.36/month.
- **Not measured per unit**: its buckets' storage, its flow log's ingestion, peering data across AZs
  (0.01/GB each way, §7; free inside `usw2-az1`, where the endpoint sets sit), and the vend's own
  Config items (the landing zone's enrollment of every account billed 2.20 in one day, §2, and the
  `[P]` applies after a vend are §11's).
- **The endpoints are the term that multiplies**: N units working at once bill N × 0.110/h. A set
  shared through RAM would bill one 0.110/h; what else it needs is not priced here.

---

## 4. What the USD 50 ceiling rules out (D12)

| Option | `sa-east-1` USD/month | `us-west-2` USD/month | Where it appears |
|---|---|---|---|
| Always-on GitLab (`t4g.large` + 20 GB gp3 + ALB) | 78.26 + 3.04 + 24.82 = **106.12** | 49.06 + 1.60 + 16.43 = **67.09** | D8, `docs/plan/cost-model.md` |
| AWS Client VPN (1 endpoint association, 730 h) | 0.15/h → **109.50** | 0.10/h → **73.00** | D4 alternative |
| — plus each connected client | 0.05/h | 0.05/h | |
| AWS Network Firewall (1 endpoint) | 0.395/h → **288.35** + 0.065/GB | 0.395/h → **288.35** + 0.065/GB | D5 option (c) |
| AWS Private CA, general-purpose mode | **400.00** | **400.00** | D15 |
| AWS Private CA, short-lived certificate mode | **50.00** | **50.00** | D15 |
| MWAA `mw1.small`, always on | **615.02** | **357.70** | D7 (A) |
| MWAA `mw1.micro`, always on | **364.00** | **211.70** | D7 (A) |

Two of the plan's estimates are confirmed exactly (Client VPN ~73, Network Firewall ~290, both
`us-west-2`), and two of these prices are **region-flat**: Network Firewall and Private CA cost the same in
São Paulo as in Oregon.

---

## 5. Data platform

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| **S3** Standard, first 50 TB (USD/GB-mo) | 0.0405 | 0.023 | 1.76 |
| S3 Standard, next 450 TB | 0.039 | 0.022 | 1.77 |
| S3 Intelligent-Tiering, Archive Instant Access | 0.0083 | — | |
| S3 PUT/COPY/POST/LIST (USD per 1 000) | 0.007 | 0.005 | 1.40 |
| S3 GET and all others (USD per 10 000) | 0.0056 | 0.004 | 1.40 |
| S3 Access Grants requests (USD per 1 000) — `GetDataAccess`, `ListCallerAccessGrants` and every other non-delete AG call; deletes are 0.00. The public pages say nothing (pricing page, user guide, FAQ — all read 2026-08-23); the Price List offer file is where the meter is written | 0.03 | 0.03 | **1.00** |
| **S3 Tables** storage, first 50 TB (USD/GB-mo; `AmazonS3` offer of 2026-10-15, read 2026-10-18) — where Redshift's system table integration writes (`docs/plan/upstream-releases.md`) | 0.0466 | 0.0265 | 1.76 |
| S3 Tables monitoring (USD per 1 000 objects-mo) | 0.025 | 0.025 | **1.00** |
| S3 Tables compaction (USD per 1 000 objects · per GB processed) | 0.0028 · 0.005 | 0.002 · 0.005 | 1.40 · 1.00 |
| S3 Tables requests (USD per 1 000: PUT, COPY, POST, LIST · GET and others) | 0.007 · 0.00056 | 0.005 · 0.0004 | 1.40 |
| **Glue** ETL, before Glue 6.0 (USD/DPU-h) | 0.69 | 0.44 | 1.57 |
| Glue interactive sessions, before Glue 6.0 (USD/DPU-h; usage type `GlueInteractiveSession-DPU-Hour`, `AWSGlue` offer of 2026-11-08, read 2026-11-15). The session Stage 19's Spark read opened through `project.spark.fineGrained` is 5.0, up to 10 DPU, and averaged 2.8 under auto scaling; the bill charged its `DPUSeconds`, 0.9025 DPU-h and 0.3971 USD for 2026-11-14 (`SUP-368`), and 1.5136 DPU-h and 0.6660 USD for Stage 21's five sessions of 2026-12-04, the three that failed at start billing 60 DPU-seconds each | 0.69 | 0.44 | 1.57 |
| Glue Flex ETL, before Glue 6.0 (USD/DPU-h) | 0.45 | 0.29 | 1.55 |
| Glue ETL and interactive sessions, **Glue 6.0 and later** (USD/DPU-h; usage types `ETL-DPU-Hour-Gen2` and `GlueInteractiveSession-DPU-Hour-Gen2`, `AWSGlue` offer of 2026-10-12, read 2026-10-18). `app-etl`'s job is 6.0 | 0.483 | **0.308** | 1.57 |
| Glue ETL on Graviton workers, Glue 6.0 and later (USD/DPU-h; usage type `ETL-DPU-Hour-Graviton-Gen2`, `AWSGlue` offer of 2026-12-01, which holds no usage type for the Glue Data Catalog's lineage). A Glue 6.1 job runs on Graviton only when created without a `WorkerType`, and `app-etl`'s names `G.1X` ([Stage 20](plan/stages/stage-20-dbt-lineage.md) decision 18) | 0.435 | 0.277 | 1.57 |
| Glue Flex ETL, Glue 6.0 and later (USD/DPU-h) | 0.315 | 0.203 | 1.55 |
| Glue crawler (USD/DPU-h) | 0.69 | 0.44 | 1.57 |
| Glue Iceberg compaction / optimization (USD/DPU-h) | 0.44 | 0.44 | **1.00** |
| Glue catalog statistics (USD/DPU-h) | 0.44 | 0.44 | **1.00** |
| Glue Data Quality runs (USD/DPU-h), the evaluation configurations behind SageMaker Unified Studio's *Data profile* among them (`docs/plan/upstream-releases.md`). A configuration bills nothing; a run takes at least 2 DPU for at least 1 minute. The pricing page's examples use 0.44 with no Region named, and the `AWSGlue` offer for `us-west-2` published 2026-11-20 carries no data quality product (read 2026-11-21) | — | — | |
| Glue Data Catalog storage (USD per 100k objects-mo) | 1.00 | 1.00 | **1.00** |
| Glue Data Catalog requests (USD per 1M) | 1.00 | 1.00 | **1.00** |
| **Athena** SQL (USD per TB scanned) | 9.00 | 5.00 | 1.80 |
| Athena Spark (USD/DPU-h) | 0.35 | 0.35 | **1.00** |
| **EMR Serverless** x86 (USD/vCPU-h · USD/GB-h) | 0.09048 · 0.00988 | 0.052624 · 0.0057785 | 1.72 |
| EMR Serverless ARM (USD/vCPU-h · USD/GB-h) | 0.07241 · 0.007956 | 0.042094 · 0.004628 | 1.72 |
| EMR Serverless storage beyond 20 GB (USD/GB-h) | 0.000211 | 0.000111 | 1.90 |
| **Redshift Serverless** compute (USD per RPU-hour) | 0.5976 | **0.36** | 1.66 |
| — at `base_capacity = 4`, the documented floor (USD per hour **a query runs**) | 2.3904 | **1.44** | 1.66 |
| — a workgroup serving no query | 0.00 | **0.00** | — |
| — the workgroup's own VPC endpoint, requester-managed, two AZs: no `USW2-VpcEndpoint-Hours` in Sandbox's Cost Explorer, 2026-09-20 to 11-21 ([`SUP-455`](AWS_SUPPLEMENT.md)) | — | **0.00** | — |
| — data lake queries from Serverless (`awsdatacatalog`, Iceberg, Spectrum-shaped): *"not billed for separately and are included in the amount billed for Amazon Redshift Serverless in RPU-hr amounts"* (the pricing page, read 2026-10-28 for [Stage 19](plan/stages/stage-19-smus-native-data-product.md)) | included | **included** | — |
| Redshift Managed Storage, serverless (USD/GB-mo) | 0.043 | 0.024 | 1.79 |
| — a schema filled to its 1 TB quota (USD/month) | 41.47 | **24.58** | 1.79 |
| Redshift serverless paid snapshots (USD/GB-mo) | 0.0405 | 0.023 | 1.76 |
| **Lake Formation** filtering (USD per TB scanned) | 2.75 | 2.25 | 1.22 |
| Lake Formation storage optimizer (USD per TB) | 2.75 | 2.25 | 1.22 |
| Lake Formation metadata objects (USD per 100k-mo) | 1.00 | 1.00 | **1.00** |
| Lake Formation API requests (USD per 1M) | 1.00 | 1.00 | **1.00** |
| **EFS** Standard (USD/GB-mo) | 0.57 | 0.30 | 1.90 |
| EFS Standard-IA (USD/GB-mo) | 0.044 | 0.025 | 1.76 |
| EFS Archive (USD/GB-mo) | 0.0166 | 0.008 | 2.08 |
| EFS IA reads/writes (USD/GB) | 0.019 | 0.010 (read) | 1.90 |
| **ECR** storage (USD/GB-mo) | 0.10 | 0.10 | **1.00** |
| **KMS** customer-managed key, per key **version** (USD/key-version-mo) | 1.00 | 1.00 | **1.00** |
| KMS requests (USD per 10 000) | 0.03 | 0.03 | **1.00** |

Athena at 9.00 USD/TB in São Paulo makes the two cost levers in `docs/plan/cost-model.md` — **S3 Bucket Keys** and
partition/format discipline on the Iceberg tables — worth roughly twice as much there as in Oregon.

### Redshift Serverless — read 2026-09-19 for [D40](plan/decisions/D40-redshift-warehouse.md), **re-read and first measured 2026-09-20**

**The price is unchanged, and the warehouse has not billed yet: its free trial runs to 2026-12-19.** Re-read on 2026-09-20 at
[Stage 5b](plan/stages/stage-05b-redshift-serverless.md) 0.2: same offer file, published
`2026-09-11T12:45:05Z`, SKU `KQ3J5VYQJZ5QMG9Z`, usage type `USW2-Redshift:ServerlessUsage`,
**`0.3600000000 USD per RPU-Hr`**. And the measured spend for that stage's execution:
**94,767 RPU-seconds = 26.3242 RPU-hours = 9.4767 USD** — **19% of the D12 monthly ceiling, in one sitting**,
measured from `ComputeSeconds`. **The free trial absorbed it.** The Redshift Serverless console read
*"Free trial credits remaining $287.90 out of $300.00"* and *"Free trial expiration December 19, 2026"* on
2026-10-17 (the user), and Cost Explorer carries no Amazon Redshift line for the Sandbox account through
that day, which is how AWS says trial usage looks; the Management credits page that showed no credit on
2026-09-20 does not carry this trial. 12.10 USD consumed against `ComputeSeconds`' 11.91 USD since
2026-09-19, the rest storage (inferred). Every Redshift figure until 2026-12-19 is absorbed rather than
billed ([Stage 5b](plan/stages/stage-05b-redshift-serverless.md) verification xiii). Read again by the user on 2026-10-25: Sandbox *"$287.51 out of $300.00"*, the same expiration; Production *"$299.71 out of $300.00"* and *"Free trial expiration January 21, 2027"*, 90 days after the namespace's creation on 2026-10-23, so the window opens with the namespace and not with the first workgroup (Stage 9's log). On 2026-10-26, before and after the warehouse sitting of §N.2: Production 299.71 then 299.69, 0.02 USD for two Data API statements and a `--sql` session whose `ComputeSeconds` read 79 RPU-seconds (0.0079 at the rate), the 60-second minimum per query being what the balance bills; Sandbox 287.51 unchanged, its 18 RPU-seconds not yet visible. The same evening, before and after Stage 9 xxiv's sitting: Production 299.66 then 299.54, 0.12 USD where `ComputeSeconds` read 78 RPU-seconds (0.0078). The 299.69 of 01:50 had become 299.66 with no workgroup in between, so a reading within the hour after a sitting can miss part of its bill. On 2026-10-30, with no workgroup since, Production read 299.50: xxiv's sitting cost 0.16 USD in all, 0.04 of it landing after the reading 38 minutes past its end. On 2026-11-21 Production read *"$299,18 com diferença de $300,00"*: release F's sitting of 2026-11-16, the only workgroup since 2026-10-30, cost 0.32 USD where `ComputeSeconds` read 139 RPU-seconds (0.0139) and `ChargedSeconds` 3,120 (0.312, `SUP-143`).

**Almost all of it was one forgotten query, and the number was recorded wrong twice before it settled.** A
`count(*)` over a triple cross join ran **6 h 33 min** at base capacity after its client stopped polling — the
Data API does not cancel a statement when the client goes away — and `ComputeSeconds` reported a flat **7,230
RPU-seconds per 30-minute interval**, which is 4.017 RPU sustained, for thirteen intervals. The stage first
recorded **0.0405**, then **0.4743**; both were readings of a meter that was still running. Two rules follow,
and they are about meters rather than about Redshift:

- **`ComputeSeconds` was read per half-hour interval**, the period `./aws/warehouse.py` asks for, so a figure
  taken right after an expensive query under-reads — here by a factor of ten on the first attempt. The
  namespace keeps one-minute sums (read 2026-12-03, below).
- **A meter that is still accruing has not answered**, and *"I stopped watching"* is not *"it stopped"*. The
  instrument to run is `./aws/warehouse.py`, whose burn line would have shown 7,230 per interval at any point
  in those six hours.

**A pass sharing the warehouse is priced by the minute.** `AWS/Redshift-Serverless` keeps one-minute sums for
15 days, a minute's compute landing about one minute after its statement and its charge about two, and the
trail's `ExecuteStatement` calls say whose each minute is. [Stage 19](plan/stages/stage-19-smus-native-data-product.md)'s
pass 5 on 2026-11-22 and 23, read so on 2026-12-03: **2,880 `ChargedSeconds`, 0.288 USD, for 246
`ComputeSeconds`**, of the warehouse's 17,396 and 2,400 over `promotion.md` §N.10's two days, 960 of them minutes
it shared with Stage 21; absorbed by the trial ([log](log/log-stage-19-smus-native-data-product.md), 2026-12-03).

**Cost Explorer cannot cross-check the same day.** It returned 0 for 2026-09-20 **for every service, with zero
groups**, while a negative control on 2026-09-17 returned real figures — the data simply is not there yet, and
reading that zero as *free* is the pleasant answer Lesson 62 warns about. Three calls at 0.01 USD each
established it.

**One meter nobody chose is on by default.** `auto_mv` reads `true` on a new workgroup: Redshift decides on
its own to build and refresh materialized views, and a refresh is a query on the 1.44 USD/hour meter. It is
left at the default and named in `sandbox/warehouse-compute/main.tf` so that turning it off is a decision
somebody can find rather than a knob nobody knew about.

**The usage limit's own granularity, measured**: `UsageLimitConsumed` reported **1.0** against an amount of 1
and the breach fired, while the day's real usage settled at **1.3175 RPU-hours**. So the limit is evaluated in
**whole RPU-hours** and a limit of N bites somewhere between N−1 and N of real usage. At the applied 40 that is
**14.04-14.40 USD/month** at the 40 then in force. **The user lowered it to 10 on 2026-09-20** — 2.5 hours of query time, **3.60 USD/month**, 7% of the D12 ceiling — because the guard had let 26.3 RPU-hours through before coming near the old amount. **The counter is per usage limit, not per month**: the limit destroyed at 1.9 reports `UsageLimitConsumed` 0.0 while its successor reports 28.0 over the same namespace, so a limit created by the next `make up` starts near zero.

Read from `AmazonRedshift/current/{us-west-2,sa-east-1}/index.json`, both published **2026-09-11**; the SKU
is the `Serverless` product family entry with no `term` attribute (the two `…-CR-1YR-…` SKUs beside it are
reservations, which this estate does not buy). The row was owed before
[Stage 5b](plan/stages/stage-05b-redshift-serverless.md)'s first apply, because the whole shape of that stage
turns on the number.

**Four RPUs is the documented floor and `us-west-2` is one of the ten Regions where it is offered.** Base
capacity takes 4, then units of 8 from 8 upward, so there is nothing between 4 and 8 and the next step up is a
doubling of the hourly rate. One RPU is 16 GB of memory, so 4 RPUs is 64 GB, up to 32 TB of managed storage,
and a recommendation of at most 100 columns per table.

The billing shape is **per second with a 60-second minimum charge**, and a workgroup serving no query bills no
compute, the argument D7 amended made for MWAA Serverless. The compute does not stand on it: the namespace is
`[P]` and the workgroup `[E]` since 2026-09-20 (below). Storage bills separately and always, at the RMS rate
above: cents at this scale.

**Against the USD 50 ceiling, this is the estate's most expensive object per unit of time** — 1.44 USD/h
against the WireGuard host's 0.0052 and the whole `egress/` estate's 0.370, its four slices' 37 endpoints
since 2026-12-03 ([`cost-model.md`](plan/cost-model.md)). Ten hours of querying a month
was 14.40 USD at the original 40 RPU-hours, roughly a third of the ceiling, and is 3.60 USD at the 10 in force since 2026-09-20 — which is why the guard is the service's own **usage limit** with
`breach_action = deactivate` rather than a budget notification.

Three documented ways an *idle* warehouse bills anyway, each priced at 4 RPUs so the number is in front of
whoever reads this file: an **unclosed transaction** burns RPUs until `SESSION TIMEOUT` ends it at six hours —
**8.64 USD** from one forgotten `BEGIN`; a **connection pool's keep-alive** `SELECT 1` is a billed query; and a
**cancelled query** bills for the time it ran. Autonomics are free unless *extra compute for automatic
optimization* is enabled, which has its own meter
(`ExtraComputeForAutomaticOptimizationChargedSeconds`).

**One item could break the profile, and one reading prices it.** A Lake Formation
**federated catalog** with *"Access this catalog from Iceberg compatible engines"* enabled makes **AWS Glue
create a managed Amazon Redshift cluster** — AWS's own words, read 2026-09-20 — with *"the compute and storage
resources required to perform read and write operations"*. What Glue created in Sandbox on 2026-11-23 is a
Redshift Serverless managed workgroup, no cluster, so `DenyRedshiftProvisionedClusters` had nothing to refuse
(`SUP-474`, Stage 21's pass 4). It runs at **128 RPU**, the service default, and each minute it computes bills
**7,680 RPU-seconds, 0.768 USD**: its nine minutes with three failed reads charged 23,040 RPU-seconds, 2.30 USD,
against 4 `ComputeSeconds` ([log](log/log-stage-05b-redshift-serverless.md), 2026-11-23), and pass 8's one
read on 2026-12-04 one minute, against 305 (`ComputeCapacity` and `ChargedSeconds`, read 2026-12-04,
[log](log/log-stage-21-redshift-s3-data-products.md)), both inside the free trial. An Athena read through it
therefore costs at least 0.77 USD, against a minute of the 4-RPU warehouse's 0.024. The mechanism that needs no switch is
[Stage 9](plan/stages/stage-09-deployment-targets.md) 9.5a's recommendation (b), the datashare.

**The free trial makes this stage's own cost readings unattributable while it runs.** AWS offers *"$300
credit, which can be used within 90 days of sign-up toward your compute and usage"*, *"if your account has not
used Redshift Serverless yet"* — **per account**, so the two namespaces this plan builds carry two independent
windows, opened four stages apart. The trap is in the billing page: *"billing details for free trial usage does
not appear in the billing console. You can only view usage in the billing console after the free trial ends."*
So during the trial a cost reading from Cost Explorer is **0.00 whether the design is right or wrong**
(Lesson 13), and the instruments are the **`SYS_SERVERLESS_USAGE`** system view and the console's **credit
balance**. Every Redshift cost figure recorded anywhere in this project carries the trial's status beside it, or
it cannot be read later. When the 90 days start is **not defined on that page**: the console's readings put
it at the namespace's creation, Production's expiration falling 90 days after 2026-10-23 (read 2026-10-25,
above).

**The storage does not stop when the compute does.** The workgroup is `[E]` (D40, 2026-09-20 — Redshift
Serverless has no pause, so *off* means *deleted*), and `make down` therefore takes the RPU meter to zero. RMS
keeps billing while the data exists: **24.58 USD a month per filled 1 TB schema in `us-west-2`**, with no
workgroup in the account at all. That is the same trade the GitLab EBS volume makes, at six times the price.

**Not priced here:** a provisioned Redshift cluster created deliberately, which is the always-on shape D12
rules out and [Stage 5b](plan/stages/stage-05b-redshift-serverless.md) step 3.1 denies outright; concurrency scaling and
cross-Region data sharing, neither of which this estate uses; and the free trial, whose usage *"does not appear
in the billing console"* until it ends — a reason not to read the first month's bill as the steady state.

### SageMaker Unified Studio — the DataZone V2 domain (D26)

DataZone publishes **global, region-independent rates** in the Price List API (the offer file has no
per-region entries — one price everywhere the service exists):

| Item | USD | Unit |
|---|---|---|
| Metadata requests | 10.00 | per 100 000 requests |
| Metadata storage | 0.40 | per GiB-month |
| Compute units (ingestion, business-name generation, data quality) | 1.776 | per compute unit; 0.2 free a month, per completed job (pricing page, 2026-10-18) |
| AI recommendations for descriptions — input / output | 0.015 / 0.075 | per 1 000 tokens |
| A subscription, a data product, a listing | 0.00 | no charge listed; the free tiers are 20 MB of metadata and 4,000 requests a month (the pricing page, read 2026-10-28 for [Stage 19](plan/stages/stage-19-smus-native-data-product.md)) |

**Measured 2026-12-03** (Stage 19 6.4, Cost Explorer by account and day against `list-data-source-runs`, the
[log](log/log-stage-19-smus-native-data-product.md)):

- **A source run's compute units** bill in the account the project's environment lives in, as
  `Global-DataZoneCompute`: a Glue source's scheduled run over a one-table database consumes about 0.0005 units,
  0.0009 USD at the rate, and over an empty one about 0.0004. November's 0.1157 units across Sandbox, Staging
  and Production billed 0.00, under the 0.2 free.
- **The 4,000 free requests are the organization's, not each account's.** In November the accounts read went free
  on 3,997 of their 21,881 requests, Data Governance on 3,071 of its 16,712 and Sandbox on 856, and billed
  requests from 2026-11-15. November's DataZone bill came to 1.82 USD, 1.36 of it Data Governance's requests.
- **AI recommendations** billed once, in the domain account: `Global-DataZoneRecommendations`, 2,002 tokens for
  0.0351 USD on 2026-11-22, the day a Redshift source ran with business-name generation on (inferred).

At lab scale the domain itself is **cents per month**: a single user cannot produce 100k metadata requests
by hand, and the metadata for a lake this size is megabytes. The cost of Unified Studio is what the
blueprints provision, not the domain:

- Of the two Lakehouse-named blueprints only the Glue/Athena one is enabled — `LakeHouseDatabase` (API
  name `DataLake`), Stage 6 decision 4. `LakehouseCatalog` (Redshift Managed Storage) and the separate
  `RedshiftServerless` blueprint provision a query path whose per-RPU minimum would put a second, larger
  bill on top of Athena's; **both remain excluded by decision** (`docs/SMUS.md` carries the category table).
  **What changed on 2026-09-19 is the warehouse, not the blueprints**
  ([D40](plan/decisions/D40-redshift-warehouse.md)): one warehouse exists, built by Terraform at
  `base_capacity = 4` with a usage limit, and the blueprints that would let any project member provision
  another stay off. The measured rates are the Redshift Serverless rows above; a blueprint-provisioned
  workgroup would arrive at the service default of **128 RPUs**, which at 0.36/RPU-hour is **46.08 USD per
  query-hour** — the number behind "sized by the service, capped by nothing".
- The per-project SageMaker AI apps (provisioned by the **Tooling** blueprint — read 2026-08-16; D26
  wrote "ML experience", a name the blueprint list does not carry) bill like the Studio apps in §8
  (`ml.t3.medium` at 0.081/0.050 USD/h); the domain adds nothing to the hourly rate.

### Amazon Bedrock — the `AmazonBedrock*` blueprints (Stage 6 decision 5)

The console's `AmazonBedrockGenerativeAI` grouping has no API identifier: the domain publishes
`AmazonBedrockChatAgent`, `Evaluation`, `Flow`, `Function`, `Guardrail`, `KnowledgeBase` and `Prompt` as
seven separate blueprints. The rates below are the model's, not the blueprint's, so they are unaffected.
**`AmazonBedrockKnowledgeBase` was category 2 from 2026-08-21 to 2026-10-19**: a knowledge base stands up a
vector store, which can bill while it exists rather than per token. Its store was priced on 2026-10-12
(the knowledge-base rows below), and it joined category 1 on 2026-10-19 (Stage 17 7.0b).

**Read 2026-08-21** from `AmazonBedrock/current/{us-west-2,sa-east-1}/index.json`, both published
`2026-08-20`. The row was owed before the Stage 6 step 1.4 apply: the upkeep rule asks for one per new
service referenced, and decision 5 put this blueprint in category 1 with the cell empty.

The billing shape is per use, token-metered, with no standing resource. Enabling the blueprint costs
nothing; a project that never opens a chat app costs nothing, which puts it in category 1 beside
`DataLake` rather than category 2 beside MLflow.

On-demand, in-region, per **1 000 tokens** (`us-west-2`):

| Model | Input | Output |
|---|---|---|
| Nova Micro | 0.000035 | 0.00014 |
| Nova Lite | 0.00006 | 0.00024 |
| Nova Pro | 0.0008 | 0.0032 |
| Nova Premier | 0.0025 | 0.0125 |
| Claude 3 Haiku | 0.00025 | — |
| Claude 3 Sonnet | 0.0030 | — |

Two gaps in that table are readings, not omissions (Lesson 6 — a cell without a number means *not
measured*, never *free*):

- The `AmazonBedrock` offer file carries no `output-tokens` usagetype for any Claude model, only
  `input-tokens`. **The reason was found 2026-09-11, and it is the offer code, not the region**: the
  modern Claude models publish under **`AmazonBedrockFoundationModels`**, a separate offer whose
  `servicename` is the model (`Claude Opus 5 (Amazon Bedrock Edition)`) and whose usage types name the
  routing tier. The two Claude rows above are the legacy in-region SKUs and no current model uses them.
  The row below is that file read; anything else is priced the same way, from that offer code.
- Batch, Flex and Priority tiers exist for the Nova family (roughly ×0.5, ×0.5 and ×1.75 of the on-demand
  rate respectively) and are not in the table because nothing in this design selects one.

**Claude Opus 5, `us-west-2`, per 1M tokens** — read 2026-09-11 from
`AmazonBedrockFoundationModels/current/us-west-2/index.json`, published `2026-09-11T12:44:10Z`
([Stage 6e](plan/stages/stage-06e-claude-code-bedrock.md) step 0.4). The two columns are the two
cross-region inference profiles, which is the only way this model is invocable — `get-foundation-model`
returns `inferenceTypesSupported ["INFERENCE_PROFILE"]`, so there is no on-demand rate to quote.

| Dimension | `us.anthropic.claude-opus-5` | `global.anthropic.claude-opus-5` |
|---|---|---|
| Input | 5.50 | 5.00 |
| Output | 27.50 | 25.00 |
| Cache read | 0.55 | 0.50 |
| Cache write, 5-minute TTL | 6.875 | 6.25 |
| Cache write, 1-hour TTL | 11.00 | 10.00 |

**The rest of the scoped set**, same file, same day, the `us.` profiles only. Stage 6e scopes three
models. **The scoped set changed on 2026-09-12** (Stage 6e decision 14): `claude-opus-5` and
`claude-sonnet-5` are refused for this account by AWS (`AWS_STATE.md` `EXC-08`), so what a session
actually bills is the 4.5 generation. Both sets are kept — the first is what is paid today, the
second what would be paid if the gate ever opens:

| Model | Input | Output | Cache read | Cache write, 5 min |
|---|---|---|---|---|
| **Claude Opus 4.5** — the primary | **5.50** | **27.50** | **0.55** | **6.875** |
| **Claude Sonnet 4.5** — in the picker | **3.30** | **16.50** | **0.33** | **4.125** |
| **Claude Haiku 4.5** — background work | **1.10** | **5.50** | **0.11** | **1.375** |
| Claude Opus 5 — refused for this account | 5.50 | 27.50 | 0.55 | 6.875 |
| Claude Sonnet 5 — refused for this account | 2.20 | 11.00 | 0.22 | 2.75 |

**The switch costs one model and only one.** Opus 4.5 and Opus 5 publish identical rates and Haiku
did not move, so the only delta is Sonnet: **3.30 / 16.50 against 2.20 / 11.00, half as much again**
per token. Measured 2026-09-12 from each model's agreement rate card, `USW2_InputTokenCount` and
`USW2_OutputTokenCount`. A session's bill moves by that difference only in proportion to how much of
it runs on Sonnet rather than on the primary.

**The 5.5 generation**, read 2026-10-11 from each model's agreement rate card and confirmed against
the Pricing API (`AmazonBedrockFoundationModels`, `us-west-2`, the `us.` standard dimensions). Stage
6e decision 17 moves the scoped set here only once an invocation answers, and on 2026-11-22 AWS
refused all three to this account (`AWS_STATE.md` `EXC-08`):

| Model | Input | Output | Cache read | Cache write, 5 min |
|---|---|---|---|---|
| Claude Opus 5.5 — the primary, once the image pins it | 4.40 | 22.00 | 0.22 | 5.50 |
| Claude Sonnet 5.5 — in the picker, once the image pins it | 2.20 | 11.00 | 0.11 | 2.75 |
| Claude Haiku 5.5 — background work, once the image pins it | 0.11 | 0.55 | 0.011 | 0.1375 |

**Every rate falls against the 4.5 set**: Opus by a fifth, Sonnet by a third, Haiku to a tenth. Cache
read is 5% of input for Opus and Sonnet 5.5, where every 4.5 model publishes 10%, and cache reads were
32% of the measured day below. **Haiku 5.5 alone publishes a long-context tier at five times its
standard rate** (0.55 / 2.75 / 0.055 / 0.6875); neither source states the threshold, and
`./aws/bedrock-usage.py` prices every token at the standard row, so a long-context session reads low.

**Sonnet 4.5 is LEGACY since 2026-10-08.** Its public extended access starts 2027-01-08 at a price
the provider sets and AWS announces, and it reaches end of life on 2027-04-08 (`get-foundation-model`,
read 2026-10-11). The 3.30 / 16.50 above holds until the first of those dates.

**Pinning a Haiku is a decision and not a detail**: without the pin, background work bills at the
primary model's rate.

**Confirmed the same day against a second, independent source.**
`bedrock list-foundation-model-agreement-offers --model-id <model>` carries a rate card per model in
`termDetails.usageBasedPricingTerm`, and every figure above matches it — which is worth knowing
because the offer file and the agreement are different publications of the same price, and a
disagreement between them would be the finding. Two things the agreement card adds: a **batch tier
exists on the `us.` profile as well**, not only on `global.` (Opus 5: 2.75 input / 13.75 output), and
Haiku 4.5 alone publishes **reserved TPM** dimensions. No interactive assistant can use either.

**Two spellings of the usage type coexist in that offer file**, and a parser over it must handle both:
the newer models publish `USW2_input_tokens_standard-Units`, the older ones `USW2_InputTokenCount-Units`.
Haiku 4.5 and Sonnet 4.5 are on the second spelling, Opus 5 and Sonnet 5 on the first — so a filter
written against either one alone reports a model as unpriced when it is merely spelled differently.
The same split appears in the agreement rate card. `./aws/bedrock-usage.py` does not read the offer
file: it prices from the table above and from a row naming a model's id (Titan Text Embeddings V2's,
below), rates a call through an application inference profile as the system-defined profile or the
model the profile lists, and reports a model with no row unpriced by name.

The `us.` profile routes to us-east-1, us-east-2 and us-west-2; `global.` routes wider and costs **10%**
less. A batch tier is published on `global.` alone (2.50 / 12.50) and no interactive caller can use it.
**What this table does not say is what a session costs.** Output at 27.50 is five times input and fifty
times cache read, which reads as though output decides the bill; **measured, it does not**. The UTC day of
2026-09-12 (three spaces of testing, not one session) priced at USD **1.30**, of which **cache writes
52%**, cache reads 32%, output 15% and uncached input 1%: a coding client re-sends and caches its whole
context every turn. The figure is a floor, since CloudWatch does not separate a 1-hour cache write from a
5-minute one. `./aws/bedrock-usage.py` is the reading; one real session is Stage 6e step 6.4's.

A `sa-east-1` finding for §9: the São Paulo offer carries **no Claude and no Nova model at all** — its
catalogue is DeepSeek, Qwen, Llama, Mistral, GPT-OSS and others. The Ratio column is absent rather than a
premium, and a move would be a change of *model*, not of price.

Not priced here: provisioned throughput (model units by the hour, the one standing Bedrock shape and the
one D12 would notice) and model customisation, neither reachable from the blueprint as enabled.

**Knowledge Bases and Guardrails, measured 2026-10-12** for
[Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) pass 7, from the `us-west-2` offer files
`AmazonBedrock` (published `2026-10-10T18:22:42Z`), `AmazonES` (`2026-09-27T12:24:24Z`) and `AmazonS3`
(`2026-10-12T17:53:18Z`). A knowledge base bills its embeddings per token and its vector store by the
store's own shape, which is the half that can bill while idle:

| Item | Unit | USD |
|---|---|---|
| Titan Text Embeddings V2 (`amazon.titan-embed-text-v2:0`), input tokens | per 1K tokens | **0.00002** (batch 0.00001) |
| Guardrails: content policy, topic policy | per 1K text units | 0.15 each |
| Guardrails: sensitive information (paid tier), contextual grounding | per 1K text units | 0.10 each |
| Guardrails: word policy | per 1K text units | 0 |
| Guardrails: automated reasoning policy | per 1K text units | 0.17 |
| OpenSearch Serverless: indexing, search, semantic-search or vector-acceleration OCU | per OCU-hour | **0.24** — a classic collection holds at least 1 OCU in dev/test or 2 in production, 5.76 or 11.52 a day while it exists; a next-generation collection scales to zero after ten idle minutes (AWS's scaling page, read 2026-10-12) |
| OpenSearch Serverless: managed storage | per GB-month | 0.024 |
| S3 Vectors: storage | per GB-month | **0.06** |
| S3 Vectors: bytes put | per GB | 0.20 |
| S3 Vectors: put and other requests | per 1,000 | 0.055 |
| S3 Vectors: query requests | per request | 0.0000025 |
| S3 Vectors: query bytes processed | per GB | 0.000003906 (tier 1), 0.000001953 (tier 2), 0.000000391 (tier 3) |
| S3 Vectors: query bytes returned | per GB | 0.01 |

For the stage's knowledge base, the repository's runbooks (550 KB, about 140,000 tokens), the embeddings
are under 0.01 USD a sync and an S3 Vectors store cents a month; an OpenSearch Serverless classic
collection would be the standing line, which is why Stage 17 decision 12 recommends S3 Vectors and its
7.6 deletes a store with a minimum OCU.

**Guardrails as billed, read 2026-12-04** from Cost Explorer in Staging and Production for
[Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) verification l: a release's run of `app-genai`, 40
guarded `Converse` on Nova Lite, billed 69 to 70 text units under each of `USW2-Guardrail-ContentPolicyUnitsConsumed`
and `USW2-Guardrail-SensitiveInformationPolicyPaidUnitsConsumed` and 187 to 188 under
`USW2-Guardrail-TopicPolicyUnitsConsumed`, about 0.045 USD, against 0.001 USD of the model's tokens. The
account's enforced guardrail carries one denied topic and no other policy, so its assessment is the topic
line's excess, 118 text units and 0.0177 USD a run.

**Flows, measured 2026-11-22** for [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) 7.4, from the
`us-west-2` offer file `AmazonBedrock` (version `20261111013037`, published `2026-11-11T01:30:37Z`): a flow's
run bills `USW2-BedrockFlows-v1-invokeFlow`, *Flow Execution*, at 0.035 USD per 1,000 node transitions, beside
the tokens its nodes' models and embeddings bill at the rates above. The file holds no product for prompt
management or for model evaluation jobs, and *Automatic Prompt Optimization* (`USW2-APO-v1-optimizePrompt`),
which this estate did not use, is 0.03 USD per 1,000 tokens.

**AgentCore, measured 2026-11-17** for [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md) step
10.11, from the `us-west-2` offer file `AmazonBedrockAgentCore` (version `20261113204112`, published
`2026-11-13T20:41:12Z`), read from a cloud session with no AWS credentials. An agent's runtime bills what
its sessions consume, and the offer holds no row for a runtime that exists with no session:

| Item | Unit | USD |
|---|---|---|
| Runtime, consumption-based (`USW2-Runtime:Consumption-based:vCPU`, `:Memory`) | per vCPU-hour, per GB-hour | **0.0895**, **0.00945** |
| Runtime, consumption-based, the usage types that end in `-v2` (`:vCPU-v2`, `:Memory-v2`) | per vCPU-hour, per GB-hour | 0.1276, 0.0169 |
| Runtime, committed baseline (`USW2-Runtime:Committed-baseline:vCPU-v2`, `:Memory-v2`) | per vCPU-hour, per GB-hour | 0.0997, 0.0132 |
| Runtime, instance-based management (`USW2-Runtime:Instance-based:<type>:Management-Hours`, 889 rows) | per hour | by instance type: `m5.large` 0.01152, `c5.large` 0.0102 |
| Browser tool and Code Interpreter, consumption-based | per vCPU-hour, per GB-hour | 0.0895, 0.00945 |
| Web search tool (`USW2-WebSearchTool:Consumption-based:Queries`), read 2026-11-22 from version `20261120191134`, published `2026-11-20T19:11:34Z` | per query | 0.007, after a `Global-WebSearchTool` tier of 5,000 queries at 0.00 whose period the file does not state |

The first row's figures are the ones AWS's pricing page gave on 2026-11-16. The offer file does not say
which runtime the `-v2` usage types price, so which pair a session of 10.11 meters is that step's
reading, from the first bill. The offer's other families, unused here, are Gateway, Memory, Policy,
Evaluations and Knowledge-Base. The model's tokens and the guardrails' text units are billed apart, at
the rates above.

**Transaction Search, measured 2026-12-04** for [Stage 17](plan/stages/stage-17-sandbox-machine-learning.md)
step 10.11, from the `us-west-2` offer files `AmazonCloudWatch` (version `20261125150240`, published
`2026-11-25T15:02:40Z`) and `AWSXRay` (version `20261125150034`, published `2026-11-25T15:00:34Z`), read with
no credential. CloudWatch's pricing page bills spans ingested per GB and spans indexed per million past the
first 1%, and spans bill no log ingestion. The ingestion row is matched to the page's bundle by its
description and its three rates, not by a bill:

| Item | Unit | USD |
|---|---|---|
| Application Signals and Transaction Search, data ingested (`USW2-Application-Signals-Bytes`): first 10 TB, next 20 TB, over 30 TB a month | per GB | **0.35**, 0.20, 0.15 |
| Spans indexed as X-Ray trace summaries (`USW2-XRay-Spans-Indexed`, in `AmazonCloudWatch`); the first 1% free per the pricing page, the row itself opening at 0 | per span | 0.00000075 (0.75 per million) |
| X-Ray traces recorded, destination `XRay` (`USW2-XRay-TracesStored`), after `Global-XRay-TracesStored`'s 100,000 at 0.00 | per trace | 0.000005 |
| X-Ray traces retrieved or scanned (`USW2-XRay-TracesAccessed`), after `Global-XRay-TracesAccessed`'s 1,000,000 at 0.00 | per trace | 0.0000005 |
| X-Ray Insights traces (`USW2-XRay-InsightsTracesStored`) | per trace | 0.000001 |

The pricing page's free trial is three months per account of 100 GB ingested and 1 million spans indexed,
and neither offer holds it. `USW2-Application-Signals` (1.50 USD per million signals for the first 100
million) prices Application Signals without spans. Three readings wait for the first bill: which usage type
a runtime's spans meter under, in its own log group or in `aws/spans`; whether stored spans bill
`USW2-TimedStorage-ByteHrs`; and how the free 1% is metered.

**The AWS Agent Registry, measured 2026-11-22** for `TM-28`, from the `us-west-2` offer file
`awsagentregistry` (version `20261106194856`, published `2026-11-06T19:48:56Z`, three products); its region
index lists `us-west-2`, `us-east-1`, `eu-west-1`, `ap-northeast-1`, `ap-southeast-2` and `us-gov-west-1`.
Each tier opens at 0.00 USD, with no period stated: search calls 0.00002 USD each past 1,000,000, list and
get calls 0.000004 past 2,000,000, records 0.0004 each past 5,000. The estate holds no registry
(2026-11-22).

### Amazon Q Developer — the assistant the IDE offers, and not the one this estate enabled

Read 2026-09-12 from `AmazonQ/current/<region>/index.json`, published `2026-09-11T12:45:01Z`. Q Developer
is priced **per user, flat**, where the Bedrock path above is priced per token:

| Tier | USD | Usage type |
|---|---|---|
| **Q Developer Pro** | **19.00 per user per month** | `USE1-`, `USW2-` and `EUC1-Amazon-Q-Developer-Pro-subscription-monthly`, the same figure in all three |
| Q Developer Free | — | **no SKU in the offer file**, so its limits are the vendor page's and not a reading |

The offer file carries **no overage and no per-request row** for Q Developer; anything the vendor page
says about limits or overage is not measured here. The same offer code prices Q Business (Lite 3.00, Pro
20.00 per user per month, index units by the hour), a different product.

**What 19.00 is against, and what it is not.** It is a monthly ceiling per user where the Bedrock path has
none, so the two cross where one user's month of tokens exceeds 19.00 — and the only month-shaped Bedrock
number this file has is one day of testing at 1.30, which is not a month (Lesson 7: a rejected-on-cost
option goes stale in the direction that flatters the rejection). Stage 6e step 6.4 is the reading that
makes the comparison. **Price is not what currently decides it.** Measured 2026-09-12, the Q Developer chat
call from a Sandbox space went to **`us-east-1`** through the proxy, and the Control Tower Region ceiling
refused it — `q:SendMessage`, *"explicit deny in a service control policy"*, attributed by reading to
`CT.MULTISERVICE.PV.1` on `Interactive` ([Stage 6d](plan/stages/stage-06d-unified-studio-remainder.md)
step 3.5 is where the missing private path was first recorded). The service has no private path from
`us-west-2`, no retention mode this estate declares, and no model this estate pins.

---

## 6. Security, governance and observability

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| **AWS Config** configuration item recorded | 0.003 | 0.003 | **1.00** |
| Config daily recording (per item-day) | 0.012 | 0.012 | **1.00** |
| Config rule evaluations, first 100k | 0.001 | — | |
| **CloudTrail** management events, additional copies (each) | 0.00002 | 0.00002 | **1.00** |
| CloudTrail **data events** (each) | 0.000001 | 0.000001 | **1.00** |
| CloudTrail Insights events (each) | 0.0000035 | — | |
| CloudTrail **network activity events** on a trail (each; `USW2-NetworkEventsRecorded`, measured 2026-10-11) | — | 0.000001 | |
| CloudTrail **Lake** ingestion, one-year extendable retention, live CloudTrail events (USD/GB; `USW2-Ingestion-Bytes-1yearstore-Live-CloudTrail-Logs`, measured 2026-10-11). **Closed to new customers**: Stage 6i's `CreateEventDataStore` was refused that day, so this account cannot buy it | — | 0.75 | |
| CloudTrail Lake query, data scanned (USD/GB; `USW2-QueryScanned-Bytes`, measured 2026-10-11) | — | 0.005 | |
| **GuardDuty** CloudTrail events analyzed (each) | 0.000007 | 0.000004 | 1.75 |
| GuardDuty VPC flow + DNS logs, first 500 GB (USD/GB) | 1.75 | 1.00 | 1.75 |
| GuardDuty **S3 Protection** — S3 data events analyzed, first 500M/mo (each; Stage 11 step 4) | 0.00000176 | 0.0000008 | 2.20 |
| GuardDuty **Malware Protection for EC2** — EBS data scanned (USD/GB; Stage 11 step 4) | 0.06 | 0.03 | 2.00 |
| GuardDuty S3 Malware Protection data scanned (USD/GB) | 0.123 | 0.09 | 1.37 |
| GuardDuty Malware Protection for S3 — object scan requests above 1k/mo (each) | 0.000293 | 0.000215 | 1.36 |
| **Macie** S3 bucket inventory (USD per bucket-day) | 0.0033 | 0.0033 | **1.00** |
| Macie sensitive-data discovery, first tier (USD/GB) | 2.25 | 1.00 | **2.25** |
| Macie automated object monitoring (USD per 100k object-days) | 0.0225 | 0.01 | 2.25 |
| **Security Hub** checks, first 100k (each) | 0.001 | 0.001 | **1.00** |
| Security Hub finding ingestion above 10k (each) | 0.00003 | 0.00003 | **1.00** |
| **IAM Access Analyzer** internal access (USD per monitored resource per analyzer-month — charged at setup, then on the 1st; Stage 11 step 2.1) | 9.00 | 9.00 | **1.00** |
| Access Analyzer unused access (USD per IAM role/user per month; Stage 12) | 0.20 | 0.20 | **1.00** |
| Access Analyzer custom policy checks (per API request) | 0.002 | 0.002 | **1.00** |
| **IAM Access Troubleshooter** `GetRequestAuthorizationDetails`, per call (preview; Stage 8 decision 29's reading, 2026-10-30) | — | no price on its page | |
| **Amazon Inspector** ECR enhanced scanning, initial scan (USD/image) | 0.11 | 0.09 | 1.22 |
| Inspector ECR re-scan (each — continuous scanning re-scans on every new CVE) | 0.01 | 0.01 | **1.00** |
| **Secrets Manager** secret (USD/secret-mo). **Four at Stage 7** (2026-10-12): `gitlab-secrets.json` and the runner token (step 1.1), the two leaf keys (2.4) — 1.60/month on the floor; the VPN host key was the first (6c 4.1); Stage 8 step 4.3 adds the deploy runner's token container (2026-10-12), and decision 11 the test runner's | 0.40 | 0.40 | **1.00** |
| Secrets Manager API calls (per 10k) | 0.05 | 0.05 | **1.00** |
| **CloudWatch** logs ingested, Standard class (USD/GB) | 0.90 | 0.50 | 1.80 |
| CloudWatch logs, Infrequent Access class (USD/GB) | 0.45 | — | |
| CloudWatch logs storage (USD/GB-mo) | 0.0408 | 0.03 | 1.36 |
| CloudWatch Logs Insights scanned (USD/GB) | 0.009 | 0.005 | 1.80 |
| CloudWatch standard alarm (USD/alarm-mo) | 0.135 | 0.10 | 1.35 |
| CloudWatch **custom metric**, first 10 000 (USD/metric-mo) | 0.30 | 0.30 | **1.00** |
| CloudWatch **composite alarm** (USD/alarm-mo) | 0.675 | 0.50 | 1.35 |
| CloudWatch **dashboard** (USD/dashboard-mo), past the free three of up to 50 metrics each; a dashboard of more than 50 metrics bills from the first | 3.00 (global) | 3.00 (global) | **1.00** |
| CloudWatch Contributor Insights rule on a log group (USD/rule-mo) · matched events (USD per million) | 0.50 · 0.036 | 0.50 · 0.02 | 1.00 · 1.80 |
| CloudWatch free tier, every month: ten standard alarms, ten custom metrics, 5 GB of Logs Insights scans, three dashboards | `Global-*` SKUs | `Global-*` SKUs | — |
| **Cost Explorer** API request (each), `USE1-APIRequest`; the console is free | 0.01 (global) | 0.01 (global) | **1.00** |
| **SNS** API requests, above the first 1M/month (each) | 0.0000005 | 0.0000005 | **1.00** |
| SNS e-mail / e-mail-JSON notifications, above the first 1 000/month (each) | 0.00002 | 0.00002 | **1.00** |
| SNS HTTP/HTTPS notifications, above the first 100 000/month (each) | 0.0000006 | 0.0000006 | **1.00** |
| SNS SMS, per message delivered | *not in the Price List API* | *not in the Price List API* | — |
| **Route 53** hosted zone, first 25 (USD/zone-mo) | 0.50 (global) | 0.50 | **1.00** |
| Route 53 Resolver DNS Firewall, first 1B queries (USD per million) | 0.60 | — | |
| Route 53 Resolver queries, first 1B (USD per million) | 0.40 | — | |

The composite alarm, dashboard, Contributor Insights and free-tier rows were read on **2026-10-18** for
Stage 12 step 1 from the `AmazonCloudWatch` bulk offers for `us-west-2` and `sa-east-1` and the global
`aws-other` one, all published 2026-10-07T11:55:40Z. The free tier carries `Global-*` SKUs, so it is
counted once per bill (inferred), and the alarms' half is measured: `USW2-CW:AlarmMonitorUsage` billed
0.00 for 1.61 alarm-months in Production and 0.91 in Sandbox in September. The Cost Explorer row is
the `AWSCostExplorer` offer of 2026-09-11T12:45:38Z, read the same day as the others; Service Quotas and
its `AWS/Usage` metrics have no offer file in the index and bill nothing.

6c decision due 4's inputs — the proxy access log's road to Log Archive, `us-west-2`, **measured
2026-09-08** (the bulk API's `AmazonKinesisFirehose`, `AmazonCloudWatch`, `AWSEvents` and `AWSLambda`
offer files; the volume from the group's `IncomingBytes` metric):

| Item | USD, `us-west-2` |
|---|---|
| The access log's volume — `/awsds/prod/proxy`, `IncomingBytes` per day | **0.53 MB** (2026-09-06, the buildbox's image pulls) and **0.13 MB** (2026-09-07); ~15 MB/month at the higher rate |
| Firehose data ingested, tier 1 (per GB; billed in 5 KB increments per record, so a ~120-byte log line bills as 5 KB) | 0.029 |
| CloudWatch Logs delivered to S3, or to Firehose, first 10 TB (per GB) — **the catalogue's only delivery SKUs, written for *vended* logs**; whether an export task or a subscription filter of a Standard-class group bills them is not in the catalogue | 0.25 |
| EventBridge Scheduler, scheduled invocations | **0** for the first 14 million per month, then 1.00 per million |
| Lambda requests (per million) · duration (per GB-second, tier 1) | 0.20 · 0.0000166667 |

At 15 MB/month every mechanism costs under a cent: even Firehose's 5 KB rounding (~40× the bytes) is
~USD 0.02, and a daily export is a handful of S3 PUTs. The money does not decide this one.

A metric emitted by a CloudWatch Logs metric filter is a custom metric, at USD 0.30/metric-month — three
times the alarm beside it, and avoidable: custom metrics are metered only for the hours in which
datapoints are published, so a metric filter created **without a default value** publishes nothing in a
quiet month and costs nothing. The break-glass filter (Stage 1a step 5) therefore leaves the default value
empty, and its alarm treats missing data as `notBreaching`.

SNS SMS could not be measured, and is recorded as a gap rather than guessed (Lesson 6). The `AmazonSNS`
offer file carries an `SMS` delivery-attempt SKU priced at `0.0000000000`, which is the *attempt*, not the
message; the per-message price is per destination country and, in several countries, per carrier, and AWS
publishes it only on the AWS End User Messaging SMS pricing page and its downloadable CSV, not in the bulk
API (checked `AmazonSNS`, `AmazonPinpoint` and `AWSEndUserMessaging3pFees` on 2026-08-09 — the last two
carry only WhatsApp rows for `BR`). The gap is tolerable here: the only SMS this environment sends is the
break-glass alarm (Stage 1a step 5), so the volume is single-digit messages per year, and **Brazil
supports short codes but neither long codes nor sender IDs**, so there is no origination identity to buy
and no registration to file — AWS sends over its shared short-code pool on a best-effort basis. Check the
**SMS sandbox** before relying on the channel: a new account can only send to verified destination
numbers, a one-time console step and not a cost.

Macie is the one to watch in São Paulo: 2.25x, the largest premium in this file. The plan scopes Macie to
a sampled prefix rather than the whole lake (`docs/plan/cost-model.md`); in `sa-east-1` that instruction is
worth more than twice as much.

The Access Analyzer internal-access rate redesigned a step (2026-08-17, Lesson 6): at USD 9.00 per
monitored resource per month — identical in both Regions, and charged at setup rather than prorated — six
resources would exceed the entire D12 ceiling, so Stage 11 step 2.1 runs the analyzer as an
enumerated-ARN, create-read-delete instrument instead of a standing monitor.

---

## 7. Network

| Item | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| NAT Gateway (USD/h) | 0.093 | 0.045 | 2.07 |
| NAT Gateway data processed (USD/GB) | 0.093 | 0.045 | 2.07 |
| Interface VPC endpoint (USD/h per endpoint per AZ) | 0.021 | 0.010 | 2.10 |
| Interface VPC endpoint data (USD/GB, up to 1 PB) | 0.01 | 0.01 | **1.00** |
| Gateway VPC endpoint (S3, DynamoDB) | free | free | — |
| Public IPv4 address, in use or idle (USD/h) | 0.005 | 0.005 | **1.00** |
| VPC peering, in and out (USD/GB each way) — **charged only when the traffic crosses an Availability Zone; same-AZ peering traffic is free** (VPC pricing page, and the 2021 announcement that made it so) | 0.01 | 0.01 | **1.00** |
| **Transit Gateway — VPC attachment (USD/h per attachment)** | **0.09** | 0.05 | **1.80** |
| **Transit Gateway — data processed (USD/GB)** | 0.02 | 0.02 | **1.00** |
| **Route 53 Resolver endpoint (USD/h per ENI; an inbound or outbound endpoint needs at least two)** | 0.125 | 0.125 | **1.00** |
| Application Load Balancer (USD/h) | 0.034 | 0.0225 | 1.51 |
| ALB capacity unit (USD/LCU-h) | 0.011 | 0.008 | 1.38 |
| Client VPN endpoint association (USD/h) | 0.15 | 0.10 | 1.50 |
| Client VPN connection (USD/h) | 0.05 | 0.05 | **1.00** |
| Site-to-Site VPN connection (USD/h) | 0.05 | — | |
| Network Firewall endpoint (USD/h) | 0.395 | 0.395 | **1.00** |
| Network Firewall traffic (USD/GB) | 0.065 | 0.065 | **1.00** |
| Route 53 Resolver **DNS Firewall** — domain stored (USD/name-mo) | 0.0005 | 0.0005 | **1.00** |
| DNS Firewall queries inspected (USD per 1M, first 1B) | 0.60 | 0.60 | **1.00** |
| Internet data transfer out, first 10 TB (USD/GB) | 0.150 | 0.090 | 1.67 |
| — next 40 TB / next 100 TB / above 150 TB | 0.138 / 0.126 / 0.114 | 0.085 / 0.070 / 0.050 | |
| Transfer São Paulo → Oregon (USD/GB) | 0.16 | — | |
| Transfer Oregon → São Paulo (USD/GB) | — | 0.02 | |

Data transfer out: two offer files disagree. The `AWSDataTransfer` offer — the current, unified one, and
the source of the table above — gives `sa-east-1` 0.150 USD/GB for the first 10 TB. The older per-service
`AmazonEC2` offer still carries a São Paulo tier of 0.25 USD/GB. The `us-west-2` figure of 0.090 matches
what `docs/plan/architecture.md` §4.3 assumed, a point in favour of the unified offer being the live one,
but verify this row against a real invoice before relying on it. The first 100 GB/month out of AWS is free
organization-wide and is not modelled here.

Production's per-GB lines, read 2026-11-22 from Cost Explorer for October and for November 1-21, the second
Cost Explorer's estimate, are the account's, shared by the hub, GitLab and the runners. Same-AZ peering,
`USW2-DataTransfer-AZ-In-Bytes` and `-Out-Bytes`, read 72.89 and 72.96 GB in October and 6.65 and 6.76 in
November, billed 0. Cross-AZ peering, `USW2-VpcPeering-Out-Bytes` and `-In-Bytes`, read 0.0798 and 0.0018 GB
billed 0.00082 USD, and 0.2668 and 0.0162 GB billed 0.00283, the 0.01/GB of the peering row. Internet out,
`USW2-DataTransfer-Out-Bytes`, read 0.5811 and 0.1527 GB, billed 0. Transfer out to `us-east-1` and
`us-east-2` billed 0.02/GB, 0.00098 and 0.00052 USD. Every per-GB line but `USW2-VpcEndpoint-Bytes`
(0.35323 and 0.00281 USD) came to 0.00180 and 0.00335 USD.

Three rows give two rejections a number (Lesson 7). **Transit Gateway**: the hub-and-spoke this estate
builds is five attachments, so 5 × 0.05 × 730 ≈ **USD 182/month standing**, before a byte — against VPC
peering's zero per hour and a per-GB charge that only applies across an AZ. **A Route 53 Resolver outbound
endpoint** — the shape open question 23 priced for moving the client plane's resolution without moving the
client — is two ENIs, ≈ **USD 182/month standing**; D38 takes the free shape instead (the client resolves
in a VPC that carries no compute-plane endpoint). Both figures are from the `AmazonVPC` and
`AmazonRoute53` offer files for `us-west-2`, read 2026-09-05.

Re-measured **2026-09-06** at [6c](plan/stages/stage-06c-networking-hub.md) step 7.4, against offer files
republished 2026-08-31: the `us-west-2` numbers held exactly — 0.05 per attachment-hour, 0.02 per GB,
0.125 per Resolver ENI-hour. One `sa-east-1` figure did not, and it was wrong in the direction that
flattered the rejection ([Lesson 7](plan/lessons.md)): the Transit Gateway attachment is **0.09/h in São
Paulo, not 0.05**, so the hub-and-spoke this estate does not build would be ≈ **USD 328/month** there
rather than 182. Corrected above. The Resolver ENI is 0.125 in both regions, a ratio of exactly 1.00 with
no rounding behind it.

Interface VPC endpoints at 0.021 USD/h are the sharpest single difference for this project's operating
model: the plan calls them "the largest hourly item" and keeps the list minimal and single-AZ, and in São
Paulo that discipline is worth exactly twice as much.

---

## 8. Compute

| Item | `sa-east-1` USD/h | `us-west-2` USD/h | Ratio |
|---|---|---|---|
| EC2 `t4g.nano` (0.5 GiB) | 0.0067 | 0.0042 | 1.60 |
| EC2 `t4g.micro` (1 GiB) | 0.0134 | 0.0084 | 1.60 |
| EC2 `t4g.small` (2 GiB) | 0.0268 | 0.0168 | 1.60 |
| EC2 `t4g.medium` (4 GiB) | 0.0536 | 0.0336 | 1.60 |
| EC2 `t4g.large` (8 GiB) | 0.1072 | 0.0672 | 1.60 |
| EC2 `t4g.xlarge` (4 vCPU, 16 GiB) — measured 2026-10-24 with the Price List Query API (`USW2-BoxUsage:t4g.xlarge`, offer published 2026-10-23T22:13:55Z), the one size above GitLab's that `production/tooling/` admits | 0.2144 | 0.1344 | 1.60 |
| EC2 `t3.nano` (0.5 GiB, x86) | 0.0084 | 0.0052 | 1.62 |
| EC2 `t3.micro` (1 GiB, x86) | 0.0168 | 0.0104 | 1.62 |
| EC2 `t3.small` (2 GiB, x86) — measured 2026-10-12 with the Price List Query API (`USW2-BoxUsage:t3.small`), a Stage 8 deploy runner candidate (decision 4); read again 2026-11-21 with `t3.micro`'s row, both unchanged (offer published 2026-11-21T00:48:16Z), for the proxy's size (`production/proxy/`) | 0.0336 | 0.0208 | 1.62 |
| EC2 `t3a.micro` (1 GiB, x86, AMD) — measured 2026-10-24 (`USW2-BoxUsage:t3a.micro`, the same offer), the size below the deploy and test runners | 0.0151 | 0.0094 | 1.61 |
| EC2 `t3a.small` (2 GiB, x86, AMD) — measured 2026-10-12 with the Price List Query API (`USW2-BoxUsage:t3a.small`), the Stage 8 deploy runner (decision 4) and the test runner (decision 11) | 0.0302 | 0.0188 | 1.61 |
| EC2 `t3a.medium` (4 GiB, x86, AMD) — measured 2026-10-24 (`USW2-BoxUsage:t3a.medium`), the size above the deploy and test runners that both variables admit | 0.0605 | 0.0376 | 1.61 |
| EC2 `t3.medium` (4 GiB, x86) | 0.0672 | 0.0416 | 1.62 |
| EC2 `t3.large` (8 GiB, x86) | 0.1344 | 0.0832 | 1.62 |
| EC2 `t3.xlarge` (4 vCPU, 16 GiB, x86) — the Stage 6 build host until 2026-09-11 | 0.2688 | 0.1664 | 1.62 |
| EC2 `t3a.xlarge` (4 vCPU, 16 GiB, x86, AMD EPYC 7571 at 2.5 GHz) — measured 2026-10-24 (`USW2-BoxUsage:t3a.xlarge`) | 0.2419 | 0.1504 | 1.61 |
| EC2 `t3.2xlarge` (8 vCPU, 32 GiB, x86) | 0.5376 | 0.3328 | 1.62 |
| EC2 `m5.large` (8 GiB, x86) | 0.1530 | 0.0960 | 1.59 |
| EC2 `m8i.large` (2 vCPU, 8 GiB, x86) — measured 2026-09-11 | 0.1687 | 0.1058 | 1.59 |
| EC2 `m8i.xlarge` (4 vCPU, 16 GiB, x86) — **the image build host**: the buildbox from 2026-09-11, Stage 7's build runner since; 3.9 GHz dedicated, EBS 156.25 MB/s and 6000 IOPS | 0.3374 | **0.2117** | 1.59 |
| EC2 `m8i.2xlarge` (8 vCPU, 32 GiB, x86) — measured 2026-09-11 | 0.6747 | 0.4234 | 1.59 |
| EC2 `m8i-flex.xlarge` (4 vCPU, 16 GiB, x86, the same 3.9 GHz Xeon 6) — measured 2026-10-24 (`USW2-BoxUsage:m8i-flex.xlarge`); EBS baseline 630 Mbps against `m8i.xlarge`'s 1250, both bursting to 10,000 | 0.3205 | 0.2011 | 1.59 |
| EC2 `c8i.xlarge` (4 vCPU, 8 GiB, x86, the same 3.9 GHz Xeon 6) — measured 2026-10-24 (`USW2-BoxUsage:c8i.xlarge`) | 0.2889 | 0.1874 | 1.54 |
| EBS `gp3` storage (USD/GB-mo) | 0.152 | 0.08 | 1.90 |
| EBS `gp3` provisioned IOPS (USD/IOPS-mo) | 0.0095 | — | |
| EBS snapshot storage (USD/GB-mo) — `us-west-2` **measured 2026-10-12** with the Price List Query API (`USW2-EBS:SnapshotUsage`; the archive tier is 0.0125), for Stage 7 step 1.2's daily DLM snapshots of GitLab's data volume | 0.068 | **0.05** | 1.36 |
| EBS direct APIs, `ListSnapshotBlocks` (USD per 1,000 requests) — **measured 2026-11-09** with the Price List Query API (`USW2-EBS:directAPI.snapshot.List`; `Get` 0.003 and `Put` 0.006 per 1,000 SnapshotAPIUnits), for Stage 12 step 5.3's count of a snapshot's written blocks, two calls | 0.0011 | **0.0006** | 1.83 |
| EC2 `t4g.large` is **GitLab's host since 2026-10-12** (Stage 7 step 1.2, `[D]`): 0.0672/h while a session runs it; the two volumes (12 GiB root + 20 GiB data since 2026-11-10, gp3) bill ~2.56/month stopped or not | | | |
| SageMaker Studio JupyterLab `ml.t3.medium` | 0.081 | 0.050 | 1.62 |
| SageMaker Studio JupyterLab / Code Editor `ml.t3.large` (2026-09-07 — the remote-IDE floor) | 0.161 | **0.100** | 1.61 |
| SageMaker Studio JupyterLab / Code Editor `ml.m5.large` (2026-09-07) | 0.184 | **0.115** | 1.60 |
| SageMaker Unified Studio **space volume**, USD per GB-month (`UnifiedStudio:VolumeUsage.gp3`) — **measured 2026-09-12**; a space bills this at rest, app stopped, which is why `conventions.md` §5.1 does not put it in `[E]` | 0.2128 | **0.112** | 1.90 |
| SageMaker Unified Studio notebook compute `sc.t3.medium` (`UnifiedStudio:Notebook-sc.t3.medium`, 2 vCPU, 4 GiB) — measured 2026-09-12, offer published 2026-09-11. The offer has no querybook usage type, so what a querybook bills under is unmeasured (`SMUS.md` §"Querybook compute") | 0.081 | 0.050 | 1.62 |
| SageMaker notebook instance `ml.t3.medium` | 0.081 | 0.050 | 1.62 |
| SageMaker processing `ml.t3.medium` (2026-10-10) | 0.066 | 0.050 | 1.32 |
| SageMaker notebook EBS (USD/GB-mo) | 0.266 | — | |
| Fargate vCPU / memory | 0.0696 / 0.0076 | 0.04048 / 0.004445 | 1.72 |
| Fargate ARM vCPU / memory | 0.0557 / 0.00612 | 0.03238 / 0.00356 | 1.72 |
| SageMaker training / batch transform `ml.m5.xlarge` (USD/h while the job runs) | 0.367 | 0.23 | 1.60 |
| SageMaker hosting (real-time endpoint) `ml.m5.xlarge` (USD/h while the endpoint exists) | 0.367 | 0.23 | 1.60 |
| SageMaker Serverless Inference (USD/s **per GB of memory**, 1-6 GB tiers, linear) | 0.00002 | 0.00002 | **1.00** |
| SageMaker training / batch transform `ml.m5.large` (USD/h while the job runs) — **measured 2026-10-12** (offer file `AmazonSageMaker`, published `2026-10-12T18:05:38Z`), Stage 17's transform size; the training usage type `USW2-Train:ml.m5.large` **measured 2026-12-04** at the same rate (offer published `2026-12-04T21:13:33Z`), pass 9's training size | — | **0.115** | |
| SageMaker processing `ml.m5.large` — measured 2026-10-12 | — | 0.115 | |
| SageMaker hosting (real-time endpoint) `ml.m5.large` (USD/h while the endpoint exists) — measured 2026-10-12, Stage 17's endpoint size: 2.76 a day if it survives its sitting | — | **0.115** | |
| SageMaker HyperPod `ml.m5.large` (`Cluster:ml.m5.large`, USD/h per cluster node) — measured 2026-10-12; read, never created (Stage 17 pass 6) | — | 0.115 | |
| SageMaker with MLflow **tracking server** (`MLExperiments`), USD/h while it exists — measured 2026-10-12: Small / Medium / Large | — | **0.60 / 1.04 / 1.91** | |
| SageMaker with MLflow tracking-server **storage** (USD/GB-month) — measured 2026-10-12 | — | 0.10 | |
| SageMaker **MLflow App** (`MLflowApp`) — **no usage type** in the `AmazonSageMaker` offer of 2026-10-12; AWS's post of 2025-12-02 says no additional cost beyond the artifact store; what it bills is read in Stage 17 8.2. **Measured 2026-11-19**: Sandbox's SageMaker bill from 2026-10-19 to 2026-11-18, by usage type, holds no MLflow line while `ml-demo-mlflow` existed (Cost Explorer) | — | **0** at rest | |
| SageMaker **Partner AI apps** (`PartnerApps`), USD/h per app instance — measured 2026-10-12: Lakera Guard and Deepchecks Small on `m5.2xlarge` 0.384, Comet Small on `m6i.2xlarge` 0.384; Fiddler Small adds Aurora Serverless v2 0.12 per ACU-h, `cache.m5.large` 0.156 and `mq.m5.large` 0.288; Comet adds `cache.r5.xlarge` 0.431; Deepchecks adds `g4dn.xlarge` 0.526; the partner licence is outside the offer. Read, never created (Stage 17 pass 6) | — | **from 0.384** | |

`t4g` (Graviton) is ~20% cheaper than `t3` for the same memory in both regions, which is the sizing
argument D8 makes for GitLab, and it holds in São Paulo unchanged.

The six burstable rows above are the same-memory pairs, **measured 2026-08-20** (offer file `AmazonEC2`,
published `2026-08-20T22:12:05Z`, read from the bulk endpoint of §0 for both regions in one sitting), for
the WireGuard host's move off Graviton onto amd64 — the one place in this project where that ~20% is
*paid* rather than saved. The premium is **+23.8% in `us-west-2`** and **+25.4% in `sa-east-1`**, flat
across the three sizes: `0.0052 / 0.0042`, `0.0104 / 0.0084`, `0.0416 / 0.0336`. For a `[D]` host billed
only while a lab session runs, the baseline `t3.nano` costs **+0.0010 USD/h** over the `t4g.nano` it
replaced, and the `t3.medium`, the slice's larger option, costs **+0.0080 USD/h** over `t4g.medium`. D8's
GitLab sizing is unaffected: that argument is about an 8 GiB always-on host, where the same ~20% is
~13 USD/month.

The three SageMaker serving rows were **measured 2026-08-16** for Stage 10 step 5, and the shape matters
more than the rate: batch transform bills only while the job runs and Serverless Inference scales to zero
between requests — the two D11-compatible serving shapes — while a hosting **endpoint bills every hour it
exists** (0.23 × 730 ≈ **USD 168/month** for one `ml.m5.xlarge`), the model-serving analogue of §1.1's
environment fee and what rules a standing endpoint out under D12. Serverless Inference supports **no VPC
configuration**, so it sits outside the network perimeter (Stage 10 decision 4 names batch transform for
both reasons).

The `ml.m5.large`, HyperPod, MLflow and partner-app rows were **measured 2026-10-12** for
[Stage 17](plan/stages/stage-17-sandbox-machine-learning.md), from the `AmazonSageMaker` offer file published
`2026-10-12T18:05:38Z`. Two shapes matter there: the stage's endpoint is an `ml.m5.large` deleted within
its sitting, because a surviving one bills 2.76 a day with no slice to tear it down; and the MLflow App
has no usage type of its own, so what it bills is read in the account's bill the day after (Stage 17 8.2,
Lesson 6), while the tracking server it replaces is a standing 0.60 USD/h at its smallest. The HyperPod
and partner-app rows price what that stage reads and never creates.

---

## 9. What moving to São Paulo changes

**AWS CodeArtifact does not exist in `sa-east-1`.** It is offered in thirteen Regions — `us-east-1`,
`us-east-2`, `us-west-2`, `ap-south-1`, `ap-southeast-1`, `ap-southeast-2`, `ap-northeast-1`,
`eu-central-1`, `eu-west-1`, `eu-west-2`, `eu-west-3`, `eu-south-1`, `eu-north-1` — and São Paulo is not
among them. The Region check recorded in `docs/plan/architecture.md` §4.1 on 2026-08-07 missed this, and
it matters twice: **D14** puts CodeArtifact in the supply chain, and **egress design B (D5)** depends on
it as the only package path when there is no NAT. In São Paulo, design B as written is not buildable; it
would need a self-hosted proxy (devpi, a Cargo mirror such as panamax) or design A only.

The numbers:

| Figure | `sa-east-1` | `us-west-2` | Ratio |
|---|---|---|---|
| Monthly floor (§2) | ~USD 32-45, central ~38 | ~USD 27-36, central ~32 | ~1.25-1.4x |
| Typical lab hour (§3) | ~USD 0.38-0.44 | ~USD 0.19-0.22 | ~2.0x |
| Full-stack hour (§3) | ~USD 0.91 | ~USD 0.47 | ~1.9x |
| **Projection at 20 h/month** | **~USD 38-61** | **~USD 29-43** | |
| Against the D12 ceiling of USD 50 | **breaches it** at anything above a light month | **~USD 7** at the top of the range | |

Could this project run in São Paulo? Technically yes except for CodeArtifact, but since 2026-08-08 it no
longer fits under the USD 50 ceiling once the data-plane endpoints are counted. Interface endpoints carry
the sharpest premium in this file (2.10x) and the correction added three of them to every account, so São
Paulo absorbed the change roughly twice over. The first overrun there would be a session that leaves a
design-A Sandbox `egress/` up for a full day: 24 h × 0.345 = **USD 8.28** in `sa-east-1` against
24 h × 0.160 = USD 3.84 in `us-west-2` (0.345/0.170 and USD 8.28/4.08 while `datazone` was on the list,
2026-08-21 to 08-25; the ratio does not move).

---

## 10. Free, or not separately metered

Their absence from the tables above is a fact, not an omission:

AWS Organizations, AWS Control Tower itself (you pay for what it provisions — Config, CloudTrail, S3 — not
for the service), IAM and IAM Identity Center — including **centralized root access management**, both
capabilities, and the `sts:AssumeRoot` sessions it grants (Stage 1a step 6); the only cost those carry is
indirect, one break-glass SMS per privileged session — AWS Budgets (first two budgets), IAM Access Analyzer
external-access findings, AWS Cost Anomaly Detection, VPC / subnets / route tables / internet gateway /
security groups / NACLs, **AWS Resource Access Manager (the share itself is not metered; you pay for the
shared resource)**, **AWS CloudFormation** (stacks managing AWS-namespace resources are free — only
third-party resource-type handler operations bill; it is the deploy mechanism of every SMUS project
environment since 2026-08-22, one `DataZone-Env-…` stack each), S3 gateway VPC endpoints, ECR pull-through cache (you pay only for the stored
images), SageMaker Studio **domains** and user profiles at rest (only running apps and home-directory
storage bill), **Amazon Data Lifecycle Manager** (the policy is free; the snapshots it takes are §8's
EBS snapshot row — Stage 7 step 1.2), **AWS License Manager** (*"no additional charge"*, read 2026-10-30; what it
holds is the seller's licence, the Posit Workbench one in §11), the first 30 days of GuardDuty per account, and — read 2026-08-20, a second and separate
window — the first 30 days of **Security Hub CSPM** per account, from that account's first enablement.
The two windows open at different stages (Security Hub at Stage 5a step 13, GuardDuty at Stage 15), so "the
first thirty days" is never one date for the whole floor. Neither trial covers the AWS Config cost
underneath: Security Hub's checks run as Config rules, and each control's compliance-state change writes
an `AWS::Config::ResourceCompliance` item from day one.

---

## 11. What this file does not price

Anything whose volume is unknown until the environment runs: Config configuration items during a large
`[P]` build-out (an `[E]` cycle is priced in §3), CloudTrail data events under a Spark job, GuardDuty log volume, Macie GB inspected,
Athena TB scanned, inter-AZ traffic driven by the AZ-mapping question in
`docs/plan/open-questions.md` item 3, and the domain registration itself (registrar price, per TLD). Stage 12
replaces the estimated rows in §2 and §3 with figures from the real bill; the per-unit rates in this file
do not change at that point — only the quantities they are multiplied by. Posit Workbench's licence, which an
RStudio space needs (read 2026-10-30): sold by Posit or on AWS Marketplace as `Posit Team`, granted through
License Manager, with no rate in any AWS offer. Systems Manager Parameter Store, which Stage 19's release
F uses for one standard parameter per application and target, written at a deploy and read at each
chain's execution (written 2026-11-12, not applied): its rate was not read for this file, and the first
bill after a release runs on it is the reading.
