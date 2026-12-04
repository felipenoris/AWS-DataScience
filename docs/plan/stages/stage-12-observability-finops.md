# Stage 12 — Observability, governance and FinOps

| | |
|---|---|
| **Status** | **in progress since 2026-10-18** ([log](../../log/log-stage-12-observability-finops.md)). Step 10's `./aws/observability.py` written 2026-10-17. **Built in Production 2026-10-18**: `production/observability/` (the hub dashboard, the proxy log's two metric filters, the refusal alarm, the VPCs-per-Region quota alarm) and the CloudWatch statement on `awsds-prod-alerts`, both re-planning `No changes`. **`sandbox/observability/` was applied the same day by the orchestrating session** (9 added, `No changes` after), the topic's e-mail subscription confirmed by the user on 2026-10-19, so `OB-3` passes in Sandbox. 4.2 read the bill from the accounts with a profile: **at least USD 53.31 in August and 74.48 in September**, above D12's 50, and the model is rewritten from it. `OB-3` failed from the first wired alarm until the three `[D]` hosts' alarms were wired, and passes in Production since R1's `tooling/` apply of 2026-11-22 (`EXC-19`, closed); Sandbox's two warehouse alarms notify `awsds-sandbox-alerts` since PR #181's apply. Scoped against [D38](../decisions/D38-single-egress-hub.md): no NAT panels, and three lines the hub creates — the proxy's access log and its refusal rate, the DNS Firewall's per-query charge, the peering bytes. 5.2 read the bill's usage types on 2026-10-20: no letter moves (decision due 3, the user's). **5.3 done 2026-11-10**: GitLab's data volume is 20 GiB, through `runbooks/gitlab.md` §B's destroy, re-apply and restore, the restored instance reading what it read before **Decision due 1 taken 2026-11-17 as (b)**, on a card in the review of the plan's open decisions: the proxy status-check alarm's missing data `notBreaching`, written with 2.2's `[D]` half. **9.1 read with the environment up 2026-11-21**: every quota under 80 %, Sandbox's VPC at 24 of 50 interface endpoints on day 2's groups and 32 with every group, Production's one Elastic IP of 5 with the hub up. **2.2's `[D]` half written and planned against the live hub the same day**, `wireguard-v0.7.0` tagged: `production/proxy/` `1 to add, 2 to change, 1 to destroy` and `production/vpn/` `2 to add, 3 to change, 2 to destroy`, each replacing its host, `production/tooling/` and `production/observability/` the alarm and the dashboard text alone. **The hub sitting ran that night** (2.2), each apply from `main` and re-planned `No changes`: `production/vpn/` at 23:01 UTC, whose t3.nano lost its first boot's `dnf` to the OOM killer, rebuilt at 23:22 on the tracked file's t3.medium (#353), and back to t3.nano on `wireguard-v0.8.1` at 01:14 on 2026-11-22 by decision due 4 (#356), its first boot's `dnf` carried by the swap file; `production/proxy/` at 23:51 on t3.small (#354) with `TM-01`'s `-n`, which the re-probe read controlled at 00:20 on 2026-11-22; `production/observability/`'s dashboard text at 00:22. **R1 applied `tooling/` on 2026-11-22** at 02:12:56 UTC: `OB-3` passes in Production and `EXC-19` is closed. Step 7 read the seven alarms `OK` with the hub stopped at 06:09 UTC. **2026-11-30, read-only**: 4.2's KMS line read key by key, 17 customer managed keys at 15.67 USD from 2026-11-01 to 29, every request inside the free tier, and decision due 5 written. **2026-12-02**: decision due 5 taken, automatic rotation off: thirteen slices applied from pull request #416's branch, each re-planned `No changes`, fourteen keys reading `False`; `staging/data/` and `production/data/` turn theirs off at their applies after R3, and `awsds-data-project` leaves with 6f's 11.12; [`kms-rotation.md`](../runbooks/kms-rotation.md) rotates a key by hand. **Decision due 6 taken the same day**, A, B, C and D, eight keys fewer: step 11 written, its code (11.1, 11.2.1, 11.3.1) on pull request #421, and 11.1 and 11.2.1 applied the same day from its branch; C done in 6f's session, the key pending deletion until 2027-01-01. 11.3.2 run in Staging from `main` the same day, and in Identity and Data Governance on 2026-12-03: every state object of the three accounts under `aws/s3`, `BK-2` and `BK-8` passing there. **Decision due 7 taken 2026-12-03**: the interface endpoints no session calls leave, eleven fewer with every slice up (0.370 USD an hour against 0.480), coded on pull request #427 with `vpc-egress-v0.20.0` and planned with the slices down, each `[E]` slice taking its set at its next `make up`. **R3's GitLab sitting, 2026-12-03 and 04** ([the log](../../log/log-stage-12-observability-finops.md)): 2.4 done, one alarm of each class provoked and its e-mail received; decision due 7's GitLab literal applied and loaded, the house image `default-v0.11.0` registered as version 13 with the 60 names and pinned, and *Update project* pressed in the six Sandbox projects, `US-13` passing on all six domains; 11.1's hub half read (`SUP-498`); 11.2.2's objects copied (`SUP-499`) and the data volume moved onto the registry key by `gitlab.md` §B, GitLab's RTO 15 min 15 s (8.4); 11.2.3 done, the GitLab key pending deletion to 2027-01-03; 11.3.2 in Sandbox and Production, every state object under `aws/s3`; the targets' data keys' rotation off. **11.3.3 done 2026-12-04** (pull request #455): the callers of `deploy-role` `v0.6.0` and the five bootstraps applied, the five state keys `PendingDeletion` to 2027-01-03, nine keys left at 9.00 USD a month; the user gave up the proxy log's events written before 11.1 (`SUP-498`), so its key is not cancelled. Owed: Production's first state read under `aws/s3` by its deploy role and runner, at the next Production leg (11.3.3); decision due 7 (b)'s sitting, 8.4's targets and its state and lake tests, 8.5, and the apply of `production/proxy/` that gives the proxy decision due 4's step (0), apart from a sitting that needs the proxy (the log, 2026-11-22). |
| **Prerequisites** | any stage that created resources — and **one real invoice**, met: the August and September bills, read from Cost Explorer in every account with a CLI profile (2026-10-14 for Config, 2026-10-18 in full). Management, Log Archive and Audit hold no profile and are unread |
| **Consumes** | [D11](../decisions/D11-lab-lifecycle.md), [D12](../decisions/D12-budget-ceiling.md), [D38](../decisions/D38-single-egress-hub.md) |
| **Proves** | nothing new crosses an account boundary. What it **retires** is a set of estimates |

*Read with [`docs/plan/conventions.md`](../conventions.md) §5.1 (the three layers) and
[`docs/plan/cost-model.md`](../cost-model.md) (the projection this stage replaces with measurements).*

---

**Objective:** know what is running, what it costs, and be told when something breaks — from the bill, not
from the plan.

## Who executes each action

| Marker | Meaning |
|---|---|
| **[Claude]** | repository edits and read-only AWS calls — done without asking |
| **[Claude⚡]** | `terraform apply` or any AWS write — only after the user authorizes that specific action in chat, with the SSO user / account / permission set stated first |
| **[user]** | the Billing console (Management only), the backup restore tests, and the log entries the user writes |
| **[Claude reads, user decides]** | a measurement Claude takes and a choice only the user can make |

## Step numbers are identifiers, not an order

Steps 1-3 are the observability half, 4-6 the cost half, 7-9 the governance half; **step 4 is the one with
a hard prerequisite** (a real bill) and steps 3.2 and 8.2 the ones with an irreversible floor.

---

## To execute

### 1. Build the dashboards

**Action:** a CloudWatch dashboard per account plus a hub dashboard. **Why:** every earlier stage measured
its own thing once; nothing shows the estate at a glance, and D38 made one account's two hosts a dependency
of every other account's session. **Explanation:** the panels are chosen so that a *stopped* hub host and a
*full* disk look different from each other.

- **1.1 — [Claude] Write the per-environment dashboard**: SageMaker app and job hours, Athena bytes
  scanned against the workgroup limit, GitLab instance and EBS, the `[E]` endpoint count, and — replacing
  the NAT panels that no longer have a resource — **the DNS Firewall query count** for that VPC.
  **Written 2026-10-18**: `awsds-sandbox-environment` in `sandbox/observability/` (applied the same day)
  and Production's panels inside `awsds-prod-hub` (1.2), one dashboard for both because CloudWatch's free
  tier holds three, counted once per bill (inferred, `docs/PRICING.md` §6); Staging gets its own with Stage 9's
  runtime, the third. **App and job hours have a source**: `AWS/Usage` `ResourceCount`, `Service=SageMaker`,
  one metric per app or job type (`studio/JupyterLab-ml.t3.medium`, `processing-job/ml.t3.medium`),
  read with data on 2026-10-18, so `EXC-10`'s "no running-app metric exists" read only the `AWS/SageMaker`
  namespace. The endpoint count is the same family's `InterfaceVPCEndpointsPerVPC` by `[P]` VPC id, and the
  DNS Firewall count `AWS/Route53Resolver` `VpcFirewallQueryVolume` by VPC id. **Athena against a workgroup
  limit has no source**: the enforced workgroup left with the derived zone (`AWS_STATE.md`, `DL-8`), and the
  project workgroups SMUS provisions publish no metric and set no `BytesScannedCutoffPerQuery`
  (`workgroup-<project>-<env>`, read 2026-10-18). GitLab's host is on the hub dashboard; its disk is not,
  since no host publishes a disk metric.
- **1.2 — [Claude] Write the hub dashboard**: the WireGuard host's state and handshake age, the **proxy's
  request rate, its 403 rate and its top destinations**, and **peering bytes cross-AZ**. The 403 rate
  reads as a design signal rather than a fault: a rising refusal rate means the allow-list is behind the
  work. **Applied 2026-10-18** in `production/observability/`: the host states through their alarms'
  graphs (a stopped host is a gap, a failing one is 1), the handshake age from `/awsds/prod/vpn`'s
  `handshake_age_s=` lines, `Requests` and `Refused` from two metric filters on `/awsds/prod/proxy`, and the
  destinations and refusals as Logs Insights tables with bytes each way. **Peering bytes have no metric**:
  they are a flow-log query over `awsds-prod-networking-vpc-flow-logs` and the spokes' groups, left as
  design.
- **1.3 — [Claude] Point every panel at a `[P]` log group or metric**, never at an `[E]` resource's id
  (Lesson 4) — a dashboard that empties on `make down` is a dashboard nobody trusts afterwards. **Held**:
  every panel reads a `[P]` group, an `AWS/Usage` metric by `[P]` VPC id, a SEARCH over dimension names,
  the warehouse's name or an alarm by name; the observability slices never read a `[D]` state.

### 2. Wire the alarms to a human

**Action:** alarms to the account's `awsds-<env>-alerts` topic (Stage 8 decision 5) for the failures nobody
would otherwise notice. **Why:** D12 deliberately left the budget notifying nobody, and every stage since
has added a thing that can fail quietly. **Explanation:** each alarm names the runbook that answers it, or
it is not worth creating.

- **2.1 — [user] Alarm the budget thresholds.** The D12 budget is a Management console object, and its
  threshold is [Stage 6e](stage-06e-claude-code-bedrock.md) decision 6's (8.3), so this step supplies the
  spend curve and the act is the user's. **The curve, read 2026-10-18 (4.2)**: at least USD 53.31 in August,
  74.48 in September and 56.15 for October 1-17, so D12's revision trigger (*"the first month the real bill
  exceeds the USD 29-43 projection"*) fired in August and nobody was told. 6e decision 6 was taken on
  2026-11-17: an e-mail subscriber at 50, 80 and 100% of the ceiling, and Cost Anomaly Detection beside it.
- **2.2 — [Claude] Alarm the hub**: either hub host stopped while a spoke session is up, and the proxy's
  403 rate over a threshold. Both point at [`runbooks/vpn.md`](../runbooks/vpn.md) and `./aws/proxy.py`.
  **Read 2026-10-18**: `awsds-prod-proxy-status-check` is in `ALARM` whenever the hub is stopped, its
  missing data `breaching` by design (`production/proxy/main.tf`), so an action on it as it stands
  would notify at every `make hub-down` (inferred); a hub host stopped while a spoke session is up is
  not the condition that alarm reads. **The `[P]` half applied 2026-10-18**: `awsds-prod-alerts` admits
  `cloudwatch.amazonaws.com` (`CloudWatchAlarmsOfThisAccount`, `aws:SourceArn` on this account's alarms and
  `aws:SourceAccount`), and `awsds-prod-proxy-refusals` alarms at **50 refusals in one hour**: from
  `/awsds/prod/proxy`, September refused 1,597 of 12,829 requests with ten hours at 50 or more, all during
  the allow-lists' build-out, and October 53 of 10,919 with none. `OB-3` reads both new alarms `resolves`.
  **The `[D]` half**, applied at the hub sitting of 2026-11-21, and `tooling/`'s in R1 on 2026-11-22: an SNS action on
  `awsds-prod-vpn-health`, `awsds-prod-proxy-status-check` and `awsds-prod-gitlab-status-check`, applied
  in `production/vpn/`, `production/proxy/` and `production/tooling/` with the hosts started, since a `[D]`
  apply re-plans the SSM-resolved AMI and may replace the host; the proxy's alarm takes `notBreaching` in
  the same apply (decision due 1 (b), taken 2026-11-17). Sandbox's
  two warehouse alarms take `awsds-sandbox-alerts` since 2026-10-18 (PR #181, `sandbox/warehouse/`
  reading this stage's `alerts_topic_arn`), applied by the orchestrating session. **The
  composite is not built**: no account holds both halves. The hub's state is Production's and a spoke
  session's is Sandbox's or Staging's (each spoke's `InterfaceVPCEndpointsPerVPC`), so the composite needs a
  signal across an account boundary, which this stage does not cross.
  **The `[D]` half written and planned against the live hub on 2026-11-21**
  ([log](../../log/log-stage-12-observability-finops.md)), no plan file kept: `wireguard-v0.7.0` takes an
  `alarm_actions` input, and the three alarms notify `awsds-prod-alerts`, the proxy's with `notBreaching`.
  `production/proxy/` plans `1 to add, 2 to change, 1 to destroy`: the host replaced on the AMI parameter's
  move to `al2023-ami-2023.12.20261120.0` and on the user-data comment 6g decision 1 left owed, the alarm
  and `proxy.awsds.internal` in place. `production/vpn/` plans `2 to add, 3 to change, 2 to destroy`: the
  host replaced on the AMI and on the 65 comment lines `wireguard-v0.6.0` did not carry (Lesson 64), the
  Elastic IP association replaced with it, the alarm, the tunnel's return route and `vpn.awsds.internal` in
  place. `production/tooling/` plans the alarm alone with GitLab stopped, `0 to add, 1 to change, 0 to
  destroy`, and `production/observability/` the dashboard text that described `breaching`, the same counts.
  R1 applied `tooling/` on 2026-11-22, the alarm's `PutMetricAlarm` at 02:12:56 UTC.

  **The hub sitting**, prepared against the live hub on 2026-11-21 and run that night (below)
  ([log](../../log/log-stage-12-observability-finops.md)): the plans read again at 21:17 UTC on `main`'s
  tree at `4053faee` give the same counts. Each replacement destroys the old host before it creates the
  new one, and neither changes a client's configuration. The profiles `mbp` and `mbp-split-tunnel` pin
  `52.89.212.1:51820`, the Elastic IP the replaced association carries to the new host, which fetches the
  same `[P]` host key and renders the peers of `peers.auto.tfvars`. `proxy-on`, Chrome's `--proxy-server`
  and the house image's `https_proxy` (version 11 on both spaces) name `proxy.awsds.internal:3128`; the
  proxy's apply re-points that record in place, TTL 60, as the tunnel's re-points `vpn.awsds.internal`.
  6d's 7.5 and 7.7 therefore run on their configurations unchanged, Chrome relaunched a minute after the
  proxy's apply. The new proxy renders the allow-list at first boot before Squid starts, so `SUP-071`'s
  lag and `start-associations-once` belong to a start, not to a replacement. In order:

  1. **[Claude]** The other sessions told, `make status`. **[user]** The tunnel down on the operator's
     device (`runbooks/vpn.md` §K6); the applies run from the laptop's uplink.
  2. **[Claude⚡]** `production/vpn/` from `main`, planned again (`2 to add, 3 to change, 2 to destroy`),
     applied and re-planned `No changes`. `./aws/vpn.py`'s `VP-2` reads `52.89.212.1` on the new instance.
     `./aws/vpn.py` reads descriptions only, so the bootstrap is read in `aws ec2 get-console-output
     --latest` and in `/awsds/prod/vpn`'s first event. On 2026-11-21 `VP-2` passed while the first boot's
     `dnf install` had been OOM-killed on a t3.nano, and the host was rebuilt on t3.medium (#353).
  3. **[Claude⚡]** `production/proxy/` from `main` once #351 has merged, so its plan carries `TM-01`'s `-n`
     (Lesson 79): `1 to add, 2 to change, 1 to destroy` from #351's branch at 21:23:38 UTC. Applied and
     re-planned `No changes`. Nothing proxies from the old host's destroy until the new Squid listens and
     the record's 60-second TTL has run: `aws ec2 get-console-output --latest` shows the boot's say-lines
     up to `done - the proxy is up`, and the new stream `<instance>/access` in `/awsds/prod/proxy` its
     first request. A rendered list that does not parse (`(4) first render FAILED`, as on 2026-09-06)
     leaves the allow-list empty and every Sandbox request `TCP_DENIED`; the rollback is the `-n` reverted
     and applied, one more replacement. The new image's repository, 2023.12.20261120, carries
     `squid-6.13-1.amzn2023.0.7` (the AL2023 release notes) and Squid's 6.9 and 5.10 `acl` pages give
     `dstdomain [-n]`, so the new host's `squid -k parse` is the flag's first reading. The user data is
     15,148 bytes of EC2's 16 KB, a limit no plan checks. The first boot's `dnf install -y squid jq
     amazon-cloudwatch-agent` is the other way the new host comes up without Squid, the console reading
     `Out of memory: Killed process (dnf)`. The host this step was prepared for was a t3.micro, unmeasured
     against the repository's 91 MB of metadata; after step 2's OOM, #354 made `t3.small` the slice's
     default before the apply, on a cold dnf's 617 MiB beside update-motd's 623 (`SUP-405`, `SUP-406`).
  4. **[Claude, on the user's word]** `./aws/proxy.py --on-host` (`ssm:SendCommand`): `PX-3` passes on the
     new host, with `-n` under FLAGS.
  5. **[user; Claude]** `TM-01`'s re-probe: the two `curl`s of Stage 11's log of 2026-11-21, from a space,
     read in `/awsds/prod/proxy` with the reverse record of `54.213.164.60` still
     `ec2-54-213-164-60.us-west-2.compute.amazonaws.com.`: `54.213.164.60` reads `403 TCP_DENIED`, and
     `108.158.137.46` stays `403`. An empty allow-list (step 3's failed first render) reads `403` on both
     as well, so a third `curl`, in the same paste and from the same space, is the positive control:
     `pypi.org`, one of `sandbox-foundation`'s 42 names at parameter version 12, prints `CONNECT=200
     HTTP=200` and `exit=0`, and logs `CONNECT pypi.org:443 200 ... TCP_TUNNEL` in the new instance's
     stream beside the `TCP_DENIED` of `54.213.164.60`.

     ```bash
     date -u +%FT%TZ; curl -sS -o /dev/null --max-time 10 --proxy http://proxy.awsds.internal:3128 --noproxy '' -w 'controle pypi.org CONNECT=%{http_connect} HTTP=%{http_code}\n' https://pypi.org/simple/; echo "exit=$?"
     ```
  6. **[Claude⚡]** `production/observability/` (`0 to add, 1 to change, 0 to destroy`), applied and
     re-planned `No changes`. `./aws/observability.py`'s `OB-3` fails in Production on GitLab's alarm alone,
     and `EXC-19` narrowed to it until R1 closed it on 2026-11-22. `docs/NETWORK.md`'s hub rows and diagram take the new private
     addresses and sizes.
  7. **[Claude]** After the day's lowering, `describe-alarms`: the vpn and proxy alarms notify
     `awsds-prod-alerts`, GitLab's carried no action until R1's apply of 2026-11-22, and the proxy's alarm, `notBreaching`, reads
     `OK` with the hub stopped. 2.4's provocations may ride the same window, optionally.

  **Done 2026-11-21 and 2026-11-22** ([log](../../log/log-stage-12-observability-finops.md)), each apply
  from `main`'s tree and re-planned `No changes`, with one departure from the steps. Step 2 ran from
  `4053faee` at 23:01:36 UTC, and its t3.nano came up without WireGuard: the first boot's `dnf` was
  OOM-killed 25 s in and update-motd's at 48 s (`SUP-405`, `SUP-406`), while `./aws/vpn.py` passed. #353
  selected t3.medium in the tracked `instance_type.auto.tfvars`, and the host was rebuilt from `2b180819`
  with `-replace=module.wireguard.aws_instance.this` at 23:22:32: `END - the tunnel endpoint is up` at
  23:24:06, and `./aws/vpn.py --on-host` passing on `wg0` with both peers. The tunnel was down from
  23:01:38 to 23:24:06, and no device held it. Step 3 ran from `65254241` at 23:51:42 on t3.small, the
  proxy out from 23:51:43 to the new host's first request at 23:54:00. Step 4 read `PX-1` to `PX-3`
  passing and `sandbox_foundation allowlist -n 42`. Step 5 read at 00:20:41 on 2026-11-22: both addresses
  `403 TCP_DENIED` and `pypi.org` `200 TCP_TUNNEL`, so `TM-01` is controlled (Stage 11's log). Step 6 ran
  at 00:22:16, and `OB-3` fails in Production on `awsds-prod-gitlab-status-check` alone. **Done in R1
  (2026-11-22)**: a client's first handshake on the new tunnel host at 01:33:09 UTC; `tooling/`'s apply at
  02:12:56, after the admin secret's first rotation, `OB-3` passing in Production; step 7 after the lowering,
  `describe-alarms` at 06:09:53 reading the seven alarms `OK` with the hub stopped (the log). **Owed**: 2.4.
  Decision due 4 was taken on 2026-11-22 and applied that night: `production/vpn/` from `13e277b4` at
  01:14:51, the tunnel host back on `t3.nano` (`i-0e3ae32bacd61c9b2`), its first boot at `END` by 01:17:25
  with the swap file on and no OOM line, re-plan `No changes`.
- **2.3 — [Claude] Alarm the pipelines and GitLab**: a failed promotion, a GitLab health-check failure, an
  unusual Athena scan volume. **Read 2026-10-18**: GitLab's health check is `awsds-prod-gitlab-status-check`,
  2.2's `[D]` half; an Athena scan volume has no metric while the project workgroups publish none (1.1); a
  failed promotion waits on Stage 10's chain, whose failure rule targets the account's topic. GitLab's
  alarm action, written and planned on 2026-11-21, was applied in R1 on 2026-11-22 (2.2).
- **2.4 — [Claude⚡] Apply, then [user] provoke one alarm of each class once** — an alarm that has never
  fired is a configuration, not an alarm (Lesson 13).

### 3. Set log retention everywhere

**Action:** an explicit retention on every log group. **Why:** the default is "forever", which costs money
quietly. **Explanation:** one retention in this estate is floored by a compliance-mode lock, and getting it
wrong is unrecoverable rather than merely expensive.

- **3.1 — [Claude] Set retention on every group this project creates**, including the proxy access log and
  the DNS query logs. **Read ahead on 2026-10-17**: every group the code names has a retention
  (`/awsds/prod/proxy` 365 days); the never-expiring ones are the services' own, 14 in Sandbox and 27.4 MB
  in all (`/aws/sagemaker/studio`, `ProcessingJobs`, each project's `datazone-<project>-dev` pair and eight
  `mwaa-serverless` groups, `EXC-10`), and none in Production, Staging, Data Governance or Identity.
- **3.2 — [Claude] Do not shorten the organization CloudTrail bucket's lifecycle below 90 days.** Its
  objects carry S3 Object Lock in **compliance** mode at 90 days (Stage 1d step 9), and its lifecycle rule
  expires versions at 365. **Shortening it below 90 makes the landing zone's own expirations start failing
  against locked versions, and the lock cannot be shortened to fix it.** 365 → anything ≥ 90 is safe;
  below 90 is unrecoverable (`INV-14`).

### 4. Activate cost allocation and read the first real bill

**Action:** turn on the cost allocation tags and reconcile the invoice against
[`cost-model.md`](../cost-model.md). **Why:** every price in this project is measured (Lesson 6), but the
*quantities* have only ever been projected. **Explanation:** everything else in this stage is
instrumentation around this step.

- **4.1 — [user] Activate the cost allocation tags in Billing** (Management account, console only).
- **4.2 — [Claude] Reconcile the invoice line by line against `cost-model.md`**, and rewrite the model from
  the invoice rather than patching it. **Done 2026-10-18** from Cost Explorer in every account with a
  profile (one `get-cost-and-usage` each, by service and usage type, August 1 to October 17; six requests,
  USD 0.06): **53.31 in August, 74.48 in September, 56.15 for October 1-17**, of which the monthly floor was
  9.90, 32.47 and 21.79 and the sessions 43.22, 41.93 and 34.11. `cost-model.md` is rewritten from those
  lines, each row naming its usage type. **Owed to the user**: Management, Log Archive and Audit, which hold
  no profile; Management's Cost Explorer reads the whole organization in one view, and September's Security
  Hub line alone was about 13.5 there against 4.48 in the accounts read.
- **4.3 — [Claude reads, user decides] Re-open the two estimates most likely to be wrong**: the interface
  endpoints (the largest hourly item, and since 6c there are more VPCs holding them) and GitLab's EBS (the
  largest idle item). Update `conventions.md` §5.1 with measured numbers. **Read 2026-10-18**: the
  endpoints are the bill's largest line, 10.16, 19.92 and 9.70 USD, Sandbox's 1,945 endpoint-hours in
  September being about 108 hours of its 18-endpoint session against the model's 20 lab hours a month;
  the `[D]` volumes billed 1.15, 1.38 and 1.98 (GitLab's 62 GiB since 2026-10-12). The §5.1 edit waits on
  the decision.
- **4.4 — [Claude reads, user decides] Settle the DNS Firewall's per-query bill.** Its job changed at 6c:
  it no longer filters the internet, it closes the recursive resolver as an exfiltration channel. If the
  query charge outweighs what it catches, retiring it is a legitimate outcome — but it is a decision with
  a recorded reason, not a silent deletion. **Read 2026-10-18**: `USW2-DNS-FirewallQueries` and
  `-FirewallDomainName` together billed 0.0417, 0.0152 and 0.0076 USD in Sandbox (64,114, 23,724 and 12,238
  queries) and 0.0001 in Staging in August, so the money does not decide it.

### 5. Re-check the layer assignments against the bill

**Action:** confirm each slice's `[P]`/`[D]`/`[E]` letter still earns itself. **Why:** conventions §5.1
rule 7 says a layer choice is re-opened by measurement, and this is the first measurement.
**Explanation:** the likely movers are a `[D]` whose idle EBS costs more than its rebuild, and an `[E]`
that is up so often it may as well be `[D]`.

- **5.1 — [Claude] Produce the per-slice actual spend** from the invoice plus `make status`' history.
  **The usage-type half, read 2026-10-18** (`cost-model.md`): every line is classed as floor or session
  by its usage type, which maps onto layers without tags (`VpcEndpoint-Hours` is the `egress/` slices,
  `BoxUsage:t3.micro` the proxy, `Studio:VolumeUsage.gp3` the spaces). The per-slice split by tag waits on
  4.1, the user's activation in Management.
- **5.2 — [Claude reads, user decides] Propose any letter changes**, each with the arithmetic beside it.
  **Read 2026-10-20** for open question 4, from 5.1's usage-type half alone, at `docs/PRICING.md`'s
  rates and 730 hours a month: **the bill moves no letter** (decision due 3). Each alternative costs
  more than the letter it would replace, or rests on a restore nobody has timed:

  | Slice | Letter | Alternative | Arithmetic | Reading |
  |---|---|---|---|---|
  | `sandbox/egress/` | `[E]` | `[P]`, never destroyed | 18 endpoints × 0.010 × 730 = 131.40 a month, against 19.45 billed in September (`USW2-VpcEndpoint-Hours`, 1,945 endpoint-hours, about 108 hours of the set) plus at most 7.27 of Sandbox's Config (`docs/PRICING.md` §2) | `[E]`: `[P]` costs 6.8 times September's endpoint line |
  | `production/egress/` | `[E]` | `[P]` | 12 × 0.010 × 730 = 87.60 a month, against 4.35 billed for October 1-17 (435 endpoint-hours) | `[E]` |
  | `production/tooling/` | `[D]` | `[E]`, destroyed and restored at every session | its two volumes, 12 + 50 GiB × 0.08 = 4.96 a month, stopped or running (`USW2-EBS:VolumeUsage.gp3`) | `[D]`: the rebuild is a first boot, 13 min 54 s for the fresh install of 2026-10-12 (Stage 7 step 8.1), and a restore, Stage 7 step 8.2's rehearsal, which has not run |
  | `production/vpn/`, `production/proxy/` | `[D]` | running between sessions | 0.0310/h on D4's `t3.nano` (0.0052), the tracked file's size again since #356, `t3.small` 0.0208, the proxy's address 0.005: 22.63 for 730 hours against 4.09 for September's 132 hours (`USW2-BoxUsage:t3.micro`); 0.0674/h, 49.20 against 8.90, while the VPN ran `t3.medium` (#353) | `[D]`: 18.54 a month more (40.30 on `t3.medium`) |
  | `production/vpn/`, `production/proxy/` | `[D]` | `[E]` | saves the two 8 GiB root volumes, 16 × 0.08 = 1.28 a month | `[D]`: each session's rebuild is a first boot (Lesson 68) |
  | `production/runners/` | `[E]` | `[D]`, stopped between sessions | three root volumes, 64 + 30 + 30 GiB × 0.08 = 9.92 a month stopped, against 5.76 billed for the build runner's 27 hours of October 1-17 | `[E]` |

  **Config bills a cycle, not an hour.** A Sandbox `[E]` cycle records 0.36-0.87 USD of configuration
  items whatever its length (`USW2-ConfigurationItemRecorded`), which is 2.0 to 4.8 hours of the set
  at 0.18/h: two sessions less than about two hours apart cost less with `sandbox/egress/` left up
  between them, and more than about five hours apart cost less cycled. It moves no letter: at
  September's 108 hours, `[P]` pays only past about 129 cycles a month at the dearest cycle,
  (131.40 − 19.45) / 0.87. The recorder's scope is step 6's.
  **Two idle lines are not letters.** The hub's largest is the WireGuard Elastic IP, 3.65 a month,
  `[P]` by `conventions.md` §5.1 rule 5, since every client `.conf` names it. GitLab's is the data
  volume's size: its daily snapshot holds about 1 GB of the 50 GiB (`docs/PRICING.md` §3), and EBS does
  not shrink a volume (`production/tooling/variables.tf`), so a smaller one is a migration.
- **5.3 — [Claude⚡] Shrink GitLab's data volume to 20 GiB.** **Read 2026-11-09** (the log): the data
  volume `vol-0e0fff3694f95fa63` holds at most 1.20 GiB of its 50, 2,467 written blocks of 512 KiB in its
  newest DLM snapshot and the same count in the oldest one kept, six days earlier, the host stopped
  between them. The volume is XFS mounted without `discard`, so the count bounds the filesystem's use from
  above; the newest backup archive is 14 MB. 20 GiB, the floor of `data_volume_size`'s validation, bills
  1.60 a month against 4.00, and takes the `[D]` volumes from 78 GiB to 48, 6.24 a month to 3.84. The
  user asked for the step on 2026-11-09. It holds under decision due 3's (a), since (b) destroys the volume
  at every session.

  **Done 2026-11-10** (the log), as the sitting below lists it: the backup
  `1794275508_2026_11_10_19.4.2`, 14,346,240 bytes; the destroy from 01:55:28 UTC, 1 min 28 s, and the
  re-apply, 58 s, the host `i-010c8217a1b3062dc` at `10.30.6.245` on `vol-0f6fa0f0ae07f7064`; the first
  boot done 11 min 28 s after the destroy began, `mounted: /dev/nvme1n1 xfs 19.9G`; the restore's task done
  at 20 min 23 s. After it, the API reads what it read before (6 projects, 5 groups, 6 users, 3 runners,
  `main` at `8d50f685`, 14 tags), `df` reads 925M used of 20G against 1.1G of 50G, `gitlab:doctor:secrets`
  0 failures, and GitLab Shell's and Sidekiq's checks pass once both have booted. The host stopped at
  02:49:05 (`make gitlab-down`); the hub stayed up for the Stage 19 session. Item 11's list missed
  `docs/PRICING.md` §2 and §4, `runbooks/promotion.md`'s GitLab address and `runbooks/gitlab.md` §P; the
  PR carries them. The sitting's reconfigure printed three NGINX deprecations: the template takes GitLab
  19.2's keys since 2026-11-10 (`runbooks/gitlab.md` §R), the `gitlab.rb` object applied after the merge
  at 03:43 UTC, and the refresh at 03:55 printed none, each vhost naming its own certificate.

  **The path is Stage 7 step 8.2's restore rehearsal with a new value.** EBS never shrinks a volume
  (AWS's page, `docs/REFERENCES.md`), and the plan does not say so: with `-var data_volume_size=20` it
  reads `aws_ebs_volume.data will be updated in-place`, `size = 50 -> 20`, `Plan: 0 to add, 1 to change,
  0 to destroy` (provider 6.68.0, 2026-11-09), a change EBS does not make. A `-replace` of the volume
  alone leaves the host's `fstab` naming the old UUID with `nofail` and the user data that formats a new
  volume unrun, so the host would come up with `/var/opt/gitlab` on its root disk. The smaller volume
  lands through [`runbooks/gitlab.md`](../runbooks/gitlab.md) §B's destroy and re-apply, whose first boot
  formats it, then §B's restore. `plan -destroy` read 17 resources on 2026-11-09, the rehearsal's set.
  The default changes only in the sitting, before its plans: on `main` ahead of the apply, any
  `production/tooling/` plan would carry the volume change (Lesson 69).

  **The sitting**, at a GitLab session, in order:

  1. **[Claude]** The other sessions told before any write: GitLab is down from the destroy to the
     restore's end, 24 min 16 s on 2026-10-26, and a pipeline or a clone in flight fails.
  2. **[Claude⚡]** `make hub-up` unless `make status` reads both hosts running (the first boot installs
     GitLab through the proxy), then `make gitlab-up RUNNERS=0` (§U): the runners' security group is this
     slice's. **[user]** The tunnel, for the sign-in page.
  3. **[Claude⚡]** The backup by hand and its gate, the object read in the bucket by name, size and time
     (§B). The old volume's DLM snapshots outlive the destroy and are the fallback past it.
  4. **[Claude]** `./aws/supplychain.py`'s `SC-13`: the release of the archive item 3 wrote against
     `gitlab_ce_version`, 19.4.2 on 2026-11-09.
  5. **[Claude]** The reading before, in the same Session Manager shell: `df -h /var/opt/gitlab`, the
     first direct reading of the volume's use, and §B's proof list through the API (the projects,
     `main`'s commit and the tags, the users and groups, the runners, the instance settings).
  6. **[Claude]** On the sitting's branch, committed before the plans: `data_volume_size`'s default to
     20, and the three texts in the slice that name 50 GiB (`variables.tf`'s description, `main.tf`'s
     header, `outputs.tf`'s `data_volume_id` description).
  7. **[Claude⚡]** §B's four commands, as the infrastructure user in Production (`InfrastructureAccess`,
     `awsds-infra-prod`): `plan -destroy` (17 to destroy) and its apply, then the plan (17 to add,
     `aws_ebs_volume.data` at `size = 20`) and its apply, each plan with
     `-var-file=<project folder>/secrets/saml.auto.tfvars`.
  8. **[Claude]** The first boot on the serial console (§U): `mounted:` naming a 20 GiB XFS, then
     `=== awsds gitlab first boot done`.
  9. **[Claude⚡]** §B's restore, its steps 1-5, and its proof against item 5's reading; `df -h
     /var/opt/gitlab` again.
  10. **[Claude⚡]** `make gitlab-down`, then `make hub-down` unless another session is on the hub.
  11. **[Claude]** The PR merged straight after the sitting, since the slice was applied from its branch
      (Lesson 79), carrying the files that state 50 GiB or price it: `docs/PRICING.md` §3's GitLab
      session and §8's `t4g.large` row, `cost-model.md`'s EBS row, `AWS_STATE.md`'s Production `[D]` row,
      `runbooks/gitlab.md` §S and §U, `terraform-live/README.md`, `scripts/tfhygiene/layers.py`, and
      `CLAUDE.md`'s host id.
  12. **[Claude reads, user decides]** The snapshots no policy retires: `vol-072c3d3dc9883b104`'s seven
      (2026-10-19 to 10-25, `policy-0cd541e97bea1d1c4` gone) and, after the destroy,
      `vol-0e0fff3694f95fa63`'s seven. No procedure restores from them: deleted once the new volume holds
      its first DLM snapshot, or kept. The fourteen billed 0.0049 USD a day on 2026-11-04. Read
      2026-11-10 after the re-apply: both sevens present, `vol-0f6fa0f0ae07f7064` none yet under
      `policy-029a3e7e9dd6426be`. **Done 2026-11-10**, the user's decision: the new volume's first snapshot,
      `snap-0fdbe96fbb0cd8be7`, read `completed` at 04:00:43 UTC, and the fourteen were deleted from 04:02:07
      to 04:02:25. No Recycle Bin rule holds EBS snapshots, so the deletion is final.

  **Growing it back is in place**: a larger value plans as the update EBS accepts, and the host then
  extends the filesystem with `xfs_growfs` (§B). **The sitting costs under 1 USD** at `docs/PRICING.md`'s
  rates, an hour of GitLab session with `RUNNERS=0` being 0.1994, against 2.40 a month saved.

### 6. Review the Config recorder scope against what it actually cost

**Action:** re-read Stage 1d step 10's decision with a bill. **Why:** the recorder was left alone on an
estimate of ~USD 0.5/month, and Management was deliberately left unrecorded. **Explanation:** a Config
conformance pack on top of the Control Tower guardrails is the natural next step **only if** the recorder's
real cost supports it. The first bill reading, 2026-10-14 (`docs/PRICING.md` §2), is USD 10.88 for
September, almost all of it `[E]` cycles at USD 0.36-0.87 per Sandbox `make up` + `make down`: the EC2/ENI
churn Stage 1d decision 4 named as its revision signal.

- **6.1 — [Claude] Read the recorder's actual line** from the invoice. **Done 2026-10-14** (`docs/PRICING.md`
  §2), and re-read 2026-10-18 over the accounts read: `USW2-ConfigurationItemRecorded` 9.61 in August, 10.87
  in September and 9.77 for October 1-17, so October runs above September. A build and its teardown bill
  it too: AWS Config was 0.71 of Staging's USD 1.52 over Stage 18's window (2026-10-17 to 2026-10-21,
  estimated, Cost Explorer read in Staging on 2026-10-22), the configuration items of its creates and
  deletes.
- **6.2 — [Claude reads, user decides] Add conformance packs, or record why not.**

### 7. Tighten the permission sets against real usage

**Action:** narrow `identity/sso/` using IAM Access Analyzer **unused-access** findings. **Why:** a review
reports what a reader thinks the policy says; the analyzer reports what was granted and never exercised.
**Explanation:** the personas were written narrow and then widened by six stages of "the object now
exists"; this is where the widening is paid back.

- **7.1 — [user] Enable an unused-access analyzer, then [Claude] read its findings** — note that it is a
  *different* analyzer from Stage 11's internal-access one, and priced differently. The analyzers are
  Audit's, the `access-analyzer` delegation (`INV-09`), which no profile reaches. **Counted 2026-10-18**:
  147 IAM roles and no IAM user across the `awsds-infra-*` accounts (Sandbox 43, Production 36, Staging 25,
  Data Governance 24, Identity 19), 60 of them service-linked. At USD 0.20 per role or user per month,
  charged at setup and then on the first of each month (the pricing page), one analyzer over these accounts
  is up to 29.40 USD at its creation, whether it is deleted the same day or kept; the page does not say
  whether service-linked roles count. The analyzer's exclusions (accounts, tags) are the cost lever, and
  the scope is the user's decision.
- **7.2 — [Claude] Propose the removals**, then **[Claude⚡] apply `identity/sso/`** as
  `awsds-infra-identity`, `terraform output inline_policy_bytes` still under the ceiling.

### 8. Build backup and recoverability

**Action:** an org-wide AWS Backup plan, Vault Lock over it, cross-region copies, and a **tested** RTO.
**Why:** every earlier stage protected against a permission failure; none protects against deletion.
**Explanation:** an untested backup is a hypothesis, so each restore is walked once — the same discipline
Stage 7 step 8.2 applies to GitLab.

- **8.1 — [Claude] Write the org-wide backup plan** through an Organizations backup policy, covering the
  EBS volumes of the `[D]` instances (GitLab, both hub hosts). **Read ahead on 2026-10-17**: a plan a
  backup policy makes follows the management account's resource opt-in, not the member's ([AWS Backup's
  cross-account page](https://docs.aws.amazon.com/aws-backup/latest/devguide/manage-cross-account.html)),
  so EBS and EC2 are opted in in Management, which `./aws/observability.py` cannot read. **Read
  2026-10-18** (`OB-4`): Production holds no backup plan, and its own opt-in reads EBS and EC2 on; the
  `[D]` hosts' volumes are four, 78 GiB of `gp3` in all (`production/vpn` and `production/proxy` 8 GiB
  each, `production/tooling` 50 GiB of data and 12 GiB of root), and the only snapshots are DLM's of
  the GitLab data volume. **Its prerequisites are Management acts, the user's**: enabling the
  `BACKUP_POLICY` type on the root; trusted access for AWS Backup, an eleventh service principal in
  `INV-09`; a delegation that writes backup policies from Identity, since `INV-15`'s policy-lifecycle
  statement is conditioned on the four types in use; and Management's resource opt-in for EBS and EC2.
  Control Tower's own AWS Backup integration is the alternative, `backup` disabled in the landing zone
  manifest (`INV-17`): it puts its central vault in a Central Backup account and its reports in a Backup
  Administrator account, both in the Security OU, two accounts this estate does not have with the
  account quota spent.
- **8.2 — [Claude⚡] Apply Vault Lock on the backup vault**, so a compromised administrator cannot delete
  the backups. **Read the lock's own irreversibility before applying it** — this is the second
  compliance-mode object in the estate, and 3.2's lesson applies.
- **8.3 — [Claude⚡] Configure cross-region copies** for every account's state bucket and the GitLab backup.
  **It meets the Region ceiling first**: `CT.MULTISERVICE.PV.1` allows `us-west-2` alone on every governed
  OU but `Sandboxes` (`INV-12`), and the landing zone governs that Region alone (`INV-17`), so the
  destination vault or bucket cannot be created in another Region. The copy is cross-account inside
  `us-west-2`, or D1 is re-opened: a decision, recorded before this step is written.
- **8.4 — [user] State and test the RTO, once each**: GitLab, the Terraform state, and the data lake. Write
  the three numbers in the log. GitLab's: 24 min 16 s on 2026-10-26 (Stage 7 step 8.2's rehearsal, its
  verification v) and 15 min 15 s on 2026-12-04 (11.2.2's volume move), each from the destroy's start to the
  restored sign-in page; the target is the user's to state.
  **The SageMaker Unified Studio domain is a fourth object with no RTO and no backup**: `DeleteDomain` takes
  `cascadeDelete` since 2026-08-27, one call removing every project, environment and subscription with their
  resources, `aws_datazone_domain` has no such argument, and no SCP on the `Data` OU's path denies
  `datazone:DeleteDomain` (the upstream readings of 2026-10-18, PR #189). What a cascade leaves, this
  repository's buckets and keys included, is unread; the RTO is a rebuild of [6a](stage-06a-unified-studio.md),
  and a deny on the `Data` document would bind the identity that applies the slice too (Lesson 18), so
  whether one is written is the user's.
- **8.5 — [user] Rotate the internal CA's root once, and record the time** ([D36](../decisions/D36-internal-pki.md)
  §6): a new root in `production/pki/`, then every surface that trusts it rebuilt — the `dev-env` image by
  a release, the runners' user data at their next boot, GitLab's `trusted-certs` and the laptop's trust
  (runbook [`gitlab.md`](../runbooks/gitlab.md) §C) — and the measured time in the log. The root lives ten
  years, so this rehearsal is the only time the path is walked before it is needed (Lesson 5). Its
  procedure is written with this step; `gitlab.md` §C holds the leaves' re-issue alone.

### 9. Alarm the quotas that would silently break a session

**Action:** review Service Quotas and alarm the ones with a session-breaking failure mode. **Why:** the
account quota that forced the 2026-09-05 re-scope was discovered by being refused, which is the expensive
way to learn a limit. **Explanation:** the candidates are the ones this estate has actually approached.

- **9.1 — [Claude] Read the current utilisation** for SageMaker instance limits, **Elastic IPs (the default
  is five per Region and the hub holds one, the WireGuard host's, since the proxy took its instance's own
  address at 6g)**, VPC endpoints per VPC, and hosted zones. **Read ahead on 2026-10-17, environment
  down**: Elastic IPs 1 of 5 in Production; interface endpoints 0 of 50 in every VPC, so the reading that
  matters is taken with the environment up; hosted zones 3 of 500 in Production and 1 in Sandbox and in
  Staging. **`OB-5`, 2026-10-18, environment down**: the highest use is gateway endpoints, 6 of 20 in
  Production and 2 of 20 in Sandbox and in Staging; the reading with the environment up is still owed.
  **Read with the environment up on 2026-11-21** ([log](../../log/log-stage-12-observability-finops.md)),
  the hub running and Sandbox's `egress/` up with `GROUPS=mwaa,mlflow,bedrock-base,bedrock-agent`: `OB-5`
  passes in every account. Sandbox's VPC holds 24 of 50 interface endpoints (48 %), its usage metric 19 in
  every session hour since 2026-11-10 and 24 on day 2; with every optional group the code creates 32 (64 %),
  under the 80 % alarm. Elastic IPs read 1 of 5 in Production with the hub up, the WireGuard host's, and 0
  elsewhere; gateway endpoints 6 of 20 in Production, 2 in Sandbox, Staging and Data Governance; hosted zones
  3 of 500 in Production and 1 in Sandbox and in Staging. Sandbox ran one Code Editor app on
  `ml.t3.large` and one JupyterLab on `ml.t3.medium`, 1 of 10 each, and no account ran a job or an endpoint.
  **SageMaker, read 2026-10-18 in every `awsds-infra-*` account** (`list-service-quotas`, 2,417 quotas
  each, 2,324 of them with an `AWS/Usage` usage metric): Sandbox's Studio app quotas read 10 per type for
  the types in use (`L-71FAF417`, `L-2733D4D5`, `L-656A17FA`), processing on `ml.t3.medium` 10, and Stage
  17's three 20, 8 and 8; the other accounts read AWS's default for the same codes, **0 for `ml.m5.xlarge`
  training and for `ml.m5.large` endpoints and transform**, 4 for `ml.t3.medium` processing and 6 for each
  Studio type. The 14 days of usage metrics peak at 3 of 10 apps of one type and 1 processing instance;
  Sandbox's VPC at 24 of 50 interface endpoints; Production's VPCs at 3 of 5 every hour. The Elastic IP
  and gateway-endpoint quotas carry no usage metric.
- **9.2 — [Claude⚡] Set CloudWatch alarms** on each at 80 %, pointing at the request-increase path.
  **Applied in Production 2026-10-18**: `awsds-prod-quota-vpcs-per-region`, the one quota of 9.1 here with
  a usage metric and a measured approach. **Applied in Sandbox the same day** by the orchestrating
  session: five alarms, the three Studio types, the processing type and the VPC's interface endpoints.
  Each alarm
  reads its quota back from Service Quotas by code (Lesson 38), takes the quota's own usage metric and
  divides by `SERVICE_QUOTA()`, so an increase needs no apply. An 80 % alarm cannot see a quota of 0,
  which refuses the first use before any datapoint: reading the quota before a stage's first use is the
  control there, and Staging's and Production's zeros are Stage 9's to read before its first job.

### 10. Write `./aws/observability.py`

**Action:** a read-only instrument for this stage. **Why:** every other stage since 2 is pre-instrumented
and this one is not. **Explanation:** the checks are cheap because the facts are all `describe`-shaped.

- **10.1 — [Claude] Write the checks**: **`OB-1`** every log group this project creates carries an explicit
  retention (the sweep 3.1 is otherwise trusted to have done); **`OB-2`** the CloudTrail bucket's lifecycle
  is ≥ 90 days, which is `INV-14` made mechanical rather than remembered; **`OB-3`** every alarm has a
  notification target that resolves; **`OB-4`** the backup plan covers every `[D]` instance's volume, by
  reading `layers.py`'s `[D]` rows rather than a second list (Lesson 14); **`OB-5`** each quota in 9.1 is
  under 80 % of its limit.
- **10.2 — [Claude] Add it to [`aws/INDEX.md`](../../../aws/INDEX.md)** with its profile and its snapshot
  path, in the same commit as the script.
- **10.1, 10.2 — Written 2026-10-17**, from a cloud session with no AWS credentials:
  [`aws/observability.py`](../../../aws/observability.py), its row, its question table and its section in
  `aws/INDEX.md`. `OB-1` reads the project's groups (the `/awsds/` and `awsds-` namespace, or the
  `Project` tag) apart from the services' own, whose never-expiring groups, 3.1's reading, are a note
  (`EXC-10`). `OB-2` is decided only by the `-` run in Log Archive's CloudShell, where the bucket is, and
  also holds the lifecycle to the lock's own retention. `OB-3` resolves each SNS action to a topic of the
  same account and Region with a confirmed subscription, a policy that admits CloudWatch and a key
  CloudWatch can use. `OB-3` and `OB-4` read `note` until steps 2 and 8 wire their first alarm or write
  their first backup plan, then `fail` per alarm or volume left out (Lesson 50); `OB-4` takes 8.1's plan,
  whose id starts `orgs/`, on its selection alone, since Management's opt-in governs it. `OB-5` adds the
  gateway endpoints' Regional quota to 9.1's list and reads each quota code's name back (Lesson 38).
- **First runs, 2026-10-18** ([log](../../log/log-stage-12-observability-finops.md)): the user's `-` run
  in Log Archive's CloudShell passed `OB-2`, the bucket as `INV-14` records it, and a laptop session's
  run over the five `awsds-infra-*` profiles, the environment down, gave every verdict predicted:
  `OB-1` and `OB-5` pass, `OB-3` a note for Production's three alarms and Sandbox's two, none with an
  action, and `OB-4` a note for the `[D]` hosts' four volumes. No call failed. Validation 4 waits on
  steps 2 and 8.
- **After the Production apply, 2026-10-18**: `OB-3` reads `awsds-prod-proxy-refusals` and
  `awsds-prod-quota-vpcs-per-region` `resolves` (`awsds-prod-alerts`, 1 confirmed subscription, admitted
  by `CloudWatchAlarmsOfThisAccount`, no key), and **fails** in Production and Sandbox for the five alarms
  that still notify nobody, the half-built state Lesson 50 asks the check to name (`EXC-19`). Exit 2, no
  call failed.
- **After the Sandbox apply, 2026-10-18T20:58:19Z**: Sandbox's five quota alarms read `broken`, their
  topic holding *"no confirmed subscription (1 pending)"* until the user confirms the e-mail; the two
  warehouse alarms and Production's three `[D]` hosts' still notify nobody. Exit 2, no call failed.
- **After the warehouse apply, 2026-10-18** (the orchestrating session's reading, `awsds-infra-sandbox-1`):
  Sandbox's seven alarms `broken` on the unconfirmed subscription, the *"notifying nobody"* line gone.
  Production's three `[D]` hosts' alarms are the only unwired ones.
- **After the user confirmed the e-mail subscription, 2026-10-19T02:51:56Z**: `awsds-sandbox-alerts` holds
  one confirmed subscription and none pending, and `OB-3` passes in Sandbox, *"every alarm notifies a topic
  that resolves (7 alarms)"*. Production's three `[D]` hosts' alarms are the only `fail` (`EXC-19`).

### 11. Remove the keys whose fee buys no control

**Action:** decision due 6's A, B and D; its C is Stage 6f's 11.12, run in that stage's session. **Why:**
nine customer managed keys at 9.00 USD a month instead of seventeen at 17.00. **Explanation:** a key
pending deletion bills nothing and refuses every call, so each key is scheduled once nothing it encrypts is
still needed, or once the user has given up what remains (decision due 6). The undo inside the 30-day
window is [`kms-rotation.md`](../runbooks/kms-rotation.md) §X step 3.

- **11.1 — A, the proxy log's key.** [Claude] `production/networking/hub-anchors.tf` without
  `module "proxy_log_key"`: `/awsds/prod/proxy` loses its `kms_key_id`, `CKV_AWS_158` skipped inline.
  [Claude⚡] One apply of `production/networking/`, expected `0 to add, 1 to change, 2 to destroy`: the log
  group disassociated in place, the key scheduled for deletion, its alias deleted. Readings:
  `describe-log-groups` names no `kmsKeyId`; `describe-key` reads `PendingDeletion` and its
  `DeletionDate`; at the next hub sitting, the group takes new events. **Applied 2026-12-02 at 23:31:32 UTC**
  from the branch of pull request #421, as planned: no `kmsKeyId` on the group, the key `PendingDeletion`
  until 2027-01-01 23:31:28 UTC, the alias gone, a re-plan `No changes`. **The hub sitting's half read in R3
  on 2026-12-03**: new events from 21:59:31 UTC, and no read returns an event written before the apply, with
  no error and no call on the key (`SUP-498`). Those events are unreadable now, not at the window's end;
  whether a `CancelKeyDeletion` before 2027-01-01 23:31 UTC brings them back stays unmeasured: the user
  gave the events up on 2026-12-04, so the key is deleted on its date.
- **11.2 — B, the GitLab key folded into the registry key**, in three parts.
  - **11.2.1** [Claude] `production/foundation/gitlab-anchors.tf` puts both buckets' default under the
    registry key, read by its alias, so `production/registry/` comes before `foundation/` in a rebuild from
    nothing (`registry/` reads no other slice). The output `gitlab_buckets_key_arn` carries it to
    `tooling/`, whose host role lists both keys and whose `config/gitlab.rb` takes the registry key, and to
    `pki/publish.tf`'s certificates. The data volume stays under the GitLab key. [Claude⚡] With GitLab
    stopped, in this order: `production/foundation/` (`-var-file` on the project folder's
    `secrets/alerts.auto.tfvars`), the two buckets' encryption changed in place;
    `production/tooling/` (`secrets/saml.auto.tfvars`), the host role's policy and the object
    `config/gitlab.rb` changed, the volume untouched; `production/pki/`, the published certificates. GitLab
    names no key in its uploads (`gitlab.rb.tftpl`), so from the first apply its writes take the
    registry key, and the host role must hold that key before the host starts again. Readings:
    `get-bucket-encryption` on both buckets and `head-object` on `config/gitlab.rb` and `pki/` name the
    registry key. **Applied 2026-12-02 from 23:32 to 23:34 UTC** from the branch of pull request #421, with
    GitLab stopped: `foundation/` and `tooling/` 2 changed each, `pki/` 3, the instance and the volume
    `no-op`, every reading as above and each slice re-planned `No changes`.
  - **11.2.2** At a GitLab sitting: the objects written before 11.2.1 copied onto themselves under the
    registry key, `config/` and `pki/` excepted; the data volume moved by
    [`gitlab.md`](../runbooks/gitlab.md) §B's backup, destroy, re-apply and restore (5.3's path), with
    `tooling/main.tf`'s volume on `gitlab_buckets_key_arn` in the same change. Read 2026-12-02: 1,578
    current objects in the objects bucket (`artifacts/` 1,574, `pages/` 3, `uploads/` 1, 119.7 MB), and the
    backup bucket's six backups, which expire instead. **Done in R3**: the objects copied on 2026-12-03 from
    23:04 to 23:17, 1,413 of them (`SUP-499`); the volume moved from 23:59:07 that day to 00:14:22 on
    2026-12-04, the restored sign-in page 15 min 15 s after the destroy began (the log).
  - **11.2.3** Once no object under the GitLab key remains (each backup expires 30 days after its upload).
    Both buckets are versioned, so a version made noncurrent by 11.2.1 or 11.2.2 stays under the GitLab
    key for 90 days in the objects bucket and 7 in the backup bucket (their lifecycle, read 2026-12-02),
    unless the user gives those versions up as decision due 6 gave up the state's:
    the host role drops the GitLab key, `module "gitlab_key"` leaves `foundation/`, whose apply schedules
    the deletion, and DLM's snapshots of the old volume are deleted by hand, as 5.3's were. **Done
    2026-12-04**, the user giving the leftovers up: `tooling/` at 00:20, `foundation/` at 00:21 (the key
    `PendingDeletion`, deleted 2027-01-03 00:21:26 UTC), the seven snapshots at 00:22.
- **11.3 — D, the state keys.**
  - **11.3.1** [Claude] The five bootstrap `main.tf`: the bucket's default `aws:kms` under
    `kms_master_key_id = "alias/aws/s3"`, the AWS managed key by its alias, since a configuration without
    the attribute keeps the old key (`SUP-492`), and the bucket-policy statement `DenyObjectsToAllButTheStateRoles`, a deny on
    `s3:GetObject*`, `s3:PutObject*` and `s3:DeleteObject*` to every principal outside
    `AWSReservedSSO_InfrastructureAccess_*`, `awsds-deploy-*` and `awsds-*-runner-deploy`. Object actions
    only, so the bucket's configuration stays with IAM (Lesson 18). `scripts/tfhygiene/backend.py` names no
    key and writes `encrypt = false`, since the S3 backend sends `AES256` for `encrypt = true` without a key
    (its source at 1.17.2), except for `production/pki/`, which keeps D36's key. A slice initialised before
    refuses a plain `init` (*"Backend configuration changed"*): `scripts/slices.py` and
    `check-gitlab-mirror.py` pass `-reconfigure` when the saved configuration is at the same bucket, key
    and region (`backend.reconfigure_flag`), and an `init` by hand takes it once. `./aws/tf-backends.py`
    reads the default in `BK-2` and the deny in `BK-8`, each a note until the account's apply below.
  - **11.3.2** [Claude⚡] Per account, Staging first as the pilot, then Sandbox, Data Governance, Identity
    and Production, every other session told and none planning in that account meanwhile: (1) `bootstrap/`
    applied, expected `0 to add, 2 to change`, the encryption configuration and the bucket policy; (2) every
    current object whose `head-object` names the old key copied onto itself with `copy-object
    --server-side-encryption aws:kms` and no key id, which is `aws/s3`, the bootstrap's own state among them
    and `production/pki/`'s excepted; (3) the readings: each current object's `SSEKMSKeyId` is `aws/s3`'s
    ARN, `get-bucket-encryption` reads `alias/aws/s3` and `bootstrap/` re-plans `No changes` (`SUP-492`'s open
    half), `BK-2` and `BK-8` pass, a slice re-plans `No changes`, and a principal outside the list is
    refused by the bucket policy, the negative control: a `get-object` as the `DeploymentManagerAccess`
    persona (profile `awsds-deploy-staging`, a login of its own) names *"an explicit deny in a
    resource-based policy"*. The persona's own `DenyTerraformStateAccess` denies the call too, and AWS names
    one policy type, so only that wording proves the bucket's deny (`SUP-497`, Lesson 20). Identity and Data
    Governance hold no `aws/s3` yet: S3 creates it at the first
    write, so their rewrite is the measurement. A deploy role's read is a reading from the laptop, which
    cannot assume the role (`OnlyTheDeployRunner`): no ceiling denies a KMS action, `aws/s3`'s policy admits
    every principal of the account through S3, and the identity policy grants `s3:GetObject` on
    `state_read_keys`. Its measurement is the account's next pipeline leg, Staging's at the next promotion,
    before Sandbox's and Production's rewrite; the old key stays until 11.3.3, so a refused read is undone by
    copying the objects back under it. Identity and Data Governance have no reader but `InfrastructureAccess`
    and wait on no leg. **Staging run 2026-12-02** from `main`: `bootstrap/` applied at 23:57:35 UTC and the
    nine objects copied from 23:58:14 to 23:58:31 UTC, each reading `aws/s3`; `get-bucket-encryption` reads
    `alias/aws/s3`, `bootstrap/` and `foundation/` re-plan `No changes`, `BK-2` and `BK-8` pass. The apply's
    own state write landed under the old key two seconds after `PutBucketEncryption` (`SUP-494`), and the
    rewrite carried it. The deploy role's read ran in R3's Staging leg on 2026-12-03: CloudTrail's `Decrypt`
    events hold `awsds-deploy-staging` through `fas.s3.amazonaws.com` on Staging's `aws/s3` at 22:42:59,
    22:43:26 and 22:43:59 UTC, no error (the log). The negative control ran 2026-12-03 at 19:19 UTC: the
    persona's `get-object` of `staging/egress/terraform.tfstate` was refused *"with an explicit deny in a
    resource-based policy"*, which only `DenyObjectsToAllButTheStateRoles` can be, the infrastructure user's
    read of the same object having passed at 19:08 UTC. **Identity and Data
    Governance run 2026-12-03**: both `bootstrap/` applied at 00:44 UTC and the seven objects copied by
    00:45:02 UTC, each reading `aws/s3`; the bootstraps and a second slice in each account re-plan `No
    changes`, `BK-2` and `BK-8` pass. Both accounts' `aws/s3` was created at 00:40 UTC by a `describe-key` on
    its alias, before the rewrite (`SUP-495`).
  - **11.3.3** Once every worktree has merged `main` and a sweep finds no current object under an old key:
    [Claude] `deploy-role` `v0.6.0` without `UseTheStateKey` and its alias, its four callers;
    `production/foundation/deploy-anchors.tf` without `DecryptTheRegistryState` and its alias; the five
    bootstraps without the key, the alias and their two outputs; the comments that name the key
    (`data-governance/data/data.tf`, `sandbox/data/data.tf`, `aws/datalake.py`, `pki-key.tf`).
    [Claude⚡] The callers' applies, then each bootstrap's, which schedules its key's deletion. The
    noncurrent versions written before the rewrite become unreadable with it (decision due 6). **Done
    2026-12-04** from the branch of pull request #455, the user naming the applies in chat after the
    auto-mode classifier refused `production/foundation/`'s: `deploy-role-v0.6.0` tagged;
    `staging/foundation/` applied at 15:38 UTC, 1 changed, and `production/foundation/` at 15:45, 2 changed,
    each re-planned `No changes`; `sandbox/foundation/` and `sandbox/workflows/` planned `No changes` on the
    new tag and not applied. A sweep right before each bootstrap's apply read every current object under the
    account's `aws/s3`, `production/pki/`'s under D36's key. The five applies, 15:46:12 to 15:48:04 UTC, read
    *"0 added, 0 changed, 2 destroyed"* each, wrote their own state under `aws/s3` and re-planned `No
    changes`. The five keys read `PendingDeletion`, deleted on 2027-01-03 from 15:46:11 to 15:48:04 UTC; no
    `tfstate` alias is left but `alias/awsds-prod-tfstate-pki`, and `./aws/tf-backends.py` reads *"0
    check(s) FAILED"*, `BK-2`, `BK-7` and `BK-8` passing. Nine customer managed keys stay enabled, 9.00 USD
    a month. Production's deploy role and runner read no state since that account's 11.3.2: from 23:30 UTC
    on 2026-12-03 to 16:53 on 2026-12-04, its `aws/s3` decrypted for `InfrastructureAccess` alone, so their
    first read under it, without the statements this step removed, is the next Production leg's.
    The worktree condition held for every live session; three worktrees without one,
    `agent-a8b3c0b11855e748a`, `stage-17-log-reads-c5d8e8` and `stage-17-passo-0`, still lack pull request
    #421, so a state write from them fails, and their removal is the user's.
- **11.4 — C, `awsds-data-project`**: Stage 6f's 11.12. `data-governance/publishing/`'s destroy scheduled
  the key at 22:00:50 UTC on 2026-12-02, its alias deleted with it; `describe-key` read `PendingDeletion`,
  `DeletionDate` 2027-01-01 22:00:50 UTC, at 22:02:54 UTC. The projects bucket it covered was emptied and
  moved to SSE-S3 first (Stage 6f's log).

---

## Decisions due

1. **The proxy status-check alarm's action** (2.2, the `[D]` half). As it stands the alarm is in `ALARM`
   every hour the hub is stopped, so an SNS action notifies at every `make hub-down`. (a) Wire it as it
   is; (b) make its missing data `notBreaching`, as the tunnel's and GitLab's are, and accept that a
   stopped proxy and a dead one read alike until a session starts it; (c) leave it unwired by decision
   and teach `OB-3` the exception. **Recommended: (b).** Stopping the proxy is D11's idle state rather
   than a failure, and the failure the `breaching` setting guarded against, a session that needs a
   stopped proxy, is already an error: a spoke's `make up` refuses while the proxy is stopped
   (`scripts/slices.py`, 6c step 7.2 as 6g decision 2 left it).
   **Taken 2026-11-17 by the user as (b)**, the option *"Dados ausentes como OK"* on a card at 22:52 UTC:
   `production/proxy/main.tf`'s `treat_missing_data` becomes `notBreaching` in 2.2's `[D]` apply, with the
   alarm's action, and `production/observability/`'s dashboard text, which says the alarm reads `ALARM`
   whenever the proxy is stopped, changes with it. Both written 2026-11-21 and planned against the live
   hub, for the hub sitting's apply (2.2).
2. **D12's revision trigger fired** (2.1, 4.2): the bill exceeded the projection in August and in
   September. Raising the ceiling, cutting the session hours that dominate the bill, or wiring the budget
   (6e decision 6) are D12's to choose, the user's. The wiring was taken on 2026-11-17 (6e decision 6);
   the ceiling and the hours stay this decision's.
3. **The layer letters** (5.2, open question 4). The bill moves none. (a) Keep every letter; (b) demote
   `production/tooling/` to `[E]`, saving 4.96 a month, once Stage 7 step 8.2 has timed a restore.
   8.2 timed one on 2026-10-26, 24 min 16 s from the destroy to the sign-in page; after 5.3, (b) saves 2.56.
   **Recommended: (a)**, with (b) re-read against 8.2's time. The lever the bill names is the session
   hours, decision due 2's.
4. **The tunnel host's default size** (2.2, [D4](../decisions/D04-vpn-wireguard.md)). D4's `t3.nano`, the
   default in `production/vpn/variables.tf`, no longer builds on the current image: on 2026-11-21 its
   first boot's `dnf` was OOM-killed 25 s in on `al2023-ami-2023.12.20261120.0`, and update-motd's at 48 s
   (`SUP-405`, `SUP-406`). The host runs `t3.medium` since, the tracked `instance_type.auto.tfvars`'s
   selection (#353); a fresh clone, or that assignment commented out, still builds the nano. The hub runs
   at 0.0674/h on `t3.medium` against 0.0310 on `t3.nano`: going back saves 0.0364/h, 26.57 for 730 hours.
   (a) `t3.micro`, 0.0104/h, about 913 MiB and no zram: a cold dnf's 617 MiB and the boot's own use fit
   thinly, and with update-motd's cold dnf beside it they do not. (b) `t3.small`, 0.0208/h, about 1.9 GiB,
   outside the sizes the slice's variable and `runbooks/vpn.md` §S6 name (`t3.nano`, `t3.medium`, and
   `t3.micro` as §S5's fallback). (c) `t3.medium`, 0.0416/h, whose first-boot dnf took 37 s on 2026-11-21.
   (d) A module change that keeps `t3.nano`: `wireguard-v0.8.1` (#356), whose user data's step (0) writes a
   1 GiB swap file and masks update-motd before the first dnf, the proxy's user data carrying the same
   step. It changes no size, and no first boot has run with it: the first apply at the small size is the
   proof. With it, (a) builds too.
   **Taken 2026-11-22 by the user as (d), with `t3.nano`**, *"sim, põe o nano no #356"*, shortly after 01:00 UTC:
   the same PR comments the tracked file's assignment out, so `production/vpn/`'s apply on
   `wireguard-v0.8.1` builds D4's nano, and the hub runs at 0.0310/h against 0.0674. **Applied
   2026-11-22** from `13e277b4` at 01:14:51, and the first boot is the proof: `/swapfile` beside the
   nano's 415 MiB of zram, update-motd masked, step (1)'s `dnf` done in 65 s, `END` at 01:17:25, no OOM
   line. The proxy's host, `i-071bcc561f75b51d7` of 2026-11-21, predates #356 and still ran on 2026-12-03
   (the log): the apply that gives it step (0) replaces the estate's single internet exit, so it is owed
   apart from a sitting that needs the proxy.
5. **The KMS keys' monthly fee** (4.2's KMS line, read key by key on 2026-11-30). Seventeen customer
   managed keys bill 1.00 USD a key-month: 15.67 from 2026-11-01 to 29, 17.00 a full month, the requests
   inside the free tier. Every key rotates every 365 days; the first and the second rotation each add
   1.00 a month, and later ones add nothing: about 34 a month once all seventeen have rotated once
   (2027-11-11), and 51, the ceiling, after the second (2028-11-11). The options combine, and (c)'s two
   forms exclude each other. All three, (c) on SSE-S3, leave 9 keys at 9.00 a month, held there by (a)
   until about 2033: 8 a month saved today, 25 from 2027-11 and 42 from 2028-11. A key that (b) or (c) removes leaves (a) less to save, and with (c) the five bootstrap state
   keys leave (a)'s list.
   (a) A rotation period of 2560 days, the maximum, on every key. Rotation stays enabled, so `KMS.4` and
   `CKV_AWS_7` still pass, and the update is in place, re-encrypting nothing. It saves nothing today, 17 a
   month from 2027-11 and 34 from 2028-11, and holds each key at 1.00 until about 2033 and at 2.00 until
   about 2040; the 3.00 ceiling, which the 365-day period reaches in 2028, comes after. The work: a
   `kms-key` version with the variable, the two modules that wrap it (`consumer-data` carries unreleased
   changes on `main`), the five bootstrap `main.tf` and `pki-key.tf`, and fifteen in-place applies before
   2027-08-15, the first rotation; `data-governance/publishing/`'s key is left to Stage 6f's 11.12. The
   next rotation date each key reads after its apply is the measurement no page gives. A date that has not
   moved has a way out with rotation on: rotation disabled and enabled again dates the next one from the
   new enable date. Rotation disabled saves what (a) saves until about 2033, and more after. It gives up
   only the schedule: `RotateKeyOnDemand` rotates a key at will, with rotation on or off, up to 25 times
   per key, billed as an automatic rotation is, the key's ARN and any schedule unchanged. The three keys
   `consumer-data` makes withhold that call from IAM, their administration statement naming no
   `kms:RotateKeyOnDemand`; the other fourteen delegate `kms:*` to their account. Rotation disabled costs
   seven inline `CKV_AWS_7` skips, one per `aws_kms_key` block, and a failed `KMS.4` per key once the FSBP
   standard is back (`EXC-14`), where disabling the control turns `awsds-fsbp-only` custom (Stage 5a 13.3).
   (b) Retiring a key whose reason is soft, 1.00 each. `awsds-data-project` leaves with Stage 6f's
   rollback (11.12). `awsds-prod-proxy-log`: the log group back on CloudWatch Logs' own encryption, and the
   365 days already written (5.7 MB) unreadable once the key is deleted, unless exported first.
   `awsds-prod-gitlab` folded into `awsds-prod-registry`: both are D14's supply chain, so the option the
   separate key preserves survives; GitLab's two buckets and its data volume are re-keyed, the volume by
   snapshot copy, and the old key stays until the snapshots under it expire. ECR cannot re-key a
   repository, so the merge runs only in that direction.
   (c) The state keys. The five `awsds-<env>-tfstate` buckets on SSE-S3, with a bucket-policy deny on
   reads by any principal outside the roles that read state today, save 5.00; a state read then leaves no
   `kms:Decrypt` management event, and S3 data events, Stage 11's, become its only record. One state key
   shared by every account saves 4.00, puts every account's Terraform behind one key in one account,
   and names that account's key ARN in every backend. The PKI key stays in either (D36). An old state
   key deleted after the 90 days its noncurrent versions are kept takes no readable history with it.
   Not among the options: a data or project key shared across accounts, or merged with another key in its
   account. The data key withholds every cryptographic action from IAM (D31); a target's project role
   reaches none of its account's keys (D13, amended 2026-11-11); one key across Staging and Production
   puts Staging's roles over Production's data; and `docs/GOVERNANCE.md` §Encryption declined the lake's
   key across the account line. Nor a key replaced by a new one to reset its fee: it saves nothing over
   rotation disabled, nor over (a) before about 2033, and both keys bill until the old one can go, once
   nothing under it is needed: after the state's 90 days of noncurrent versions, the proxy log's 365
   days, or a copy of every object and volume it covers. ECR and CodeArtifact take a key only at creation (neither API updates it), so the registry
   key's replacement recreates its repositories and its domain.
   **Recommended: (a)**, at the next sittings that apply those slices, since the trajectory is the larger
   cost; (b)'s first item with 11.12, when the user calls it; (c) not now, the most work in the list,
   every account's bootstrap and every backend, for 4.00 to 5.00 a month.
   **Taken 2026-12-02 by the user as rotation disabled on every key**, *"Peço desligar a rotação em todas
   as chaves"*, with a runbook for rotating a key by hand ([`kms-rotation.md`](../runbooks/kms-rotation.md))
   and the gap recorded in [`institutional-delta.md`](../institutional-delta.md). `kms-key` `v0.2.0` makes
   `enable_key_rotation` a variable, off by default; `consumer-data` `v0.7.0` and `sagemaker-prereqs`
   `v0.17.0` take it, and the six bootstrap keys set it. `staging/data/` and `production/data/` carry it to
   their applies after R3, and `awsds-data-project` keeps its rotation until 11.12 deletes it; the first
   rotations due among those three are 2027-10-22 and 2027-10-26 (read 2026-12-02). Applied 2026-12-02
   from the branch of pull request #416, thirteen slices from 19:37 to 19:45 UTC, each re-planned `No
   changes`: fourteen keys read `False`, none had rotated, and the two `studio/` slices' person-session
   policy stayed at `v2` (`SUP-356`).
6. **The keys whose fee buys no control** (decision due 5's (b) and (c), read key by key on 2026-12-02).
   With rotation off, seventeen keys bill 17.00 a month, flat. Four removals, 1.00 each unless stated:
   (A) `awsds-prod-proxy-log`, whose policy delegates `kms:*` to IAM and grants the logs service alone:
   the log group back on CloudWatch Logs' own encryption. (B) `awsds-prod-gitlab` folded into
   `awsds-prod-registry`, both D14's supply chain: GitLab moved to another account without the registry
   then re-encrypts its buckets there. (C) `awsds-data-project`, with Stage 6f's 11.12. (D) The five
   `awsds-<env>-tfstate` keys, 5.00: the bucket's default becomes the AWS managed key `aws/s3`, and a
   bucket-policy deny names the roles that read state. D is not (c)'s SSE-S3: the bucket stays SSE-KMS,
   so a state read still leaves a `kms:Decrypt` event naming its reader, at no monthly fee; `aws/s3`'s
   policy admits every principal of its account through S3 (read 2026-12-02), so the bucket policy
   decides the readers. Its list is CloudTrail's: every `Decrypt` and `GenerateDataKey` on a state key
   in the history read on 2026-12-02 came through S3 as `InfrastructureAccess`, `awsds-deploy-staging`,
   `awsds-deploy-prod` or `awsds-deploy-devenv-sandbox`, and the deploy runner's role reads
   `production/registry/`'s state by Stage 8 decision 14. Nine keys remain, 9.00 a month.
   **Taken 2026-12-02 by the user as all four**, *"Vamos implementar A, B, C, e D"*. On the history each
   key leaves behind, two answers on a card: the proxy log's key is scheduled by the apply that removes
   it, *"Abrir mão, 30 dias de volta"*, so its 365 days of events read only while the deletion can be
   cancelled; each state key is scheduled right after its account's objects are rewritten, *"Agendar
   logo, 30 dias de volta"*, so once the window ends only versions written after the rewrite restore a
   state. C runs in Stage 6f's session; step 11 executes A, B and D.
7. **The interface endpoints no session calls** (4.3's endpoint line, read endpoint by endpoint on
   2026-12-01). Every interface endpoint created from 2026-09-07 to 2026-11-24, 1,143 found by their
   `CreateVpcEndpoint` events, was read in `AWS/PrivateLinkEndpoints`, in CloudTrail's `vpcEndpointId`
   over the trail's 90 days and in the last 30 days of flow logs
   ([the log](../../log/log-stage-12-observability-finops.md), 2026-12-03). Seven services' endpoints
   carried no call a feature needs. In Sandbox's 33 sessions, `ecr.api`, `ecr.dkr` and `sagemaker.studio`
   carried no connection, `ec2` four in the session of 2026-09-09, and `secretsmanager` one refused
   `GetSecretValue`; none of the account's 6,043 ECR events passed the VPC's endpoints (`SUP-241`). In
   VPC-SharedServices' 27, `athena` and `lakeformation` carried none, and in Staging's 10 and
   VPC-Workloads' 8, `secretsmanager` none. `sagemaker.runtime` carried nothing in Sandbox and `s3tables`
   six refused `ListTableBuckets` on 2026-09-20, each the call of a sitting that can name it.
   `ec2messages` carries a burst at each SSM agent's start, although the agent uses `ssmmessages` from
   3.3.40.0 by AWS's page (`SUP-496`).
   (a) Remove the seven and make `sagemaker.runtime` and `s3tables` Sandbox's optional groups. Those
   endpoints held 1,750 of the period's 5,783 endpoint-hours, 17.50 USD; with every slice up the estate
   runs eleven fewer, 0.370 USD an hour against 0.480, and a Sandbox session 0.110 against 0.180. No
   policy names an interface endpoint. The house image's literal keeps the removed services' names until
   its next release, so a space's call to one times out instead of leaving through the proxy; no space
   made one in the period.
   (b) `ec2messages` out of `sandbox/egress` and `production/egress` as well, after a sitting that reads
   GitLab's and the runners' Session Manager shells and a space's remote access without it: 0.010 an hour
   per VPC.
   (c) Keep the set.
   **Recommended: (a)** now, (b) after its sitting.
   **Taken 2026-12-03 by the user as (a)**, *"Sim, faça o corte agora"*, (b) left to its sitting.
   `vpc-egress-v0.20.0` drops `ecr.api` and `ecr.dkr` from the module's core and adds the groups
   `sagemaker-runtime` and `s3tables`. `sandbox/egress` pins it and leaves `sagemaker.aws` off the DNS
   Firewall's list; `production/egress` overrides the core without `athena` and `lakeformation`; and
   `staging/egress` and `production/workloads-egress` drop `secretsmanager` on `v0.17.0` (pull request
   #427). Planned on 2026-12-03 with the four slices down, nothing applied: Sandbox 20 to add and 11
   endpoints, 36 and 27 with every group; Staging and VPC-Workloads 17 and 8 each; VPC-SharedServices 10
   and 10. Each `[E]` slice takes its set at its next `make up` from `main`. Owed
   ([`waiting-on-the-user.md`](../waiting-on-the-user.md)): the house image's next release with the 60
   names of `no_proxy_all_groups` (`DE-3`, `DE-5`, `GM-4`), GitLab's bypass literal without the four names
   of `athena` and `lakeformation` (`SC-11`), and (b)'s sitting.

## Cost

Priced 2026-10-18 from the Price List: the `AmazonCloudWatch` offer for `us-west-2` (published
2026-10-07T11:55:40Z) and the dashboards' global `aws-other` offer (`docs/PRICING.md` §6). Nothing here
bills by the hour.

| What | Count | USD/month |
|---|---|---|
| Dashboards, 3.00 each past the three free ones of up to 50 metrics, counted once per bill | 2 | 0 |
| Standard alarms, 0.10 each past the ten free ones | 7 (5 existed in the readable accounts) | 0.40-0.70 |
| Custom metrics from the two filters, 0.30 each past ten free, metered only for hours with data | 2 | 0 |
| The Sandbox topic, its e-mails and the Logs Insights scans of a dashboard view | 1 | 0 |

The low end assumes Management's two alarms, `RootActivityCount` (Stage 1a) and `IdentityCenterChangeCount`
(Stage 1b), are the only others; the high end bills every new alarm. A fourth dashboard anywhere in the
organization would cost 3.00 a month.

## Deliverables

- Dashboards per environment and one for the hub, every panel on a `[P]` source.
- Alarms wired to a human, each provoked once.
- Explicit retention on every log group, with `INV-14`'s floor respected.
- **`cost-model.md` rewritten from an invoice** rather than patched — the stage's central artifact.
- A backup plan with Vault Lock, cross-region copies, and three tested RTO numbers.
- **`./aws/observability.py`** — the mechanical half this stage did not have.

## Validation

1. Provoke one alarm per class and confirm the notification arrives (2.4).
2. Restore one backup of each kind (8.4) — a restore that has never run is not a backup.
3. Diff `cost-model.md` before and after 4.2; every changed row names the invoice line that changed it.
4. Run `./aws/observability.py`, and `python3 aws/observability.py -` in Log Archive's CloudShell for
   `OB-2` — `OB-1`..`OB-5` pass.

## Risks

- **Shortening the CloudTrail lifecycle below the 90-day lock is unrecoverable** (3.2, `INV-14`).
- **Vault Lock is the second irreversible control in the estate** — read its own documentation on the
  compliance-mode transition before applying, not after.
- **A dashboard on an `[E]` id empties at the first `make down`** (Lesson 4) — 1.3 is the control.
- **The unused-access analyzer bills per resource** like Stage 11's internal-access one; read the price
  before enabling it standing (Lesson 6).

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
