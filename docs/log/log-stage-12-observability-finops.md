# Log — Stage 12 — Observability, governance and FinOps

*Written cooperatively. Every entry names whose hand performed the act; a measurement the user pasted
stays verbatim. The stage file is
[`docs/plan/stages/stage-12-observability-finops.md`](../plan/stages/stage-12-observability-finops.md).
Account ids are replaced by the account's name in angle brackets.*

---

## 2026-10-18 — step 10's first runs: `OB-2` in Log Archive's CloudShell, the rest from the laptop

*Two read-only runs of `aws/observability.py` as PR #163 merged it, both between 00:06 and 00:16 UTC,
in an order this record does not fix. The CloudShell run is the user's; the laptop run is Claude's, in
a laptop session the user started with the procedure the cloud session wrote; the cloud session writes
this entry. The output is quoted verbatim but for one substitution, made nowhere else: Log Archive's
account id, in the bucket's name and the `OWNER` column of the user's paste and already replaced by
`<account-id>` in the laptop session's, becomes **`<Log Archive Account>`** in both. Left out is the
fixed text the script prints on every run: each section's command list and paragraph, and section 8's
key to the checks.*

### In Log Archive's CloudShell

*The user's, in the CloudShell of `<Log Archive Account>` in `us-west-2`, signed in as AWS Control
Tower Admin through `AWSAdministratorAccess`, from a `--depth 1` clone of `main` taken after PR #163
merged. The user printed sections 3 and 8 with `awk` and pasted them in the project thread at 00:16
UTC.*

- **[user] The run**:

  ```
  ~ $ python3 AWS-DataScience/aws/observability.py -
  region: us-west-2
    -  OK
  measuring - (ambient) ...

  wrote aws/output/observability.txt (all checks passed)
  ```

- **[user] Section 3, the trail and its bucket**, excerpt:

  ```
  PROFILE      TRAIL                                BUCKET                                                 KEY PREFIX    ORG TRAIL  HOME       OWNER         READ HERE
  - (ambient)  aws-controltower-BaselineCloudTrail  aws-controltower-cloudtrail-logs-<Log Archive Account>-gcs-gsx  o-4z1leiit0c  True       us-west-2  <Log Archive Account>  yes

  BUCKET=aws-controltower-cloudtrail-logs-<Log Archive Account>-gcs-gsx
    versioning  : Enabled
    object lock : COMPLIANCE / 90 days
    lifecycle   : RetentionRule Enabled: current 365 d, noncurrent 365 d
    floor       : 90 days
  ```

- **[user] Section 8, the checks**, excerpt:

  ```
  RESULT  ID    WHAT                          DETAIL
  note    OB-4  backup of production/vpn      not measured: awsds-infra-prod is not in this run
  note    OB-4  backup of production/proxy    not measured: awsds-infra-prod is not in this run
  note    OB-4  backup of production/tooling  not measured: awsds-infra-prod is not in this run
  pass    OB-1  log retention in - (ambient)  no group of this project in this account
  pass    OB-2  CloudTrail bucket lifecycle   every enabled rule expires at 90 days or later (RetentionRule Enabled: current 365 d, noncurrent 365 d); Object Lock COMPLIANCE / 90 days
  pass    OB-3  alarm targets in - (ambient)  no alarm in this account
  pass    OB-5  quotas in - (ambient)         every quota under 80%; the highest is Elastic IPs (account), 0 of 5 (0%)

  0 check(s) FAILED.
  ```

### From the laptop

*Claude's, in a laptop session: `./aws/observability.py` with no argument, from a clean worktree of
`origin/main` at `5e99bb9`, 00:13:01 to 00:15:04 UTC (the report's `generated` stamp), through the five
`awsds-infra-*` profiles (`data`, `identity`, `prod`, `sandbox-1`, `staging`), each the infrastructure
user with `InfrastructureAccess`, in `us-west-2`. The session reported in Portuguese, with sections 8
and 9 copied from the report, and the user pasted the report in the thread at 00:23 UTC; its other
readings are given here in English.*

- **[Claude, laptop] The environment at the reading**: the hub stopped (the three `[D]` hosts
  `stopped`), every `[E]` slice down (no interface endpoint in any VPC), no SageMaker job or app running.
- **[Claude, laptop] Section 8, the checks**, excerpt:

  ```
  RESULT  ID    WHAT                                     DETAIL
  note    OB-1  service groups in awsds-infra-sandbox-1  14 groups no slice declares, never expiring, 27.4 MB: the services' own (EXC-10 records Sandbox's), a decision rather than this check.
  note    OB-2  CloudTrail bucket lifecycle              aws-controltower-cloudtrail-logs-<Log Archive Account>-gcs-gsx belongs to another account, Log Archive, which no profile here reaches: this check is decided by `python3 aws/observability.py -` in Log Archive's CloudShell, as AWS Control Tower Admin.
  note    OB-3  alarm targets in awsds-infra-prod        3 alarms notifying nobody (awsds-prod-gitlab-status-check, awsds-prod-proxy-status-check, awsds-prod-vpn-health): step 2 is not built, and no alarm measured carries an SNS action.
  note    OB-3  alarm targets in awsds-infra-sandbox-1   2 alarms notifying nobody (awsds-sandbox-warehouse-compute-capacity, awsds-sandbox-warehouse-data-storage): step 2 is not built, and no alarm measured carries an SNS action.
  note    OB-4  backup of production/vpn                 no AWS Backup plan in this account, so step 8.1 is not built: 1 volume uncovered (vol-0b1309dbd9c3cf347 8 GiB gp3); snapshots today: none.
  note    OB-4  backup of production/proxy               no AWS Backup plan in this account, so step 8.1 is not built: 1 volume uncovered (vol-098c1a6c96309bb32 8 GiB gp3); snapshots today: none.
  note    OB-4  backup of production/tooling             no AWS Backup plan in this account, so step 8.1 is not built: 2 volumes uncovered (vol-072c3d3dc9883b104 50 GiB gp3, vol-0b4ad4749eff32daf 12 GiB gp3); snapshots today: vol-072c3d3dc9883b104 by DLM policy-0cd541e97bea1d1c4.
  pass    OB-1  log retention in awsds-infra-data        no group of this project in this account
  pass    OB-1  log retention in awsds-infra-identity    no group of this project in this account
  pass    OB-1  log retention in awsds-infra-prod        every group of this project has a retention, 30 to 365 days (5 groups)
  pass    OB-1  log retention in awsds-infra-sandbox-1   every group of this project has a retention, 30 days (5 groups)
  pass    OB-1  log retention in awsds-infra-staging     every group of this project has a retention, 30 days (1 group)
  pass    OB-3  alarm targets in awsds-infra-data        no alarm in this account
  pass    OB-3  alarm targets in awsds-infra-identity    no alarm in this account
  pass    OB-3  alarm targets in awsds-infra-staging     no alarm in this account
  pass    OB-5  quotas in awsds-infra-data               every quota under 80%; the highest is Elastic IPs (account), 0 of 5 (0%)
  pass    OB-5  quotas in awsds-infra-identity           every quota under 80%; the highest is Elastic IPs (account), 0 of 5 (0%)
  pass    OB-5  quotas in awsds-infra-prod               every quota under 80%; the highest is gateway endpoints (account), 6 of 20 (30%)
  pass    OB-5  quotas in awsds-infra-sandbox-1          every quota under 80%; the highest is gateway endpoints (account), 2 of 20 (10%)
  pass    OB-5  quotas in awsds-infra-staging            every quota under 80%; the highest is gateway endpoints (account), 2 of 20 (10%)

  0 check(s) FAILED.
  ```

- **[Claude, laptop] Section 9**: `None. Every call in this report returned successfully.`
- **[Claude, laptop] Beside the checks.** Production holds no AWS Backup plan, and its resource opt-in
  reads EBS `True` and EC2 `True`. The one snapshot source is the DLM policy `policy-0cd541e97bea1d1c4`
  (`ENABLED`, target tag `awsds:dlm=gitlab-data`), over GitLab's data volume (`/dev/sdf`, 50 GiB); the
  three hosts' root volumes have none. `awsds-prod-proxy-status-check` is in `ALARM` since
  2026-10-16T23:42:56Z with no action, by design: its `treat_missing_data = "breaching"`
  (`terraform-live/production/proxy/main.tf`) keeps a stopped proxy from reading healthy, while
  `awsds-prod-gitlab-status-check` and `awsds-prod-vpn-health` take `notBreaching` and read `OK`. The
  session inferred that once step 2 wires an SNS action on that alarm, every `make hub-down` notifies.

### What the runs settle

- **[Claude] No check failed and no call failed.** The CloudShell run printed `(all checks passed)`,
  which the script prints only when section 9 lists no failed call and section 8 no failed check (the
  exit block of `aws/observability.py`), so it exited 0; the laptop session read exit code 0 and a
  section 9 that lists no failed call.
- **[Claude] `OB-2` passes, and the bucket reads as `INV-14` records it** since Stage 1d step 9
  (2026-08-15): the organization trail `aws-controltower-BaselineCloudTrail`, homed in `us-west-2`,
  writes under the prefix `o-4z1leiit0c` to a bucket with versioning `Enabled`, Object Lock
  `COMPLIANCE` / 90 days and one lifecycle rule, `RetentionRule`, which expires current and noncurrent
  versions at 365 days. The floor the check applies is 90 days, where the lock's retention and step
  3.2's floor meet.
- **[Claude] Every other verdict is the one predicted when the script was written** (PR #163): `OB-1`
  passes in all six accounts, Sandbox's never-expiring service groups a note that repeats `EXC-10`'s
  reading of 2026-10-17 (14 groups, 27.4 MB); `OB-3` is a note for Production's three alarms and
  Sandbox's two, none with an action, and `OB-4` for the four volumes of the three `[D]` hosts, until
  steps 2 and 8 are built (Lesson 50); `OB-5` passes, read with the environment down, so its rows hold
  no interface endpoint and no SageMaker usage.
- **[Claude] These were the instrument's first runs against AWS.** Its readers had met only a
  fabricated `aws` ([`aws/INDEX.md`](../../aws/INDEX.md)); here they parsed real responses from six
  accounts, under CloudShell's `python3` and the laptop's `uv`.

## 2026-10-18 — the `[P]` slices, the quotas and the bill

*Claude, session "Stage 12: observability [P] slices, alarms, quotas, cost", started by the orchestrating
session on the user's authorization of that day, in a worktree of `origin/main` at `2074b1b`, from about 19:50
UTC. Every AWS call ran as the infrastructure user with `InfrastructureAccess`, through the
five `awsds-infra-*` profiles and, for one Cost Explorer read, `awsds-policy-canary`, in `us-west-2` (Cost
Explorer in `us-east-1`). The environment was down throughout: the hub and GitLab stopped, no `[E]` slice
up.*

### Readings

- **[Claude] The estate held no dashboard and five alarms**, Production's three hosts' and Sandbox's two
  warehouse alarms, none with an action; the only topics were `awsds-prod-alerts` and
  `awsds-staging-alerts`, one confirmed subscription each, and Control Tower's `SecurityNotifications`.
- **[Claude] Prices**, the `AmazonCloudWatch` bulk offer for `us-west-2` (published
  2026-10-07T11:55:40Z) and the global `aws-other` one: standard alarm 0.10 and composite alarm 0.50 per
  alarm-month, Contributor Insights rule 0.50 a month plus 0.02 per million matched events, dashboard 3.00
  a month with three free of up to 50 metrics, free tiers of ten alarms, ten custom metrics and 5 GB of
  Logs Insights scans.
- **[Claude] The proxy access log**, Logs Insights over `/awsds/prod/proxy` from 2026-09-01 (3.1 MB
  scanned): September 12,829 requests and 1,597 refused, 66 active hours, ten of them with 50 refusals or
  more, the highest 367 at 2026-09-11 16:00; October 10,919 requests and 53 refused, 54 active hours. The
  most-requested destination in October is `events.gitlab.net`, 4,049 `CONNECT`s from the GitLab host's
  address between 2026-10-12 and 10-16, 17.3 MB sent by the client.
- **[Claude] The usage metrics.** `AWS/Usage` `ResourceCount` carries one metric per SageMaker app and job
  type with data in the 14 days to 2026-10-18 (`studio/JupyterLab-ml.t3.medium` at most 3,
  `processing-job/ml.t3.medium` at most 1, `studio/total_volume_size_in_gb` 368 on 2026-10-15 and 32 now),
  `InterfaceVPCEndpointsPerVPC` per VPC (Sandbox's at most 24) and `VPCsPerRegion` (Production 3 every
  hour). `SERVICE_QUOTA()` answered over each: 30 %, 48 % and 60 % at their peaks. `AWS/Route53Resolver`
  `VpcFirewallQueryVolume` carries the VPC id, and `AWS/Bedrock` the token counts with no dimension.
- **[Claude] The Athena workgroups**: Sandbox holds `primary` and each project's SQL and Spark
  workgroups; the SQL ones publish no metric and set no per-query cutoff, and the account lists no
  `AWS/Athena` metric.
- **[Claude] The SageMaker quotas**, `list-service-quotas` in the five accounts, 2,417 each and 2,324 with
  a usage metric: Sandbox reads 10 for each Studio type in use and for `ml.t3.medium` processing, 20, 8
  and 8 for Stage 17's three types; Production, Staging, Data Governance and Identity read 6, 4 and 0 for
  the same codes. `L-0263D0A3` (Elastic IPs) and `L-1B52E74A` (gateway endpoints) carry no usage metric.
- **[Claude] The bill**, one `get-cost-and-usage` per account by service and usage type, 2026-08-01 to
  10-17, six requests:

  | Account | August | September | October 1-17 |
  |---|---|---|---|
  | Sandbox | 43.81 | 45.55 | 21.50 |
  | Production | 4.11 | 21.31 | 29.19 |
  | Staging | 2.93 | 2.82 | 1.83 |
  | Data Governance | 1.36 | 2.82 | 2.00 |
  | Identity | 0.77 | 1.50 | 1.12 |
  | Policy Canary | 0.33 | 0.47 | 0.50 |
  | **Six accounts** | **53.31** | **74.48** | **56.15** |

  Net equals unblended in every account: no credit reaches these lines. The alarms' line,
  `USW2-CW:AlarmMonitorUsage`, billed 0.00 for 1.61 alarm-months in Production and 0.91 in Sandbox in
  September. The classification by usage type is `cost-model.md`'s.
- **[Claude] IAM**: 147 roles and no user in the five `awsds-infra-*` accounts, 60 of them
  service-linked.
- **[Claude] Hosted zones**: Staging holds `staging.awsds.internal`, billed 0.50 a month.

### Applies

- **[Claude] `production/foundation`, Production**: `awsds-prod-alerts`' policy gained
  `CloudWatchAlarmsOfThisAccount`. Baseline plan `No changes`; plan and apply `0 added, 1 changed, 0
  destroyed`, with `-var-file` on the project folder's `alerts.auto.tfvars`; re-plan `No changes`.
- **[Claude] `production/observability`, Production, new**: the dashboard `awsds-prod-hub`, the metric
  filters `awsds-prod-proxy-requests` and `awsds-prod-proxy-refusals`, the alarms `awsds-prod-proxy-refusals`
  and `awsds-prod-quota-vpcs-per-region`. `5 added, 0 changed, 0 destroyed`; re-plan `No changes`.
- **[Claude] `sandbox/observability`, Sandbox, new**: planned `9 to add, 0 to change, 0 to destroy` (the
  topic `awsds-sandbox-alerts`, its policy and e-mail subscription, the dashboard
  `awsds-sandbox-environment`, five quota alarms). **The apply did not run**: the session's auto-mode
  classifier refused it, and it is the user's.
- **[Claude] Before the applies** every peer session on the laptop was told the three slices and what each
  changes.

### After the applies

- **[Claude] `./aws/observability.py`** over the five profiles, report stamped 2026-10-18T20:30:17Z: the
  two new alarms `resolves`; `OB-3`
  fails in Production for `awsds-prod-gitlab-status-check`, `awsds-prod-proxy-status-check` and
  `awsds-prod-vpn-health` and in Sandbox for the two warehouse alarms, all unwired while one alarm notifies
  (`EXC-19`); `OB-1` passes with Production at 11 groups; `OB-4` notes and `OB-5` passes as at the first
  runs. Exit 2, no call failed.

## 2026-10-18 — `sandbox/observability` applied by the orchestrating session

*The apply is the orchestrating session's ("Execução local no Mac"), from a detached worktree at PR #179's
commit `d22eace`, as the infrastructure user with `InfrastructureAccess` through `awsds-infra-sandbox-1`,
with `-var-file` on the project folder's `secrets/alerts.auto.tfvars`. Its result is quoted as that session
reported it to this one. The read-back below is Claude's, in the session "Stage 12: observability [P]
slices, alarms, quotas, cost", read-only, about 20:55 to 20:58 UTC.*

- **[Execução local no Mac] The apply**, 2026-10-18 20:54:20 to 20:54:34Z: *"Apply complete! Resources: 9
  added, 0 changed, 0 destroyed."*; re-plan *"No changes"*; the e-mail subscription `PendingConfirmation`.
  The user's authorization in that session's chat: *"autorizo todas as leituras e applies necessários"*.
  This session's own apply, before 20:30Z, had been refused by its auto-mode classifier and was not
  retried.
- **[Claude] Read back**: the topic `awsds-sandbox-alerts` exists, unencrypted, and
  `list-subscriptions-by-topic` reads one `email` subscription `PendingConfirmation`
  (`get-topic-attributes` still read 0 confirmed and 0 pending at about 20:55Z, and 1 pending by 20:58Z);
  the five `awsds-sandbox-quota-*` alarms carry one action each, four `OK` and
  `awsds-sandbox-quota-processing-ml-t3-medium` `INSUFFICIENT_DATA` with *"Unchecked: Initial alarm
  creation"* at 20:54:31Z; the dashboard `awsds-sandbox-environment` was last modified at 20:54:33Z. A
  re-plan at `d22eace` reads `No changes`.
- **[Claude] `./aws/observability.py`** over the five profiles, report stamped 2026-10-18T20:58:19Z, exit
  2, no call failed: `OB-3` fails in Production for the three `[D]` hosts' alarms, as before; in Sandbox
  for the five quota alarms, whose topic holds *"no confirmed subscription (1 pending)"*, and for the two
  warehouse alarms, still unwired (`EXC-19`). The quota alarms resolve once the user confirms the e-mail.

## 2026-10-18 — the warehouse alarms on the Sandbox topic, and the read that went circular

*Claude, session "Stage 12: observability [P] slices, alarms, quotas, cost", read-only, about 21:20 to
21:30 UTC, after the orchestrating session applied PR #181's `sandbox/warehouse/` (recorded in
[the 5b log](log-stage-05b-redshift-serverless.md), the same day).*

- **[Claude] Read back**: both warehouse alarms carry `awsds-sandbox-alerts` as their one action,
  configuration updated 21:19:26Z; the topic reads 0 confirmed, 1 pending and 1 deleted subscriptions.
- **[Claude] The two Sandbox slices read each other's state** once PR #181 merged: `sandbox/warehouse/`
  reads this stage's `alerts_topic_arn`, and `sandbox/observability/` read `sandbox/warehouse/`'s
  `namespace_name`, so an account holding neither (a Stage 14 unit, a rebuild) could plan neither first.
  `sandbox/observability/` now builds the name as `sandbox/warehouse/data.tf` does,
  `awsds-${var.env}-warehouse`, and reads no warehouse state. Code only: its re-plan reads `No changes`.

## 2026-10-19 — the Sandbox alerts subscription confirmed, and `OB-3` passing in Sandbox

*The user confirmed the subscription; Claude read it back, the orchestrating session of 2026-10-18's
third round, from the laptop as the infrastructure user (`awsds-infra-sandbox-1`, `InfrastructureAccess`
in `Sandbox Account 1`, and the other `awsds-infra-*` profiles), read-only, at 02:51 UTC.*

- **[user] The confirmation**: the e-mail subscription of `awsds-sandbox-alerts`, created by the slice's
  apply on 2026-10-18, confirmed from the link in AWS's message; the page read *"Subscription confirmed!"*.
- **[Claude] Read back**: `get-topic-attributes` reads 1 confirmed, 0 pending, 0 deleted, and
  `list-subscriptions-by-topic` one `email` subscription with an ARN, no longer `PendingConfirmation`.
- **[Claude] `./aws/observability.py`, 02:51:56Z, exit 2**: `OB-3` `pass` in Sandbox, *"every alarm
  notifies a topic that resolves (7 alarms)"*, the five quota alarms and the two warehouse alarms; `fail`
  in Production on the three `[D]` hosts' alarms alone, `EXC-19`'s remaining half; `OB-1` and `OB-5`
  `pass` in every account, `OB-2` and `OB-4` the notes of 2026-10-18.

## 2026-10-20 — step 6.1's Config reading of 2026-10-14 (PR #126), recorded and re-read

*Two Claude sessions. The reading of 2026-10-14 is the session that opened PR #126 (merged
2026-10-14T17:19:05Z), which wrote no log entry; its bullets are taken from that PR's body and the
`docs/PRICING.md` §2 paragraph it added. Its calls, as the body names them, were reads: Cost Explorer,
CloudWatch `AWS/Config`, CloudTrail `lookup-events` and `describe-configuration-recorders`, as the
infrastructure user with `InfrastructureAccess` and, on Policy Canary, `AWSAdministratorAccess`. The
re-read is Claude's, in the session the orchestrating session started on 2026-10-20 for Stage 12's log,
at the user's request in its chat: read-only, from the laptop, 22:58:53 to 23:00:47 UTC, through the five
`awsds-infra-*` profiles and `awsds-policy-canary`, the same identities, Cost Explorer in `us-east-1` and
the rest in `us-west-2`.*

### The reading of 2026-10-14

- **[Claude, PR #126] Cost Explorer**, AWS Config by usage type in the six accounts with a CLI profile:
  `USW2-ConfigurationItemRecorded` is the only usage type, and no rule evaluation is billed.

  | Account | August | September | October 1-13 |
  |---|---|---|---|
  | Sandbox | 6.32 | 7.27 | 3.02 |
  | Production | 1.10 | 3.13 | 1.90 |
  | Staging | 1.31 | 0.33 | 0.26 |
  | Data Governance | 0.41 | 0.11 | 0.28 |
  | Identity | 0.25 | 0.02 | 0.17 |
  | Policy Canary | 0.23 | 0.02 | 0.15 |

  September is 10.88 in all. Log Archive and Audit hold no profile and are unread.
- **[Claude, PR #126] The recorders**: each is `aws-controltower-BaselineConfigRecorder`, `CONTINUOUS`,
  all supported types, no exclusion.
- **[Claude, PR #126] Sandbox's items from 2026-09-14 to 10-13**, CloudWatch `ConfigurationItemsRecorded`
  by `ResourceType`: 1,816, of which 1,487 fall inside the eight `sandbox/egress` cycles that CloudTrail's
  `CreateVpcEndpoint` and `DeleteVpcEndpoints` bound. A cycle records 120-290 items (USD 0.36-0.87)
  whatever its length; a day without a session records 0-4. `AWS::EC2::NetworkInterface` 510,
  `AWS::EC2::VPCEndpoint` 331, `AWS::EC2::SecurityGroup` 176, `AWS::EC2::Subnet` 157 and `AWS::EC2::VPC`
  123 make 71% of the window, with `AWS::Config::ResourceCompliance` 279 beside them. Production recorded
  742 in the same window (`ResourceCompliance` 172, ENI 148, endpoint 138, instance 76).

### The re-read of 2026-10-20

- **[Claude] Cost Explorer**, six `get-cost-and-usage` requests over 2026-08-01 to 2026-10-14, the AWS
  Config service grouped by usage type: every figure of the table to the cent, net equal to unblended in
  each account. Unrounded, September is 10.866 USD for 3,622 items: the 10.88 above adds the rounded
  figures, and step 6.1's 10.87 of 2026-10-18 rounds the sum.
- **[Claude] CloudWatch**, `get-metric-data` daily sums from 2026-09-14T00:00Z to 10-14T00:00Z: Sandbox's
  `ResourceType` `All` is 1,816 and Production's 742, and every type above reads its figure.
- **[Claude] CloudTrail**, `lookup-events` in Sandbox over the same window: the eight cycles run from
  2026-09-14 13:15 to 2026-10-12 00:11 UTC. Sandbox's hourly `All`, summed from the hour of a cycle's
  first `CreateVpcEndpoint` to the hour after its last `DeleteVpcEndpoints`, gives 1,487, and 120 to 290
  a cycle; the other 329 items fall outside the cycles. The window holds 228 `CreateVpcEndpoint` and 181
  `DeleteVpcEndpoints` events: 65 and 17 of them refused with `Client.RequestLimitExceeded` under
  `InfrastructureAccess`, and 8 of each by `AWSServiceRoleForRedshift`, whose creates name a `vpce-svc-`
  endpoint service, so the event count is not the endpoint count.

## 2026-10-21 — step 5.2's layer letters, read against the bill on 2026-10-20 (PR #211), recorded

*Claude's sitting, no AWS call: the session that opened PR #211 (merged 2026-10-20T21:50:35Z) read the
bill's usage types in [`cost-model.md`](../plan/cost-model.md) at [`PRICING.md`](../PRICING.md)'s rates.
It wrote no entry, under the rule of that day; this one is written on 2026-10-21 from the PR's body and
diff, with no AWS call either.*

- **[Claude] 5.2, for open question 4: the bill moves no letter.** The reading uses 5.1's usage-type half
  alone, since the split by tag waits on 4.1, and its arithmetic is the step's table. Decision due 3 is
  written, recommending (a), every letter kept; the choice is the user's.
- **[Claude] [`institutional-delta.md`](../plan/institutional-delta.md)**, in the same PR: the lab column
  of the Networking, Egress control, Egress cost, Backups and Availability rows describes what is built,
  from D38, `NETWORK.md`, the bill and `OB-4`'s reading of no backup plan. The VPN row makes the WireGuard
  host the single point of failure for private-network access and leaves egress's to the proxy (the
  Availability row).

## 2026-10-22 — step 8.5, the internal CA root's rotation, written

*Claude, in the session `stages-7-8-pending` (branch `claude/stages-7-8-pending-03936d`), no AWS call:
the plan revised from a review of Stages 7 and 8, on the user's request to correct what the review found.*

- **[Claude] 8.5**: D36 §6 schedules the root's rotation, rehearsed once with its time recorded, at this
  stage, and this file carried nothing for it. The step names the surfaces a new root rebuilds and leaves
  its procedure to be written with it.

## 2026-11-05 — the `EC2 - Other` line by usage type, in every account with a profile

*Claude, read-only, in the session `ec2-other-daily-charge` (branch
`claude/ec2-other-daily-charge-8b47ca`), as the infrastructure user: `InfrastructureAccess` through the
`awsds-infra-*` profiles and `AWSAdministratorAccess` through `awsds-policy-canary`. Written 2026-11-09
from the session's readings. No account id appears below.*

- **[Claude] Cost Explorer**, one `get-cost-and-usage` per account (six requests, 0.06 USD): service
  `EC2 - Other`, daily, 2026-10-20 to 2026-11-04, by usage type. Production carries the line, 3.58 USD
  over the window: `USW2-EBS:VolumeUsage.gp3` at 0.2013 USD a day in October and 0.2080 from 2026-11-01
  (2.5161 and 2.6000 GB-month a day, 78 GiB over a 31-day and a 30-day month), and
  `USW2-EBS:SnapshotUsage` at 0.0049 to 0.0053 a day. Sandbox read 0.0128 on 2026-10-30 alone; Staging,
  Data Governance, Identity and `Policy Canary` read nothing.
- **[Claude] The objects behind it**, `describe-volumes`, `-instances` and `-snapshots` in Production:
  four `gp3` volumes, 78 GiB: `vol-0e0fff3694f95fa63` (50 GiB, `awsds-prod-gitlab-data`),
  `vol-0023e899ae8e330b3` (12 GiB, GitLab's root), `vol-0b1309dbd9c3cf347` and `vol-098c1a6c96309bb32`
  (8 GiB each, the VPN and proxy roots), the three hosts `stopped`; 78 × 0.08 / 30 = 0.208 USD a day, the
  bill's figure. The other five accounts hold no volume. Fourteen snapshots: seven of
  `vol-0e0fff3694f95fa63` under `policy-0776691c894780872` (7 kept) and seven of
  `vol-072c3d3dc9883b104`, 2026-10-19 to 10-25, whose policy `policy-0cd541e97bea1d1c4` answers
  `ResourceNotFoundException`, so no policy retires them.

## 2026-11-09 — step 5.3 written: GitLab's data volume read from its snapshots, and the plans of a smaller one

*Claude, read-only, the same session, after the user asked for the shrink to be prepared; the plans as the
infrastructure user (`InfrastructureAccess`, `awsds-infra-prod`), Terraform 1.16.6 and provider
`hashicorp/aws` 6.68.0, from the worktree. No account id appears below.*

- **[Claude] What measures the volume's use with the host stopped**: no `df` of it is recorded, and
  Production publishes no `CWAgent` metric.
- **[Claude] EBS direct API**, `aws ebs list-snapshot-blocks`, one call per snapshot: 2,467 blocks of
  512 KiB in `snap-00ad2f1f217e591eb` (2026-11-09 03:46 UTC) and in `snap-0e3a3c197eaf4208b` (2026-11-03),
  1.20 GiB of the 50 GiB, 2.4%. The volume is XFS mounted without `discard` (`user-data.sh.tftpl`), so a
  freed block still counts. The newest object in `awsds-prod-gitlab-backup` is the archive of 2026-10-26
  22:15:11 UTC, 14,356,480 bytes.
- **[Claude] `production/tooling/` planned**, each plan with `-var-file` naming the project folder's
  `secrets/saml.auto.tfvars`, nothing applied: as deployed, `No changes. Your infrastructure matches the
  configuration.`; with `-var data_volume_size=20`, `aws_ebs_volume.data will be updated in-place`,
  `size = 50 -> 20`, `Plan: 0 to add, 1 to change, 0 to destroy.`, a decrease AWS's page rules out;
  `plan -destroy`, `Plan: 0 to add, 0 to change, 17 to destroy.`, the set of Stage 7 step 8.2's
  rehearsal.
- **[Claude] Price List Query API**: EBS direct APIs' `List` at 0.0006 USD per 1,000 requests in
  `us-west-2` and 0.0011 in `sa-east-1` (`docs/PRICING.md` §8).
- **[Claude] Step 5.3 written**, with `runbooks/gitlab.md` §B's paragraph on a smaller volume; the sitting
  waits on the user (`waiting-on-the-user.md`).

## 2026-11-10 — step 5.3's sitting: GitLab's data volume destroyed, re-applied at 20 GiB and restored

*Claude and the user, the same session, the applies on the user's authorization in its chat for this
sitting: Claude's plans, applies and reads as the infrastructure user (`InfrastructureAccess`,
`awsds-infra-prod`), Terraform 1.16.6 and provider `hashicorp/aws` 6.68.0, from the worktree; the user's
acts in a Session Manager shell on the host. Times UTC. No account id appears below.*

- **[Claude] The other sessions told before any write**: the Stage 19 session, which held its
  `make hub-down` until the sitting's end, and the session that wrote `docs/AWS_SUPPLEMENT.md`.
- **[user] `make gitlab-up RUNNERS=0`**, the hub already up for the Stage 19 session.
- **[user] The reading before**: `/dev/nvme1n1     50G  1.1G   49G   3% /var/opt/gitlab`, and through
  `gitlab-rails runner` `{:projects=>6, :groups=>5, :users=>6, :runners=>3,
  :main=>"8d50f6851af08f394e18ac17099a4e5db68b3fc4", :tags=>14, :usage_ping=>false, :version_check=>false,
  :auto_devops=>false}`.
- **[user] The backup**, `gitlab-backup create STRATEGY=copy`: `2026-11-10 01:51:48 UTC -- Dumping
  PostgreSQL database gitlabhq_production ...` to `2026-11-10 01:51:58 UTC -- Backup
  1794275508_2026_11_10_19.4.2 is done.`, then `Deleting old backups ... done. (2 removed)`.
- **[Claude] The gate**: the archive `1794275508_2026_11_10_19.4.2_gitlab_backup.tar` in
  `awsds-prod-gitlab-backup`, 14,346,240 bytes, written 01:51:59; `./aws/supplychain.py`'s `SC-13` reading
  it `made by 19.4.2`, equal to `gitlab_ce_version`.
- **[Claude] `data_volume_size`'s default to 20** and the slice's three texts that named 50 GiB, committed
  and pushed before the plans (PR #285).
- **[Claude] The destroy**: `plan -destroy`, `Plan: 0 to add, 0 to change, 17 to destroy.`; its apply from
  01:55:28 to 01:56:56, `Apply complete! Resources: 0 added, 0 changed, 17 destroyed.`, the old host
  `i-0b4cb5f62e65abf70` terminated at 01:55:39.
- **[Claude] The re-apply**: `Plan: 17 to add, 0 to change, 0 to destroy.` with `aws_ebs_volume.data` at
  `size = 20`; its apply from 01:57:30 to 01:58:28, `Apply complete! Resources: 17 added, 0 changed, 0
  destroyed.`: the host `i-010c8217a1b3062dc` at `10.30.6.245`, the volume `vol-0f6fa0f0ae07f7064`, the DLM
  policy `policy-029a3e7e9dd6426be`.
- **[Claude] The first boot**, the host launched at 01:57:50: on the serial console, `gitlab Reconfigured!`
  at 513.86 s of uptime and the readiness probe `200` at 539.97 s; Session Manager `Online` at 02:07:17,
  `gitlab.awsds.internal` resolving to `10.30.6.245` on the laptop, the sign-in page `200` in 2.94 s.
- **[user] The boot log**, `/var/log/awsds-gitlab-boot.log`, the console's 64 KB window having scrolled
  past its markers: `mounted: /dev/nvme1n1 xfs    19.9G`, `gitlab-ce-19.4.2-ce.0.amazon2023.aarch64`,
  `restored from Secrets Manager`, `=== awsds gitlab first boot done: 2026-11-10T02:06:56+00:00 ===`.
- **[user] The restore**, `runbooks/gitlab.md` §B steps 1-3: the archive fetched from the bucket;
  `ok: down: puma: 0s, normally up` and `ok: down: sidekiq: 0s, normally up`; `2026-11-10 02:14:35 UTC --
  Unpacking backup ... done`, the database from 02:14:46 to `2026-11-10 02:15:33 UTC -- Restoring database
  ... done`, with six `ERROR:  must be owner of extension` lines (`pg_trgm`, `btree_gist` and `amcheck`,
  each twice) and `Source backup for the database ci doesn't exist. Skipping the task`; the repositories
  `done` at 02:15:35; `2026-11-10 02:15:51 UTC -- Restore task is done.`
- **[user] `gitlab-ctl reconfigure`**: `Infra Phase complete, 1/779 resources updated in 16 seconds`,
  `Cinc Client Run complete in 15.650629343 seconds` at 02:16:38, `gitlab Reconfigured!`, and three
  deprecations: `nginx['ssl_certificate'] has been deprecated. Please use
  gitlab_rails['nginx']['ssl_certificate'] instead.`, `nginx['ssl_certificate_key'] has been deprecated.
  Please use gitlab_rails['nginx']['ssl_certificate_key'] instead.` and `pages_nginx has been deprecated.
  Please use gitlab_pages['nginx'] instead.`
- **[user] `gitlab-ctl restart`** (`ok: run: puma: (pid 8328) 0s`, `ok: run: sidekiq: (pid 8343) 1s`), then
  `gitlab:check SANITIZE=true` straight after: `Internal API available: FAILED - Internal API unreachable`
  and `Sidekiq: ... Running? ... no`; the rest `OK` or `yes`, `All migrations up? ... yes`, the six
  projects with their namespaces, `Active users: ... 5` and `All projects are in hashed storage? ... yes`
  among them.
- **[user] `gitlab:doctor:secrets`**, 02:19:16 to 02:19:29: every model `failures: 0`, `Total: 0 row(s)
  affected`.
- **[user] The reading after**: `/dev/nvme1n1     20G  925M   20G   5% /var/opt/gitlab`, and the runner line
  identical to the one before.
- **[Claude] The sign-in page from the laptop**: `200` at 02:25:51 (2.89 s) and 02:36:37 (1.06 s).
- **[user] The two checks again**, puma and Sidekiq up 1,817 s: `Internal API available: OK`,
  `Redis available via internal API: OK`, `gitlab-shell self-check successful`,
  `Sidekiq: ... Running? ... yes`, `Number of Sidekiq processes (cluster/worker) ... 1/1`.
- **[Claude] The times** from the destroy's start at 01:55:28: the first boot done at 11 min 28 s, the
  restore's task at 20 min 23 s, `doctor:secrets` at 24 min 01 s. Stage 7 8.2's 24 min 16 s ran to the
  restored sign-in page, which this sitting did not time.
- **[Claude] The snapshots and the backup's expiry**: seven snapshots of `vol-072c3d3dc9883b104`
  (2026-10-19 to 10-25) and seven of `vol-0e0fff3694f95fa63` (2026-11-03 to 11-09), none yet of
  `vol-0f6fa0f0ae07f7064`; the bucket's rule `expire-current-versions` at 30 days, so the new archive
  leaves on 2026-12-11, the bucket holding six archives, 2026-10-13 to 2026-11-10.
- **[user] `make gitlab-down`**: the host `stopped` at 02:49:05. **[Claude]** At 02:53:49 the last two of
  SharedServices' interface endpoints read `deleting` and no runner instance exists. The hub stays up for
  the Stage 19 session.
- **[Claude] The texts that state the volume or price it**, in PR #285: item 11's list, and
  `docs/PRICING.md` §2 and §4, `runbooks/promotion.md`'s GitLab address and `runbooks/gitlab.md` §P, which
  item 11 missed; `docs/AWS_SUPPLEMENT.md`'s `SUP-314` takes the 2026-11-09 plan reading.

## 2026-11-10 — the reconfigure's NGINX deprecations: the template on GitLab 19.2's keys, planned

*Claude, the same session, at the user's request, read-only: GitLab's documentation and the omnibus
source read through web-fetch subagents, and `production/tooling/` planned at 03:08 UTC as the
infrastructure user (`InfrastructureAccess`, `awsds-infra-prod`), Terraform 1.16.6 and provider
`hashicorp/aws` 6.68.0, from the worktree. Nothing applied. No account id appears below.*

- **[Claude] GitLab's documentation**: `docs.gitlab.com/omnibus/settings/nginx/` and `.../ssl/`, both
  stating 19.2, put the GitLab vhost's settings under `gitlab_rails['nginx']` since 19.2, carry legacy
  `nginx[...]` vhost keys forward with a warning, an explicit new key winning, and give each service's
  vhost its own key (`gitlab_pages['nginx']`, `registry['nginx']`, `gitlab_kas['nginx']`); neither states
  a removal version. `docs.gitlab.com/administration/pages/` still documents `pages_nginx[...]`, and
  `docs.gitlab.com/update/deprecations/` has no entry for either.
- **[Claude] The omnibus source** at `master` (19.5.3): `nginx/libraries/nginx.rb`'s
  `translate_service_nginx_settings` prints the `pages_nginx` line and copies every key, `enable`
  included, to `gitlab_pages['nginx']` where the new key is unset; `gitlab/libraries/gitlab_rails.rb`'s
  `translate_client_settings` prints the `nginx['<key>']` line and copies to `gitlab_rails['nginx']`.
  `package/libraries/deprecations.rb`, the list that carries removal versions, holds none of the three.
- **[Claude] The template**: `gitlab_rails['nginx']['ssl_certificate']` and `['ssl_certificate_key']`,
  `gitlab_pages['nginx']['enable']`, `['ssl_certificate']` and `['ssl_certificate_key']`, the paths
  unchanged.
- **[Claude] `production/tooling/` planned** with `-var-file` naming the project folder's
  `secrets/saml.auto.tfvars`: `aws_s3_object.gitlab_rb will be updated in-place`, the five lines replaced
  and nothing else in the file, `Plan: 0 to add, 1 to change, 0 to destroy.` The data volume reads no
  change at 20 GiB. The apply and `awsds-gitlab-refresh` wait for the next GitLab session
  (`waiting-on-the-user.md`).

## 2026-11-10 — the NGINX keys applied and refreshed, the orphan snapshots deleted

*Claude and the user, the same session after PR #285's merge (`2d63dacc`, 03:29:08 UTC). Claude's AWS
calls ran as the infrastructure user in Production (`InfrastructureAccess`, `awsds-infra-prod`),
Terraform 1.16.6 and provider `hashicorp/aws` 6.68.0, from a worktree of `main`'s tree; the apply and
the deletion on the user's go-ahead in the session. The host's commands were the user's, in a Session
Manager shell. No account id appears below.*

- **[Claude] `production/tooling/` planned** at 03:42 UTC with `-var-file` naming the project folder's
  `secrets/saml.auto.tfvars`: `aws_s3_object.gitlab_rb will be updated in-place`, `Plan: 0 to add, 1 to
  change, 0 to destroy.` **Applied** from the saved plan, 03:42:59 to 03:43:10: `Modifications complete
  after 2s [id=awsds-prod-gitlab-objects/config/gitlab.rb]`, `Apply complete! Resources: 0 added, 1
  changed, 0 destroyed.`
- **[user] `make gitlab-up`**: the host started at 03:47:13 (its `LaunchTime`).
- **[user] The refresh and the reading**, from the shell:

  ```text
  sh-5.2$ sudo awsds-gitlab-refresh > /tmp/refresh.log 2>&1; echo "exit: $?"
  grep -n "deprecated" /tmp/refresh.log
  tail -3 /tmp/refresh.log
  sudo grep -rH 'ssl_certificate' /var/opt/gitlab/nginx/conf/
  exit: 0
  540:  * ruby_block[check_postgresql_version_is_deprecated] action run (skipped due to not_if)
  [2026-11-10T03:55:32+00:00] INFO: Report handlers complete
  Infra Phase complete, 5/782 resources updated in 19 seconds
  gitlab Reconfigured!
  /var/opt/gitlab/nginx/conf/service_conf/gitlab-rails.conf:  ssl_certificate /etc/gitlab/ssl/gitlab.awsds.internal.crt;
  /var/opt/gitlab/nginx/conf/service_conf/gitlab-rails.conf:  ssl_certificate_key /etc/gitlab/ssl/gitlab.awsds.internal.key;
  /var/opt/gitlab/nginx/conf/service_conf/gitlab-pages.conf:  ssl_certificate /etc/gitlab/ssl/awsds-pages.internal.crt;
  /var/opt/gitlab/nginx/conf/service_conf/gitlab-pages.conf:  ssl_certificate_key /etc/gitlab/ssl/awsds-pages.internal.key;
  ```

  **[Claude]** The one line matching `deprecated` names a skipped resource: no `has been deprecated` line
  printed. Each vhost's file under `service_conf/` names its own certificate.
- **[Claude] From the laptop, the tunnel up**: at 03:56:16, 44 s after the reconfigure's end, the sign-in
  page and `app-etl`'s Pages site both answered `502`. At 03:58:34 `openssl s_client` read
  `subject= /O=AWS-DataScience/CN=gitlab.awsds.internal` (SAN `DNS:gitlab.awsds.internal`) and, from
  `app-etl-ffa1fa.awsds-pages.internal`, `subject= /O=AWS-DataScience/CN=*.awsds-pages.internal` (SAN
  `DNS:*.awsds-pages.internal, DNS:awsds-pages.internal`), both `issuer= /O=AWS-DataScience/CN=awsds
  internal root CA` and `notAfter=Oct 22 06:35:12 2027 GMT`; the sign-in page answered `200` (2.72 s) and
  the site still `502`. From 03:59:00 the site answered `302` to `https://projects.awsds-pages.internal/auth`,
  and at 03:59:28, verified against the laptop's trust store, `gitlab sign-in: http=200 ssl_verify=0` and
  `pages: http=302 ssl_verify=0`.
- **[Claude] The new volume's first snapshot**: `snap-0fdbe96fbb0cd8be7`, 20 GiB, of
  `vol-0f6fa0f0ae07f7064` under `policy-029a3e7e9dd6426be`, started 03:59:02 and read `completed` at
  04:00:43.
- **[Claude] The fourteen snapshots no policy retires, deleted** (5.3 item 12, the user's decision). Re-read
  at 04:01:36: seven of `vol-072c3d3dc9883b104` under `policy-0cd541e97bea1d1c4` (2026-10-19 to 10-25)
  and seven of `vol-0e0fff3694f95fa63` under `policy-0776691c894780872` (2026-11-03 to 11-09), 50 GiB
  each, neither volume nor policy left; the account owned no AMI and held no Recycle Bin rule for EBS
  snapshots, so the deletion is final. `ec2 delete-snapshot` from 04:02:07 to 04:02:25, fourteen `rc=0`;
  the account then owned one snapshot, `snap-0fdbe96fbb0cd8be7`.
- **[user] `make gitlab-down`**: the host `stopped`, CloudTrail's `StopInstances` at 04:01:26 by the
  infrastructure user. **[Claude]** At 04:06:10 no interface endpoint was left in the SharedServices VPC,
  and at 04:06:37 none in Production; the hub's two hosts kept running for the Stage 19 session, told
  at 04:06.

## 2026-11-17 — decision due 1 taken on a card, with no AWS call

*Claude's sitting in a cloud session of the user's Claude project, no AWS call: the review of the plan's
open decisions the user asked for at 22:01 UTC, one card per decision under the user's default of
21:50 UTC (the path AWS suggests), recorded by pull request #317. Times are UTC.*

- **[user] Decision due 1**, at 22:52, on the card *"Que ação dar ao alarme de status do proxy, que
  dispara a cada hub-down?"*: *"Dados ausentes como OK"*, (b). `treat_missing_data` becomes
  `notBreaching` in 2.2's `[D]` apply of `production/proxy/`, in the hub sitting, with the alarm's action.
- **[Claude] 6e decision 6**, taken at 23:45 (that stage's log), reaches 2.1 and decision due 2: the
  budget's notification and Cost Anomaly Detection are the user's acts, and the ceiling stays decision
  due 2's.

## 2026-11-21 — 9.1 read with the environment up, and 2.2's `[D]` half written and planned against the live hub

*Claude, session "Stage 12: hub alarms and 9.1", started by the orchestrating session at the user's
request, in a worktree of `origin/main` at `b3b900b4`, from about 20:11 UTC. Every AWS call ran as the
infrastructure user with `InfrastructureAccess`, through the five `awsds-infra-*` profiles, in
`us-west-2`; none wrote, none reached Bedrock, and no plan file was kept. The environment was up for
`runbooks/promotion.md` §N.9's day 2, held by another session: both hub hosts running, Sandbox's
`egress/` with `GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent` and its `probes/`; GitLab stopped,
Staging's and Production's `egress/` and both warehouses down.*

### Readings

- **[Claude] `make status`**, about 20:15: `production/vpn` and `production/proxy` up, `sandbox/egress` up
  with 33 resources, `sandbox/probes` with 4, `production/tooling` stopped, every other `[E]` slice down;
  estimated burn 0.3590 USD/h.
- **[Claude] `./aws/observability.py`** over the five profiles, report stamped 2026-11-21T20:21:16Z: exit 2,
  no call failed. `OB-5` passes in every account; every quota reads its applied value, and each code's
  name reads back as its quota (`L-0263D0A3` *EC2-VPC Elastic IPs*, `L-29B6F2EB` *Interface VPC endpoints
  per VPC*, `L-1B52E74A` *Gateway VPC endpoints per Region*):

  | Account | Elastic IPs | Interface endpoints per VPC | Gateway endpoints | Hosted zones |
  |---|---|---|---|---|
  | Production | 1 of 5 | 0 of 50 in each of its three VPCs | 6 of 20 | 3 of 500 |
  | Sandbox | 0 of 5 | 24 of 50 (48 %) | 2 of 20 | 1 of 500 |
  | Staging | 0 of 5 | 0 of 50 | 2 of 20 | 1 of 500 |
  | Data Governance | 0 of 5 | 0 of 50 | 2 of 20 | 0 of 500 |
  | Identity | 0 of 5 | no VPC | 0 of 20 | 0 of 500 |

  SageMaker: one Code Editor app on `ml.t3.large` (`L-656A17FA`) and one JupyterLab on `ml.t3.medium`
  (`L-71FAF417`) in Sandbox, 1 of 10 each; no job or endpoint in any account. `OB-3` fails in Production
  for exactly `awsds-prod-gitlab-status-check`, `awsds-prod-proxy-status-check` and `awsds-prod-vpn-health`
  (`EXC-19`), all three `OK`, the proxy's with the hub running; Production's other four alarms, the
  refusals, the VPCs-per-Region quota and the two warehouse alarms, resolve to `awsds-prod-alerts` (one
  confirmed subscription), and Sandbox's seven resolve. `OB-1` passes, Production at 16 groups (30 to 365
  days); `OB-2` and `OB-4` note as before.
- **[Claude] The endpoint usage metric**, `AWS/Usage` `ResourceCount` `InterfaceVPCEndpointsPerVPC` on
  Sandbox's VPC, hourly maximum from 2026-11-07 to 2026-11-21T21:00Z: 15 datapoints, 19 in every session
  hour from 2026-11-10 to 2026-11-21T07:00Z and 24 at 19:00 and 20:00 on 2026-11-21, `SERVICE_QUOTA()` 50
  throughout. No datapoint is published for an hour with no endpoint.
- **[Claude] The 24 endpoints**, by `terraform output interface_endpoint_ids` on `sandbox/egress`: the 18
  of the base set, `airflow-serverless` (`mwaa`), `sagemaker.mlflow` (`mlflow`), `bedrock` and
  `bedrock-runtime` (`bedrock-base`), `bedrock-agent` and `bedrock-agent-runtime` (`bedrock-agent`).
  Counted from `vpc-egress-v0.19.0`'s `endpoints.tf`, every optional group adds `emr`'s seven and
  `redshift`'s one: 32, 64 % of the quota, under `awsds-sandbox-quota-interface-endpoints-per-vpc`'s 80 %.
- **[Claude] The hub hosts**, `describe-instances`: `awsds-prod-vpn` `i-011ffd7b6dde40a9a`, private
  `10.31.160.22`, Elastic IP `52.89.212.1`, on `ami-0bea529386a62a2ad` (`al2023-ami-2023.12.20260831.0`);
  `awsds-prod-proxy` still `i-0d42d0393c39eefdb`, the instance 6g decision 1 applied on 2026-09-17, private
  `10.31.160.140`, public `44.255.111.239` this run, on `ami-0e8ee1bc880594d50`
  (`al2023-ami-2023.12.20260917.1`); both started at 19:46. The parameter
  `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` resolves to
  `ami-09f6e62a9fe578f92` (`al2023-ami-2023.12.20261120.0`), modified 2026-11-20T16:28:29Z.

### The code

- **[Claude] `terraform-modules/wireguard`**: an `alarm_actions` input, empty by default, on the health
  alarm, whose description no longer says no topic exists. Commit `ed563388` alone, then
  `wireguard-v0.7.0`, the next version after `wireguard-v0.6.0` on `git ls-remote --tags origin` at
  20:25, pushed with the branch and read back from origin on the same hash. `user-data.sh.tftpl` is
  untouched by it; against `wireguard-v0.6.0` the template differs in comment lines alone.
- **[Claude] `production/vpn/`** pins `wireguard-v0.7.0` and passes `production/foundation/`'s
  `alerts_topic_arn`.
- **[Claude] `production/proxy/`**: the status-check alarm takes `notBreaching` (decision due 1 (b)), the
  alerts topic and a description naming `./aws/proxy.py`.
- **[Claude] `production/tooling/`**: GitLab's alarm takes the alerts topic and a description naming
  `runbooks/gitlab.md` §U, §B and §V.
- **[Claude] `production/observability/`**: the hub dashboard's text says the three hosts' alarms read
  `OK` while stopped and notify the topic.

### The plans against the live hub

*Each with `-input=false` as `awsds-infra-prod`, its output read in full.*

- **[Claude] `production/proxy/`**, 20:21:09: `1 to add, 2 to change, 1 to destroy`. `aws_instance.this`
  is replaced on `ami`, masked (`SUP-312`), and on `user_data`, whose one difference is the first-render
  comment 6g decision 1 corrected after its apply (three lines out, two in). The alarm changes in place:
  `alarm_actions` gains `awsds-prod-alerts`, `treat_missing_data` `breaching` → `notBreaching`, the
  description, and `InstanceId` known after apply. `proxy.awsds.internal` changes in place from
  `10.31.160.140`; the reconfigure association does not change.
- **[Claude] `production/vpn/`**, with the module's local path (Recipe B step 1) at 20:24:30 and from
  `wireguard-v0.7.0` at 20:27:27, the two outputs identical: `2 to add, 3 to change, 2 to destroy`.
  `module.wireguard.aws_instance.this` is replaced on `ami` and on `user_data`, 65 changed lines, every one
  a comment; `aws_eip_association.this` is replaced with it, `52.89.212.1` moving to the new instance. In
  place: the alarm (`alarm_actions`, the description, `InstanceId`), `aws_route.tunnel_return` onto the new
  interface, and `vpn.awsds.internal` from `10.31.160.22`.
- **[Claude] `production/tooling/`**, 20:28:07, with `-var-file` on the project folder's
  `saml.auto.tfvars`, GitLab stopped: `0 to add, 1 to change, 0 to destroy`, the alarm alone
  (`alarm_actions`, the description). The instance plans nothing, its `ami` and `user_data` held by
  `ignore_changes`.
- **[Claude] `production/observability/`**, 20:28:36: `0 to add, 1 to change, 0 to destroy`, the dashboard's
  markdown alone.
- **[Claude] What the applies do to a session**: the proxy's replaces the estate's only internet exit, and
  the new host takes a new private and public address that the record follows; the tunnel's replaces the
  endpoint every client pins, whose Elastic IP and host key carry over, so no `.conf` changes. Neither runs
  while a spoke session needs the proxy or the tunnel; the hub sitting takes the tunnel down on the
  operator's device first (`runbooks/vpn.md` §K6) and plans again.

## 2026-11-21 — the hub sitting's pre-flight against the live hub, and `CreationTime` read against `CreateApp`

*Claude, a session the orchestrating session started at the user's request of 21:00 UTC to advance what
the running environment allows, in the worktree `hub-applies-proxy-vpn` on `claude/hub-applies-proxy-vpn`,
cut from `origin/main` at `4053faee`, from about 21:10 UTC. Every AWS call ran as the infrastructure user
with `InfrastructureAccess` in `us-west-2`, read-only: `awsds-infra-prod`, `awsds-infra-sandbox-1`, and
`make status`'s five profiles. No apply, no `--on-host`, no plan file kept. The environment was §N.9's day
2, held by another session: both hub hosts running since 19:46, Sandbox's `egress/` with four groups and
its `probes/`, the spaces `jup` and `code` in `d-m8m0uefej9kb`.*

### Readings

- **[Claude] `make status`**, 21:12:56 to 21:15:37: `production/vpn` and `production/proxy` up, one
  instance each, `sandbox/egress` up with 33 resources and `sandbox/probes` with 4, `production/tooling`
  stopped, every other `[E]` slice down; `studio/sandbox/jup` (JupyterLab, `ml.t3.medium`) since 20:07 and
  `studio/sandbox/code` (CodeEditor, `ml.t3.large`) *"about 1.74 USD so far since 2026-11-21 03:54 UTC"*;
  estimated burn 0.3590 USD/h.
- **[Claude] The plans**, `-input=false` as `awsds-infra-prod` on this branch, whose `terraform-live/` and
  `terraform-modules/` are `main`'s, each output read in full:
  - `production/proxy/`, 21:17:05: `1 to add, 2 to change, 1 to destroy`, resource for resource the plan of
    20:21:09. `aws_instance.this` is replaced on `ami` (masked) and `user_data`, destroy first (`-/+`); the
    alarm and `proxy.awsds.internal` change in place; the association does not change. It carries no `-n`.
  - `production/vpn/`, 21:17:21: `2 to add, 3 to change, 2 to destroy`, the plan of 20:27:27. The instance
    is replaced on `ami` and `user_data`, destroy first, with `associate_public_ip_address` `true -> false`
    inside the replacement (the module ignores its read-back, so it does not recur);
    `aws_eip_association.this` is replaced on `instance_id`; the alarm, `aws_route.tunnel_return` and
    `vpn.awsds.internal` change in place.
  - `production/observability/`, 21:17:37: `0 to add, 1 to change, 0 to destroy`, the dashboard's markdown.
- **[Claude] `./aws/proxy.py`**, without `--on-host`, stamped 21:21:57Z, exit 0: `i-0d42d0393c39eefdb`
  running, public `44.255.111.239`; `sandbox-foundation` holds 42 entries in the parameter; `PX-3` `note`,
  unanswered without `--on-host`. **`./aws/vpn.py`**, stamped 21:22:38Z, exit 0: `VP-1` to `VP-7` and
  `VP-9` pass, `VP-2` reading `52.89.212.1 -> i-011ffd7b6dde40a9a`, `VP-6` `awsds-prod-vpn-health` `OK`.
- **[Claude] Who used the hub**, `filter-log-events` over the three hours to about 21:25:
  - `/awsds/prod/vpn`: 166 sampler lines, `handshake=never` for `mbp` and `raspi` from 19:47:29 to
    21:22:49; `scutil --nc list` reads the laptop's four WireGuard profiles `Disconnected`.
  - `/awsds/prod/proxy`: 3,065 lines from three Sandbox sources. `10.20.15.119` at 19:50:52 (`10.32.0.10`
    and `example.com` `403 TCP_DENIED`, `pypi.org` `200`); `10.20.20.46` at 20:19:42 and 20:20:09 (the
    portal's `dzd-` domain, Redshift); `10.20.38.182`, `jup`: `pypi.org`, the portal, Redshift,
    `github.com` (6,550,620 bytes at 20:19:13), `raw.githubusercontent.com` (14,336 bytes at 20:19:16),
    `TM-01`'s probe at 20:29:25, and a `client-telemetry` and `cognito-identity` pair in `us-east-1` about
    every 2.5 s from 20:17:53 to the last line, 21:23:16.
- **[Claude] The idle shutdown**, CloudTrail `DeleteApp` by `AWSServiceRoleForAmazonSageMakerNotebooks`:
  `code` at 21:19:50, `jup` at 21:23:14. The domain's `IdleTimeoutInMinutes` is 60; both spaces read
  `InService` at 21:29:04.

### What each replacement does to a client

- **[Claude] The tunnel**: `scutil --nc show` reads `RemoteAddress : 52.89.212.1:51820` for `mbp` and
  `mbp-split-tunnel`, the Elastic IP the replaced association moves. The new host fetches its key from
  `awsds-prod-vpn-host-key`, the ARN `production/networking/` exports, and writes one `[Peer]` per entry
  of `peers.auto.tfvars`; neither appears in the plan.
- **[Claude] The proxy**: `proxy-on` in `~/.zshrc` exports `http://proxy.awsds.internal:3128`, Chrome's
  flag in `client-vpn-proxy-configuration.md` §4.1 names the same, and the house image's `https_proxy` is
  `ARG PROXY_URL=http://proxy.awsds.internal:3128` (`dev-env/Dockerfile` line 404), one value in every
  commit since `b7d37ff9` (2026-10-14), overridden by no build. Both spaces run `awsds-sandbox-dev-env`
  version 11. The proxy's apply re-points `proxy.awsds.internal` from `10.31.160.140`, the tunnel's
  `vpn.awsds.internal` from `10.31.160.22`, both in place, TTL 60.
- **[Claude] The new proxy's time to serve** is unmeasured. Its first boot installs the packages, renders
  the parameter while Squid is stopped (`(4) first render - squid is not running yet`), then starts Squid.
  An access stream is created at its first line, not at boot: `i-0d42d0393c39eefdb/access` at
  2026-09-18T17:13:54Z, its first event at 17:13:49Z, the day after that host was built.
- **[Claude] Squid on the new host**, from AWS's records read 2026-11-21: the AL2023.12 package list as of
  2023.12.20261021 has `squid` `6.13-1.amzn2023.0.6`, full support to 2029-06-30; release
  2023.12.20261112's core updated packages list `squid-6.13-1.amzn2023.0.7`; releases 2023.12.20261026 to
  20261109 and 20261117 to 20261120 list no squid. `al2023-ami-2023.12.20261120.0` installs from its own
  release's repository, so its Squid is `6.13-1.amzn2023.0.7` (inferred; `rpm -q squid` on the host is the
  reading). Squid 6.9's `acl` page gives `acl aclname dstdomain [-n] .foo.com ...`.

### `CreationTime` against `CreateApp` (`SUP-229`)

- **[Claude] CloudTrail**, `lookup-events` in Sandbox for `CreateApp`, `DeleteApp`, `CreateSpace` and
  `DeleteSpace` on 2026-11-21:
  - `code` in `d-m8m0uefej9kb`: `CreateSpace` 03:54:05, `CreateApp` 03:54:10, the idle `DeleteApp`
    05:04:31, `DeleteSpace` 18:34:05 by the infrastructure user, `CreateSpace` 20:08:41, `CreateApp`
    20:08:46. `describe-app` and `list-apps` (21:27:03) read `CreationTime` 03:54:10.197.
  - Restarts inside one space: `vscode` in `d-m8m0uefej9kb`, `CreateApp` at 03:29:56 and 07:09:41, reads
    03:29:56; `jup-ai`, 03:29:01 and 06:53:49, reads 03:29:01; `vscode` in `d-jaid1tvg20jv`, 03:30:54 and
    05:27:00, reads 03:30:54. `jup`, whose space was new at 20:07:15, reads 20:07:19.488, its one
    `CreateApp`.
  - The spaces' `LastModifiedTime`, `jup` 20:07:19.215 and `code` 20:08:45.303, did not move with the idle
    shutdown's `DeleteApp`.
- **[Claude] The API reference**, read 2026-11-21: DescribeApp's `CreationTime` says an application
  restarted within 24 hours of its last shutdown is an update and keeps its metadata; ListApps's
  `AppDetails` says only *"The creation time."*; neither names a space deleted and made again.
- `code`'s second run, 20:08:46 to 21:19:50, cost about 0.12 USD at 0.100 USD/h.

### The code

- **[Claude] `scripts/slices.py status`** bills an app from the later of its `CreationTime` and its
  space's, read with one `list-spaces` per account that has a billing app, and prints *"at most"*: a
  restart inside one space still dates from the first `CreateApp`. Exercised on the live `list-spaces`
  (`code` 20:08:41, `jup` 20:07:15) with `code`'s app at 21:15:37: *"0.1000 USD/h, at most 0.11 USD so
  far"*, *"since 2026-11-21 20:08 UTC"*; with the spaces unread, *"at most 1.74"* since 03:54; an app of a
  user profile and an app newer than its space keep the app's time; a dry run reads no space.
  `./scripts/slices.py status --env sandbox`, exit 0.
- **[Claude] `docs/AWS_SUPPLEMENT.md`**: `SUP-229` gains this reading, and its title says what holds now.
- **[Claude] Stage 12 step 2.2**: the hub sitting's block, window (a) recommended.
- **[The orchestrating session, relayed]** `production/vpn/` planned from `main` at `4053faee` at 21:30 UTC,
  `2 to add, 3 to change, 2 to destroy`, and saved for the user's authorization; this session ran no
  command on that slice from then on.

## 2026-11-22 — the hub sitting's applies: the tunnel host rebuilt on `t3.medium`, the proxy on `t3.small`

*Claude, in the same session and branch, at the request of the session coordinating the hub sitting,
from about 00:30 UTC, after pulling that session's `f44ef879` and merging `origin/main` at `65254241`. The
applies, the consoles and `./aws/observability.py` are the coordinating session's, relayed with their
times; `--on-host` and the SSM measurement ran on the user's word, and the re-probe is the user's. This
session's own AWS calls ran as the infrastructure user with `InfrastructureAccess` in Production
(`awsds-infra-prod`, `us-west-2`) from 00:39:49 to 00:40:14, read-only. No write. Times are UTC.*

### The tunnel host

- **[The coordinating session, relayed]** `production/vpn/` from `main` at `4053faee`, the saved plan of
  21:30, applied 2026-11-21 23:01:36 to 23:02:54: `2 added, 3 changed, 2 destroyed`, re-plan `No
  changes`. `main` moved to `8919ee39` (#351) at 23:00:52, after the plan was saved; `git diff` shows #351
  touches no input of the slice. The new host `i-0d6f67c37254eaa87`: `t3.nano`, `ami-09f6e62a9fe578f92`
  (`al2023-ami-2023.12.20261120.0-kernel-6.18-x86_64`), `10.31.160.47`. `./aws/vpn.py` passed every
  check, each of them describe-level.
- **[The coordinating session, relayed] Its console**: the user data's BEGIN at 23:02:31, then step (1),
  `dnf -y install wireguard-tools iptables-nft amazon-cloudwatch-agent`; the repository's metadata, 91 MB
  at 74 MB/s; at 25 s `Out of memory: Killed process 1962 (dnf)`, `anon-rss` 165,736 kB and about 348 MB
  swapped, the only dnf running, on 415 MiB of memory and 415 MiB of zram swap; then `Cloud-init 22.2.2
  received SIGTERM, exiting` as systemd stopped `cloud-final.service`; at 48 s update-motd's dnf
  (`70-available-updates`) killed too. The host had no `wireguard-tools`, no `wg0` and no CloudWatch
  agent, and `/awsds/prod/vpn` received no event after 23:02.
- **[The coordinating session, relayed]** #353 selected `t3.medium` in the tracked
  `instance_type.auto.tfvars`, merged as `2b180819`, and the host was rebuilt from `main` at that commit
  with `-replace=module.wireguard.aws_instance.this`, 23:22:32 to 23:23:46: `2 added, 3 changed,
  2 destroyed`, re-plan `No changes`. The new host `i-03ae94285145bff76`: `t3.medium`, the same image,
  `10.31.160.131`, ENI `eni-0131f5e6d80575e56`. Its console: BEGIN at 23:23:25, step (1) done at 23:24:02,
  37 s; the uplink `ens5`, the key in hand, `wg0.conf` for 2 peers, the sampler, the agent accepted, and
  `END - the tunnel endpoint is up` at 23:24:06. `52.89.212.1` associated; `vpn.awsds.internal` at
  `10.31.160.131`, TTL 60; the route `10.90.0.0/24` to the new ENI `active`; `awsds-prod-vpn-health` `OK`
  on the new instance, its action `awsds-prod-alerts`. SSM `Online` at 23:23:33.
- **[The coordinating session, on the user's word, relayed]** `./aws/vpn.py --on-host`: every check
  passes, `wg0` listening on 51820 with 2 peers, `10.90.0.2/32` and `10.90.0.3/32`. The stream
  `i-03ae94285145bff76/handshakes` from 23:24:25: `peer=mbp handshake=never` and `peer=raspi
  handshake=never`, about every 70 s. No client's handshake with the new host is read yet; it is the
  user's.
- **[Claude]** The tunnel was down from 23:01:38 to 23:24:06, about 22 minutes, and no device held it.

### A cold dnf's memory (`SUP-405`, `SUP-406`)

- **[The coordinating session, on the user's word, relayed]** SSM `AWS-RunShellScript` on the t3.medium at
  23:26, command `fbb03c56-7f5c-4d57-bc61-3fe28daa84e9`, the cache in throwaway directories under
  `/var/tmp`, deleted after; nothing installed. `MemTotal` 3835 MiB, no swap, 257 MiB used at rest (the
  CloudWatch agent 143 MiB RSS), 3351 MiB available. A cold `dnf install --downloadonly squid jq
  amazon-cloudwatch-agent`: exit 0, `VmHWM` 617 MiB, 26 s, a 204 MiB cache. A cold `dnf check-update`:
  exit 0, 623 MiB, 25 s.
- **[The coordinating session, relayed]** The proxy's console on the `t3.small`: `zram_generator::config:
  zram0: system has too much memory (1909MB), limit is 800MB, ignoring.`
- **[Claude] AWS's pages**, read 2026-11-22 (`docs/REFERENCES.md`): the AL2023 system-requirements page
  turns zram on by default since AL2023.3 for instance types under 800 MB, naming the nano sizes, and says
  that a `dnf upgrade` between some releases can need more than 512 MB; the page on package updates names
  no update-motd. A `t3.micro` read 913 MiB total on 2026-09-06 (Stage 6c's log), above the generator's
  limit, so a micro has no swap either.

### The proxy

- **[The coordinating session, relayed]** #354 made `t3.small` the slice's default, merged as `65254241`.
  `production/proxy/` from `main` at that commit, a saved plan, applied 23:51:42 to 23:53:26: `1 added,
  2 changed, 1 destroyed`, the instance replaced on `ami` and `user_data` with `instance_type` `t3.micro ->
  t3.small`; re-plan `No changes`. The §N.9 day 2 session confirmed first that no S3 write was in flight.
  The old host was destroyed in 1 min 3 s; the new `i-071bcc561f75b51d7`: `t3.small`, the same image,
  `10.31.160.128`. `proxy.awsds.internal` at `10.31.160.128`, TTL 60; `awsds-prod-proxy-status-check`
  `OK`, `notBreaching`, its action `awsds-prod-alerts`.
- **[The coordinating session, relayed] Its console**: `squid-6.13-1.amzn2023.0.7` installed, steps (2) to
  (4) with no `FAILED` line, (5) `systemctl enable --now squid`, (6), and `done - the proxy is up`.
- **[The coordinating session, relayed] The first requests** in the new instance's stream: 23:54:00,
  `10.20.54.175 CONNECT config.mlflow-telemetry.io:443 403 TCP_DENIED`; 23:54:03, `cognito-identity` and
  `client-telemetry` in `us-east-1`, `200 TCP_TUNNEL`. The proxy served nothing from 23:51:43 to 23:54:00,
  about 2 min 17 s.
- **[The coordinating session, on the user's word, relayed]** `./aws/proxy.py --on-host`, about 00:20 on
  2026-11-22: exit 0, `PX-1`, `PX-2` and `PX-3` pass, `sandbox_foundation allowlist -n 42`.
- **[The user, relayed]** `TM-01`'s re-probe at 00:20:41 from `jup`: `403` on both addresses and `200` on
  `pypi.org`, so `TM-01` is controlled. The curls' results and the log lines are in Stage 11's log of
  2026-11-22.

### `production/observability/` and `OB-3`

- **[The coordinating session, relayed]** `production/observability/` from `main` at `65254241`,
  00:22:16 to 00:22:27: `0 added, 1 changed, 0 destroyed`, the dashboard's markdown from *"The proxy's
  alarm reads `ALARM`..."* to *"The three hosts' alarms read `OK`..."*; re-plan `No changes`.
- **[The coordinating session, relayed]** `./aws/observability.py`: `OB-3` fails in Production on
  `awsds-prod-gitlab-status-check` alone, `production/tooling/`'s, which R1 applies after the admin
  secret's first rotation (2026-11-22 01:59:59 UTC); every other `OB-3`, and `OB-1` and `OB-5`, pass.
  `EXC-19` lifts with that apply.

### Read back by this session

- **[Claude]** `describe-instances` at 00:39:49: `awsds-prod-vpn` a running `t3.medium` at `10.31.160.131`,
  launched 23:23:14; `awsds-prod-proxy` a running `t3.small` at `10.31.160.128`, launched 23:52:54, public
  `184.36.57.235`; `awsds-prod-gitlab` a stopped `t4g.large`. `describe-addresses`: `52.89.212.1` on the
  tunnel host. `list-resource-record-sets` on `awsds.internal`: `proxy` and `vpn`, `A`, TTL 60, at those
  two addresses. `describe-alarms`: `awsds-prod-vpn-health` and `awsds-prod-proxy-status-check` `OK`,
  `notBreaching`, one action each, `awsds-prod-alerts`; `awsds-prod-gitlab-status-check` `OK`,
  `notBreaching`, no action. The proxy's alarm has read `OK` since 19:53:53 on 2026-11-21, through the
  replacement.

### The hub's cost lines

- **[The §N.9 day 2 session, relayed]** `docs/PRICING.md`, `runbooks/vpn.md`, this stage's 5.2 and Stage
  20's pass 8 priced the hub at D4's `t3.nano`, 0.0310/h, while the tracked file has selected `t3.medium`
  since #353 and that is what runs (that session's `describe-instances`: the tunnel host `t3.medium` and
  the proxy `t3.small`, both running). At `docs/PRICING.md` §8's rates the running hub is the `t3.medium`'s
  0.0416, the `t3.small`'s 0.0208 and the proxy's public IPv4 at 0.005: 0.0674/h, 49.20 for 730 hours, and
  0.0724/h with the VPN's Elastic IP, the floor line. On `t3.nano` the same sum is 0.0310/h, 22.63 for 730
  hours. Going from `t3.medium` back to `t3.nano` saves 0.0364/h, 26.57 for 730 hours.
- **[Claude]** Each of those lines now gives the running figure with D4's beside it, and stays true
  until decision due 4 is taken. `docs/PRICING.md`'s typical Sandbox hour carried the same `t3.nano`
  figure and takes the same correction. In 5.2's table the `[D]` reading is 49.20 against 8.90, the 132
  hours of September at 0.0674, so 40.30 a month more, beside 22.63 against 4.09 at 0.0310, 18.54: the 4.09
  is those hours at 0.0310, so it does not pair with 49.20. `scripts/tfhygiene/layers.py`'s vpn row stays
  0.0052: its comment says it prices the baseline and not the host, and `./aws/vpn.py`'s `VP-1` reports
  the gap.

### Records

- **[Claude]** This stage: the `Status` row, 2.2's sitting (step 3's `t3.micro` sentence now history, the
  done paragraph with what is owed), 5.2's hub row and decision due 4, the tunnel host's default size,
  with its options and no recommendation. `SUP-405` and `SUP-406` in `docs/AWS_SUPPLEMENT.md`, and
  AWS's pages in `docs/REFERENCES.md`. `docs/NETWORK.md`'s hub rows and diagram: `10.31.160.131` and
  `10.31.160.128`, with the sizes. `docs/AWS_STATE.md`: `EXC-19` narrowed to GitLab's alarm, the proxy
  alarm's `breaching` row and the `PX-3` row closed, the tunnel host's size. `waiting-on-the-user.md`: the
  Hub row and the size decision. `TM-01`'s records are in Stage 11's log.

## 2026-11-22 — step (0): a swap file and update-motd masked before the first boot's `dnf` (#356)

*Claude, in the session coordinating the hub sitting, at the user's request ("Faça esta tarefa aqui"), on
branch `claude/dnf-first-boot` from `main` at `65254241`, merged with `main` at `0e95f2f0` once #352 was
in. No AWS write: the plans below ran read-only as the infrastructure user with `InfrastructureAccess` in
Production (`awsds-infra-prod`, `us-west-2`), and nothing was applied. Times are UTC.*

### The change

- **[Claude] `wireguard-v0.8.1`.** The user data's new step (0) runs before step (1)'s `dnf`. It writes a
  1 GiB swap file with `dd`, adds it to `/etc/fstab`, and runs `systemctl mask --now update-motd.service`.
  Neither command is fatal: a host large enough builds without them, and step (1) is where a host too
  small says so. The argument sits in `main.tf` beside the `templatefile()` call: the nano's OOM of
  2026-11-21, a cold dnf's 617 and 623 MiB, and the 800 MB zram limit (`SUP-405`, `SUP-406`).
- **[Claude] `wireguard-v0.8.0` is abandoned** (Lesson 46). Tagged at 00:45:19 on `09548e07`, it carried
  the argument as comments inside the script. Rendered with production's peers, that came to about 16,432
  bytes, and the plan refused it: `expected length of user_data to be in the range (0 - 16384)`. EC2's
  16 KB counts comments. The tag stays on origin, never pinned. v0.8.1 (`9c1eeec6`, 00:51:44) moved the
  comments out. `CLAUDE.md`'s list of abandoned tags takes it in the orchestrating session's batch at the
  end of day 2.
- **[Claude] The callers** (`f763349d`, 00:53:15):
  - `production/vpn/` pins `wireguard-v0.8.1`.
  - `production/proxy/`'s user data gets the same commands, with the argument in the slice's `main.tf`.
  - The texts that state the sizes now say the first boot no longer decides them: `runbooks/vpn.md` §S6,
    the comment in the tracked `instance_type.auto.tfvars`, the proxy's `instance_type` description, and
    the proxy layer's comment in `scripts/tfhygiene/layers.py`.
  - These commits change no size. Decision due 4's option (d) names this PR, and the user took it
    (below).

### The plans, read-only

- **[Claude] `production/vpn/`**, planned after `git ls-remote` read `wireguard-v0.8.1` on origin at
  `9c1eeec6` and `init` fetched it: `Plan: 2 to add, 3 to change, 2 to destroy.`
  - The instance is replaced on `user_data` alone. Step (0) is the only change in it; the size stays
    `t3.medium` and the AMI stays the same.
  - The Elastic IP's association is replaced.
  - The route, the record and the alarm are updated in place.
- **[Claude] `production/proxy/`**: `Plan: 1 to add, 2 to change, 1 to destroy.`
  - The instance is replaced on `user_data`; the size stays `t3.small` and the AMI stays the same.
  - The record and the alarm are updated in place.
- **[Claude] The user data's size**, read from each plan's JSON:
  - the VPN's grows from 13,435 to 14,456 bytes, 1,928 under the cap;
  - the proxy's grows from 15,148 to 15,685, 699 under it.

  The proxy's margin is thin, because `squid.conf` and the render script ride inside its user data.

### What was not measured

- **[Claude] No first boot with step (0) has run, at any size.** The laptop has no Docker for a local
  AL2023 run.
- **[Claude] update-motd was read only by its service and its script.** The service is the cgroup in the
  nano's OOM line, and the script is `70-available-updates`. Whether a timer also starts it was not read;
  `mask` covers the service either way.
- **[Claude] On the nano the two `dnf` runs did not overlap.**
  - The first kill's task table, at 25.4 s, lists one `dnf` (pid 1962) and no update-motd.
  - update-motd (pid 1994) and its `dnf` (pid 2003) appear only in the second table, at 47.9 s, after
    cloud-init's SIGTERM.
  - Whether update-motd waits for `cloud-final.service` was not read. `SUP-406` now carries the sentence.

### Decision due 4 taken, and the nano selected (`90ce7675`)

- **[user]** *"sim, põe o nano no #356"*, shortly after 01:00 UTC. It answers the session's recommendation
  to put the VPN back on `t3.nano` inside this PR, and takes decision due 4 as (d), with `t3.nano`.
- **[Claude] The selection.** The tracked `instance_type.auto.tfvars` comments out its `t3.medium`
  assignment, so the variable's default, D4's `t3.nano`, governs.
- **[Claude] The re-plan**, read-only at 01:09: `Plan: 2 to add, 3 to change, 2 to destroy.` The instance
  is replaced: `instance_type` goes `"t3.medium" -> "t3.nano"`, and `user_data` forces the replacement.
- **[Claude] The records.**
  - The cost lines return to 0.0310/h, with the `t3.medium` figure kept as history where a comparison
    needs it: `PRICING.md`'s typical hour, hub bullet and unit line; `runbooks/vpn.md`'s burn cell and
    `make hub-up`; Stage 12's 5.2 row; Stage 20's pass 8.
  - Decision due 4 reads taken.
  - `waiting-on-the-user.md` drops its row, and the Hub row gains the VPN's apply.

### Owed

- **The user's word for `production/vpn/`'s apply** once this PR merges, from `main` (Lesson 79). Its first
  boot is the proof, and its console should show:
  - a `(0) swap:` line that names `/swapfile`;
  - `(0) update-motd masked`;
  - `(1) done`;
  - `END - the tunnel endpoint is up`.
- **After the apply:**
  - `docs/NETWORK.md`'s and `docs/AWS_STATE.md`'s VPN rows take the new host's address and size;
  - the §N.9 day 2 session takes the hub's rate;
  - the orchestrating session takes the index rows.
- **The proxy keeps `t3.small`.** Its user data's step (0) waits for an apply outside the §N.9 day 2
  sitting, since any proxy apply replaces the estate's single internet exit.

## 2026-11-22 — `production/vpn/` applied: the tunnel host back on `t3.nano`, and step (0)'s first boot

*Claude, in the session coordinating the hub sitting, on the user's word once #356 merged at 01:11:32
("fiz o merge. autorizo o apply."). The apply ran from the coordinating worktree fast-forwarded to `main`
at `13e277b4` (Lesson 79), as the infrastructure user with `InfrastructureAccess` in Production
(`awsds-infra-prod`, `us-west-2`). The §N.9 day 2 session and the orchestrating session were told before
the write. Times are UTC.*

### The apply

- **[Claude] The saved plan**, at 01:13: `Plan: 2 to add, 3 to change, 2 to destroy.`, as the read-only
  re-plan of 01:09 in the entry above.
  - The instance is replaced: `instance_type` goes `"t3.medium" -> "t3.nano"`, and `user_data` forces
    the replacement.
  - The Elastic IP's association is replaced.
  - The route, the record and the alarm are updated in place.
- **[Claude] The apply**, 01:14:51 to 01:16:26: `Apply complete! Resources: 2 added, 3 changed, 2
  destroyed.`
  - `i-03ae94285145bff76`, the `t3.medium` launched at 23:23:14, was terminated at 01:15:01.
  - `i-0e3ae32bacd61c9b2` launched at 01:15:54: `t3.nano` on 8 GiB gp3, `10.31.160.195`, ENI
    `eni-0d65d885376e9f668`, the Elastic IP `52.89.212.1` associated as `eipassoc-0deee4fd8a9a482a8`.
  - The tunnel was down from about 01:15 to `wg0`'s start at 01:17:21. No client held it: the
    `t3.medium`'s handshake stream reads `handshake=never` for both peers in all 190 of its lines, from
    23:24:25 to 01:13:55.
- **[Claude] The re-plan** at 01:17:24: `No changes.`, `-detailed-exitcode` 0.
- **[Claude] `main` moved during the apply.** #357 (`adfd1019`) merged at 01:16:23 and changed `CLAUDE.md`
  and `docs/SMUS-GRAPH-TOOLS.md` alone, so the applied configuration is `main`'s.

### The first boot: step (0)'s proof

Read with `get-console-output --latest` every 20 s until `END`:

- `BEGIN` at 01:16:05, on the kernel `6.18.62-127.179.amzn2023.x86_64`, the same image as the
  `t3.medium`'s.
- The kernel added `/dev/zram0` at 3.0 s of uptime, 424,956 KiB at priority 100, and `/swapfile` at
  14.2 s, 1,048,572 KiB at priority -2. Step (0) logged `(0) swap: /dev/zram0 415M;/swapfile 1024M` at
  01:16:13 and `(0) update-motd masked` at 01:16:14.
- Step (1)'s `dnf` ran from 01:16:14 to `(1) done` at 01:17:19, 65 s. The `t3.medium`'s took 37 s on
  2026-11-21.
  - The AL2023 repository's metadata, 91 MB at 68 MB/s, was in by 17.1 s of uptime.
  - The next repository's line came at 68.4 s. A cold parse peaks at about 620 MiB (`SUP-406`) on a
    host of 415 MiB, so the swap carried those 51 s (inferred: the host's memory was not read).
  - `Install  7 Packages`, 72 M to download and 249 M installed; `Complete!` at 80.1 s.
- `wg-quick@wg0` started at 01:17:21 for 2 peers. The CloudWatch agent accepted its configuration at
  01:17:25, and `END - the tunnel endpoint is up` came at 01:17:25.
- cloud-init: `finished at Sun, 22 Nov 2026 01:17:25 +0000`, `Up 86.16 seconds`.
- The console holds no `Out of memory`, `oom-kill` or `Killed process` line.

### The reads after it

- **[Claude] `./aws/vpn.py`** at 01:18:58: `0 check(s) FAILED`.
  - `VP-1` reads `t3.nano on 8 GiB gp3, state running`.
  - `VP-2` reads `52.89.212.1 -> i-0e3ae32bacd61c9b2`.
  - `VP-4` reads `HttpTokens=required`, and `VP-6` reads `awsds-prod-vpn-health (OK)`.
- **[Claude] The route and the record**, at 01:19:20: `10.90.0.0/24` to `eni-0d65d885376e9f668`,
  `active`; `vpn.awsds.internal` `A` `10.31.160.195`, TTL 60.
- **[Claude] The new handshake stream**, `i-0e3ae32bacd61c9b2/handshakes`: at 01:17:22 and at 01:18:24,
  `peer=mbp handshake=never` and `peer=raspi handshake=never`.

### The rate

- **[Claude]** The VPN bills `t3.nano`, 0.0052/h, from 01:15:54. The `t3.medium`'s 0.0416 stopped at
  01:15:01. The hub runs at 0.0310/h, or 0.0360 with the VPN's Elastic IP, against 0.0674 (0.0724). The
  §N.9 day 2 session has the times.

### What was not measured

- **[Claude] The host's memory**, so how far into the swap file the `dnf` went. Reading it needs SSM on
  the host, which the word for this apply does not cover. The console proves only that the install
  finished.
- **[Claude] A client's handshake** with the new host. That is the user's.

### Records

- **[Claude]** This stage: the `Status` row, 2.2's owed items and decision due 4. `docs/NETWORK.md`'s
  WireGuard row and diagram: `10.31.160.195` on `t3.nano`. `docs/AWS_STATE.md`'s VPN row.
  `runbooks/vpn.md` §S6. `SUP-406` takes the swap file as the measured remedy. `waiting-on-the-user.md`'s
  Hub row: the apply out, the client's handshake in.

### Owed

- A client's first handshake on the nano, the user's.
- The proxy's step (0), in an apply outside the §N.9 day 2 sitting: any proxy apply replaces the estate's
  single internet exit.
- The orchestrating session's index rows, at the end of day 2.

## 2026-11-22 — R1's half of 2.2: the first handshake on the `t3.nano`, and `production/tooling/` applied

*Claude, in the session that ran the hub sitting and drives R1, on the user's word in chat, *"autorizo o
apply do tooling"*, as `awsds-infra-prod` (account Production, the infrastructure user with
`InfrastructureAccess`). Times are UTC.*

- **[user] The first handshake on the new tunnel host**: `/awsds/prod/vpn`'s first sample after the
  `t3.nano`'s first boot that does not read `handshake=never`, at 01:33:24 in
  `i-0e3ae32bacd61c9b2/handshakes`: `peer=mbp handshake_age_s=15`, a handshake at 01:33:09, then a sample
  every 70 s.
- **[Claude] `production/tooling/` planned** read-only from a worktree at `main`'s `030a3625`, GitLab
  stopped. Without `-var-file`, at 01:37: *0 to add, 2 to change, 0 to destroy*, the alarm and
  `aws_s3_object.gitlab_rb`, whose SAML block would leave the rendered `gitlab.rb`. With
  `-var-file=<project folder>/secrets/saml.auto.tfvars`, at 01:39: *0 to add, 1 to change, 0 to destroy*,
  the alarm alone, as on 2026-11-21 (Lesson 79's second instance).
- **[Claude⚡] The apply**, from `main`'s `1980abb2` with the var-file, GitLab up since 02:11: the plan
  saved at 02:12:36 read *0 to add, 1 to change, 0 to destroy*; `PutMetricAlarm` on
  `awsds-prod-gitlab-status-check` at 02:12:56, *"Apply complete! Resources: 0 added, 1 changed, 0
  destroyed."*, `saml_enabled = true` among the outputs. The re-plan at 02:13:14 read *"No changes."*
- **[Claude] Read back**: `describe-alarms` reads one action on `awsds-prod-gitlab-status-check`, the
  configuration updated at 02:12:56.865, the state `OK` since 2026-11-10 01:59:20. `./aws/observability.py`
  at 02:17: *"every alarm notifies a topic that resolves (7 alarms)"* for `OB-3` in `awsds-infra-prod`,
  and *"all checks passed"*. `EXC-19` is closed.
- **[user] R1's lowering** (Stage 19's log, 2026-11-22, for each call): `make gitlab-down`, GitLab's host
  stopped at 05:38:03 and the runners terminated at 05:37:27; the tunnel down; `make hub-down`, the proxy
  stopped at 05:55:23 and the tunnel host at 05:55:26. `make status` from 06:01:50 reads every `[D]` host
  stopped and every `[E]` slice down, an estimated burn of USD 0.0000/h, and `./aws/egress.py` at 06:08:04 no
  interface endpoint and no NAT gateway in Production, Staging or Sandbox.
- **[Claude] Step 7**, `describe-alarms` in Production at 06:09:53, the hub stopped for 14 minutes: the seven
  alarms `OK`, each `notBreaching` with one action. `awsds-prod-proxy-status-check` has read `OK` since
  2026-11-21 19:53:53 through the stop, so decision due 1 (b)'s setting landed; `awsds-prod-vpn-health` since
  2026-09-06 20:58:53, and `awsds-prod-gitlab-status-check` since 2026-11-10 01:59:20, through GitLab's stop
  at 05:38:03.
- **Left of 2.2**: nothing. 2.4, provoking one alarm of each class once, is next.

## 2026-11-22 — `make status` splits its burn: passive per hour, active per unit of use

*Claude's sitting, in a session the orchestrating session started, read-only throughout: `make status`
and one `describe-vpc-endpoints` as the `awsds-infra-*` profiles (the infrastructure user with
`InfrastructureAccess`). Times are UTC.*

### The change

- **[Claude] `scripts/tfhygiene/layers.py`**: `UNIT_CLASS` gives a rate's class by its unit, `h` and
  `GB-month` passive, `query-hour` and `GB processed` active (`docs/PRICING.md` 3, 5, 7 and 8). A row's
  `per_use` holds its active rates. Both `warehouse-compute` rows move from `usd_per_hour=1.44` to 1.44 USD
  per query-hour; `sandbox/egress`, `staging/egress`, `production/egress` and
  `production/workloads-egress` gain 0.01 USD per GB processed. `slices.py check` fails on a `per_use`
  unit `UNIT_CLASS` does not class active.
- **[Claude] `scripts/slices.py status`**: each line prints its rates beside their class. The footer
  prints the passive burn in USD/h and each distinct active rate once, with the slices that bill it; the
  monthly notes read `passive, monthly`. With nothing up both totals read USD 0.0000.

### The readings

- **[Claude] Before**, `make status` from 18:31:51 to 18:34:48, exit 0: *"estimated burn: USD
  1.7594/h"*. Of it, 1.44 was `sandbox/warehouse-compute`, up and serving no query, and 0.10 two
  JupyterLab apps in Sandbox, `jup` and `jup-ml-dev` (pending since 18:30).
- **[Claude] After**, from 18:43:10 to 18:45:12, exit 0: *"passive burn: USD 0.3194/h"*, and *"active
  burn:  USD 1.4400/query-hour     sandbox/warehouse-compute"* with *"USD 0.0100/GB processed
  sandbox/egress"*. 0.3194 + 1.44 = 1.7594, the single total; the per-GB rate was printed nowhere before.
- **[Claude] Offline**, `cmd_status` on fabricated readings in a scratch script: everything down reads
  `passive burn: USD 0.0000/h` and `active burn:  USD 0.0000`; two warehouses and three endpoint slices
  up print each active rate once with its slices; one unreadable account exits 1, *"neither total is a
  measurement"*.
- **[Claude] `describe-vpc-endpoints`** in Sandbox at 18:52:44: 26 interface endpoints, against the 18
  that `sandbox/egress`'s static 0.180 USD/h prices, so the passive burn read 0.080 USD/h low.

### Owed

- **[Claude] Rates `docs/PRICING.md` does not settle**, declared nowhere until the user decides: the
  proxy's and the WireGuard host's traffic per GB (3: no per-GB processing charge on an EC2 proxy; 3 and
  7: internet data transfer out 0.090 USD/GB, peering 0.01 USD/GB each way across Availability Zones);
  the unlimited burstables' CPU credits (3: 0.04 USD per vCPU-hour on `t4g`, 0.05 on `t3a`, `t3`
  unmeasured); DNS Firewall queries (7: 0.60 USD per million inspected).
- **[Claude] Not seen by `make status`**: Stage 17 pass 4's inference endpoint, which would be passive.
  The Studio apps' *"at most … so far"* (`SUP-229`) is unchanged.

## 2026-11-22 — `make status` prices the interface endpoints an up slice's state holds

*Claude's sitting, in the same session, on the user's *"Sim, neste PR"* in chat. Read-only throughout:
`make status`, a `terraform show -json` of `sandbox/egress`, `describe-vpc-endpoints` and
`list-workgroups`, as the `awsds-infra-*` profiles (the infrastructure user with `InfrastructureAccess`).
Times are UTC.*

- **[Claude] The change**: `layers.Slice` gains `endpoints`, the interface endpoints a row declares. The
  four egress rows move from `usd_per_hour` 0.180, 0.080, 0.120 and 0.080 to `endpoints` 18, 8, 12 and 8.
  `status` prices an up slice by the interface endpoints its state holds, per AZ, at `ENDPOINT_HOUR`, 0.010
  USD (`docs/PRICING.md` 3 and 7), and a down line by the row's count. A state holding interface endpoints
  bills `ENDPOINT_GB` whatever its row declares. `slices.py check` fails on a row with endpoints and no
  `ENDPOINT_GB`, or the reverse; a negative control with both mismatches exits 1.
- **[Claude] Offline**, on fabricated states: 26 interface endpoints and two gateway endpoints in a child
  module read 0.2600 USD/h and *"26 interface endpoint(s)"*; 12 endpoints, one of them in two subnets,
  read 0.1300 and *"12 interface endpoint(s) in 13 AZ placement(s)"*; everything down reads both totals at
  USD 0.0000, the down lines' rates unchanged.
- **[Claude] `make status`** from 19:04:28 to 19:06:28, exit 0: *"terraform-live/sandbox/egress UP 34
  resource(s) passive 0.2500 USD/h, active 0.0100 USD/GB processed 25 interface endpoint(s)"*, and
  *"passive burn: USD 0.5894/h"* with six JupyterLab apps billing in Sandbox; the active burn as at 18:43.
- **[Claude] The 26th endpoint**: the state of `sandbox/egress` lists 25 interface endpoints, the 18:52:44
  account reading less one to a `vpce-svc-` service. That one is requester-managed, in two subnets, and was
  created at 18:17:00, 18 s after the workgroup `awsds-sandbox-warehouse`, whose `endpoint.vpcEndpoints`
  holds it: the workgroup's own endpoint (`SUP-128`). No slice's state holds it, so `status` does not price
  it, and whether its hours bill is not in `docs/PRICING.md`.

## 2026-11-22 — Cost Explorer reads the workgroup's endpoint and Production's traffic per GB

*Claude's sitting, in the same session, on the user's *"Sim, meça"* in chat. Read-only throughout: three
Cost Explorer `GetCostAndUsage` requests, two in Sandbox and one in Production, at 0.01 USD each
(`docs/PRICING.md` 7); one `GetCostAndUsageWithResources` in Sandbox, refused; CloudTrail `LookupEvents` in
Sandbox; as the `awsds-infra-*` profiles (the infrastructure user with `InfrastructureAccess`). A subagent
read three AWS pages for `SUP-455` (`docs/REFERENCES.md`). Times are UTC.*

### The workgroup's own endpoint

- **[Claude] Resource-level data is refused** in Sandbox: *"Resource-level data granularity is an opt-in
  only feature. You can be enable this feature from the PAYER account’s Cost Explorer Settings page."* The
  endpoint's hours are read instead from the account's daily `USW2-VpcEndpoint-Hours`, 2026-09-19 to 11-21,
  against each interface endpoint's lifetime from CloudTrail: 633 `CreateVpcEndpoint` and 484
  `DeleteVpcEndpoints` events.
- **[Claude] The managed endpoints**: 15 `CreateWorkgroup` since 2026-09-20, each followed 5 to 18 s later
  by a `CreateVpcEndpoint` that `redshift.amazonaws.com` invokes, in two subnets. One is open, the
  workgroup's created at 18:16:42.
- **[Claude] The fit**, over 63 days without the window's first day and today: the user-made endpoints'
  exact lifetimes miss Cost Explorer by 207.0 h of absolute error summed over the days, and by 314.6 h with
  the managed endpoints' two AZs added; hours counted at the top of each clock hour, 209 and 313. On the ten
  days with a workgroup, Cost Explorer reads a mean of 12.2 h below the user-made hours, where the managed
  endpoints would add 12.1; on the eight other days with endpoints, 2.3 below. 2026-09-20 billed 273 h,
  against 273.3 user-made and 305.7 with the managed endpoints. The verdict: the managed endpoint adds no
  hours (`SUP-455`, `docs/PRICING.md` 5).
- **[Claude] Unexplained**: 1761 billed hours over the 63 days against 1901.4 user-made; a day's residual
  runs from 35.4 h below to 8.5 above; 2026-10-14 billed 0 h against 12.4 user-made.
- **[Claude] Sandbox's VPC lines**, October and November 1-21: `USW2-VpcEndpoint-Hours` 984 h, 9.84 USD,
  and 300 h, 3.00; `USW2-VpcEndpoint-Bytes` 0.0466 and 0.0410 GB, 0.00047 and 0.00041 USD. No other VPC
  usage type, and no Redshift line (`SUP-145`).

### Production's traffic per GB

- **[Claude] The lines** are the account's, which the hub shares with GitLab and the runners. November is
  Cost Explorer's estimate.

  | Usage type | October | November 1-21 |
  |---|---|---|
  | `USW2-VpcEndpoint-Bytes` | 35.3231 GB, 0.35323 USD | 0.2809 GB, 0.00281 USD |
  | `USW2-VpcPeering-Out-Bytes` | 0.0798 GB, 0.00080 USD | 0.2668 GB, 0.00267 USD |
  | `USW2-VpcPeering-In-Bytes` | 0.0018 GB, 0.00002 USD | 0.0162 GB, 0.00016 USD |
  | `USW2-DataTransfer-AZ-In-Bytes` and `-Out-Bytes` | 72.8875 and 72.9570 GB, 0 | 6.6464 and 6.7567 GB, 0 |
  | `USW2-DataTransfer-Out-Bytes`, every service | 0.5811 GB, 0 | 0.1527 GB, 0 |
  | `USW2-DataTransfer-Regional-Bytes` | 0.0326 GB, 0 | 0.0060 GB, 0 |
  | `USW2-DataTransfer-xAZ-In-Bytes` and `-Out-Bytes` | 0.0008 and 0.0008 GB, 0 | 0.0007 and 0.0007 GB, 0 |
  | `USW2-USE1-AWS-Out-Bytes` | 0.0080 GB, 0.00016 USD | 0.0261 GB, 0.00052 USD |
  | `USW2-USE2-AWS-Out-Bytes` | 0.0410 GB, 0.00082 USD | 0.0000 GB, 0 |
  | Every per-GB line | 0.35503 USD | 0.00616 USD |

  `USW2-DataTransfer-In-Bytes` read 55.25 GB in October and 5.25 in November, free.
- **[Claude] Read against `docs/PRICING.md` 3 and 7**: same-AZ peering billed 0, cross-AZ peering at
  0.01/GB, internet out inside the free 100 GB a month, transfer to other Regions at 0.02/GB. Every line but
  the endpoints' came to 0.00180 USD in October and 0.00335 in November 1-21. The hub's share is not
  separable from GitLab's and the runners' without resource-level data. `layers.py` declares no per-GB rate
  on the proxy or the WireGuard host until the user decides.

## 2026-11-22 — The hub's per-GB rates stay undeclared

*The user's choice in chat, answering whether `make status` should declare the hub's per-GB rates: *"Não,
deixe assim"*. Recorded by Claude.*

- **[Claude]** The proxy's and the WireGuard host's rows in `scripts/tfhygiene/layers.py` keep no
  `per_use` rate: neither cross-AZ peering at 0.01 USD/GB each way nor internet out at 0.090 USD/GB past the
  free 100 GB a month. The readings behind the question are in the previous entry.

## 2026-11-22 — `make status` reads its sources at once, each state from its object

*Claude's sitting, in a session the orchestrating session started, read-only throughout: `make status`,
state objects by `aws s3 cp`, `terraform init` and `show -json` of the nine metered slices and eight `[P]`
ones, and a scratch `init` against a key holding no object, as the `awsds-infra-*` profiles (the
infrastructure user with `InfrastructureAccess`). A subagent read three Terraform pages for `SUP-457`
(`docs/REFERENCES.md`). Times are UTC.*

### The measurement

- **[Claude] Before**, `make status` under a timing harness from 19:58:38 to 20:00:37, exit 0: 118.0 s in
  55 subprocesses. `terraform init` took 51.5 s (nine slices, 5.4 to 6.3 s each), `terraform show -json`
  45.2 s (4.6 to 5.5 s each), the 19 `aws` reads 20.7 s (1.0 to 1.4 s each), the two generators 0.7 s.
- **[Claude] One `aws` read**, `sagemaker list-apps --debug`: 1.0 to 1.2 s, of which 0.17 to 0.29 s the
  CLI's start, 0.06 s the SSO credentials from the CLI's cache, 0.65 s from the request to the response.
- **[Claude] The reads alone**, with the nine state objects read by `aws s3 cp`, 27 reads: 32.1 s one at a
  time, 8.3 s on 4 threads, 5.2 s on 8, 3.9 s on 12 and on 16, 3.0 s on 32. Through `boto3` 1.44.9, in a
  throwaway environment with one session per profile: 21.6 to 24.8 s one at a time, 4.5 s on 12 threads,
  2.8 to 3.2 s on 32.

### The change

- **[Claude] `scripts/slices.py status`** reads an `[E]` slice's state object from its S3 backend, at the
  bucket and key `backend.backend_values` gives, with no generated file, no `init` and no `show`. Every
  read starts at once on 16 threads and is printed beside its result, in the order of the sequential run;
  a read still running after 120 s is killed and reported UNREADABLE. `list-spaces` still runs only where
  an app bills. The `aws` CLI stays, since `boto3` was no faster in parallel.
- **[Claude] A key holding no object** reads UNREADABLE, where `show` read it as an empty state and the
  line read `down` (`SUP-457`).

### The readings

- **[Claude] After**, `make status` from 20:12:10 to 20:12:14, exit 0: 4.2 s; at 20:27:50, 20:27:54
  and 20:27:57, 3.8, 3.2 and 3.1 s, each exit 0 at *"passive burn: USD 0.5894/h"*.
- **[Claude] Side by side**, the old script started at 20:22:33 and the new one at 20:24:13, so both read
  the Studio apps within seconds: 117.5 s and 3.7 s, both exit 0. The 30 report lines are identical,
  *"passive burn: USD 0.5894/h"* in both. The `$` lines differ only where each slice's `gen-tfvars.py`,
  `gen-backend-hcl.py`, `init` and `show` became one `aws s3 cp`.
- **[Claude] The counts against `show -json`**, on the nine metered slices and on `identity/org-policies`,
  `production/networking`, `sandbox/data`, `sandbox/foundation`, `production/chains`, `sandbox/ml`,
  `data-governance/data` and `sandbox/observability`: the managed resources, the interface endpoints with
  their AZs, the root's managed addresses and every address with its module and index are equal in all
  seventeen. The largest held 81 managed resources, 8 module instances and 66 indexed instances; none held
  a deposed object.
- **[Claude] The negative cases**, each exit 1, its broken readings UNREADABLE under *"neither total is a
  measurement"*: `AWS_CONFIG_FILE=/dev/null`, all 22 readings in 2.5 s; Staging's profile renamed to one
  that does not exist, its three; `production/egress`'s key renamed, its line, on *"An error occurred (404)
  when calling the HeadObject operation: Not Found"*; `READ_TIMEOUT` at 0.05 s, all 22 in 0.20 s.
  `state_tree()` returns nothing for a read that is not JSON, `null`, a list, format 3, no version, exit 1
  and a silent exit 255; format 4 with no resource reads `down`.

## 2026-11-30 — The KMS keys' bill, key by key

*Claude's sitting, read-only, on the user's question in chat about KMS billing about 16 USD a month: in
`us-west-2`, `kms list-keys`, `list-aliases`, `describe-key`, `get-key-rotation-status` and
`list-key-rotations` in the five accounts with an infrastructure profile and in Policy Canary, one
`ce get-cost-and-usage` per account in the five (0.01 USD each), and `logs describe-log-groups` in
Production, as the `awsds-infra-*` profiles (the infrastructure user with `InfrastructureAccess`) and
`awsds-policy-canary`. Management, Log Archive and Audit hold no profile and are unread. A subagent read
six AWS pages (`docs/REFERENCES.md`). What the readings decide is decision due 5 in the stage file.*

- **[Claude] The keys**: 17 customer managed keys, every one `Enabled`, none pending deletion, rotation on
  at 365 days and no rotation performed. Identity 1 (`awsds-org-tfstate`); Data Governance, Sandbox and
  Staging 3 each (`-tfstate`, `-data`, `-project`); Production 7 (`-tfstate`, `-tfstate-pki`, `-registry`,
  `-proxy-log`, `-gitlab`, `-data`, `-project`); Policy Canary none. The other 14 keys in the five
  accounts are AWS managed. The first rotations fall from 2027-08-15 (the four state keys and the PKI key
  created 2026-08-15) to 2027-11-11 (`awsds-staging-project` and `awsds-prod-project`).
- **[Claude] The bill**, `us-west-2-KMS-Keys`, USD, unblended:

  | Account | August | September | October | November 1-29 |
  |---|---|---|---|---|
  | Production | 1.37 | 3.80 | 4.89 | 6.40 |
  | Data Governance | 0.93 | 1.99 | 2.15 | 2.89 |
  | Sandbox | 1.26 | 2.99 | 2.98 | 2.88 |
  | Staging | 1.27 | 1.34 | 1.38 | 2.54 |
  | Identity | 0.51 | 1.00 | 0.99 | 0.96 |
  | **Total** | **5.34** | **11.12** | **12.39** | **15.67** |

- **[Claude] The requests**: `us-west-2-KMS-Requests` read 0.00 in every account and month. 18,873
  requests from 2026-11-01 to 29 (Sandbox 7,155, Production 6,519, Staging 3,478, Data Governance 1,211,
  Identity 510) and 19,991 in October, against a free tier of 20,000 a month. `us-east-2-KMS-Requests`,
  1 to 4 a month in four accounts, 0.00.
- **[Claude] The proxy's log group** `/awsds/prod/proxy`, under `awsds-prod-proxy-log`: 5,698,184 stored
  bytes, retention 365 days.
- **[Claude] The pages**: 1.00 USD a key-month, prorated hourly; the first and the second rotation each add
  1.00 a month, and later rotations add nothing; a key pending deletion bills nothing, and a cancelled
  deletion bills as though it was never scheduled; AWS managed keys bill no monthly fee;
  `RotationPeriodInDays` takes 90 to 2560 days, default 365. Config's `cmk-backing-key-rotation-enabled`,
  the rule behind Security Hub's `KMS.4`, checks only that rotation is enabled and takes no parameter, and
  checkov's `CKV_AWS_7` reads only `enable_key_rotation` (its source in checkov 3.3.11). No page says how a
  change of period moves a key's next rotation date.

## 2026-12-02 — Automatic rotation off, and the runbook for rotating a key by hand

*Claude's sitting, on the user's request in chat, *"Peço desligar a rotação em todas as chaves. Crie um
runbook com o procedimento para executar uma rotação manual das chaves. Registre isso como gap entre o lab e
o ambiente produtivo."*, which takes decision due 5. As the `awsds-infra-*` profiles (the infrastructure
user with `InfrastructureAccess`), Terraform 1.17.2, from the branch of pull request #416 at `c767d96f`,
level with `origin/main` (`c8f13beb`). The seven other sessions on this machine were told the slices before
the first apply (Lesson 79). Each plan was saved outside the repository, read with `show -json` and
applied as saved.*

- **[Claude] The code.** `kms-key` `v0.2.0` (`219dcf42`) makes `enable_key_rotation` a variable, default
  `false`, its `aws_kms_key` skipping `CKV_AWS_7` inline. `consumer-data` `v0.7.0` and `sagemaker-prereqs`
  `v0.17.0` (`e92cb4cc`) pin it. `c767d96f` moves the callers to those tags and sets
  `enable_key_rotation = false`, with the same skip, on the six bootstrap keys. `data-governance/publishing/`
  stays on `sagemaker-prereqs` `v0.8.0`.
- **[Claude] Before**, read before the first apply: the 17 keys `Enabled` and `True 365`, the next rotations
  from 2027-08-15 (`awsds-org-tfstate`, `awsds-data-tfstate`, `awsds-sandbox-tfstate`, `awsds-prod-tfstate`,
  `awsds-prod-tfstate-pki`) to 2027-11-11 (`awsds-staging-project`, `awsds-prod-project`).
  `awsds-staging-person-session-deny` and `awsds-prod-person-session-deny` at `v2`, updated 2026-11-12.
- **[Claude] The plans**, saved from 19:26 to 19:33 UTC: `identity/bootstrap`, `data-governance/bootstrap`
  and `data/`, `sandbox/bootstrap`, `data/` and `sagemaker/`, `staging/bootstrap` and `studio/`,
  `production/bootstrap`, `networking/`, `foundation/`, `registry/` and `studio/`. Each read *"0 to add, 1
  to change, 0 to destroy"* (`production/bootstrap/` 2), the one attribute `enable_key_rotation` `true` →
  `false`. The two `studio/` slices read *"0 to add, 2 to change"*: `aws_iam_policy.person_session` with its
  document `(known after apply)`, `data.aws_s3_bucket.projects` being read during the apply for its
  `depends_on` on the module (`SUP-356`).
- **[Claude] The applies**, each from its saved plan and re-planned `No changes` at once, by the time each
  apply ended (UTC):

  | Slice | Applied | Resources changed |
  |---|---|---|
  | `identity/bootstrap` | 19:37:04 | 1 |
  | `production/bootstrap` | 19:37:04 | 2 |
  | `data-governance/bootstrap` | 19:37:37 | 1 |
  | `production/networking` | 19:37:38 | 1 |
  | `data-governance/data` | 19:38:36 | 1 |
  | `production/foundation` | 19:38:48 | 1 |
  | `sandbox/bootstrap` | 19:40:38 | 1 |
  | `production/registry` | 19:41:20 | 1 |
  | `sandbox/data` | 19:41:51 | 1 |
  | `production/studio` | 19:42:15 | 1 |
  | `sandbox/sagemaker` | 19:42:30 | 1 |
  | `staging/bootstrap` | 19:43:59 | 1 |
  | `staging/studio` | 19:45:26 | 1 |

  The `studio/` slices counted one change against two planned, and each person-session policy read `v2`,
  updated 2026-11-12, after its apply.
- **[Claude] After**, read after the last apply: 14 keys `False`; `awsds-staging-data` and `awsds-prod-data`
  `True 365`, next rotation 2027-10-22, and `awsds-data-project` `True 365`, 2027-10-26. `list-key-rotations`
  returns no rotation on any of the 17.
- **[Claude] Left**: the targets' data keys turn off at the applies of `staging/data/` and `production/data/`
  after R3, which carry `consumer-data` `v0.7.0` once #416 is merged (`waiting-on-the-user.md`, Stage 17
  9.11's row); `awsds-data-project` leaves with 6f's 11.12. `docs/AWS_STATE.md` §C holds the three.
- **[Claude] Written**: `docs/plan/runbooks/kms-rotation.md`, a rotation on demand (§R) and a replacement
  (§M), neither run; the row "Encryption key rotation" in `institutional-delta.md`; `KMS.4`'s line in
  `security-hub.md` §R; `PRICING.md` §2 and `cost-model.md` on the fee with rotation off.

## 2026-12-02 — Decision due 6: the keys whose fee buys no control

*Claude's sitting, on the user's request in chat, *"Liste as chaves KMS utilizadas pelo projeto, com a
informação da função de cada uma. Vamos analisar reduzir o número de chaves"*, then *"Vamos implementar A, B,
C, e D"*, which takes decision due 6, and the two answers on a card the decision quotes. As the
`awsds-infra-*` profiles (the infrastructure user with `InfrastructureAccess`), reads only; nothing applied.
C runs in Stage 6f's session (11.12).*

- **[Claude] The inventory**, `list-keys`, `describe-key` and `list-aliases` in the five accounts with a
  profile, read again at 21:57 UTC: 17 customer managed keys `Enabled`, 14 of them rotation `False`, and 13
  AWS managed keys. `aws/s3` exists in Sandbox (created 2026-08-17), Staging (2026-10-19) and Production
  (2026-10-24), and in neither Identity nor Data Governance, where S3 creates it at the first use.
- **[Claude] `aws/s3`'s policy**, read in Production: `kms:Encrypt`, `Decrypt`, `ReEncrypt*`,
  `GenerateDataKey*` and `DescribeKey` to every principal, on `kms:ViaService` `s3.us-west-2.amazonaws.com`
  and `kms:CallerAccount` the account's own; `Describe*`, `Get*` and `List*` to the account root. No grant
  in IAM is needed, so a bucket policy is what can narrow the readers of a bucket under it.
- **[Claude] The state keys' readers**, CloudTrail's `Decrypt` and `GenerateDataKey` events looked up by
  event name, at most 12000 each, filtered on the account's `awsds-<env>-tfstate` ARN. Every call came
  through S3 (`fas.s3.amazonaws.com`):

  | Account | Event | Events read, oldest (UTC) | On the state key, by role |
  |---|---|---|---|
  | Identity | `Decrypt` | 552, 2026-09-04 07:19 | `InfrastructureAccess` 266 |
  | Identity | `GenerateDataKey` | 113, 2026-09-06 04:34 | `InfrastructureAccess` 113 |
  | Data Governance | `Decrypt` | 1274, 2026-09-04 02:40 | `InfrastructureAccess` 711 |
  | Data Governance | `GenerateDataKey` | 170, 2026-09-06 03:29 | `InfrastructureAccess` 153 |
  | Sandbox | `Decrypt` | 12000, 2026-10-10 18:16 | `InfrastructureAccess` 2366, `awsds-deploy-devenv-sandbox` 5 |
  | Sandbox | `GenerateDataKey` | 8217, 2026-09-06 15:13 | `InfrastructureAccess` 734, `awsds-deploy-devenv-sandbox` 3 |
  | Staging | `Decrypt` | 4456, 2026-09-04 12:02 | `InfrastructureAccess` 1586, `awsds-deploy-staging` 242 |
  | Staging | `GenerateDataKey` | 2721, 2026-09-06 03:41 | `InfrastructureAccess` 344, `awsds-deploy-staging` 41 |
  | Production | `Decrypt` | 12000, 2026-11-22 04:17 | `InfrastructureAccess` 632, `awsds-deploy-prod` 10 |
  | Production | `GenerateDataKey` | 12000, 2026-11-18 19:57 | `InfrastructureAccess` 123 |

  Three of the ten lookups stopped at the cap, so their window is shorter than the 90 days. The deploy
  runner's role, `awsds-prod-runner-deploy`, reads `production/registry/`'s state by Stage 8 decision 14
  and appears in no window; the deny's list names it from the code.
- **[Claude] A lookup by `ResourceName`** with a state key's ARN returned only the key's management events:
  the `DisableKeyRotation` of 19:36 to 19:43 UTC and Config's `DescribeKey` in Identity, Sandbox and Production, and in Staging
  also `CreateKey`, `EnableKeyRotation` and `CreateAlias` of 2026-09-06; Data Governance's lookup failed
  on a closed connection. None of the calls above (`SUP-045`'s reading of this date).
- **[Claude] The proxy log group**, `/awsds/prod/proxy`: 5,698,184 bytes stored, retention 365 days, created
  2026-09-06, under `awsds-prod-proxy-log`.
- **[Claude] The S3 backend's encryption**, read in Terraform v1.17.2's source
  (`internal/backend/remote-state/s3/client.go`): `encrypt = true` without `kms_key_id` writes the state and
  its lock file with `ServerSideEncryption` `AES256`, so the backend files write `encrypt = false` and the
  bucket's default applies (`SUP-491`).
- **[Claude] The code**, on this sitting's branch: 11.1's `hub-anchors.tf`; 11.2.1's `gitlab-anchors.tf`,
  the output `gitlab_buckets_key_arn`, `tooling/main.tf` and `pki/publish.tf`; 11.3.1's five bootstrap
  `main.tf` and `outputs.tf`, `scripts/tfhygiene/backend.py`, `scripts/slices.py`,
  `scripts/gen-backend-hcl.py`, `scripts/check-gitlab-mirror.py` and `aws/tf-backends.py` (`BK-2`, `BK-8`).
  `reconfigure_flag` was run on five saved configurations: the same location with other encryption settings
  passes `-reconfigure`, and a different bucket, key or region, a missing file or a configuration already
  current passes nothing.
- **[Claude] Left to 11.3.3**, so that `main` reads true while the objects are still under the old keys:
  `deploy-role` `v0.6.0`, `production/foundation/deploy-anchors.tf`'s `DecryptTheRegistryState`, the
  bootstraps' key, alias and outputs, and the comments in `data-governance/data/data.tf` and
  `sandbox/data/data.tf`, which Stage 6f's session holds.
- **[Claude] Stage 6f's session** asked that `data-governance/data/`, `governance/` and `publishing/` be
  neither planned nor applied until it reports done. The code here touches none of them.
- **[Claude] The plans**, saved outside the repository from 22:11 to 22:17 UTC, read with `show -json`:
  `production/networking/` *"0 to add, 1 to change, 2 to destroy"*, the log group in place and the key and
  its alias destroyed; `production/foundation/` (with `secrets/alerts.auto.tfvars`) *"0 to add, 2 to
  change"*, both GitLab buckets' default from `awsds-prod-gitlab` to `awsds-prod-registry`;
  `staging/bootstrap/` first *"0 to add, 1 to change"*, the bucket policy alone, its encryption configuration
  `no-op` with the old key's ARN in state: `kms_master_key_id` is optional and computed in `hashicorp/aws`
  6.60.0, so leaving it out changes nothing (`SUP-492`). With `kms_master_key_id = "alias/aws/s3"` in the
  five bootstraps the re-plan read *"0 to add, 2 to change"*, the policy adding
  `DenyObjectsToAllButTheStateRoles` beside `DenyInsecureTransport`. `tooling/` and `pki/` read
  `foundation/`'s new output, so they plan after its apply.
- **[Claude] The deny's account**: every `Decrypt` and `GenerateDataKey` on a state key in the lookups above
  was made by an assumed role of the key's own account, none from another account, so the deny's
  same-account patterns refuse no reader seen.
- **[Claude] 11.4 read.** Stage 6f's session reported the writes in Data Governance done and
  `awsds-data-project` scheduled by `publishing/`'s destroy. `describe-key` at 22:02:54 UTC read
  `PendingDeletion`, `DeletionDate` 2027-01-01 22:00:50 UTC, and `list-aliases` no
  `alias/awsds-data-project`.

## 2026-12-02 — Step 11.1 and 11.2.1 applied: the proxy log's key scheduled, GitLab's buckets on the registry key

*Claude's sitting, on the user's authorization in chat. The first, *"Autorizo os applies"*, answered a
question that put the applies after the merge of pull request #421; with the pull request still open, the
auto-mode classifier refused the first apply (*"Destructive or Unwanted Actions"*). The second, *"Autorizo
agora"*, answered a question naming the four slices, the branch and the key's deletion. As
`awsds-infra-prod` (the infrastructure user with `InfrastructureAccess`), Terraform 1.17.2, from the branch of
#421 at `8480719a`, which merges `origin/main` at `428fdf29`. The four Desktop sessions on this machine were
told the slices before the first apply (Lesson 79). Each plan was saved outside the repository, read with
`show -json` and applied as saved.*

- **[Claude] Before**: `make status` read `production/tooling` stopped and a passive burn of 0.0000 USD/h.
- **[Claude] 11.1.** `production/networking/` planned at 23:28 UTC: *"0 to add, 1 to change, 2 to destroy"*,
  the log group's `kms_key_id` to null with its retention at 365, the key's `deletion_window_in_days` 30.
  Applied from 23:31:19 to 23:31:32 UTC: *"Resources: 0 added, 1 changed, 2 destroyed"*. The alias and the
  key reported their destruction before the group its modification (after 1 s, 0 s and 2 s), so the group
  named a key pending deletion for about two seconds, with the proxy stopped. After: a re-plan `No
  changes`; `describe-log-groups` retention 365 and no `kmsKeyId`; `describe-key` `PendingDeletion`,
  `DeletionDate` 2027-01-01 23:31:28 UTC; no `alias/awsds-prod-proxy-log`.
- **[Claude] 11.2.1**, each slice re-planned `No changes` after its apply (`-detailed-exitcode` 0):

  | Slice | Planned (UTC) | Applied (UTC) | Changed |
  |---|---|---|---|
  | `production/foundation`, with `secrets/alerts.auto.tfvars` | 23:32:04 | 23:32:51 | 2: both buckets' encryption configuration, `awsds-prod-gitlab` to `awsds-prod-registry` |
  | `production/tooling`, with `secrets/saml.auto.tfvars` | 23:32:59 | 23:33:47 | 2: the host role's `gitlab-buckets` policy, `UseTheGitLabKey` replaced by `UseTheBucketKeys` on both keys; `config/gitlab.rb`, its content and ETag unchanged. The instance, the volume and the attachment `no-op` |
  | `production/pki` | 23:33:52 | 23:34:28 | 3: the published certificates. The 17 `tls_`, secret and parameter resources `no-op` |

- **[Claude] After**: `get-bucket-encryption` on `awsds-prod-gitlab-objects` and `awsds-prod-gitlab-backup`,
  and `head-object` on `config/gitlab.rb` and the three `pki/` certificates, name `awsds-prod-registry`'s
  key; `get-role-policy` on `awsds-prod-gitlab` lists both keys in `UseTheBucketKeys`.
- **[Claude] Left for 11.2.2**: 1,582 current objects in the objects bucket, 119,700,488 bytes, 1,578 of them
  written before the apply (`artifacts/` 1,574, `pages/` 3, `uploads/` 1); one object of each prefix and the
  newest backup read the GitLab key. The backup bucket holds six backups, 2026-11-10 to 2026-11-23. Both
  buckets are versioned, and `config/gitlab.rb` keeps two noncurrent versions of 2026-11-10. Lifecycle:
  noncurrent versions expire after 90 days in the objects bucket and 7 in the backup bucket, current
  backups after 30.

## 2026-12-02 — Step 11.3.2 in Staging: the state objects under `aws/s3`

*Claude's sitting, on the user's authorization in chat, *"Autorizo agora o apply e a regravação"*, answering
a question that named the apply of `staging/bootstrap/` (*"0 a adicionar, 2 a mudar"*) and the
`copy-object` of the nine state objects of `awsds-staging-tfstate` under `aws/s3`. As `awsds-infra-staging`
(the infrastructure user with `InfrastructureAccess`), Terraform 1.17.2, from `claude/kms-keys-state-pilot`
at `origin/main` `2df2d14a`, which holds pull requests #421 and #422. The four Desktop sessions on this
machine were told before the apply and asked to run no plan or apply in Staging until a second message,
sent after the last re-plan.*

- **[Claude] Before**: nine current objects, 763,909 bytes, each under `alias/awsds-staging-tfstate`'s key
  `dcdb325b-…`; 663 noncurrent versions and 423 delete markers. `bootstrap/` planned from `main` at 23:48
  UTC and saved outside the repository: *"0 to add, 2 to change, 0 to destroy"*, the encryption
  configuration to `alias/aws/s3` and the bucket policy gaining `DenyObjectsToAllButTheStateRoles`.
- **[Claude] (1) The apply**, from 23:57:25 to 23:57:35 UTC: *"Resources: 0 added, 2 changed, 0
  destroyed"*. CloudTrail dates `PutBucketEncryption` and `PutBucketPolicy` 23:57:34 UTC.
- **[Claude] The apply's own state write**, at 23:57:36 UTC, landed under the old key. The backend sends no
  encryption header (`encrypt = false` and no `kms_key_id`, read in the slice's
  `.terraform/terraform.tfstate`), and the bucket's new default had not reached a write two seconds after
  `PutBucketEncryption`; the re-plan's lock file at 23:59:53 UTC took `aws/s3` (`SUP-494`).
- **[Claude] (2) The rewrite**, from 23:58:11 UTC: no `.tflock` object in the bucket; for each object,
  `head-object` read the old key and `copy-object --copy-source-if-match <its ETag>
  --server-side-encryption aws:kms --metadata-directive COPY` wrote it onto itself. Nine copies from
  23:58:14 to 23:58:31 UTC, each answering `aws/s3`'s key `3ab33a00-619b-4c6e-8625-8ef9aebef610`, the
  bootstrap's own state among them.
- **[Claude] (3) The readings**:
  - `head-object` on the nine: `aws:kms` under `3ab33a00-…`, `BucketKeyEnabled` true.
  - `get-bucket-encryption`: `KMSMasterKeyID` `alias/aws/s3` as sent, `BucketKeyEnabled` true,
    `BlockedEncryptionTypes` `SSE-C`. `get-bucket-policy`: `DenyInsecureTransport` and
    `DenyObjectsToAllButTheStateRoles`.
  - `bootstrap/` re-planned at 23:59 UTC: *"No changes"* (`SUP-492`). `foundation/`, with
    `secrets/alerts.auto.tfvars`, re-planned at 00:01 UTC: *"No changes"*, the infrastructure user reading
    and locking a state under `aws/s3`.
  - `./aws/tf-backends.py` at 00:02 UTC: on `awsds-staging-tfstate`, `BK-2` (*"key aws/s3, the AWS managed
    key"*) and `BK-8` (*"3 role patterns"*) pass; both stay notes on the other four buckets; *"0 check(s)
    FAILED"*.
  - After, at 00:05 UTC: nine current objects, 676 noncurrent versions and 426 delete markers. The apply's
    and the two re-plans' lock files account for three versions and three markers; the two written after
    23:59 UTC read `aws/s3`, and every older version keeps the key it was written under.
- **[Claude] Not measured**: the negative control, a `get-object` refused to a principal outside the list,
  with no `DeploymentManagerAccess` login; the policy read back holds the deny. A deploy role's read, which
  the laptop cannot make (`OnlyTheDeployRunner`), is owed to the next release's Staging leg (R3), before
  Sandbox's and Production's 11.3.2. The old key stays, and bills, until 11.3.3.

## 2026-12-03 — Step 11.3.2 in Identity and Data Governance: the state objects under `aws/s3`

*Claude's sitting, on the user's instruction in chat, *"Siga com o 11.3.2 em Identity e Data Governance"*,
after a message that said each plan would be applied only if it read `0 to add, 2 to change` on the
encryption configuration and the bucket policy. The SSO token had expired at 00:22 UTC; the user signed in
again at 00:42 UTC. As `awsds-infra-identity` and `awsds-infra-data` (the infrastructure user with
`InfrastructureAccess`), Terraform 1.17.2, from `claude/kms-state-identity-data` at `origin/main`
`960ee0ed`, which holds pull request #425. The three Desktop sessions on this machine were told before the
apply and after the last re-plan; one answered that it runs nothing in either account.*

- **[Claude] Before**, read at 00:40 UTC:

  | Account | Bucket | Current objects | Noncurrent versions | Delete markers | Old key |
  |---|---|---|---|---|---|
  | Identity | `awsds-org-tfstate` | 3, 398,485 bytes | 159 | 130 | `c1e4329c-…` |
  | Data Governance | `awsds-data-tfstate` | 4, 382,512 bytes, `publishing/`'s empty state among them | 232 | 187 | `b769c567-…` |

  Every current object read its account's old key, and no `.tflock` object was live.
- **[Claude] A reading that created a key**: `kms describe-key --key-id alias/aws/s3`, run to read whether
  `aws/s3` existed, created it in both accounts. Its `CreationDate` equals the call's `eventTime`, 00:40:42
  UTC in Identity and 00:40:50 UTC in Data Governance, and CloudTrail's KMS events of that minute are the
  `DescribeKey` calls alone, `ok`, with no `CreateKey` (`SUP-495`). The key bills no monthly fee and the
  rewrite would have created it; the measurement 11.3.2 planned, S3 creating the key at the first write, is
  lost.
- **[Claude] The plans**, from `main` at 00:43 UTC, saved outside the repository: each *"0 to add, 2 to
  change, 0 to destroy"*, `kms_master_key_id` from the account's state key to `alias/aws/s3` and the bucket
  policy gaining `DenyObjectsToAllButTheStateRoles` beside `DenyInsecureTransport`.
- **[Claude] (1) The applies**, each *"Resources: 0 added, 2 changed, 0 destroyed"*: Identity from 00:44:15
  to 00:44:24 UTC, `PutBucketEncryption` at 00:44:23; Data Governance from 00:44:24 to 00:44:34 UTC,
  `PutBucketEncryption` at 00:44:32. Each apply's own state write, two seconds after the call (00:44:25 and
  00:44:34 UTC), read the old key (`SUP-494`).
- **[Claude] (2) The rewrite**, the Staging procedure (`kms-rotation.md` §M1) after a listing found no
  `.tflock` object: Identity's three objects from 00:44:48 to 00:44:52 UTC under `aws/s3`'s
  `6ac0fc08-3cd4-4a74-bc91-51b038a24bc6`, Data Governance's four from 00:44:55 to 00:45:02 UTC under
  `de72e02d-1b4a-4562-b678-925193795f42`, each bootstrap's own state among them.
- **[Claude] (3) The readings**:
  - `head-object` on the seven: `aws:kms` under the account's `aws/s3`, `BucketKeyEnabled` true.
  - `get-bucket-encryption` on both buckets: `alias/aws/s3` as sent, `BucketKeyEnabled` true;
    `get-bucket-policy`: `DenyInsecureTransport` and `DenyObjectsToAllButTheStateRoles`.
  - Re-plans from 00:45:46 to 00:47 UTC, each *"No changes"*: `identity/bootstrap`, `identity/sso`,
    `data-governance/bootstrap` and `data-governance/governance`.
  - `./aws/tf-backends.py` at 00:48 UTC: `BK-2` and `BK-8` pass on `awsds-org-tfstate`,
    `awsds-data-tfstate` and `awsds-staging-tfstate`, and stay notes on `awsds-sandbox-tfstate` and
    `awsds-prod-tfstate`; *"0 check(s) FAILED"*.
  - After: Identity 3 current objects, 167 noncurrent versions and 134 delete markers; Data Governance 4,
    241 and 191. The difference is the superseded versions, each apply's own state write, and the lock files
    of the plans, the applies and the re-plans.
- **[Claude] Not measured**: the negative control, as in Staging. No deploy role reads either account's
  state, so neither waits on R3. The two old keys stay, and bill, until 11.3.3.

## 2026-12-03 — Decision due 7: the interface endpoints no session calls

*Claude's readings on 2026-12-01 from 01:46 to 02:14 UTC, on the user's request in chat to evaluate which
VPC endpoints could go, *"Talvez você consiga avaliar com base nos logs da AWS quais poderiam ser
eliminadas sem perda de funcionalidade"*, and the cut on 2026-12-03 from 00:05 to 01:00 UTC, on the user's
*"Sim, faça o corte agora"*. Reads and plans only, as `awsds-infra-sandbox-1`, `awsds-infra-staging` and
`awsds-infra-prod` (the infrastructure user with `InfrastructureAccess`), Terraform 1.17.2, from
`claude/vpc-endpoints-elimination-1f0e8e`; nothing applied. Written on 2026-12-03, after pull request #426
had left Stage 12's files.*

### The readings, 2026-12-01

- **[Claude] The instruments**: `AWS/PrivateLinkEndpoints` daily sums for every endpoint created from
  2026-09-01 to 2026-11-30, 1,143 found by their `CreateVpcEndpoint` events; CloudTrail `lookup-events` by
  event source over the trail's 90 days, 2026-09-02 to 2026-11-30, each event's `vpcEndpointId` read as
  its door; and the last 30 days of each VPC's flow logs in Logs Insights (Sandbox 377,136 records,
  VPC-SharedServices 122,380, VPC-Workloads 32,564, Staging 25,530).
- **[Claude] `AWS/PrivateLinkEndpoints`**, per service: the sittings it stood in, those with a
  connection, those with no datapoint, its bytes and new connections, and the sittings of its first and
  last use. A daily datapoint is labelled in local time (UTC-3).

  ```text
  === prod-shared  (every endpoint created 2026-09-01..2026-11-30; CloudWatch AWS/PrivateLinkEndpoints, daily sums)
    service                  sittings w/conn no-datapoints           bytes  new conns  used in sittings of
    ecr.dkr                        27     20             7  56,855,598,331      1,730  2026-09-09..2026-11-23
    ssmmessages                    27     27             0     462,498,426        335  2026-09-07..2026-11-23
    ssm                            27     27             0      69,184,198      5,714  2026-09-07..2026-11-23
    ecr.api                        27     15            12      54,383,225        528  2026-10-12..2026-11-23
    logs                           27      6            21      32,271,876      2,646  2026-10-19..2026-11-23
    sts                            27     14            13      14,619,568      1,143  2026-10-13..2026-11-23
    ec2messages                    27     26             1       4,337,454        336  2026-09-07..2026-11-22
    glue                           27      5            22         852,684         62  2026-10-24..2026-11-23
    secretsmanager                 21     20             1         746,805         71  2026-10-12..2026-11-23
    kms                            27      4            23         283,581         19  2026-10-21..2026-11-15
    athena                         27      0            27               0          0  -..-
    lakeformation                  27      0            27               0          0  -..-
    sagemaker.api                  10      0            10               0          0  -..-
    sagemaker.runtime              10      0            10               0          0  -..-

  === prod-workloads  (every endpoint created 2026-09-01..2026-11-30; CloudWatch AWS/PrivateLinkEndpoints, daily sums)
    service                  sittings w/conn no-datapoints           bytes  new conns  used in sittings of
    logs                            8      5             3       4,691,324        260  2026-10-24..2026-11-23
    glue                            8      6             2       3,297,612         96  2026-10-23..2026-11-23
    kms                             8      5             3       2,270,093        204  2026-10-24..2026-11-23
    sagemaker.api                   8      5             3       1,827,381         52  2026-10-24..2026-11-23
    datazone                        3      3             0       1,474,691         15  2026-11-15..2026-11-23
    bedrock-runtime                 1      1             0         564,701          2  2026-11-23..2026-11-23
    athena                          2      1             1         237,724          6  2026-11-23..2026-11-23
    lakeformation                   8      4             4         218,479         19  2026-10-23..2026-11-15
    sts                             8      5             3         144,888         14  2026-10-23..2026-11-23
    redshift-serverless             6      2             4          58,924          4  2026-10-25..2026-11-16
    bedrock                         1      1             0          46,943          2  2026-11-23..2026-11-23
    secretsmanager                  8      0             8               0          0  -..-

  === sandbox  (every endpoint created 2026-09-01..2026-11-30; CloudWatch AWS/PrivateLinkEndpoints, daily sums)
    service                  sittings w/conn no-datapoints           bytes  new conns  used in sittings of
    ssmmessages                    33     12            21   3,573,709,836        184  2026-09-11..2026-11-21
    datazone                       33     29             4      77,261,399      3,308  2026-09-07..2026-11-24
    ssm                            33     27             6      24,549,771      2,046  2026-09-07..2026-11-24
    sagemaker.api                  33     28             5      13,917,063        766  2026-09-07..2026-11-24
    logs                           33     23            10      13,160,076        653  2026-09-09..2026-11-24
    bedrock-runtime                 9      3             6       9,059,757         47  2026-09-12..2026-11-22
    sts                            33     30             3       7,265,906        472  2026-09-07..2026-11-24
    glue                           33     24             9       7,116,608        310  2026-09-19..2026-11-24
    airflow-serverless              8      6             2       5,629,904        264  2026-10-26..2026-11-22
    kms                            33     14            19       4,584,183        410  2026-09-19..2026-11-22
    athena                         33     22            11       2,281,449        131  2026-09-19..2026-11-24
    ec2messages                    33     12            21       1,762,300        143  2026-09-11..2026-11-21
    bedrock                         9      5             4       1,735,095         29  2026-09-12..2026-11-22
    redshift-serverless             6      5             1         710,484         57  2026-10-10..2026-11-24
    sagemaker.mlflow                2      2             0         698,440         16  2026-11-21..2026-11-22
    lakeformation                  33      2            31          86,899          8  2026-09-19..2026-11-14
    s3tables                       33      1            32          72,948          6  2026-09-19..2026-09-19
    ec2                            33      1            32          56,630          4  2026-09-09..2026-09-09
    bedrock-agent-runtime           3      1             2          15,114          1  2026-11-22..2026-11-22
    secretsmanager                 33      1            32          12,175          1  2026-11-22..2026-11-22
    ecr.api                        33      0            33               0          0  -..-
    sagemaker.studio               33      0            33               0          0  -..-
    ecr.dkr                        33      0            33               0          0  -..-
    sagemaker.runtime              33      0            33               0          0  -..-
    bedrock-agent                   3      0             3               0          0  -..-

  === staging  (every endpoint created 2026-09-01..2026-11-30; CloudWatch AWS/PrivateLinkEndpoints, daily sums)
    service                  sittings w/conn no-datapoints           bytes  new conns  used in sittings of
    logs                           12     12             0       7,524,347        391  2026-10-19..2026-11-23
    kms                            12     12             0       2,933,991        264  2026-10-19..2026-11-23
    glue                           12     12             0       2,869,160         88  2026-10-19..2026-11-23
    sagemaker.api                  12     12             0       2,778,180         79  2026-10-19..2026-11-23
    datazone                        6      5             1       1,244,175         10  2026-10-19..2026-11-23
    bedrock-runtime                 1      1             0         291,164          2  2026-11-23..2026-11-23
    sts                            12      5             7         134,383         13  2026-10-19..2026-11-23
    athena                          4      1             3         123,852          4  2026-11-23..2026-11-23
    lakeformation                  12      5             7         119,637         11  2026-10-24..2026-11-15
    bedrock                         1      1             0          30,081          1  2026-11-23..2026-11-23
    secretsmanager                 10      0            10               0          0  -..-
    ecr.api                         2      0             2               0          0  -..-
    ecr.dkr                         2      0             2               0          0  -..-
    sagemaker.studio                2      0             2               0          0  -..-
    sagemaker.runtime               2      0             2               0          0  -..-
  ```

- **[Claude] CloudTrail's doors**:
  - Sandbox's ECR: 6,043 events, none through the account's VPC. 3,294 carried another account's
    endpoint, 2,444 of them `GetDownloadUrlForLayer` as a project role in session `SageMaker` with user
    agent `ecr.amazonaws.com`, and 2,749 none (`SUP-241`). Staging's ECR: 2,079 events, none through an
    endpoint.
  - Secrets Manager: Sandbox 1,100 events, one through the endpoint, a project role's `GetSecretValue`
    from `aws-cli/2.37.0`, refused; Staging 227, none through it.
  - S3 Tables: Sandbox 192 events, six through the endpoint, a project role's `ListTableBuckets`.
  - Lake Formation through an endpoint: Sandbox 8 of 1,398, six `ListResources` by a project role and two
    `GetDataAccess` by a project role's `GlueJobRunnerSession`; Staging 22 of 1,068 and VPC-Workloads 48 of
    Production's 1,020, each `GetDataAccess` by the job role's `GlueJobRunnerSession` (`SUP-096`).
  - `ec2`'s four connections came between 00:00 and 04:29 UTC on 2026-09-10, in the session raised at
    21:25 UTC on 2026-09-09; no `ec2.amazonaws.com` event of that window carries the endpoint, so their
    caller is unread.
  - The SSM agents in the `ssm` events' user agents: 3.3.4624.0 (2026-09), 3.3.5226.0 and 3.3.5390.0
    (2026-10), 3.3.5828.0 (2026-11).
- **[Claude] The flow logs**: `ec2messages` carries about four records, 17 to 23 KB, per host at each
  agent's start, and nothing after (`SUP-496`).
- **[Claude] The hours**: the endpoints decision due 7 (a) removes or groups held 1,750 of the period's
  5,783 endpoint-hours, 17.50 USD.

### The change and the plans, 2026-12-03

- **[Claude] `vpc-egress-v0.20.0`**: the core without `ecr.api` and `ecr.dkr`, and the groups
  `sagemaker-runtime` and `s3tables`. `sandbox/egress` was planned against the local module first, then
  the module committed alone and tagged at `72dd818e`, the tag read on `origin` before the callers'
  commit.
- **[Claude] The callers**: `sandbox/egress` on the tag, without `sagemaker.studio`, `ec2`,
  `secretsmanager`, `sagemaker.runtime` and `s3tables`, and with `sagemaker.aws` off the DNS Firewall's
  list; `production/egress`'s core overridden without `athena` and `lakeformation`; `staging/egress` and
  `production/workloads-egress` without `secretsmanager`, on `v0.17.0`.
- **[Claude] The plans**, each slice down, saved outside the repository:

  | Slice | Plan | Interface endpoints |
  |---|---|---|
  | `sandbox/egress`, no group | 20 to add, against the local module and again against the tag at 00:52 UTC | 11: `athena`, `datazone`, `ec2messages`, `glue`, `kms`, `lakeformation`, `logs`, `sagemaker.api`, `ssm`, `ssmmessages`, `sts` |
  | `sandbox/egress`, every group | 36 to add, against the local module | 27, the DNS Firewall's coverage precondition passing |
  | `staging/egress` | 17 to add | 8: `athena`, `datazone`, `glue`, `kms`, `lakeformation`, `logs`, `sagemaker.api`, `sts` |
  | `production/egress` | 10 to add | 10: `ec2messages`, `ecr.api`, `ecr.dkr`, `glue`, `kms`, `logs`, `secretsmanager`, `ssm`, `ssmmessages`, `sts` |
  | `production/workloads-egress` | 17 to add | 8, Staging's set |

- **[Claude] The bypass lists**: `sandbox/egress`'s `no_proxy_all_groups` reads 60 names,
  `9593e5bfb3694beb`, in both plans: `vpc-egress-v0.19.0`'s 73 less the 13 of `ecr.api`, `ecr.dkr`,
  `sagemaker.studio`, `ec2` and `secretsmanager`. `production/egress`'s loses
  `athena.<region>.amazonaws.com`, `athena.<region>.api.aws`, `lakeformation.<region>.amazonaws.com` and
  `lakeformation.<region>.api.aws`, which `production/tooling/`'s literal keeps.
- **[Claude] The instruments**: `./aws/sandbox-ml.py` `ML-9` reads `sagemaker.runtime` as the
  `sagemaker-runtime` group, a note when it is absent; `./aws/remote-ide.py` `RI-1` reads `sts`, `ssm`,
  `ssmmessages`, `sagemaker.api` and `datazone`. `make check` and `./scripts/check-aws-supplement.py` pass
  on the branch synced with `main` at `73563b33`. `DE-3`, `DE-5` and `GM-4` read red in a Sandbox session
  until the house image's next release carries the 60, and `SC-11` in a GitLab session until the literal
  drops the four (`docs/AWS_STATE.md`).

## 2026-12-03 — Step 11.3.2's negative control in Staging: the bucket deny refuses a persona

*Claude's sitting, on the user's instruction in chat, *"Sim, vamos testar"*, answering a question that named
the test, the Deployment Manager User, Staging and `DeploymentManagerAccess`. The positive control ran as
`awsds-infra-staging` (the infrastructure user with `InfrastructureAccess`), the refused read as
`awsds-deploy-staging` (the Deployment Manager User with `DeploymentManagerAccess`). The user signed in to
its sso-session, `awsds-deploy`, at 19:19 UTC; a first attempt had left no token in the cache. Nothing was
written to AWS. The output below is verbatim except for two substitutions: the account id becomes
`<Staging Account>`, and the user's e-mail inside the ARN becomes `<deployment manager user>`.*

- **[Claude] The bucket policy**, read at 19:07:56 UTC: `DenyInsecureTransport`, on `aws:SecureTransport`
  `false`, and `DenyObjectsToAllButTheStateRoles`, a deny on `s3:PutObject*`, `s3:GetObject*` and
  `s3:DeleteObject*` to every `aws:PrincipalArn` outside the three role patterns.
- **[Claude] The positive control**, at 19:08:05 UTC: `get-object` of `staging/egress/terraform.tfstate` to
  `/dev/null` as the infrastructure user, exit 0, 1506 bytes, `aws:kms` under `3ab33a00-…`, the target of
  `alias/aws/s3`.
- **[Claude] The refused read**, at 19:19:25 UTC, `get-caller-identity` having named
  `AWSReservedSSO_DeploymentManagerAccess_284ceedc4ee6111b` two seconds before; exit 254, nothing written:

  ```
  aws s3api get-object --bucket awsds-staging-tfstate --key staging/egress/terraform.tfstate /dev/null --profile awsds-deploy-staging

  aws: [ERROR]: An error occurred (AccessDenied) when calling the GetObject operation: User: arn:aws:sts::<Staging Account>:assumed-role/AWSReservedSSO_DeploymentManagerAccess_284ceedc4ee6111b/<deployment manager user> is not authorized to perform: s3:GetObject on resource: "arn:aws:s3:::awsds-staging-tfstate/staging/egress/terraform.tfstate" with an explicit deny in a resource-based policy
  ```

- **[Claude] The attribution**: the refusing statement is `DenyObjectsToAllButTheStateRoles`, since
  `DenyInsecureTransport` let the infrastructure user's read through over the same CLI. The persona also
  carries `DenyTerraformStateAccess`, `s3:*` on `awsds-*-tfstate` and its objects, in the inline fragment
  the six persona sets share (`terraform-live/identity/sso/policies-shared.tf`), so two policy types denied
  the call. IAM's troubleshooting page says the message then names one of them, without saying which; S3
  named the resource-based policy (`SUP-497`). An identity-based wording would have left the bucket's deny
  unproven (Lesson 20).
- **[Claude] Not measured**: the same statement in Identity and Data Governance, which `BK-8` reads and no
  call attempted; the deploy role's read, owed to R3's Staging leg before Sandbox's and Production's 11.3.2.

## 2026-12-03 — Decision due 7's bypass literals: the house image's and GitLab's

*Claude's sitting with nothing up, on the brief of the session that coded decision due 7 (pull request
#427). Reads and plans only, as `awsds-infra-sandbox-1` and `awsds-infra-prod` (the infrastructure user
with `InfrastructureAccess`), Terraform 1.17.2, from `claude/laughing-neumann-fb4940` at `625e4e1f`;
nothing applied. The `awsds` token left the SSO cache at 19:17 UTC, by no command of this session, and the
user signed in again before 19:32 UTC, the new token's `expiresAt` 20:31:59 UTC. Written after pull request
#430's entry, the branch synced with `origin/main` at `5abd299a`.*

- **[Claude] The house image's literal**: `gitlab/awsds/dev-env/dev-env/Dockerfile` §7's `NO_PROXY_LIST`
  from the 73 names of `vpc-egress-v0.19.0` (`61f1e1646df12c14`) to the 60 of `sandbox/egress`'s
  `no_proxy_all_groups` (`9593e5bfb3694beb`), `sg-proxy.md`'s export literal. The 13 names out are those
  of `ecr.api`, `ecr.dkr`, `sagemaker.studio`, `ec2` and `secretsmanager`, and none came in. The edit is a
  proposal for GitLab's `awsds/dev-env` (`gitlab/README.md`, *Changing a recipe*).
- **[Claude] GitLab's bypass literal**: `production/tooling/`'s `no_proxy_literal_regionless` from 56 names
  (`0f80372bf880bb16` with the region filled in) to 52 (`9d65cde658cfdf84`), without
  `athena.<region>.amazonaws.com`, `athena.<region>.api.aws`, `lakeformation.<region>.amazonaws.com` and
  `lakeformation.<region>.api.aws`.
- **[Claude] The readings**:
  - `./scripts/check-gitlab-mirror.py --plan` from 19:32:30 to 19:32:49 UTC, `sandbox/egress` down: `GM-1`
    to `GM-8` pass, `GM-4` *"60 names, sha256 9593e5bfb3694beb on both sides"*.
  - `production/egress`'s plan from 19:33:06 to 19:33:21 UTC, the slice down: *"Plan: 10 to add, 0 to
    change, 0 to destroy."* Its `no_proxy_all_groups` is 52 entries, `9d65cde658cfdf84`, the literal's
    string.
  - `production/tooling/`'s plan with the SAML var-file from 19:33:37 to 19:33:59 UTC: *"Plan: 0 to add, 1
    to change, 0 to destroy."*, `aws_s3_object.gitlab_rb` in place on `content` and `version_id`. Of the
    object's 103 lines, `no_proxy` and `NO_PROXY` in the four env blocks change, 56 entries to 52, and the
    SAML block does not.
- **[Claude] Owed at R3's GitLab sitting** (pull request #431), each act on the user's word naming it: the
  merge request on `awsds/dev-env` and the release (`dev-env.md` §B), the blueprint pin and each project
  owner's *Update project*, `production/tooling/`'s apply from `main` after `make gitlab-up` has applied
  `production/egress`, `sudo awsds-gitlab-refresh`, and `DE-3`, `DE-5`, `GM-4` and `SC-11` read. Until
  then `DE-5` and `SC-11`'s deployed-list row read red (`docs/AWS_STATE.md`).

## 2026-12-03 — R3's GitLab sitting: decision due 7's acts, 2.4, 11.1's hub half, 11.2.2 and 11.3.2

*Claude's sitting with the environment up, each act on the user's words in this session's chat naming it:
*"Autorizo os quatro"*, before the environment rose, for the backup by hand, `production/tooling/`'s apply and
`awsds-gitlab-refresh`; *"provocação de recusas; MR e merge do dev-env; tag do dev-env; release-gate do
dev-env; apply do pin"*; and *"Autorizo applies do 11.3.2 em Sandbox e Production; applies de staging/data e
production/data; cópia dos 1.578 objetos do awsds-prod-gitlab-objects para a chave do registry; set-alarm-state
do 2.4"*. The user raised the hub, GitLab with `BUILD=1` and the tunnel, pushed the mirror, raised
`staging/egress` and `production/workloads-egress` with `GROUPS=bedrock-base`, and signed in. As the
infrastructure user with `InfrastructureAccess` (`awsds-infra-prod`, `-staging`, `-sandbox-1` and `-data`),
Terraform 1.17.2, each apply from `claude/goofy-swanson-a8fd99`, whose Terraform is `origin/main`'s
(`903eec8a`) but for the pin below (Lesson 79). GitLab's API was called from the user's signed-in tab. The
two other Desktop sessions were told before the 11.3.2 applies. Times UTC. The application releases of the
same sitting are in Stage 17's log.*

- **[Claude] The environment** at 22:03: `make status` read the hub, `production/egress` (10 endpoints),
  `tooling/` and `runners/` with the build runner up, 0.4475 USD/h passive; the runners on
  `ami-0fd83bac0b1385118`; GitLab's sign-in page 200.
- **[Claude] 11.1's hub half**: `/awsds/prod/proxy`, with no `kmsKeyId`, retention 365 and `storedBytes`
  5,698,184, took new events from 21:59:31 on `i-071bcc561f75b51d7/access`. No read returned an event written
  before the apply of 2026-12-02 23:31: `filter-log-events` from 2026-11-21 23:00 to 2026-12-02 23:31, and
  `get-log-events --start-from-head` on `i-071bcc561f75b51d7/access` (first event declared 2026-11-21 23:54)
  and `i-0d42d0393c39eefdb/access` (2026-09-18 to 2026-11-21), each exit code 0 with no older event.
  CloudTrail holds no call on the old key `aad4b356-d1bf-44ae-add8-b5f0c99c911b` after `ScheduleKeyDeletion`
  (2026-12-02 23:31:28) but AWS Config's `DescribeKey` at 23:33:24: no `Decrypt` was attempted. 11.1's
  sentence that those events stay readable until the window ends does not hold (`SUP-498`).
- **[Claude] A backup by hand**: `gitlab-backup create STRATEGY=copy` over SSM, 22:05:39 to 22:06:34,
  `1796335573_2026_12_03_19.4.2_gitlab_backup.tar`, 22,876,160 bytes, in the bucket at 22:06:24 under the
  registry key.
- **[Claude] Decision due 7, GitLab's literal**: `production/tooling/` planned at 22:05 with the SAML var-file,
  *"0 to add, 1 to change"* on `gitlab_rb` alone (the eight literals from 56 names to 52); applied 22:06:41
  to 22:06:52, *"1 changed"*. `sudo awsds-gitlab-refresh` over SSM, 22:07:12 to 22:07:45: *"gitlab
  Reconfigured!"*, exit 0; the API answered 502 until about 22:12. `./aws/supplychain.py` at 22:10: `SC-11`'s
  six rows pass (GitLab's list 52 = `no_proxy_all_groups`, deployed 52 at `9d65cde658cfdf84`, the three
  runners 32 = `no_proxy`), `SC-13` passes on the new backup.
- **[Claude] 2.4, the refusal class, provoked**: 60 `CONNECT`s from the laptop through the proxy to
  `10.255.255.254:443`, 22:20:13 to 22:20:41, each answered 403. `awsds-prod-proxy-refusals` (`AWSDS/Proxy`
  `Refused`, Sum over 3,600 s, threshold 50) went to `ALARM` at 22:21:04.329 on *"1 datapoint [63.0
  (03/12/26 21:21:00)]"*, and its action on `awsds-prod-alerts` ran at 22:21:04.382. The three other refusals
  of the hour were `GET http://10.31.0.1/` from `10.30.0.117`, `10.30.53.139` and `10.30.48.68`, one per runner
  boot.
- **[Claude] 2.4, the other classes**, each alarm read first with SNS actions alone: `set-alarm-state` to
  `ALARM` on `awsds-prod-gitlab-status-check` (23:04:35.934), `awsds-prod-quota-vpcs-per-region` (23:04:36.925),
  `awsds-prod-warehouse-compute-capacity` (23:04:38.022) and `awsds-sandbox-quota-interface-endpoints-per-vpc`
  (23:04:39.267), each followed within 0.1 s by *"Successfully executed action"* on `awsds-prod-alerts` or
  `awsds-sandbox-alerts`, and each back at `OK` by 23:05:41 at its next evaluation.
- **[user] 2.4's e-mails**, in chat at 23:41: *"Recebi os emails de notificação da aws com os alarmes"*. Each
  class has fired once and reached the subscriptions, so 2.4 is done.
- **[Claude] Decision due 7, the house image** (`dev-env.md` §B):
  - Merge request !18 on `awsds/dev-env` from `noproxy-60-names` (`1999145c`): `dev-env/Dockerfile`'s
    `NO_PROXY_LIST` at the 60 names and the `uv.lock` of `4c778e34` (`mlflow`, `mlflow-skinny` and
    `mlflow-tracing` 3.18.0). Pipeline #154 `success` in 112 s (`pip-audit` *"454 of 454 pinned package(s)
    audited, 0 blocking"*); merged at 22:23:00 as `57140032`.
  - Tag `default-v0.11.0` on `57140032` at 22:23, the tags read first (the last `default-v0.10.1`). Pipeline
    #156: `build-images` 22:25:08 to 22:43:52 (1,124 s) pushed `awsds-prod-ecr-base:default-v0.11.0-57140032`
    (3,754,752,600 bytes, `sha256:f118b147…58f0`) and `awsds-prod-ecr-dev-env:default-v0.11.0-57140032`
    (6,688,880,994 bytes, `sha256:869c6d6a…7ea3`). The manifests: *"no_proxy entries: 60"*, sha256
    `9593e5bfb3694beb`; `aws-smus-cicd-cli 1.0.9`; Python 3.12.14, uv 0.12.17, Julia 1.12.7, R 4.5.3, rustc
    1.98.0; 454 packages in `/opt/awsds/venv`, 621 in conda; `trust.txt` 200 on curl, urllib and requests.
    `scan-base` and `scan-dev-env` failed under `allow_failure` with `SUP-437`'s wording.
  - `release-gate` played at 22:46:06. `register`: *"awsds-sandbox-dev-env version 13: CREATED, alias
    0.11.0"*, created 22:47:36 on `awsds-prod-ecr-dev-env@sha256:869c6d6a…7ea3`. `retire` 22:56:11 to 22:56:49,
    versions 13, 12 and 11 kept.
  - The pin: `data-governance/governance/`'s `sandbox_dev_env_version` 12 to 13 (commit `2a85a3e8`), planned at
    22:48 *"0 to add, 1 to change"* on `awscc_datazone_project_profile.this["experimentation"]`, applied 22:49:27
    to 22:49:46, re-planned `No changes`.
  - The copy: `./scripts/gitlab-mirror.py awsds/dev-env` at 22:55 found the 14 files of `57140032` already in
    the repository; `gitlab/mirror.json` moves alone.
- **[Claude] 11.2.2, GitLab's objects under the registry key**: the copy of each current object read under the
  GitLab key onto itself with `--ssekms-key-id` the registry key and `--bucket-key-enabled`, `config/` and
  `pki/` excepted. The first pass, 23:04:48 to about 23:11, listed 1,541 objects (GitLab had expired and
  written artifacts since 2026-12-02's 1,578): 1,056 copied, 122 written after 11.2.1 already under the
  registry key, 2 `pages/` deployments gone before their `head-object` (404), and 357 refused *"NoSuchKey"*,
  every one an `artifacts/…/@final/…` key, the source encoded twice (`SUP-499`). One refused key was then
  copied with the source passed raw, and the second pass, 23:12:55 to 23:17:21, copied the other 356 with no
  failure. After it, every current object of `awsds-prod-gitlab-objects` reads the registry key
  `13ca81ec-04a3-4884-86e8-958fb027a0b9` with the bucket key on: 1,535 under `artifacts/`, `pages/` and
  `uploads/`, and `config/gitlab.rb` with the three `pki/` certificates since 11.2.1. In
  `awsds-prod-gitlab-backup` the six backups of 2026-11-10 to 2026-11-23 keep the GitLab key until they
  expire, the last on 2026-12-23; the new one reads the registry key. The data volume's move is owed.
- **[Claude] 11.3.2, the Staging deploy role's state read** in R3's Staging leg: CloudTrail's `Decrypt` events in
  Staging from 22:35 hold `awsds-deploy-staging` through `fas.s3.amazonaws.com` on Staging's `aws/s3`
  (`3ab33a00-619b-4c6e-8625-8ef9aebef610`), encryption context `awsds-staging-tfstate`, at 22:42:59, 22:43:26
  and 22:43:59, no error: the Staging legs' jobs, from 22:42:50, reading the state under `aws/s3`.
- **[Claude] 11.3.2 in Sandbox**: `sandbox/bootstrap/` planned at 23:07, *"Plan: 0 to add, 2 to change, 0 to
  destroy."* (`kms_master_key_id` from `8d629e4a-…` to `alias/aws/s3`, the policy gaining
  `DenyObjectsToAllButTheStateRoles`), applied 23:07:44 to 23:07:54, *"Resources: 0 added, 2 changed, 0
  destroyed."* The rewrite, 23:08:03 to 23:08:48, no `.tflock` present: 19 current objects, 820,006 bytes,
  each copied under `aws/s3`'s `4abcdfd6-ff3b-48ce-a95d-5f8a8e5b8942`, the bootstrap's own state among them.
  The readings: `head-object` on the 19, `aws:kms` under `4abcdfd6-…` with the bucket key on;
  `get-bucket-encryption` `alias/aws/s3` as sent; `get-bucket-policy` `DenyInsecureTransport` and
  `DenyObjectsToAllButTheStateRoles`; the bootstrap re-planned `No changes` at 23:09; `./aws/tf-backends.py` at
  23:09:49, `BK-2` and `BK-8` pass on the Sandbox, Data Governance, Identity and Staging buckets and stay notes
  on Production's, *"0 check(s) FAILED"*.
- **[Claude] 11.3.2 in Production**, after both applications' Production legs had ended at 23:36:01: the
  bucket's readers read first, `awsds-prod-runner` and `awsds-prod-runner-test` naming no `tfstate` in their
  policies, so the deny's three patterns leave out no reader. `production/bootstrap/` planned at 23:19, *"Plan:
  0 to add, 2 to change, 0 to destroy."* (`kms_master_key_id` from `1b5ddc35-…` to `alias/aws/s3`, the policy
  gaining `DenyObjectsToAllButTheStateRoles`), applied 23:36:11 to 23:36:22, *"Resources: 0 added, 2 changed, 0
  destroyed."* The rewrite, 23:36:25 to 23:37:17, no `.tflock` present: 23 current objects, 2,012,542 bytes, 22
  copied under `aws/s3`'s `45fbf4c2-e19a-4c9d-9cc9-e0aba0399cee` and `production/pki/terraform.tfstate` left
  under D36's key `88132f6d-…`. The readings: `head-object` on the 22, `aws:kms` under `45fbf4c2-…` with the
  bucket key on, and `pki/`'s under `88132f6d-…`; `get-bucket-encryption` `alias/aws/s3`; the policy's two Sids;
  the bootstrap re-planned `No changes` at 23:38; `./aws/tf-backends.py` at 23:38:26, `BK-2` and `BK-8` pass on
  the five state buckets, *"0 check(s) FAILED"*. Every account's state is under `aws/s3`, and 11.3.3 is next.
- **[Claude] Decision due 5 in the targets**: `staging/data/` and `production/data/`, applied from 23:44:04 to
  23:44:37 from this branch, *"0 added, 2 changed"* each, one change the data key's `enable_key_rotation`
  from true to false. `get-key-rotation-status` reads `False` on `alias/awsds-staging-data` (`74f5ebbc-…`)
  and `alias/awsds-prod-data` (`0415a6f0-…`). The other change, `models/` out of the outputs bucket's
  policy, is Stage 17's 9.11 (its log).
## 2026-12-04 — R3's GitLab sitting past midnight: the data volume's move, GitLab's RTO, 11.2.3, the final backup and *Update project*

*The same sitting, continued from 23:53 on 2026-12-03, each act on the user's words in this session's chat
naming it: *"Autorizado:"* with "troca de volume do GitLab", "11.2.3" and "backup final", and *"Autorizo tb
update project nos seis projetos de sandbox"*. The user signed in again at 00:08. As the infrastructure user
with `InfrastructureAccess` (`awsds-infra-prod` and `-data`), each apply from `claude/goofy-swanson-a8fd99`.
Times UTC; those from 23:53 to 23:59:07 fall on 2026-12-03.*

- **[Claude] 11.2.2, the data volume's move** ([`gitlab.md`](../plan/runbooks/gitlab.md) §B, 5.3's path), the five
  peer sessions told at 23:53:
  - The backup by hand: `gitlab-backup create STRATEGY=copy` over SSM, sent 23:54:17, *"Backup
    1796342090_2026_12_03_19.4.2 is done."* at 23:54:59, in `awsds-prod-gitlab-backup` at 23:55:00, 24,944,640
    bytes, under the registry key with the bucket key on. `./aws/supplychain.py`: `SC-13` pass, *"made by
    19.4.2, equal to gitlab_ce_version"*.
  - The runners: `make down ENV=production ONLY=runners AUTO=1`, 23:56:24 to 23:57:42, *"Destroy complete!
    Resources: 13 destroyed."*
  - The code: commit `f1fb8ace`, `aws_ebs_volume.data`'s `kms_key_id` on `gitlab_buckets_key_arn`.
  - The destroy, from the branch with the SAML var-file: planned 23:58:34, *"Plan: 0 to add, 0 to change, 17 to
    destroy."*; applied 23:59:07 to 00:00:12, *"Resources: 0 added, 0 changed, 17 destroyed."*
  - The re-apply: planned 00:00:16, *"Plan: 17 to add, 0 to change, 0 to destroy."*, the volume's `kms_key_id`
    the registry key `13ca81ec-…`; applied 00:00:41 to 00:01:39, *"Resources: 17 added, 0 changed, 0
    destroyed."*: the volume `vol-01a08b82688a8de11`, 20 GiB, and the host `i-0ba2791f80562e7c9`. The boot log
    read *"=== awsds gitlab first boot done: 2026-12-04T00:10:19+00:00 ==="*.
  - The restore's prompts, read in 19.4.2's source on the host at 00:06: the database wipe asks `unless force`
    (`lib/backup/targets/database.rb`), `authorized_keys`'s rebuild `unless ENV['force'] == 'yes'`
    (`lib/tasks/gitlab/shell.rake`), and `lib/backup/options.rb` reads `FORCE` or `force`;
    `GITLAB_ASSUME_YES` answers `ask_to_continue` alone (`lib/gitlab/task_helpers.rb`). SSM Run Command has no
    terminal, so the restore ran with `force=yes`.
  - The restore over SSM: the archive copied at 00:10:40, `puma` and `sidekiq` stopped by 00:10:49, `gitlab-backup
    restore BACKUP=1796342090_2026_12_03_19.4.2 force=yes` from 00:10:49 to 00:12:10, exit 0, *"Restore task is
    done."*, with nine Gitaly warnings *"unable to reset refs … repository not found"*, one per repository the
    new Gitaly did not hold before its bundle. `gitlab-ctl reconfigure` to 00:12:57, *"gitlab Reconfigured!"*
    (1/779 resources in 25 s), `gitlab-ctl restart` at 00:13:15.
  - The sign-in page from the laptop over the tunnel: 502 from 00:13:34, 200 at 00:14:22.
  - The checks: `gitlab-rake gitlab:check SANITIZE=true` 00:14:42 to 00:15:49, exit 0, 28 checks `yes` or `OK`
    and *"Database contains orphaned GroupMembers? ... no"*; `gitlab-rake gitlab:doctor:secrets` exit 0 at
    00:16:35, every model *"failures: 0"*, *"Done!"*.
  - The content, `gitlab-rails runner` at 00:18:44: `awsds/dev-env` `main` at `bc19811f` (!19's merge of 23:49:03)
    with `default-v0.11.0`, 10 tags, 19 merge requests; `awsds/app-genai` `main` at `be79066d` with `v0.1.1`;
    `awsds/app-etl` `main` at `6c4ab636` with `v0.7.1`, 22 tags; 9 projects, 6 users, 3 runners, 164 pipelines.
  - The RTO (8.4): 15 min 15 s from the destroy's start (23:59:07) to the restored sign-in page (00:14:22). The
    destroy 1 min 05 s, the re-apply 58 s, the first boot 8 min 40 s after it, the restore 1 min 21 s,
    the reconfigure 29 s, the page's 200 1 min 07 s after the restart. Stage 7's rehearsal read 24 min 16 s on
    2026-10-26 (its verification v).
- **[Claude] 11.2.3, the GitLab key leaves**, on the user's *"11.2.3"*, the leftovers under it given up: the six
  backups of 2026-11-10 to 2026-11-23, which expire by 2026-12-23, and both buckets' noncurrent versions.
  - The code: commit `1272783b`, `UseTheBucketKeys` without `gitlab_key_arn` in `tooling/`, and `module
    "gitlab_key"` and its output out of `foundation/`.
  - `production/tooling/` planned at 00:19:47, *"Plan: 0 to add, 1 to change, 0 to destroy."*, the role policy
    losing `2c488419-…`; applied 00:20:20 to 00:20:30, *"Resources: 0 added, 1 changed, 0 destroyed."*
  - Read before `foundation/`: the key held no grant, and no log group and no volume named it.
    `production/foundation/` planned with the alerts var-file, *"Plan: 0 to add, 0 to change, 2 to destroy."*,
    the key (`deletion_window_in_days` 30) and its alias, the output `gitlab_key_arn` removed; applied 00:21:16
    to 00:21:28, *"Resources: 0 added, 0 changed, 2 destroyed."* `describe-key`: `PendingDeletion`, deleted on
    2027-01-03 00:21:26 UTC; `alias/awsds-prod-gitlab` gone. Both slices re-planned `No changes` at 00:22.
  - DLM's snapshots of the old volume, re-read at 00:22:31: seven of `vol-0f6fa0f0ae07f7064` under the GitLab
    key, 2026-11-27 to 2026-12-03, 20 GiB each. The account owned no AMI and no Recycle Bin rule for EBS
    snapshots, so the deletion is final. `ec2 delete-snapshot` from 00:22:34 to 00:22:42, seven `rc=0`; the
    account then owned no snapshot. The new volume's first comes at DLM's next daily run.
- **[Claude] The final backup by hand**, on the user's *"backup final"*: `gitlab-backup create STRATEGY=copy` over
  SSM, 00:22:54 to 00:23:38, *"Backup 1796343806_2026_12_04_19.4.2 is done."*, uploaded at 00:23:36 *"done
  (encrypted with aws:kms)"*, 24,944,640 bytes under the registry key with the bucket key on. `SC-13` pass on
  it, *"0 check(s) FAILED"*.
- **[user] Decision due 7's *Update project* in the six Sandbox projects**, reported in the chat of the session
  "Oportunidades de antecipação do plano" as *"Disparei update nos seis projetos."* Data Governance's trail
  holds six `UpdateProject` through `awsds-data-studio-domain-execution`, the portal's role, from 00:06:58 to
  00:07:56, none refused.
- **[Claude] *Update project* pressed again in the six**, on *"Autorizo tb update project nos seis projetos de
  sandbox"*, in the user's signed-in portal tab, before the user's report reached this session: from 00:25:50
  (`app-genai-dev`) to 00:27:20 (`test-experimentation`). `eighth-experimentation`'s first update was still
  running, `UPDATING` since 00:07:19, and DataZone accepted the second at 00:27:15. Five projects read
  `ACTIVE`, deployment `SUCCESSFUL`, from 00:27:52 to 00:30:22. `eighth-experimentation` read `UPDATE_FAILED`,
  `FAILED_DEPLOYMENT`, at 00:31:19: its `AmazonBedrockFlow` environment `5er1gtql9ewbgw` (Stage 17's flow app,
  created 2026-11-22) `UPDATE_FAILED` at 00:30:52, *"Stack creation failed with Parameters:
  [flowDefinitionS3KeyName, flowDefinitionS3BucketName] must have values (Service: CloudFormation, Status
  Code: 400 …)"*. Its stack `DataZone-Env-5er1gtql9ewbgw` stands `UPDATE_COMPLETE` from 2026-11-22 04:30:24,
  and the project's nine other environments read `ACTIVE`. Sandbox's trail, read at 00:37: the first round's
  `UpdateStack` calls, 00:07:29 to 00:15:49, refused none but *"No updates are to be performed."*, and the
  second's on that stack was refused at 00:30:42 (`SUP-500`).
- **[Claude] `US-13`**, `./aws/studio.py awsds-infra-data awsds-infra-sandbox-1` at 00:31: the pin and the six
  blueprint domains read `awsds-sandbox-dev-env` v13 for JupyterLab and Code Editor, *"0 check(s) FAILED"*;
  the row of projects lists five `ACTIVE`, `eighth-experimentation` left out.

## 2026-12-04 — Step 11 read back, the proxy log's old events given up, and 11.3.3: the state keys scheduled for deletion

*Claude in the session "Redução de chaves KMS", branch `claude/kms-keys-reduction-a4c5ce` (pull request #455), as
the infrastructure user with `InfrastructureAccess` through the five `awsds-infra-*` profiles. Times UTC.*

- **[Claude] Step 11 read back** at about 15:00, before 11.3.3: 11.1, 11.2.1 to 11.2.3, 11.3.1, 11.3.2 and 11.4 as
  the stage file records them, 11.3.3 owed. Cost Explorer's daily `us-west-2-KMS-Keys` line: Production 0.2333
  USD on 2026-11-29 and 30, 0.2258 on 2026-12-01 and 02, 0.1935 on 2026-12-03; Data Governance 0.1, then 0.0968
  on 2026-12-01, 0.0941 on 2026-12-02 and 0.0645 on 2026-12-03. A key pending deletion bills nothing.
- **[Claude] The worktree condition**: three worktrees lack pull request #421 and hold no live session,
  `agent-a8b3c0b11855e748a` (12 initialised slices, last commit 2026-11-17), `stage-17-log-reads-c5d8e8` and
  `stage-17-passo-0` (none initialised). Every other worktree holds #421. Slices initialised before 2026-12-02
  still cache the old `kms_key_id`, 28 of them in the project folder; `scripts/slices.py` re-initialises
  them with `-reconfigure`, and a bare `terraform` does not.
- **[user] The proxy log's events written before 11.1 given up**, answering this session's report that a
  `CancelKeyDeletion` on `aad4b356-…` was the user's to decide (`SUP-498`): *"podemos excluir os logs antigos,
  se esse for o problema. Não preciso recuperar esta informação."* No cancellation: the key is deleted on
  2027-01-01 23:31:28 UTC. Nothing is deleted by hand either: `/awsds/prod/proxy` keeps a 365-day retention,
  which expires the old events, and held 5,806,583 stored bytes at 15:57, old and new together.
- **[Claude] The code**, 11.3.3's [Claude] half: commit `bfb015e3`, `deploy-role` without `UseTheStateKey` and
  its alias lookup, tagged `deploy-role-v0.6.0` and pushed before the callers (Recipe B); commit `40bfafd0`,
  the four callers on the tag, `deploy-anchors.tf` without `DecryptTheRegistryState`, the five bootstraps
  without the key, the alias and the outputs `state_kms_key_arn` and `state_kms_alias`, and the comments and
  instruments that named the key, `./aws/tf-backends.py`'s `BK-2` and `BK-8` failing any key but `aws/s3`.
- **[Claude] The plans**, saved outside the repository: `staging/foundation/` *"Plan: 0 to add, 1 to change,
  0 to destroy."*, `UseTheStateKey` out of `awsds-deploy-staging:state`; `production/foundation/` 2 to change,
  the same out of `awsds-deploy-prod:state` and `DecryptTheRegistryState` out of
  `awsds-prod-runner-deploy:registry-state`; `sandbox/foundation/` and `sandbox/workflows/` *"No changes."*,
  so neither was applied; each bootstrap *"Plan: 0 to add, 0 to change, 2 to destroy."*, the key and its
  alias. The nine peer sessions were told before the first apply.
- **[Claude] The callers' applies**: `staging/foundation/` at 15:38:06, *"Apply complete! Resources: 0 added, 1
  changed, 0 destroyed."*, re-planned `No changes`. The auto-mode classifier refused `production/foundation/`'s
  (*Destructive or Unwanted Actions*). **[user]** *"Autorizo agora"*, answering a question that named
  `production/foundation/`, the five bootstraps, the branch and the keys' deletion. `production/foundation/`
  at 15:45:12, *"0 added, 2 changed, 0 destroyed"*, re-planned `No changes`.
- **[Claude] The bootstraps**, each after a sweep of its bucket's current objects by `head-object`, no `.tflock`
  in any: Staging swept at 15:46:03, 9 objects under `aws/s3` `3ab33a00-…`, applied 15:46:12; Identity 15:46:25,
  3 under `6ac0fc08-…`, applied 15:46:33; Data Governance 15:46:41, 4 under `de72e02d-…`, applied 15:46:50;
  Sandbox 15:47:13, 19 under `4abcdfd6-…`, applied 15:47:22; Production 15:47:55, 22 under `45fbf4c2-…` and
  `production/pki/terraform.tfstate` under D36's `88132f6d-…`, applied 15:48:04. Each *"Apply complete!
  Resources: 0 added, 0 changed, 2 destroyed."*
- **[Claude] The readings**: `describe-key` reads `PendingDeletion` on the five, deleted on 2027-01-03, Staging's
  `dcdb325b-…` at 15:46:11, Identity's `c1e4329c-…` at 15:46:33, Data Governance's `b769c567-…` at 15:46:49,
  Sandbox's `8d629e4a-…` at 15:47:21 and Production's `1b5ddc35-…` at 15:48:04. `list-aliases` holds no
  `tfstate` alias but `alias/awsds-prod-tfstate-pki`. Each bootstrap's own state reads `aws:kms` under its
  account's `aws/s3`, written 15:46:13 to 15:48:05, and the five re-planned `No changes`. `./aws/tf-backends.py`:
  *"0 check(s) FAILED"*, `BK-2` and `BK-8` pass on the five buckets and `BK-7` in Production; its exit 1 is
  section 6, the persona profiles signed out. The inventory: nine customer managed keys `Enabled`, each
  `KeyRotationEnabled` `False` (`awsds-data-data`, `awsds-sandbox-data` and `-project`, `awsds-staging-data` and
  `-project`, `awsds-prod-data`, `-project`, `-registry` and `-tfstate-pki`), 9.00 USD a month, and eight
  `PendingDeletion`.

## 2026-12-04 — Step 11 read after pull request #455's merge: the pending keys unused, the deploy roles' reads

*Claude in the session "Redução de chaves KMS", as the infrastructure user with `InfrastructureAccess` through
the five `awsds-infra-*` profiles; reads only. Times UTC.*

- **[Claude] The merge**: pull request #455 merged at 16:36:54 as `b3bb0dc6`. `main` at `cf20dac2` holds no
  `aws_kms_key.tfstate`, no `UseTheStateKey` and no `DecryptTheRegistryState`, and the four callers pin
  `deploy-role-v0.6.0`.
- **[Claude] The keys at 16:45:49**: nine `Enabled`, each `KeyRotationEnabled` `False`, and eight
  `PendingDeletion`; no key created since 11.3.3.
- **[Claude] The eight pending keys in CloudTrail**, each looked up by its ARN from its scheduling on: each holds
  three events, `DescribeKey`, `ScheduleKeyDeletion` and `DeleteAlias`, the scheduling apply's own, and no other
  call and no error. Nothing has asked for them since.
- **[Claude] The deploy roles' reads under `aws/s3`**: Staging's ran in R3 (the entry of 2026-12-03, 22:42:59 to
  22:43:59), which the stage file still called owed, corrected. Production's `aws/s3`, read from 23:30 on
  2026-12-03 to 16:53: 402 `Decrypt` and 90 `GenerateDataKey` events in the account, those on `aws/s3` 191 and
  32, every one by `AWSReservedSSO_InfrastructureAccess_*` and none refused. Production's deploy role and runner
  read state under it first at the next Production leg.
- **[Claude] The project folder**, `main` at `03bc649d`, read for its backend caches: 24 slices with `.tf` files
  still hold `kms_key_id = alias/awsds-<env>-tfstate` in `.terraform/terraform.tfstate`, and four folders of
  retired slices (`production/buildbox`, `production/orchestration`, `staging/orchestration`, `staging/probes`)
  hold only `.terraform/`, `backend.hcl` and `terraform.auto.tfvars`. `scripts/slices.py` re-initialises a slice
  with `-reconfigure` before it acts. A bare `terraform` in one of the 24 still names the deleted alias for its
  state writes, which S3 cannot honour (unmeasured), until an `init -reconfigure` on the current `backend.hcl`.

## 2026-12-04 — The project folder's backend caches re-initialised after 11.3.3

*The user's run in the project folder, as the infrastructure user with `InfrastructureAccess` through the five
`awsds-infra-*` profiles, of a script Claude wrote in the session "Redução de chaves KMS" and kept in its
scratchpad, uncommitted; then Claude's reading of the folder's local files, no AWS call. Times UTC.*

- **[user] The 24 slices re-initialised**, by `reinit-stale-backends.sh` run on the project folder without
  arguments and then with `--run`, its output pasted in this session's chat. For each slice with `.tf` files
  whose `.terraform/terraform.tfstate` names a key ending in `-tfstate`, the script runs
  `./scripts/gen-backend-hcl.py <account> <slice>`, then
  `terraform init -input=false -reconfigure -backend-config=backend.hcl` under that account's `awsds-infra-*`
  profile; without `--run` it only lists. The dry run ended *"dry run: 24 to re-initialise, 4 leftover folders;
  add --run to re-initialise"* and the run *"done: 24 re-initialised, 0 failed, 4 leftover folders untouched"*.
  The 24 are: `data-governance/` `bootstrap`, `data`, `governance`; `identity/` `bootstrap`, `org-policies`,
  `sso`; `production/` `bootstrap`, `foundation`, `networking`, `proxy`, `registry`, `vpn`, `workloads`;
  `sandbox/` `bedrock`, `bootstrap`, `data`, `dev-env`, `foundation`, `lake`, `sagemaker`, `warehouse`,
  `workflows`; `staging/` `bootstrap`, `foundation`.
- **[Claude] The project folder after it**, `main` at `77fc15ff`, read at 17:36:46: its 33
  `.terraform/terraform.tfstate` files all read `encrypt` `false` and no `kms_key_id`. The 24 were written from
  17:04:41 to 17:11:03. The other nine, `[E]` slices, were written during R3's sittings, from 21:57:57 on
  2026-12-03 to 01:05:01: `production/` `egress`, `runners`, `workloads-egress`, `probes`, `warehouse-compute`;
  `staging/egress`; `sandbox/` `egress`, `warehouse-compute`, `probes`. `production/pki/` holds no `.terraform/`
  there, the previous entry's four folders of retired slices no longer exist, and `git status` lists no changed
  file. The previous entry's bare-`terraform` case no longer applies in that folder.

## 2026-12-11 — Step 11 on the bill: the KMS lines in Cost Explorer after the removals

*Claude in the session "Cobrança KMS diária elevada", as the infrastructure user with `InfrastructureAccess`
through the five `awsds-infra-*` profiles; reads only, five Cost Explorer requests at 0.01 USD each. Times UTC.*

- **[Claude] The keys at 02:13:54 to 02:14:38**, `list-keys` and `describe-key` in `us-west-2`: nine customer
  managed keys `Enabled`, the nine [`kms-rotation.md`](../plan/runbooks/kms-rotation.md) §O keeps, and eight
  `PendingDeletion`, each `DeletionDate` the one its scheduling set on 2026-12-02 or 04. From 02:17:27,
  `get-key-rotation-status` reads `False` on the nine and `list-key-rotations` none.
- **[Claude] Cost Explorer at 02:15:04 to 02:15:08**, `get-cost-and-usage` in each account, the service
  `AWS Key Management Service` by `USAGE_TYPE`, daily from 2026-11-26 to 2026-12-10: two usage types,
  `us-west-2-KMS-Keys` and `us-west-2-KMS-Requests`. The keys line in USD a day, every December day `Estimated`:

  | Day | Production | Staging | Sandbox | Data Governance | Identity | Sum |
  |---|---|---|---|---|---|---|
  | 2026-11-26 to 30, each | 0.2333 | 0.1000 | 0.1000 | 0.1000 | 0.0333 | 0.5667 |
  | 2026-12-01 | 0.2258 | 0.0968 | 0.0968 | 0.0968 | 0.0323 | 0.5484 |
  | 2026-12-02 | 0.2258 | 0.0968 | 0.0968 | 0.0941 | 0.0323 | 0.5457 |
  | 2026-12-03 | 0.1935 | 0.0968 | 0.0968 | 0.0645 | 0.0323 | 0.4839 |
  | 2026-12-04 | 0.1505 | 0.0860 | 0.0860 | 0.0538 | 0.0215 | 0.3978 |
  | 2026-12-05 | 0.1290 | 0.0645 | 0.0645 | 0.0323 | 0.0000 | 0.2903 |
  | 2026-12-06 | 0.1237 | 0.0618 | 0.0618 | 0.0309 | 0.0000 | 0.2782 |
  | 2026-12-07 | 0.1290 | 0.0618 | 0.0618 | 0.0309 | 0.0000 | 0.2836 |
  | 2026-12-08 | 0.1237 | 0.0618 | 0.0618 | 0.0309 | 0.0000 | 0.2782 |
  | 2026-12-09 | 0.1290 | 0.0645 | 0.0645 | 0.0323 | 0.0000 | 0.2903 |
  | 2026-12-10, partial | 0.0591 | 0.0269 | 0.0269 | 0.0134 | 0.0000 | 0.1263 |

- **[Claude] The key-hours**, the usage quantity times 744: a key bills to the hour of its scheduling and nothing
  after. Data Governance's 70 on 2026-12-02 are two keys' 48 and `awsds-data-project`'s 22, to 22:00:50;
  Production's 144 on 2026-12-03 are six keys, the proxy log's key scheduled at 23:31:32 the day before;
  Identity's 16 on 2026-12-04 end at its state key's scheduling, 15:46:33, and it reads 0 from 2026-12-05. From
  2026-12-05 the five accounts hold 216 a day, nine keys, except that every key reads 23 on 2026-12-06 and 08,
  and every key outside Production on 2026-12-07. Whether those hours reach a later day or the month's close is
  unmeasured.
- **[Claude] The requests**: 7,244 from 2026-12-01 to 10 in the five accounts, 0.00 USD.
