# The first promotion — the sittings that close Stages 8, 9 and 10, in order

The owed steps of [Stage 8](../stages/stage-08-cicd-pipelines.md) (pass 4), [Stage 9](../stages/stage-09-deployment-targets.md)
(passes 3, 4 and 6, 8.5) and [Stage 10](../stages/stage-10-orchestration-promotion.md) (passes 1 to 4)
share one chain: each needs something another raised, and every one of them is written. This runbook
puts them in the order they can run, one section per sitting, with the command each step is and the
reading each step leaves. [`waiting-on-the-user.md`](../waiting-on-the-user.md)'s "Sittings with the
environment up" says what each sitting closes; the stage files hold each step's reasoning and its
record. What a step reads is recorded in that stage's log, in the sitting it ran.

Written 2026-10-23 with the environment down. Every `[Claude⚡]` apply waits for the user's word in
chat, with the identity stated first (`CLAUDE.md`); every `[user]` act is theirs.

**Where it stands, 2026-11-24**: §0, §H, §P, §T, §W and §V done; of §N, N.0 to N.3 ran 2026-10-25/26,
release T's sitting (N.8.2, `v0.4.7`, pipeline #117) on 2026-11-15, release F's (N.8.4, `v0.5.2`, pipeline
#129) on 2026-11-16, its step 10, Stage 19 item 31, applied on 2026-11-17, N.9's days 1 and 2 on 2026-11-21
and 22, R1 (N.11.1) on 2026-11-22: release G (N.8.5, `v0.6.0`, pipeline #138) and N.8.3, and R2 (N.11.2) on
2026-11-23, the first releases of `app-dbt`, `app-ml` and `app-genai`. Stages 8, 9 and 10 closed on
2026-11-23 (N.6 item 12), and what they left waiting is N.5. N.6 item 11 ran the same day; N.12.1's calendar,
re-planned that day with Stages 11 to 15 left out and read again on 2026-11-24, holds what is left.

| § | Holds |
|---|---|
| [§0](#0-before-any-sitting-with-the-environment-down) | what runs today, with nothing up: the persona proofs, the quota requests, the flag of decision 13, the deploy roles' grant (§0.5) |
| [§H](#h-the-hub-and-gitlab) | the hub and GitLab: the user's GitLab acts, the legs' merge request; its steps 3 and 4, the next house image and the deploy image, are §N's |
| [§P](#p-production-stage-9s-pass-3-and-stage-10s-05) | Production: the proof job's two runs, Stage 9's producer pair and pickup |
| [§T](#t-the-tag-stage-8s-pass-4-with-stage-10s-passes-1-and-2) | the tag: Stage 8's pass 4 with Stage 10's passes 1 and 2, and Stage 9's 8.5 |
| [§W](#w-the-governed-warehouse-stage-9s-pass-6) | the governed warehouse, Stage 9's pass 6: steps 1 to 4 done, step 5 run within §V |
| [§V](#v-the-data-release-v040) | the data release, the tag `v0.4.2` since `v0.4.0` and `v0.4.1` stopped in their legs: Stage 9's 8.5 and 9.4 to 9.7, Stage 10's pass 3 and 6.1, Stage 8's ix |
| [§N](#n-the-next-release-what-stages-8-9-and-10-leave) | what Stages 8, 9 and 10 leave, by sitting: the steps that need nothing up, the next release through Staging and Production (`EXC-22`, Stage 8 xxiv, Stage 9 xii, the Scheduler's placeholder), the warehouses, a Sandbox space, the deliberate exercises (xxiv on the adopted datashare in N.4a), what waits on something else, N.6, the order of what is left on 2026-11-20, N.9 and N.10, the Sandbox days, N.11, the release sittings, and N.12, the calendar of what is left, re-planned 2026-11-23 |
| [§Q](#q-after-the-quotas-stage-10s-pass-3) | after the quotas: Stage 10's pass 3, now within §V |
| [§R](#r-the-readings-at-the-end-of-every-sitting) | the readings at the end of every sitting |

## 0. Before any sitting, with the environment down

Nothing below needs the hub: a person reaches AWS by identity (D39), and every object these steps read
is `[P]`.

### 0.1 The persona proofs the user can run now

Each signs in as one persona (`aws/AWS-CLI.md`, "Signing in"; `aws sso login --sso-session <session>
--no-browser`, the URL answered in a private window) and reads every refusal by its wording. The
commands and the expected wording are in the steps:

| Proof | Persona, profile | Step |
|---|---|---|
| the workgroup boundary and the Production negatives | Data Scientist User, `awsds-scientist-prod` | Stage 9 [5.4](../stages/stage-09-deployment-targets.md) |
| the registry gate's Sandbox half, from a laptop | Data Scientist User, `awsds-scientist-sandbox` | Stage 9 3.4 |
| the Sandbox session's reach: the perimeter, the drop-box pair, the registry | Data Scientist User, `awsds-scientist-sandbox` | Stage 9 8.1 |
| the S3 console under the principal branch | Data Scientist User, the console | Stage 9 8.2 |
| the laptop off the VPN: the named prefixes and nothing else | Data Scientist User, `awsds-scientist-prod` | Stage 9 8.3 |
| Staging: everything readable, nothing writable | Data Scientist User, a profile for `DataScientistStagingAccess` (8.4 gives the block) | Stage 9 8.4 |
| the orchestration negatives from Production | Data Scientist User, `awsds-scientist-prod` | Stage 10 [6.2](../stages/stage-10-orchestration-promotion.md) |

A proof that touches a Sandbox space (8.1's project-role half, 3.4's) waits for the Sandbox sitting.
**Run 2026-10-23**, every row but the space halves, the readings in Stage 9's and Stage 10's logs: the
override and the control-plane negatives, the registry gate's persona half, the drop and its read-back,
Staging's three layers, the console's one working page; 5.4's Data API negative waits for a workgroup
(pass 6), and 6.2's provisioned deny is the battery's to exercise, a persona's implicit deny answering
first.

### 0.2 The quota requests

Every type inside the ceiling reads 0 for training and transform in Staging and Production, with no
request ever made in either account (read 2026-10-23: `list-requested-service-quota-change-history`
empty in both). Stage 10's pass 3 waits on them; the commands, with each quota's code, are in Stage 9
[3.5](../stages/stage-09-deployment-targets.md). The user runs them; a request takes hours to days.
**Requested 2026-10-23**: `ml.m5.large` training and transform at 2 in both accounts, `PENDING`; §Q opens
when both accounts read them above zero. **Read 2026-10-24**: the four `CASE_OPENED`, each with a support
case id, the answer a person's at AWS. **Read 2026-10-24, 03:47 UTC**: the applied quotas above zero
in both accounts, 20 for `ml.m5.large`'s training and 8 for its transform among them (Stage 9 3.5), the
requests still `CASE_OPENED`; §Q opens, and its steps are §V's.

### 0.3 The one act the Production sitting needs first

Stage 9 decision 13, taken 2026-10-23 as (a): `AllowFullTableExternalDataAccess` turned on in Production's
Lake Formation settings before the proof job runs, by the user's hand in the console. AWS's page on
full-table access names it as the first step of the only mode a Glue Spark job writes a registered
table in, and both Production and the lake read it unset on 2026-10-23; the reasoning and the cost in
the threat model are in the stage file. The act needs nothing up:

1. **[Claude]** the before-reading, `./aws/deploytargets.py awsds-infra-prod` (`DT-5`) and
   `aws lakeformation get-data-lake-settings --profile awsds-infra-prod`, the admins, the two default
   lists, the parameters and the flag, kept for the after-reading.
2. **[user]** signed in to the console as the infrastructure user (`InfrastructureAccess`, the account's
   Lake Formation administrator), in Production: *Lake Formation → Administration → Application
   integration settings → Allow external engines to access data in Amazon S3 locations with full table
   access*, saved.
3. **[Claude]** the after-reading, the same two commands: the flag `true`, and the admin, the default
   lists and the parameters as before. A moved parameter is INT-11's failure and is put back by the
   same page before anything else runs. Then Stage 11's threat-model row, and `AWS_STATE.md`'s word on
   the flag per account.

**Done 2026-10-23, 19:29 to 19:49 UTC**: the flag reads `true` in Production, the rest unchanged, `DT-5`
passing (Stage 9's log; `TM-26`). The console refused the page first in `us-east-2`, the Region ceiling:
the Lake Formation console is opened in `us-west-2`.

The lake's half, its own `lakeformation.tf`, waits for the first run's wording (§P step 5).

### 0.4 The applies that need nothing up

Each is a `[P]` slice or an S3 write the infrastructure user makes from the laptop, with the tunnel
down; each shortens the Production sitting by one apply. `[Claude⚡]` on the user's word, as
`awsds-infra-prod`, each from a fresh plan (Recipe A) and re-planned `No changes`:

1. `production/sagemaker/`, 2.4's proof job and the job role's `CommitTheIcebergWrites` (*1 to add,
   1 to change*), then the script's upload (§P step 3), the one write the user's hand or Claude's makes
   under `applications/stage-09-proofs/`. **Done 2026-10-23, 21:18 and 21:20 UTC** (Stage 9's log).
2. `production/workloads/` on `vpc-v0.4.0`, the S3 gateway endpoint's policy admitting the workers'
   code bucket (Stage 10 1.2). **Applied 2026-10-22** with Stage 9's passes; a fresh plan read
   `No changes` on 2026-10-23.
3. `production/foundation/`, 9.4's `RunTheGovernedWarehouseDdl` on the deploy role (*1 to change*, with
   the alerts var-file), pass 6's, harmless before it. **Done 2026-10-23, 21:19 UTC.**
4. `production/warehouse/`, the namespace and its guards (*9 to add*), pass 6's start: it bills the
   admin secret from its creation and opens `EXC-13`'s Production row, so it waits for the user to want
   pass 6 begun; the compute stays held either way.

What stays with the environment: the runs, the legs, the warehouse's compute and SQL.

### 0.5 What runs before the next sitting, read 2026-10-24

1. **[Claude⚡] The deploy roles' orchestration grant**, before §T: 3.8's calls replayed through the
   policy simulator as both deploy roles found `states:ValidateStateMachineDefinition` granted to neither,
   and the provider calls it while it plans a state machine, so both legs would stop at the orchestration
   apply (Stage 10 1.5). As the infrastructure user, Recipe A, each with the alerts var-file:
   `staging/foundation/` as `awsds-infra-staging` and `production/foundation/` as `awsds-infra-prod`, each
   *0 to add, 1 to change*, the policy `awsds-<env>-deploy-orchestration-resources`; then the simulator,
   `states:ValidateStateMachineDefinition` on `*` read `allowed` for `awsds-deploy-staging` and
   `awsds-deploy-prod`, and `./scripts/check-copies.py`. **Done 2026-10-24, 02:52 and 02:53 UTC**, each
   re-planned `No changes`, the simulator reading both actions `allowed` for both roles.
2. **[user] The persona's read of the twenty rows** (Stage 9 5.4's first query, the count 20 after the
   pickup), as the Data Scientist User through `awsds-scientist-prod`; Athena and the `[P]` workgroup need
   nothing up (D39). The commands are 5.4's. **Done 2026-10-24**: `SUCCEEDED`, `n` 20, the result at
   `s3://awsds-prod-derived/results/<id>.csv` and not at the request's `not-enforced/` (Stage 9's log).
3. **[Claude⚡] `EXC-02`'s cleanup**, on the user's word, as `awsds-infra-data`: the three `.txt` objects
   the row names deleted from `awsds-data-dropbox`, a delete marker each under the 90-day noncurrent
   rule, and the row retired in `AWS_STATE.md`. **2026-10-24**: Claude Code's auto-mode classifier
   refused Claude's delete, so the user runs it from the project folder as the infrastructure user, and
   Claude reads the bucket back and retires the row (**done 2026-10-24**, the delete markers at 03:12 UTC,
   the row closed):

   ```bash
   for k in incoming/2026/08/20/probe-4d-sandbox.txt incoming/2026/09/18/awsds-6g-24-probe.txt incoming/2026/09/18/awsds-6g-24-probe-tunnel.txt; do aws s3api delete-object --bucket awsds-data-dropbox --key "$k" --profile awsds-infra-data --region us-west-2; done
   ```
4. **[user] Stage 9 decision 14**, the account that registers the datashare, and 6d decision due 11,
   Sandbox's `lakeformation` endpoint. **Taken 2026-10-24, as recommended**: Data Governance registers and
   grants the datashare; the Sandbox endpoint stays.

### 0.6 The applies v0.4.0 needs, with nothing up

Each a `[P]` slice, planned 2026-10-24 (the logs): **[Claude⚡]** on the user's word, as the
infrastructure user with `InfrastructureAccess`, from a fresh plan (Recipe A), re-planned `No changes`,
the `foundation/` plans with `-var-file=<project folder>/secrets/alerts.auto.tfvars`. Each only adds:
v0.3.0 runs the same on either side of them.

| Slice | Profile | Plan | What it adds |
|---|---|---|---|
| `production/data/` | `awsds-infra-prod` | 0 / 1 / 0 | `models/` among the deploy role's prefixes on `awsds-prod-outputs`; the governed source's four outputs the application slice reads |
| `staging/data/` | `awsds-infra-staging` | 0 / 1 / 0 | the same on `awsds-staging-outputs` |
| `production/sagemaker/` | `awsds-infra-prod` | 0 / 1 / 0 | `ConnectToTheGovernedWarehouse` on the job role; the output `training_image_uri` |
| `staging/sagemaker/` | `awsds-infra-staging` | outputs | the output `training_image_uri` |
| `production/foundation/` | `awsds-infra-prod` | 0 / 1 / 0 | the deploy role's model, transform and registry calls, `models/` read, the load job's name |
| `staging/foundation/` | `awsds-infra-staging` | 0 / 1 / 0 | the same without the registry |

Then `./aws/deploytargets.py` on the five infrastructure profiles, `./scripts/check-copies.py`, and the
policy simulator as each deploy role on `sagemaker:CreateModel`, `CreateTransformJob` and, for
`awsds-deploy-prod`, `CreateModelPackage` and `UpdateModelPackage` on the group's ARN, expected
`allowed`. **Done 2026-10-24, 17:51 to 17:55 UTC** (Stage 9's and Stage 10's logs): each slice applied
from a fresh plan of the counts above and re-planned `No changes`, `deploytargets.py` all checks passed
before and after, the simulator reading every new call `allowed` but `CreateTransformJob` against a job's
ARN, where it drops the volume key (`SUP-009`); the first real transform is `staging-model`'s.

Beside them, the user's two acts that need nothing up: the merge of `awsds-workflows` PR (the branch
`treino-e-repositorio-de-algoritmo`, `d60e1ad`, the rule `treino`); the template pins `d60e1ad`, which
stays reachable through the PR, and the pin moves to the merge's commit in the next template change.
**Done 2026-10-24**: PR #24 squash-merged as `d856982c`, the tree of `d60e1ad`; `v0.4.0` ran on `d60e1ad`,
and MR !9 moved the template's pin to `d856982c`.

## H. The hub and GitLab

`make hub-up`, then `make gitlab-up BUILD=1`, the tunnel, in [`gitlab.md`](gitlab.md) §U's order: the
build runner takes the image builds of steps 3 and 4, and the test runner the merge requests' and
`main`'s pipelines. What this sitting closes besides Stages 8 to 10 is the waiting list's Hub and GitLab
rows.

1. **[user] GitLab's settings for pass 4** (Stage 8 decision 2, `gitlab.md` §M): the mirror
   `awsds/infrastructure` pushed from the project folder at `0236a99d`, the commit v0.3.0's legs were
   prepared and read against (`git push gitlab 0236a99d:refs/heads/main`; §V pushes `main` itself), the job
   token's allowlist of `awsds/infrastructure` admitting `awsds/app-etl` and dropping `awsds/dev-env`,
   `awsds/deployment-managers` a member of `awsds/infrastructure`, and Stage 7 3.5's three persona
   memberships. The promotion legs clone the mirror with the job token and print its commit, so a
   stale push shows in the job's log.
2. **[user] MR !4 merged** on `awsds/app-etl` (the release's notes without backticks), then the legs'
   merge request: a branch of `awsds/app-etl` from `examples/app-etl/` at `0236a99d`, v0.3.0's template
   (`main` since 2026-10-24 carries v0.4.0's, §V),
   by `gitlab.md`'s "The application template" procedure (a fresh clone, the files swapped through
   `git archive`, a branch pushed, the MR), which
   brings `.gitlab-ci.yml`'s `staging-*`, `production-*` jobs and the `--lint` option. The pipeline
   editor validates it before the push; its branch pipeline runs the test stage alone. The legs need no
   CI/CD variable beyond the eleven the project holds (read 2026-10-24): `INFRA_DIR`, `IMAGE_REPO`,
   `AWSDS_WORKFLOWS` and `LINT_INSTANCE_TYPES` are the file's, `BUNDLE_OBJECT`, `BUNDLE_SHA256` and
   `JOB_IMAGE_URI` earlier jobs' dotenv artifacts.
3. **[user] The house image `default-v0.9.1`** with the 72-name `NO_PROXY` literal (Stage 8 1.1, Stage
   17 decision 4), registered as version 10. `default-v0.9.0` was spent 2026-10-25 at `pip-audit`, pipelines
   #89 to #91 on the lock of 2026-10-16, so first `gates-v0.5.0` with the 42 acceptances
   ([`gitlab.md`](gitlab.md) §G), then the merge request on `awsds/dev-env` from the copy under
   `gitlab/awsds/dev-env/` (the lock, the `include:` `ref`), the steward's tag, the release gate;
   `./scripts/gitlab-mirror.py` after the merge. `DE-5` turns green with it. **Done 2026-10-25**: pipeline
   #96, version 10 with alias `0.9.1`, `DE-5` passing at 22:11 UTC.
4. **[user] The deploy image on Terraform 1.16.6**, the laptop running it since 2026-10-25 and the two pins moved in
   `gitlab/awsds/deploy-image/Dockerfile` (`upstream-releases.md`): the merge request,
   the tag, its digest into `production/runners/variables.tf`, and the slice applied by `make gitlab-up
   BUILD=1`, which keeps the build runner; the flag left out destroys it. **Done 2026-10-25** as `v0.3.0`
   (N.1 step 2), the deploy runner replaced at 20:40:08 UTC; before it the image ran 1.15.8, which refuses a
   state 1.16.6 has written.
5. **[Claude]** `./aws/cicd.py` after the runners' boot (`CI-1`, `CI-9`), and `GM-1` to `GM-8` on the copies.

**Done 2026-10-24** (Stage 8's log): the environment raised by the user at 18:10 UTC, `cicd.py` 0
failed; steps 1, 2 and 6 by the user, read back at 18:47: the mirror at `0236a99d`, MR !4 merged and the
legs' MR !5 merged, `awsds/app-etl`'s `main` at `5a7d009a` identical to `examples/app-etl/` at
`0236a99d`. Steps 3 and 4 ran on 2026-10-25 as N.1 steps 1 and 2: version 10 by pipeline #96, the deploy
image `v0.3.0` on Terraform 1.16.6.
6. **[user] The CI/CD variable `TRAINING_IMAGE_URI`** on `awsds/app-etl`, protected, for v0.4.0's
   `test-deploy`: the value `terraform -chdir=terraform-live/staging/sagemaker output -raw
   training_image_uri` after §0.6, AWS's XGBoost image by digest. v0.3.0 reads no such variable.

## P. Production: Stage 9's pass 3 and Stage 10's 0.5

The proof job needs `workloads-egress/` alone (16 to add, the seven endpoints and the DNS Firewall):
`make up ENV=production` with no `ONLY=` would also start GitLab and raise `egress/` (SharedServices'
twelve endpoints), `warehouse-compute/` (the 4-RPU workgroup), `runners/` (the deploy and test runners,
a build runner destroyed) and `probes/`, so the sitting runs
`make up ENV=production ONLY=workloads-egress`. Every `make up` checks the hub, so `make hub-up` comes
first; VPC-Workloads has no proxy path, so the hub serves the check alone, and with the hub down the
slice is applied by hand instead (Recipe A, as `awsds-infra-prod`), the check guarding proxy clients
that this VPC has none of. `make down ENV=production ONLY=workloads-egress` ends it. Nothing else of §H
is needed.

1. **The flag on in Production** (§0.3, done 2026-10-23), `DT-5` read again at the sitting.
2. **`production/sagemaker/` applied** (done 2026-10-23, 21:18 UTC: *1 added, 1 changed*, re-plan
   `No changes`).
3. **The script uploaded** (done 2026-10-23, 21:20 UTC, version `LhV4dvLqaXJCFqSJm.Z0tpmqShZjHM95`); a
   changed script is uploaded again with the same command, the key the job's `script_location` names:

   ```bash
   aws s3 cp terraform-live/production/sagemaker/proofs/producer_proof.py s3://awsds-prod-outputs/applications/stage-09-proofs/v0/glue/producer_proof.py --profile awsds-infra-prod --region us-west-2
   ```

4. **[user] `make up ENV=production ONLY=workloads-egress`**, as the infrastructure user, the hub up
   (or the slice by hand with the hub down, above).
5. **[Claude⚡] The producer run** (Stage 9 2.4), then its readings:

   ```bash
   aws glue start-job-run --job-name awsds-prod-producer-proof --arguments '{"--MODE":"producer"}' --profile awsds-infra-prod --region us-west-2
   ```

   ```bash
   aws glue get-job-runs --job-name awsds-prod-producer-proof --max-results 3 --query 'JobRuns[].[Id,JobRunState,StartedOn,CompletedOn,ErrorMessage]' --output table --profile awsds-infra-prod --region us-west-2
   ```

   The log is `/aws-glue/jobs/logs-v2`'s stream of the run id (`--enable-continuous-cloudwatch-log`), every
   line of the script's prefixed `[producer-proof`. The readings, each recorded in Stage 9's log: the
   insert's commit or its refusal with the wording (the first run answers whether full-table access
   admits a writer without `ALL`, and whether the flag of §0.3 was needed); the row count read back;
   the direct put's refusal, *"no identity-based policy allows the s3:PutObject action"* expected; and,
   in Production's CloudTrail, the run's Lake Formation events, `GetDataAccess` and the
   `GetTemporaryGlue*Credentials` pair, read for `vpcEndpointId` (Stage 10 0.5, decision 12 (a)'s
   `lakeformation` endpoint):

   ```bash
   aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventSource,AttributeValue=lakeformation.amazonaws.com --start-time "$(date -u -v-2H +%Y-%m-%dT%H:%M:%SZ)" --query 'Events[].[EventTime,EventName,Username]' --output table --profile awsds-infra-prod --region us-west-2
   ```

   A refusal names its layer: Lake Formation's wording (*"Insufficient Lake Formation permission(s)"*,
   which permission) is the grant's shape, decision 13's fallback or 2.1's `ALL`; an IAM wording naming
   `glue:UpdateTable` is the role's; a timeout at the Glue or Lake Formation API is the endpoint set.
   **The first run (2026-10-23, 21:43 UTC) was refused at the vend naming the data lake settings**,
   Production's flag on and the lake's unset, so decision 13's fallback runs before the second run:
   5a. **[Claude⚡] The lake's flag**: `data-governance/data/lakeformation.tf` carries
   `allow_full_table_external_data_access = true`; `./aws/datalake.py awsds-infra-data` before (`DL-5`
   4/TRUE), a fresh plan as `awsds-infra-data` (*1 to change*, the flag `false -> true` alone), the apply
   on the user's authorization, the same script and `get-data-lake-settings` after, then step 5 again.
   With both flags on, a commit answers verification xxviii's first two halves and leaves the third
   half (whether the engine's flag is also needed) unmeasured; the measurement is the user's hand in
   Production's console, the flag off, a third run, the flag on again, bracketed by `DT-5`.
   **Done 2026-10-23**: the flag applied at 22:03 UTC, the second run `SUCCEEDED` at 22:06 (Stage 9's log).
6. **The drop is in place** (Stage 9 2.5's first half, done 2026-10-23): `incoming/2026/10/23/trades.csv`,
   and 2.6 read the same evening, the writer's read-back refused by the set's implicit deny. A second
   drop before the pickup is optional, the same command on the day's prefix as the Data Scientist User
   in Sandbox:

   ```bash
   aws s3 cp examples/app-etl/samples/trades.csv "s3://awsds-data-dropbox/incoming/$(date -u +%Y/%m/%d)/trades.csv" --profile awsds-scientist-sandbox --region us-west-2
   ```
7. **[Claude⚡] The pickup run** (2.5), `--arguments '{"--MODE":"pickup"}'` on the same command, then its
   readings: the keys the job listed, the rows read (the KMS half: a refusal on the lake key surfaces
   as an S3 error naming the object), the rows curated, each key gone after its delete (`404` on the
   `head-object`). `EXC-02`'s three `.txt` objects are not CSV and stay: the row retires with a
   deliberate `InfrastructureAccess` cleanup once the pickup has run, as `AWS_STATE.md` has it.
   **Done 2026-10-23, 22:11 UTC** (Stage 9's log): one CSV, ten rows read and curated, the key deleted, a
   delete marker over a version the bucket expires at 90 days.
8. **[Claude]** `./aws/deploytargets.py`, `./aws/datalake.py` (`DL-5` after a run that vended
   through the lake), the table's rows read as the persona through Athena (5.4's first query), and the
   run's events in CloudTrail; `./aws/egress.py` §6 before `make down ENV=production`.
   **Taken 2026-10-23, 22:14 to 22:16**: `deploytargets.py` and `datalake.py` all checks passed, `EG-5`
   ~0.070 USD/h with the seven endpoints up, `make status` 0.0856 USD/h; the persona's Athena read of the
   twenty rows and `make down` were left to the user.

## T. The tag: Stage 8's pass 4 with Stage 10's passes 1 and 2

Needs §H done (the legs on `awsds/app-etl`'s `main`, the mirror pushed, the memberships), the hub,
GitLab and the three runners up (`make gitlab-up BUILD=1`: the tag pipeline's untagged jobs, the
production gate among them, run on the build runner alone), and Sandbox's and Staging's `egress/` up (`make up ENV=sandbox ONLY=egress`, `make up ENV=staging
ONLY=egress`, the infrastructure user's: no pipeline identity raises a shared slice, Stage 8 decision 27). Stage 9's pass 3 (§P) before it, so the
first promotion carries a lake the job role has written (decision 23).

1. **[user] Pass 1's `deploy --targets dev`** from a space on the house image as the project role
   (Stage 10 2.1, Stage 8 decision 22), and the reads 2.1 lists, when the Sandbox sitting is up anyway;
   §N.3 carries it.
2. **[user] The tag** `v0.3.0` on `awsds/app-etl`'s `main`, after the legs merged (**run 2026-10-24,
   pipeline #64**: `test-deploy` passed, then `release` and the legs' clone refused the lab's CA, the
   legs raising nothing; the fix, the CA root the runner mounts, is MR-borne. `v0.3.1` named the legs'
   merge, its pipeline #66 cancelled. **`v0.3.2`, pipeline #68**: `release` passed; `staging-deploy`
   stopped at the workflow's tag-on-create and `staging-down` at the Studio hook, both fixed in this
   repository and the grant applied the same evening; the retried `staging-test` stopped at the clone,
   in the folder its downloaded artifact had created, the template's fix MR-borne. The first promotion's
   tag is **`v0.3.3`**. While the mirror stays at `0236a99d` its `staging-down` stops at the hook, so
   Staging comes down by hand, `make down ENV=staging` as the infrastructure user. Stage 8's and Stage
   10's logs): the pipeline runs
   `test`, `build-image`, `build-task-code`, `test-deploy` (the CLI into the `test` project as
   `awsds-deploy-sandbox-test`), `store-bundle`, `release` (verification xx's `cli` image reading), then
   the legs.
3. **[user] `staging-gate`** (decision 28, once the mirror carries it), then **[pipeline] the Staging
   leg**: `staging-check` (3.1 since decision 27: Staging's `egress/` read as
   `awsds-deploy-staging`, the user having raised it; the legs of 2026-10-24 ran `staging-up`, `make up
   ENV=staging ONLY=egress` as the role, 4.3a's first apply, 16 to add), `staging-deploy` (3.2: the bundle checked,
   the render, 2.3's lint, the tree under `awsds-staging-outputs/applications/app-etl/<tag>/`, the
   application slice's saved plan through 2.3's `lint-plan` and applied, the orchestration slice
   applied, INT-14 in Staging, Stage 10 verification ii),
   `staging-test` (3.3: the chain's machine started and followed, Stage 10 decision 19), and no
   teardown job since decision 27 (3.4 retired): the user's `make down ENV=staging` ends the sitting. What is read at this leg and nowhere before: whether `uv run` resolves the dev group on the
   runner, the deploy role's Cloud Control and Glue calls against their grants, the worker's preparation
   with no `ecr.*` endpoint (Stage 10 verification xvi), `TriggerMode`'s literal, the key's encryption
   context in the saver's and the worker's calls (Stage 10 decision 2), and Staging's `release.auto.tfvars.json`
   kept as the artifact `staging-release.auto.tfvars.json` (the `VersionId`s 3.7 records). **3.8 ran by hand first, on 2026-10-23** (Stage 8's and
   Stage 10's logs): the worker's preparation with no `ecr.*` endpoint, `TriggerMode`'s literal and the key's
   encryption context are read, and two statements gained `kms:GenerateDataKey` for the XCom encryption
   (`orchestration-v0.2.0`); `uv run` on the runner, the deploy role's calls and the artifact remain the leg's.
4. **[user] The gate** (3.5): `production-plan`, its plan passed by `lint-plan`, read beside `staging-test`'s artifacts, then
   `production-gate` by a `deployment-managers` member. Before `production-deploy`: `make up
   ENV=production ONLY=workloads-egress` by the user (§P step 4), since a Production run needs
   `workloads-egress/`; `production-deploy` reads the slice first (decision 27) and fails with that command
   while it is down. The command without `ONLY=` applies `runners/` without `BUILD=1`, and destroys
   the build runner `production-gate` runs on.
5. **[pipeline] `production-deploy`** (3.6, `awsds-deploy-prod`): the service-linked role's creation
   in the deploy role's session on Production's first `CreateWorkflow` (Stage 10 1.5's statement, 1.6's
   record), then `production/orchestration/` with the chain's schedule `ENABLED`; verification vi,
   `CI-8` diffed across the run (INT-08). **Run 2026-10-24, `v0.3.3`'s pipeline #71** (Stage 8's and Stage
   10's logs): Staging's leg `SUCCEEDED` (`v0-3-3-71`, 15 min), `staging-down` stopped at the Studio hook
   and the user's `make down ENV=staging` took Staging down; the gate at 21:31 UTC, and
   `production-deploy` created the job, the workflow and the chain, the service-linked role made in the
   deploy role's session at 21:33:58 UTC.
6. **[user] 3.7**: both `release.tf`s committed with the tag, the digest, the bundle's SHA256 and the
   Staging and Production `VersionId`s from the two legs' artifacts; the mirror pushed again. **`v0.3.3`
   recorded in PR #254 on 2026-10-24**, each `VersionId` read back by `head-object`; the mirror's push
   follows the merge.
7. **[user] 3.8**: the by-hand parity once, the sequence in Stage 8 3.8, as `awsds-infra-staging`. **Run by
   Claude first on 2026-10-23**; the parity reading now belongs to the pipeline's leg.
8. **[user + pipeline] Stage 10 6.1**: the schedule fires at 06:30 UTC with `workloads-egress/` up,
   or the cron is moved into the sitting by a commit and the pipeline applies it; the pause lever
   (`state = DISABLED`) through the slice; 3.2's deliberate break through the slice, the failure rule
   heard, the diagnosis from the APIs; 6.3's sentence in the log before the first `make down
   ENV=production`. **2026-10-24**: Production's first run `SUCCEEDED` by hand (Claude, the user's
   authorization), 6.3's sentence written from Staging's teardown, and `workloads-egress/` left up for the
   schedule's firing at 06:30 UTC on 2026-10-25. The next morning: **[Claude]** the execution the schedule
   started and its run's `RunType` (verification xxiv); §V step 1's third producer run fits there, the
   endpoints still up; then **[user]** `make down ENV=production ONLY=workloads-egress`.
9. **[Claude]** `./aws/orchestration.py` (`OR-9` on the layer), `./aws/cicd.py`, `./aws/egress.py` §6
   after `make down` in every account the sitting raised: zero burn, no NAT gateway.

## W. The governed warehouse: Stage 9's pass 6

Separable and last; nothing needs it. In a Production sitting with the hub up.

1. **[Claude⚡] `production/foundation/` applied** with 9.4's `RunTheGovernedWarehouseDdl` on the deploy
   role, planned 2026-10-23 (the alerts var-file on the command line, or the subscription is destroyed).
   **Done 2026-10-23, 21:19 UTC.**
2. **[Claude⚡] `production/warehouse/` applied** (9 to add) as `awsds-infra-prod`, by hand; the
   refusal-9 row removed from `layers.py` in the same sitting; `EXC-13`'s Production row written.
   **Done 2026-10-23, 22:07 UTC**, the re-plan `No changes`; `warehouse-compute/` plans *2 to add* (22:10).
3. **[user] `make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift`** (run by the user on
   2026-10-24, the workgroup `AVAILABLE` at 00:23 UTC):
   `warehouse-compute/` with the namespace in place, and the `redshift-serverless` endpoint in
   VPC-Workloads for a job that calls the API (9.1). The usage limit counts from zero with each
   workgroup.
4. **[Claude⚡] 9.3's SQL** through the Data API with the admin secret, the statements in the step (the theme
   `trades` and the quota 1 TB confirmed by the user on 2026-10-24):
   the `PUBLIC` revokes on the three databases, `governed`, the owner user, the schema with its quota,
   the role, the two database users, the default privileges. **Done 2026-10-24, 00:27 to 00:29 UTC** (Stage 9's log).
5. **9.5's shape** (decision 5, the datashare) and 9.5a's reading first; 9.6's pair; 9.7's INT-24 from
   a Sandbox project; 9.8's paperwork; `./aws/warehouse.py --sql` and its burn line beside `egress.py`
   §6; `make down ENV=production` before the sitting ends, the only guard that is not a setting.
   **9.5 and 9.5a are a sitting of their own**: the datashare's two sides, the producer's SQL in Production and
   the lake's registration and federated database, then the Sandbox mount for 9.7; 9.6 and 9.7 are the user's.
   **Read 2026-10-24**: 9.5 carries the command sequence, five steps across Production, Data Governance
   (Stage 9 decision 14) and Sandbox; 9.5a is settled by decision 5 (no switch); the sitting raises both
   warehouses' compute (`make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift`, then
   Sandbox's `warehouse-compute/`) and measures first whether Sandbox reads with Production's workgroup
   gone; 9.6 and 9.7 wait for a table in `trades`, which 9.4's DDL and load job create in a release after
   `v0.3.0`.
   `./aws/warehouse.py awsds-infra-prod --sql` passed on 2026-10-24, and `make down ENV=production` ended the sitting.
   9.5 to 9.7 ran on 2026-10-25 within §V step 8.

## V. The data release: v0.4.0

What v0.3.x leaves, written 2026-10-24 (the stage logs): the Glue job's governed read and the
application's table (Stage 9 8.5), the warehouse's DDL job and its load workflow (9.4, decision 15), the
model chain (Stage 10 pass 3, decisions 21 and 22), and the scheduled end-to-end (6.1). Needs §T, run
2026-10-24 with `v0.3.3` and recorded in PR #254 (3.7); PR #254 merged, and `awsds-workflows`' PR #24,
merged as `d856982c`, the template's pin since MR !9; §0.6
applied, §H step 6, the hub, GitLab and the three runners up, and Sandbox's `egress/` up. Every `make up
ENV=production` here carries `ONLY=`, or the build runner is destroyed.

1. **[user + Claude] The third producer run first** (verification xxviii's last clause): Production's
   full-table flag off in its Lake Formation console, `DT-5` read, the run, the flag on again and `DT-5`
   read, with `workloads-egress/` up (§P steps 4 and 5's commands). A commit with Production's flag off
   says an engine's flag is not needed, and Staging's leg reads through the lake's flag alone; a refusal
   says it is, and **[user]** Staging's flag goes on the same way before step 3 (`DT-5` bracketing it).
   The run adds ten rows to `curated.trades`, which the tests count from, not assume.
   **Done 2026-10-24, 22:14 to 22:29 UTC** (Stage 9's log): the run committed with Production's flag off,
   so Staging's flag stays unset; `curated.trades` at 30 rows, Production's flag on again, `DT-5` passing.
2. **[user] The legs' merge request for v0.4.0** on `awsds/app-etl`, from `examples/app-etl/` at `main`
   (the procedure of §H step 2), merged; the mirror pushed at `main` (`git push gitlab main`), since the
   legs clone the new scripts and slices (`model-chain.py`, the render's classes, the application and
   orchestration slices). The push also carries `c60ad8d6`, so `staging-down` destroys as
   `awsds-deploy-staging` for the first time (Stage 8 verification xii). `awsds/app-etl`'s `main` is the
   v0.3.x template with MR !6's and MR !7's fixes (`ff4caf1c`), both already in `examples/app-etl/`.
   **Done 2026-10-24**: the mirror at `c714c47d`; the branch `data-release`, a patch over `ff4caf1c`
   checked to give `examples/app-etl/`'s tree `495b8953`, merged at 22:25 UTC as `edff65f9`.
3. **[user] The tag `v0.4.0`**. What it reads first: `test` with `--algorithm-repository`; `test-deploy`
   creating both workflows in the `test` project and running `app-etl`, whose Glue job now writes the
   table and the training sets under the project's prefix; then the Staging leg: the render of three
   workflows and the application slice's table and job arguments (`lint-plan` on its plan), the
   orchestration slice's two chains, `staging-test` (the governed read through Staging's share as
   `awsds-staging-job-exec`, the table read back, then Staging's first training job), `staging-model`
   (Staging's first batch transform), `staging-down` (gone once the mirror carries decision 27's
   legs; Staging's `egress/` is the user's, `make up ENV=staging ONLY=egress` before the tag and `make
   down ENV=staging` after the leg).
   **Run 2026-10-24, pipeline #74** (Stage 8's log): `test` passed, and `test-deploy` created both
   workflows and ran `app-etl` to `SUCCESS`, then failed its own read of the run: the job took the last
   *"ARN:"* line of the CLI's log, now app-etl-train's, for app-etl's run (*"Workflow run not found"*).
   The fix, MR !9 (`d1ee24cb`, the template's tree `8974b06d`), reads the ARN of the workflow the run line names and moves the
   `awsds-workflows` pin to `d856982c`; `v0.4.0` is spent. **`v0.4.1`, pipeline #77**: `test-deploy`
   passed, and Staging's leg read `curated.trades` through its share (30 rows), wrote the table and trained
   Staging's first model, then the train chain failed at `evaluate`, whose template indexed the training
   task's XCom and met it as JSON text (Stage 10's log); `staging-down` took Staging to zero as the deploy
   role. The fix, MR !10 (`863f30b1`, the template's tree `e8c12563`), and the data release is
   **`v0.4.2`**, pipeline #80.
4. **[user] The gate**, as §T step 4, after `make up ENV=production ONLY=workloads-egress`. **Done
   2026-10-25 at 00:54 UTC** on `v0.4.2`'s pipeline #80, after Staging's leg passed whole (both chains,
   Staging's first training job and batch transform).
5. **[pipeline] `production-deploy`**: the application slice with the table and the load job, the
   orchestration slice with three workflows and three chains, their schedules at 06:30, 07:00 and 07:30
   UTC. **Done 2026-10-25, 00:54 to 00:57 UTC**: *"2 added, 1 changed"* and *"20 added, 1 changed"*.
6. **[Claude⚡] Production's runs**, as `awsds-infra-prod`, each followed to its end: the app-etl chain,
   then the train chain (`aws stepfunctions start-execution --state-machine-arn
   arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-<chain>`); or the schedules, if
   the sitting spans their minutes. **Done 2026-10-25** (Stage 10's log): the app-etl chain 00:58 to
   01:17 UTC (the governed read, 30 rows), the train chain 01:18 to 01:25 (Production's first model).
7. **[user] The model's registration and approval**: `production-register`, then `production-approve`
   by a `deployment-managers` member, which `production-transform` follows; then Stage 10 5.5 from
   Sandbox as the persona, `DescribeModelPackage` answering and `UpdateModelPackage` refused. **Done
   2026-10-25**: version 1 registered and approved by `awsds-deploy-prod` (01:28, 01:29 UTC), 5.3's rule
   firing, Production's transform from the approved package (30 predictions), 5.5 read by the user.
8. **[user + Claude⚡] The warehouse** (9.4 to 9.7): `make up ENV=production
   ONLY=workloads-egress,warehouse-compute GROUPS=redshift`; `production-warehouse-ddl`; the warehouse
   chain started as in step 6; 9.6's readings (the job's log: the database user and the count;
   verification xxv in `pg_user`); §W step 5's datashare, the table now existing, and 9.7 from a Sandbox
   project with Sandbox's `warehouse-compute/` up. **Done 2026-10-25** (Stage 9's log), after four grants
   the plan had not named: the deploy role's Data API follow-up (`FollowItsOwnStatements`), the job
   group's 5439 egress, and for 9.7 the access role's catalog read and Lake Formation grant and `TEMP` on
   `sandbox` (`redshift.md` §G); 9.7 read 30 rows, and again with Production's workgroup gone.
9. **[user] Verification ix**: a tag `v0.4.3` from a branch whose `GOVERNED_COLUMNS` names a column
   `curated.trades` lacks (`book`), expected to pass `test` and fail `staging-test` at the governed read,
   Production untouched; the branch deleted after, `main` unchanged. The unit tests mock the governed
   table with the list's columns and compare the query it builds (`tests/test_glue_script.py`'s `SCHEMA`
   and expected queries), so the branch moves them with the list, as a developer would; the list alone
   fails `test` first and leaves the leg's gate unmeasured. The patch, read 2026-10-24: ruff clean and
   27 tests passing. **Done 2026-10-25 on `v0.4.5`** (pipeline #87, the branch `ix-governed-drift-2`, on
   decision 27's legs): `staging-test` failed at *"lake.curated.trades lacks book"*, Production untouched;
   `v0.4.3` was cancelled before decision 27's legs, and `v0.4.4`, tagged on `main` without the drift,
   read `staging-check`'s negative and positive. The two branches' delete is the user's.
10. **[user + pipeline] Stage 10 6.1**: the schedules fire with `workloads-egress/` up, or the cron moves
    into the sitting by a commit, the mirror pushed and `production-deploy` retried; the pause lever
    through the slice; 3.2's deliberate break; 6.3's sentence before the first `make down ENV=production`.
    **Done 2026-10-25** with the endpoints up: the app-etl chain at 06:30:17 and the train chain at 07:00:36,
    started by `scheduler.amazonaws.com`, both `SUCCEEDED`, each run `ON_DEMAND`; the warehouse schedule,
    `DISABLED` through the slice at 01:15:54, silent at 07:30. Between sittings a run fails on the absent
    endpoints, so the app-etl and train schedules went `DISABLED` through the slice at 14:39 (the user's
    decision, with `orchestration-v0.2.1`): a sitting that wants the scheduled runs raises `workloads-egress/`
    and turns them on by a commit. 3.2's break waits for the user's decision (§N.0).
11. **[user] 3.7 again**: both `release.tf`s with `v0.4.2`'s tag, digest, SHA256 and `VersionId`s, the
    orchestration slices' three workflows among them; the mirror pushed. **Done 2026-10-25** in PR #255
    (Production's two slices planned `No changes` by hand), the mirror at `79651026`.
12. **[Claude]** §R, `./aws/warehouse.py awsds-infra-prod --sql` and `./aws/orchestration.py` (`OR-9` on
    three chains), then `make down ENV=production ONLY=workloads-egress,warehouse-compute`. **Done
    2026-10-25**: the user's downs of Staging, Sandbox, GitLab, the hub and, after the train chain,
    `workloads-egress/`; at 07:14 `./aws/egress.py` read 0 interface endpoints, 0 NAT and 0.000 USD/h in
    Production, Staging and Sandbox, `make status` 0.0000 USD/h with the application and orchestration slices up, and
    `orchestration.py` passed every Production check, `OR-9` on the three chains. `warehouse.py` ran without
    `--sql`: both workgroups were gone, so its database readings wait for the next warehouse sitting (§N.2);
    `EXC-13`'s database half was read from the day's Data API sessions instead (Stage 9's log).
    Staging's `make down` met Lake Formation's refusal of the application table's delete, fixed by
    `app_outputs`' infrastructure grant (Stage 9's log).

## N. The next release: what Stages 8, 9 and 10 leave

Each stage file's status cell ends with what is left on 2026-10-25; this section orders it by the sitting
that runs it. Written 2026-10-25 with the environment down. N.1 (run 2026-10-25/26 on `v0.4.6`) needs the hub, GitLab and the three
runners, then Staging's and Production's endpoints; N.2 (run 2026-10-26) the warehouses' compute; N.3 a Sandbox space;
N.4's exercises each wait for the user's word; N.5 waits on something no sitting provides. Every command
runs as the infrastructure user (`InfrastructureAccess`, the `awsds-infra-*` profile of the account it
names) unless it names the Data Scientist User or a pipeline job, and every `make up ENV=production`
carries `ONLY=`, or the build runner is destroyed.

### N.0 The steps that need nothing up

1. **[user] Stage 10 3.2, decided before the tag**: (a) recorded as answered by `v0.4.1`'s unplanted
   failure (verification vi: both failure rules fired, the diagnosis from the APIs alone); (b) recorded
   from `v0.4.5`'s planted drift (pipeline #87), if step 2 reads its rules firing; or (c) a deliberate
   break through a branch's tag, as verification ix's was, after N.1's release: a wrong job argument is
   3.2's own example, and one naming a Glue job the application slice does not declare would also answer
   Stage 10 xx's second half.
2. **[Claude] #87's failure rules**, for (b): the slice went with `make down ENV=staging` at 06:30 UTC,
   and its metrics stayed; `AWS/SNS` `NumberOfNotificationsDelivered` on `TopicName=awsds-staging-alerts`
   is read over the same window beside them:

   ```bash
   for rule in awsds-staging-wf-app-etl-failed awsds-staging-chain-app-etl-failed; do aws cloudwatch get-metric-statistics --namespace AWS/Events --metric-name TriggeredRules --dimensions Name=RuleName,Value=$rule --start-time 2026-10-25T05:55:00Z --end-time 2026-10-25T06:15:00Z --period 60 --statistics Sum --profile awsds-infra-staging --region us-west-2; done
   ```

   **Read 2026-10-25** (Stage 10's log): each rule `Sum` 1, at 06:03 and 06:04 UTC, and two notifications
   delivered in the same minutes; (b) has its reading, 3.7's proof with it. **Taken 2026-10-25, (b)**, the
   user's decision as recommended: 3.2 and 3.7 closed on #87's reading; the undeclared-job break stays an N.4
   exercise for Stage 10 xx.

3. **[Claude] Stage 9 xii's call**, written where a Staging deploy session runs, the user choosing where:
   `scripts/model-chain.py transform staging` reading Production's newest approved version before it
   serves Staging's own model, which reaches the runner with the mirror's push (N.1 step 4), or a manual
   job beside `staging-model` in the template, which rides N.1 step 5's merge request. Either runs
   `describe-model-package` and `list-model-packages` on `awsds-prod-model-app-etl` as
   `awsds-deploy-staging`, whose trust names the deploy runner's role alone (Stage 8 4.1). **Written
   2026-10-25** in `scripts/model-chain.py transform staging`: before Staging's own model is served, the
   newest approved version of Production's group is listed and described, an empty group reported and a
   refusal failing the job; the group ARN comes from `staging/foundation/`'s new output
   `registry_model_package_group_arn_prefix`, applied with the alerts var-file on 2026-10-25 (*0 added, 0
   changed*, the output written), and the script reaches the runner with the mirror's push (N.1 step 4). **Read 2026-10-25** at
   `v0.4.6`'s `staging-model` (pipeline #102): version 1 read `Approved` from Staging's deploy session, and
   Production's trail holds the `DescribeModelPackage` at 23:46:03 UTC under `awsds-deploy-staging`'s role
   id (Stage 9 xii).
4. **[Claude] Stage 8 xiv at `awsds-workflows` `d856982c` and Stage 10 xi's offline half**: the 40
   deliberate violations of 2026-10-18 run again against scratch copies of `examples/app-etl/`; the lint
   on a portal-scoped definition, on a container named by anything but an ECR URI and digest and on a
   definition over 50 KB; and `build-task-code`'s import line on a package whose module imports what the
   zip lacks. Each is expected to fail with exit 1. **Done 2026-10-25** (Stage 8's and Stage 10's logs):
   the 40 reproduced at `d856982c` and the rules since refused, 61 refusals, every control passing; xi's
   four offline readings taken, its CI half N.1 step 5's.
5. **[Claude] Stage 9 9.5's Terraform adoption**: import blocks for the share's authorization
   (Production), the consumer association, the registration and the federated database (Data
   Governance), written and planned; an object is adopted only where its plan after the import reads
   `No changes`, 9.5's three mismatches read first. **[Claude⚡]** the applies, on the user's word.
   **Written and planned 2026-10-25** (Stage 9's log): the authorization in
   `production/warehouse/datashare.tf` reads *1 to import* and no change, once `allow_writes` was left
   undeclared; the association and the federated database in `data-governance/data/warehouse-share.tf`
   read *2 to import, 1 to change*, the change the provider's five default tags on the database. The
   registration and the two LF-Tag assignments stay by hand, neither resource importable. **Applied
   2026-10-25**, 17:25 to 17:26 UTC, on the user's authorization: *1 imported* and *2 imported, 1 changed*,
   each re-planned `No changes`, the import blocks removed after (Stage 9's log).
6. **[user] Stage 9 5.4's read deny**, as the Data Scientist User through `awsds-scientist-prod`, the
   script in place since 2026-10-23; expected refused on `s3:GetObject` *"with an explicit deny in a
   resource-based policy"*, `DenyThePersonaReadsOutsideTheNamedPrefixes`. **Done 2026-10-25** (Stage 9's log),
   the wording as expected:

   ```bash
   aws s3api get-object --bucket awsds-prod-outputs --key applications/stage-09-proofs/v0/glue/producer_proof.py /dev/null --profile awsds-scientist-prod --region us-west-2
   ```

7. **[user] Stage 8 xxi's attempt half**, the waiting list's row: a test object written and deleted in
   `awsds-prod-releases` as `awsds-infra-prod`, beside the refusals xxi names. **Done 2026-10-25** (Stage 8's log).
8. **[Claude] Stage 9 rows i and iii**, filled from 2.2's and 2.4's readings in Stage 9's log. **Done
   2026-10-25.**

### N.1 The release through Staging and Production

`make hub-up`, then `make gitlab-up BUILD=1` and the tunnel ([`gitlab.md`](gitlab.md) §U). Sandbox's
`egress/` stays down until step 6 has read its negative.

1. **[user] Stage 8 1.1, the house image `default-v0.9.1`** (§H step 3), its 72-name literal passing `GM-1`
   to `GM-8` on 2026-10-25 at 07:41 UTC, after `gates-v0.5.0`; `default-v0.9.0` was spent at `pip-audit` the
   same day. **Done 2026-10-25**: pipeline #96 registered version 10, `DE-5` passing.
2. **[user] The deploy image on Terraform 1.16.6** (§H step 4; **built 2026-10-25 as `v0.3.0`**, its digest
   pinned in `production/runners/variables.tf`, the runner's replacement by `make gitlab-up BUILD=1` once the
   pin is on `main`), the laptop on it since 2026-10-25: **before steps 8
   and 10, and before any laptop apply or `make up` of a slice the pipeline reads or applies** (the application
   and orchestration slices, `staging/egress`, `production/workloads-egress`, and the `data/`, `sagemaker/`,
   `foundation/` and `workloads/` states their `terraform_remote_state` reads), since the image's 1.15.8 refuses
   a state written by 1.16.6. **Done 2026-10-25**: the deploy runner replaced at 20:40:08 UTC by the user's
   `make gitlab-up BUILD=1` on the pinned digest (Stage 8's log). No pipeline job runs Terraform since
   release F: a leg reads its role's `state_read_keys` as JSON (`terraform-changes.md` §1).
3. **[Claude] Readings with GitLab up**: `./aws/cicd.py` (`CI-1`, `CI-9`); `awsds/app-etl`'s branch list,
   verification ix's branches deleted on 2026-10-25 by the user's word; and Stage 8 xxvii's plan half, a
   read-only plan of `production/runners/` once the Amazon Linux parameter has moved past the runners'
   image, expected `No changes` (decision 25 (b)):

   ```bash
   aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text --profile awsds-infra-prod --region us-west-2
   ```

   ```bash
   ./scripts/gen-backend-hcl.py production runners && ./scripts/gen-tfvars.py production runners && AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/runners init -backend-config=backend.hcl -input=false && TF_VAR_build_runner=true AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/runners plan -input=false
   ```

4. **[user] The mirror pushed at `main`** (`git push gitlab main` from the project folder) once `main`
   carries `orchestration-v0.2.1` and the paused schedules: read at `79651026` on 2026-10-25, the mirror
   holds `production/orchestration/` on `orchestration-v0.2.0` with the app-etl and train schedules
   `ENABLED`, which `production-deploy` would apply over the pause. **Done 2026-10-25**: the mirror at
   `2d3160f1`, `origin`'s `main`, read at 22:45 UTC.
5. **[user] The template's merge request on `awsds/app-etl`** (`EXC-22`, Stage 10 xxviii), from
   `examples/app-etl/` at `main` once `workflows/app-etl.yaml` there carries
   `ProcessingOutputConfig.KmsKeyId: "{env.PROJECT_KEY_ARN}"`, by `gitlab.md`'s "The application
   template" procedure. In the same sitting, Stage 10 xi's CI half: a branch carrying N.0 step 4's
   portal-scoped definition, its branch pipeline's `test` expected red, the branch deleted after. **Done
   2026-10-25**: the merge request merged as `8d50f685` (pipelines #99 and #100 green); xi's branch
   `xi-portal-scoped`, pipeline #101's `test` red on the lint's `projeto` rule (Stage 10's log).
6. **[user] The tag**, `v0.4.6` unless `git ls-remote --tags` on `awsds/app-etl` reads it spent, with
   Sandbox's `egress/` down: Stage 8 xxiv, `test-deploy` expected to fail in seconds before `deploy`
   writes anything, *"FATAL: no sagemaker.api endpoint: is Sandbox's egress up (make up ENV=sandbox
   ONLY=egress)?"*; then `make up ENV=sandbox ONLY=egress` and the job's retry. **Done 2026-10-25**: `v0.4.6`'s pipeline
   #102; `test-deploy` failed at 22:51:36, 10 s after its start and before any write, with that wording
   (Stage 8 xxiv), Sandbox's `egress/` raised by the user and the job retried to `SUCCESS`.
7. **[Claude] After `test-deploy`** (**xix, xxiii's second half and Stage 8 iv's re-scan half read 2026-10-25 with nothing up**, on the
   `test` project's workflows of #87 and on `v0.4.5`'s image, the two stages' logs): Stage 10 xix, the domain's lineage events, twice with a delay between
   (Lesson 62); Stage 10 xxiii's second half, the `test` project's workflows' `Code` object (`aws
   mwaa-serverless get-workflow`) against the bundle's `code/<workflow>.zip`; and Stage 8 iv's re-scan
   half, **[Claude⚡]** on the user's word, `aws ecr start-image-scan` on the tag's image in
   `awsds-prod-ecr-app-etl`, scanned on push minutes before, expected refused rather than absorbed:

   ```bash
   aws datazone list-lineage-events --domain-identifier <the CI/CD variable DOMAIN_ID> --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   ```bash
   aws mwaa-serverless get-workflow --workflow-arn <the test project's workflow ARN, test-deploy's log> --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   ```bash
   aws ecr start-image-scan --repository-name awsds-prod-ecr-app-etl --image-id imageTag=<the tag>-<its short sha, build-image's log> --profile awsds-infra-prod --region us-west-2
   ```

8. **[user] `make up ENV=staging ONLY=egress`**, then `staging-gate` (decision 28). **[pipeline]**
   `staging-check`, `staging-deploy`, `staging-test` and `staging-model`, which carries Stage 9 xii's
   call if N.0 step 3 put it there. **Done 2026-10-25**: `staging-check` read the seven endpoints, both
   Staging chains `SUCCEEDED` (15 and 9 min), `staging-model` read Production's approved version 1.
9. **[Claude] Staging's readings** (**done 2026-10-25**: `OR-1` to `OR-9` passing with the slices up,
   `EXC-22`'s Staging half closed at 23:37 UTC, xii's call in Production's trail at 23:46:03): Stage 10 ix's Staging half, `OR-3` in `./aws/orchestration.py` with
   the slice up; `EXC-22`'s Staging half, the processing output under the key of `aws kms describe-key
   --key-id alias/awsds-staging-data` and no longer `aws/s3`; and Stage 9 xii, the call in the job's
   trace and as `DescribeModelPackage` in Production's trail from Staging's account, under
   `awsds-deploy-staging`'s principal id:

   ```bash
   aws s3api head-object --bucket awsds-staging-outputs --key app-etl/work/job/trades.summary.json --query '[LastModified,ServerSideEncryption,SSEKMSKeyId]' --profile awsds-infra-staging --region us-west-2
   ```

10. **[user] `make up ENV=production ONLY=workloads-egress`**, then `production-gate`. **[pipeline]**
    `production-deploy`: the application and orchestration slices on the new tag, the three schedules
    staying `DISABLED` as the slice declares them. **Done 2026-10-26**: the guard's negative at
    `production-gate` with the slice down (00:02:57 UTC), `production-deploy` on the retry at 00:09:05,
    *"0 to add, 2 to change"* on the application slice.
11. **[Claude⚡] Production's app-etl chain**, on the user's word, followed to its end; then `EXC-22`'s
    Production half, the processing output under `alias/awsds-prod-data`'s key, which closes the row with
    step 9's (**done 2026-10-26**: the chain `SUCCEEDED` at 00:25:52 UTC, `trades.summary.json` under the
    data key at 00:27:20, the row closed):

    ```bash
    aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-app-etl" --profile awsds-infra-prod --region us-west-2
    ```

    ```bash
    aws s3api head-object --bucket awsds-prod-outputs --key app-etl/work/job/trades.summary.json --query '[LastModified,ServerSideEncryption,SSEKMSKeyId]' --profile awsds-infra-prod --region us-west-2
    ```

12. **[user decides] Stage 10 3.5's substitution** (**done 2026-10-26**: the user's decision in chat, the
    schedule on by a commit and an apply at 00:30 UTC with `cron(42 0 26 10 ? 2026)`, the firing's
    execution input `"scheduledTime":"2026-10-26T00:42:00Z"`, the schedule `DISABLED` again at 00:43:55;
    Stage 10's log): a commit turns the app-etl schedule on
    (`schedule_enabled = true` in `production/orchestration/main.tf`), its cron moved into the sitting
    or kept at 06:30 UTC with `workloads-egress/` up across it, applied by **[Claude⚡]** (Recipe A) or by
    the next `production-deploy` once the mirror carries it. **[Claude]** at the firing, the execution's
    input: a timestamp says the Scheduler substitutes the placeholder, the literal
    `<aws.scheduler.scheduled-time>` says it does not. A commit turns the schedule `DISABLED` again before
    the sitting ends, since between sittings a run fails on the absent endpoints:

    ```bash
    aws stepfunctions list-executions --state-machine-arn "arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-app-etl" --max-results 1 --query 'executions[0].executionArn' --output text --profile awsds-infra-prod --region us-west-2
    ```

    ```bash
    aws stepfunctions describe-execution --execution-arn <the execution's ARN> --query input --output text --profile awsds-infra-prod --region us-west-2
    ```

13. **[user] 3.7**: the four `release.tf`s with the new tag's values, the two application slices' (the tag,
    the image digest, the bundle's SHA256) and the two orchestration slices' (the tag and each workflow's
    definition and code VersionIds, the legs' `*-release.auto.tfvars.json` artifacts), the mirror pushed
    after the merge. An orchestration slice applied by hand on a stale default rolls its workflows back
    to the recorded release (read 2026-10-26 at step 12: a plan of 4 changes until the default moved).
    **Written 2026-10-26** in PR #261, every slice planning `No changes`.
14. **Not owed: N.0 step 1 took (b).** Run only as N.4's exercise for Stage 10 xx: the break's branch and its tag, expected to stop in Staging's leg with
    Production untouched; **[Claude]** the failure rules' `TriggeredRules` and the diagnosis from
    `list-task-instances`, `get-task-instance` and the task's log group, read before any `make down
    ENV=staging`; the branch deleted after.
15. **[Claude]** §R, `./aws/orchestration.py` and `./aws/cicd.py`; **[user]** `make down ENV=staging`,
    the first after a release since `app_outputs`' infrastructure grant and so its measurement, then
    `make down ENV=production ONLY=workloads-egress`, `make down ENV=sandbox`, `make gitlab-down` and
    `make hub-down`. **Done 2026-10-26**: §R with 45 and 9 checks passing; Staging's `make down` clean at
    01:24 UTC, Sandbox's at 02:00, `make hub-down` at 02:44, 0 endpoints in Production, Staging and Sandbox (Stage 8's log).

### N.2 The warehouses

Separable from N.1, with the hub up. Each workgroup bills 1.44 USD per query-hour at 4 RPU and nothing
idle, so its `make down` is the guarantee. **Run 2026-10-26** (Stage 9's log): every step below but xxiv's
exercise, which the user deferred to a sitting of its own on N.4a's procedure; both computes down by 01:37
UTC, Production's balance 299.69.

1. **[user] The free trial's Production balance**, read in the Redshift console (Stage 9's cost row, 5b
   decision 9), 299.71 of 300.00 on 2026-10-25, the window open since the namespace's creation on 2026-10-23 and
   closing 2027-01-21 (Stage 9's log); then `make up
   ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift`.
2. **[Claude] Stage 9 xviii's last clause**, expected `DISABLED`, then `./aws/warehouse.py
   awsds-infra-prod --sql` (`WH-6`, `WH-12`, `WH-14`):

   ```bash
   aws redshift-serverless get-workgroup --workgroup-name awsds-prod-warehouse --query 'workgroup.pricePerformanceTarget' --profile awsds-infra-prod --region us-west-2
   ```

3. **[user] Stage 9 5.4's Data API negative** (verification vii's third), as the Data Scientist User;
   expected refused naming `DenyMintingARedshiftDatabaseSession`, where the absent workgroup answered
   first on 2026-10-23:

   ```bash
   aws redshift-data execute-statement --workgroup-name awsds-prod-warehouse --database warehouse --sql 'select 1' --profile awsds-scientist-prod --region us-west-2
   ```

4. **[user] `make down ENV=production ONLY=workloads-egress,warehouse-compute`**, then `make up
   ENV=sandbox ONLY=warehouse-compute`.
5. **[user] Stage 9 9.7 again**, from `eighth-experimentation`'s Query editor with the database `sandbox`
   selected (the connection opens on `dev`, where the read is refused for want of `TEMP`), the project
   role's Lake Formation grant revoked on 2026-10-25 and Production's workgroup down; 30 rows say the access
   role's grant alone serves the door:

   ```sql
   SELECT current_user, count(*), min(trade_date), max(trade_date) FROM governed_trades.trades.trades_notional;
   ```

6. **[Claude] `./aws/warehouse.py awsds-infra-sandbox-1 --sql`**, the instrument's own `EXC-13` reading
   in Sandbox, whose database half was read from the Data API's password sessions of 2026-10-25 (Stage
   9's log).
7. **[user] `make down ENV=sandbox ONLY=warehouse-compute`**; **[Claude]** §R and `./aws/warehouse.py` on
   both profiles; **[user]** the free trial's balance again, once the sitting's last half-hour interval
   has closed (Stage 9's Validation, `ComputeSeconds`), and the next day. The reading at about 01:50 on
   2026-10-26 missed 0.03 that the next reading showed.

### N.3 The Sandbox sitting: the proofs from a space and INT-09's clone

What this sitting closes: Stage 7's INT-09 clone and push (verification xi) with INT-19's notebook
surface (x), Stage 9 3.4's project-role half (v), Stage 10 2.1 (the first `deploy --targets dev` from a
space) and xxix's second half (a portal run with no overrides). Stage 9 8.1's space half waits on 6f
decision 1 (step 9). The raises and the downs are the infrastructure user's (`felipenoris+infrastructure_user@…`,
`InfrastructureAccess`, the profiles `awsds-infra-prod` and `awsds-infra-sandbox-1`), from the project
folder; the portal, the space and GitLab are the Data Scientist User's, signed in through Identity Center
in one private window, since a sign-in answered in a browser holding another user's portal session ends
that session; every reading is Claude's, as the infrastructure user. While up, at `cost-model.md`'s rates:
the hub about 0.026 USD/h, GitLab and SharedServices' twelve endpoints 0.187, Sandbox's eighteen endpoints
0.180 and the space on `ml.t3.medium` 0.050, about 0.44 USD/h, plus the runs (cents) and AWS Config's
cycle charge (0.36 to 0.87 per Sandbox `[E]` cycle, 0.21 to 0.38 per GitLab cycle).

**Read 2026-10-26 with nothing up** (the stage logs):

- Both Sandbox projects are the Data Scientist User's (`PROJECT_OWNER`): `eighth-experimentation`, the
  manifest's `dev` (domain `d-p6gthxc82ckg`), and `test-experimentation`, its `test` (`d-lfgbdrjncmsu`).
  Each project's role is a contributor and carries `awsds-sandbox-workflows`, and each Tooling environment
  carries its `kmsKeyArn`, its two Glue network connections and its security group.
- `eighth-experimentation`'s space, `default-28f1…` (the persona's, private, `ml.t3.medium`), reads
  `awsds-sandbox-dev-env` version 10 as its default image since 2026-10-25 22:55 UTC; the `test`
  project's space runs AWS's SageMaker Distribution 4.5. No app runs in either domain.
- The `dev` project holds no `app-etl` workflow, so step 7 creates two; the `test` project holds
  `app_etl_test_experimentation_app_etl` and its `_train` twin, last updated by `v0.4.6`'s `test-deploy`.
- `ReadTheStatusFromSandbox` on `awsds-prod-model-app-etl` admits `datazone_usr_role_*` of Sandbox.
- Both VPCs' flow logs are on (`awsds-prod-shared-vpc-flow-logs`, `awsds-sandbox-vpc-flow-logs`), default
  format, 600 s aggregation; GitLab's host answers at `10.30.6.245` since 2026-11-10 (`10.30.39.111`
  before; a rebuild moves it, and `terraform output private_ip` in `production/tooling/` reads it), and
  Sandbox is `10.20.0.0/16`.
- The CI/CD CLI 1.0.9, read in its code: it refuses a manifest with any `${VAR}` unset or empty, the
  `test` stage's included (`find_missing_env_vars`), and writes each `{env.VAR}` as `{{ params.VAR }}`
  with no default, so a deploy embeds no value and only a run the CLI starts fills one.

1. **[user] The raises**, in this order:

   ```bash
   make hub-up
   ```

   ```bash
   make gitlab-up RUNNERS=0
   ```

   then the tunnel ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3.4), then:

   ```bash
   make up ENV=sandbox ONLY=egress GROUPS=mwaa
   ```

   `ONLY=egress` because a plain `make up ENV=sandbox` also raises `probes/`, which this sitting does not
   use; `GROUPS=mwaa` for step 7's MWAA Serverless endpoint (`vpc-egress-v0.19.0`), and no
   other group, since no step calls Bedrock or MLflow. **[Claude]** the other sessions
   on the laptop told before the first raise; after the last, `./aws/egress.py awsds-infra-prod
   awsds-infra-sandbox-1` (SharedServices' twelve endpoints, Sandbox's eighteen), `./aws/devenv.py`
   (`DE-3` and `DE-5` with the session up) and `make status`. **Run 2026-10-26** (Stage 7's log): the hub
   and GitLab started at 04:25 to 04:27 UTC, Sandbox's egress raised without the group (added at step 7),
   30 endpoints and 0.300 USD/h, `DE-1` to `DE-6` passing; the tunnel read *Disconnected* on this laptop
   until the user connected `mbp-split-tunnel` at 04:40.

2. **[user] The persona's token in GitLab**: in the private window, through the tunnel,
   `https://gitlab.awsds.internal` → *Sign in with SAML* as the Data Scientist User; *Edit profile →
   Access tokens → Add new token*: the name `int-09`, the expiry tomorrow, the scopes `read_repository`
   and `write_repository`. GitLab shows the token once; it is typed at step 5's prompt and nowhere else,
   never into chat or a file. The same pages give the username the clone asks for, and `awsds/app-etl`
   lists the persona as Developer through `awsds/data-scientists` (Stage 8 2.1).

3. **[user] The space**: in the same private window, the portal, `eighth-experimentation` → *Compute →
   Spaces*: the JupyterLab space's image `awsds-sandbox-dev-env` version 10 (alias `0.9.1`) on
   `ml.t3.medium`, confirmed in its settings before *Start*; then *Open* and a terminal (*File → New →
   Terminal*). The space bills from its start.

4. **[user] INT-19's notebook surface** (Stage 7 x): the image's own trust, read as the release smoke test
   reads it (`gitlab/awsds/dev-env/smoke/Dockerfile`), in the terminal:

   ```bash
   G=https://gitlab.awsds.internal
   curl -sS -o /dev/null -w '%{http_code} ssl_verify=%{ssl_verify_result}\n' "$G/users/sign_in"
   GIT_TERMINAL_PROMPT=0 git ls-remote "$G/awsds/app-etl.git"
   for py in /opt/conda/bin/python "$AWSDS_PYTHON_ENV/bin/python"; do "$py" -c "import sys, urllib.request, requests; u = sys.argv[1]; print(sys.executable, urllib.request.urlopen(u, timeout=20).status, requests.get(u, timeout=20).status_code)" "$G/users/sign_in"; done
   ```

   and in a notebook cell on the house kernel (`$AWSDS_PYTHON_ENV`, `/opt/awsds/venv`), the surface the verification
   names:

   ```python
   import requests; requests.get("https://gitlab.awsds.internal/users/sign_in", timeout=20).status_code
   ```

   Expected: `200 ssl_verify=0`; the `ls-remote` stopped at the authentication wall, never at a
   certificate; `200 200` from both Pythons and `200` from the cell. **Read 2026-10-26**: as expected, the
   wall reading *"HTTP Basic: Access denied"* after an AWS credential helper's error (step 5). A certificate error is INT-19's
   failure, the image's trust; a timeout is the network's (the peering, GitLab's group on 443, `NO_PROXY`).
   **Read 2026-10-26** (Stage 7 x): `200 ssl_verify=0`, the wall, `200 200` twice, the cell `200`.

5. **[user] INT-09's clone and push** (Stage 7 xi), the token at git's password prompt, kept in memory
   for an hour by git's cache helper and never on disk. The space's git configuration names an AWS
   credential helper for every host (`--ignore-host-check`, the CodeCommit helper's option; read
   2026-10-26): it errors, a credential GitLab refuses reaches the server, and git never prompts. The
   empty `credential.helper=` resets that list before the cache helper joins it:

   ```bash
   cd ~ && git -c credential.helper= -c credential.helper='cache --timeout=3600' clone https://gitlab.awsds.internal/awsds/app-etl.git
   ```

   ```bash
   cd ~/app-etl && git -c credential.helper= -c credential.helper='cache --timeout=3600' push -o ci.skip origin HEAD:refs/heads/int-09-probe
   ```

   ```bash
   git -c credential.helper= -c credential.helper='cache --timeout=3600' push origin --delete int-09-probe
   ```

   The push creates a branch on `main`'s commit, no new object, and `ci.skip` keeps GitLab from queueing
   a pipeline that no runner would take with `RUNNERS=0`. **[Claude]** the path, about 15 minutes after
   the clone (the logs aggregate over 600 s, and an early empty answer is no answer, Lesson 62). **Done
   2026-10-26** (Stage 7 xi): the clone at 05:04 UTC, the branch pushed and deleted, the flows from
   `10.20.56.248` accepted and the proxy log silent on GitLab. The reading's shape: accepted
   flows from a `10.20.x` address to GitLab's address on 443 (`10.30.39.111` that day) in SharedServices'
   log, the space's own address and no proxy between, since `NO_PROXY` names `.awsds.internal`:

   ```bash
   aws logs filter-log-events --log-group-name awsds-prod-shared-vpc-flow-logs --start-time <the clone's minute, epoch ms> --filter-pattern '[version, account, eni, srcaddr="10.20.*", dstaddr="<GitLab's address>", srcport, dstport="443", protocol, packets, bytes, start, end, action, status]' --profile awsds-infra-prod --region us-west-2
   ```

6. **[user] Stage 9 3.4's project-role half** (v), in the terminal with no `--profile`, so the project
   role answers. Production's account id is typed, never written into a file; on the laptop,
   `aws configure get sso_account_id --profile awsds-infra-prod` prints it:

   ```bash
   export PROD=<Production's account id>
   GROUP="arn:aws:sagemaker:us-west-2:${PROD}:model-package-group/awsds-prod-model-app-etl"
   aws sagemaker describe-model-package-group --model-package-group-name "$GROUP" --region us-west-2
   ```

   ```bash
   aws sagemaker create-model-package --model-package-group-name "$GROUP" --model-package-description probe --inference-specification "{\"Containers\":[{\"Image\":\"${PROD}.dkr.ecr.us-west-2.amazonaws.com/awsds-prod-ecr-app-etl:v0.2.1\"}],\"SupportedContentTypes\":[\"text/csv\"],\"SupportedResponseMIMETypes\":[\"text/csv\"]}" --region us-west-2
   ```

   Expected: the read answers (the group `Completed`), and the write is refused, the wording recorded
   whichever layer answers first (Lesson 20); the persona's laptop half read *"because no resource-based
   policy allows the sagemaker:CreateModelPackage action"* on 2026-10-23. **[Claude]** both calls in
   Production's trail under `datazone_usr_role_avhvbqn37ty7m8_…`, the read with no error and the write's
   `errorMessage`. **Done 2026-10-26** (Stage 9 v): `DescribeModelPackageGroup` at 05:09:37 UTC in both
   trails, `CreateModelPackage` refused at 05:09:45 with the persona's wording, in Sandbox's trail alone, both
   through Sandbox's `sagemaker.api` endpoint.

7. **[user] Stage 10 2.1**, the first `deploy --targets dev` from a space, as the project role, in
   `~/app-etl` (step 5's clone, at `main`). The values the manifest reads ([`sagemaker-application.md`](sagemaker-application.md)
   §M): the project's own from its Tooling environment by the package's in-space script
   ([`serverless-workflows.md`](serverless-workflows.md) §T), the image from the release `v0.4.6`
   records (`production/app/app-etl/release.tf`), and placeholders for the four names neither the `dev`
   deploy nor `app-etl`'s run reads:

   ```bash
   git clone --depth 1 https://github.com/felipenoris/awsds-workflows /tmp/awsds-workflows
   /opt/conda/bin/python /tmp/awsds-workflows/scripts/space_values.py > /tmp/space_values.json
   eval "$(/opt/conda/bin/python -c 'import json; v = json.load(open("/tmp/space_values.json")); k = "arn:aws:kms:%s:%s:key/%s" % (v["REGION"], v["ACCOUNT_ID"], v["PROJECT_KEY_ID"]); print("\n".join("export %s=%s" % p for p in (("DOMAIN_ID", v["DOMAIN_ID"]), ("DOMAIN_REGION", v["REGION"]), ("SUBNET_AZ1", v["SUBNET_AZ1"]), ("SUBNET_AZ2", v["SUBNET_AZ2"]), ("DEV_PROJECT_SG", v["PROJECT_SG"]), ("DEV_PROJECT_KEY_ARN", k))))')"
   export DEV_PROJECT_NAME=eighth-experimentation TEST_PROJECT_NAME=test-experimentation
   export TEST_PROJECT_SG=unused-by-dev TEST_PROJECT_KEY_ARN=unused-by-dev TRAINING_IMAGE_URI=unused-by-app-etl
   export JOB_IMAGE_URI="${PROD}.dkr.ecr.us-west-2.amazonaws.com/awsds-prod-ecr-app-etl@sha256:ba8d41bf08bebee084b38e7df9b8efa28e6fcccaf9865e0591fdec7d0462f98d"
   ```

   The MWAA Serverless API's only name, `airflow-serverless.<region>.api.aws`, is refused by the compute
   plane's proxy, so the session needs the `mwaa` group's endpoint (step 1) and the name in its
   `NO_PROXY` until the house image carries it (`getent hosts` answers a `10.20.x` address):

   ```bash
   export NO_PROXY="$NO_PROXY,airflow-serverless.us-west-2.api.aws" no_proxy="$no_proxy,airflow-serverless.us-west-2.api.aws"
   ```

   Then the worker's packages, as `build-task-code` builds them, the deploy, and one run of `app-etl` (the
   train workflow trains on `ml.m5.large` and is not 2.1's). The CLI is the house image's, by its path:
   the SageMaker Distribution's own, 1.0.8, comes first on `PATH` and refuses the manifest's `code` field.
   The CLI 1.0.9 looks the domain up by name with `ListDomains`, which DataZone refuses to a project's role,
   so each command answers that lookup with the manifest's domain id, as the deploy role's `ListDomains`
   answers in the pipeline:

   ```bash
   for w in app-etl app-etl-train; do python3 -m zipfile -c "code/$w.zip" code/app_etl_tasks.py; done
   ```

   ```bash
   "$AWSDS_PYTHON_ENV/bin/python" -c 'import os, sys, smus_cicd.helpers.datazone as dz; dz.get_domain_id_by_name = lambda name, region: os.environ["DOMAIN_ID"]; from smus_cicd.cli import app; sys.argv[0] = "aws-smus-cicd-cli"; app()' deploy --manifest manifest.yaml --targets dev --skip-validation --no-events
   ```

   ```bash
   "$AWSDS_PYTHON_ENV/bin/python" -c 'import os, sys, smus_cicd.helpers.datazone as dz; dz.get_domain_id_by_name = lambda name, region: os.environ["DOMAIN_ID"]; from smus_cicd.cli import app; sys.argv[0] = "aws-smus-cicd-cli"; app()' run --manifest manifest.yaml --targets dev --workflow app-etl
   ```

   The deploy creates both workflows at their first of 50 versions; a line saying the network or the
   key was omitted would be the non-member's quiet failure (`sagemaker-application.md` §D), not expected
   for the project's own role. `run` prints the run id and returns. **[Claude]** 2.1's reads: both
   workflows `READY` under the project key, each definition object identical to the resolved
   `shared/app-etl/workflows/*.yaml`, the six tags, the `Code` object under `shared/operatorFiles/`
   against its zip, and the two log groups under `/aws/mwaa-serverless/`, with no retention; then the run
   to its end (`get-workflow-run`, `list-task-instances`): the Glue job `app-etl-avhvbqn37ty7m8` over the
   inbox the deploy synced, the processing job on the release's image, the report under
   `shared/app-etl/outbox/`. The run costs cents: two G.1X workers for minutes, about 15 minutes of
   `ml.t3.medium`, worker tasks at 0.088 USD per task-hour. **Done 2026-10-26** (Stage 10's log): the three
   findings above met in that order, the endpoint applied at 05:41:56 UTC; the deploy created both workflows
   at 05:54, and from 05:55:41 the run reached `SUCCESS` at 06:07:19 UTC (11 min 34 s), its four tasks `SUCCESS`: the Glue job `app-etl-avhvbqn37ty7m8` over the synced inbox (66 s, two G.1X workers), the processing job `app-etl-20261026T055826` on the release's image by digest (`ml.t3.medium`, network-isolated, 5 min 21 s), and the report under `shared/app-etl/outbox/` (10 rows, `notional` 49,850.5), both outputs under the project key.

8. **[user] Stage 10 xxix's second half**: in the portal, `test-experimentation`'s *Workflows* page,
   `app_etl_test_experimentation_app_etl` → *Run*, with no parameter, and nothing saved (a save replaces
   the CLI's definition whole, Lesson 60). **[Claude]** the run as the infrastructure user:
   `list-workflow-runs` (its `RunType`), `get-workflow-run`, `list-task-instances` and the first task's log
   in the workflow's `/aws/mwaa-serverless/` group. `transform` names `{{ params.SUBNET_AZ1 }}` in its
   connections, so the run is expected to stop there, at Airflow's template or at Glue's connection, with
   the wording the verification records; the processing task's image is a parameter too. A worker minute.
   **Done 2026-10-26**: run at 05:32:19 UTC, failed at 05:34:25 at the DAG's template, *"'dict object' has no
   attribute 'SUBNET_AZ1'"*, no task instance.

9. **[user] Stage 9 8.1's space half, only once 6f step 11's subscription is approved** (decision 1, taken
   2026-10-26 as (b), the pilot in PR #270): the project's query editor answering `SELECT count(*) FROM
   curated.trades` and refusing an `INSERT` with Lake Formation's wording. The project role holds no Lake
   Formation grant on the lake, Sandbox's tag re-grants naming the Data Scientist User's set (Stage 9's log,
   2026-10-25), so before the subscription the `SELECT` reads a refusal, as 6g 2.4's read does, and the step
   stays owed. **Done 2026-10-30 from the portal instead** (N.8.1 step 3, Stage 9's log): 30 rows read through
   the subscription, the `INSERT` refused by Lake Formation at the vend.

10. **The downs**: **[user]** the token revoked (*Access tokens → Revoke*) and `git credential-cache exit`
    in the terminal; every portal tab closed first, since an open project page starts the space's app
    again and an app the portal is starting refuses the hook's delete (Stage 9's log of 2026-10-26); then:

    ```bash
    make down ENV=sandbox
    ```

    which deletes the Studio apps before it destroys `egress/` (the space and its volume stay), then
    `make gitlab-down`, the tunnel down, `make hub-down`. **[Claude]** §R on the three profiles,
    `make status`, and each step's entry in its stage's log: Stage 7's for x and xi, Stage 9's for 3.4,
    Stage 10's for 2.1 and xxix. **Done 2026-10-26** (Stage 7's log): GitLab stopped at 06:11:15 UTC; the
    hook deleted the three apps at 06:10, and the open portal tabs started both projects' apps again at
    06:13; the first `make hub-down` left no `StopInstances` in the trail. With every tab closed the user
    ran both downs again: the proxy and the WireGuard host stopped at 06:20:48 to 06:20:51, the hook's
    `DeleteApp` refused eight times on the app still `PendingCheckout` until 06:25:04, both apps deleted at
    06:26:10 and 06:26:12; §R read no endpoint, no NAT and 0.000 USD/h in Production, Staging and Sandbox at 06:30, and
    `make status` 0.0000 USD/h.

### N.4 The deliberate exercises, each the user's decision

Each costs minutes of a sitting and leaves a recorded reading; none holds up another.

| Exercise | Sitting | The act | The reading |
|---|---|---|---|
| Stage 8 xv | N.8.2 step 12b, on `v0.4.7` or later | the proxy host stopped alone, `staging-check` retried, the proxy started again and the job retried | the job's own check failing in about 20 s, *"no answer through the proxy"*, which the template's check gives only since the fix of 2026-10-28 (12b) |
| Stage 8 xxviii's active half | N.1 | an `AssumeRole` of a deploy role through `sts.amazonaws.com`: a manual job on the deploy runner, or xvi's 15 s trust widening | `us-east-1`'s trail and, for the widened principal, whether the misuse rule fires; a regional assumption beside it reads 4.6's transformed message |
| Stage 9 xxiv | a warehouse sitting (N.2's raises, both computes) | N.4a: the revoke by SQL, the two adopted slices' plans read, the re-grant by SQL and their applies. **Done 2026-10-26** (Stage 9's log) | the Lake Formation rows the revoke leaves, whether the register notices, and what each adopted resource's plan reads; INT-24's door shut until the re-grant |
| Stage 10 xx's second half | N.8.2 step 12a, Staging | a branch's tag whose `GlueJobOperator` names a Glue job the application slice does not declare | the task failing on its `GetJob`, which the workflow's role is refused, before any `CreateJob`, no job created, the two failure rules firing once more |
| Stage 10's network negative (1.2) | N.1, Staging | **[Claude⚡]** a workflow created by hand with no `NetworkConfiguration`, run once and deleted. **Done 2026-10-26** (Stage 10's log) | the worker's address in the CloudTrail record of its first AWS call, beside a configured run's private address: `10.1.11.134` through `airflow-serverless.amazonaws.com` against `10.50.x` through `vpce-…` |

### N.4a Stage 9 xxiv on the adopted datashare: the producer-side revoke

**Run 2026-10-26** (Stage 9's log). The steps below are the measured procedure, for a second run or for a
revoke that happens by accident. The authorization (`production/warehouse/datashare.tf`), the association and
the federated database (`data-governance/data/warehouse-share.tf`) are Terraform's since 2026-10-25, so a
re-grant by command would leave both states drifted (Lesson 35). The registration and the two LF-Tag
assignments stay by hand (`AWS_STATE.md`'s registers). The question (Stage 9 xxiv): does a producer-side
revoke leave the Lake Formation rows behind, as AWS's page says (*"the associated permissions and objects in
Lake Formation are not automatically deleted"*), and does the register notice. It does leave them, and only
`WH-16`, written after the run, notices. `<ARN>` is the datashare's,
`arn:aws:redshift:us-west-2:<Production>:datashare:<namespace id>/trades_lf`. Each `[Claude⚡]` act is on the
user's word. The sitting is a warehouse sitting with the hub up, since a spoke's `make up` refuses while the
proxy is stopped and the downs need no hub: `make up ENV=production ONLY=workloads-egress,warehouse-compute
GROUPS=redshift` and `make up ENV=sandbox ONLY=warehouse-compute`, at 1.44 USD per query-hour per workgroup.
`data-governance/data/` is planned from a tree that carries every change applied to the slice (Lesson 79):
on 2026-10-26 `main` lacked the 6f pilot's applied seats and grants, and its plan reverted them.

1. **The before-reading**, kept for the diff:
   - **[user]** the free trial's Production balance in the Redshift console;
   - **[Claude]** as `awsds-infra-prod`: `aws redshift describe-data-shares --data-share-arn <ARN>`, the
     consumer `DataCatalog/<Data Governance>` `AUTHORIZED` and the lake's catalog ARN `ACTIVE`; through the
     Data API as the namespace's admin in `governed` (9.3's door), `SELECT * FROM svv_datashare_consumers;`;
     `./aws/warehouse.py awsds-infra-prod --sql`, `WH-16` passing and `WH-12` counting the `ds:` pair;
   - **[Claude]** as `awsds-infra-data`: the same `describe-data-shares`; `aws lakeformation describe-resource
     --resource-arn <ARN>` for the registration, which `list-resources` does not list; `aws glue get-database
     --name governed_trades` and `get-tables --database-name governed_trades`, the table
     `trades.trades_notional`; `aws lakeformation list-permissions` on the database and on that table, every
     `NextToken` followed; `get-resource-lf-tags` on both; `./aws/datalake.py awsds-infra-data`;
   - **[Claude]** as `awsds-infra-sandbox-1`: `list-permissions` on Data Governance's database and table, the
     access role's grants;
   - **[Claude]** the two slices planning `No changes`, `production/warehouse/` as `awsds-infra-prod` and
     `data-governance/data/` as `awsds-infra-data` (Recipe A, read-only);
   - **[user] the positive control**: 9.7's query from `eighth-experimentation`'s Query editor with the
     database **`sandbox`** selected, 30 rows. The project's connection opens the editor on `dev`, where the
     read is refused for want of `TEMP` (`redshift.md` §G). The refusal after step 2 means
     something only beside this read.
2. **[Claude⚡] The revoke**, one statement through the Data API as the admin in `governed`: `REVOKE USAGE
   ON DATASHARE trades_lf FROM ACCOUNT '<Data Governance>' VIA DATA CATALOG;`, then `SELECT * FROM
   sys_datashare_change_log ORDER BY record_time DESC LIMIT 5;` for the revoke's row and
   `svv_datashare_consumers` for the consumer's absence.
3. **The readings after the revoke**:
   - **[Claude]** step 1's commands again. Measured 2026-10-26: `describe-data-shares` answers
     `InvalidDataShareFault` in both accounts; the federated table reads *"No glue catalog datashare is
     found"* and its LF-Tags *"Entity Not Found"*; the registration, the database, its grants and LF-Tag, and
     Sandbox's grants stay; `WH-16` fails and every other check passes;
   - **[user]** the same 9.7 query, `sandbox` selected. It is refused by Glue with that wording, which shuts
     INT-24's door.
4. **[Claude] The plans after the revoke**, read and never applied:
   - `production/warehouse/` reads *1 to add*, the authorization gone from the read;
   - `data-governance/data/` fails with *"Iteration over null value"* at `warehouse-share.tf`. The data
     source lists null when the account sees no share, so no plan of the lake's slice runs until step 5's two
     applies.
5. **[Claude⚡] The re-grant**, three acts in this order, each on the user's word:
   1. By SQL as the admin, `GRANT USAGE ON DATASHARE trades_lf TO ACCOUNT '<Data Governance>' VIA DATA
      CATALOG;`. The consumer comes back `PENDING_AUTHORIZATION`, and Data Governance does not see the share
      yet.
   2. `production/warehouse/`'s plan, *1 to add*, the authorization; its apply, then `No changes`. The
      consumer reads `AUTHORIZED`, and the share is `AVAILABLE` to Data Governance.
   3. `data-governance/data/`'s plan, *1 to add*, the association. Any line on another resource of the slice
      stops the step. Then its apply, and `No changes`. If the plan instead replaces the federated database,
      the new object owes Recipe D's read-back for `IAM_ALLOWED_PRINCIPALS`, the two LF-Tags by hand (9.5
      step 3) and `AWS_STATE.md`'s two registers. On 2026-10-26 the database survived and owed nothing.

   No `authorize-data-share` or `associate-data-share-consumer` by command: the states would drift.
6. **The restored read**:
   - **[user]** 9.7 again, `sandbox` selected, 30 rows; the first read after the re-grant took 26 s. Sandbox's
     consumer database `governed_trades` is re-created from the ARN only if its mapping broke (9.5 step 5);
   - **[Claude]** step 1's readings, `WH-16` passing, then `data-governance/data/README.md`'s rows read
     against what survived, and the log entry.
7. **The downs**:
   - **[user]** `make down ENV=production ONLY=workloads-egress,warehouse-compute`, and, with the Query editor
     closed, `make down ENV=sandbox ONLY=warehouse-compute`;
   - **[Claude]** §R;
   - **[user]** the free trial's balance, read after the last half-hour interval has closed and again the
     next day. A reading twenty minutes after the end of 2026-10-26's early sitting missed 0.03 that the next
     reading showed.

### N.5 The items that wait on something else

Stages 8, 9 and 10 closed on 2026-11-23 (N.6 item 12), and what they left waiting moved here, each stage
file's row pointing at the bullet that holds it.

- **An application whose chain consumes another's marker**: Stage 10's chain order (3.5, 3.6) and xxv
  (decision 18). `<env>/chains/` takes it as an entry of its `applications` and `chains` maps; the split of
  `staging/orchestration/` per application (Stage 8 decision 27) retired with that slice (Stage 19 item 31).
  R2 deployed `app-ml`, `app-genai` and `app-dbt` beside `app-etl` in both targets on 2026-11-23, and each
  chain starts from its own schedule (`production/chains/main.tf`): none consumes another application's
  marker, so the order and xxv stay unexercised.
- **A `monitoring` endpoint** as the positive control: Stage 10 xvi's metrics clause.
- **S3 data events** (Stage 11): Stage 8 xx's writing identity.
- **A workflow's 50th version**: Stage 8 xxiii, read
  2026-10-26 at 12 for the `test` project's `app-etl` and 6 for its `_train` twin. No release deploys
  to that project since Stage 19 decision 19 (c), so its count stands; the question passes to the `dev`
  project's workflows, a version per deploy from a space, and from release F to each deployment
  project's, a version per release.
- **A blueprint reconciliation**: Stage 8 vii's third half, answered 2026-12-04 (Stage 8's log): the
  reconciliations' `UpdateDomain` on the three `EXC-26` `Tooling` domains, 2026-11-22 on `app-etl-dev`'s and
  2026-11-24 on the other two, carried both app settings blocks with no `CustomImages`, and each domain
  still reads the version-less entry on both app types (`SUP-168`).
- **An Amazon Linux release while the runners are up**: Stage 8 xxvii's plan half, a plan of
  `production/runners/` after the release (decision 25 (b)). Runners created on the current image planned
  `No changes` on 2026-11-15 (Stage 19's log).
- **A misuse rule firing**: Stage 8 4.6's message through the rule's input transformer
  (`deploy-role-v0.3.0`), unread since 2026-10-13.
- **A Deployment Manager's read in a trail window**: Stage 10 decision 11's `GetTaskInstance`, absent from
  the window of 2026-10-26, and `GetWorkflowRun` on a workflow the CI/CD CLI made, encrypted under the
  deployment project's key (`terraform-live/production/data/README.md`). The reads of 2026-10-26 and
  2026-11-15 were on release T's workflows.
- **No step provokes them yet**: Stage 8 xxvii's retry (an apply that creates a role and its host
  together); Stage 9 vi's cancel (no table past 10 GB), ix's `VPC-Workloads` branch and off-endpoint
  refusal, xv's deploy- and execution-role halves, xxiii's `CreateCluster` half of
  `DenyRedshiftProvisionedClusters` (its managed workgroup read at 128 RPU on 2026-12-04, Stage 21 8.15), xxvii's cancel (no statement past 300 s) and xxviii's commit
  without `glue:UpdateTable`; Stage 10 xviii and xxviii's inbox marker (no task writes one). A workflow runs
  as its deployment project's role since Stage 19 item 31, which left no `awsds-<env>-wf-*` role in any
  slice, so xv's execution-role half and Stage 10 xviii read the project role.

### N.6 The order of what is left, read 2026-11-20

Read on 2026-11-18 against the stage files and their logs, with nothing up, after Stage 20's 8.4 applies
and the day's log review, whose pull requests are #320 (the records), #321 (the scripts taught a second
application), #322 (6d 2.7's step 3) and #323 (the warehouse switches); read again on 2026-11-20 with
nothing up, when the user asked for the most steps with the least environment in each sitting. Each
sitting starts on the user's word, since it is metered, and raises only what its blocks call: what needs
nothing up runs before it, a sitting that needs no GitLab raises none, and an application reaches a
Sandbox space as a tar built on the laptop (Stage 20 step 2.0), never through GitLab. The steps are
grouped by what they raise. Every Sandbox step that needs no GitLab is on one of five Sandbox days, N.9's
three and N.10's two, which also hold the passes no sitting held: Stage 17's 2.3 to 5, Stage 20's pass 5
and Stage 21's pass 5. Every step that needs GitLab is on one of two release sittings, N.11's R1 and R2,
where release G, N.8.3 and each application's first release had a sitting of their own. The order is the
dependencies', and N.12 holds its calendar; the waiting list's "Sittings with the environment up" says what each
closes, and its Dates bound items 4, 5, 9 and 10. Read again on 2026-11-22 with nothing up, after R1 and
N.9's day 2: items 4 and 5 ran, item 7's day 2 ran, and R2 carries `app-dbt`'s first release. Items 1 to 12
are done by 2026-11-23 and item 13 is N.5's; the order of what is left from that date, Stages 11 to 15 aside,
is N.12.1's.

1. **With nothing up, done 2026-11-17.** Release G's step 3, `production/studio/`, applied at 13:11 UTC on
   the user's word naming it, from the plan saved at 05:06 UTC from `main` at `80e996f5` (2 added, 2
   destroyed), and re-planned `No changes` (N.8.5 step 3); under a blanket authorization the app's
   classifier had refused it the same day (*Production Deploy*). The five slices item 31 applied re-plan
   `No changes` from the same tree, so the Lesson 79 window is closed, and Stage 19's step 8 read the same
   day (xvii, xxv). The day's pull request writes Stage 17's 9.1 to 9.4 and 10.1 to 10.3 (the preflights,
   `examples/app-ml/` and `examples/app-genai/`; the lint's rules are
   [`awsds-workflows` pull request #26](https://github.com/felipenoris/awsds-workflows/pull/26)), 9.5's
   target slices with `TM-33`, and Stage 20's pass 1 (`examples/app-dbt/` and [`catalog.md`](catalog.md))
   and its 4.1 to 4.3 (the modules' tags, the callers' pins, the battery's rows); its plans came from
   worktrees and are taken again from `main` (Lesson 79).
2. **With nothing up, the user's acts**, each a waiting-list row. Done 2026-11-17: that pull request
   (#313) and `awsds-workflows` pull request #26 merged at 15:48 UTC, the new applications' pins moved to
   the merge, `37cb5a6`; and each apply by name, from `main` at `13581cd0`, from 16:00 to 16:12 UTC:
   `production/registry` first, since `identity/sso` names its repository, then Stage 20 4.4's five slices
   with the battery's Phase 4b (53 as expected), then the rest of 9.5's target slices, both `studio/`
   slices taking the two changes in one apply (Lesson 69), each re-planned `No changes`; and `TM-33`
   accepted, on the condition that the path is AWS's, read the same day. The decisions a sitting reads
   were taken on 2026-11-17 on the open-decisions review's cards (pull request #317): Stage 19 decisions
   28 and 15, Stage 20 decisions 9 and 11, 6h decisions 3 and 8, and 6d decision 16 (a), under which a
   project created before 6d's step 2.7 applies the profile takes that step's path for living projects.
   6d 2.7's steps 2 to 5 were done on 2026-11-18 (step 4's *Update project* retiring no `Tooling` domain,
   `SUP-380`; step 5's `throwaway-6d` read, *Workflows* opening on the blueprint's domain alone, then
   deleted). The three application projects were created on 2026-11-19 and their `sandbox/workflows/`
   lines applied the same night on the user's word (`3 added`, re-planned `No changes`), and the user added
   their contributors, the bundle role and Sandbox's `InfrastructureAccess` (9.6, 10.4, Stage 20 2.0).
   Stage 20 2.0's archive and tar were built on 2026-11-19 from `main` at `103b4acc`, pull request #320's
   merge, and checked, which closes 2.0 before sitting A (item 4). Stage 20 8.3's `DataLake` environments
   `deploy-staging-app-dbt` and `deploy-production-app-dbt` were created on 2026-11-19 at 02:23 and 02:27
   UTC on the user's word, both `ACTIVE` with the database `app_dbt` and its source, and `staging/studio/`'s
   `product_databases` line applied at 02:27 from 8.3's branch, re-planned `No changes` (8.4).
   The rest of the Sandbox slices that read `app-ml-dev`'s and `app-genai-dev`'s roles (9.5's pairs but the
   training pair, `sandbox/bedrock/`, `sandbox/ml/`), `EXC-11`'s share and the interactive OU's SCP admitting
   Nova Lite were applied on 2026-11-19 from `main` after pull request #326, the SCP by the orchestrating
   session with the battery's `ou` phase (54 as expected). Nova Lite was enabled in projects the same day
   (10.4). Left: the training pair in sitting B (item 7). Stage 20's decisions 14 to
   17 were taken on 2026-11-18 and their changes written, `app-dbt` pinned to `awsds-workflows` `4613ddc`.
   Stage 20 8.4's applies of the four `[P]` slices its pass 8 wrote ran on 2026-11-18, closing their
   Lesson 69 window. 6d 2.7's acts need nothing metered; its step 3's code was written and planned on
   2026-11-18 on [pull request #322](https://github.com/felipenoris/AWS-DataScience/pull/322) (`1 to change`), applied on the user's word at 18:45 UTC the same day, after step 2's acts;
   *Workflows* opened after it, and the user merged it at 19:13 UTC.
3. **With nothing up, now**, each a waiting-list row:
   - [Claude⚡] 6d decision 6's apply of `production/networking/` ran at 19:21 UTC on 2026-11-20 from a
     tree equal to `30855d92`'s, on the user's word: the portal's name in the proxy's allow-list parameter,
     *"Apply complete! Resources: 0 added, 1 changed, 0 destroyed."*, version 12, the re-plan `No changes`.
     The name reaches Squid at the association's first run with the proxy up, and only day 1's `PX-3` on
     the host proves the render (`SUP-071`).
   - [Claude⚡] Stage 17 decision 7's statements for endpoint configurations, endpoints and pipelines in
     `sandbox/ml/` ran at 19:40 UTC on 2026-11-20 from `main` at `78dc4397`, on the user's word, *"Apply
     complete! Resources: 0 added, 1 changed, 0 destroyed."*, the re-plan `No changes`: N.9's day 3 (pass
     5's pipeline) and N.10's day 1 (pass 4's endpoint) wait on nothing of it.
   - [user] Stage 19 4.12's membership: the Governance Manager added to `deploy-production` by the
     project's owner with the designation `subscription-approver`, then xxvi's portal half. Neither needs
     release G; the request and the approval do (item 6).
   - [user] Stage 20 2.1 before N.9's day 1; Stage 17 0.9 before day 2 and `app-ml-dev`'s MLflow App
     before day 3; 6d 1.1 and 1.2, and 7.6's second identity in a browser profile of its own; N.10.1's
     acts; 6g 2.4, read from the query editor with no space on 2026-11-22 (6g's log).
4. **N.9's day 1** (N.9.3), `make hub-up` and `make up ENV=sandbox GROUPS=mwaa`, no GitLab: 6d's block
   and Stage 20's sitting A, passes 2 and 3 and 4.5, after Stage 20 2.1 and before 2026-12-18, when dbt
   Core 1.11's critical support ends. **Ran 2026-11-21**: sitting A whole and 6d to 7.6; 6d's remainder
   rides N.9's day 3 (item 7).
5. **R1** (N.11.1), after the admin secret's first rotation in Production, scheduled 2026-11-22 01:59:59
   UTC, and before 2026-12-17, when the newest GitLab backup leaves the bucket: release G (N.8.5 steps 4
   and 5), N.8.3's reading of the rotation on a Production raise of its own after the leg, a backup, the
   local user's password, 6d 2.7's step 7, the three application projects in GitLab, and pull request
   #321 merged after Production's leg. `app-dbt`'s first release joins it once N.9's day 1 has run and
   Stage 20's 8.5 and 8.6 are done; otherwise R2 carries it. **Ran 2026-11-22**, beside N.9's day 2 (the
   logs of Stages 8, 12 and 19): release G's `v0.6.0` through both targets, Production's `publish` creating
   the data product `anph2bq7uigqa8` and its listing `dr8t27tte8ezdc`; N.8.3's reading, which closed
   `EXC-13`'s Production half; the backup, which leaves the bucket on 2026-12-23; 6d 2.7's step 7; the
   three projects. Its steps 6 and 7 did not run, the user's choice, so R2 carries `app-dbt`'s first
   release, #321 merged before it and the mirror pushed at its opening (item 10). Its merge requests and
   tags reached GitLab with the local user's password rotation unconfirmed; the user answered on
   2026-11-22 that the admin user's password was changed in that sitting (Stage 19's log).
6. **With nothing up, now**: [user] Stage 19's xxvi portal half, then 4.12's request by
   `eighth-experimentation` and Stage 20 5.0's by `app-dbt-dev`, both on release G's listing, each
   approved by the Governance Manager; [Claude] each fulfilment read on both sides, then Stage 20 5.1's
   model, its archive and its tar. Since R1 carried no `app-dbt` bundle, 5.0 waits on none: pass 5's table
   asset leaves `app-dbt-dev` before R2's `app-dbt` tag (Stage 20 8.6). Both
   subscriptions stay until N.10's day 2 ends, since both of its days read through them. **Run 2026-11-22**
   with nothing up: the requests `6gtjmvdzma9n9s` at 08:27:36 UTC and `6oy7kvmszacaa8` at 08:28:16 UTC;
   xxvi's portal half from 13:35 to 13:50 UTC, yes; the Governance Manager's approvals at 14:04:10 and
   14:05:14 UTC, each fulfilment `COMPLETED` within 61 s and read on both sides (Stage 19's and Stage 20's
   logs). Stage 20 5.1's model, its archive and its tar the same afternoon, the model on a branch no tag
   carries (Stage 20's log); 4.12's consumer read from the query editor at 14:56:17 UTC, and xxiv read
   (Stage 19's log). Both subscriptions revoked 2026-11-23 at 02:18:14 and 02:20:52 UTC, at N.10's day 2's
   end, 5.0's link before any import made it an asset (Stage 19's and Stage 20's logs).
7. **N.9's days 2 and 3** (N.9.4, N.9.5), no GitLab: Stage 17's sitting B with 2.3 to 3.2 and pass 7 on
   day 2, `GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent`; Stage 17's sitting C and its pass 5 on day 3,
   from which the user took 6e 6.4's window on 2026-11-22, owed to a later sitting. **Day 2 ran 2026-11-21 and 22** (Stage 17's log), and left 6d's remainder and
   verification xxiv's `Retrieve` to day 3, which raises `GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent`.
   **Day 3 ran 2026-11-22** (Stage 17's log): sitting C's 9.6, 10.4's readings 1 to 5, pass 5 and xxiv's
   `Retrieve`. 10.4's reading 6, left to ride with 6e 6.4's window, is moot since 2026-12-04, the user's
   word (Stage 17 10.4 step 6); Stage 17's pass 4 and 6d's remainder wait for a later sitting, each the
   user's choice. That sitting raises `GROUPS=bedrock-base,sagemaker-runtime` (N.12.2).
   Day 3 depends on no other sitting, and its prerequisites, `app-ml-dev`'s MLflow App, `app-genai-dev`'s Nova
   Lite profile and the two tars, were done 2026-11-22 (N.12.5).
8. **With nothing up, after N.9's day 3**: Stage 17 10.5, the exception and the application's names in
   the targets, once 10.4 read a first answer from Nova Lite through Sandbox's in-Region profile; its
   threat-model entry accepted before its applies, the account's guardrail configuration applied by
   `<env>/studio/`, and the retention mode the user's act in each target. The configuration names every
   model (`SUP-466`). Written and planned 2026-11-23 (Stage 17's log), `TM-36` accepted by the user the same
   day. **Applied 2026-11-23** (Stage 17's log): both retention modes on the user's word, the configuration on
   every model created in both targets, both `studio/` slices from `ca069391` after `CreateInferenceProfile`
   refused the description `main` carried (`SUP-477`).
9. **N.10's two days** (N.10.3, N.10.4), no GitLab, before 2026-12-19 so the trial absorbs the
   warehouse: 5b, 6h, Stage 19's pass 5, Stage 17's pass 4 and Stage 20's pass 5 on its day 1,
   `GROUPS=redshift,mwaa`; Stage 21's passes 2 to 5, Stage 19's 5.4 and 6h's 6.4 on its day 2,
   `GROUPS=redshift`, the subscriptions revoked at its end. Its day 1 follows item 6, whose subscriptions
   it reads, and N.9's day 2, whose registered version pass 4 serves; it waits on no result of N.9's day 3,
   so either may come first, and R2 follows its day 1 (item 10). **Day 1's warehouse blocks ran
   2026-11-22** beside N.9's day 3, on one raise for both (the 5b, 6h, Stage 19 and Stage 20 logs): 5b's
   items, 6h's steps 1 to 10 (5.4 and 0.4's portal half by the user's hand, last), Stage 19's steps 1 to 5
   and Stage 20's pass 5. Stage 17's pass 4 is not among them. Stage 19's step 6, whose data source failed
   creation for want of the access role's `redshift-data:ListDatabases` (`SUP-460`), runs again on day 2;
   the four metadata reads were applied the same evening. **Day 2 ran 2026-11-22 and 23** (the Stage 21, 19
   and 20 logs): Stage 21's passes 2 to 4 with 4.8, Stage 19's 5.4 with Stage 21's rollback item 5, `lab`
   kept (6h 6.4, taken 2026-11-22), both subscriptions revoked, then the lowering and rollback item 1 for
   pass 2's data product; Stage 21's pass 5 moved to a Sandbox sitting with no warehouse, run 2026-11-23 (N.12.1).
10. **R2** (N.11.2), after item 7's day 3, item 8's applies and item 9's day 1, whose pass 5 Stage 20
    orders before pass 8; #321 merged on 2026-11-22 at 13:28:54 UTC (`81d70158`), so its opening pushes the
    mirror: `app-dbt`'s first release,
    before 2026-12-18 or with the archive moved to dbt 1.12, its tag preceded by 8.6's deletion of the
    asset pass 5 left in `app-dbt-dev`, 5.0's link revoked on 2026-11-23 before any import; `app-ml`'s (Stage 17 9.7) and `app-genai`'s
    (10.6), whose pipeline runs no `pip-audit` and so waits on no gates tag; then `app-etl`'s release
    retiring its model half (9.11). **R2 ran on 2026-11-23** (N.11.2): the four releases through both
    targets, `app-dbt` as `v0.1.1`.
11. **With nothing up, after R2**: 9.11's estate pull request, planned from a `main` that holds it
    (Lesson 79), option (a) taken by the user on 2026-11-23: `awsds-prod-model-app-etl/1` deleted by hand on the
    user's word, then the apply removes Production's group, Staging having none (`SUP-485`); the retired workflow
    `app_etl_deploy_<target>_app_etl_train` and its two files deleted in each target (`SUP-484`), each an act the
    user names. The pull request, #397, was written and planned from its branch on 2026-11-23 (Stage 17's log):
    seven slices change, `staging/sagemaker/` reads `No changes`. The hand acts ran the same evening on the
    user's words: version 1, both retired workflows and their files, and Staging's `models/`. After the merge, a
    session from `main` applied the seven slices on the user's words, 22:37 to 23:39 UTC, and re-planned each
    `No changes`, `staging/sagemaker/` included (lxiv's third half, Stage 17's log); `work/train/` was deleted in
    both targets on 2026-12-03 after R3's `app-etl` `v0.7.1`, its three files kept as versions (Stage 17's log).
12. **The stages' close**, done 2026-11-23 on the user's word (*"Sim, siga"*; the logs of Stages 8, 9 and
    10): Stages 8, 9 and 10 closed as Stage 4 did, each Status row opening with *Done* and each moved row
    pointing at its new home. On the same day's cards the user made Stage 8 xxviii's trust clause and 2.5's
    trigger moot and took Stage 10 xxvii's connection clause as answered by Stage 17 lxii; Stage 8 xxvi is
    answered by `SUP-348` and `SUP-484`. Stage 9 xvii moved to Stage 17 9.8 and the rest to N.5, Stage 8
    xxvii's plan half with it (the waiting list's Promotion row).
13. **What waits on something else** (N.5): an application whose chain consumes another's marker, a
    `monitoring` endpoint, Stage 11's S3 data events, a workflow's 50th version, a blueprint
    reconciliation, an Amazon Linux release while the runners are up, a misuse rule firing, a Deployment
    Manager's read in a trail window, and the halves no step provokes.

### N.7 The sittings prepared 2026-10-26

Written with nothing up, after N.3. N.1, N.2 and N.4a carry the release's and the warehouse's commands;
these are the sittings N.6 adds.

#### N.7.1 The GitLab sitting: the house image `default-v0.10.0`

What it closes: Stage 8 1.1's 73-name literal, so `DE-5` passes again and a deploy from a space needs no
session export (Stage 10 2.1); with it, Stage 8 decision 1's zlib pair in `gates-v0.6.0`, the mirror at
`main` before the next tag, Stage 8 xxviii's active half by a job on the deploy runner, Stage 7 Validation
2's `PX-3`, and a GitLab backup before the oldest leaves the bucket on 2026-11-13. While up, at
`cost-model.md`'s rates: the hub about 0.026 USD/h, GitLab and SharedServices' twelve endpoints 0.187, the
build runner 0.2117, the test and deploy runners 0.0376 and their root volumes 0.0136, about 0.48 USD/h.

1. **[Claude] The day of the tag, before it** (Lesson 77): the lock's audit on the laptop
   ([`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md), *Before a build*) and the
   copy against the estate:

   ```bash
   ./scripts/check-gitlab-mirror.py --plan
   ```

   **Read 2026-10-26** (Stage 8's log): 454 pins audited, 57 findings accepted by id or alias, none
   blocking, `nltk` 3.10.3's `PYSEC-2026-3740` a warning with no fixed version; `GM-1` to `GM-8` passing,
   73 names, `61f1e1646df12c14` on both sides. A reading of another day is taken again.
2. **[user] The raises**: `make hub-up`, `make gitlab-up BUILD=1`, the tunnel ([`gitlab.md`](gitlab.md) §U).
3. **[user] The gates' tag `gates-v0.6.0`** (Stage 8 decision 1's zlib pair, option A, taken 2026-10-26): a
   merge request on `awsds/ci-gates` carrying the copy's `baselines.gitlab-ci.yml`, which names
   `CVE-2026-85091` on `zlib` and `zlib1g` in the SageMaker Distribution's list, the commit message saying
   who accepted the pair and why; the merge, the tag `gates-v0.6.0` once `git ls-remote --tags` reads it
   free, and its commit read back ([`gitlab.md`](gitlab.md) §G). That commit replaces the `include:` `ref` of
   the copy's `gitlab/awsds/dev-env/.gitlab-ci.yml`, the tag in the comment beside it, so step 4's merge
   request moves the image's pin with it. The application template's pin moves with its own next merge
   request.
4. **[user] The merge request on `awsds/dev-env`** from the copy under `gitlab/awsds/dev-env/`: the
   Dockerfile's `NO_PROXY_LIST` at 73 names, and the CI/CD CLI by its name through the base
   environment's activation hook (Stage 8 decision 22, taken 2026-10-26), by `gitlab.md` §M's procedure;
   the branch pipeline runs the recipe
   checks and the gates, and the steward merges. `./scripts/gitlab-mirror.py` then copies the merge back.
   An order set by the image's `ENV PATH` is not the hook's equivalent: every start script of the
   SageMaker Distribution runs `micromamba activate base`, which puts `/opt/conda/bin` first, so such an
   order reaches no space's server or terminal, and the smoke's `RUN`, which activates nothing, passes
   on it (Stage 8 decision 22). The hook prepends `/opt/awsds/bin`, the house CLI's entry point alone,
   after each activation, and the smoke reads the name after `micromamba activate base`.
5. **[user] The tag** `default-v0.10.0` on the merge, a minor since the recipe changes, once `git
   ls-remote --tags` on `awsds/dev-env` reads it free: the release pipeline builds `base` and `dev-env` on
   the build runner, runs the smoke and the scans, waits on the release gate, the user's manual job, and
   `register` creates Sandbox's version 11, alias `0.10.0`.
6. **[Claude] The readings**: `./aws/devenv.py` (`DE-5` passing against version 11, `DE-1` 73 entries), the
   version's `ContainerImage` the pushed digest, the smoke's `cicd-cli.txt` reading
   `/opt/awsds/bin/aws-smus-cicd-cli` under `/opt/awsds/venv/bin/` and the house environment's version,
   and the README's release row with both digests and sizes, in the copy.
7. **[user] The mirror** pushed at `main` from the project folder, read at the commit `origin/main` holds:

   ```bash
   git push gitlab main
   ```

8. **[user] Stage 8 xxviii's active half** (option B, taken 2026-10-26), with no trust widening: the job
   `sts-global-probe` arrives with step 4's merge request. On `awsds/dev-env`, *Build → Pipelines → Run
   pipeline* on `main` with the variable `STS_GLOBAL_PROBE` set to `1`, then *Run* on the manual job: the
   deploy runner assumes both deploy roles as its own role through `sts.us-west-2.amazonaws.com` and
   through `sts.amazonaws.com`, and prints each session's ARN. **[Claude]** the trails, read after their
   delay (Lesson 62), the session name `xxviii-<pipeline id>`:

   ```bash
   for p in awsds-infra-prod awsds-infra-staging; do for r in us-west-2 us-east-1; do echo "== $p $r"; aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRole --start-time <the job's minute> --profile "$p" --region "$r" --query 'Events[?contains(CloudTrailEvent, `xxviii-`)].EventTime' --output text; done; done
   ```

   Expected: each global call's records in `us-east-1` alone and each regional call's in `us-west-2`; the
   misuse rules exempt the runner's role, so none fires. A record in `us-east-1` reaches no `us-west-2`
   rule, whoever its caller, which is xxviii's question; whether a trust pinning `aws:RequestedRegion`
   refuses the call stays unread, the deploy roles' trust pinning nothing.
9. **[user] A GitLab backup** by hand in a Session Manager shell ([`gitlab.md`](gitlab.md) §B), read in the
   bucket after. **[Claude⚡]** `PX-3`, deliberately, since the flag's SSM Run Command is a write API:

   ```bash
   ./aws/proxy.py --on-host
   ```

10. **The downs**: `make gitlab-down`, the tunnel, `make hub-down`; **[Claude]** §R and each step's entry in
   Stage 7's and Stage 8's logs.

**Run 2026-10-26** (Stage 7's and Stage 8's logs), 21:16 to 22:31 UTC, beside N.4a's warehouse sitting,
which shared the hub: the lock's audit (0 blocking) and `GM-1` to `GM-8` the day of the tag;
`awsds/ci-gates` !1 merged and tagged `gates-v0.6.0` (`d0b895c8`); `awsds/dev-env` !12 merged as
`c8bac16e`; the tag's pipeline #109 registered `default-v0.10.0-c8bac16e` as version 11, alias `0.10.0`,
22 min 39 s from the tag, its smoke reading the CLI by its name as the house's 1.0.9 after `micromamba
activate base` and `./aws/devenv.py` reading `DE-5` passing at 73 names; the mirror at `94ed050d`;
`sts-global-probe` (pipeline #110) put each global call's records in `us-east-1` alone, past 4.6's
rules (Stage 8 decision 29); `PX-3` passing; the backup `1793052899_2026_10_26_19.4.2`. Two readings
are new: the smoke runs after both pushes in `build-images`, so a red smoke spends the release tag and
both ECR tags; and GitLab's agent registered 7 min 21 s after the start, its first call timed out at
the `ssm` endpoint's address ([`gitlab.md`](gitlab.md) §U step 5).

#### N.7.2 The debug window: Stage 9 3.1's debug-role read

Needs nothing up: the window is an apply on `production/sagemaker/`'s trust, the read a CloudWatch Logs call.
Step 6.3's sequence, run on 2026-10-22, with one read added. The infrastructure user's read of a job stream
on 2026-10-26 answered with no key grant through `logs` (Stage 9's log), so the debug role's read is
expected to answer the same way, its refused `Decrypt` in the trail beside the service's own.

1. **[user] The approval** in writing in this chat, as the deployment manager, with the window's end (an
   hour from the apply is enough for one assumption and the read).
2. **[Claude⚡]** the plan as `awsds-infra-prod`, from an initialised slice folder ([`terraform-changes.md`](terraform-changes.md)
   Recipe A), expected *0 to add, 1 to change*, the trust's `DateLessThan` alone and the slice's check
   warning that the window is open; the apply on the user's word:

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/sagemaker plan -input=false -var debug_window_end=<the approved end> -out="$HOME/tmp/debug-window.tfplan"
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/sagemaker apply -input=false "$HOME/tmp/debug-window.tfplan"
   ```

3. **[user] The persona's session** as the Data Scientist User (`aws sso login --sso-session
   awsds-scientist --no-browser`, the URL answered in a private window), the assumption of 6.3's item 1,
   then the read through the assuming profile, a job stream named by `describe-log-streams`:

   ```bash
   aws logs describe-log-streams --log-group-name /aws/sagemaker/ProcessingJobs --order-by LastEventTime --descending --max-items 1 --query 'logStreams[0].logStreamName' --output text --profile awsds-scientist-prod-debug --region us-west-2
   ```

   ```bash
   aws logs get-log-events --log-group-name /aws/sagemaker/ProcessingJobs --log-stream-name '<the stream>' --limit 5 --start-from-head --profile awsds-scientist-prod-debug --region us-west-2
   ```

   Expected: the events; a refusal is recorded with its wording, and its layer read in the trail.
4. **[Claude]** the trail: the assumption, the read, and the `Decrypt` pair, the debug role's refused one
   `invokedBy logs.amazonaws.com` and the service's through `fas.s3.amazonaws.com`. The alarm's mail is
   the user's to read.
5. **[Claude⚡] The closing apply** without the variable, re-planned `No changes`, and `./aws/deploytargets.py
   awsds-infra-prod` reading `DT-9` closed, in the same sitting.

**Run 2026-10-26** (Stage 9's log): the approval in chat; the window applied at 15:09:55 UTC until 16:10, the
plan *0 to add, 1 to change*; the persona's assumption `debug-window-logs` and its read answered, the stream's
first lines returned through the debug role; the trail held both assumptions, the read and the `Decrypt`
pair, and the alarm fired once per assumption with a notification delivered each time; the closing apply at
15:25:44 UTC, `DT-9` closed and the re-plan `No changes`.

#### N.7.3 The second Sandbox sitting

Since 2026-10-27 it runs inside the release sitting, N.8.2 step 13, whose raises it shares; Stage 9 8.1's half
ran from the portal's query editor on 2026-10-30 (N.8.1 step 3). N.3's raises and downs, without GitLab when no
clone is owed. What it closes, with `default-v0.10.0` registered as version 11 on 2026-10-26: the `dev` deploy
from a space on it by [`sagemaker-application.md`](sagemaker-application.md) §D,
`scripts/dev-cli.sh` for steps 6 and 7, with no `NO_PROXY` export, `getent hosts
airflow-serverless.us-west-2.api.aws` answering a `10.20.x` address and the proxy log silent on the name.
The clone carries the script once the template's merge request with it has merged on `awsds/app-etl`
([`gitlab.md`](gitlab.md) "The application template"), which needs GitLab up. The space's terminal
reads `type -a aws-smus-cicd-cli` with `/opt/awsds/bin/aws-smus-cicd-cli` first and
`aws-smus-cicd-cli --version` 1.0.9, the activation hook's reading the smoke cannot take, since a build
starts no space. The space's image is set to `awsds-sandbox-dev-env` version 11 (alias `0.10.0`) in its settings
before *Start*, as N.3 step 3 does for version 10: an image's environment is read when its app starts.

#### N.7.4 Stage 10 decision 11's narrowing: the applies and the Deployment Manager's read

Needs nothing up: three policy writes and an API read. Option A, taken by the user on 2026-10-26:
`kms:ViaService` `airflow-serverless.<region>.amazonaws.com` on the Deployment Manager's decrypt, in the
permission set (`identity/sso/`'s `DecryptWhatTheWorkflowServiceEncrypts`) and in both data keys
(`AllowTheDeploymentManagerToReadWorkflowRuns`). The value is the key's convention and unmeasured: the read
after the applies is the measurement, and a refusal reverts all three.

1. **[Claude] The plans**, read 2026-10-26 (Stage 10's log): `identity/sso/` as `awsds-infra-identity`,
   `production/data/` as `awsds-infra-prod` and `staging/data/` as `awsds-infra-staging`, each *0 to add,
   1 to change*, the condition alone, the set's inline policy from 8,223 to 8,333 characters. Fresh plans
   at the applies.
2. **[Claude⚡] The applies**, on the user's authorization in chat and the other sessions told first: the
   two data slices, then `identity/sso/`, each re-planned `No changes`.
3. **[user] The Deployment Manager's read** in Production. The laptop holds no Production profile on the
   `awsds-deploy` session, so one is added first, its account id read from the infrastructure user's
   profile and written into no file of the repository:

   ```bash
   aws configure set sso_session awsds-deploy --profile awsds-deploy-prod
   aws configure set sso_account_id "$(aws configure get sso_account_id --profile awsds-infra-prod)" --profile awsds-deploy-prod
   aws configure set sso_role_name DeploymentManagerAccess --profile awsds-deploy-prod
   aws configure set region us-west-2 --profile awsds-deploy-prod
   ```

   Then the sign-in as the Deployment Manager User, the URL answered in a private window, and a run of the
   `app-etl` workflow read:

   ```bash
   aws sso login --sso-session awsds-deploy --no-browser
   ```

   ```bash
   W=$(aws mwaa-serverless list-workflows --profile awsds-deploy-prod --region us-west-2 --query "Workflows[?Name=='awsds-prod-wf-app-etl'].WorkflowArn | [0]" --output text)
   R=$(aws mwaa-serverless list-workflow-runs --workflow-arn "$W" --profile awsds-deploy-prod --region us-west-2 --max-results 1 --no-paginate --query 'WorkflowRuns[0].RunId' --output text)
   aws mwaa-serverless get-workflow-run --workflow-arn "$W" --run-id "$R" --profile awsds-deploy-prod --region us-west-2 --query 'RunDetail.RunState' --output text
   ```

   Expected: the run's state, `SUCCESS` for the runs of 2026-10-25, as the infrastructure user read it on
   2026-10-26. A refusal naming `kms:Decrypt` is the value's verdict: the three slices return to the commit
   before the narrowing, by the same plans and applies.
4. **[Claude]** the trail: the `Decrypt` paired with the `GetWorkflowRun`, `invokedBy
   airflow-serverless.amazonaws.com`, under the workflow-ARN context, with no error. Staging holds no
   workflow between legs, so its half is read at its next leg's run, by the same commands with a Staging
   profile.

**Applied 2026-10-26** (Stage 10's log): the user's authorization in chat; fresh plans as step 1's; the
applies from 16:15:08 to 16:19:47 UTC, each re-planned `No changes`, the condition read back in both key
policies and in the set's role policy in Production and Staging. **Step 3 read the same day**: the
Deployment Manager's `GetWorkflowRun` answered `SUCCESS`, so the value holds and nothing reverts; step 4
read the same evening, the service's `Decrypt` in the Deployment Manager's session at 20:01:18 UTC with no
error. Staging's half is owed, at its next leg.

### N.8 The sittings prepared 2026-10-27

Written with nothing up, after the readings of 2026-10-27 (the stage logs): every instrument passing but
`DE-2`, the known absence with `sandbox/egress` down, and 0.000 USD/h in Production, Staging and Sandbox;
the Amazon Linux parameter at the runners' image; no blueprint reconciliation since 2026-10-11; the four
`ml.m5.large` quota cases `CASE_OPENED`; five GitLab backups, the newest 2026-10-26 22:15 UTC; Production's
admin secret's first rotation scheduled 2026-11-22 01:59:59 UTC. Every command runs as the infrastructure
user (`InfrastructureAccess`, the `awsds-infra-*` profile of the account it names) unless it names another
identity.

#### N.8.1 The steps with nothing up

1. **[Claude⚡] Stage 8 decision 29's apply**, on the user's authorization in chat, the other sessions on
   the laptop told first. The saved plan of 2026-10-27 reads *0 to add, 1 to change*, `p-1fp032g8` in place,
   its content and description; a plan older than another apply to the slice is made again (Recipe A):

   ```bash
   AWS_PROFILE=awsds-infra-identity terraform -chdir=terraform-live/identity/org-policies apply -input=false "$HOME/tmp/decision29-org-policies.tfplan"
   ```

   Then the re-plan, expected `No changes`, and the document read back, its last statement
   `DenyDeployRoleAssumptionOutsideTheRegion` and 14 in all:

   ```bash
   AWS_PROFILE=awsds-infra-identity terraform -chdir=terraform-live/identity/org-policies plan -input=false
   ```

   ```bash
   aws organizations describe-policy --policy-id p-1fp032g8 --query Policy.Content --output text --profile awsds-infra-identity | jq -r '.Statement[-1].Sid, (.Statement | length)'
   ```

   The slice is applied from this change's branch, so another tree plans it after the merge (Lesson 79).
   **Done 2026-10-27** (Stage 8's log): the apply 02:58:10 to 02:58:22 UTC, *"0 added, 1 changed, 0
   destroyed"*, the re-plan `No changes`, 14 statements read back.
2. **[Claude] The battery's `root` phase**, deliberately ([`scp-battery.md`](scp-battery.md), the decision 29
   amendment):

   ```bash
   ./aws/probes/scp-battery.py --phase root
   ```

   **Run 2026-10-27 at 02:59 UTC** (Stage 8's log): 26 as expected and 1 unexpected, the global row on a role
   that exists nowhere reading STS's plain refusal, as before the apply and in 20 tries to 03:09, while the
   IAM simulator read the call `explicitDeny`. The refusal of a role that does not exist hides the deny, so
   the two rows left `probes.py` and the phase holds its 25, each read as expected in that run; the
   statement's measurement is N.8.2 step 5's job ([`scp-battery.md`](scp-battery.md)).
   **[user] Optional, with nothing up**: whether STS shows the deny behind the refusal of a role that exists
   but does not trust the caller, which would let a battery row measure it. The session's classifier refused
   this attempt to Claude on 2026-10-27. Both calls are refused, the trust naming the runner alone; the
   global one names the service control policy if STS shows it:

   ```bash
   P=$(aws sts get-caller-identity --profile awsds-infra-prod --query Account --output text)
   aws sts assume-role --role-arn "arn:aws:iam::${P}:role/awsds-deploy-prod" --role-session-name scp-probe --endpoint-url https://sts.amazonaws.com --region us-east-1 --profile awsds-infra-prod
   aws sts assume-role --role-arn "arn:aws:iam::${P}:role/awsds-deploy-prod" --role-session-name scp-probe --endpoint-url https://sts.us-west-2.amazonaws.com --region us-west-2 --profile awsds-infra-prod
   ```

   **Run by the user 2026-10-30** (Stage 8's log): both refused, STS's text naming no policy on either endpoint.
   The global refusal carries an authorization id, whose details (`aws iam-toolbox
   get-request-authorization-details --region us-east-1`) name `DenyDeployRoleAssumptionOutsideTheRegion` in
   `p-1fp032g8` as the matched deny, `EXPLICIT_DENY`; the regional refusal carries none. The battery's `root` phase
   reads such an id since ([`scp-battery.md`](scp-battery.md)): its run at 06:24 UTC, 25 as expected and 1 not
   measured, met a refusal of the same call with none.

3. **[user] Stage 9 8.1's read-but-not-write**, as the Data Scientist User in a private window: the portal,
   `eighth-experimentation`'s query editor with *Athena (SQL)* as the compute, which 6f 11.10 ran with no
   space and Sandbox's `egress/` down. The subscription's resource link `glue_db_blerpkhn9nj7o0.trades`
   points at the lake's `curated.trades`:

   ```sql
   SELECT count(*) FROM "glue_db_blerpkhn9nj7o0"."trades";
   ```

   ```sql
   INSERT INTO "glue_db_blerpkhn9nj7o0"."trades" VALUES (DATE '2026-10-27', 'probe-8-1', 'probe', 0.0, 0.0);
   ```

   The row matches the table's five columns (`trade_date`, `desk`, `instrument`, `quantity`, `price`), so
   the statement reaches authorization instead of stopping at its shape (Lesson 21). Expected: the count
   answers, and the insert is refused, its wording recorded whichever layer answers first (Lesson 20),
   Lake Formation's expected, since the project role holds `SELECT` alone through the subscription's grant.
   A row that lands names itself (`desk = 'probe-8-1'`) and is the producer's to delete. **[Claude]** both
   executions and the trails: Sandbox's `StartQueryExecution` as the project role with the user's source
   identity, the read's `GetDataAccess` in both accounts, and the write's refusal with its `errorCode`:

   ```bash
   aws athena list-query-executions --work-group workgroup-avhvbqn37ty7m8-5hkjdsy3umpi1c --max-items 5 --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   ```bash
   aws athena batch-get-query-execution --query-execution-ids <the two ids> --query 'QueryExecutions[].[QueryExecutionId,Status.State,Status.StateChangeReason]' --output text --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   **Run 2026-10-30** (Stage 9's log): the count 30; the insert refused at the vend, Lake Formation's
   `GetDataAccess` for `INSERT` and then `DELETE` answering *"Principal does not have any privilege on
   specified resource"* in Sandbox and Data Governance; no commit and no manifest.

4. **[user] Production's free-trial balance** in the Redshift console, the day after xxiv's sitting: 299.54
   of 300.00 on 2026-10-26 at about 22:45 UTC. **Read 2026-10-30** (Stage 9's log): *"$299.50 out of
   $300.00"*, 0.04 USD after 2026-10-26's reading with no workgroup in between, so xxiv's sitting cost 0.16
   USD in all.

#### N.8.2 The release sitting: `v0.4.7`, the Sandbox half and the exercises

What it closes: the template's next release through both legs, with Stage 8 3.3's snapshot record read in
Staging and Production and the deploy script in GitLab; Stage 10 decision 11's Staging half; Stage 8
xxviii's second reading, after decision 29's apply; N.7.3's `dev` deploy from a space on version 11 with no
export; a GitLab backup; and, each on the user's word, Stage 8 xv, Stage 10 xx's second half and Stage 8
xxvii's plan half. While everything is up, at [`cost-model.md`](../cost-model.md)'s rates: the hub about
0.026 USD/h, GitLab and SharedServices' twelve endpoints 0.187, the build runner 0.2117, the test and deploy
runners 0.0376 and their volumes 0.0136, Sandbox's nineteen endpoints with the `mwaa` group 0.19, Staging's
eight 0.08, Production's `workloads-egress/` eight 0.08 (each gained `datazone` at Stage 19 step 4.4) and
the space 0.050, about 0.88 USD/h, plus the runs (cents) and AWS Config's cycle charges.

**This release is release T** ([Stage 19](../stages/stage-19-smus-native-data-product.md) decision 19 (c),
§The estate against decisions 17 to 20): the manifest holds the stage `dev` alone and the job `bundle`
stands where `test-deploy` stood, so the pipeline deploys nothing and runs nothing in Sandbox, and the
release's first run is Staging's leg. The legs are today's. Sandbox's `egress/` is raised for step 13's
space alone: a sitting without step 13 leaves Sandbox down.

0. **Release T's preparation, with nothing up**, each once:
   - **[user] The project for app-etl alone**, created from `experimentation` in the portal as the data
     scientist (Stage 19 1.5; its database created 2026-11-14, the Sandbox sitting's step 12). **[Claude]** reads its id, its
     role's name and its `Tooling` environment. **Done 2026-11-14**: `app-etl-dev`, `ceweti7jbiu1hs`, its
     role `datazone_usr_role_ceweti7jbiu1hs_6kvndq6t2757rk`, its `Tooling` environment `ACTIVE`.
   - **[user] The bundle role's membership**: `awsds-deploy-sandbox-test`'s group added to that project as
     a contributor, as an owner of the project (the infrastructure user once seated, or the data
     scientist in the portal; **done 2026-11-14** in the portal, whose dialog lists the group by the
     role's name), and removed from `test-experimentation`, where it was a
     `PROJECT_CONTRIBUTOR` from Stage 8 2.5 to 2026-11-14, the day the user removed it in the portal. The group is the role's
     `IAM_ROLE_SESSION_GROUP` profile, `06d426f2-84d6-38ae-a991-6806981d9520`: such a profile has no
     name, so `search-group-profiles` lists it by id alone and `get-group-profile` names its role:

     ```bash
     aws datazone get-group-profile --domain-identifier dzd-d8yrvx1ko7im6o --group-identifier 06d426f2-84d6-38ae-a991-6806981d9520 --profile awsds-infra-data --region us-west-2 --query rolePrincipalArn --output text
     ```

     Both membership writes are an owner's, made in the portal as the data scientist, on the
     project's members page, where the group shows under the role's name. The infrastructure
     role is a `PROJECT_CONTRIBUTOR` of the Sandbox projects, and DataZone refused it
     `delete-project-membership` on `test-experimentation` on 2026-11-14: *"User is not permitted
     to perform operation: DeleteProjectMembership DesignationPolicy does not allow access."*

   - **[Claude]** `sandbox/workflows/variables.tf`'s `project_roles` gains the project's role, then the
     plan, expected the role narrowed (0 to add, 3 to change, 2 to destroy on 2026-11-11) and one
     attachment added; **[user]** applies as the infrastructure user, account **Sandbox Account 1**,
     permission set `InfrastructureAccess` (`awsds-infra-sandbox-1`). After it GitLab's `main`, which
     still runs `test-deploy`, cannot deploy: no tag is pushed before step 4's merge. **Applied
     2026-11-14**, 1 added, 3 changed, 2 destroyed, from the plan saved that day:

     ```bash
     AWS_PROFILE=awsds-infra-sandbox-1 terraform -chdir=terraform-live/sandbox/workflows apply -input=false "$HOME/tmp/stage19-t-sandbox-workflows.tfplan"
     ```

   - **[user] GitLab's CI/CD variables** on `awsds/app-etl`, in step 4's sitting: `DEV_PROJECT_NAME` the
     project's name; `TEST_PROJECT_NAME`, `TEST_PROJECT_SG`, `TEST_PROJECT_KEY_ARN` and
     `TEST_PROJECT_S3_URI` removed. `SUBNET_AZ1`, `SUBNET_AZ2`, `DEV_PROJECT_SG`, `DEV_PROJECT_KEY_ARN` and
     `TRAINING_IMAGE_URI` are read by no job since this release and may stay or go.

1. **[Claude] The day of the tag, before the raises** (Lesson 77): the template's gates on the laptop,
   `pip-audit` over its runtime set as the gate runs it (`pyarrow` 25.0.1 and no finding on 2026-10-27), its
   tests, ruff and the lint at `d856982c` (45 passed and *"ok: 9 arquivo(s)"* on 2026-10-27),
   `./scripts/check-gitlab-ci.py`; and the Amazon Linux parameter (N.1 step 3), `ami-0829b74b2a8c619b7` on
   2026-10-27.
   **Read 2026-11-15** on release T's tree, `36bcf916:examples/app-etl` extracted outside the repository:
   `uv sync --locked`, ruff check and format clean, 72 passed and 1 skipped, the lint at `d856982c` with
   the job's options *"ok: 9 arquivo(s)"*, and `pip-audit` 2.10.1 over the one pinned package, `pyarrow`
   25.0.1, with no finding. `main`'s `./scripts/check-gitlab-ci.py` read `36bcf916`'s tree and `main`'s,
   *"OK"* on both. A tag on another day runs them again. The Amazon Linux parameter read
   `ami-0dac6cd09676c9fb1`, version 201, modified 2026-11-12 at 19:49 UTC: the runners `make gitlab-up`
   creates boot on a release no runner has booted on, and a boot it breaks is read in the boot log (Stage 8
   decision 25 (b)).
2. **[user] The raises**, after this change's merge: `make hub-up`, `make gitlab-up BUILD=1`, the tunnel, and,
   for step 13's space alone, Sandbox's endpoints with the MWAA Serverless group, which no job of the
   pipeline reads since release T:

   ```bash
   make up ENV=sandbox ONLY=egress GROUPS=mwaa
   ```

   **[Claude]** the other sessions told before the first raise; `./aws/cicd.py`, `./aws/egress.py
   awsds-infra-prod awsds-infra-sandbox-1` and `make status`; Stage 8 xxvii's plan half (N.1 step 3) if the
   parameter moves after the runners' creation: runners created on the current image plan `No changes`
   with or without `ignore_changes`.
3. **[user] The local user's password rotated** before the first push, in GitLab's *Edit profile →
   Password*: a keychain probe printed it into a session's transcript on 2026-11-08 (Stage 19's log). The
   keychain's entry for `gitlab.awsds.internal` goes with it, and the next push asks for the new one:

   ```bash
   printf 'protocol=https\nhost=gitlab.awsds.internal\n\n' | git credential-osxkeychain erase
   ```

   **[user] The mirror at `main`**, from the project folder; **[Claude]** read at `origin/main`'s commit:

   ```bash
   git push gitlab main
   ```

4. **[user] The template's merge request on `awsds/app-etl`**, from `examples/app-etl/` at commit
   `36bcf916`, release T's tree: `main` holds release F's since 2026-11-12 (§N.8.4), so the folder is
   taken from that commit, `git archive 36bcf916 examples/app-etl | tar -x -C <a scratch folder>`
   ([`gitlab.md`](gitlab.md) "The application template", steps 1 to 4, a branch named for the change):
   `scripts/dev-cli.sh` and its test (Stage 8 decision 22), the Glue job's snapshot record (3.3, option A:
   `glue/transform.py`, `src/app_etl/pipeline.py`, `code/app_etl_tasks.py` and their tests), the README,
   the gates' `include:` at `gates-v0.6.0` (`d0b895c8`), whose gates file is `gates-v0.4.0`'s and whose
   baseline adds decision 1's zlib pair to the scan that informs, the two proxy checks of
   `.gitlab-ci.yml` fixed for Stage 8 xv (step 12b), Stage 19 1.1's product table and publishing task
   (pass 1's mirror), and release T: the manifest with the stage `dev` alone and `PUBLISH_LISTING`
   false, and `.gitlab-ci.yml`'s job `bundle` in place of `test-deploy`. **[Claude]** beforehand, GitLab's `main`
   against the archive. **Read 2026-11-15, offline**: the clone `$HOME/tmp/app-etl` is on `main` at
   `8d50f68`, its tree `2d3160f1:examples/app-etl`'s (`5a5970a2…`), so the merge request is `git diff
   2d3160f1 36bcf916 -- examples/app-etl`: 12 files, 1,040 insertions and 214 deletions,
   `scripts/dev-cli.sh` and `tests/test_dev_cli.py` new. From the project folder, the clone brought to
   GitLab's `main` first, whose commit **[Claude]** reads against `8d50f68`:

   ```bash
   git -C "$HOME/tmp/app-etl" switch main && git -C "$HOME/tmp/app-etl" pull && git -C "$HOME/tmp/app-etl" switch -c release-t
   ```

   ```bash
   git -C "$HOME/tmp/app-etl" rm -q -r .
   ```

   ```bash
   git archive --format=tar -o "$HOME/tmp/app-etl-release-t.tar" 36bcf916:examples/app-etl
   ```

   ```bash
   tar -x -f "$HOME/tmp/app-etl-release-t.tar" -C "$HOME/tmp/app-etl" && git -C "$HOME/tmp/app-etl" add -A && git -C "$HOME/tmp/app-etl" diff --cached --stat
   ```

   The stat lists the 12 files; then the commit and the push:

   ```bash
   git -C "$HOME/tmp/app-etl" commit -m "Release T: the stage dev alone and the bundle job in place of test-deploy (Stage 19 decision 19 (c)); the deploy script, the snapshot record, the proxy checks, the product table and the publishing task" && git -C "$HOME/tmp/app-etl" push -u origin release-t
   ```

   The branch pipeline's `test`, `secret_detection` and `pip-audit` green before the merge. Then the
   CI/CD variables of step 0, before step 6's tag: `DEV_PROJECT_NAME` `app-etl-dev`, the four
   `TEST_PROJECT_*` removed.
5. **[user] `awsds/dev-env`'s merge request** from the copy under `gitlab/awsds/dev-env/` ([`gitlab.md`](gitlab.md)
   §M): `sts-global-probe` prints each call's answer or refusal and goes on, so decision 29's refusal of the
   first global call does not stop it before Staging's role; `./scripts/gitlab-mirror.py awsds/dev-env`
   copies the merge back. **Read 2026-11-15, offline**: the copy differs from GitLab's `main` at `6eff905`
   (`gitlab/mirror.json`) in `.gitlab-ci.yml` alone, 5 insertions and 3 deletions (PR #273), and the clone
   `$HOME/tmp/dev-env-v0.10.0` holds `6eff905`'s file on its branch `the-releases-v0.10.0`. From the project
   folder:

   ```bash
   git -C "$HOME/tmp/dev-env-v0.10.0" switch main && git -C "$HOME/tmp/dev-env-v0.10.0" pull && git -C "$HOME/tmp/dev-env-v0.10.0" switch -c sts-global-probe-goes-on
   ```

   ```bash
   cp gitlab/awsds/dev-env/.gitlab-ci.yml "$HOME/tmp/dev-env-v0.10.0/.gitlab-ci.yml" && git -C "$HOME/tmp/dev-env-v0.10.0" diff --stat
   ```

   The stat reads `1 file changed, 5 insertions(+), 3 deletions(-)`; then:

   ```bash
   git -C "$HOME/tmp/dev-env-v0.10.0" commit -am "sts-global-probe prints each call's answer or refusal and goes on (Stage 8 decision 29)" && git -C "$HOME/tmp/dev-env-v0.10.0" push -u origin sts-global-probe-goes-on
   ```

   The branch pipeline's `pip-audit` is expected red. The lock of `default-v0.10.0`, audited on 2026-11-15
   as the gate does with the lock's `x86_64` and `linux` markers removed (the laptop matches neither),
   reads 454 of 454 packages, 76 findings accepted and 29 blocking with a fixed version, in `langgraph`,
   `langgraph-sdk`, `msgpack`, `nltk`, `oauthlib`, `opentelemetry-api`, `pillow`, `pyasn1`, `soupsieve` and
   `tornado`. The job changes no image, so the merge is the user's call on that pipeline; a merge GitLab
   refuses for it leaves this step to the house image's next release, whose merge request moves the lock.
   Then, once N.8.1 step 1 has applied, *Build → Pipelines → Run pipeline* on `main`
   with `STS_GLOBAL_PROBE` set to `1`, and *Run* on the manual job. **[Claude]** the job's log and, after the
   trail's delay (Lesson 62), N.7.1 step 8's command: each global call refused, recorded in the caller's
   account in `us-east-1` with its `errorCode`, and each regional call answered in `us-west-2`
   (verification xxviii's second reading). A refused call's record carries no `requestParameters`, so that
   command's session-name filter misses it: the job's minute is read by `errorCode`. **Run 2026-11-15**,
   pipeline #118 (Stage 8's log). The deploy roles trust the runner, so a global refusal can only be
   `DenyDeployRoleAssumptionOutsideTheRegion`'s: the statement's one measurement, which the battery could not
   take (N.8.1 step 2); its wording says whether STS names the policy.
6. **[user] The tag** `v0.4.7` on the template's merge, once `git ls-remote --tags` on `awsds/app-etl` reads it
   free. **[pipeline]** `test`, `pip-audit`, `build-image`, `scan-gate`, `build-task-code`, `bundle`,
   `store-bundle`, `release`. **[Claude]** after `bundle`, its log: the caller `awsds-deploy-sandbox-test`,
   the 11 files, no *"Failed to get project connections"* and no *"Pattern not found"*; and in Sandbox's
   trail no write by that role over the job's minutes. The `test` project's workflows are no longer
   touched: Stage 8 xxiii's count stands at 12 and 6.
7. **[user] `make up ENV=staging ONLY=egress`**, then `staging-gate`. **[pipeline]** `staging-check`,
   `staging-deploy`, `staging-test`, `staging-model`.
8. **[Claude] Staging's readings**, with the slices up: `./aws/orchestration.py` (`OR-1` to `OR-9`); Stage 8
   3.3's record, the first `SHOW TBLPROPERTIES` against the job's Lake Formation catalog, read in the Glue
   run's output log (*"reading … VERSION AS OF <id>"*, *"wrote …/trades.source.json, snapshot <id>"*) and in
   the object, expected the table, an integer `snapshot_id` and `pinned` false, the same object as the
   summary's `source`:

   ```bash
   aws s3 cp s3://awsds-staging-outputs/app-etl/work/glue/trades.source.json - --profile awsds-infra-staging --region us-west-2
   ```

   ```bash
   aws s3 cp s3://awsds-staging-outputs/app-etl/work/job/trades.summary.json - --profile awsds-infra-staging --region us-west-2 | jq .source
   ```

   A refusal of `SHOW TBLPROPERTIES` fails the run naming the table, at `staging-test`, before the gate.
9. **[user] Stage 10 decision 11's Staging half**, with Staging's workflows up: the Deployment Manager's read
   of a run, N.7.4 step 3 with a Staging profile, added once, its account id read from the infrastructure
   user's profile and written into no file of the repository:

   ```bash
   aws configure set sso_session awsds-deploy --profile awsds-deploy-staging
   aws configure set sso_account_id "$(aws configure get sso_account_id --profile awsds-infra-staging)" --profile awsds-deploy-staging
   aws configure set sso_role_name DeploymentManagerAccess --profile awsds-deploy-staging
   aws configure set region us-west-2 --profile awsds-deploy-staging
   ```

   Then `aws sso login --sso-session awsds-deploy --no-browser`, answered in a private window as the
   Deployment Manager User, with no `aws sso logout` before or after: the logout removes every cached token,
   the infrastructure user's included (`SUP-015`), and the two `sso-session`s' tokens coexist. Then:

   ```bash
   W=$(aws mwaa-serverless list-workflows --profile awsds-deploy-staging --region us-west-2 --query "Workflows[?Name=='awsds-staging-wf-app-etl'].WorkflowArn | [0]" --output text)
   R=$(aws mwaa-serverless list-workflow-runs --workflow-arn "$W" --profile awsds-deploy-staging --region us-west-2 --max-results 1 --no-paginate --query 'WorkflowRuns[0].RunId' --output text)
   aws mwaa-serverless get-workflow-run --workflow-arn "$W" --run-id "$R" --profile awsds-deploy-staging --region us-west-2 --query 'RunDetail.RunState' --output text
   ```

   Expected `SUCCESS`. **[Claude]** Staging's trail: the `Decrypt` paired with the `GetWorkflowRun`, `invokedBy
   airflow-serverless.amazonaws.com`, in the Deployment Manager's session, with no error.
10. **[user] `make up ENV=production ONLY=workloads-egress`**, then `production-gate`. **[pipeline]**
    `production-deploy`, the three schedules staying `DISABLED`.
11. **[Claude⚡] Production's app-etl chain**, on the user's word (N.1 step 11's command), followed to its end;
    3.3's record in Production, step 8's two reads on `awsds-prod-outputs` with `awsds-infra-prod`. The two
    legs' snapshot ids are equal unless the producer wrote between them: a parity observed, not enforced
    (option A).
12. **The exercises**, each on the user's word (N.4's table), after step 11 and before the downs, with no
    other job running: 12a, then 12b, which retries a job of 12a's pipeline. Both were prepared with
    nothing up on 2026-10-27 and 2026-10-28 (Stage 8's and Stage 10's logs).

    **12a. Stage 10 xx's second half: a Glue job no application slice declares.** Nothing between the
    branch and the run compares a task's `job_name` with the job the application slice declares. The
    lint's `glue` rule at `d856982c` reads a `GlueJobOperator`'s script and `--extra-*` files against the
    allowed prefixes and, in the promoted mode, refuses the creation keys, never the name;
    `scripts/render-workflow.py` turns `app-etl-<suffix>-{proj.id}` into `awsds-<env>-app-etl-<suffix>`;
    `scripts/lint-plan.py` reads the slice's own job; the orchestration slice grants the workflow's role
    `glue_jobs`, `awsds-<env>-app-etl` alone. The policy simulator on Production's `awsds-prod-wf-app-etl`,
    the module Staging's role comes from, read 2026-10-27: `glue:GetJob` `allowed` on
    `job/awsds-prod-app-etl` and `implicitDeny` on `job/awsds-prod-app-etl-undeclared`, `glue:CreateJob`
    `implicitDeny` on both. The operator reads the job before it creates one and counts only
    `EntityNotFoundException` as absent (provider 9.32.0; the lab's run of 2026-10-16 stopped at `GetJob`
    with `AccessDenied` and no `CreateJob`), so the task is expected to stop at `GetJob` and never call
    `CreateJob`.

    1. **[user] The branch and its tag**, in step 4's clone, from `awsds/app-etl`'s `main` after step 4's
       merge, one line changed. Read offline on 2026-10-27 and again on 2026-10-28, on a copy of
       `examples/app-etl/` with that line:
       ruff, 45 tests passed, the lint *"ok: 9 arquivo(s)"* with the job's options, the render for Staging
       naming `awsds-staging-app-etl-undeclared` with no creation key, and each of the three rendered
       copies *"ok: 1 arquivo(s)"* in the promoted mode:

       ```bash
       git -C "$HOME/tmp/app-etl" switch main && git -C "$HOME/tmp/app-etl" pull && git -C "$HOME/tmp/app-etl" switch -c xx-undeclared-glue-job
       ```

       ```bash
       sed -i '' 's/job_name: app-etl-{proj.id}/job_name: app-etl-undeclared-{proj.id}/' "$HOME/tmp/app-etl/workflows/app-etl.yaml"
       ```

       ```bash
       git -C "$HOME/tmp/app-etl" commit -am "Stage 10 xx: the Glue task names a job no application slice declares, a deliberate break" && git -C "$HOME/tmp/app-etl" push -u origin xx-undeclared-glue-job
       ```

       The branch pipeline's `test` green, then the tag on the branch's commit once `git ls-remote` reads
       `v0.4.8` free, or the next free patch:

       ```bash
       git -C "$HOME/tmp/app-etl" ls-remote --tags origin 'v0.4.*'
       ```

       ```bash
       git -C "$HOME/tmp/app-etl" tag v0.4.8 && git -C "$HOME/tmp/app-etl" push origin v0.4.8
       ```

    2. **[pipeline]** `test` to `release`, as in step 6. `bundle` is expected green: since release T
       nothing of the tag is deployed in Sandbox, so the exercise leaves no residue there, and the
       undeclared name first meets a run in Staging.
    3. **[user]** `staging-gate`. **[pipeline]** `staging-check`; `staging-deploy`, the promoted lint `ok`
       on each copy and `lint-plan` *"ok: 1 job(s) do Glue: aws_glue_job.this[0]"*, both applies;
       `staging-test` expected to fail with *"FATAL: the chain app-etl ended FAILED"*; `staging-model` and
       every Production job skipped.
    4. **[Claude] The diagnosis from the APIs**, before any `make down ENV=staging`, which destroys both
       `[E]` slices and the failure rules with them. The execution is the one `staging-test`'s log names:

       ```bash
       aws stepfunctions describe-execution --execution-arn <the execution> --query '[status,error,cause]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       W=$(aws mwaa-serverless list-workflows --profile awsds-infra-staging --region us-west-2 --query "Workflows[?Name=='awsds-staging-wf-app-etl'].WorkflowArn | [0]" --output text)
       R=$(aws mwaa-serverless list-workflow-runs --workflow-arn "$W" --profile awsds-infra-staging --region us-west-2 --max-results 1 --no-paginate --query 'WorkflowRuns[0].RunId' --output text)
       aws mwaa-serverless list-task-instances --workflow-arn "$W" --run-id "$R" --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws mwaa-serverless get-task-instance --workflow-arn "$W" --run-id "$R" --task-instance-id <transform's id> --profile awsds-infra-staging --region us-west-2
       ```

       Expected: `transform` `FAILED` in seconds, its stream in `/awsds/staging/wf/app-etl` holding the
       operator's *"Checking if job already exists: awsds-staging-app-etl-undeclared"* and an
       `AccessDeniedException` on `GetJob`, and no *"Creating job"*. Then the trail, after its delay
       (Lesson 62); the refused `GetJob` is the positive control of the `CreateJob` lookup's zero:

       ```bash
       aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=GetJob --start-time <staging-test's start> --profile awsds-infra-staging --region us-west-2 --query 'Events[].CloudTrailEvent' --output json | jq -r '.[] | fromjson | [.eventTime, .userIdentity.arn, (.errorCode // "-"), (.errorMessage // .requestParameters.jobName)] | @tsv'
       ```

       ```bash
       aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=CreateJob --start-time <staging-test's start> --profile awsds-infra-staging --region us-west-2 --query 'length(Events)'
       ```

       Expected: the workflow role's `GetJob` on the undeclared name refused, and 0. The failure rules and
       the topic over the run's window, as N.0 step 2 read them:

       ```bash
       for rule in awsds-staging-wf-app-etl-failed awsds-staging-chain-app-etl-failed; do aws cloudwatch get-metric-statistics --namespace AWS/Events --metric-name TriggeredRules --dimensions Name=RuleName,Value=$rule --start-time <staging-test's start> --end-time <its end plus 10 minutes> --period 60 --statistics Sum --profile awsds-infra-staging --region us-west-2; done
       ```

       ```bash
       aws cloudwatch get-metric-statistics --namespace AWS/SNS --metric-name NumberOfNotificationsDelivered --dimensions Name=TopicName,Value=awsds-staging-alerts --start-time <staging-test's start> --end-time <its end plus 10 minutes> --period 60 --statistics Sum --profile awsds-infra-staging --region us-west-2
       ```

       Expected each rule `Sum` 1 and two notifications delivered. Production is untouched when its job
       still reads `v0.4.7`'s prefix and the undeclared name does not exist there (read 2026-10-28:
       `v0.4.6`'s prefix and *"Job not found"*):

       ```bash
       aws glue get-job --job-name awsds-prod-app-etl --query 'Job.Command.ScriptLocation' --output text --profile awsds-infra-prod --region us-west-2
       ```

       ```bash
       aws glue get-job --job-name awsds-prod-app-etl-undeclared --profile awsds-infra-prod --region us-west-2
       ```

    5. **After the readings**: **[user]** the branch deleted in GitLab; **[Claude⚡]** on the user's word, the
       Sandbox residue, its name read first:

       ```bash
       aws glue get-jobs --query "Jobs[?starts_with(Name, 'app-etl-undeclared-')].Name" --output text --profile awsds-infra-sandbox-1 --region us-west-2
       ```

       ```bash
       aws glue delete-job --job-name <the name> --profile awsds-infra-sandbox-1 --region us-west-2
       ```

       The tag `v0.4.8` stays spent. Step 14 records `v0.4.7`'s values, never the `*-release.auto.tfvars.json`
       of `v0.4.8`'s pipeline. **[Claude]** `terraform-modules/orchestration/workflows.tf`'s comment on
       `RunTheApplicationsGlueJobs` says an undeclared name reaches `CreateJob`; it is brought to the
       reading in the module's next tag.

    **12b. Stage 8 xv: the proxy stopped alone.** Through `v0.4.6` the template's check could not see a
    stopped proxy (read 2026-10-27 and 2026-10-28, Stage 8's log). The `.promotion` check read
    `sts.us-west-2.amazonaws.com`, a name the deploy runner's `NO_PROXY` carries since VPC-SharedServices'
    `egress/` holds an `sts` endpoint (the `vpc-egress` core): the runner's regional `AssumeRole` calls of
    2026-10-26 21:51:42 and 21:51:46 UTC came from `10.30.20.81` through `vpce-0bf41975f9312dbc0`, its
    global ones of 21:51:43 and 21:51:47 from the proxy's `44.244.33.52`. Under the job's `set -eu`, a
    failed `code="$(curl …)"` also ends the script with curl's own status before the `if`: on the laptop,
    against a proxy that does not answer, the old check exited 28 after 20 s with nothing printed, and with
    the STS name in `NO_PROXY` it read `302` in 1 s and passed. A `.promotion` job of `v0.4.6` would pass
    the check and fail at its first call through the proxy, `uv run`'s download from PyPI, since the deploy
    image holds no project environment and the runner mounts no uv cache. The fix rides step 4's merge
    request: both checks read the SageMaker API, which VPC-SharedServices holds no endpoint for (Stage 7
    decision 9), with `|| true` inside the substitution; against a proxy that does not answer, the fixed
    check printed the FATAL line and exited 1 after 20 s (2026-10-28).

    The laptop is on the split-tunnel profile: under the monitored one a stopped proxy leaves it no path to
    AWS ([`vpn.md`](vpn.md) §C7), and step 3's start could not reach EC2. While the proxy is stopped no
    runner and no space reaches the internet; GitLab answers through the tunnel, `.awsds.internal`
    bypassing the proxy.

    1. **[user] The stop**, the proxy host alone, from the project folder as the infrastructure user
       (`awsds-infra-prod`, account Production, `InfrastructureAccess`); **[Claude]** the host read
       `stopped`:

       ```bash
       ./scripts/slices.py down --env production --only proxy
       ```

       ```bash
       aws ec2 describe-instances --filters Name=tag:Name,Values=awsds-prod-proxy --query 'Reservations[].Instances[].[InstanceId,State.Name]' --output text --profile awsds-infra-prod --region us-west-2
       ```

    2. **[user] The negative**: *Retry* on `staging-check` in 12a's pipeline, already failed, or in
       `v0.4.7`'s when 12a is not run, which the positive turns green again. The job reads Staging's
       `egress/` and nothing else, and every `.promotion` job runs the same check first. Expected about
       20 s after the job starts, before the clone: *"FATAL: no answer through the proxy: is the hub up
       (make hub-up)?"*, exit 1.
    3. **[user] The start**; **[Claude]** the host read `running`, by step 1's command:

       ```bash
       ./scripts/slices.py up --env production --only proxy
       ```

    4. **[user] The positive**, a minute after `running`: *Retry* on the same job, expected *"the proxy
       answers (<code>)"*, the clone's commit and the job green. **[Claude]** both runs' times and lines,
       from the job logs.
13. **The Sandbox half** (N.7.3), Sandbox's `egress/` up since step 2. Stage 19's Sandbox sitting created
    `app-etl-dev`'s database `app_etl` on 2026-11-14 (its step 12) and ran this deploy from a tar with
    `v0.4.6`'s image (its step 13): the workflows `app_etl_app_etl_dev_app_etl` and
    `app_etl_app_etl_dev_app_etl_train`, the run `huQUoGZvttPwAMs` `SUCCESS` in 893 s, and the table
    `app_etl.trades_notional` created. This step redeploys them from the clone with `v0.4.7`'s image, and
    the run writes the table that run created.
    - **[user]** the persona's GitLab token (N.3 step 2); the space, a JupyterLab space of the `dev`
      project, the one for app-etl alone since Stage 19 decision 18 (d), whose domain takes the house
      image first ([`dev-env.md`](dev-env.md) §C6; attached 2026-11-14, Stage 19 item 33), set to `awsds-sandbox-dev-env`
      version 11 (alias `0.10.0`) on `ml.t3.medium` in its settings before *Start*, then a terminal;
    - **[user]** the activation hook's reading, which no build can take, and the endpoint's name:

      ```bash
      type -a aws-smus-cicd-cli; aws-smus-cicd-cli --version; getent hosts airflow-serverless.us-west-2.api.aws; printenv NO_PROXY | tr , '\n' | grep -c .
      ```

      expected `/opt/awsds/bin/aws-smus-cicd-cli` first, 1.0.9, a `10.20.x` address and 73;
    - **[user]** the clone (N.3 step 5's command), then [`sagemaker-application.md`](sagemaker-application.md)
      §D steps 3, 5, 6 and 7 with `scripts/dev-cli.sh` and no `NO_PROXY` export, `JOB_IMAGE_URI` the image
      `v0.4.7`'s `build-image` pushed, by digest;
    - **[Claude]** 2.1's reads (N.3 step 7) and the run to its end, and the proxy's log silent on the name
      over the deploy's minutes:

      ```bash
      aws logs filter-log-events --log-group-name /awsds/prod/proxy --start-time <the deploy's minute, epoch ms> --filter-pattern airflow-serverless --profile awsds-infra-prod --region us-west-2
      ```

14. **[Claude] 3.7**: the four `release.tf`s with `v0.4.7`'s values (the two application slices' tag, image
    digest and bundle SHA256; the two orchestration slices' tag and each workflow's definition and code
    `VersionId`s, from the legs' `*-release.auto.tfvars.json` artifacts), each slice planning `No changes`,
    in a change the user merges; the mirror pushed after the merge.
15. **[user] A GitLab backup** by hand in a Session Manager shell ([`gitlab.md`](gitlab.md) §B), or the timer's
    at 03:00 UTC with the host up; **[Claude]** read in the bucket.
16. **The downs**: **[user]** the token revoked and `git credential-cache exit` in the terminal, every portal
    tab closed, then `make down ENV=sandbox` if step 13 raised it, `make down ENV=staging`, `make down
    ENV=production ONLY=workloads-egress`, `make gitlab-down`, the tunnel down, `make hub-down`; **[Claude]**
    §R on the three profiles, `./aws/cicd.py`, `./aws/orchestration.py`, `make status`, and each step's
    entry in its stage's log.
17. **[Claude⚡] The application removed from `test-experimentation`**, on the user's word, once the
    pipeline has reached Production: the two workflows the `test` deploys created, the Glue job
    `app-etl-4gqfau9xuo6e4w` and the objects under the project's `shared/app-etl/`, each read before its
    delete; their log groups stay under `EXC-10`'s rule. With nothing up, as the infrastructure user in
    **Sandbox Account 1**:

    ```bash
    aws mwaa-serverless list-workflows --profile awsds-infra-sandbox-1 --region us-west-2 --query "Workflows[?contains(Name,'test_experimentation')].[Name,WorkflowArn]" --output text
    ```

#### N.8.3 The warehouse and backup readings, carried by R1

What it closes: `EXC-13`'s Production half, whether the database took the password the admin secret's first
rotation wrote; the free trial's pair of readings around a warehouse sitting; and a GitLab backup before
the newest, of 2026-10-26 22:15 UTC, leaves the bucket on 2026-11-26. A release sitting inside the window
carries the backup, and the Sandbox warehouse's owed items (the waiting list's Warehouse row) can ride the
same hub start, each after its decision. **Read 2026-11-17**: the newest backup is the timer's of
2026-11-16 03:01 UTC, taken during release F's sitting, expiring 2026-12-17 (the bucket's rule expires a
current version after 30 days), so step 4's backup moves to any GitLab sitting before that date; the
secret's `NextRotationDate` read 2026-11-22 01:59:59 UTC on 2026-11-16, never rotated. R1 (N.11.1)
carries every step below on its own raises, after the rotation and before 2026-12-17: steps 2 and 3 on a
Production raise after release G's leg, step 4's backup with GitLab already up. **Run 2026-11-22 in R1**
(Stage 19's log): the rotation with no workgroup, 01:11:55 to 01:17:08 UTC; `--sql` through the rotated secret
at 05:42, 13 pass and 4 notes, so `EXC-13`'s Production half is read and the database follows; the backup by
hand at 02:48:08 and the timer's at 03:00:50, both expiring 2026-12-23. The free trial's readings around it are the user's:
299.18 before, 299.16 after, read 2026-11-22 at 17:41 UTC (Stage 9's log), and 299.16 again the next day, read 2026-11-23.

1. **[Claude] The rotation**, with nothing up, expected `LastRotatedDate` on 2026-11-22 UTC. `TZ=UTC` keeps
   the CLI from printing the dates in the laptop's zone (`SUP-435`):

   ```bash
   TZ=UTC aws secretsmanager describe-secret --secret-id 'redshift!awsds-prod-warehouse-dbadmin' --query '[LastRotatedDate,NextRotationDate]' --output text --profile awsds-infra-prod --region us-west-2
   ```

2. **[user]** the free trial's Production balance; `make hub-up`; then:

   ```bash
   make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift
   ```

3. **[Claude]** `./aws/warehouse.py awsds-infra-prod --sql`: its database half signs in as `dbadmin` through
   the secret, so a session answering means the database took the rotated password, as Sandbox's did
   (2026-10-25); a refusal of the password is `EXC-13`'s finding.
4. **[user]** `make down ENV=production ONLY=workloads-egress,warehouse-compute`; `make gitlab-up RUNNERS=0`, a
   backup by hand ([`gitlab.md`](gitlab.md) §B), `make gitlab-down`; the tunnel down and `make hub-down`.
   **[Claude]** the backup in the bucket and §R. **[user]** the balance after the last half-hour interval
   has closed and again the next day. In R1, N.11.1's steps 3, 5 and 8 replace this step: the backup is
   taken with GitLab up for the tag, step 5 brings `warehouse-compute` down alone, and
   `production/workloads-egress/` stays up for `app-dbt`'s leg.

#### N.8.4 Release F: the CI/CD CLI's legs (Stage 19 steps 4.9 to 4.11)

What it closes: the pipeline's legs deploying `app-etl` with the CI/CD CLI into `deploy-staging`
and `deploy-production`, the chains starting the workflows the CLI creates, and the Terraform path's
retirement. What is written and why is the stage file's
[§Release F as written](../stages/stage-19-smus-native-data-product.md); this section is its order
with the commands. Every apply is the infrastructure user's (`InfrastructureAccess`), on the
user's word naming it, from a checkout that holds PR #291, with `NO_PROXY='*'`, `-input=false` and
`TF_PLUGIN_CACHE_DIR` set ([`terraform-changes.md`](terraform-changes.md) §1). A plan saved on
2026-11-12 is re-made if its slice was applied since.

**With nothing up**, before or after release T (they change nothing its legs use). Steps 1 to 3
were applied on 2026-11-12, 03:40 to 03:42 UTC, on the user's word; a saved plan applies once, so
their commands are the record of what ran:

1. **Both `studio/` slices**, accounts **Staging Account** and **Production**: the fence's warehouse
   half, the person-session deny's growth, Staging's `DESCRIBE` for the integration test,
   Production's `awsds-prod-warehouse-load`. 2 to add, 2 to change in each. **Applied 2026-11-12**,
   2 added and 2 changed in each.

   ```bash
   AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/studio apply -input=false "$HOME/tmp/stage19-f-staging-studio.tfplan"
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/studio apply -input=false "$HOME/tmp/stage19-f-production-studio.tfplan"
   ```

2. **Both `foundation/` slices**: the deploy role's three statements. 1 to change in each; a re-plan
   takes `-var-file=<project folder>/secrets/alerts.auto.tfvars`. **Applied 2026-11-12**, 1 changed
   in each.

   ```bash
   AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/foundation apply -input=false "$HOME/tmp/stage19-f-staging-foundation.tfplan"
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/foundation apply -input=false "$HOME/tmp/stage19-f-production-foundation.tfplan"
   ```

3. **`production/warehouse/`**: 5439 from `deploy-production`'s security group. 1 to add. **Applied
   2026-11-12**, the rule `sgr-021fb49c3c05b5697`.

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/warehouse apply -input=false "$HOME/tmp/stage19-f-production-warehouse.tfplan"
   ```

   **[Claude] reads** after the three: each re-plan `No changes`, `./aws/deploytargets.py`, and each
   project role simulated on `redshift-data:ExecuteStatement`, `sqlworkbench:CreateConnection` and
   `redshift-serverless:GetCredentials`, with a person's session beside the worker's. **Read
   2026-11-12**, 03:44 to 03:52 UTC: the five re-plans `No changes`; the instrument's 42 rows
   `pass`, `DT-13` and `DT-14` among them; Production's role `allowed` on `GetCredentials` as a worker
   and `explicitDeny` as a person, `explicitDeny` on the other two either way; Staging's role
   `explicitDeny` on the three (Stage 19's log).
4. **The lint**: the pull request in `awsds-workflows` from the patch of 2026-11-12, the user's
   merge, and `AWSDS_WORKFLOWS` in `examples/app-etl/.gitlab-ci.yml` moved to that commit. **Done
   2026-11-12**: [PR #25](https://github.com/felipenoris/awsds-workflows/pull/25) merged as `196acee` and the pin moved; the lint taken from the pin answers `ok: 9 arquivo(s)` on the template.

**After release T's sitting and the Sandbox sitting** (§N.8.2; the stage file's items 16 to 20 and
its 1.5): `product.json` brought to what the `dev` project for app-etl alone owns, the stage file's §The
Sandbox sitting, in order, step 17: expected `trades-notional` in `dataProducts` beside the asset, and no
form type, since the export carries those the project owns (item 22). **Done 2026-11-15**, before release
T's sitting: the export carries the asset and the data product with no form type, and `product.json`
requires both.

**The promotion sitting**, the hub and GitLab up and `make up ENV=staging`:

5. **`staging/chains/`**, account **Staging Account**. Staging's `orchestration/` and
   `app/app-etl/` are down since its last `make down`; a plan that reads anything to destroy there
   stops the step. 18 to add. **Re-planned 2026-11-15** at 19:32 UTC with 2026-11-12's actions, that plan
   kept as `stage19-chains-staging-1112.tfplan`; both slices read empty by `state list` the same day.

   ```bash
   AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/chains apply -input=false "$HOME/tmp/stage19-chains-staging.tfplan"
   ```

6. **[user] The mirror and the template's merge request** from `examples/app-etl/` at `main`, then
   the tag. `bundle` fails a bundle whose catalog is not `product.json`'s; `staging-gate` is the
   user's; `staging-check` reads the egress and the project; `staging-deploy` runs the CLI;
   `staging-test` starts both chains and reads the report and the table; `staging-model` serves the
   model as the project's role. **[Claude] reads** the stage file's xxix to xxxi from the jobs' logs
   and Staging's trail. **Ran 2026-11-15 as `v0.5.0`** (pipeline #123): `staging-deploy` failed on the
   data product, a target's first import (`SUP-369`), after creating the two workflows in
   `deploy-staging`. Decision 25 (b) adds `staging-catalog` and `production-catalog`, and the next tag is
   `v0.5.1`, in this order:
   1. **Both `foundation/` slices**, accounts **Staging Account** and **Production**: the deploy role's
      `StartTheProjectsSourceBeforeTheSecondImport`, 1 to change in each, planned 2026-11-15; a re-plan
      takes `-var-file=<project folder>/secrets/alerts.auto.tfvars`. **Applied 2026-11-16**, 00:00 to
      00:01 UTC, 1 changed in each, both re-plans `No changes`.

      ```bash
      AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/foundation apply -input=false "$HOME/tmp/stage19-d25-staging-foundation.tfplan"
      ```

      ```bash
      AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/foundation apply -input=false "$HOME/tmp/stage19-d25-production-foundation.tfplan"
      ```

   2. **[user] This repository's pull request merged and the mirror pushed**: the legs clone
      `awsds/infrastructure` at its default branch, so `deploy-application.py --catalog-follow-up`
      reaches them through the mirror alone.
   3. **[user] The template's merge request** from `examples/app-etl/` at the merged `main`, then the
      tag `v0.5.1`. `staging-deploy` admits the first import and writes `STAGING_CATALOG_PENDING=true`;
      `staging-test` runs both chains, the first writing the product table; `staging-catalog` starts
      `deploy-staging`'s source, waits for `trades_notional` in the project and deploys again, failing
      on any failed item. `v0.5.0`'s two workflows are updated in place.

   **Ran 2026-11-16 as `v0.5.1`** (pipeline #126): `staging-deploy` failed on the stage-variables
   parameter's name (`SUP-067`), moved to `/datascience/<env>/…` and retried green; in `staging-test` the
   `app-etl` chain passed and `app-etl-train` failed on `DescribeTrainingJob` (`SUP-267`). A retry of
   `staging-test` reuses the pipeline's execution names, which Step Functions refuses once an execution
   has ended, so the next tag is `v0.5.2`:
   4. **Both `studio/` slices**, accounts **Staging Account** and **Production**: the workflows grant's
      training pair; the description changes, so the policy and its attachment are replaced, 2 to add
      and 2 to destroy in each, planned 2026-11-16. **Applied 2026-11-16**, 01:20 to 01:21 UTC, both
      re-plans `No changes`.

      ```bash
      AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/studio apply -input=false "$HOME/tmp/stage19-training-staging-studio.tfplan"
      ```

      ```bash
      AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/studio apply -input=false "$HOME/tmp/stage19-training-production-studio.tfplan"
      ```

   5. **[user] This repository's pull request merged and the mirror pushed.**
   6. **[user] The template's merge request** from `examples/app-etl/` at the merged `main`, where
      `staging-test` names its executions `$CI_COMMIT_TAG-$CI_JOB_ID-<chain>`, then the tag `v0.5.2`. The
      jobs run as in sub-step 3; `staging-deploy` writes `STAGING_CATALOG_PENDING=true` only if the import
      still fails on the data product alone.
7. **`production-check` fails once**, on the membership: the call creates `awsds-deploy-prod`'s
   group profile, whose id **[Claude] reads** from the domain's account (`datazone
   search-group-profiles --group-type IAM_ROLE_SESSION_GROUP` as `awsds-infra-data`, the profile whose
   `rolePrincipalArn` is the role). No profile names the role on 2026-11-15. **[user]**, account
   **Production**:

   ```bash
   NO_PROXY='*' aws datazone create-project-membership --domain-identifier dzd-d8yrvx1ko7im6o --project-identifier d7qcazihvr3s7k --designation PROJECT_OWNER --member groupIdentifier=<the group's id> --profile awsds-infra-prod --region us-west-2
   ```

   Then the job again, `production-gate`, and, with `make up ENV=production ONLY=workloads-egress`,
   `production-deploy`: the bootstrap creates the three workflows and runs `app-etl` to its end
   (xxviii), and the product is listed. The deploy admits the first import, and `production-catalog`
   deploys again after the project's source: the bootstrap runs `app-etl` a second time, whose
   `publish` lists the asset's revision with `dev`'s description, README and classification.
8. **Production's cut-over, once that deploy is green.** The chain layer's names are the same in the
   old slice and the new, so the old goes first; the CLI's workflows are untouched by it. As
   `awsds-infra-prod`: a destroy plan of `production/orchestration/` (41 read on 2026-11-12) and of
   `production/app/app-etl/` (3), each read and applied; then `production/chains/` re-planned (24)
   and applied. **[Claude] reads** a chain started by hand against xxix.
9. **A warehouse sitting** (`make up ENV=production ONLY=workloads-egress,warehouse-compute
   GROUPS=redshift`): as the admin, in `governed`, `GRANT ROLE gov_trades_rw TO
   "IAMR:user-project@<project id>";`, the user the project role's `RedshiftDbUser` tag names for the
   Glue job's session (`SUP-205`), preceded by `CREATE USER "IAMR:user-project@<project id>" PASSWORD
   DISABLE NOCREATEDB NOCREATEUSER;` when the job has never connected; `production-warehouse-ddl`; the
   chain `app-etl-warehouse` started by hand and read against xxxii; `make down` after. `production-warehouse-ddl` is a manual job of the tag's
   pipeline on the deploy runner, so this step runs in the promotion sitting, GitLab up, after step 8;
   from 2026-11-22 the same raise carries N.8.3's `EXC-13` reading. **Ran 2026-11-16** in release F's
   sitting: xxxii read yes on the chain's second run, the first refused at the schema before the grant
   reached the job's user.
10. **The retirement**, a pull request after both targets ran release F: the stage file's item 31.
    **Done 2026-11-17**: PR #308's five saved plans applied from its branch, the pull request merged at
    02:13 UTC.

#### N.8.5 Release G: the data product in Production (Stage 19 decision 26 (b))

What it closes: Production's `publish` task owning the product's data product, the domain's one
`trades-notional`, created over Production's asset and listed. What is written and why is the stage
file's [§Release G as written](../stages/stage-19-smus-native-data-product.md). It runs after N.8.4's
step 8, in R1 (N.11.1), with the hub and GitLab up with the build runner for its tag (`make gitlab-up
BUILD=1`: a tag pipeline's untagged jobs run on the build runner alone, [`gitlab.md`](gitlab.md) §U), and
each act below names its identity. **Run 2026-11-22 in R1** (Stage 19's log): steps 2, 4 and 5, `v0.6.0` on
`57f2fac`, pipeline #138 through both targets, Production's `publish` creating `trades-notional`
(`anph2bq7uigqa8`) and its listing `dr8t27tte8ezdc`; `production-register`, `-approve`, `-transform` and
`-warehouse-ddl` left `manual`, the model half being R2's.

1. **[user] `app-etl-dev`'s data product deleted**, `trades-notional` (`5070mjwdvjwp3k`), which was
   never published: in the portal as the project's owner (the project's data products, *Delete*), or
   as Sandbox's `InfrastructureAccess`, a contributor of the project, whose delete DataZone admits
   (measured 2026-11-16). The SSO user is the infrastructure user, account
   **Sandbox Account 1**, permission set `InfrastructureAccess` through `awsds-infra-sandbox-1`:

   ```bash
   NO_PROXY='*' aws datazone delete-data-product --domain-identifier dzd-d8yrvx1ko7im6o --identifier 5070mjwdvjwp3k --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   **[Claude] reads** the name free: `get-data-product` on the id answers `ResourceNotFoundException`,
   and `search --search-scope DATA_PRODUCT --owning-project-identifier ceweti7jbiu1hs` names no item
   (`Search` refuses that scope without a project, `SUP-371`). The tag's `bundle` job then exports the
   asset alone, which `product.json` requires. **Done 2026-11-16**, 06:03 UTC, through the CLI.
2. **[user] This repository's pull request merged and the mirror pushed.** The leg's
   `deploy-application.py` reads a first import on the asset's conflict from then on, release F's
   logs read as before. **PR #307 merged 2026-11-16** as `c5e1718e`; the mirror waits for GitLab. **Pushed
   2026-11-22 in R1**: step 4's template merge request carried it, `07348ff..57f2fac` (Stage 19's log).
3. **`production/studio/` re-planned and applied**, by Claude on the user's word naming it, from a
   checkout of the merged `main` (Lesson 79): account **Production**, the infrastructure user,
   `InfrastructureAccess` through `awsds-infra-prod`. No run of Production's workflows may be in
   progress: the description's change replaces `awsds-prod-workflows` and its attachment, so for
   seconds the project role holds no workflows grant. Planned 2026-11-16: 2 to add, 2 to destroy;
   `staging/studio/` re-plans `No changes`.

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/studio plan -input=false -out="$HOME/tmp/stage19-g-production-studio.tfplan"
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/studio apply -input=false "$HOME/tmp/stage19-g-production-studio.tfplan"
   ```

   **[Claude] reads** the role's policy at its new version: seven statements, the last
   `CreateTheProductsDataProductInTheProjectsDomain`, and the slice re-planning `No changes`.
   **Re-planned 2026-11-16** at 06:33 UTC from `c5e1718e`'s tree into the file above: *"Plan: 2 to add,
   0 to change, 2 to destroy"*, the new statement among the policy's; `staging/studio/` `No changes`. The
   saved plan goes stale with any apply of the slice before it. **Applied 2026-11-17**, 13:11:44 to
   13:11:57 UTC, from the plan re-saved at 05:06 UTC from `main` at `80e996f5`
   (`$HOME/tmp/review-production-studio.tfplan`), with no Production run in progress: *"Apply complete!
   Resources: 2 added, 0 changed, 2 destroyed."* The re-plan at 13:12:44 UTC reads *"No changes"*, and the
   policy is at `v1`, seven statements, the last `CreateTheProductsDataProductInTheProjectsDomain`. The IAM
   simulator answers nothing on the new pair, as on `StartDataSourceRun` (`SUP-008`): step 5's trail is the
   measurement.
4. **[user] The template's merge request** from `examples/app-etl/` at the merged `main`, then the tag
   `v0.6.0`. `staging/egress/` raised before the tag and destroyed after the Staging leg (Stage 8
   decision 27); `production/workloads-egress/` raised before `production-gate`. Each slice also creates
   its `athena` endpoint, Stage 20 decision 15 (a)'s line, once that line is on `main` (Lesson 69): 18 to
   add in each plan of 2026-11-18, where 17 was. Both targets hold their assets since `v0.5.2`, so each
   import revises the asset by name and admits nothing, and `staging-catalog` and `production-catalog`
   end at once. **The merge request read 2026-11-16**:
   GitLab's `main` holds `ced09fe4:examples/app-etl` (`07348ffa`, the tag `v0.5.2`), so it carries
   `git diff ced09fe4 c5e1718e -- examples/app-etl`, eight files: `.gitlab-ci.yml`'s and
   `manifest.yaml`'s comments, `README.md`, `code/app_etl_tasks.py`, `product.json` requiring the asset
   alone, both test files and the two arguments in `workflows/app-etl.yaml`; the tree `3b43b395…`, 28
   blobs.
5. **[Claude] reads** Production's leg: the bootstrap run's `publish` creating `trades-notional` in
   `deploy-production`, its one item Production's asset `da1fycta6l71n4`, the data product's listing
   `ACTIVE` at its revision (the task's XCom), and the trail's `CreateDataProduct` and
   `CreateListingChangeSet` as the project role with no error, which settles the resource DataZone
   authorizes them against. From Sandbox, the listing found by a search of the catalog; 4.12's
   subscription requests it. `production-register`, `-approve` and `-transform` stay `manual`: the
   newest training job in Production is release T's (the stage file, §The sittings that follow).

### N.9 The combined Sandbox sitting, prepared 2026-11-19

Written with nothing up on 2026-11-19, when the user asked for the sitting that closes the most steps with
the least environment. It holds N.6 items 4 and 7: 6d's Sandbox items and Stage 20's sitting A on day 1,
Stage 17's sittings B and C with its passes 2, 3 and 5 on days 2 and 3, and 6e 6.4, which the user took
out of day 3 on 2026-11-22. It raises the hub and
`sandbox/egress` alone: no GitLab, since an application reaches a space as a tar built on the laptop; no
Staging or Production egress; and no warehouse, which N.10 raises. `make status` read 0.0000 USD/h at 14:49 UTC that day. The
pre-flight ran the same afternoon with nothing up, each block's by the session holding its stage, the
readings in its stage log: Stage 20's (pull request #335), Stage 17's (#336) and 6d's (#337). Each stage
file holds its block step by step; this section holds the days, the raises and the lowerings. Every command
runs as the infrastructure user (`InfrastructureAccess`) unless it names another identity, and each write
is Claude's on the user's word naming it, the other sessions on the laptop told first.

The blocks add up to about twenty-one and a half hours, so the sitting runs on three days. Each day raises the groups its
blocks call and ends at zero burn: a night of fourteen hours with the hub and `sandbox/egress` up costs
about 3 USD, against 0.36 to 0.87 USD for the next day's Config cycle.

#### N.9.1 What comes before the sitting

- **[user] The merges** of this section's pull request and of #335, #336 and #337, so every apply runs
  from `main` (Lesson 79). Done 2026-11-19.
- **[user] With nothing up:**
  - Stage 20 2.1: the database `app_dbt` in `app-dbt-dev` and the editor's probe. The database's source
    then runs daily at the minute of its creation, which the sitting's runs keep clear of.
  - Stage 17 0.9's portal reading, before day 2; `app-ml-dev`'s MLflow App by 1.5's path, before day 3. An
    MLflow App bills nothing at rest. Created 2026-11-22 from the project's gallery (N.12.5).
  - 6d 7.6's second identity, `eighth-experimentation`'s contributor, signed in from a browser profile of
    its own; and the window for 6d 7.5's monitored profile, which moves the laptop's network for every
    session.
  - The laptop's client for 6d 7.5 to 7.7 and `proxy-on` in `~/.zshrc` (N.12.4), neither on the laptop on
    2026-11-20.
- **6d decision 6's apply** of `production/networking/` ran on 2026-11-20 with nothing up (N.6 item 3); day 1
  reads its effect.
- **`sandbox/ml/`'s statements** for endpoint configurations, endpoints and pipelines (Stage 17 decision 7)
  ran from `main` on 2026-11-20 with nothing up (N.6 item 3).
- **[Claude] With nothing up:** the archives of `app-ml` and `app-genai` from `main` on day 3's eve. Built
  2026-11-22 from `77fc285a` under `$HOME/tmp/stage17-day3/`, with `app-ml.env` and `app-genai.env` (N.12.5);
  built again if `main` changes `examples/app-ml/` or `examples/app-genai/` before day 3. Done
  2026-11-19: Stage 20 4.5's workflow and its second tar (pull request #335); Stage 17 7.4's evaluation
  dataset, and `examples/sandbox-ml`'s scripts read against the house image's lock (#336).

#### N.9.2 The days

| Day | Raise | Blocks | Hours |
|---|---|---|---|
| 1 | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa` | 6d decision 6's render and reading; Stage 20's sitting A; 6d 4.7, 7.6, 7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half. Ran 2026-11-21 to 7.6; the rest rides day 3's end (N.9.3) | about 6.5 |
| 2 | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent` | Stage 17's sitting B with 2.3 to 3.2, and pass 7. Ran 2026-11-21 and 22 (N.9.4) | about 8 |
| 3 | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent` | Stage 17's sitting C and pass 5; verification xxiv's `Retrieve`; then 6d's remainder of day 1 | about 9.5 |

A group lasts one apply, so each day's raise names every group its blocks call, and no other. The tunnel is
the user's ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md)). A day ends where the
sitting can stop, and no block depends on a later day's.

#### N.9.3 Day 1: 6d and Stage 20

The blocks are [6d](../stages/stage-06d-unified-studio-remainder.md)'s "The combined Sandbox sitting: 6d's
items in order" and [Stage 20](../stages/stage-20-dbt-lineage.md)'s "Sitting A in order".

1. [Claude] The other sessions told, `make status`; [user] `make hub-up`.
2. 6d decision 6's apply of `production/networking/` ran with nothing up on 2026-11-20 (N.9.1); [Claude],
   right after `make hub-up`, the day re-plans it, `No changes`. The name reaches Squid at the association's next :00 or :30 with the host running, or at once by
   [Claude⚡] `start-associations-once`; only the count `PX-3` reads on the host proves a render
   (`SUP-071`).
3. [user] `make up ENV=sandbox GROUPS=mwaa` as soon as the hub reads up, beside step 2, which waits on no
   Sandbox slice; [Claude] `make status` after it.
4. [user] The spaces, created at once and each stopped when its steps end: 6d's JupyterLab on `ml.t3.medium` and remote-access
   Code Editor on `ml.t3.large` in `eighth-experimentation`, the contributor's remote-access space and one
   in `test-experimentation`; Stage 20's JupyterLab in `app-dbt-dev`.
5. [Claude] Decision 6's reading: `200 TCP_TUNNEL` on the portal's name from the new app, and no `403`
   after the render.
6. Stage 20's sitting A, once step 7's three runs are launched, its steps between the raise and the downs: 2.2 to 2.5, 3.1 on a split graph
   alone, 3.3, 2.6 if there is room, 3.4 and 4.5. About 3.5 hours, 35 minutes more with 3.1 and 2.6. Pass 3 gives 3.1's
   verdict, which 8.5 owes.
7. 6d 4.7, about an hour, most of it beside step 6: a background run, a schedule and a *Notebook
   Operator* workflow in `eighth-experimentation`, launched before step 6, their trail read in one batch;
   then, after step 6, the `PUBLIC_INTERNET_ONLY` negative from the space, with no deny in Sandbox before
   it: decision 17 (a) as it stands, the user's choice of 2026-11-19. The project role holds
   `datazone:StartNotebookRun` (N.12.3), so a refusal is DataZone's.
8. 6d 7.6 on the split-tunnel profile, about 20 minutes; then 7.5's monitored half in the window the
   orchestrating session announces, about 20 minutes, every shell on `proxy-on`.
9. 6d 7.7 after the portal's logout, read at 5 and 30 minutes, with [Claude] 6.1 (viii)'s Code Editor half
   from the flow log during the wait: about 35 minutes. It comes last because the logout ends every portal
   tab.
10. 6d's step 12: 4.7's schedule deleted, the spaces stopped, the portal tabs closed; then the lowering
    (N.9.6).

**Day 1 ran on 2026-11-21 to step 8**: Stage 20's sitting A whole, and 6d to 7.6. The user deleted the spaces
and lowered the estate before step 9. Step 8's 7.5 half, steps 9 and 10 are 6d's *The remainder after day 1*,
about 75 minutes on the base endpoint set, planned for the end of day 2, the user's choice of 2026-11-21,
left unrun there (N.9.4), moved to the end of day 3 (N.9.5), and left there too on 2026-11-22, the user's
choice, for a later sitting. 7.7's sign-out ends
every portal tab, so it comes after the sitting's last portal work. The deep link is its one method
(`SUP-398`), with Chrome relaunched on the proxy flag under the monitored profile and the copy's portal tab
watched (`SUP-399`).

#### N.9.4 Day 2: Stage 17's sitting B, its passes 2 and 3, and pass 7

The block is [Stage 17](../stages/stage-17-sandbox-machine-learning.md)'s "Sittings B and C as one
Sandbox sitting", its day 2 rows.

1. [Claude] The other sessions told; [user] `make hub-up`, then
   `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent`; [Claude] `make status`.
   `bedrock-agent` is pass 7's alone.
2. Stage 17's sitting B and pass 7: the opening with 1.4's and 0.5's readings and the spaces, 0.3 and 0.7, 1.6,
   2.1, 2.2 (a) and (b), [Claude⚡] the training pair's apply in `sandbox/workflows/`, 2.2 (c), 2.3's
   negatives, 2.4's JumpStart form, 3.1's second run and 3.2's registry, then pass 7. About 6.2 hours. The
   training pair's default flips to `true` in that day's pull request, or the next plan from `main`
   removes it (Lesson 79). 3.3 is read with nothing up after `eighth-experimentation`'s next source run,
   about 17:38 UTC.
3. 6d's remainder of day 1 (N.9.3), the user's choice of 2026-11-21: steps 1 to 4 of 6d's *The remainder
   after day 1*, about 75 minutes that call no group, Stage 17's space stopped when pass 7 ends; 7.7's
   sign-out comes after the day's last portal step.
4. Stage 17's closing reads, `./aws/sandbox-ml.py` and `./aws/catalog.py`, 2.5's `ML-3` among them; the
   spaces stopped and the portal tabs closed, 6d's step 12 with them; then the lowering (N.9.6).

**Prepared 2026-11-21 with nothing up** (Stage 17's log): `make status` at 0.0000 USD/h and every instrument
as expected; the training pair planned again from `main` at `0c78f571` with Terraform 1.17.2 and saved as
`$HOME/tmp/stage17-training-pair-preflight.tfplan`, `0 to add, 1 to change`, which applies while the slice's
state and `main`'s tree have not moved; `sandbox/egress/` planned with the four groups, 33 to add and 24
endpoints; and `$HOME/tmp/stage17-day2-extra_values.json`, the two values the space's clone needs. Readings
that shape the day:
- 3.2 comes about 3.7 hours into the day, so a start before about 13:30 UTC creates the group before
  `eighth-experimentation`'s source run of about 17:38; a later start leaves 3.3 to the next day's run.
- 2.4's JumpStart model defaults to `ml.m5.4xlarge`, which the ceiling refuses; `ml.m5.xlarge` is the
  submission that reads what the form fills.
- Pass 7's knowledge base, evaluation job, flow and chat agent run as the project's Bedrock service role,
  which invokes a model only through an application inference profile tagged with the project; the IDE's
  first use creates one, and `eighth-experimentation` holds Opus 4.5's alone.
- Each project's *Update project* banner, seen at 0.9's reading on 2026-11-21, stays unpressed: the press
  re-deploys the project's `Tooling` environment (`SUP-380`) and is 6d 2.4's after half, which Claude reads
  before and after.

**Day 2 ran on 2026-11-21 to 22** (Stage 17's and 6d's logs): steps 1, 2 and 4, pass 7 with 7.4b's fallback, a
knowledge base node in the existing flow on the user's word, after Agents Classic refused the chat agent
(`SUP-446`); the closing reads at 05:03 UTC and Sandbox's lowering from 05:08 to 05:15. Step 3 did not run,
the user's choice at 04:59 UTC, and rides day 3 (N.9.5) with verification xxiv's `Retrieve` from `jup`. 3.2
created the group at 00:18 UTC, so 3.3 reads `eighth-experimentation`'s source run of about 17:38 UTC on
2026-11-22. The owners' six *Update project* presses, 05:14 to 05:21 UTC, their stacks done by 05:29, gave 6d 2.4's
after half and 2.7's step 8, read by the coordinating session (6d's log).

#### N.9.5 Day 3: Stage 17's sitting C and its pass 5, and 6d's remainder

The blocks are Stage 17's day 3 rows: sitting C, 9.6 and 10.4, then pass 5; then verification xxiv's
`Retrieve`, left by day 2; then 6d's *The remainder after day 1* (N.9.3). The user took
[6e](../stages/stage-06e-claude-code-bedrock.md) 6.4's window, step 2, out of the day on 2026-11-22; it
is owed to a later sitting with `bedrock-base` raised.

1. [Claude] The other sessions told; [user] `make hub-up`, then
   `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent`; [Claude] `make status`.
   `bedrock-agent` is step 4's alone.
2. 6e 6.4's window, not run on 2026-11-22 (the user's decision) and kept here for the sitting that takes
   it, about an hour: one Claude Code session in a space on the default model, a task of
   real length over several turns, and no other Bedrock call in the account.
   Claude marks its start and end in UTC as the user reports them and reads `./aws/bedrock-usage.py` after
   the channels' publication lag. The token volume goes to Stage 12 decision due 2's ceiling, where 6e
   decision 6, taken 2026-11-17, leaves it. Stage 17's 10.4 reading 6, which the user deferred on
   2026-11-22, is moot since 2026-12-04 (Stage 17 10.4 step 6).
3. Stage 17's sitting C: each tar and its `.env` file from `$HOME/tmp/stage17-day3/` uploaded into its
   project's space and unpacked there, the file sourced before the deploy; 9.6, `app-ml` trained,
   registered and scored in `app-ml-dev` (verification lx); then 10.4's deploy and its readings 1 to 6,
   each `sandbox/bedrock/` apply [Claude⚡], both switches back to `false` at the end; then pass 5 in `eighth-experimentation`'s space, the pipeline authored from
   the SDK, run and read back, and the editor's forms (5.1 to 5.4). About 6.2 hours.
4. [user] Verification xxiv: from `jup`, one `Retrieve` on the knowledge base `QWDNVYXADH` through
   `bedrock-agent-runtime`, its output pasted (Stage 17 7.4b). Minutes.
5. 6d's remainder, the steps of 6d's *The remainder after day 1*, about 75 minutes that call no group, on
   the owner's remote-access space `code`, after the day's last apply, so 7.5's monitored window reads no
   terminal traffic of Claude's; Stage 17's spaces stopped first; 7.7's sign-out after the day's last
   portal step.
6. Stage 17's closing reads, `./aws/sandbox-ml.py` and `./aws/catalog.py`, after 7.7; the spaces stopped
   and the portal tabs closed, 6d's step 12 with them; then the lowering (N.9.6).

**Day 3 ran on 2026-11-22** (Stage 17's log), on one raise with N.10's day 1 (N.10.3): steps 1
and 4, and step 3 but 10.4's reading 6, which the user deferred at about 21:26 UTC to step 2's sitting
(`SUP-466`), both switches back to `false` at 21:27:37. Pass 5's pipeline from the SDK ran to the
registry's second version; the visual editor's pipeline had its training job refused by the project boundary, its
definition writing none of the boundary's four settings (Stage 17 verification xii, `SUP-468`), and was deleted on
the user's word at 23:46:38 UTC. Step 2 did not run,
the user's decision. Stage 17's pass 4, offered after step 4, waits for a later sitting, the user's word at
about 22:25 UTC. Step 5 did not run either, the user's choice at about 23:22 UTC (6d's log). Step 6's reads
ran at 23:28 and 23:32 UTC with no app standing, the idle shutdown having deleted `jup`'s at 23:19:09; the
lowering is N.10's day 2's, which shares the raise.

#### N.9.6 The lowering, each day

Every portal tab is closed first (`sagemaker-application.md` §D), then:

```bash
make down ENV=sandbox
make hub-down
make status
```

§R's readings follow. `make status` reads every account's Studio apps, so an app an open page restarted
after the down's hook shows there.

#### N.9.7 The sitting's cost

At [`cost-model.md`](../cost-model.md)'s "Per session" rates:
- the hub's two hosts and two addresses, 0.026 USD/h to 2026-11-21 23:23 UTC, 0.062 from 23:23, when the VPN
  host relaunched as a `t3.medium` (0.0416), 0.0724 from 23:53, when the proxy relaunched as a `t3.small`
  (0.0208), and 0.036 since 2026-11-22 01:16, when the VPN host returned to a `t3.nano` (0.0052) (launch
  times read 2026-11-22); and Sandbox's 18 endpoints, 0.180 USD/h, each day;
- the groups' endpoints at 0.010 USD/h each: day 1's one, and six on each of days 2 and 3;
- each space's app, 0.050 USD/h on `ml.t3.medium` and 0.100 on `ml.t3.large`, 6d's remote-access spaces;
- a Config cycle of Sandbox's `[E]` slices each day, 0.36 to 0.87 USD whatever its length.

Before the spaces, day 1 bills about 0.22 USD/h, day 2 0.27, 0.31 after the rebuilds and 0.28 since the VPN
host's return, and day 3 0.28, some 1.4, 2.4 and 2.7 USD of hub and endpoints; with the spaces and the Config
cycle, 2 to 4 USD a day and 9.5 to 11.5 USD for the sitting. The models' tokens, the jobs and the embeddings are
billed apart; Stage 17's training jobs are about five minutes of
`ml.m5.xlarge` each, at 0.23 USD/h.

#### N.9.8 What follows the sitting

N.6 items 6 to 11, in their order: the subscriptions with nothing up, Stage 17 10.5 after day 3, N.10's
two days before 2026-12-19, and R2 (N.11.2) after day 3, 10.5 and N.10's day 1. R1 ran beside day 2 on
2026-11-22, and N.10 waits on no result of day 3.

### N.10 The Sandbox warehouse sitting, prepared 2026-11-19

Written with nothing up on 2026-11-19, the pre-flight of N.6 item 9 (pull request #339). It joins 5b's
test and re-plan, 6h's owed negatives and readings, Stage 19's pass 5 and Stage 21's passes 2 to 5, with
Stage 17's pass 4 and Stage 20's pass 5, which call no warehouse. Each day raises the hub and one `make up
ENV=sandbox GROUPS=redshift`, which brings `sandbox/egress/` with the `redshift` group, the warehouse's
compute and `sandbox/probes/`, and day 1 adds `mwaa` for Stage 20's run: no GitLab, no Staging or
Production egress. It shares no hub start with N.9, whose days already run six to seven hours. `make status` read 0.0000 USD/h
at 21:46 UTC that day. Each stage file holds its block step by step under "The Sandbox warehouse sitting",
and its stage log the readings; this section holds the days, the raises and the lowerings. Every command
runs as the infrastructure user (`InfrastructureAccess`) unless it names another identity, and each write
is Claude's on the user's word naming it, the other sessions on the laptop told first.

The blocks add up to about fifteen hours, so the sitting runs on two days. Each `make up` creates a new
usage limit, so each day starts at zero of its 10 RPU-hours.

#### N.10.1 What comes before the sitting

- **[user] The merges** of pull request #339 and of this section's, so every apply runs from `main`
  (Lesson 79). Done 2026-11-20.
- **[Claude⚡] `sandbox/warehouse/` applied from `main`**, with nothing up, on the user's word naming it:
  Stage 19 5.2's door, the access role's catalog read and `lakeformation:GetDataAccess`, which the user
  chose on 2026-11-19 (*"Sim, escreva"*, in the pre-flight's session) and pull request #339 writes,
  planned `0 to add, 1 to change, 0 to destroy`. The role held neither piece: simulated that day,
  `glue:GetTable` read `implicitDeny` on Sandbox's and Production's `trades_notional` and `allowed` on the
  lake's table, the control. Done 2026-11-20, 15:57:30 to 15:57:40 UTC, on the user's *"autorizo o apply no
  warehouse"*, re-planned `No changes`.
- **The subscriptions** (N.6 item 6): [user] Stage 19's pass 5 and Stage 20's read the product through
  `eighth-experimentation`'s and `app-dbt-dev`'s subscriptions, requested and approved with nothing up on
  the listing R1's Production leg created on 2026-11-22; [Claude] Stage 20 5.1's model, archive and tar
  once 5.0's fulfilment names the resource link, before day 1. Done 2026-11-22:
  `$HOME/tmp/stage20/app-dbt.tar`, from `2de42b7a` on `claude/stage-20-5.1-notional-by-desk-prod`, a branch
  no tag carries (Stage 20 5.1).
- **N.9's day 2**: Stage 17's pass 4 serves the version 3.2 registered, approved on 2026-11-22.
- **`sandbox/ml/`'s endpoint statements** (Stage 17 decision 7) ran from `main` on 2026-11-20 with nothing
  up (N.6 item 3): pass 4 creates an endpoint configuration and an endpoint.
- **[user] With nothing up:**
  - 6h decision 8 (a)'s window, taken 2026-11-22 as standing: pull request #363, merged 2026-11-22 at
    03:24 UTC, which also gives 5.2b's network door (N.12.4).
  - Sandbox's free-trial balance, before the sitting, after each day and the next day.
- **[user] The identities**: `eighth-experimentation`'s contributor in a browser profile of its own (6h
  0.4); the Data Scientist User signed in (6h 5.4).

#### N.10.2 The days

| Day | Raise | Blocks | Hours |
|---|---|---|---|
| 1 | `make hub-up`, `make up ENV=sandbox GROUPS=redshift,mwaa` | 5b; 6h to 0.4's portal half; Stage 19's pass 5 to 5.3; Stage 17's pass 4; Stage 20's pass 5 | about 7.5 |
| 2 | `make hub-up`, `make up ENV=sandbox GROUPS=redshift` | Stage 21's passes 2 to 5 and their closing reads; Stage 19's 5.4 with Stage 21's rollback; the subscriptions revoked | about 7.5 |

A breach of the usage limit deactivates the compute until its amount is raised; Stage 17's and Stage 20's
blocks call no warehouse, so they run on through one. The amount is the user's value: on a breach the
warehouse's remaining steps wait for the user's word on a raise for the day, a write, or move to day 2.

#### N.10.3 Day 1: 5b, 6h, Stage 19, Stage 17's pass 4 and Stage 20's pass 5

The blocks are the sections titled "The Sandbox warehouse sitting" in
[5b](../stages/stage-05b-redshift-serverless.md), [6h](../stages/stage-06h-redshift-connection.md) and
[Stage 19](../stages/stage-19-smus-native-data-product.md), then
[Stage 17](../stages/stage-17-sandbox-machine-learning.md)'s pass 4 and
[Stage 20](../stages/stage-20-dbt-lineage.md)'s pass 5.

1. [Claude] The other sessions told, `make status`; [user] `make hub-up`, `make up ENV=sandbox
   GROUPS=redshift,mwaa`; [Claude] `make status`.
2. [user] The spaces, each stopped when its steps end: a JupyterLab on `ml.t3.medium` in
   `eighth-experimentation` (6h 5.3, Stage 19's pass 5, Stage 17's pass 4), one in `test-experimentation`
   (6h 5.2b) and one in `app-dbt-dev` (Stage 20's pass 5).
3. [Claude] 5b's steps 1 and 2: `./aws/warehouse.py awsds-infra-sandbox-1 --sql`, then the re-plan of
   `warehouse-compute/`. A change in that plan stops every apply to the slice for the day, the wide tag's
   included. About 15 minutes.
4. [user; Claude] 6h's step 1, the editor's first session on `sandbox`, then 5b's step 3, the
   `max_query_execution_time` test. About 40 minutes.
5. 6h's steps 2 to 10: 5.2, 5.2a's owed half, 5.3, 5.4, 5.1's before half; [Claude⚡] the standing apply,
   `sandbox/warehouse/` then `warehouse-compute/`; 5.2b; 5.1's after half from `app-dbt-dev`'s space; 0.4's
   portal half. About 2 hours 10 minutes.
6. Stage 19's pass 5, steps 1 to 6: the session, `USAGE ON DATABASE awsdatacatalog`, 5.2's read with
   DataZone's grant alone (xiii), 5.1's Lake Formation half only on its refusal, the copy and the view, and
   5.3's source, which is Stage 21's 2.2. About 1 hour 25 minutes.
7. Stage 17's pass 4, 4.1 to 4.6: the endpoint from the SDK, which stays up after the sitting (decision
   6), the portal's form, the batch transform, the serverless and GPU negatives. About 2 hours. Simulated
   on 2026-11-20 as `eighth-experimentation`'s project role: `CreateModel`, `CreateEndpointConfig`,
   `CreateEndpoint`, `CreateTransformJob` and `CreatePipeline` `allowed` with the project's tag on the
   resource, and the GPU's endpoint configuration `explicitDeny` by the project boundary.
8. Stage 20's pass 5, 5.2 and 5.3: the model over the subscribed table deployed from 5.1's tar and run
   from `app-dbt-dev`'s space by 2.2's and 2.3's commands, its read and its graph read, then the listing's
   *Lineage* tab as a member of another project. About 45 minutes.
9. [user] Every space stopped and every portal tab closed, then the lowering (N.10.5). 5.1's grants, the
   copy and both subscriptions stay for day 2, whose 2.1 reads the copy and 3.3 the read in place.

**Day 1 ran 2026-11-22** beside N.9's day 3, on one raise (N.6 item 9): steps 1 to 5 and 8, and step 6 to
Stage 19's step 5, its step 6 moved to day 2 (`SUP-460`). Step 7, Stage 17's pass 4, did not run: it waits
for N.6 item 7's later Sandbox sitting (N.12.1), which raises no warehouse. Step 9's lowering was day 2's,
which shared the raise.

#### N.10.4 Day 2: Stage 21

The blocks are [Stage 21](../stages/stage-21-redshift-s3-data-products.md)'s "The Sandbox warehouse sitting:
passes 2 to 4 in order" and its §5.

1. [Claude] The other sessions told; [user] `make hub-up`, `make up ENV=sandbox GROUPS=redshift`; the
   spaces in both projects.
2. Stage 21's block, steps 1 to 7: pass 2 from 2.1, its 2.2 run again as Stage 19's step 6 (the source of
   day 1 deleted first, `SUP-460`), the consumer's workgroup by 1.5's applies in 2.4's order
   and its removal by 2.9's, pass 3, pass 4 with 4.5's transfer role and then its key statement in
   `sandbox/data/` applied (decision 4 (b)) and 4.8 at once, then the
   closing reads (`list-workgroups`, `describe-clusters`, `WH-8`). About 4 hours 30 minutes. Then Stage
   21's pass 5: the prefix published from the `eighth-experimentation` space, the product requested from a
   `test-experimentation` notebook, approved, read and revoked, about two hours with the revocation's
   five-minute wait. **Run 2026-11-22 and 23** to the closing reads, 01:53 UTC (Stage 21's log):
   passes 2 to 4 with 4.8; pass 5 not run, moved to a Sandbox sitting with no warehouse (N.12.1).
   **Pass 5 run 2026-11-23** in this day's rest with no warehouse, from 5.1's upload to rollback item 6,
   the lowering ending 18:23:12 UTC (Stage 21's log).
3. [user] Stage 19's 5.4 with Stage 21's rollback item 5: 5.1's grants revoked, then the view and the
   tables that item names dropped, `lab` kept (6h 6.4, taken 2026-11-22); then the subscriptions of N.6 item 6
   revoked, Stage 19 4.12's (by its 2.5) and Stage 20 5.0's, each read on both sides. Then the lowering
   (N.10.5). **Run 2026-11-23**: 5.4 and rollback item 5 from 01:57 to 01:58 UTC; 4.12's subscription
   `3yzd1cn5n0sumo` and 5.0's `6n3yg1rsytsemo` revoked at 02:18:14 and 02:20:52 UTC during the lowering,
   which ran from 02:15:48 to 02:27:56 (the Stage 19, 20 and 21 logs).

#### N.10.5 The lowering, each day

Every portal tab is closed first (`sagemaker-application.md` §D), then:

```bash
make down ENV=sandbox
make hub-down
make status
```

§R's readings follow. `make status` reads no Redshift workgroup, so day 2's closing reads stand for the
consumer's workgroup and the managed compute, which no slice holds.

#### N.10.6 The sitting's cost

At [`cost-model.md`](../cost-model.md)'s "Per session" rates:
- the hub's two hosts and two addresses, 0.036 USD/h (N.9.7), Sandbox's 18 endpoints, 0.180, the
  `redshift` group's one, 0.010, and `sandbox/probes/`, 0.008: about 0.23 USD/h each day before the spaces,
  0.24 on day 1 with the `mwaa` group's endpoint;
- each space's app, 0.050 USD/h on `ml.t3.medium`, three of them on day 1;
- Stage 17 4.1's endpoint, hosting `ml.m5.large` at 0.115 USD/h from its creation until the member deletes
  it (decision 6), 2.76 USD a day, which neither `make status` nor `make down` reaches;
- a Config cycle of Sandbox's `[E]` slices each day, 0.36 to 0.87 USD;
- the warehouse: 1.44 USD per query-hour at 4 RPUs and 2.88 at 8, nothing idle, each day capped at 10
  RPU-hours, 3.60 USD; 6h's full day of 2026-10-10 burned 2.44 USD;
- Stage 21's consumer workgroup at the same rate with its 4 RPUs locked, and its decision 3 (b)'s managed
  compute, whose base capacity is unread: at 128 RPUs a query's 60-second minimum costs 0.77 USD. Neither is
  under the usage limit.

With the warehouse's queries running, a day bills about 1.7 USD/h. The days come to about 4.5 and 5 USD,
some 9.5 USD for the sitting, between 6.5 and 13, the managed compute the widest term and 4.1's endpoint
apart. The trial absorbs the
warehouse's share to 2026-12-19; whether it covers the two other compute objects is a reading. **Read
2026-11-23** (5b's log): it covers both, the consumer's workgroup's 960 RPU-seconds (0.10 USD) and the managed
compute's 23,040 (2.30 USD), of the 3.22 USD the balance fell after day 1's reading.

#### N.10.7 What follows the sitting

1. **R2** (N.11.2), after N.9's day 3, Stage 17 10.5 and this sitting's day 1 (N.6 items 7 to 10), #321
   merged on 2026-11-22: Stage 20 orders its pass 8 after pass 5.
2. The bill halves after 2026-12-19: 5b's verification x and 6h's xii; Stage 19's close (its sitting 12);
   Stage 21's close.

### N.11 The release sittings, read 2026-11-20

Written with nothing up on 2026-11-20 (N.6), R4 on 2026-12-04. Every owed step that needs GitLab is on a
release sitting, each raising the hub, GitLab with the build runner and the targets' egress once for every tag it carries:
a tag pipeline's untagged jobs run on the build runner alone, so each is `make gitlab-up BUILD=1`
([`gitlab.md`](gitlab.md) §U), and `BUILD=1` lasts one apply. Each stage file holds its steps; this section
holds the order, the raises and the lowerings. Every command runs as the infrastructure user
(`InfrastructureAccess`) unless it names another identity, and each write is Claude's on the user's word
naming it, the other sessions on the laptop told first.

#### N.11.1 R1: release G, the rotation's reading and the GitLab chores

After 2026-11-22 01:59:59 UTC, the admin secret's first scheduled rotation in Production, and before
2026-12-17, when the newest GitLab backup leaves the bucket. It needs no Sandbox day before it, and
`app-dbt`'s release joins it only after N.9's day 1.

**Run 2026-11-22**, from 02:00 to 06:14 UTC (Stage 19's log; Stage 12's for 2.2, 6d's for the image pin):
steps 1 to 5 and 8. Steps 6 and 7 moved to R2's opening, the user's choice (N.11.2). Step 3's merge
request and release G's reached GitLab with step 2's password rotation unconfirmed; the user answered on
2026-11-22 that the admin user's password was changed in this sitting, its order against the pushes unstated
(Stage 19's log). N.6 item 6, Stage 19 4.12's and Stage 20 5.0's requests, is left for after
the sitting, with nothing up: pass 8 being R2's, 5.0 waits on no `bundle` job, and R2's tag first deletes
pass 5's table asset (Stage 20 8.6, N.11.2 step 2), 5.0's link revoked on 2026-11-23 before any import. The build runner was terminated at 02:41:40 by an apply without `BUILD=1` and raised again at 04:01:22,
so step 4 now reads it before the tag.

1. [Claude] With nothing up: N.8.3 step 1, `LastRotatedDate` on 2026-11-22; the other sessions told;
   `make status`. [user] Production's free-trial balance.
2. [user] `make hub-up`, `make gitlab-up BUILD=1`, the tunnel ([`gitlab.md`](gitlab.md) §U); the local
   user's password rotated before the first push (N.8.2 step 3).
3. [user] With GitLab up, in any order: a backup by hand ([`gitlab.md`](gitlab.md) §B), which [Claude] reads
   in the bucket; 6d 2.7's step 7, `release/versions.py`'s header by a merge request on `awsds/dev-env`, then
   the mirror (`gitlab/README.md`, *Changing a recipe*); `awsds/app-ml`, `awsds/app-genai` and
   `awsds/app-dbt` created by [`sagemaker-application.md`](sagemaker-application.md) §L's steps 1 to 6,
   with `awsds/infrastructure`'s job-token allowlist admitting each (Stage 20 8.7).
4. [user] Release G, N.8.5 step 4: the mirror at `main`, the template's merge request of eight files,
   `make up ENV=staging ONLY=egress`, [Claude] the build runner read running ([`gitlab.md`](gitlab.md) §U
   step 3), [user] the tag `v0.6.0`; `make up ENV=production ONLY=workloads-egress`
   before `production-gate`, then the gate. [Claude] N.8.5 step 5's readings of Production's leg.
5. [user] After Production's leg, `make up ENV=production ONLY=workloads-egress,warehouse-compute
   GROUPS=redshift`, so no run of the leg meets a warehouse; [Claude] N.8.3 step 3,
   `./aws/warehouse.py awsds-infra-prod --sql`, whose database half signs in as `dbadmin` through the
   rotated secret: `EXC-13`'s Production half. Then [user] `make down ENV=production
   ONLY=warehouse-compute`. In the same wait, N.6 item 6, which needs nothing up: [user] Stage 19 4.12's
   request from `eighth-experimentation` and Stage 20 5.0's from `app-dbt-dev` on the listing the leg
   created, each approved by the Governance Manager once 4.12's membership is in; [Claude] each
   fulfilment read on both sides, then Stage 20 5.1's model, archive and tar over the link 5.0 writes.
   When step 7 runs, 5.0's request waits for its `bundle` job: `app-dbt-dev`'s source imports the link
   as an asset (`SUP-197`), which the bundle would carry and its guard refuse (Stage 20 8.6).
6. [user] [Pull request #321](https://github.com/felipenoris/AWS-DataScience/pull/321) merged, its branch
   having taken `origin/main` by merge (it read `CONFLICTING` on 2026-11-20), so release G's leg ran the
   script it was read with; the mirror pushed at the merge, since the legs clone the scripts from it. The
   pull request teaches `scripts/deploy-application.py`, `scripts/model-chain.py` and their hooks `app-ml`,
   `app-genai` and `app-dbt` (Stage 20 8.1): `--self-check` printed every stage of every application `ok`,
   `app-etl`'s lines as on `main`. The pins read against the lint's release on 2026-11-18, `app-etl`
   (`196acee`), `app-ml` and `app-genai` (`37cb5a6`), each pass at `4613ddc` with their pipelines'
   options. Its successor `4401f91`
   ([pull request #29](https://github.com/felipenoris/awsds-workflows/pull/29), merged 2026-11-21) adds the
   rule `operador`'s refusal of the native notebook operator (Stage 8 5.6, `TM-34`), and the lint at it read
   `ok` for `app-etl`, `app-ml` and `app-genai` on 2026-11-22 (N.12.5), so each application's pin moves to
   `4401f91` at its next tag, `app-etl`'s after release G. **Merged
   2026-11-22 at 13:28:54 UTC** by the user as `81d70158`, after R1, so the mirror's push moves to R2's
   opening (N.11.2 step 1).
7. When N.9's day 1 read Stage 20's passes 2 and 3, 8.5's verdict is written and 8.6's bundle rehearsed:
   `app-dbt`'s first push and branch pipeline (8.7), then its tag `v0.1.0` by 8.8, `staging/egress/` kept
   up from step 4 to the last Staging leg and `production/workloads-egress/` still up. Otherwise R2
   carries it.
8. [user] `make down ENV=staging` after the last Staging leg, release G's `staging-catalog` when step 7
   does not run; `make down ENV=production ONLY=workloads-egress`; `make gitlab-down`; the tunnel down;
   `make hub-down`. [Claude] `make status`
   and §R; [user] Production's free-trial balance after the last half-hour interval has closed, and again
   the next day.

#### N.11.2 R2: the first releases of `app-ml`, `app-genai` and `app-dbt`, and `app-etl`'s model half

After N.9's day 3 (9.6's candidate published, 10.4's readings), Stage 17 10.5's applies (2026-11-23), N.10's day 1,
whose pass 5 Stage 20 orders before pass 8, #321 merged on 2026-11-22, and
[pull request #390](https://github.com/felipenoris/AWS-DataScience/pull/390) merged, whose `examples/` trees
steps 2 and 3 push; before 2026-12-18, since it carries
`app-dbt`'s first release, which R1 left on 2026-11-22, or with that archive moved to dbt 1.12.

1. [Claude] The other sessions told, `make status`. [user] `make hub-up`, `make gitlab-up BUILD=1`, the
   tunnel. Then what R1 left (N.11.1 steps 6 and 7): [user] the keychain's `gitlab.awsds.internal` entry
   erased (N.8.2 step 3) if it still holds the password from before R1's rotation, which the first push shows; #321 merged at `81d70158` (N.11.1 step 6),
   `git pull` on `main` in the project folder and `git push gitlab main`, the mirror the legs clone the
   scripts from, [Claude] read at `origin/main`'s commit ([`gitlab.md`](gitlab.md) §M step 5);
   `awsds/dev-env`'s README row for `default-v0.10.1` by a merge request, then [Claude] its mirror (`./scripts/gitlab-mirror.py awsds/dev-env`,
   `gitlab/README.md`, *Changing a recipe*), which moves `gitlab/mirror.json` past `7f2623b6`. [Claude]
   Before each tag of step 2, the build runner read running ([`gitlab.md`](gitlab.md) §U step 3).
2. [user] Each application's first push, onto its empty project's `main` with no merge request
   ([`sagemaker-application.md`](sagemaker-application.md) §L step 1), its `main` pipeline and its tag, as
   a deployment manager, in this order: `app-dbt`'s `v0.1.0` (Stage 20 8.7 and 8.8), R1 having left it;
   `app-ml`'s (Stage 17 9.7), whose bundle carries the candidate `app-ml-dev` last published;
   `app-genai`'s (10.6), whose `.gitlab-ci.yml` sets no `GATES_UV_PROJECTS`, so its pipeline runs no
   `pip-audit` and no gates tag comes first. The pins of `app-ml` and `app-genai` moved to
   `awsds-workflows` `4401f91` with nothing up on 2026-11-23 (Stage 17's log), the pin `app-dbt` holds.
   `make up ENV=staging ONLY=egress GROUPS=bedrock-base` before the first tag, Staging staying up through
   step 3's leg (this order governs 8.8's lowering); `make up ENV=production ONLY=workloads-egress
   GROUPS=bedrock-base` before the first `production-gate`. `bedrock-base` serves `app-genai`'s
   `staging-check` and 10.6's start of its Production chain, Staging's through the
   `optional_service_groups` variable Stage 17 10.5 gives `staging/egress/` (written 2026-11-23), and a
   `make up` without it destroys the group's endpoints. [Claude] The day of each tag, before it:
   `pip-audit`'s step verbatim on `app-dbt` (`.`) and `app-ml` (`code`) (Lesson 77), a finding holding the
   tag until the lock moves or `sagemaker-application.md` §L step 8's acceptance is in place; and before
   `app-dbt`'s, after 8.6's deletion below, Stage 20 2.4's asset read on `app-dbt-dev`, `trades` and
   `notional_by_desk` expected alone, since `bundle`'s guard fails on any other asset once the protected
   tag exists, and the tag pushed before the next 02:43 UTC run (Lesson 86). [Claude] the
   readings per target after each leg (Stage 17's, and Stage 20's 8.9). Before `app-dbt`'s tag, 8.6's
   deletion of pass 5's table asset from `app-dbt-dev`, between two of its source's daily runs (02:43 UTC),
   so the bundle does not carry it; 5.0's link, revoked on 2026-11-23, was never imported.
3. [user] `app-etl`'s release retiring its model half (Stage 17 9.11), last, once `app-ml`'s release holds
   the model in both targets: 9.11's application half, written and read offline on 2026-11-23 (pull
   request #390, Stage 17's log), reaches `awsds/app-etl` by [`gitlab.md`](gitlab.md)'s "The application
   template" with its merge request, its lint pin at `4401f91`. Its Staging leg is the sitting's last.
   [Claude] After each leg, Stage 17 lxiv's first half and Stage 8 xxvi in that deployment project, the
   removed `app-etl-train` files left under its prefix by a deploy that empties none (N.5, `SUP-348`).
4. [user] `make down ENV=staging`; `make down ENV=production ONLY=workloads-egress`; `make gitlab-down`;
   the tunnel down; `make hub-down`. [Claude] `make status`, §R, and 9.11's estate pull request, planned
   from a `main` that holds the release (N.6 item 11).

**R2 ran on 2026-11-23** (the logs of Stages 8, 17 and 20), the hub, GitLab with the build runner and both
targets' egress raised by the user before 16:41 UTC: step 1's mirror at `495ebb1a` and `awsds/dev-env`'s
README row (!17) with its mirror, every push authenticated by the keychain's credential. Step 2: `app-dbt`'s
`v0.1.0` stopped at `build-task-code` on `run-dbt.sh`'s `0777` mode, the runner's checkout, and its fix
merged by !1 released as `v0.1.1` (#148) through both targets; `app-ml`'s `v0.1.0` (#147), Production's
scoring chain held at `resolve` before `production-approve` and `SUCCEEDED` from the registry after it;
`app-genai`'s `v0.1.0` (#150), its Production triage `FAILED` once at `check` on a malformed answer and
`SUCCEEDED` on the one attempt the user named. Step 3: `app-etl`'s `v0.7.0` (!18, #153) through both targets
with no model job, `production-warehouse-ddl` unplayed on the user's answer, the retired workflow and its files
left in both targets (`SUP-484`). Step 4: `make down ENV=staging`, `make down ENV=production
ONLY=workloads-egress`, a GitLab backup by hand at 19:41 (`1795462881_2026_11_23_19.4.2`) and `make
gitlab-down`, each with `AUTO=1`. Every `scan-gate` read `SUP-437`'s text.

#### N.11.3 The sittings' cost

At the rates of [`gitlab.md`](gitlab.md) §U and [`cost-model.md`](../cost-model.md)'s "Per session": the hub,
0.036 USD/h (N.9.7); GitLab's session, 0.1961 USD/h, and its three runners with `BUILD=1`, 0.2493; Staging's
and Production's egress, 0.080 USD/h each while raised; a Config cycle of GitLab's `[E]` slices, 0.21 to 0.38
USD per sitting. A sitting of six to eight hours bills about 0.48 USD/h before the targets' egress, some 4 to
6 USD in all. R1 adds N.8.3's warehouse queries, at 1.44 USD per query-hour and nothing idle, against
Production's trial. The two replace the sittings of release G, of N.8.3 and of each application's first
release, each of which raised the same hub, GitLab and egress.

#### N.11.4 R4: `app-genai`'s knowledge base, `app-ml`'s endpoint and the house image

Written with nothing up on 2026-12-04. R4 (N.12.1) releases Stage 17 10.7 as `app-genai` `v0.2.0` and 9.8's
endpoint as `app-ml` `v0.2.0` through both targets, and the house image with the `bedrock-agentcore` group's
names (Stage 17 10.11). Beside them it reads li's and xlii's target halves, xxxv and Stage 9 xvii from both
targets' endpoint runs, Production's run started by hand (9.8), Stage 12 11.3.3's first state reads under
`aws/s3`, and Stage 8 xxvii's plan half if the Amazon Linux parameter moves while the runners are up; and it
takes a GitLab backup by hand. It waits on SB2's loops in `app-genai-dev` and `app-ml-dev`, and runs before
2027-01-04, when R3's backup of 2026-12-04 00:23 UTC, the newest, leaves the bucket. Production runs
`app-etl` `v0.7.1` and `app-genai` `v0.1.1` from R3, and `app-dbt` `v0.1.1` and `app-ml` `v0.1.0` from R2.
The increments' slices were applied on 2026-12-04 from `main` at `8ff2539` and `11ce558` (Stage 17's log),
so the sitting applies nothing but its raises and lowerings. `app-dbt`'s move to dbt 1.12 has a sitting of
its own after the reading of 2026-12-13 (N.12.1).

Every command runs as the infrastructure user with permission set `InfrastructureAccess` unless it names
another identity. One sign-in covers the profiles R4 reads: `awsds-infra-prod` (account Production),
`awsds-infra-staging` (Staging) and `awsds-infra-sandbox-1` (Sandbox Account 1, the image's versions). Each
AWS write is Claude's on the user's word naming it, the other sessions on the laptop told first, and
`[Claude⚡]` marks one. GitLab's acts were Claude's in R2 and R3, as GitLab's local administrator in a browser
tab, on the user's words naming each act: here the merge requests, merges and tags of `awsds/dev-env`,
`awsds/app-genai` and `awsds/app-ml`, `release-gate`, each `staging-gate` and `production-gate`,
`production-approve`, the three Production chains and the backup. A GitLab act or a persona sign-in goes to
a browser profile apart from the AWS portal's (N.12.2). R2's rules hold: a failed job stops its application's
line, recorded in its log, and a blocked act holds no other application. With the tunnel down, every `aws`
and `gh` command runs with `NO_PROXY='*'` (`SUP-334`).

The deploy runner takes one job at a time, so the releases' jobs queue behind each other, as in R2 and R3.
The order below is the calendar row's: neither application's increment reads the other's (N.12.1), and the
image release reads neither.

1. **With nothing up**, the day of the sitting:
   - [Claude] The other sessions told; `make status`, expected 0.0000 USD/h.
   - [user] The sign-in, as the infrastructure user, account Production, permission set
     `InfrastructureAccess`:

     ```bash
     ./aws/login.py
     ```

     [Claude] reads the token's end before each plan and each `make` write, since Terraform does not sign in
     past it (`SUP-465`):

     ```bash
     jq -r .expiresAt ~/.aws/sso/cache/$(printf %s awsds | shasum | cut -c1-40).json
     ```

   - [Claude] SB2's records in Stage 17's log: li's `dev` half, `CreateKnowledgeBase` in `app-genai-dev`
     among it, a refusal there answered by a grant on `*` that both targets' `studio/` take before R4, each
     apply named by the user (10.7); xxxv's `dev` half, the endpoint's time to `InService` and the operator's
     calls; whether `app-ml-dev` trained a new candidate, and the hash its `model.json` names; and every
     change SB2 made under `examples/app-genai/` or `examples/app-ml/`, merged on `main`, since each tag
     carries `main`'s tree.
   - [Claude] The records of 2026-12-04 (Stage 17's log): `vpc-egress-v0.21.1`, and the line
     `./scripts/check-gitlab-mirror.py --plan` printed for `dev-env/Dockerfile` from a plan of
     `sandbox/egress` pinned at it, 68 names, sha256 `58c06a1f37a000bf`, which step 3 carries (Stage 17
     10.11). A session without that `aws/output/gitlab-mirror-no-proxy.txt` prints it again with the
     slice's `?ref=` at the tag for the read, then reverts the line and runs `init`, and compares the
     digest. `OR-10`, `OR-11` and `DT-14`'s first runs in both targets read no failure but `OR-2`'s
     (`EXC-25`), so a failure after the legs is the legs'.
   - [Claude] The candidate's training source against the tag's: `bundle` fails a candidate whose
     `training_source` is not the value the tag's tree computes (`examples/app-ml/scripts/check-model-bundle.py`),
     and the candidate of 2026-11-22 names `46bd65a0…`. From the checkout at `origin/main`:

     ```bash
     python3 examples/app-ml/scripts/training-source.py examples/app-ml
     ```

     With the candidate of 2026-11-22, `v0.2.0` carries `v0.1.0`'s model (training job
     `app-ml-train-20261122T193009`, SHA-256 `852032c5…d7ab`, AUC 0.8289): `register` proposes no version in
     either target and `production-approve` approves nothing. With a candidate SB2 trained, each target's
     group gets a version 2 and Production's waits for `production-approve`.

   - [Claude] Each `test` job offline, its script items read from the application's `.gitlab-ci.yml` with
     the file's variables and run by `bash -c` in a git copy of `examples/<app>/` at `origin/main`, as R2's
     were (Stage 17's log, 2026-11-23). `app-ml`'s lint is pinned at `awsds-workflows` `5ea7964`, where its
     113 tests and *"ok: 7 arquivo(s)"* read on 2026-12-04. `app-genai`'s stays at `4401f91`, where 10.7's
     tree read *"ok: 3 arquivo(s)"* and 155 tests on 2026-12-04.
   - [Claude] The day of `app-ml`'s tag, before it (Lesson 77): the gates' `pip-audit` step on `app-ml`'s
     `code`, its script read from `ci-gates/gates.gitlab-ci.yml` and run verbatim with `PIP_AUDIT_VERSION`
     2.10.1. R2 read *"48 of 48 pinned package(s) audited, 0 blocking vulnerability(ies)"*. A finding holds
     the tag until the lock moves or [`sagemaker-application.md`](sagemaker-application.md) §L step 8's
     acceptance is in place. `app-genai`'s pipeline sets no `GATES_UV_PROJECTS` and runs no `pip-audit`.
   - [Claude] The deploy script: its offline check, then each target's deployment project and the caller's
     membership, with `DOMAIN_ID` and `DOMAIN_REGION` as the pipelines set them:

     ```bash
     ./scripts/deploy-application.py --self-check
     ```

     ```bash
     AWS_PROFILE=awsds-infra-staging DOMAIN_ID=dzd-d8yrvx1ko7im6o DOMAIN_REGION=us-west-2 ./scripts/deploy-application.py staging --check
     ```

     ```bash
     AWS_PROFILE=awsds-infra-prod DOMAIN_ID=dzd-d8yrvx1ko7im6o DOMAIN_REGION=us-west-2 ./scripts/deploy-application.py production --check
     ```

     Each check prints its project, `deploy-staging` (`5ido8bej1zoeq8`) or `deploy-production`
     (`d7qcazihvr3s7k`), with the shared prefix the readings below use, and *"the caller is a member of the
     project"*.
   - [Claude] The `ml.m5.large for endpoint usage` quota, 30 in both targets on 2026-11-24 (9.8), since both
     run the endpoint:

     ```bash
     aws service-quotas list-service-quotas --service-code sagemaker --query "Quotas[?QuotaName=='ml.m5.large for endpoint usage'].Value" --output text --profile awsds-infra-staging --region us-west-2
     ```

     and the same with `awsds-infra-prod`.
   - [Claude] Both raises, planned from `origin/main` and saved nowhere, with `TF_PLUGIN_CACHE_DIR` set
     ([`terraform-live/README.md`](../../../terraform-live/README.md)):

     ```bash
     ./scripts/gen-backend-hcl.py staging egress && ./scripts/gen-tfvars.py staging egress && AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/egress init -backend-config=backend.hcl -input=false && TF_VAR_optional_service_groups='["bedrock-base","bedrock-agent","sagemaker-runtime"]' AWS_PROFILE=awsds-infra-staging terraform -chdir=terraform-live/staging/egress plan -input=false
     ```

     ```bash
     ./scripts/gen-backend-hcl.py production workloads-egress && ./scripts/gen-tfvars.py production workloads-egress && AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/workloads-egress init -backend-config=backend.hcl -input=false && TF_VAR_optional_service_groups='["bedrock-base","bedrock-agent","sagemaker-runtime"]' AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/workloads-egress plan -input=false
     ```

     Each is expected to read *"Plan: 22 to add, 0 to change, 0 to destroy."*: the plain raise's 17, eight
     interface endpoints since `secretsmanager` left (Stage 12's log, 2026-12-03), `bedrock-base`'s 2, and the
     3 that the plans of 2026-12-04 added for `bedrock-agent` and `sagemaker-runtime`.

     Both targets' egress slices pin `vpc-egress-v0.20.0` through R4: `vpc-egress-v0.21.1`, cut 2026-12-04,
     reaches them with 10.11's applies, after SB1 (N.12.1).

   - [Claude] The Amazon Linux parameter, against the runners' image `ami-0fd83bac0b1385118` (N.12.6):

     ```bash
     aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text --profile awsds-infra-prod --region us-west-2
     ```

     The runners take the parameter's image when `make gitlab-up` creates them and keep it
     (`ignore_changes = [ami]`, Stage 8 decision 25 (b)), so xxvii's plan half needs the parameter to move
     while they are up, which step 7 reads.
   - [user] The project folder on `main` at `origin/main`, clean.

2. **The raise and the mirror.** [user] In the user's terminal as in R3, or [Claude⚡] with `AUTO=1`
   (`SUP-304`) on the user's word naming each, the token's end read first:

   ```bash
   make hub-up
   ```

   ```bash
   make gitlab-up BUILD=1
   ```

   ```bash
   make up ENV=staging ONLY=egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime
   ```

   ```bash
   make up ENV=production ONLY=workloads-egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime
   ```

   Then [user] the tunnel ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §1).
   Production's raise names `ONLY=`, since without it the apply takes `runners/` without `BUILD=1` and
   destroys the build runner ([`gitlab.md`](gitlab.md) §U); it may wait for the first `production-gate`, as
   R2's did. Its `sagemaker-runtime` serves step 5's start of Production's endpoint chain (9.8). Staging's
   egress is raised before the first tag and stays up through the last Staging leg (Stage 8 decision 27).

   [user] The mirror the legs clone their scripts from, pushed from the project folder:
   `deploy-application.py` changed in #436 (`8ff25395`) after R3's push, filling `KB_ROLE_ARN` and
   `VECTOR_INDEX_ARN` from `studio/`'s outputs.

   ```bash
   git pull && git push gitlab main
   ```

   [Claude] reads, with everything up:
   - The mirror at `origin/main`'s commit ([`gitlab.md`](gitlab.md) §M step 5):

     ```bash
     git fetch origin && git rev-parse origin/main && git ls-remote gitlab refs/heads/main
     ```

   - `make status`: the hub, GitLab with its three runners, and both egress slices.
   - The runners and their image, the build runner's line being the read [`gitlab.md`](gitlab.md) §U step 3
     asks before each tag:

     ```bash
     aws ec2 describe-instances --filters Name=tag:Name,Values=awsds-prod-runner,awsds-prod-runner-deploy,awsds-prod-runner-test Name=instance-state-name,Values=running --query 'Reservations[].Instances[].[Tags[?Key==`Name`]|[0].Value,InstanceId,ImageId]' --output text --profile awsds-infra-prod --region us-west-2
     ```

   - Each group's endpoints available, one per service in each target. Production's jobs read no Bedrock
     or `sagemaker.runtime` endpoint, so this read stands in there for `staging-check`'s:

     ```bash
     aws ec2 describe-vpc-endpoints --filters Name=vpc-endpoint-state,Values=available Name=service-name,Values=com.amazonaws.us-west-2.bedrock,com.amazonaws.us-west-2.bedrock-runtime,com.amazonaws.us-west-2.bedrock-agent,com.amazonaws.us-west-2.bedrock-agent-runtime,com.amazonaws.us-west-2.sagemaker.runtime --query 'VpcEndpoints[].[ServiceName,VpcEndpointId,VpcId,SubnetIds[0],NetworkInterfaceIds[0]]' --output text --profile awsds-infra-staging --region us-west-2
     ```

     and the same with `awsds-infra-prod`. The `sagemaker.runtime` line's subnet, VPC and interface are
     step 5's xvii inputs.
   - `./aws/cicd.py awsds-infra-prod` (`CI-1`, `CI-9`, N.1 step 3); `https://gitlab.awsds.internal`
     answering, about 1 min 42 s after GitLab's start ([`gitlab.md`](gitlab.md) §U step 5).

3. **The house image**, `awsds/dev-env`'s release with the `bedrock-agentcore` group's names
   ([`dev-env.md`](dev-env.md), "What an endpoint change costs" and §B), as R3 released `default-v0.11.0`
   (Stage 12's log, 2026-12-03). R3's `build-images` ran 1,124 s on the build runner, which takes two jobs at
   once, and `register` and `retire` queue on the deploy runner with the legs, so the release starts first
   and steps 4 and 5 run in its wait.
   - [Claude] The merge request on `awsds/dev-env`: `dev-env/Dockerfile`'s `NO_PROXY_LIST` at step 1's line,
     68 names where R3's !18 carried 60. Its pipeline runs Secret Detection, `pip-audit` over
     `dev-env/python` and `recipe-checks` on the test runner; a `pip-audit` finding holds the release until
     the lock moves or the steward accepts it, as `default-v0.7.2` and `default-v0.9.0` stopped
     ([`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md), *The releases*). A
     Maintainer, the Dev Env Steward, merges it.
   - [Claude] The tag `default-v0.12.0` on the merge commit, a minor as `default-v0.11.0` was for the last
     change to the `NO_PROXY` literal; the project's tags are read first, since a pushed tag is spent.

   - **The pipeline**: `build-images` pushes `awsds-prod-ecr-base:<tag>-<short sha>` and
     `awsds-prod-ecr-dev-env:<tag>-<short sha>`; `scan-base` and `scan-dev-env` fail under `allow_failure`
     with `SUP-437`'s wording. [Claude] reads the evidence the steward reads, `build-images`' `manifests/`
     and both scans, `proxy.txt`'s count and digest against step 1's `GM-4`. Approval: `release-gate`, the
     Dev Env Steward's. `register` creates the next version of `awsds-sandbox-dev-env` with the alias
     `0.12.0`, version 14 if none came between (R3's read *"awsds-sandbox-dev-env version 13: CREATED, alias
     0.11.0"*); `retire --keep 10` lists the versions it kept and deleted.
   - [Claude] The version read back ([`dev-env.md`](dev-env.md) §B step 4):

     ```bash
     aws sagemaker list-image-versions --image-name awsds-sandbox-dev-env --profile awsds-infra-sandbox-1 --query 'ImageVersions[].[Version,ImageVersionStatus]' --output text
     ```

   - [Claude] The release's row in `awsds/dev-env`'s README by a merge request, then the project copied back
     into this repository, as R2 did for `default-v0.10.1` (`gitlab/README.md`, *Changing a recipe*):

     ```bash
     ./scripts/gitlab-mirror.py awsds/dev-env
     ```

   - The pin in `data-governance/governance/`, each owner's *Update project* and the spaces' moves come after
     SB1 (N.12.1). Until both of 10.11's changes have happened, the Dockerfile's line and a raise of
     `sandbox/egress` at the new tag, `./aws/devenv.py`'s `DE-3` and `DE-5` read red (Stage 17 10.11).

4. **`app-genai` `v0.2.0`, 10.7's knowledge base.**
   - [Claude] The merge request on `awsds/app-genai`, by [`gitlab.md`](gitlab.md)'s "The application template"
     steps 1 to 4, in a new directory, since `$HOME/tmp/app-genai` holds R2's clone. From the project folder
     at `origin/main`:

     ```bash
     git clone https://gitlab.awsds.internal/awsds/app-genai.git "$HOME/tmp/app-genai-v0.2.0"
     ```

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" switch -c <branch>
     ```

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" rm -q -r .
     ```

     ```bash
     git archive --format=tar -o "$HOME/tmp/app-genai-v0.2.0.tar" HEAD:examples/app-genai
     ```

     ```bash
     tar -x -f "$HOME/tmp/app-genai-v0.2.0.tar" -C "$HOME/tmp/app-genai-v0.2.0"
     ```

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" add -A && git -C "$HOME/tmp/app-genai-v0.2.0" commit -m "<message naming Stage 17 10.7>"
     ```

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" push -u origin <branch>
     ```

     Its pipeline runs `test` and `secret_detection` with its gate. A deployment manager merges it.
   - [Claude] The merged tree against the template's (Lesson 86), the two hashes equal:

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" switch main && git -C "$HOME/tmp/app-genai-v0.2.0" pull
     ```

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" rev-parse 'HEAD^{tree}' && git rev-parse 'origin/main:examples/app-genai'
     ```

   - [Claude] The build runner running (step 2's read), and `v0.2.0` free: `git -C
     "$HOME/tmp/app-genai-v0.2.0" ls-remote --tags origin` lists `v0.1.0` and `v0.1.1` alone. A pushed tag
     is spent whether its pipeline passes or not.
   - [Claude] The tag, as a deployment manager:

     ```bash
     git -C "$HOME/tmp/app-genai-v0.2.0" tag v0.2.0 && git -C "$HOME/tmp/app-genai-v0.2.0" push origin v0.2.0
     ```

   - **The build and the release**: `test`; `build-task-code`; `bundle` on the deploy runner as
     `awsds-deploy-sandbox-test`, from the `dev` project; `store-bundle` to
     `s3://awsds-prod-releases/app-genai/v0.2.0/app-genai.zip`; `release`.
   - **Staging's leg.** Approval: `staging-gate`, a deployment manager. `staging-check` reads `staging/egress/`,
     then an available endpoint of `bedrock-runtime`, `bedrock`, `bedrock-agent` and `bedrock-agent-runtime`,
     failing on a missing one with *"the user raises staging/egress with GROUPS=bedrock-base,bedrock-agent"*,
     then the project. `staging-deploy` deploys the bundle into `deploy-staging` with `MODEL_ID`, `KB_ROLE_ARN`
     (`awsds-staging-app-genai-kb`) and `VECTOR_INDEX_ARN` (the index `app-genai-docs` of
     `datascience-staging-app-genai-vectors`) from `staging/studio/`'s outputs. `staging-test`, as
     `awsds-deploy-staging`, starts `awsds-staging-chain-app-genai-probe`, expected `SUCCEEDED` with
     `"outcome": "refused"`, then `awsds-staging-chain-app-genai-triage`. That run is the knowledge base's
     first in Staging: `knowledge_base` creates `app-genai-<project id>` and its data source `docs`, `sync`
     runs one ingestion job within 3,300 s, `triage` retrieves with each masked query, and the job reads
     `"passed": true`. R3's `staging-test` ran from 22:47:39 to 22:56:11, before the knowledge base.
   - [Claude] **Staging's readings**, as `awsds-infra-staging`, each window the job's start and end:
     - The job's log: both executions, `v0-2-0-<job id>-app-genai-probe` and `-triage`, and both reports, the
       triage's accuracy against `MIN_ACCURACY` 0.80, its retrieval, its blocked messages, its tokens, the
       knowledge base and the guardrail's id and version.
     - The knowledge base, its data source and the ingestion
       ([`bedrock-generative-ai.md`](bedrock-generative-ai.md) §V), then `get-ingestion-job` on the job: no
       failed document, and as many scanned as `docs/` holds:

       ```bash
       aws bedrock-agent list-knowledge-bases --query 'knowledgeBaseSummaries[].[knowledgeBaseId,name,status]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws bedrock-agent list-data-sources --knowledge-base-id <id> --query 'dataSourceSummaries[].[dataSourceId,name,status]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws bedrock-agent list-ingestion-jobs --knowledge-base-id <id> --data-source-id <id> --profile awsds-infra-staging --region us-west-2
       ```

     - li's and xlii's target halves in the trail, xlii's Staging half being one no entry holds (Stage 17's
       log, 2026-12-04): one event name per lookup, written to a file and parsed
       ([`log-debugging.md`](log-debugging.md) §2.3, §2.4), for `InvokeModel`, `Converse`, `ApplyGuardrail`,
       `CreateKnowledgeBase`, `CreateDataSource` and `StartIngestionJob`:

       ```bash
       aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=InvokeModel --start-time <start>Z --end-time <end>Z --output json --profile awsds-infra-staging --region us-west-2 > "$HOME/tmp/r4-staging-InvokeModel.json"
       ```

       ```bash
       jq -r '.Events[].CloudTrailEvent | fromjson | [.eventTime, .userIdentity.arn, (.userIdentity.invokedBy // "-"), (.requestParameters.modelId // "-"), (.vpcEndpointId // "-"), (.errorCode // "-")] | @tsv' "$HOME/tmp/r4-staging-InvokeModel.json"
       ```

       The application's README expects every embeddings call, the documents' and each query's, as the service
       role `awsds-staging-app-genai-kb`, never as the project role. A knowledge base's embeddings in Sandbox
       read as `InvokeModel` invoked by `bedrock.amazonaws.com`, in sessions `EmbeddingTask-<id>` and
       `BKB-CP-<knowledge base id>-<suffix>`, with a `vpcEndpointId` the account does not hold (`SUP-426`).
       The model and guardrail calls run as the project role's `AmazonMWAAServerless` session through
       Staging's `bedrock-runtime` endpoint, and the knowledge base calls through its `bedrock-agent`
       endpoint, none with an error.

       `Retrieve` is a data event, which `lookup-events` never returns (`SUP-426`), so its caller stays
       unread, and its door reads from the `bedrock-agent-runtime` endpoint's `AWS/PrivateLinkEndpoints`
       metrics over the run's window ([`bedrock-generative-ai.md`](bedrock-generative-ai.md) §V). Whether the
       account's guardrail, Staging's `l1gy5nt85y9v` and Production's `aml52z7rpznt`, assesses the embeddings
       calls or `Retrieve` reads from the same section's `Invocations` in `AWS/Bedrock/Guardrails` by
       `GuardrailArn` over the `sync` task's window, when no `Converse` runs, and from the bill after the
       sitting: the account's guardrail counts under `USW2-Guardrail-TopicPolicyUnitsConsumed` alone, 118 text
       units above the content line per run of 40 calls on 2026-12-03 ([`PRICING.md`](../../PRICING.md)), so
       a larger excess on R4's day is an assessment beyond `Converse`'s. From `v0.2.0` xlii admits the
       knowledge base calls 10.7 grants the project role beside the model call and the `guardrail` task's.

   - **Production's leg.** `production-check` reads `deploy-production` and the deploy role's membership.
     Approval: `production-gate`, a deployment manager, after Staging's readings. `production-deploy` reads
     `production/workloads-egress/`, then deploys the same bundle with `production/studio/`'s values
     (`awsds-prod-app-genai-kb`, the index of `datascience-prod-app-genai-vectors`); its bootstrap runs
     nothing.
   - [Claude⚡] **Production's triage chain**, on the user's word, once step 2's read shows the four Bedrock
     endpoints in Production ([`sagemaker-application.md`](sagemaker-application.md) §X), named as R2's and
     R3's were:

     ```bash
     aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:$(aws sts get-caller-identity --query Account --output text --profile awsds-infra-prod):stateMachine:awsds-prod-chain-app-genai-triage" --name r4-v0-2-0-app-genai-triage --input '{}' --profile awsds-infra-prod --region us-west-2
     ```

     ```bash
     aws stepfunctions describe-execution --execution-arn <the execution's ARN> --query '[status,startDate,stopDate,cause]' --output text --profile awsds-infra-prod --region us-west-2
     ```

     Expected `SUCCEEDED`, this first run creating Production's knowledge base and data source. R3's run took
     from 23:16:38 to 23:21:40.
   - [Claude] **Production's readings**, Staging's with `awsds-infra-prod`: the report
     `app-genai/outbox/triage-report.json` under `deploy-production`'s shared prefix, the knowledge base and
     the ingestion, and li and xlii in the trail.

5. **`app-ml` `v0.2.0`, 9.8's endpoint.**
   - [Claude] The merge request on `awsds/app-ml`, step 4's commands with `app-ml`, `examples/app-ml` and
     `"$HOME/tmp/app-ml-v0.2.0"`: its pipeline adds `pip-audit` on `code`. A deployment manager merges it.
     [Claude] The merged tree read as in step 4, against `origin/main:examples/app-ml`.
   - [Claude] The build runner running; `v0.2.0` free, the clone's tags listing `v0.1.0` alone; step 1's
     `pip-audit` verdict dated today.
   - [Claude] The tag, as a deployment manager:

     ```bash
     git -C "$HOME/tmp/app-ml-v0.2.0" tag v0.2.0 && git -C "$HOME/tmp/app-ml-v0.2.0" push origin v0.2.0
     ```

   - **The build and the release**: `pip-audit` and `test`; `build-image` on the build runner, the smoke
     build, then the push of `awsds-prod-ecr-app-ml:v0.2.0-<short sha>` with its digest; `scan-gate` under
     `allow_failure`, expected to fail with *"Number of vulnerabilities for this image exceeds the maximum
     supported with Basic Scanning"* (`SUP-437`); `build-task-code`, the workers' archives,
     `code/app-ml-endpoint.zip` among them; `bundle` as `awsds-deploy-sandbox-test`, the candidate read from
     the `dev` project's `app-ml/models/latest/` and held to `check-model-bundle.py`; `store-bundle` to
     `s3://awsds-prod-releases/app-ml/v0.2.0/app-ml.zip`; `release`, whose notes name the bundle, its SHA256,
     the image, the model's SHA256 and its training job. [Claude] reads the notes' model SHA256 against step
     1's candidate.
   - **Staging's leg.** Approval: `staging-gate`, a deployment manager. `staging-check` reads
     `staging/egress/`, then an available `sagemaker.runtime` endpoint, failing on its absence with *"FATAL: no
     available sagemaker.runtime endpoint in Staging: the user raises staging/egress with
     GROUPS=sagemaker-runtime"*, then the project. `staging-deploy` deploys the bundle and the image by
     digest, creating `app-ml-endpoint`'s workflow beside `app-ml-register`'s and `app-ml-score`'s.
     `staging-test`, as `awsds-deploy-staging`, runs in order:
     - `awsds-staging-chain-app-ml-register`: with step 1's candidate, `register` finds version 1 carrying the
       hash and proposes none; with a new candidate, version 2 `PendingManualApproval`.
     - Staging's approval, the leg's own: `model-chain.py approve staging` as the deploy role, the GitLab user
       recorded as the approver, prints version 1's ARN with `Approved`, its training job and AUC, and exits
       0, or approves version 2.
     - `awsds-staging-chain-app-ml-score`: a processing job and a transform job, the report naming the
       release's hash, the version and the AUC against `MIN_AUC` 0.70. R2's ran from 17:29:32 to 17:47:56.
     - `awsds-staging-chain-app-ml-endpoint`: `clear`, `resolve`, `create` to `InService` within 3,600 s,
       `invoke` line by line over the batch set the score run wrote, `delete`, `check`, and the report
       `app-ml/outbox/endpoint-report.json` naming the hash, the version and the deletions. The endpoint
       `app-ml-endpoint-<project id>`, one `ml.m5.large`, bills 0.115 USD/h from `create` to `delete`.

     The job runs the three chains under `timeout: 60m`, the deploy runner's maximum: R2's register and
     score ran 21 min 41 s, from 17:26:15 to 17:47:56 UTC, and `create` alone may wait 3,600 s. A job past
     the maximum fails while the chain runs on to its own `delete`, and a retry names its executions anew.

   - [Claude] **Staging's readings**, as `awsds-infra-staging`:
     - Both reports in the job's log, and the registry. When the hash is unchanged, lviii's second clause
       reads here: a second run over the same archive proposes no second version, and the leg's window holds
       no `CreateModelPackage` and no `UpdateModelPackage`.

       ```bash
       aws sagemaker list-model-packages --model-package-group-name awsds-staging-model-app-ml --query 'ModelPackageSummaryList[].[ModelPackageVersion,ModelApprovalStatus,CreationTime]' --output text --profile awsds-infra-staging --region us-west-2
       ```

     - xxxv's time: each task's `DurationInSeconds` in the endpoint workflow's run, `create`'s against 3,600 s,
       the workflow named by the CLI's `<app>_<project>_<workflow>`
       ([`sagemaker-application.md`](sagemaker-application.md)'s dictionary):

       ```bash
       W=$(aws mwaa-serverless list-workflows --profile awsds-infra-staging --region us-west-2 --query "Workflows[?Name=='app_ml_deploy_staging_app_ml_endpoint'].WorkflowArn | [0]" --output text)
       R=$(aws mwaa-serverless list-workflow-runs --workflow-arn "$W" --profile awsds-infra-staging --region us-west-2 --max-results 1 --no-paginate --query 'WorkflowRuns[0].RunId' --output text)
       aws mwaa-serverless list-task-instances --workflow-arn "$W" --run-id "$R" --profile awsds-infra-staging --region us-west-2
       ```

     - xxxv's calls: every SageMaker event of the run's window, by name, caller and error. 9.8 expects the
       project role's `AmazonMWAAServerless` session on `ListEndpoints`, `ListEndpointConfigs` and `ListModels`
       (`clear`), `CreateModel` (`resolve`), `CreateEndpointConfig` and `CreateEndpoint` (`create`, their tags
       admitted by `TagAnEndpointConfigWithTheCallersProject` and `TagAnEndpointWithTheCallersProject`) and the
       three deletes, none refused:

       ```bash
       aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventSource,AttributeValue=sagemaker.amazonaws.com --start-time <the run's start>Z --end-time <its end>Z --output json --profile awsds-infra-staging --region us-west-2 > "$HOME/tmp/r4-staging-sagemaker.json"
       ```

       ```bash
       jq -r '.Events[].CloudTrailEvent | fromjson | [.eventTime, .eventName, .userIdentity.arn, .sourceIPAddress, (.vpcEndpointId // "-"), (.errorCode // "-")] | @tsv' "$HOME/tmp/r4-staging-sagemaker.json"
       ```

     - xxxv's leftovers: no endpoint, and none of `app-ml-endpoint`'s configurations or models, each list
       empty:

       ```bash
       aws sagemaker list-endpoints --query 'Endpoints[].[EndpointName,EndpointStatus]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws sagemaker list-endpoint-configs --name-contains app-ml-endpoint --query 'EndpointConfigs[].EndpointConfigName' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws sagemaker list-models --name-contains app-ml-endpoint --query 'Models[].ModelName' --output text --profile awsds-infra-staging --region us-west-2
       ```

       A run that fails after `create` leaves its endpoint, configuration and model to the next run's
       `clear`, so xxxv's leftovers half reads only on such a run.

     - xvii, as 9.8 reads it: the `invoke` task's host by the `sourceIPAddress` of its calls in the trail, over
       that task's window from the task list above, against the `sagemaker.runtime` endpoint in `usw2-az1`
       (step 2's line). A host in `usw2-az2` whose `invoke` succeeded answers yes; one in `usw2-az1` leaves the
       question to the next run.

       ```bash
       aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=InvokeEndpoint --start-time <the invoke task's start>Z --end-time <its end>Z --output json --profile awsds-infra-staging --region us-west-2 > "$HOME/tmp/r4-staging-InvokeEndpoint.json"
       ```

       ```bash
       jq -r '.Events[].CloudTrailEvent | fromjson | [.eventTime, .userIdentity.arn, .sourceIPAddress, (.vpcEndpointId // "-"), (.errorCode // "-")] | @tsv' "$HOME/tmp/r4-staging-InvokeEndpoint.json"
       ```

       ```bash
       aws ec2 describe-subnets --query 'Subnets[].[SubnetId,AvailabilityZoneId,CidrBlock]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       On a success the `invoke` task calls `InvokeEndpoint` and S3's `GetObject` and `PutObject`, the S3
       calls data events the trail does not hold ([`log-debugging.md`](log-debugging.md) §2.3), and its
       `sagemaker` client calls only on a failure (`examples/app-ml/code/app_ml_tasks/endpoint.py`). Where the
       lookup returns no `InvokeEndpoint`, the flow log on the endpoint's interface places the host
       ([`log-debugging.md`](log-debugging.md) §F: addresses, 600 s aggregation), each source address placed
       in its subnet's zone:

       ```bash
       aws ec2 describe-flow-logs --filter Name=resource-id,Values=<the endpoint's VPC id> --query 'FlowLogs[].[FlowLogId,LogGroupName]' --output text --profile awsds-infra-staging --region us-west-2
       ```

       ```bash
       aws logs filter-log-events --log-group-name <that group> --log-stream-name-prefix <the endpoint's interface id> --start-time <the invoke task's start, epoch ms> --end-time <its end plus 600 s, epoch ms> --output json --profile awsds-infra-staging --region us-west-2 > "$HOME/tmp/r4-staging-xvii-flows.json"
       ```

   - **Production's leg.** `production-check`. Approval: `production-gate`, a deployment manager, after
     Staging's readings. `production-deploy` reads `production/workloads-egress/`, deploys the same bundle and
     image, creates or updates the workflows of `app-ml-register`, `app-ml-score` and `app-ml-endpoint`, and
     follows the bootstrap's run of `app-ml-register` to its end: no version when the hash is unchanged,
     version 2 `PendingManualApproval` otherwise. Approval: `production-approve`, a deployment manager. The
     job, as `awsds-deploy-prod`, prints the `awsds-prod-model-app-ml` version 1's ARN with `Approved` and exits
     0, approving nothing, or approves version 2.

     `production-deploy`'s `timeout: 90m` runs to the deploy runner's maximum job timeout, 3,600 s
     ([`gitlab.md`](gitlab.md), the deploy runner's step 1): GitLab applies the shorter of the two.

   - [Claude⚡] **Production's scoring chain**, on the user's word, after `production-approve`, as R2 ran it:

     ```bash
     aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:$(aws sts get-caller-identity --query Account --output text --profile awsds-infra-prod):stateMachine:awsds-prod-chain-app-ml-score" --name r4-v0-2-0-app-ml-score --input '{}' --profile awsds-infra-prod --region us-west-2
     ```

     Expected `SUCCEEDED`, its report under `deploy-production`'s shared prefix naming the release's hash and
     the version it served. R2's ran from 18:34:22 to 18:53:27.
   - [Claude⚡] **Production's endpoint chain** (9.8), on the user's word, once the scoring chain has
     `SUCCEEDED`, since `clear` reads the batch set that run wrote; its schedule stays `DISABLED`:

     ```bash
     aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:$(aws sts get-caller-identity --query Account --output text --profile awsds-infra-prod):stateMachine:awsds-prod-chain-app-ml-endpoint" --name r4-v0-2-0-app-ml-endpoint --input '{}' --profile awsds-infra-prod --region us-west-2
     ```

     Expected `SUCCEEDED`, and `app-ml/outbox/endpoint-report.json` under the same prefix naming the hash,
     the version and the deletions.
   - [Claude] **Production's readings**: `awsds-prod-model-app-ml`'s versions and their events in the leg's
     window, lviii's creator and approver where a version was proposed; xxxv's time, calls and leftovers and
     xvii, Staging's commands with `awsds-infra-prod` and the workflow `app_ml_deploy_production_app_ml_endpoint`.

6. **[Claude] The readings after the last leg**, as the infrastructure user:
   - The instruments, each failure read against [`AWS_STATE.md`](../../AWS_STATE.md) before it is reported:

     ```bash
     ./aws/orchestration.py
     ```

     ```bash
     ./aws/deploytargets.py
     ```

     ```bash
     ./aws/cicd.py
     ```

     `OR-10` and `OR-11` read each target's `app-ml` and `app-genai`, `DT-14` the Bedrock exception with its
     knowledge base statements. `OR-2` fails on the CLI's log groups (`EXC-25`): the 15 of 2026-12-04 and one
     more per workflow a deploy creates, so 17 with `app-ml-endpoint`'s in each target. The profiles of the
     SSO sessions not signed in fail their opening call, as in R2.

     `OR-10` lists each target's endpoints, and `OR-11` reads no knowledge base, data source or vector index,
     so step 4's knowledge base reads stay by hand.

   - xxxv's `ListEndpoints` in both targets (9.8), and none of `app-ml-endpoint`'s configurations or models:
     step 5's three lists, with `awsds-infra-staging` and with `awsds-infra-prod`.
   - Both targets' knowledge bases `ACTIVE`, each with its data source `docs`.
   - Stage 12 11.3.3's state reads under `aws/s3`, over the legs' windows. Production's by `awsds-deploy-prod`
     and the deploy runner's role are their first under it ([`waiting-on-the-user.md`](../waiting-on-the-user.md),
     the Promotion row). Staging's by `awsds-deploy-staging` are its first since 11.3.3 removed
     `UseTheStateKey` at 15:38 UTC on 2026-12-04. Each read goes through `fas.s3.amazonaws.com` with the
     account's state bucket as its encryption context (`awsds-staging-tfstate`, `awsds-prod-tfstate`), none
     refused, as R3 read Staging's (Stage 12's log, 2026-12-03):

     ```bash
     aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=Decrypt --start-time <the first Production job's start>Z --end-time <the last one's end>Z --output json --profile awsds-infra-prod --region us-west-2 > "$HOME/tmp/r4-prod-Decrypt.json"
     ```

     ```bash
     jq -r '.Events[].CloudTrailEvent | fromjson | select((.userIdentity.arn // "") | test("AWSReservedSSO_InfrastructureAccess") | not) | [.eventTime, .userIdentity.arn, .sourceIPAddress, (.errorCode // "-"), (.requestParameters.encryptionContext | tostring)] | @tsv' "$HOME/tmp/r4-prod-Decrypt.json"
     ```

     and the same with `awsds-infra-staging` over the Staging legs' windows.

   - Stage 17 l's `ApplyGuardrail` half and Stage 12 decision due 7 (b)'s Production half are the user's
     ([`waiting-on-the-user.md`](../waiting-on-the-user.md)): only a guarded call with one layer's grant
     withdrawn answers the first, and R4 carries either only on the user's word naming it.

7. **The backup by hand and the runners' image**, the backup last before `make gitlab-down` (N.12.2):
   - [Claude⚡] The backup over Systems Manager, as R2 and R3 ran it, on the user's word:

     ```bash
     GITLAB_HOST="$(aws ec2 describe-instances --profile awsds-infra-prod --region us-west-2 --filters Name=tag:Name,Values=awsds-prod-gitlab Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)"
     ```

     ```bash
     aws ssm send-command --document-name AWS-RunShellScript --instance-ids "$GITLAB_HOST" --parameters 'commands=["sudo gitlab-backup create STRATEGY=copy"]' --query Command.CommandId --output text --profile awsds-infra-prod --region us-west-2
     ```

     ```bash
     aws ssm get-command-invocation --command-id <the command's id> --instance-id "$GITLAB_HOST" --query '[Status,ResponseCode,StandardOutputContent]' --output text --profile awsds-infra-prod --region us-west-2
     ```

     Expected `Success`, exit 0, *"Uploading backup archive to remote storage awsds-prod-gitlab-backup ...
     done (encrypted with aws:kms)"* and *"Backup <name> is done."*, as R2's at 19:40:47 to 19:41:31. [Claude]
     reads the archive in the bucket and its expiry, 30 days after the upload, which replaces 2027-01-04 in
     the waiting list's GitLab row ([`gitlab.md`](gitlab.md) §B), and `./aws/supplychain.py
     awsds-infra-prod`, whose `SC-13` reads the release from the newest archive's name:

     ```bash
     aws s3api list-objects-v2 --profile awsds-infra-prod --region us-west-2 --bucket awsds-prod-gitlab-backup --query 'sort_by(Contents,&LastModified)[].{Key:Key,Size:Size,LastModified:LastModified}' --output table
     ```

     ```bash
     aws s3api head-object --bucket awsds-prod-gitlab-backup --key <the archive> --query Expiration --output text --profile awsds-infra-prod --region us-west-2
     ```

   - [Claude] The Amazon Linux parameter again, step 1's command. If it has moved past the runners' image
     read in step 2, Stage 8 xxvii's plan half follows, read-only and expected `No changes` (N.1 step 3), the
     token's end read first:

     ```bash
     ./scripts/gen-backend-hcl.py production runners && ./scripts/gen-tfvars.py production runners && AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/runners init -backend-config=backend.hcl -input=false && TF_VAR_build_runner=true AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/runners plan -input=false
     ```

8. **The lowering**, the other sessions told first, each [Claude⚡] with `AUTO=1` on the user's word naming
   it, as R2's ran, the token's end read first:
   - After the last Staging leg (Stage 8 decision 27), expected *"Destroy complete! Resources: 22
     destroyed."*:

     ```bash
     make down ENV=staging AUTO=1
     ```

   - After Production's endpoint chain, expected the same count:

     ```bash
     make down ENV=production ONLY=workloads-egress AUTO=1
     ```

   - After step 7:

     ```bash
     make gitlab-down AUTO=1
     ```

   - [user] The tunnel down ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §2);
     every later `aws` command, `make status` among them, runs with `NO_PROXY='*'`. Then:

     ```bash
     make hub-down AUTO=1
     ```

   - [Claude] §R: `./aws/egress.py awsds-infra-prod awsds-infra-staging awsds-infra-sandbox-1`, no interface
     endpoint and no NAT gateway, zero burn in each account; step 6's instruments again; `make status`,
     passive and active burn USD 0.0000, no EMR Serverless application and no OpenSearch Serverless
     collection. Each reading goes to the log of the stage that owns it: Stage 17's for both releases, the
     image release, li, xlii, xxxv and xvii; Stage 12's for 11.3.3 and the backup; Stage 8's for xxvii.

**The cost.** R3's `make status` read 0.4475 USD/h for the hub, GitLab and its three runners on 2026-12-03,
`production/egress` at ten endpoints since Stage 12 decision due 7 (Stage 12's log); N.11.3's rates give
about 0.48. Each target's raise adds 13 interface endpoints at about 0.010 USD/h each (the egress slices'
`optional_service_groups`), N.11.3's 0.080 for the eight of the base set and 0.050 for the three groups, so
the sitting bills about 0.71 USD/h with everything up. Six to eight hours and a Config cycle of GitLab's `[E]`
slices at 0.21 to 0.38 USD (N.11.3) make some 4.5 to 6 USD. The runs add cents: the endpoint at 0.115 USD/h on
`ml.m5.large` in each target from `create` to `delete`, the scoring runs' processing and transform jobs, the
workers at 0.088 USD per task-hour with a one-minute minimum and about 0.005 USD per chain execution
([`sagemaker-application.md`](sagemaker-application.md)); a triage run's guardrails about 0.045 USD and its
model tokens about 0.001 (R3's runs, [`PRICING.md`](../../PRICING.md)); the embeddings at 0.00002 USD per 1K
tokens of Titan Text Embeddings V2. The image's new pair adds ECR storage, about 10.4 GB at R3's sizes and
0.10 USD per GB-month (`PRICING.md`), until a hand cleanup removes an older pair
([`dev-env.md`](dev-env.md) §B). `./aws/bedrock-usage.py <start> <end> --profile awsds-infra-staging`, and the
same with `awsds-infra-prod`, reads the sitting's Bedrock usage and its price.

**After the sitting**, with nothing up: [Claude] R4's day of `USW2-Guardrail-*` lines, for step 4's guardrail
reading, and li's idle bill on the days after it, each target's vector store holding its ingested documents, from
Cost Explorer once it holds them, each day from midday UTC the next, a zero before then meaning no data yet
(`SUP-142`):

```bash
aws ce get-cost-and-usage --profile awsds-infra-staging --time-period Start=<R4's first day>,End=<three days after it> --granularity DAILY --metrics UnblendedCost UsageQuantity --group-by Type=DIMENSION,Key=SERVICE Type=DIMENSION,Key=USAGE_TYPE --output json
```

and the same with `awsds-infra-prod`.

S3 Vectors' usage types, which no bill has named yet, are found in the grouping above (li).

### N.12 The calendar and the overlaps inside each day, read 2026-12-11

Written with nothing up on 2026-11-20, when the user asked for the plan that takes the least time to run, read
again on 2026-11-22 after the first three metered days, re-planned on 2026-11-23 after R2 (*"Faça um
replanejamento e atualize o schedule, considerando o que está pendente no plano, excluindo os stages 11, 12,
13, 14, 15."*) and read again on 2026-11-24. Re-planned with nothing up on 2026-12-04, after R3, Stage 21's
pass 8 sitting and 10.7's and 9.8's applies, at the user's request: *"revise o schedule planejando a execução
de tudo o que estiver pendente no plano, considerando as subidas do ambiente"*, Stages 11 to 15 left out
again. Re-planned with nothing up on 2026-12-11, SB2 not raised on 2026-12-05, on the days the user can sit:
*"Considere apenas os dias de sexta, sábado e domingo."* N.12.1 gives every item Stages 5b, 6d, 6e, 6f, 6h,
17, 19, 20 and 21 owe a date or the act it waits on, and each sitting to come its estimated hours; Stages 11
to 15 have none here, and their rows in the waiting list stand. In N.12.1, N.12.2 and N.12.4 the sittings to
come are first and the sittings that ran follow them. N.12.3, N.12.5 and N.12.6 hold what was read and built
with nothing up on 2026-11-20, 2026-11-22 and 2026-12-04, N.12.7 the warehouse's raise after the trial, and
N.12.8 and N.12.9 what was read with nothing up on 2026-12-05 and 2026-12-11, before SB2.

#### N.12.1 The calendar

The earliest dates among Fridays, Saturdays and Sundays, the days the user can sit since 2026-12-11, each
sitting on the first of them after the one it waits on; a sitting may slip, and the dates that bound it are
below the table. Every metered sitting starts on the user's word, and N.6's rule stands: what needs nothing up
runs before the sitting, a sitting that needs no GitLab raises none, and an application reaches a Sandbox
space as a tar built on the laptop. SB1 to SB3 are the Sandbox sittings, R4 and R5 the release sittings after
R1 to R3.

| Date | Sitting | Raise | Waits on |
|---|---|---|---|
| 2026-12-11 | SB2, in N.12.2's order: Stage 19 xiv, an Iceberg materialized view over Sandbox's `app_etl.trades_notional`, around Stage 20's pass 9, Glue 6.1's lineage in `app-etl-dev`, whose grant (9.4) is applied on the user's word naming the apply once #451 is merged; Stage 21's pass 9, a subscription to the federated catalog's table, in the runs' waits; [`redshift.md`](redshift.md) §U's steps 1 and 5 for `test-experimentation`, the `DROP USER` on the user's word; Stage 17's 10.7 loop in `app-genai-dev`, li's `dev` half, and 9.8's endpoint in `app-ml-dev`, side by side | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,bedrock-base,bedrock-agent,sagemaker-runtime,redshift` | nothing: the trial's reading and the tars, done 2026-12-05 and 11 (N.12.8); #476, which adds `bedrock:ApplyGuardrail` to `sandbox/egress`'s `bedrock-runtime` endpoint scope, since 10.7's `triage` calls it first through that endpoint, merged 2026-12-05 at 00:00:38 UTC as `ac56c67e`; 10.7's and 9.8's applies and xiv's statements, done 2026-12-04 |
| 2026-12-12 | R4 (N.11.4): `app-genai` `v0.2.0` (10.7) and `app-ml` `v0.2.0` (9.8's endpoint, Production's chain started by [Claude⚡] after `app-ml-score`, Stage 9 xvii read from both targets' runs) through both targets; the house image's release with the `bedrock-agentcore` group's names (Stage 17 10.11); `OR-10`, `OR-11` and xxxv's `ListEndpoints` read after the legs; a GitLab backup by hand | `make hub-up`, `make gitlab-up BUILD=1`, `make up ENV=staging ONLY=egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime`, `make up ENV=production ONLY=workloads-egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime` | SB2's loops |
| 2026-12-13 | With nothing up, before SB1's raise: [Claude] PyPI for a wheel of `dbt-core-experimental-parser` that dbt Core 1.12 accepts (Stage 20 decision 6), none on 2026-12-04, and `upstream-releases.md`'s fortnightly reading, due 2026-12-15 | — | nothing |
| 2026-12-13 | SB1: Stage 17's pass 4 (4.1 to 4.6), its endpoint kept up after it at 2.76 USD a day until its member deletes it (decision 6); 6e 6.4's session; 6d 2.8's steps 2 and 3 in `test-experimentation`, step 3's two writes on the user's word, then [user] `test-experimentation` deleted in the portal by its owner (6f 10.2), and its leftovers on the user's word; 6d's remainder last | `make hub-up`, `make up ENV=sandbox GROUPS=bedrock-base,sagemaker-runtime` | nothing; the deletion on SB2's pass 9 too |
| 2026-12-13 and 18 | With nothing up: [Claude] from 2026-12-13, Stage 17 10.11 and 9.8's ML pipeline written on the readings of 2026-11-24 (liii, liv and lvii; the project role for a pipeline, and a parameter inside `VpcConfig`) and the design completed on 2026-12-04 (Stage 17's log): the agent's source and `build-agent-code`, the workflows, a `vpc` tag whose S3 gateway allow-list names the service's `acr-code-*` bucket (liii), the three egress slices at `vpc-egress-v0.21.1`, whose `bedrock-agentcore` group v0.20.0 refuses, with `on.aws.` and `*.on.aws.` in both targets' DNS Firewall allow-lists for `ecr.dkr`'s `*.dkr-ecr.us-west-2.on.aws`, the execution role, both service-linked roles, the boundary's statements, Transaction Search's declaration and price, and the lint's rule that reads a definition file (lxi); [user] on 2026-12-18, the threat-model amendment for the execution role and `TM-28`'s tools, then each apply by name, and the push and merge in `awsds-workflows`; after SB1, [user] the house image's version applied in `data-governance/governance`, each project owner's *Update project* (6d 2.7 step 8), and every existing space moved to it | — | R4's tags, so that neither increment rides them; R4's image release |
| 2026-12-18 | If the wheel exists, the user's choice: `app-dbt`'s move to 1.12, its loop in `app-dbt-dev` and its release through both targets, on 1.11's last day of critical support | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa`; then `make gitlab-up BUILD=1` and both targets' egress with no group, Athena in the base set | the reading of 2026-12-13 |
| 2026-12-19 | SB3: 10.11's loop in `app-genai-dev` (lv, lvi) with 10.8's harness and its evaluation job, the export moot (decision 29 (b)); 9.8's ML pipeline in `app-ml-dev` | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,bedrock-base,bedrock-agent,bedrock-agentcore` | the applies and the image's pin of 2026-12-18, and `sandbox/egress` at `vpc-egress-v0.21.1` |
| 2026-12-20 | R5: `app-genai` `v0.3.0` (10.11) and `app-ml` `v0.3.0` (9.8's ML pipeline) through both targets; a GitLab backup by hand | R4's raise, both targets' egress with `GROUPS=bedrock-base,bedrock-agent,bedrock-agentcore,sagemaker-runtime`: Staging's test leg runs `app-ml-endpoint` from R4 on, asking EC2 first for the `sagemaker.runtime` endpoint (9.8) | SB3's loops; the targets' egress at `vpc-egress-v0.21.1` with `on.aws.` and `*.on.aws.` in their DNS Firewall allow-lists, their `vpc` tag, `genai.tf` and the boundary applied, and the ceiling simulated as each deployment project role (Stage 17 10.11) |
| 2026-12-25 | With nothing up: Stage 17's pass 8, the close, with the MLflow App's and the vector store's bills from Cost Explorer (xx, xxiii); every stage whose items are done closes as Stages 8, 9 and 10 did (N.6 item 12) | — | R5 |
| 2026-12-25 | The warehouse after the trial (N.12.7): the compute raised for an hour with no query (5b x's first half), then a query on `lab` (6h xii) and the admin secret's database half, then lowered | `make hub-up`, `make up ENV=sandbox GROUPS=redshift` | the trial's end on 2026-12-19 |
| 2026-12-26 | With nothing up: [Claude] Cost Explorer for 2026-12-20 to 25 (N.12.7): 5b x, 6h xii | — | the raise of 2026-12-25 |

The order is the dependencies'. SB2 carries what must run inside Sandbox's trial, Stage 19 xiv and Stage 21's
pass 9, and the two increments R4 releases, since each increment changes its application and its grants in one
release (Stage 17 9.8). Inside SB2, Stage 20's runs write `app_etl.trades_notional`, the source of xiv's view,
so xiv's steps 1 to 3 run before Run A and its step 4 after the restore (Stage 19's §Verification xiv in SB2,
Stage 20's 9.3). SB1 waits on nothing and gates only `test-experimentation`'s deletion, so it follows the
sittings that gate others; it may share R4's day, as R2 shared N.10's day 2. The deletion follows both: Stage
21's pass 9 subscribes the project in SB2, and 6d 2.8's steps 2 and 3 run in its two domains in SB1. 10.11
follows 10.7, whose knowledge base its tool retrieves from, and 10.8's harness rides 10.11's loop, whose
endpoint group it needs. SB3 raises no GitLab, so the house image takes the group's names in R4's `BUILD=1`,
from `vpc-egress-v0.21.1`, cut 2026-12-04 (Stage 17 10.11). 9.8's two increments depend on no step of pass 10,
so each rides a pass 10 increment's sittings: the endpoint with 10.7, the ML pipeline with 10.11. Stage 20's
pass 9 waits on no other stage's step and needs the `mwaa` group alone, 9.1 and 9.2 done on 2026-12-04. The
raise of 2026-12-25 exists for 5b x's first half and 6h xii alone; the user may make both moot, and 5b x's
second half, the storage alone, is read from Cost Explorer either way.

The dates that bound the calendar: 2026-12-18, when dbt Core 1.11's critical support ends with `app-dbt`
`v0.1.1` on it (Stage 20 decision 6), no parser wheel for 1.12 on PyPI on 2026-12-04, and no Friday, Saturday
or Sunday from 2026-12-14 to 2026-12-17, so the reading takes 2026-12-13 and a move, if a wheel came,
2026-12-18; 2026-12-19, when Sandbox's Redshift trial ends, at an hour no record holds, so a slipped SB2 takes
2026-12-18 at the latest, lowered before that day ends in UTC; 2027-01-03 and 2027-01-04, when R3's backups by
hand leave the bucket, the newest while GitLab stays down, until R4's and R5's; 2027-01-08, Sonnet 4.5's
successor (6e decision 17, `BS-8`); 2027-01-21, when Production's trial ends. Each Sandbox sitting bills at
N.9.7's rates and each release sitting at N.11.3's, some 4 to 6 USD; pass 4's endpoint adds 2.76 USD a day
while it stands, and 10.7's vector store and 10.11's runtime bill at idle what li and lvi read.

What waits on the user with no date: 6d's 1.1, 1.2 and 6.1 (xvii), and decision 18 after 2.8; 6e 8.3's
budget notification; 6h x's `GRANT` half, another project's removal or the half moot; Stage 19 decision 17
(d)'s report, deferred, and 7.1, keep or delete the data product and the listings; Stage 20 7.1, keep or
delete, a delete of the lineage events needing an identity the domain admits (`SUP-401`); Stage 17 9.11's
leftovers, the two `_train` log groups, the 18 objects under the outputs buckets' `models/app-etl/` and
the workflow `app_etl_app_etl_dev_app_etl_train`; Stage 17 l's `ApplyGuardrail` half, which every layer
grants, so only a negative control in a release sitting answers it, or it stays unanswered. N.5's items wait on their triggers, and each release
sitting reads the newest Amazon Linux release against the runners' image first (Stage 8 xxvii's plan half).

The hours each sitting to come takes were estimated with nothing up on 2026-12-04, at the user's request
(*"Adicione ao schedule uma estimativa de tempo necessário para cada bloco planejado."*). An estimate is the
sum of a sitting's steps, each at the length a sitting that ran measured or at its runbook's figure, N.12.2's
overlaps counted once. A range runs from routine steps finishing early, as N.9's day 1 did, 4 hours 46 minutes
against 6.5 planned, to steps met for the first time running over, as N.9's day 2 did, about 9.5 hours against
8. "Up" runs from the raise's first `make` to `make status` at zero.

| Date | Sitting | Hours | What the estimate rests on |
|---|---|---|---|
| 2026-12-11 | SB2 | about 5.5 up, 5 to 8 | the raise about 0.3, the lowering with §R about 0.5; N.12.2's warehouse block about 4.5: the space beside xiv's steps 1 to 3, about 0.75; Stage 20's Run A with Stage 21's 9.2 to 9.5 in its wait, about 0.75; the grant, then Runs B and C and the restore, about 2; xiv's steps 4 to 6 with Stage 21's 9.6 to 9.8, about 0.75; §U about 0.25. Each run about 15 minutes, as `app-etl`'s chains ran in R3, 17 minutes in Staging and 15 in Production, read after the trail's lag. Stage 17's loops beside the block, 10.7's about 2 and 9.8's endpoint about 1.5 |
| 2026-12-12 | R4 | about 1 with nothing up, then about 4.5 up, 4 to 6 | N.11.4's steps: the raise and the mirror about 0.5; the image's release about 0.7 beside the applications, R3's from its tag at 22:23 to `retire` at 22:56:49, the build 1,124 s; `app-genai` about 1 and `app-ml` about 1.75, their jobs queued on the deploy runner: R2's `app-ml` register and score took 21 minutes 41 seconds in Staging and its Production score 19 minutes, and the endpoint chain's `create` waits up to 3,600 s; the readings about 0.5; the backup and the runners' image about 0.25, R3's backup 42 seconds; the lowering about 0.3. N.11.4's cost takes six to eight hours, an upper bound |
| 2026-12-13 | With nothing up, before SB1 | about 1 | PyPI in minutes, then `upstream-releases.md`'s reading |
| 2026-12-13 | SB1 | about 5.5 up, 4.5 to 7 | pass 4 about 2 (N.10.3); 6e 6.4's hour beside it; 6d 2.8's steps 2 and 3 about 1.5, a space's app taking about nine minutes to its first line (`SUP-456`); 6d's remainder about 1.25, last; the raise and the lowering about 0.5. Then the owner's deletion of `test-experimentation`, about 0.5 |
| 2026-12-13 and 18 | With nothing up | Claude's about 8, 6 to 10; the user's about 2 | 10.7 and 9.8's endpoint went from their first commit at 00:56 UTC to their last apply at 02:54 on 2026-12-04 (#436, #438), on a design made before; 10.11 and the ML pipeline are larger. The user's: the threat-model amendment, each apply by name, the merge in `awsds-workflows`, the image's version and each *Update project* |
| 2026-12-18 | If the wheel exists | about 6, 4 of them up | the move about 2 with nothing up; the loop in `app-dbt-dev` about 1.5 up; one application's release through both targets about 2.5 up |
| 2026-12-19 | SB3 | about 5 up, 4.5 to 8 | 10.11's loop with 10.8's harness about 4 and 9.8's ML pipeline about 2 beside it, both met for the first time in a project; the raise and the lowering about 0.75 |
| 2026-12-20 | R5 | about 1 with nothing up, then about 4.5 up, 4 to 6 | R4's two applications with no image release, each target meeting its first runtime and its first pipeline |
| 2026-12-25 | With nothing up | about 3 | pass 8's Cost Explorer readings and each stage's close |
| 2026-12-25 | The warehouse | about 2 up | N.12.7's hour with no query; the query and its readings, the raise and the lowering, about 1 together |
| 2026-12-26 | With nothing up | about 0.5 | one Cost Explorer query and the records |

The estimates add up to about 27 hours up in six sittings and about 16.5 with nothing up; the move to dbt 1.12,
if the wheel exists, adds about 6. SB2's reading of the endpoint's time to `InService` (xxxv's `dev` half)
refines R4's and R5's `app-ml` hours. The sittings that ran, raise to lowering, in UTC: R1, 2026-11-22 02:00
to 06:14, release G and GitLab's chores, 1 hour 20 minutes of it with the build runner terminated (N.11.1); R2,
2026-11-23, the raise between 16:16 and 16:41 to the hub down at 19:53:59, four releases (Stage 8's log); R3,
the hub up by 21:59 on 2026-12-03 to the last reading at 00:31, two releases, the house image and Stage 12's
acts, the releases' legs from the tags at 22:35 to 23:36 (Stage 12's and Stage 17's logs); N.9's day 1,
2026-11-21 03:10 to 07:56 (6d's log); N.9's day 2, from about 19:45 on 2026-11-21 to 05:15 (Stage 17's log);
N.9's day 3, N.10's day 1 and N.10's day 2 to its closing reads on one raise, from about 18:00 on 2026-11-22
to 02:28 (Stage 17's and Stage 21's logs); N.10's day 2's rest, 2026-11-23, from the raise shared with R2 to
18:23; Stage 21's pass 8, 2026-12-04 00:35 to 02:36 (Stage 21's log).

The sittings that ran from 2026-11-24 to 2026-12-11:

| Date | Sitting | Raise | Waits on |
|---|---|---|---|
| 2026-11-24, ran | With nothing up: by 01:10 UTC, Sandbox's free-trial reading (5b 0.3a), 282.94 at about 01:05, unchanged (#405); Stage 17's pass 6, its APIs with `ML-7` and its pages, nothing created, and `app-genai`'s `parse_answer` fix, merged as #403; Stage 20 xxi, yes, and `./aws/catalog.py`'s `CT-21` to `CT-24`, merged as #404; from 01:47:47, [user] *Update project* in the five projects whose spaces SB1 makes, each domain's ceiling then `525600` (`SUP-380`, 6d's log); from 01:47 to 02:37, Stage 17's readings that create nothing for 10.7, 9.8's two increments and 10.11, and 9.11's loose ends, `<env>/data/`'s `models/` deploy prefix written and planned for an apply after R3, merged as #408; from 02:55 to 03:10, Stage 20's reading of the targets' `app_dbt` source runs, each asset node re-pointed to its own table's (`SUP-483`) and the curation kept, with `SUP-489`, merged as #409. `SUP-466`'s decision moot with reading 6 since 2026-12-04 | — | nothing |
| 2026-12-01, ran | With nothing up, the sittings dated 2026-11-25 to 2026-11-30 not run: from 01:40 to 02:10 UTC, Stage 21's 8.1 and 8.2 (pass 4's trail fits the missing seat, `SUP-493`), xix's bill by service, and 8.3's code planned with its switches off and on; `./aws/catalog.py`, Staging's `trades_notional` re-pointed (`SUP-483`); dbt 1.12's parser still a source distribution alone (Stage 20 decision 6); `awscc` 1.111.0 leaving `SUP-466` as it stands; one pull request | — | nothing |
| 2026-12-03 and 04, ran | R3: `app-genai` `v0.1.1`, `parse_answer`'s fix, and `app-etl` `v0.7.1`, its tree without `--TRAIN_PATH` since #397, through both targets, Stage 12's items beside them (the waiting list's GitLab row); backups by hand at 22:06 and 23:55 UTC on 2026-12-03 and at 00:23 on 2026-12-04; both targets' `shared/app-etl/work/train/` deleted at 23:46 UTC on the user's word (Stage 17 9.11) | `make hub-up`, `make gitlab-up BUILD=1`, `make up ENV=staging ONLY=egress GROUPS=bedrock-base`, `make up ENV=production ONLY=workloads-egress GROUPS=bedrock-base` | nothing: the fix merged on `main` as #403 |
| 2026-12-04, ran | Stage 21's pass 8 in a sitting of its own from 00:35 UTC, Spark reading neither endpoint (decision 5 (b)), and 8.15's Redshift half after it; with nothing up, Stage 17 10.7 and 9.8's endpoint written, planned and applied in Sandbox, Staging and Production, the lint's rule `endpoint` in `awsds-workflows` (#32), 6f 10.1's records and 10.2's applies and deletions, Stage 17 l's owed halves from the targets' policies, trails and Cost Explorer, N.12.6, `vpc-egress-v0.21.1` with the `bedrock-agentcore` group and its `check-gitlab-mirror.py --plan` line, 68 names, and `OR-10`, `OR-11` and `DT-14`'s first runs in both targets (Stage 17 10.11, 9.9 and 10.9) | `make up ENV=sandbox GROUPS=redshift`, the hub up from R3 | 8.1 to 8.3, done 2026-12-01 |
| 2026-12-05 and 11, ran | With nothing up, before SB2's raise: [Claude] `app-genai`'s and `app-ml`'s tars from `main`, each with its digest ([`sagemaker-application.md`](sagemaker-application.md) §D), built 2026-12-05 at 00:52 UTC (Stage 17's log), Stage 20's built on 2026-12-04 (9.2) and read again against `main` (Stage 20's log); Stage 21's 8.15, its Cost Explorer half for 2026-12-04 (xxvi), read at 15:45 UTC (Stage 21's log), and SB2's plans and the instruments (N.12.8); [user] Sandbox's Redshift free trial, the day after Stage 21's pass 8 sitting (5b 0.3a), 281.57 on 2026-12-11 at about 00:40 UTC, 2026-12-04's. SB2 was not raised on 2026-12-05 (Stage 21's log) | — | Cost Explorer holding 2026-12-04, from midday UTC (`SUP-142`) |

The sittings that ran from 2026-11-21 to 2026-11-23, as the calendar of 2026-11-20 dated them:

| Date | Sitting | Raise | Waits on |
|---|---|---|---|
| 2026-11-21, ran | N.9's day 1, run to 6d 7.6 | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa` | the user's acts of N.12.4 |
| 2026-11-21 and 22, ran | N.9's day 2, 6d's remainder left to day 3 | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent` | Stage 17 0.9 |
| 2026-11-22, ran | R1 (N.11.1) beside day 2, its steps 6 and 7 left to R2 | `make hub-up`, `make gitlab-up BUILD=1`, Staging's and Production's egress, Production's warehouse compute after the leg | the rotation |
| 2026-11-22, ran | N.6 item 6, with nothing up, to both fulfilments and Stage 20 5.1's tar | — | nothing: xxvi's portal half and both approvals done 2026-11-22 (N.12.5) |
| 2026-11-22, ran | N.9's day 3 beside N.10's day 1: 10.4's reading 6, 6e 6.4 and 6d's remainder left to a later sitting (N.6 item 7) | one raise with N.10's day 1 (the next row) | nothing: its prerequisites done 2026-11-22 (N.12.5) |
| 2026-11-22, ran | N.10's day 1's warehouse blocks beside N.9's day 3, 6h's 5.4 and 0.4 among them; Stage 19's step 6 left to day 2 (N.6 item 9) | `make hub-up`, `make up ENV=sandbox GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent,redshift`, one raise for both | nothing: item 6's two approvals and Stage 20 5.1's tar done 2026-11-22 |
| 2026-11-22 and 23, ran | N.10's day 2 begun on day 1's raise: Stage 21's passes 2 to 4 with 4.8 and the closing reads by 01:53 UTC, then Stage 19's 5.4 with Stage 21's rollback item 5 by 01:58 UTC (#384), N.6 item 6's revocations at 02:18 and 02:20 UTC, and the lowering from 02:15 to 02:28 UTC | the raise of the row above | day 1 |
| 2026-11-23, ran | Stage 17 10.5 with nothing up (N.6 item 8), its applies the same day | — | 10.4's first answer from Nova Lite, read 2026-11-22 |
| 2026-11-23, ran | N.10's day 2's rest: Stage 21's pass 5 with rollback items 1, 5 and 6, the lowering from 18:12:50 to 18:23:12 UTC; pass 2's data product deleted 2026-11-23; nothing left for 2026-11-25 | `make up ENV=sandbox` in the user's raise: pass 5 needs no warehouse | nothing: day 1 ran 2026-11-22 |
| 2026-11-23, ran, beside the row above | R2 (N.11.2): `app-dbt` `v0.1.1`, `app-ml` and `app-genai` `v0.1.0` and `app-etl` `v0.7.0` through both targets, the lowering ending 19:53:59 UTC | one command of the user's for both: `make hub-up`, `make up ENV=sandbox`, `make gitlab-up BUILD=1`, Staging's and Production's egress with `GROUPS=bedrock-base` | 10.5's applies and N.10's day 2's revocation of Stage 20 5.0's subscription, both done 2026-11-23 |

Then 9.11's estate pull request with nothing up (N.6 item 11), brought forward from 2026-11-24 to 2026-11-23
by the user. `app-dbt`'s release ran in R2
on 2026-11-23, inside 2026-12-18, and N.10's last pass the same day, inside 2026-12-19. N.9's day 3
and N.10's days wait on no result of each other, so either comes first; R2 waits on day 3 and on N.10's day
1, whose pass 5 Stage 20 orders before pass 8, and on N.10's day 2, whose end revoked the subscription behind
5.0's link on 2026-11-23, before any import made it an asset.

R2 shares 2026-11-23 with N.10's day 2's rest, the user's choice that day: R2's acts sit between its
pipelines' legs, an hour or more each. The user raises both sittings' environment at the start with one
command, its Terraform runs in series, since the slices share `TF_PLUGIN_CACHE_DIR`; the hub is lowered
last, once Sandbox reads zero. R1 shared N.9's day 2 that way on 2026-11-22. Pass 5's portal acts are Claude's, in
a Chrome window the user signed in to the portal as the Data Scientist User, each on the user's word. R2's
GitLab acts and any persona sign-in go to another browser profile: a sign-in there as another Identity
Center user ends the portal session, the reason `aws/login.py` passes `--no-browser`. The cost barely
moves: each raise bills by the hour whichever day it runs, and each Sandbox day carries its own Config cycle
either way.

#### N.12.2 The overlaps inside each day

Every day runs two tracks, the user's hands in the portal and Claude's at the terminal, joined only where a
step names the other's result. A trail or a log is read once per block, after its lag
([`log-debugging.md`](log-debugging.md)), never after each act. A run, a job or a pipeline that takes
minutes starts before the step that does not need it.

- **SB1** (N.12.1): one raise, `make hub-up` then
  `make up ENV=sandbox GROUPS=bedrock-base,sagemaker-runtime`, `sagemaker-runtime` for pass 4's
  `InvokeEndpoint` from a space, which times out without
  it since `vpc-egress-v0.20.0` moved `sagemaker.runtime` into that group (2026-12-03). Pass 4's
  endpoint, minutes to create, starts first and stays up after the sitting (Stage 17 decision 6). 6e
  6.4's hour admits no other Bedrock call in the account. 6d 2.8's steps 2 and 3 run in
  `test-experimentation`'s two domains on the raise's base set, each Glue session stopped by hand once it
  answers or fails (Lesson 81); the project's deletion by its owner follows them (6f 10.2). 6d's remainder
  comes last, Stage 17's and 2.8's spaces stopped, so 7.5's window reads no terminal traffic of Claude's,
  and 6.1 (viii)'s reading and the day's records fill 7.7's thirty minutes.
- **R4 and R5**: a release's legs run an hour or more each, and the sitting's other acts sit between
  them, as R1's and R2's did. Before each sitting Claude reads the newest Amazon Linux release against the
  runners' image (N.5), and the day of each tag, before it, the gates' `pip-audit` on each application whose
  pipeline runs it (Lesson 77). A GitLab act or a persona sign-in goes to another browser profile, since a
  sign-in as another Identity Center user ends the portal session. The backup by hand comes last, before
  `make gitlab-down`.
- **SB2 and SB3**: the two applications' loops run side by side, a space each in `app-genai-dev` and
  `app-ml-dev`, each application deployed from its tar before it runs (Lesson 90). A step that waits on a
  create, the endpoint's `InService`, the ingestion job or the runtime's `READY`, starts before the other
  project's step that does not need it. SB2's raise names `sagemaker-runtime` from `vpc-egress-v0.20.0`,
  for 9.8's invocation from `app-ml-dev`.
- **SB2's warehouse block** runs beside Stage 17's loops, in this order, since Stage 20's runs write
  `app_etl.trades_notional`, the source of Stage 19 xiv's view (Stage 19's §Verification xiv in SB2):
  1. The space in `eighth-experimentation` created at the start, beside step 2, its app taking about nine
     minutes to its first line (`SUP-456`).
  2. Stage 19 xiv's steps 1 to 3, the view refreshed on the source as `app-etl-dev`'s run of 2026-11-15
     left it.
  3. Stage 20's Run A (9.3), with Stage 21's 9.2 to 9.5 in its wait and in Claude's reading of it.
  4. Stage 20's 9.4, the grant, on the user's word naming the apply once #451 is merged; then Runs B and C
     and the restore (9.5 to 9.7).
  5. xiv's step 4 on the restore's snapshot, then its steps 5 and 6; Stage 21's 9.6 to 9.8.
  6. [`redshift.md`](redshift.md) §U's steps 1 and 5 for `test-experimentation`, the `DROP USER` on the
     user's word.

  The block takes N.10's day 1 rule on the usage limit: on a breach its steps wait for the user's word
  while the loops run on.

The days that ran:

- **N.9's day 1** (N.9.3): `make up ENV=sandbox GROUPS=mwaa` runs right after `make hub-up`, beside
  Claude's re-plan and `start-associations-once`, since the render waits on no Sandbox slice; the spaces are
  created at once; 4.7's three runs are launched before Stage 20's sitting A, and Claude reads their trail
  in one batch while the user works in `app-dbt-dev`, the negative following when the user returns to
  `eighth-experimentation`; 7.7's thirty minutes hold Claude's 6.1 (viii) reading and the day's records.
  About an hour less than N.9.2's 6.5 hours, 4.7's hour being mostly compute starts and the trail's lag.
- **N.9's day 2** (N.9.4): the training pair's plan is read already (N.12.3); each training job, about five
  minutes, runs while the next notebook cell is written; 3.3 is read with nothing up after the source run
  of about 17:38 UTC, so the day does not wait for it.
- **N.9's day 3** (N.9.5): 9.6's workflow and 10.4's runs proceed side by side, 6e 6.4's window having
  been taken out of the day on 2026-11-22; pass 5's calls and xxiv's `Retrieve` follow. 6d's remainder follows the day's last apply, and 6.1 (viii)'s
  reading and the day's records fill 7.7's thirty minutes.
- **N.10's day 1** (N.10.3): pass 4's endpoint, minutes to create, starts before Stage 20's pass 5. The
  usage limit's amount is the user's value ([`redshift.md`](redshift.md) §C): on a
  breach the warehouse's remaining steps wait for the user's word on a raise for the day, a write, or move
  to day 2, while Stage 17's and Stage 20's blocks run on.
- **N.10's day 2** (N.10.4): Stage 21 pass 5's five-minute revocation wait holds the closing reads.
- **R1 and R2**: a release's legs run an hour or more each. R1's GitLab chores (N.11.1 step 3) filled the
  first leg's wait on 2026-11-22; N.6 item 6 needs nothing up and runs outside any sitting. R2's legs on
  2026-11-23 hold the user's words for N.10's day 2's rest, whose portal acts are Claude's (N.12.1).

#### N.12.3 What was read and built with nothing up on 2026-11-20

Each reading is in the log of the stage that owns it.

- **The instruments**, every check as expected with everything down: `studio`, `remote-ide`, `warehouse`,
  `catalog`, `cicd`, `deploytargets`, `orchestration`, `devenv`, `egress`, `vpn`, `datalake`,
  `sandbox-orchestration`, `sandbox-ml`, `bedrock-usage` and `bedrock-scope`. `OR-2`'s five fails are
  `EXC-25`'s; `DE-2` fails while `sandbox/egress/` is down; the persona profiles' calls fail with no sign-in
  on their session.
- **The commands**: the 134 distinct `aws <service> <command>` this runbook and the stage files of 5b, 6d,
  6e, 6h, 17, 19, 20 and 21 name exist in the laptop's `aws-cli/2.37.12`; a made-up command, the negative
  control, read *"Found invalid choice"*.
- **N.9's day 1**: 4.7's negative runs as written. Simulated with no resource named,
  `eighth-experimentation`'s project role holds `datazone:StartNotebookRun`, `ListNotebooks`,
  `GetNotebook` and `CreateNotebook` through `SageMakerStudioProjectRoleMachineLearningPolicy`'s
  `datazone:*Notebook*`, the boundary and the organization allowing, and the Data Scientist's permission
  set holds none, so a refusal of the negative is DataZone's, never IAM's. With the domain's ARN named the
  same calls read `implicitDeny` naming no statement, `SUP-008`'s reading of an action with no resource
  type. The laptop's client: VS Code 1.146.0 in `/Applications`, its executable `Code`, with no Remote -
  SSH, no AWS Toolkit, no pinned 1.119.1 and no `proxy-on` in `~/.zshrc` (N.12.4); 6d's step 9 reads the
  executable's name from the bundle.
- **N.9's day 2**: the training pair's plan from `main`'s tree at `5dfff219`, `-var
  training_pair_enabled=true`: *"Plan: 0 to add, 1 to change, 0 to destroy."*, `aws_iam_policy.workflows`
  gaining `DescribeATrainingJobNoProjectHolds` and `TagATrainingJobWithTheCallersProject` alone; the
  default plan `No changes`. Saved as `$HOME/tmp/stage17-training-pair-preflight.tfplan`, it applies on day
  2 only while the slice's state and `main`'s tree have not moved; Terraform refuses it otherwise, and the
  day plans again. The evaluation dataset's URL answers 200. Terraform 1.17.2, on the laptop since
  2026-11-21, refuses the file 1.16.6 wrote (`SUP-403`); the pair was planned again with 1.17.2 and saved
  on 2026-11-21 (N.9.4).
- **N.9's day 3**: 6e 6.4's baseline, `./aws/bedrock-usage.py` from 2026-11-01 to 20:16 UTC: 0.0005 USD
  computed over one to four invocations per model. Sandbox's application inference profiles are three,
  the domain's Haiku 4.5 and Nova Lite of 2026-10-19 and `eighth-experimentation`'s Opus 4.5 of
  2026-10-30, none of `app-genai-dev`'s (N.12.4). `./aws/sandbox-ml.py` gained `ML-10` and `ML-11`,
  Stage 17's 9.9 and 10.9 halves, so day 3 reads 9.6's and 10.4's objects with it: at 21:04 UTC every
  call returned, two passes and nine notes for what 9.6 and 10.4 create.
- **R1**: `./scripts/deploy-application.py staging --check` and `production --check`, each project's
  values read and the infrastructure user a member; `./scripts/check-gitlab-mirror.py --plan`, `GM-1` to
  `GM-8` passing, the house image's literal equal to the account's 73 names. Pull request #321's branch took
  `origin/main` at `5dfff219` by merge (`00113780`), its one conflict in
  [`sagemaker-application.md`](sagemaker-application.md) §S's table; `--self-check` printed every stage of
  the four applications `ok`, `app-etl`'s nine variables per stage as on `main`, and `make check` passed. It is
  synced again before R2 (N.12.4), with whatever `main` gained since.
- **R1 and R2's gates**: `pip-audit` 2.10.1 over each lock's runtime set (`uv export --frozen --no-dev`), an approximation of
  the gates' job, which `awsds/ci-gates` holds: *"No known vulnerabilities found"* for `app-etl` (one
  package), `app-ml`'s `code` (48) and `app-dbt` (78), at 20:36 UTC. The gate itself runs on the laptop
  the day of each tag, before the tag (Lesson 77).
- **N.10's day 1**: 6h 5.2b's door, read in `sandbox/warehouse/`'s code (N.12.4). `app-dbt-dev` holds
  the `Tooling` and `SageMakerAIDomain` environments alone, so Stage 20 2.1's *Create database* makes its
  first `DataLake` environment, which carries the subscription target 5.0's link lands in (`SUP-184`).

#### N.12.4 The user's acts before each day

The waiting list holds each as a row. In the calendar's order, the sittings to come first:

- **Before SB2 and R4**: Sandbox's free-trial balance before the raise (5b 0.3a), the reading of the day after
  Stage 21's pass 8 sitting taken on 2026-12-11, 281.57. #451 is merged in the sitting, at Stage 20's 9.4.
  #476, which adds `bedrock:ApplyGuardrail` to `sandbox/egress`'s `bedrock-runtime` endpoint scope, since
  10.7's `triage` calls it first through that endpoint and the scope admitted the two invoke actions alone,
  merged 2026-12-05 at 00:00:38 UTC as `ac56c67e`. #463, which carries SB2's commands, merged 2026-12-04 at
  21:03:11 UTC as `38610b41`; `TM-36`'s amendment for 10.7's service role, accepted, and 10.7 and 9.8's
  applies, done 2026-12-04 (Stage 17's log); xiv's table, chosen 2026-12-04, and its statements in
  `sandbox/warehouse/`, applied from `main` at 15:51:47 UTC that day, the access policy at `v9` (Stage 19's
  log). The spaces of 2026-11-22 in `app-ml-dev` and `app-genai-dev` were deleted on 2026-11-23 (6d's log):
  SB2 makes each anew and copies its application from `examples/` on `main`, deployed before it runs
  (Lesson 90).
- **Before SB1**: *Update project* in the projects whose spaces it makes, so *Create space* offers
  the idle timeout's range (`SUP-380`), done 2026-11-24 in the five (6d's log).
- **Before 6d's remainder**, last in SB1 (N.12.1): nothing new; in it, the remainder's item 1 makes the
  owner's remote-access space anew, `code` deleted on 2026-11-23 (6d's log). Chrome's proxy flag is typed
  in the window itself ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §4.1 [c]).
- **Before SB3 and R5**: the threat-model amendment for 10.11's execution role and `TM-28`'s tools, then
  each apply by name, Transaction Search's in each account among them (Stage 17 10.11); after SB1, the
  house image's version applied in `data-governance/governance` and each project owner's *Update project*,
  so that SB3's spaces carry the `bedrock-agentcore` group's names (Stage 17 10.11).
- **Before the raise of 2026-12-25**: the user's word on it, or 5b x's first half and 6h xii made moot.

The sittings that ran:

- **Before N.9's day 1**:
  - Stage 20 2.1, done 2026-11-21, its source's minute 02:43 UTC, which the sitting's runs keep clear of;
  - the client for 6d 7.5 to 7.7 ([`remote-ide.md`](remote-ide.md) §W): Remote - SSH and AWS Toolkit in a VS
    Code whose settings carry `remote.downloadExtensionsLocally` and `remote.SSH.localServerDownload`. The
    pinned 1.119.1 is a choice, not a prerequisite, and the current client serves 7.5's reading, which is the
    session's source address and its `CONNECT`s;
  - `proxy-on` and `proxy-off` in `~/.zshrc`
    ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §4.1 [b]), which 7.5's window
    runs in every shell;
  - 7.6's contributor in a browser profile of its own, and the monitored profile's tunnel in the WireGuard
    app ([`vpn.md`](vpn.md) §C7).

  All taken by day 1, read 2026-11-21: Remote - SSH 0.128.0 and AWS Toolkit 4.20.0 with both settings,
  `proxy-on` in `~/.zshrc`, the tunnels `mbp` and `mbp-split-tunnel` in the WireGuard app.
- **Before R1**: Production's free-trial balance, read 2026-11-21 at 299.18 of 300.00 (Stage 9's log);
  Stage 19 4.12's membership, which 4.12's approval needs, done 2026-11-21 (Stage 19's log).
- **Before N.9's day 2**: Stage 17 0.9, read 2026-11-21 (Stage 17's log).
- **Before N.9's day 3**: `app-ml-dev`'s MLflow App, and `app-genai-dev`'s first use of Nova Lite, whose
  application inference profile 10.4's `DEV_MODEL_ID` names (`examples/app-genai/README.md`). Both done
  2026-11-22 (N.12.5): the first use is the project's subscription to the model's listing, which an unsaved
  *Run* in the Bedrock IDE's prompt builder made and a playground call does not make (`SUP-445`).
- **After N.9's day 3**: Stage 17 10.5's threat-model acceptance, `TM-36` accepted 2026-11-23, and each
  target's retention mode, by 10.5's commands, declared 2026-11-23 on the user's word.
- **Before N.10's day 1**: N.6 item 6's, Stage 19's xxvi portal half and the approvals of the two
  requests, done 2026-11-22 (N.12.5); N.10.1's acts, and 6h decision 8 (a)'s merge, done 2026-11-22. `sandbox/warehouse/`'s security group
  admits port 5439 from the spaces of the projects in `projects` alone, `eighth-experimentation` alone
  until 6h's step 7 of 2026-11-22, so
  `test-experimentation`'s notebook reaches no workgroup whatever its grant, and 5.2b as written reads the
  network's timeout, not the schema's verbs (Lesson 42). The wide tag admits every project at the IAM layer
  and lets `projects` take a second entry: `test-experimentation` in `projects` within the wide tag's
  applies of 6h's steps 5 and 9 gives it the door, with its access-role policies, at no extra apply.
  The user took decision 8 (a)'s window as standing on 2026-11-22 (pull request #363):
  `test-experimentation` joins `projects` at 6h's step 7, which gives it the rule, and the tag stays.
- **Before R2**: Stage 17 10.5's acts (above); the answer on GitLab's local user's password came on
  2026-11-22 (Stage 19's log). #321 was merged by the user on 2026-11-22 at 13:28:54 UTC as `81d70158`
  (N.11.1 step 6), `make check` and `--self-check` passing on that commit.
- **Before R3**: `parse_answer`'s fix merged on `main`, done 2026-11-24 (#403). After `app-etl`'s
  Production leg, both targets' `shared/app-etl/work/train/` deleted, an act the user names (Stage 17 9.11).

#### N.12.5 What was read and built with nothing up on 2026-11-22, after R1

Each reading is in the log of the stage that owns it.

- **The instruments**, from 08:30 to 08:53 UTC, every check as `AWS_STATE.md` expects with everything down:
  `studio`, `remote-ide`, `warehouse`, `catalog`, `cicd`, `deploytargets`, `orchestration`, `devenv`,
  `egress`, `vpn`, `datalake`, `sandbox-orchestration`, `sandbox-ml`, `bedrock-scope` and `bedrock-usage`.
  `WH-7` and `WH-11` fail until 6h's step 7 (§C); `OR-2`'s fails are `EXC-25`'s; `DE-2` fails while
  `sandbox/egress/` is down; `ML-8` fails on the flow's role (`SUP-447`); the persona profiles' calls fail
  with no sign-in on their session. `make status` read 0.0000 USD/h at 08:20 UTC.
- **N.9's day 3**: its prerequisites, in the portal as the Data Scientist User. `app-ml-dev`'s MLflow App
  `app-ml-dev-mlflow` from the project's gallery, `AutoModelRegistrationDisabled`; `app-genai-dev`'s Nova
  Lite profile `ciceumyodl7y`, created after an unsaved *Run* in the Bedrock IDE's prompt builder subscribed
  the project to the model's listing (`SUP-445`). The tars of `app-ml` and `app-genai` and their `.env`
  files under `$HOME/tmp/stage17-day3/`, from `77fc285a` (Stage 17's log). `./aws/bedrock-usage.py` from
  2026-11-01 to 08:30 UTC: 0.0346 USD computed, day 2's embeddings and Haiku 4.5 most of it.
- **N.10's day 1**: `sandbox/warehouse/` planned from `main` at `77fc285a` with both switches named, *"Plan:
  7 to add, 2 to change, 0 to destroy."* at 08:48 UTC, as 6h's step 7 expects; nothing saved. N.6 item 6's
  two requests made at 08:27:36 and 08:28:16 UTC, both `PENDING` (Stage 19's and Stage 20's logs). 6f's 2.3
  to 2.5 run: `test-experimentation`'s subscription to `house-price` queried and revoked, and
  `my-data-product` granted to it by its owner (6f's log). In the afternoon, Stage 19's xxvi portal half
  (13:35 to 13:50 UTC) and both approvals as the Governance Manager (14:04:10 and 14:05:14 UTC), each
  fulfilment read on both sides with `catalog.py`, `datalake.py` and `deploytargets.py` passing (Stage 19's
  and Stage 20's logs). Then Stage 20 5.1: the link `trades_notional` read in `app_dbt`, the model
  `notional_by_desk_prod` on `claude/stage-20-5.1-notional-by-desk-prod` at `2de42b7a`, a branch no tag
  carries, 88 tests passing and the lint `ok`, and from it `$HOME/tmp/stage20/app-dbt.tar`, SHA256
  `b86bec1e…` (Stage 20's log).
- **R2**: #321's branch took `origin/main` at `77fc285a` by merge (`e6538fb0`, 29 commits, no conflict), its
  `--self-check` printing every stage of the four applications `ok` and `make check` passing (Stage 20's
  log). `awsds-workflows lint` at `4401f91`, the pin each application's next tag takes, reads `ok` for
  `app-etl` (9 files), `app-ml` (6) and `app-genai` (3) with each pipeline's options; `app-dbt` carries the
  pin already.

#### N.12.6 What was read and built with nothing up on 2026-12-04

Each reading but the instruments' is in the log of the stage that owns it.

- **The instruments**, from 15:20 to 15:25 UTC, every check as `AWS_STATE.md` expects with everything down:
  `studio`, `remote-ide`, `warehouse`, `catalog`, `cicd`, `deploytargets`, `orchestration`, `devenv`,
  `egress`, `vpn`, `datalake`, `sandbox-orchestration`, `sandbox-ml`, `bedrock-scope` and `bedrock-usage`.
  `DE-2` fails while `sandbox/egress/` is down; `OR-2`'s 15 fails are `EXC-25`'s; the `awsds-ctadmin-orgfull-*`
  and `awsds-deploy-prod` profiles fail with no sign-in on their sessions. `ML-8` passes, the flow's role
  gone with its environment (Stage 17's log). `US-15` notes Sandbox's five log groups of deleted Tooling
  environments (`SUP-174`) and the flow `Q9HHV1YRRX` with its alias `TSTALIASID`: the tagging API still
  listed both at 15:28:07, 14 h 35 min after `DeleteFlow` at 00:53:18, while `GetFlow` read
  `ResourceNotFoundException` and `ListFlows` nothing. `make status` read 0.0000 USD/h at 15:20 UTC. The
  Amazon Linux parameter reads `ami-0fd83bac0b1385118`, released 2026-11-27 and the runners' image on
  2026-12-03 (Stage 12's log), so Stage 8 xxvii's plan half waits on the next release.
- **Stage 20's pass 9**: 9.1's baseline from 15:18:02 to 15:18:56 UTC, the project role's simulation
  `implicitDeny` for both Glue lineage actions and the catalog's graph empty for the table; 9.2's tars at
  15:19:10 under `$HOME/tmp/stage20-9/`, from `d9bbcc20`, and the grant as
  [pull request #451](https://github.com/felipenoris/AWS-DataScience/pull/451), planned `0 to add, 1 to
  change, 0 to destroy` and unmerged until 9.4. With 9.1 and 9.2 done the pass rides SB2 (N.12.1).
- **Stage 19's xiv**: the access role's simulations and Lake Formation's grants read, and its Glue
  statements planned in `sandbox/warehouse/` at 15:16:47 UTC, *"Plan: 0 to add, 1 to change, 0 to
  destroy."*; the sitting's step 1 gains `DATA_LOCATION_ACCESS` on the view's location, named to the access
  role; `eighth-experimentation` reads `ACTIVE`. The statements are [pull request #453](https://github.com/felipenoris/AWS-DataScience/pull/453),
  applied from `main` at 15:51:47 UTC on the user's word, *"0 added, 1 changed, 0 destroyed"*.

#### N.12.7 The warehouse after the trial

Sandbox's Redshift trial ends on 2026-12-19, and the first Redshift line this estate pays arrives after it
([`redshift.md`](redshift.md) §C). One raise answers 5b x's first half, whether a workgroup with no query
running bills 0.00, and 6h xii, what a query costs on the bill; the user may make both moot. 5b x's second
half, the storage alone with the compute destroyed, is read from Cost Explorer whether the raise runs or
not. Claude's commands run as the infrastructure user with `InfrastructureAccess` in Sandbox Account 1
(`awsds-infra-sandbox-1`).

1. **[user] The raise**, the other sessions told first: `make hub-up`, then
   `make up ENV=sandbox GROUPS=redshift AUTO=1`. **[Claude]** writes down the minute the compute slice's
   apply ends.
2. **The hour with no query**: no portal tab, no notebook, no space, and no `./aws/warehouse.py --sql`,
   which is a query. `./aws/warehouse.py awsds-infra-sandbox-1` without `--sql` reads the burn line alone.
3. **[Claude] `ChargedSeconds` by half hour** over the hour, by [`redshift.md`](redshift.md)'s *Reading a
   sitting's cost* step 2: zero expected; a charged half hour answers the first half the other way.
4. **[Claude] One query**, its minute written down: `SELECT count(*) FROM lab.hello` through the Data API as
   the admin, then `./aws/warehouse.py awsds-infra-sandbox-1 --sql`, which reads whether the database
   followed the admin secret's rotations with no workgroup (`EXC-13`). `ChargedSeconds` read again for
   their half hour.
5. **[user] The lowering**: `make down ENV=sandbox`, then `make hub-down`. **[Claude]** `make status` reads
   0.0000 USD/h.
6. **[Claude] On 2026-12-26**, from midday UTC (`SUP-142`), with nothing up:

   ```bash
   aws ce get-cost-and-usage --profile awsds-infra-sandbox-1 --time-period Start=2026-12-20,End=2026-12-26 --granularity DAILY --metrics UnblendedCost UsageQuantity --filter '{"Dimensions":{"Key":"SERVICE","Values":["Amazon Redshift"]}}' --group-by Type=DIMENSION,Key=USAGE_TYPE --output json
   ```

   2026-12-25's compute line against steps 3 and 4's `ChargedSeconds` times 0.0001 USD, with the 60-second
   minimum as billed; 2026-12-20 to 2026-12-24 carry the storage alone, 5b x's second half. The readings go
   to 5b's and 6h's logs and `PRICING.md`'s Redshift rows, and `redshift.md` §Z's owed row on the bill is
   struck.

#### N.12.8 What was read with nothing up on 2026-12-05, before SB2

Each reading but the instruments', the endpoint quota's and the raise's plans is in the log of the stage that
owns it. Claude's reads, as the infrastructure user with `InfrastructureAccess`, the `awsds` token valid to
16:37:18 UTC; the plans with no plan file, from `main` at `3c9085db`.

- **The raise's plans**, 15:43:34 to 15:44:13 UTC, with `TF_VAR_optional_service_groups` as SB2's `make up`
  sets it (`mwaa`, `bedrock-base`, `bedrock-agent`, `sagemaker-runtime`, `redshift`): `sandbox/egress/`
  *"Plan: 27 to add, 0 to change, 0 to destroy."*, 18 interface endpoints, the base set's eleven with
  `airflow-serverless`, `bedrock`, `bedrock-runtime`, `bedrock-agent`, `bedrock-agent-runtime`,
  `sagemaker.runtime` and `redshift-serverless`, and the DNS Firewall's nine objects, the `bedrock-runtime`
  endpoint's two statements naming `bedrock:ApplyGuardrail` (#476); `sandbox/warehouse-compute/` *"Plan: 2
  to add, 0 to change, 0 to destroy."*, the workgroup and its usage limit; `sandbox/probes/` *"Plan: 4 to
  add, 0 to change, 0 to destroy."*.
- **Stage 20's 9.4 and Stage 21's 9.2**, planned against the state: 9.4 *"Plan: 0 to add, 1 to change, 0 to
  destroy."* with #451's statement on `main`'s tree, #451 `MERGEABLE`; 9.2's counts as the stage file
  carries them.
- **Stage 21's 8.15**, Cost Explorer for 2026-12-04 at 15:45 UTC: xxvi answered, and the day's Bedrock line
  read as two ingestion jobs an *Update project* started in `eighth-experimentation` (`SUP-524`), their model
  calls through endpoint ids the account does not hold (`SUP-426`).
- **The tars**, the seven files in `~/tmp/stage17-sb2/` and `~/tmp/stage20-9/`, at the digests their logs
  carry; `main` changed nothing under `examples/`, `terraform-live/`, `terraform-modules/` or `scripts/` from
  `c20ba8d6`, where the first were built, to `3c9085db`.
- **The instruments**, 15:49:49 to 16:16:57 UTC, as every `awsds-infra-*` profile and `awsds-policy-canary`,
  each verdict one `AWS_STATE.md` expects (pass, note): `studio.py` 56, 7; `remote-ide.py` 2, 3;
  `warehouse.py` 15, 19; `catalog.py` 17, 8; `cicd.py` 15, 4; `deploytargets.py` 56, 1; `orchestration.py`
  169, 4, with `OR-2`'s fifteen fails (`EXC-25`) as on 2026-12-04; `devenv.py` 3, 2, with `DE-2`'s fail while
  `sandbox/egress` is down; `egress.py` 15, 1; `vpn.py` 8, 0; `datalake.py` 24, 8; `sandbox-orchestration.py`
  47, 16; `sandbox-ml.py` 73, 93; `bedrock-scope.py` 7, 1, `BS-8`'s Sonnet 4.5 `LEGACY` with extended access
  to 2027-01-08; `bedrock-usage.py` 5, 0, December's 2,918 invocations on `p391nstyc81c` computing 0.0131
  USD, Cost Explorer's line. The calls that failed are the eleven profiles of the sessions `awsds-ctadmin`,
  `awsds-deploy`, `awsds-devenv`, `awsds-governance` and `awsds-scientist`, which hold no token. `make
  status` at 16:16:57: 0.0000 USD/h passive, nothing billing by use.
- **The endpoint quota** of 10.7 and 9.8, `ml.m5.large for endpoint usage` (`L-614B09FD`): 30.0 in Sandbox,
  Staging and Production at 16:11:59, as on 2026-11-24.
- **Left before the raise**: a new sign-in as the infrastructure user once the token ends (`SUP-465`). The
  user's free-trial reading (5b 0.3a) came on 2026-12-11 at about 00:40, 281.57 in Sandbox and 299.15 in
  Production, 2026-12-04's, and SB2 was not raised on 2026-12-05 (Stage 21's log).

#### N.12.9 What was read with nothing up on 2026-12-11, before SB2

Read on SB2's day before the raise, at the user's request: *"Faça toda a preparação necessária para a sessão
prevista para hoje, SB2. Antecipe para agora tudo o que for possível, e faça toda a preparação de artefatos, no
que for possível preparar neste momento sem o ambiente no ar."* Each stage's share was read by a session of its
own and is in that stage's log. Claude's reads here ran as the infrastructure user with `InfrastructureAccess`,
the `awsds` token valid to 20:56:54 UTC and, after the user's new sign-in, to 21:23:20. The plans ran from a
tree whose `terraform-live/`, `terraform-modules/` and `scripts/` equal `main` at `5d71e428`, with no plan
file.

- **The raise's plans**, 20:05:08 to 20:05:49 UTC, with `TF_VAR_optional_service_groups` as SB2's `make up`
  sets it: `sandbox/egress/` *"Plan: 27 to add, 0 to change, 0 to destroy."*, 2026-12-05's 18 interface
  endpoints and nine DNS Firewall objects, the `bedrock-runtime` endpoint's two statements naming
  `bedrock:ApplyGuardrail`; `sandbox/warehouse-compute/` *"Plan: 2 to add, 0 to change, 0 to destroy."*;
  `sandbox/probes/` *"Plan: 4 to add, 0 to change, 0 to destroy."*.
- **Stage 21's 9.2 and Stage 20's 9.4**, 20:05:53 to 20:07:16: `sandbox/warehouse/` with pass 8's three
  switches *"Plan: 2 to add, 1 to change, 0 to destroy."*, with the tag alone *"No changes."*;
  `sandbox/data/` with the key statement *"Plan: 0 to add, 1 to change, 0 to destroy."*, at its defaults
  *"No changes."*; `sandbox/workflows/` *"No changes."* on `main`'s tree and *"Plan: 0 to add, 1 to change, 0
  to destroy."* with #451's diff applied, then reverted. #451 at `a75daeb6` reads `MERGEABLE`, `CLEAN`
  against `5d71e428`, its check passing.
- **`make status`** at 20:09:25: every slice down or its host stopped, *"passive burn: USD 0.0000/h"*, no
  Studio app billing, no EMR Serverless application started and no OpenSearch Serverless collection.
- **The instruments**, 20:12:28 to 20:18, each verdict one `AWS_STATE.md` expects (pass, note): `studio.py`
  56, 7, the six Sandbox domains pinned to the house image's version 13, the failed calls those of the
  profiles whose sessions hold no token, as on 2026-12-05; `devenv.py` 3, 2, with `DE-2`'s fail while
  `sandbox/egress` is down; `egress.py` 15, 1; `vpn.py` 8, 0 with every `awsds-infra-*` profile.
- **6h's `redshift.md` §U for `test-experimentation`** (6h's log): no Redshift connection, and the admin
  secret's next rotation by 2026-12-19 at 01:59:59, after SB2; the reads that precede the `DROP USER`, in 6h's
  stage file.
- **Stage 17's loops**, 20:09 to 20:35 (Stage 17's log, pull request #483): the tars, the workers' archives
  and the export files in `~/tmp/stage17-sb2/` at 2026-12-05's digests, `examples/app-genai` and
  `examples/app-ml` unchanged to `5d71e428`, every export value equal live; 9.8's `latest/` in place and no
  `app-ml-endpoint-*` object, the endpoint quota 30; 10.7's guardrail `READY` at version 2, no knowledge base
  in the project, the index empty; both domains on image 13 with no space, `L-71FAF417` at 10 for SB2's four
  spaces; `sandbox-ml.py` 73, 85, `bedrock-scope.py` 7, 1, `bedrock-usage.py` 5, 0. `BS-8` names Opus 4.5
  `LEGACY` beside Sonnet 4.5, public extended access from 2027-02-23, a row of the waiting list. The order
  and the commands are Stage 17's "SB2, the `dev` loops of 10.7 and 9.8": 9.8 first, 10.7 during the
  endpoint's create.
- **Stage 19 xiv**, 20:09:49 to 20:27:03 (Stage 19's log, #485): every piece as on 2026-12-04, the view's
  prefix empty, no table `trades_by_desk`, the source `ICEBERG` at `format-version` 2 with its snapshot of
  2026-11-15, the portal policy at `v9`, no Lake Formation grant naming the access role; `warehouse.py` and
  `catalog.py` as `AWS_STATE.md` expects. The commands corrected: the empty check under `--no-paginate`,
  the Lake Formation read-back through every page (`SUP-107`), step 6 removing the files the drop leaves, on
  the user's word. The user's cells are `~/tmp/stage19-xiv/xiv.ipynb`, one gated cell a step.
- **Stage 20's pass 9**, 20:09 to 20:24 (Stage 20's log, #484): the tars at 2026-12-04's digests; 9.3's image
  still `v0.7.1-6c4ab636`; the baseline before Run A, the job at Glue 6.0 with the listener, the table at
  version 1 of 2026-11-15, 502 lineage events in the domain and no node in Glue's own graph, the role's
  simulation `implicitDeny` for `glue:PostLineageEvent`; `sandbox-orchestration.py` 47, 16 and `catalog.py`
  16, 9, `CT-21`'s seven-day window holding no event. Glue's lineage API keeps no history, so each run's
  catalog graph is read before the next run starts.
- **Stage 21's pass 9**, 20:09:43 to 20:26:48 (Stage 21's log, #482): 9.1 as on 2026-12-04; everything pass
  9 builds absent; the Lake Formation settings saved as `~/tmp/s21-p9-lf-2026-12-11.json`, equal sorted to
  pass 8's file; `warehouse.py` 15, 19, `catalog.py` 16, 9. The commands corrected: 8.2's key policy read by
  the key's id, `TAG=true` the default, and 9.2 and 9.8 reading the portal policy by statement, since it
  carries xiv's two beside `ReadTheFederatedCatalog`.
- **The scheduled data sources inside SB2**, each start fixed to the second (`SUP-489`, Stage 20's log):
  `eighth-experimentation`'s on `glue_db_blerpkhn9nj7o0` at 21:32:10 UTC, which imports xiv's view if it
  stands then; `app-etl-dev`'s on `app_etl` at 23:34:09, with no run of Stage 20's pass in flight then;
  `test-experimentation`'s on `glue_db_4zojr4rr6bmnww` at 02:51:09, which imports Stage 21's link as an asset
  if it stands then, so 9.7 comes before it or 9.8 deletes the asset; `app-dbt-dev`'s at 02:54:41, which
  reads nothing SB2 writes.
- **Left before the raise**: a token valid at each Terraform act (`SUP-465`): the user's sign-in of about
  20:23 read `expiresAt` 21:23:20, an hour, so the sitting's applies each read it first and a sign-in comes
  when it has passed. The pull requests #482 to #485 and this one carry documentation alone.

## Q. After the quotas: Stage 10's pass 3

The quotas are above zero since 2026-10-24 (§0.2), and pass 3 is the data release's (§V steps 3, 6 and 7).

## R. The readings at the end of every sitting

```bash
./aws/egress.py awsds-infra-prod awsds-infra-staging awsds-infra-sandbox-1
```

With the tunnel down, each command runs with `NO_PROXY='*'`: macOS's system proxy otherwise breaks the `aws` CLI
and `gh` (`SUP-334`).

Zero burn in every account the sitting raised, no interface endpoint left, no NAT gateway anywhere;
then the stage's own instrument (`cicd.py`, `deploytargets.py`, `orchestration.py`, `datalake.py`,
`warehouse.py` after §W), `make status`, whose passive and active burns both read USD 0.0000 once
nothing is up, and the log entry of each step, in the sitting it ran.
`make status` also lists each EMR Serverless application started and each OpenSearch Serverless
collection, which a portal deployment leaves and `make down` never deletes. After a
Sandbox sitting, no Studio app in any of Sandbox's domains, nine across its six projects on 2026-11-20,
since an open portal page starts one again after the down's hook (N.3 step 10). The loop reads the domains
rather than naming them:

```bash
for d in $(aws sagemaker list-domains --query 'Domains[].DomainId' --output text --profile awsds-infra-sandbox-1 --region us-west-2); do aws sagemaker list-apps --domain-id-equals "$d" --query 'Apps[?Status!=`Deleted`].[SpaceName,AppType,Status]' --output text --profile awsds-infra-sandbox-1 --region us-west-2; done
```
