# Stage 11 — Data protection and DLP

| | |
|---|---|
| **Status** | **Pass 0's readings are taken and pass 1 is written, not applied** (2026-10-18). [`threat-model.md`](../threat-model.md) drafts 3.1 to 3.7 and 2.1.2's resource types as `TM-01`..`TM-21`, and `TM-22`..`TM-24` carry the channels the upstream readings of 2026-10-18 opened: an ODBC driver reading project data to a laptop, the SageMaker Data Agent, a project connection to an Iceberg REST catalog outside the organization (PR #189). AWS's pages answered their mechanisms on 2026-10-20: the driver queries as the project role, the agent's calls are the project role's and AWS names a deny and a domain switch that stop it, and no IAM key reaches a connection's type; decision 12 gained Lake Formation's RLS policies the same day, which narrow an all-rows `SELECT` where a data cells filter does not. The outside column is the user's Audit snapshot of 2026-10-17 (2.1.1), whose one active finding beyond `INV-16`'s shape, the Sandbox project key, is `TM-21` and `EXC-18`: `sagemaker-prereqs-v0.6.0` narrows it, applied on `sandbox/sagemaker/` on 2026-10-19 with Stage 17's 1.3, and a snapshot in Audit reading the finding `RESOLVED` closes it. Read on 2026-10-18 ([log](../../log/log-stage-11-dlp.md)): the lake CMK's decrypt list (2.1.5's key half), RAM refusing outside principals on the lake shares (`allowExternalPrincipals: false`), and `TM-17`'s identity half, where the project role's managed policy admits `sqs:SendMessage` to any other account's `airflow-celery-*` queue; `./aws/dlp.py` took its before-run and gained `DP-8` for 5.6. Pass 1's filters and filtered grants create nothing until the user names the filtered principal in Sandbox (step 2's choice, same log). The inside column and the residuals of steps 4 to 6 are pending. 3.1's re-reading opened `TM-01` (a `dstdomain` without `-n` matching an address by its reverse name) and `TM-03` (hosts third parties control under the compute plane's `.amazonaws.com` entry). **The egress-control leg is monitoring, not building** — [D38](../decisions/D38-single-egress-hub.md) and [6c](stage-06c-networking-hub.md) build the single proxied egress, and this stage inherits a **Squid access log** in CloudWatch, `/awsds/prod/proxy` in Production, as the evidence its threat model reasons over; it has no export until step 5.1 settles the mechanism (6c decision due 4). **3.1's answer is retaken for the third egress shape**, *no default route plus an explicit proxy*, in which the raw-address row flips from **accepted** to **closed by route**. **The proxy sees destination and volume, never content** (CONNECT without interception): domain fronting through an allowed CDN host is an accepted residual, and the client plane's DNS-tunnelling residual is accepted under the endpoint-DLP premise; both belong in the threat model rather than in a control. **The per-VPC DNS firewall no longer filters the internet** — an explicit-proxy client never resolves one — and now closes the recursive resolver as an exfiltration channel, a detection feed this stage reads. **There is one Interactive account**: Macie's member set, the data-event trails on `awsds-<env>-smus-projects` and the exfiltration alarm's writer list all lose their Development half. **`TM-01` was measured on 2026-11-21** with the probe the user chose on 2026-11-17 over the `-n` flag ([log](../../log/log-stage-11-dlp.md)): from a Sandbox space the proxy admitted `CONNECT 54.213.164.60:443`, whose reverse record ends in `.amazonaws.com`, with `200 TCP_TUNNEL`, and refused a CloudFront address with `403 TCP_DENIED`. The user decided `-n` on the allow-list planes the same day, and it is written in `render-squid.sh.tftpl`, read apart from the names by `./aws/proxy.py`, and planned against the live hub, `1 to add, 2 to change, 1 to destroy` (PR #351). **`TM-01` is controlled since 2026-11-22**: the hub sitting applied `-n` with the proxy's replacement at 23:51 UTC on 2026-11-21, `./aws/proxy.py --on-host` reads it under FLAGS, and at 00:20:41 UTC the user's re-probe read `54.213.164.60` `403 TCP_DENIED` with its reverse record unchanged, beside `pypi.org`'s `200` from the same space. **`TM-28` is controlled since 2026-11-23**: the `Interactive` OU's SCP carries `DenyAgentCoreBuiltInTools`, the layer the user chose, and both targets' fence `agent-registry` (6d decision 17), each applied on the user's word at 00:46 UTC and re-planned `No changes`; the battery's `--phase ou` read 62 as expected, 0 unexpected, 5 not measured, and the simulation the six tool actions `explicitDeny` by the organization ([log](../../log/log-stage-11-dlp.md)). **Decision 14 is taken since 2026-11-24** ([log](../../log/log-stage-11-dlp.md)): the user removed the network-isolation statement for the training, tuning and AutoML jobs and the model in Sandbox, Staging and Production (`TM-38`, accepted); `sagemaker-denies-v0.4.0` and `sagemaker-prereqs-v0.16.0` are tagged, the callers moved and every slice planned read-only (7.1 to 7.3, 7.6). The applies (7.4) ran from `main` on 2026-11-24, 04:45 to 04:47 UTC, on the user's word, and the battery read a training job without isolation authorized (xi yes); the lint (7.5) is `awsds-workflows` [PR #30](https://github.com/felipenoris/awsds-workflows/pull/30), merged as `8b14f6d`. 7.7 was read 2026-11-24: a project role may create an inference component, which carries an image of its own, on an endpoint configuration without a `VpcConfig`, and may create an Inference Recommender job. No statement covers either, and the user accepted the channel the same day (decision 15 (d), `TM-39`). |
| **Prerequisites** | Stages 5a, 6, 9 — by named input: Stage 5a's classification scheme (its step 2), the LF-Tags, the derived zones (its 9.2) and **decision 4's Athena outcome**; **`sample_trades` holds 12 synthetic rows since 2026-08-20** (Stage 5a's in-account load, user decision; step 2.3's callout carries the shape-and-volume caveat that survives); Stage 6's **D5 verdict** (its step 6), the grain (Stage 5a decision 6 / TIP), and the **remote-access residual its step 3.2 records**; Stage 9's producer path, outputs and results zones. **Stage 15 (GuardDuty base on org-wide) plus about a month of billing behind it; read its log for the exercised decision-1 path**, which is this stage's step 4 unblock (its step 5 settled that no administration role exists to carve out). Decision D6 is the strategy this stage executes |
| **Consumes** | [D5](../decisions/D05-sagemaker-egress.md), [D6](../decisions/D06-dlp-approach.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D19](../decisions/D19-derived-zone.md), [D22](../decisions/D22-data-governance-account.md), [D27](../decisions/D27-catalog-maintenance.md), [D31](../decisions/D31-approver-read.md) |
| **Proves** | — |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

**Forward constraint from D35:** the Sandbox side multiplies. The monitored-bucket list, the trail in
`sandbox/data/`, its rules and alarms and the Macie member set are all **per business unit** — write every
list as a map keyed by consumer (Stage 5a's rule), so unit 2 is a row, not a rewrite.

---

**Objective:** the data-specific detection layer, built on top of a working environment rather than before
it — and the honest ledger of what has no control at all.

**The client plane's egress control is this stage's to monitor, not to build.** A client on the monitored VPN profile has its *whole* internet run
through the cloud's single egress behind an institutional **HTTP/HTTPS proxy**, and **[6c](stage-06c-networking-hub.md)
builds it** — open question 23 is closed. What arrives here is a **Squid access log** in CloudWatch,
`/awsds/prod/proxy` in Production, carrying time, source, CONNECT host, status and byte counts. It has no
export: 6c decision due 4 (taken 2026-09-08 as (c)) leaves the mechanism to step 5.1, so until then the
author of the allow-list owns its record (Lesson 18) and a deletion is visible on the organization trail
(`./aws/proxy.py` `PX-4`, a note). That log is the evidence this stage's threat model reasons
over, and the two filters the objectives require (the proxy's list for people, SageMaker's stricter list
for notebooks) are **source-scoped Squid ACLs** rather than anything this stage creates. The closed circuit
it belongs to closes on the identity ([D39](../decisions/D39-access-by-identity.md)): an Identity Center
session granted only on institution laptops carrying endpoint DLP, plus the proxied egress while a laptop
is on the monitored profile. The lab models that premise and does not enforce it, and 3.4 writes its
residual (`docs/plan/institutional-delta.md`, the device-trust row).

**What is no longer in this stage:** the data perimeter (`docs/plan/architecture.md` §4.2) moved to Stage 1;
the detective services moved to the stage that first gave each one something to observe (principle 9):
Access Analyzer's free external half to 1b step 8.2, **GuardDuty to Stage 15**, **Security Hub to Stage 5a
step 13**. What remains is genuinely data-specific — plus step 2.1, where the analyzer switched on
in 1b is finally *collected on*: a service that emits findings nobody reads is Lesson 5.

## What this stage builds, and in which accounts

| Where | What | Layer |
|---|---|---|
| `data-governance/data/` (amended) | LF data cells filters + the filtered grants; the data-events trail; the `awsds-data-logs` delivery statements; EventBridge rules, SNS topic, alarms | `[P]` |
| `sandbox/data/`, and `production/data/` once Stage 9 writes it (amended, one module — every `consumer-data` caller that exists by then; `sandbox/data/` alone on 2026-10-18) | each consumer account's data-events trail on its monitored buckets; the mass-read rule + alarm + SNS; the filtered re-grants of step 2.1b | `[P]` |
| Management + Audit, by hand | Macie delegation, members and the discovery job; the internal-access analyzer; GuardDuty's two paid features org-wide | — (no slice, no profile) |
| `identity/org-policies/` (amended — decision 6) | the CloudTrail-tampering statement, through battery phases 1-3 | `[P]` |
| `aws/`, `docs/` | `./aws/dlp.py` (pre-written); the `GD-3` flip in `./aws/guardduty.py` (`VP-8` until the 2026-08-18 split); the `audit-iam-analyser.sh` second-analyzer expectation; the threat model `docs/plan/threat-model.md` | — |

**How steps 4 and 5 divide one problem, so they are not read as duplicates:** GuardDuty S3 Protection is
*managed anomaly* detection — it reads the S3 data-event stream itself, needs no trail, and decides what
"unusual" means; step 5 is *deterministic* detection plus the **forensic record** — named thresholds, named
principals, and log files that survive to be read. Enabling one does not discharge the other.

## Who executes each action

| Marker | Meaning |
|---|---|
| **[Claude]** | repository edits and read-only AWS calls — done without asking |
| **[Claude⚡]** | `terraform apply` or any AWS write — only after the user authorizes that specific action in chat, with the SSO user/account/permission set stated first |
| **[user]** | console/CloudShell acts in Management and Audit (no profile there, by design), the behavioural proofs run from persona sessions and the laptop, and the log entries the user writes |

Hand applies run as the **infrastructure user**: `awsds-infra-data` and `awsds-infra-sandbox-1` (the
lake and trail slices; `awsds-infra-prod` joins when Stage 9 writes `production/data/`),
`awsds-infra-identity` (the org-policies amendment). Every Macie,
analyzer and GuardDuty act is `AWS Control Tower Admin`, console or CloudShell, in **`us-west-2`** — the
Region ceiling does not exempt any of the three (open question 16's closure).

## Step numbers are identifiers, not an order

Four numbers are **stable addresses cited from other files** — `step 1` (the Macie scope) from
`docs/plan/cost-model.md`, D19 and D22; `step 2.1` from `docs/plan/cost-model.md`'s Access Analyzer row;
`step 4` from `docs/plan/cost-model.md`, `POLICIES.md` (the documented collision) and Stage 15 step 3;
`step 5` from Stage 5a steps 1.3, 4.3 and 9.2. They do not change. The sequence to work in is **five
passes**:

| Pass | # | What | Slice · layer | Applied as / by |
|---|---|---|---|---|
| **0** | 2.1 (first half), 3 | the readings: external findings triaged, the Stage 5a/6 outcomes collected, the threat-model skeleton | snapshots + paper | Claude reads; **user** runs the Audit snapshot |
| **1** | 2 | the filters: LF column/row/cell restrictions and the filtered grants | `data-governance/data/` `[P]` | `awsds-infra-data` |
| **2** | 5 | the record and the alarms: trails, rules, SNS, thresholds — and decision 6's SCP amendment | the `data/` slices `[P]`; `identity/org-policies/` | `awsds-infra-data`, `awsds-infra-sandbox-1`; `awsds-infra-identity` |
| **3** | 1, 2.1 (second half) | Macie delegated, members added, the job run and mapped; the internal analyzer created, read and retired | by hand in Management + Audit | **user**, `AWS Control Tower Admin` |
| **4** | 4, 6, 3 (close) | GuardDuty's two features against the real bill; the third-party question; the threat model finished | by hand in Audit; `docs/` | **user**; Claude writes |
| apart | 7 | decision 14: the network-isolation statement removed, its applies, the lint, the other creates that carry a network configuration | `terraform-modules/sagemaker-denies`; `identity/sso/`, `identity/org-policies/`, `sandbox/sagemaker/`, `staging/studio/`, `production/studio/` `[P]` | `awsds-infra-identity`, `awsds-infra-sandbox-1`, `awsds-infra-staging`, `awsds-infra-prod`, each apply named by the **user** |

Pass 2 before pass 3, deliberately: the trail is the forensic record, and Macie's first job plus the
simulated-exfiltration proofs should happen **on the record**. Pass 4 sits last because step 4 is decided
against a real GuardDuty bill — which exists only after **Stage 15** has run and billed for about a month
(its step 3 is what holds the plans off until here; the 2026-08-18 split moved all of this out of Stage 4
step 10) — and step 3's ledger wants every other answer in hand.

---

## To execute

### 1. Amazon Macie — discovery, scoped to where governed data actually sits

**Action:** delegate Macie to Audit, enable it in exactly the accounts that hold governed or derived data,
and run one scoped sensitive-data discovery job whose findings are mapped onto Stage 5a's classification
scheme. **Why:** discovery/classification is the first of D6's four problems — knowing *which* sensitive
data exists and where — and D19 says the interesting place is not only the lake: governed data re-surfaces
in the derived zones, which a Data-Governance-only scope would miss. **Explanation:** Macie bills S3 bucket
inventory per bucket-day (USD 0.0033, measured) in every member account, and discovery per GB inspected
(USD 1.00/GB, measured — the line that can dwarf the whole cost model), so membership and job scope are
both enumerated, never "the organization". The first 30 days per account are a free trial (Lesson 6: a
discount, not a measurement window).

- **1.1 — [user] Delegate from Management** — `AWS Control Tower Admin` → CloudShell, **`us-west-2`**:
  `aws macie2 enable-organization-admin-account --admin-account-id <Audit>`. **Delegating IS enabling** —
  the designation turns Macie on in Audit itself (documented), the same coupling as GuardDuty and Security
  Hub.
- **1.2 — [user] Add the members, one by one — auto-enable does not reach them.** In Audit (console →
  Macie → Accounts): **Add member** for **Data Governance and Sandbox Account 1** — the
  documented behaviour is that auto-enable covers **new** accounts only, and existing ones are added
  explicitly (the inverse of GuardDuty's `ALL`; verification (i)). Use the console flow, which lists the
  organization's accounts — the CLI (`create-member`) requires each account's **e-mail address**, which
  must never be copied out of `secrets/`. Set auto-enable for new accounts **on** (an account vended later arrives
  covered), **automated sensitive data discovery off** (decision 1). Management, Log Archive, Audit's
  siblings and Staging stay out — nothing governed sits in them. **Production joins the day Stage 9
  decides where its results land** (decision 3; `awsds-prod-derived` will not exist, since D19 revised
  removed the zone from `consumer-data`), and `awsds-prod-outputs` joins when decision 3 adds it.
- **1.3 — [user] Run one one-time discovery job from Audit**, every wizard field decided in advance
  (Lesson 16): scope = the lake buckets (`awsds-data-raw`, `awsds-data-curated`, the drop-box)
  **plus `awsds-sandbox-lake`**
  (on decision 3's map — Stage 16's permanent per-group store, the highest-value
  discovery target precisely because nothing in it expires) **plus each
  `awsds-<env>-smus-projects`**, which **is** the derived zone since the D19 revision, so this is D19
  practice (iv)'s carrier rather than an extra (see the callout after this step); **sampling
  depth** per decision 1 (the cost lever: GB inspected × USD 1.00); **managed data identifiers** = the
  recommended default set, no custom identifiers; job type **one-time** — re-run deliberately, never
  scheduled. **The wizard's discovery-results repository prompt is decision 2** — answer it from the log,
  not at the keyboard.

> **The projects bucket is the derived zone itself** (D19 revised: `awsds-<env>-derived` removed, the
> SMUS project path kept as the one designed destination). The Tooling blueprint gives each project an
> **enforced** Athena workgroup whose output location is `<domain-id>/<project-id>/dev/sys/athena/`
> **inside this bucket**, so query results computed over governed lake data land here. Two measured
> properties make it harder for discovery than the removed zone was:
>
> - **Nothing expires.** Versioning, a 90-day noncurrent expiry, MPU abort — and no rule on current
>   objects. The removed zone shed at 30 days; this one accumulates (open question 25).
> - **Deleting a project does not delete its prefix.** Five project prefixes stood against **one** live
>   project, one orphan carrying a whole `.git` tree and a notebook. So the scan target includes the work
>   of projects that no longer exist and that no console lists — the exact shape this stage cannot
>   discover for itself, which is why it is written down here.
>
> Both are **open question 25** (the expiry, and who reaps an orphan). If it is settled before this stage
> runs, re-read the scope: an expiry short enough would change what a discovery job over this bucket is
> even scanning.
>
> Consequence for **1.3**: the job scope names the bucket, not a prefix — an orphan prefix is invisible to
> any scope written from the live project list. Consequence for **step 5**: it belongs on the
> monitored-bucket map with the derived buckets, and it is the one whose data events will not thin out
> over time.
- **1.4 — [user] Route the findings**: in Macie's settings, turn on publication of **sensitive-data
  findings to Security Hub** (policy findings publish automatically once both services are on), and extend
  Audit's Stage 15 step 4 EventBridge→SNS rule to Macie findings — console-built, like the rule it
  extends.
- **1.5 — [Claude] Map the findings onto the classification scheme** (Stage 5a step 2): every finding
  lands on a level, or the scheme gains one — a finding that fits nowhere is a scheme defect, not a Macie
  defect. The mapping is a threat-model input (step 3).
- **1.6 — [Claude] Close the paperwork in the same sitting**: restate `INV-09` in `docs/AWS_STATE.md`
  (`macie` delegated to Audit; the count is the row's, ten principals and four delegations on
  2026-10-17, one more of each after whichever of this stage and Stage 15 lands first), re-run
  `./aws/org-trusted-access-services.py`, and run `./aws/dlp.py` (`DP-1`). **[user]** Record 1.1-1.4 in
  the stage log.

### 2. Lake Formation column, row and cell filters — entitlement tightened to the classification

**Action:** narrow the entitlement to the classification's grain — column restrictions through the LF-Tag
grants, row/cell restrictions through data cells filters — **within the classification-scoped grants
Stage 5a already enforces** (its 6.1, 2026-08-17: `restricted`/`personal` travel only on explicit grants),
replacing those explicit grants where the scheme demands finer than a whole column set. **Why:** fine-grained access is D6's second problem, and D13 is what makes any of it real: every
tabular read already goes through an LF-aware engine, so a filter granted here is enforced, not decorative.
**Explanation:** a data cells filter is a named, per-table object (column include/exclude list + a PartiQL
row expression), granted with `SELECT`; filters apply to reads only. Cross-account it follows Stage 9's
two-step: grant the filtered `SELECT` to the consumer **account** (with grant option), local regrant to the
reading principal. **The grain is Stage 5a decision 6's, not this stage's**: if the grain is the project,
the filter lands on project roles and says so; a row filter that silently applies to a role shared by four
people is Lesson 5 with a `WHERE` clause.

- **2.1a — [Claude] Write the filters in `data-governance/data/`** — `aws_lakeformation_data_cells_filter`
  on the tables whose classification requires one (start with the sample `curated` table: one
  column-restriction filter, one row filter), named `awsds-flt-<table>-<what>` — a contract with
  `./aws/dlp.py` (`DP-2`).
  Lake Formation's row-level security policies (API of 2026-10-13: `CreateRLSPolicy`, then
  `AttachRLSPolicy` to a resource for a principal, with an optional condition or as the default) are a
  second mechanism for the row half; no CloudFormation type or Terraform resource carries them (read
  2026-10-18, PR #189), so the filters stay `aws_lakeformation_data_cells_filter` and decision 12 weighs both.
> **What pass 4 measured on 2026-08-19 constrains this whole step.** The `restricted`
> column does not cross the account line **at all** under the default share: read as its own
> `InfrastructureAccess`, `curated.sample_trades` shows six columns in Data Governance and **five** in
> both consumer accounts — `counterparty` is filtered by the share's `classification ∈ {public,
> internal}` gate, before any persona is involved, because an account may pass on only what it received.
> So a data cells filter written here reaches a consumer only if the `restricted` grant is made in **two
> hops**: an explicit cross-account grant from Data Governance *with grant option*, then a local re-grant
> in the consumer account — and the local half is itself the pair of 2.1b below plus `DESCRIBE` on the
> resource link. A filter granted only on the producer side is invisible in the account that would use it.

- **2.1b — [Claude] Write the filtered grants**, replacing the corresponding explicit `restricted` grants
  in the Stage 5a share map: `aws_lakeformation_permissions` with the `data_cells_filter` block, to the consumer
  accounts with grant option; the consumer-side regrant is the consumer slice's, the pattern Stage 9 2.3
  writes for `production/data/` and has not run: in Sandbox, `consumer-data`'s `data_cells_filter_grants`.
  Column-only restrictions that the LF-Tag ontology already expresses stay on tag-scoped grants — one
  mechanism per dimension, stated in the module comments.
- **2.2 — [Claude⚡] Apply as `awsds-infra-data`, inside `DL-5`'s bracket** (read
  `DataLakeSettings.Parameters` before and after — every `data-governance/data/` apply can silently reset
  INT-11's values).

  > **2.1a and 2.1b are written and create nothing yet** (2026-10-18,
  > [log](../../log/log-stage-11-dlp.md)). `data-governance/data/filters.tf` declares
  > `awsds-flt-sample_trades-counterparty` (a column include list) and
  > `awsds-flt-sample_trades-trade-id-le-6` (a row predicate) with their grant to the consumer account,
  > all keyed on `filter_shares`, which is empty; `consumer-data` gains `data_cells_filter_grants`,
  > untagged. Both slices plan `No changes`; with Sandbox in the map the producer plans `4 to add`.
  > Two of 2.1b's premises do not hold: the share map carries **no** explicit `restricted` grant to
  > replace (4d's was revoked on 2026-08-19), so the filtered grant is a new one; and the filtered
  > principal is decision 12's. The apply, the module tag and the caller's pin wait on it.
- **2.3 — [user] Prove the filter pair from a consumer session**: the filtered principal's Athena query
  returns the restricted columns/rows and nothing else; the same table read with pandas against S3 still
  fails (Stage 5a's negative, re-run — the filter tightened the entitlement, not the perimeter). Record
  both.

  > **The row half needs rows, which is a dependency** (2026-08-19). Stage 5a applied
  > `curated.sample_trades` **empty** — created through the Glue API's Iceberg path, deliberately with no
  > Athena DDL in that account (its 4.1). A row filter over an empty table returns nothing whether it is
  > working or absent, which is Lesson 13 exactly. **So this proof depends on Stage 9's producer path
  > having written real rows** — the governed cross-account write, which is the only way data enters
  > `curated` by design (D22). The *column* half is unaffected: a column list discriminates all three
  > states on an empty table. If Stage 9's write has not run when this stage does, the row filter is
  > authored and its proof is deferred **in writing**, never quietly recorded as passed.
  >
  > **The table holds 12 synthetic rows since 2026-08-20** (Stage 5a's log, that date — the user's
  > decision, taken before 4e closed the in-account Athena path; the attempt also surfaced and fixed
  > the registration role's missing write ceiling, Lesson 34). Four distinct `counterparty` values over
  > five instruments and six trade dates, so the row filter has real variety to discriminate on. The
  > caveat that remains: the rows are synthetic and twelve — evidence at production *shape and volume*
  > still arrives only with Stage 9's write, and a filter proof over this table says nothing about
  > distribution-dependent behaviour.

### 2.1. Collect on IAM Access Analyzer — the external findings as input, the internal ones as an instrument

*Numbered 2.1, not 3: `docs/plan/cost-model.md` cites "Stage 11 step 2.1" and "step 4" by name.*

**Action:** triage every external-access finding, then answer "who *inside* the organization can reach the
governed buckets" with a deliberately short-lived internal-access analyzer. **Why:** the org external
analyzer has watched Stages 2-9 create every bucket, role, key, snapshot and file system — an unread
findings list is indistinguishable from an empty one; and an org-scoped external analyzer is **silent by
construction about access inside the organization**, which is exactly the movement this stage exists to
control (D6). The internal findings are the machine check of **D13** — that no execution role holds an S3
path under the catalog — because until now nothing tested a claim about policies this project itself wrote
(Lesson 18). **Explanation:** external stays free and org-wide; internal is **USD 9.00 per monitored
resource per analyzer-month (measured, `docs/PRICING.md`), charged at setup and then on the first of each
month, not prorated** — six resources would exceed the entire D12 ceiling — so the analyzer is an
enumerated-ARN instrument: created, read, recorded, deleted inside one month.

- **2.1.1 — [user] Regenerate the Audit snapshot** — `aws/cloudshell/audit-iam-analyser.sh` in Audit
  CloudShell. **[Claude]** Triage every `ACTIVE` finding: the INV-16 shape (`AWSReservedSSO_*` roles
  trusting the directory's SAML provider) is the expected whole set; anything else is a row in the threat
  model — answered, or explicitly accepted. **An accepted finding is archived individually and recorded;
  an archive *rule* stays forbidden** (INV-10 — a rule suppresses future findings silently).
  **Read 2026-10-17** ([`log-stage-11`](../../log/log-stage-11-dlp.md)): 49 findings, 46 `ACTIVE`. 45 are
  the INV-16 shape, A.1's rows plus the nine persona assignments and Staging's direct one; the 46th is
  the Sandbox project key, `TM-21` and `EXC-18`, which the user chose to narrow. The three `RESOLVED`
  findings are Staging's, two roles 6b step 2.1 unassigned and a key inferred to be the destroyed
  Development project key. **Read again 2026-10-21** (23:42:59Z): 49 findings, 45 `ACTIVE`, all of the
  INV-16 shape; the Sandbox project key now `RESOLVED`, the one change, which closes `TM-21` and
  `EXC-18`; no finding names Stage 18's projects bucket or key in `Staging`.
- **2.1.2 — [Claude] Read the five no-RCP resource types as perimeter, not as commentary** — Lambda, SNS,
  EBS volume snapshots, RDS DB and DB-cluster snapshots, EFS (`docs/plan/architecture.md` §4.2): for the
  data-bearing ones (the snapshots — closed preventively by 1c 7.5's unconditional denies), the external
  finding is not a check on the perimeter, it **is** the perimeter. The threat model says so per row
  rather than inheriting D19's "the perimeter contains it". (EFS used to be the third data-bearing
  member, closed by nothing; the NFS requirement's withdrawal — 2026-08-17, D24 with it — removed the
  filesystem, and the type is back to commentary.)
- **2.1.3 — [user] Create the internal-access analyzer in Audit** — console, **`us-west-2`**, zone of
  trust **Entire organization** (Audit is already the Access Analyzer delegated administrator; **only one
  org-level internal analyzer can exist per organization**). Resources by **exact bucket ARN** (account id
  and ARN pairs; prefixes are not supported): the map of decision 3 — recommended minimum: the three
  lake buckets of the map (`awsds-data-raw`, `awsds-data-curated`, the drop-box) and **every derived zone
  that exists at run time, which is `awsds-<env>-smus-projects` and not `awsds-<env>-derived`** ([D19 revised](../decisions/D19-derived-zone.md):
  the Interactive derived buckets were destroyed, and neither deployment target has a named results home
  until Stage 9 re-decides), plus `awsds-sandbox-lake`, which the map keeps. At USD 9 per
  resource-month the recommended minimum is **five resources, USD 45 for the month**. The charge lands at
  setup and again on each 1st (`docs/PRICING.md`), so the analyzer is created after 2026-11-01 and deleted
  before 2026-12-01: one charge for the month. No new principals
  arrive:
  `AWSServiceRoleForAccessAnalyzer` exists org-wide since 1b (Lesson 17, checked not assumed).
- **2.1.4 — [Claude] Amend the instruments in the same sitting**: `audit-iam-analyser.sh` expects the
  second analyzer (type `ORGANIZATION_INTERNAL_ACCESS`) while it lives; restate **INV-10** in
  `docs/AWS_STATE.md` — and restore both when 2.1.6 deletes it.
- **2.1.5 — [Claude] Read the findings against the two decisions they exist to test**: **D13** — no
  finding may show an execution role, persona set or blueprint-provisioned role reaching a registered
  bucket outside the designed branches; **D19** — the derived buckets' reader list matches the design.
  **Two boundaries, stated so a clean report is not over-read**: the analyzer sees the S3 layer *under*
  the catalog — precisely the bypass D13 closes — and says nothing about LF-Tag entitlements; and **KMS
  keys are not an internal-access resource type**, so D31's "who can decrypt the derived CMK" is verified
  by reading the key policy's enumerated `Decrypt` list (Lesson 22's shape), not by the analyzer.
  **Read ahead on 2026-10-17** (`alias/awsds-sandbox-project`, by key id): `kms:Decrypt` is enumerated to
  `datazone.amazonaws.com` with the domain execution role, to `emr-serverless.amazonaws.com` under this
  account's applications, to `awsds-sandbox-smus-provisioning`, and to any principal carrying the
  domain's `AmazonDataZoneDomain` tag through DataZone with the domain's encryption context. Neither the
  persona nor the approver is named. But the first statement grants `kms:*` to the account root, which
  delegates to IAM, so whether a persona can decrypt is decided by its identity policy, and the reading
  here is half of D31's answer.
- **2.1.6 — [user] Delete the analyzer once the findings are recorded** (decision 3; the reading is
  repeatable — recreate it at any later audit for another month's USD 9/resource). **[user]** Record
  create, read and delete in the stage log.
- **2.1.7 — Unused-access findings stay in Stage 12** and are not re-litigated here.

### 3. The egress and endpoint hardening review — the ledger of controls that do not exist

**Action:** re-read the egress surface against the D5 verdict and write the "accepted rather than
controlled" column of the threat model. **Why:** egress control is D6's third problem, and its honest
state is a mix: one strong design, one bypassable design, and two product surfaces with no supported
control at all. A threat model that lists a control nobody implemented is worse than one that says "none".
**Explanation:** readings and writing, no build; the output is `docs/plan/threat-model.md`.

- **3.1 — [Claude] Re-read the surviving egress design** (Stage 6 step 6 closed D5): under **A**, the DNS
  Firewall allowlist is a strong control against accident and a weak one against intent — **raw-IP bypass
  is stated as accepted**, with the blocked-query log as its detection; under **B**, there is no egress
  path to misuse and the row closes.
- **3.2 — [Claude] Record the file-download answer as narrowed by open question 6**: no supported product
  control exists; AWS's official mitigation — a lifecycle configuration disabling the JupyterLab download
  extensions (`aws-samples/sample-disable-sagemaker-jupyterlab-download`) — is a UI control a user with a
  terminal can revert. Classification: **no control; an official, bypassable mitigation; everything else
  is detection** (steps 4-5). Adopting the lifecycle configuration is optional and does not change the
  classification.
- **3.3 — [Claude] Carry the remote-IDE residual Stage 6 step 3.2 recorded** (open question 14):
  `StartSession` is tag-scoped to the user's own spaces — a *scoping* control, not a *transfer* control —
  **(re-read 2026-09-07 at 6d 7.1/7.2: the scoping that exists is AWS's Allow on the project role, if
  attached; the estate's pair sits on the persona sets, which never make the call, and a persona session
  carries no DataZone tag, so the pair would deny every space — 6d decision due 4 owns the connection
  method)** —
  and remote sessions authenticate with **IAM credentials even in IdC domains, persisting up to 12 h after
  portal logout**. Accepted, with the kill-switch named: the `sagemaker:RemoteAccess` condition key on
  `CreateSpace`/`UpdateSpace`. **Measured 2026-09-12 by `./aws/remote-ide.py`**: the AWS Allow is attached
  (`SageMakerStudioProjectRoleMachineLearningPolicy` v43, both tags, `RI-3`), so the scoping is real and
  is AWS's; and **all 14 `StartSession` calls of that week came from a laptop's own uplink** (`RI-5`) —
  none through the monitored profile. The row this step writes therefore reads *scoped by AWS*: D39
  removed the requirement that the channel be VPN-only, and what it leaves to record is the file channel in
  both directions and the 12-hour residual.
- **3.4 — [Claude] Write D39's identity premise into the threat model.** A person reaches the console, the
  APIs and the portal from any network with an Identity Center session, which the institution grants only
  on a laptop it monitors ([D39](../decisions/D39-access-by-identity.md) §4). The lab's directory checks no
  device, so the row reads **modelled, not enforced**, and names both halves: the institution's control, a
  sign-in policy that admits only a managed, compliant device, federated into Identity Center (the
  device-trust row of `institutional-delta.md`); and the lab's detective half, CloudTrail's per-principal
  record of every data call, 5.1's data events, and GuardDuty's findings on credential use (Stage 15). The
  row also carries the two reaches D39 §3 accepted without an alarm: the Governance Manager's entitlement
  writes and CloudWatch Logs contents, from any network, recorded by the organization trail alone. The
  portal's ingress from any network, INT-16's recorded acceptance until D39, is this premise's case rather
  than a row of its own. **The row goes into `docs/plan/threat-model.md`'s accepted-rather-than-controlled
  column with the date and the premise's revision trigger (D39).**
- **3.5 — [Claude] Write the last barrier down: a space on the wrong image.** Measured 2026-09-12 (6d
  step 7.9's sitting, 6e verification (v)): a space created on AWS's SageMaker Distribution had no proxy
  variables and no Claude Code settings, something in it — by every sign the Claude Code client — asked
  for Anthropic's own API, and **the DNS
  Firewall was the only control left, blocking `api.anthropic.com` 46 times** — together with GitHub, PyPI
  and the VS Code marketplace, all refused from the same address. So for any compute that bypasses the
  house image the allow-list is not one filter among two but the only one, and a name added to it for
  convenience is added for that case too. The row names 6d decision 13 as the preventive control that
  would close the case at `CreateApp`, and records whether it was taken.
- **3.6 — [Claude] Carry Amazon Q Developer's residual, if 6d decision 9 opens it.** Q *"stores your
  questions, its responses, and additional context"* in AWS's `us-east-1` under AWS owned keys, reached from
  a space over the internet because no endpoint exists from `us-west-2`, with models AWS chooses. Opened
  as a `Sandbox` residual, it needs its own row: what is stored and where, that the content is not used to
  improve the service in SageMaker Studio but may be at the Free tier in a third-party IDE, and what a user
  may not paste. Closed, the row records the decision and the deny that keeps it closed.
- **3.7 — [Claude] Write the Lambda row: no control keeps a function inside the perimeter.** Read
  2026-10-12 for [Stage 17](stage-17-sandbox-machine-learning.md) decision 10: no SCP, boundary statement
  or persona deny names `lambda:` in `Sandbox`, so a function created from the Bedrock IDE's *Function*
  entry runs outside every VPC, with the internet a function has by default and nothing of D38's hub on
  its path — no proxy, no DNS Firewall, no flow log. The row names the control that would close it, a deny
  on `lambda:CreateFunction` and `lambda:UpdateFunctionConfiguration` unless `lambda:VpcIds` names a VPC
  of the account, and whether it was written; until it is, Stage 17 does not create that entry (its
  decision 10, Lesson 34). The same row names the knowledge base's two Lambdas, the OpenSearch index and
  the ingestion trigger, which the `AmazonBedrockKnowledgeBase` template creates for an OpenSearch
  Serverless store alone (read 2026-10-19, [Stage 17's log](../../log/log-stage-17-sandbox-machine-learning.md)):
  Stage 17 7.4a creates them only if its decision 12 takes (b), OpenSearch Serverless; under its
  recommended (a), S3 Vectors, the stack creates neither, and `ML-8` reads which functions exist and
  where they run.

### 4. GuardDuty's two paid features, decided against a real bill

**Action:** enable **S3 Protection** (`S3_DATA_EVENTS`) and **Malware Protection for EC2**
(`EBS_MALWARE_PROTECTION`) org-wide, working around this project's own SCP where it blocks Audit's
detector — and answer the ECR enhanced-scanning question Stage 7 decision 2 deferred to this step by name
(4.6). **Why:** the base service has run since Stage 15; these two were switched off there by its
step 3, *by name*, so the decision could be made against a measured bill (`docs/plan/cost-model.md`) — S3 Protection is
the anomaly half of exfiltration detection (D6's fourth problem). **Explanation:** measured us-west-2
prices — **USD 0.80 per 1M S3 data events analyzed** (first tier) and **USD 0.03/GB of EBS scanned**; each
feature carries its own 30-day free trial on first enablement. **The block is known in advance and is this
project's own control working** (`POLICIES.md`): `DenyGuardDutyTampering` denies `guardduty:UpdateDetector`
on the root, so org-wide administration (`UpdateOrganizationConfiguration`, `UpdateMemberDetectors` —
neither denied) succeeds while **Audit's own detector** is the one call that fails. The mistake to avoid is
reading that `AccessDenied` as a broken policy and deleting the statement.

- **4.1 — [user] Read the real bill first**: Cost Explorer, the GuardDuty line since Stage 15 ran — the
  number the decision is made against (Lesson 6); a month of billing is the minimum for the number to
  mean anything, which is why this stage's Prerequisites gate on that stage plus time. Record it.
- **4.2 — [user] Enable org-wide from Audit** — `AWS Control Tower Admin`, GuardDuty console →
  protection plans: auto-enable **`ALL`** for both features (new and existing members, up to 24 h to
  propagate).
- **4.3 — [user] Unblock Audit's own detector by the recorded path** (decision 4): **Stage 15 meets this
  deny first, in the opposite direction** (its step 5: GuardDuty creates only service-linked roles, so
  there is no administration role to name), and its decision 1 recommends the detach/re-attach procedure
  and argues against the carve-out; Stage 15 has not started, so no path is exercised yet (read
  2026-10-18). **Reuse whatever its log records as the exercised path**; failing that, detach `awsds-org-scp-baseline`
  from the root, make the change, re-attach, and re-run phases 1-3
  ([`docs/plan/runbooks/scp-battery.md`](../runbooks/scp-battery.md)) — **the re-attach is not done until
  the probes have run**, and the sitting is not closed before the re-attach.
- **4.4 — [Claude] Flip the instruments in the same sitting**: `./aws/guardduty.py` `GD-3` currently
  fails on **any** optional plan reading `ENABLED` (it is driven by the API's own feature list, not a
  constant; `VP-8` is retired) — after this step the two features of
  decision 4 must read `ENABLED` everywhere, so `GD-3` learns the pair as the sanctioned exception, and
  `./aws/dlp.py` `DP-6` takes over the standing read. Re-run both;
  **[user]** record 4.1-4.3 and the battery outcome in the stage log.
- **4.5 — Malware Protection for *S3* is a different product and a separate decision** (decision 5):
  bucket-level, **USD 0.09/GB + 0.000215 per object above the free tier (measured)**, relevant only to the
  drop-box — the one bucket that ingests files from humans. Recommended off at lab scale; priced here so
  the "no" is a choice.
- **4.6 — Decide ECR enhanced scanning in the same sitting** — Stage 7 decision 2 deferred it *to this
  step by name*: basic scan-on-push (free) carries Stage 8's gate, and since 2026-11-15 fails every image this
  estate pushes (`SUP-437`); enhanced is **Inspector** — OS *and*
  language packages, continuous — measured at USD 0.09/image + 0.01 per re-scan, and continuous means a
  re-scan on **every new CVE**, which is the churn to price. If adopted: **[user]** standalone-enable
  Inspector for resource type ECR **in Production only** (the account that owns the registry) — no org
  delegation, no new trusted-access principal. Decision 9 records either answer.

### 5. CloudTrail data events and the exfiltration alarms — the deterministic half, on the record

**Action:** create a data-event-only trail per account that holds monitored buckets, deliver all three to
`awsds-data-logs`, and alarm on the named exfiltration patterns through EventBridge rules. **Why:** D6's
fourth problem needs a *record* (who read what, when — the forensic half no anomaly service provides) and
*deterministic* alarms for the patterns this design can name: mass reads, presigned-URL use, writes by an
unexpected principal, and the Athena path in Data Governance that `POLICIES.md` records as deliberately
uncovered. **Explanation:** the org trail is Control Tower's and is not touched; these are the project's
**first member-account trails**, management events excluded (the org trail already carries that copy — a
second one would bill USD 0.00002/event for nothing). Data events are **USD 0.10 per 100k (measured)**;
reads are logged deliberately — reads *are* the exfiltration signal — and the cost-model's Spark-job
warning is the price of that choice, cents at lab scale. Alarms ride **EventBridge rules on the default
bus** (data events are matched by ordinary `ENABLED` rules once the trail logs them; AWS-service events
are free) with the rule's `MatchedEvents` metric — no CloudWatch Logs ingestion anywhere.

- **5.1 — [Claude] Write the trail module and the slice amendments** — `awsds-<env>-data-events` in
  `data-governance/data/` and every `consumer-data` caller that exists by then (`sandbox/data/` on
  2026-10-18, `production/data/` after Stage 9): **advanced event selectors only** —
  `resources.type = AWS::S3::Object`, `resources.ARN` starts-with the account's monitored buckets (the
  decision 3 map: lake + drop-box in Data Governance;
  **`awsds-sandbox-lake` in Sandbox** — its reads are the exfiltration signal for the
  one store where artifacts persist; **`awsds-<env>-smus-projects` in each Interactive member** — the
  derived zone itself since the D19 revision, and the only monitored
  bucket whose contents never expire, orphaned project prefixes included; **in Production,
  `awsds-prod-releases`** — who downloaded a release's bundle, which
  [Stage 8](stage-08-cicd-pipelines.md) decision 20 leaves to this step — **and the `pki/` prefix of
  the state bucket**, the object holding the internal CA's root key, whose read outside a planned change
  is [D36](../decisions/D36-internal-pki.md) §5's signal; Production's selectors ride its trail, so they
  wait on `production/data/` like the rest) —
  **no management-event selector**, reads and writes both, log file validation on. Delivery: every trail
  into **`awsds-data-logs`** under `AWSLogs/<account>/` (decision 7), the consumers' cross-account, with
  the bucket-policy statements for `cloudtrail.amazonaws.com` conditioned on `aws:SourceAccount` ∈ the
  trail accounts' ids — written in `data-governance/data/` beside the bucket they amend. **And the proxy's access log joins
  this delivery (6c decision due 4, taken 2026-09-08 as (c))**: `/awsds/prod/proxy` in Production is
  the log whose author must not own its record (Lesson 18), so the mechanism that lands the trails
  somewhere the infrastructure user cannot delete — Log Archive by hand, or `awsds-data-logs` if this
  step settles that Data Governance is far enough — is decided once here and applied to it in the same
  sitting (a subscription filter into a destination there, or a scheduled `CreateExportTask`; 6c's
  decision due 4 carries the measured rates). Until then its deletion is visible on the organization
  trail and `PX-4` reports the absence as a note. **The warehouse's record is decision 13's**: the
  namespace's three CloudWatch groups carry nothing while a workgroup exists (`EXC-16`, `TM-16`), and since
  2026-08-20 a Serverless namespace can deliver `SYS_QUERY_HISTORY`, `SYS_QUERY_TEXT`, `SYS_CONNECTION_LOG`
  and `SYS_USERLOG` to an S3 Tables bucket in its account by a hand
  `update-namespace --log-destination-type s3table`, a feed that needs no workgroup up (read 2026-10-18,
  unmeasured; [`upstream-releases.md`](../upstream-releases.md)).
- **5.2 — [Claude] Write the rules, the topic and the alarms per account** (`awsds-<env>-security` SNS,
  the Stage 1b pattern; **[user]** subscribes the e-mail):
  - **`awsds-<env>-massread`** — `GetObject` on the monitored buckets; alarm on the rule's
    `MatchedEvents` **Sum** over 5 minutes ≥ decision 8's threshold. The rule needs no target to emit the
    metric.
  - **`awsds-<env>-presigned-use`** — `additionalEventData.AuthenticationMethod = QueryString`: the
    detectable half of the presigned question (signing is a local SigV4 operation and appears nowhere;
    **use** arrives with a distinct authentication method). Target: the SNS topic directly. Pairs with the
    preventive `s3:signatureAge` cap Stage 5a step 1.3 wrote.
  - **`awsds-data-unexpected-writer`** (Data Governance only) — `PutObject` on lake + drop-box where
    `userIdentity`'s role is **anything-but** the three designed writers (the Interactive-OU writer roles,
    `awsds-data-catalog-maintenance`, `awsds-prod-job-exec` — D25's asymmetry, alarmed).
  - **`awsds-data-athena`** (Data Governance only) — on `StartQueryExecution` (a management event: the
    org trail already logs it, so this rule needs no member trail). **Conditional on Stage 5a decision 4's
    outcome:** if the Athena hole was closed by SCP amendment, *any* occurrence — allowed or denied — is
    the signal (read `POLICIES.md` to confirm which); if it stayed open for Athena-based maintenance, the
    rule excludes the maintenance role and alarms on everyone else. The inversion is deliberate: in every
    *other* account Athena is the normal way to read.
    **Outcome, read 2026-10-18: closed.** `DenyUserCompute` on the `Data` OU denies
    `athena:StartQueryExecution` to every principal, the infrastructure user included, exercised 2026-08-20
    (Stage 5a pass 4e, `POLICIES.md`), so the rule alarms on any occurrence and verification x reads that
    branch.
  - **`awsds-prod-pki-key-use`** (Production only) — D36 §5's alarm: `kms:Decrypt` on the key behind
    `alias/awsds-prod-tfstate-pki` by any principal but the infrastructure role, and any
    `kms:ScheduleKeyDeletion` on it. Both are management events, so the rule needs no member trail, and
    `Decrypt` is a read, so the rule takes the state `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`, as
    [Stage 8](stage-08-cicd-pipelines.md) 4.6 measured for `AssumeRole`. Target: the SNS topic directly.
- **5.3 — [Claude⚡] Apply the trail slices** — `awsds-infra-data`, `awsds-infra-sandbox-1`, and
  `awsds-infra-prod` once Stage 9 writes `production/data/`; `DL-5` brackets the Data Governance apply as
  always. **[user]** Record in the log.
- **5.4 — [Claude] Write the tampering statement the trigger demands** (decision 6): `POLICIES.md` records
  "no CloudTrail statement" with the revision trigger *"the first trail this project creates in a member
  account"* — which is this step. Recommended `Sid` **`DenyCloudTrailKill`** in `awsds-org-scp-baseline`:
  deny `cloudtrail:StopLogging` and `cloudtrail:DeleteTrail`, unconditional (it binds the builder, which
  is what makes it a control — the amendment procedure is the same detach/re-attach as step 4). What it
  deliberately does not cover, recorded as residual in the threat model: `UpdateTrail`/`PutEventSelectors`
  can redirect or narrow a trail and stay allowed — Terraform manages the trail through them, and a policy
  never constrains its author (Lesson 18); the mutation itself is a management event on the org trail.
  **[Claude⚡]** Land it through **battery phases 1-3**, `POLICIES.md` reviewed in the same sitting.
- **5.5 — [user] Fire the alarms once, deliberately — an alarm that has never fired is Lesson 13**: from
  a data-scientist session, a `GetObject` loop over the mass-read threshold; one presigned `GET`
  (generate locally, use it); one drop-box `PutObject` from a persona session (the *writer* statement
  admits it — the rule must stay quiet; then one from an unexpected role if one is obtainable, else record
  Lesson 22). Each alarm fires, the e-mail arrives, and a normal working session stays quiet. Record all
  outcomes, including the quiet ones.
- **5.6 — [Claude reads, user decides] Bedrock model invocation logging — the assistant channel's content
  record.** Handed here by [Stage 6e](stage-06e-claude-code-bedrock.md) step 7.4, deferred deliberately
  by the user on 2026-09-11 rather than left undecided: *"turning it on creates the exact artefact the
  requirement is about, and doing that before the threat model exists decides the question in the wrong
  order"*. It arrives with its before-reading taken — the configuration was **absent** in `Sandbox` on
  2026-09-11 — and it belongs in this step because it is the same question 5.1 answers for S3: whether
  the estate keeps a durable record of *what* crossed a channel, or only of *who* crossed it.

  **What is already true without it.** `InvokeModel` and `InvokeModelWithResponseStream` are CloudTrail
  **management events** on the organization trail, carrying `modelId`, the principal, the address and the
  `vpcEndpointId` — and `responseElements` null. So the assistant channel already has attribution, at no
  cost and with no content. Turning invocation logging on adds **the full prompt and the full
  completion**, and nothing else.

  **What it would buy, and what it would cost.** It closes the one gap 6e names as a residual: Bedrock's
  zero data retention governs *persistence outside*, not what an operator put into a prompt, and a model
  in a Sandbox space is reachable by a project role that reaches the governed lake through Lake
  Formation. An invocation log is the only instrument that could ever answer *what governed data was
  shown to a model*. It costs a durable copy of every prompt, which is a Macie subject, a retention
  obligation, and a store whose own exfiltration risk this stage would then have to carry.

  **Recommended: on, in `Sandbox` only, to S3 and never to CloudWatch Logs**, and only alongside the
  decisions this step already makes for its neighbours — the account's CMK, a lifecycle at the trail's
  own retention, the `awsds-data-logs` delivery of 5.1 where cross-account delivery is supported, and
  inclusion in decision 3's monitored-resource map. The argument for flipping 6e's *off*: this stage is
  where the threat model exists, and an assistant that can read the lake and cannot be asked what it read
  is the gap `objectives.md`'s fourth DLP problem names. The argument against, which the user takes if
  the answer is no: the prompt store becomes the estate's most sensitive bucket, and a control that
  creates the artefact it protects against is a trade rather than a win. **Whichever way it goes, it is
  written down with its date** — and if it stays off, the threat model carries the residual explicitly
  rather than by silence.

  Its instrument is `get-model-invocation-logging-configuration` per account and Region, `./aws/dlp.py`
  `DP-8` since 2026-10-18, which fails on a configuration that appeared without a decision (Lesson 17).
  Its first run read none in `us-west-2` in any of the six profiled accounts; in `us-east-1` and
  `us-east-2` the Control Tower Region ceiling refuses the read, and the write with it, since neither
  logging-configuration action is among its six Bedrock exemptions.

### 6. The third-party question, answered last

**Action:** evaluate whether an agent-based DLP product adds anything, now that the native stack is built
and its gaps are written down. **Why:** D6 deferred this question to exactly this moment — after the
perimeter, the four native controls and the accepted-risk ledger exist, so the evaluation is against named
residuals, not against fear. **Explanation:** a reading, recorded in the threat model.

- **6.1 — [Claude] Walk the threat model's residual column** — the remote-IDE
  channel, design A's raw-IP bypass (if A survived), `UpdateTrail`, the within-persona result visibility
  (Stage 9's stated limit), **and D39's identity premise** (3.4's row: modelled, not enforced) — and ask
  which, if any, an agent would actually close, at what cost, with what
  new principals (Lesson 17). Recommended answer at lab scale: none — record it and the reasoning in
  `docs/plan/threat-model.md` and `docs/plan/institutional-delta.md` (an institution buys the catalog with
  lineage first, D19 practice v).

### 7. Network isolation of a training, tuning or AutoML job and a model (decision 14)

**Action:** remove `DenySageMakerJobsWithoutNetworkIsolation` from `sagemaker-denies`, so no statement asks
for network isolation, and carry the change to the persona sets, the `Workloads` SCP and the three project
boundaries. **Why:** decision 14 gives every SageMaker job and model what [Stage 20](stage-20-dbt-lineage.md)
decision 13 gave a processing job: a container that runs as its execution role in the project's subnets and
reaches what a space reaches (`TM-38`). **Explanation:** the statement was the only control that required
isolation. `DenySageMakerJobsOffVpc` stays, and is what keeps a container holding its role's credentials
inside the project's network. Stage 20's 4.1 to 4.6 are the template.

- **7.1 — [Claude] The module.** `terraform-modules/sagemaker-denies` loses the statement and its action
  list. A plan of `identity/org-policies/`, `identity/sso/` and `staging/studio/` against the local module
  read the statement's removal and nothing else (2026-11-24). Commit 1 alone carries it, tagged
  `sagemaker-denies-v0.4.0` and `sagemaker-prereqs-v0.16.0`, the second because `sagemaker-prereqs` reads
  `../sagemaker-denies` by path (Recipe B). **Done 2026-11-24**: `65fb2e82`, both tags read on origin.
- **7.2 — [Claude] The callers.** `identity/sso/` and `identity/org-policies/` move to
  `sagemaker-denies-v0.4.0`; the `Workloads` document loses the statement, which the precondition
  `sagemaker_denies_drift` compares with the module, and its description says isolation is the caller's.
  `sandbox/sagemaker/`, `staging/studio/` and `production/studio/` move to `sagemaker-prereqs-v0.16.0`;
  `data-governance/publishing/` keeps `v0.8.0`, as decision 13 left it. `POLICIES.md` loses the row.
  **Done 2026-11-24** in `2fed5359`; the read-only plans with the tags are 7.4's table.
- **7.3 — [Claude] The battery and the instruments.** The battery's training row without isolation
  becomes an allow contrast ([`scp-battery.md`](../runbooks/scp-battery.md) Phase 4b). `DT-11`'s list and
  `sandbox-ml.py`'s boundary list drop the Sid, each a subset check that passes before and after the
  applies. `ML-3` reads isolation off as a note naming `TM-38`; `ML-10` still fails on an `app-ml` job
  without it, since it reads the application's own settings. **Done 2026-11-24** in `2fed5359`.
- **7.4 — [user authorizes, Claude runs] The applies**, after the merge and from `main` (Lesson 79), each
  named by the user in chat, the other sessions told before the first. The order is Stage 20's: the persona
  sets, the SCP, then the boundaries.

  | Order | Slice | Account | Profile | Plan, read-only, 2026-11-24 |
  |---|---|---|---|---|
  | 1 | `identity/sso/` | Identity | `awsds-infra-identity` | 6 to change, the six persona sets |
  | 2 | `identity/org-policies/` | Identity | `awsds-infra-identity` | 1 to change, the `Workloads` SCP and its description |
  | 3 | `sandbox/sagemaker/` | Sandbox Account 1 | `awsds-infra-sandbox-1` | 1 to change, the boundary |
  | 4 | `staging/studio/` | Staging | `awsds-infra-staging` | 2 to change, the boundary and `person_session`'s deferred document (`SUP-356`) |
  | 5 | `production/studio/` | Production | `awsds-infra-prod` | 2 to change, as Staging |

  A minute or more after the SCP, `./aws/probes/scp-battery.py --phase ou` reads the training row without
  isolation authorized (verification xi); then `make check`. The same sitting updates the sentence of
  [Stage 20](stage-20-dbt-lineage.md)'s list of the stages its pass 4 touches that says Stage 17's
  training jobs keep the statement, which the Stage 20 session left for the applies (2026-11-24).
  **Done 2026-11-24** on the user's *"Autorizo os 5 e bateria"*, from `main` at `676800db`, each plan saved
  at 04:43 UTC with the table's counts: `identity/sso/` 04:45:42 to 04:46:07 (6 changed),
  `identity/org-policies/` 04:46:17 to 04:46:26 (1), `sandbox/sagemaker/` 04:46:35 to 04:46:47 (1),
  `staging/studio/` and `production/studio/` 04:46:47 to 04:47:15 (1 each, `person_session`'s document read
  with no diff, `SUP-356`). The battery's `--phase ou`, 04:47:34 to 04:49:13, read 62 as expected, 0
  unexpected, 5 not measured, the training row without isolation `ALLOWED` (xi); `make check` and
  `make check-ou` pass, and Stage 20's sentence is updated.
- **7.5 — [user authorizes, Claude writes] The lint.** `awsds-workflows`' rules `treino` and `modelo` still
  ask for `EnableNetworkIsolation: true` (`lint.py` at `4401f91`, read 2026-11-24). A pull request there
  leaves it to the task, as `1a50ceb` did for the rule `job`, and a push in that repository is the user's to
  authorize. Until an application pins its merge, the lint refuses that application's training or model
  request without isolation, which AWS admits after 7.4. **Written 2026-11-24** on the user's *"Autorizo push
  e PR"* (03:32 UTC): `awsds-workflows` [PR #30](https://github.com/felipenoris/awsds-workflows/pull/30), `79a59b0` to `6bbab3c` on `4401f91`, merged at 04:27:15 UTC as `8b14f6d`. An
  application takes the rules with its next pin of `awsds-workflows` (Stage 8 5.6's rule).
- **7.6 — [Claude] The documents.** [`sagemaker-ai-ml.md`](../runbooks/sagemaker-ai-ml.md) §C and its
  endpoint section, [`sagemaker-application.md`](../runbooks/sagemaker-application.md)'s project paragraph,
  job settings and §N matrix, Stage 9's 3.1 and 3.5, and [`threat-model.md`](../threat-model.md): `TM-38`,
  and the holds of `TM-33` and `TM-35`. **Done 2026-11-24.** Stage 17's and Stage 20's own texts are their
  sessions', told rather than edited: `examples/sandbox-ml/train.py`'s `no-isolation` variant, which 2.3
  expects refused, is admitted after 7.4.
- **7.7 — [Claude reads] The creates that carry a network configuration outside `DenySageMakerJobsOffVpc`.**
  The SDK's model (botocore 1.44.10, read 2026-11-24) gives a `VpcConfig` to `CreateAIBenchmarkJob`,
  `CreateCluster`, `CreateCompilationJob`, `CreateDataQualityJobDefinition`, `CreateEndpointConfig`,
  `CreateInferenceRecommendationsJob`, `CreateLabelingJob`, `CreateModelBiasJobDefinition`,
  `CreateModelExplainabilityJobDefinition`, `CreateModelQualityJobDefinition`, `CreateMonitoringSchedule`,
  `CreateOptimizationJob`, `CreateTrainingSession` and `UpdateMonitoringSchedule`, none on the statement's
  list. For each: whether the Service Authorization Reference gives it `sagemaker:VpcSubnets`, and a
  simulation as a project role without a `VpcConfig`. A create a project role may call that runs a
  container outside the project's network is a finding whatever decision 14 says, since none of them was
  ever under the isolation statement. Nothing is claimed until read.
  **Read 2026-11-24** ([log](../../log/log-stage-11-dlp.md)). The model holds 20 operations with a
  `VpcConfig`: the statement's six and these fourteen. The Service Reference (v1.5) gives
  `sagemaker:VpcSubnets` to nine of them: `CreateCluster`, `CreateEndpointConfig`, the four job definitions,
  both monitoring-schedule calls and `CreateTrainingSession`. The reading of 2026-10-16 that Stage 9's 3.7
  cites found no VPC key on `CreateEndpointConfig`. `CreateAIBenchmarkJob`, `CreateCompilationJob`,
  `CreateInferenceRecommendationsJob`, `CreateLabelingJob` and `CreateOptimizationJob` carry no VPC key,
  so only an unconditional deny can refuse them. Each create was simulated as every project role, six in
  Sandbox and one in each target, with no VPC key in the context:
  - AWS's `SageMakerStudioProjectRoleMachineLearningPolicy` v48 allows `CreateEndpointConfig` and
    `CreateInferenceRecommendationsJob`, and, off the list, `CreateEndpoint` and `CreateInferenceComponent`.
    No boundary or SCP statement names them.
  - The other twelve read `implicitDeny`: no policy of the role grants them and none denies them (Lesson 72).
  - `CreateModel` read `explicitDeny` without the keys and `allowed` with them, in every account.

  The finding is the inference component. Its specification takes an image of its own beside an optional
  model name, so its container need not come from a `CreateModel`. The only `VpcConfig` on its path is the
  endpoint configuration's, and no statement requires it. Inference Recommender provisions endpoints of its
  own, and its Service Reference entry has no VPC key. Unmeasured: whether SageMaker accepts a component
  with an image and no model; where that container runs and what it reaches; and whether a component that
  names a model takes the model's `VpcConfig`. AWS's page says a container without isolation is
  internet-enabled by default. The operations that carry a network in other members (`UpdateDomain`,
  `CreateWorkforce`, `UpdateWorkforce`, `UpdateCluster`, `CreateDomain` and `CreateNotebookInstance`) read
  `implicitDeny` or `explicitDeny`. No account held a component, a recommender job, an endpoint
  configuration or an endpoint at 07:11 UTC. The user accepted the channel the same day (decision 15 (d),
  `TM-39`).

---

## Deliverables

Each is written so its output differs between working and broken (Lesson 13). **The mechanical half is
`./aws/dlp.py`** ([`aws/INDEX.md`](../../../aws/INDEX.md)): Macie's per-account state and delegation, the
filters and filtered grants, the trails' shape (data-event-only, the monitored map, validation on,
delivering to the logs bucket), the rules and alarms, the GuardDuty features now expected `ENABLED`, and
the tampering `Sid`. The behavioural proofs are the stage's own (Lesson 20):

- **The threat model, `docs/plan/threat-model.md`** — one control (or one named acceptance) per item —
  D39's identity premise among the acceptances (3.4) — and
  a **reachability row per governed resource**: who outside the organization can reach it (the external
  analyzer's answer), who inside can (the internal analyzer's, for the types it covers; a reading, for the
  CMKs and the catalog layer).
- **The alarm pair (5.5):** the simulated exfiltration fires every alarm it should, the e-mail arrives,
  and a normal session stays quiet.
- **The filter pair (2.3):** the filtered principal sees exactly the filtered result; pandas against the
  same table's S3 path still fails.
- **The Macie mapping (1.5):** every finding mapped onto a classification level, or the scheme amended.
- **The collection (2.1):** every external finding answered or individually archived with its reason; the
  internal findings recorded against D13/D19 and the analyzer retired.

## Validation

1. Run `./aws/dlp.py` — all `DP-*` pass; diff two runs across the stage (only timestamps and job/finding
   counts may change).
2. Run `./aws/datalake.py` after every `data-governance/data/` apply — `DL-5` green (the INT-11
   parameters, as always).
3. Re-run `./aws/org-policies.py` and the battery phases after the step 4, 5.4 and 7.4 amendments — never a
   direct edit; `POLICIES.md` reviewed in the same sittings.
4. Run `./aws/egress.py` §6 at session end — this stage adds nothing metered by the hour, and the reading
   proves it.
5. Read every denial by its wording, never its exit code (standing rule since 1c).

## Cost

Measured (`docs/PRICING.md` §6), us-west-2; everything here is `[P]`-shaped monthly cost, nothing hourly:

| Item | Cost | Note |
|---|---|---|
| Macie bucket inventory | USD 0.0033/bucket-day (~0.10/bucket-month) | 9 buckets across the two members (6 in Data Governance, 3 in Sandbox Account 1, read 2026-10-18) — ~USD 0.90/month; 30-day free trial per account |
| Macie discovery job | USD 1.00/GB inspected | the sampling depth (decision 1) is the lever; lab-scale lake ≈ cents per run |
| Internal-access analyzer | **USD 9.00/resource-month, charged at setup** | 5 resources = USD 45 for the one month it lives (2.1.3's map; 2.1.6 retires it) |
| GuardDuty S3 Protection | USD 0.80/1M S3 data events | 30-day free trial; the real driver is job read volume |
| GuardDuty Malware Protection for EC2 | USD 0.03/GB EBS scanned | scans on findings — near zero in quiet months |
| CloudTrail data events | USD 0.10/100k events | reads logged on purpose; a heavy Spark job ≈ tens of thousands of events ≈ cents |
| Alarms (≈6) + SNS e-mail | ~USD 0.60/month | EventBridge rules and AWS-event matching are free |
| Trail S3 storage in `awsds-data-logs` | cents | inside the existing S3 floor row |

## Decisions due while executing

**Blocking question for the user: decision 12**, which holds pass 1's apply (2026-10-18). Each is decided
during the stage and written into `docs/log/log-stage-11-dlp.md` (Lesson 16), with a recommendation stated.

1. **Macie mechanism and sampling depth** (1.2, 1.3) — one-time scoped jobs versus automated discovery.
   Recommended: **one-time jobs on the decision 3 map, automated discovery off** — a standing sampler is a
   standing spend, revisited at Stage 12 against the bill.
2. **The Macie discovery-results repository** (1.3) — the wizard demands an S3 bucket + KMS key for
   long-term results, or results expire in 90 days. Recommended: **skip it at lab scale** — findings
   (the durable part) live in Security Hub and the threat model; record the 90-day acceptance.
3. **The monitored-resource map** (1.3, 2.1.3, 5.1) — which buckets Macie scans, the analyzer monitors
   and the trails select. Recommended: lake (`raw`, `curated`, drop-box) + **every derived zone that
   exists at run time, which means `awsds-<env>-smus-projects`**
   ([D19 revised](../decisions/D19-derived-zone.md): `awsds-<env>-derived` was destroyed and the SMUS
   project path took its place) — the derived zone's Macie and data-event scope is pre-declared
   ([`GOVERNANCE.md`](../../GOVERNANCE.md) §Derived zone, practice (iv) of six), consumed here rather than
   re-decided. **Production's and Staging's join the map the day Stage 9 decides where their results
   land, which is no longer automatic**: neither account has SMUS, so neither inherits the new zone
   (read 2026-10-17: the map's five buckets exist, and no `*-derived` or `*-outputs` bucket exists in
   Sandbox, Staging, Production or Data Governance);
   **`awsds-sandbox-lake` is on the map** (Stage 16, Lesson 34 — the permanent per-group store names this
   scope as one of its compensations, and for 2.1.3's analyzer it is one more enumerated bucket ARN at the
   same per-resource price);
   **`awsds-prod-outputs` joins when Stage 9's producer path first carries real data** — the one
   genuinely open addition. One map, one variable, consumed by all three (Lesson 14).
4. **The step 4 unblock path** (4.3) — Stage 15 meets the question first (no administration role
   exists; its decision 1, still due, recommends detach/re-attach and argues against the carve-out), so
   the default here is the procedure that stage exercises. Recommended: **whichever the Stage 15 log answers** — a carve-out written against a
   role that already exists is the one shape this plan trusts (D27).
5. **Malware Protection for S3 on the drop-box** (4.5) — recommended: **off**, priced (USD 0.09/GB +
   0.000215/object). Its revisit condition, a file arriving from outside the tunnel, is met by D39: the
   drop-box admits the persona's write from any network after Stage 6g step 2. So the decision is re-read
   here against the drop-box's writes since then, not inherited.
6. **The CloudTrail-tampering statement** (5.4) — recommended: **`DenyCloudTrailKill`**
   (`StopLogging` + `DeleteTrail`, unconditional) via battery phases 1-3, with the `UpdateTrail` residual
   recorded rather than chased.
7. **Trail delivery** (5.1) — centralized into `awsds-data-logs` versus per-account buckets. Recommended:
   **centralized** — the record lands in the governed account, one lifecycle, no new buckets.
8. **The mass-read threshold** (5.2) — recommended: measure one normal working session's `MatchedEvents`
   first, set the alarm at ~10× that, and revisit at Stage 12; a threshold set blind is either noise or
   silence.
9. **ECR enhanced scanning** (4.6, Stage 7 decision 2's deferral) — recommended: **stay on basic** until a
   Stage 8 gate reading misses a language-package CVE that mattered; if adopted, standalone Inspector in
   Production only, and re-read the re-scan churn against the bill at Stage 12. **Read 2026-11-22**
   (`SUP-437`): basic scanning has failed every image pushed since 2026-11-15 on a vulnerability limit no AWS
   page names, so "stay on basic" now leaves Stage 8's gate with no OS reading at all, the premise of the
   recommendation gone; the decision is the user's again (the waiting list).
10. **INT-16's choice** — closed by D39, which removed the requirement the portal's ingress deviated from;
    3.4 writes the premise that replaced it.
11. **Bedrock model invocation logging** (5.6) — handed here by [Stage 6e](stage-06e-claude-code-bedrock.md)
    step 7.4 on 2026-09-11, with its before-reading taken (absent in `Sandbox`, still absent on
   2026-10-17, and absent in all six profiled accounts on 2026-10-18, `DP-8`). Recommended: **on in
    `Sandbox` only, to S3 with the account's CMK and a lifecycle**, inside decision 3's map — the
    assistant is the one channel where a model sees governed data and nothing today can say what it saw.
    If the answer is off, the threat model carries the residual by name rather than by silence.
    **Handed here by 6e decision 13 on 2026-11-22**: the `bedrock` control-plane endpoint keeps
    `Action = "*"`, so whichever way this goes, an SCP guards `PutModelInvocationLoggingConfiguration`;
    the endpoint binds only the calls that leave the VPC.
12. **The filtered principal in Sandbox** (2.1b, 2.3) — Stage 5a decision 6 puts the grain at the
    role or the project, and the two candidates fail differently (read 2026-10-18).
    `DataScientistAccess`, the only principal holding the lake's regrants, has had no `athena:` action
    since D19's revision, so 2.3's Athena query cannot run as it; it also holds the default share's
    `SELECT` on the table, and AWS documents an all-rows grant as prevailing over a row filter, so the
    row filter would narrow nothing and the column filter would add `counterparty` for every holder of
    the set. A **project role** holds no lake grant today, so both filters discriminate, and 2.3 runs
    from the project's own Athena workgroup; but it is the first lake grant to a project role, which is
    [Stage 6f](stage-06f-data-governance.md) decision 1's (its shape (c) regrants to project roles in
    `sandbox/data/`), the role is shared by every project member, and AWS's filtered-query page lists
    four `lakeformation:` actions (`StartQueryPlanning`, `GetQueryState`, `GetWorkUnits`,
    `GetWorkUnitResults`) neither candidate holds, which 2.3 measures as needed or not.
    **The row half's second mechanism, read 2026-10-20**: Lake Formation's row-level security policies
    ([`REFERENCES.md`](../../REFERENCES.md), the RLS pages). A policy is a named predicate over declared
    columns, attached to a table or an LF-Tag expression for a principal, under an optional condition on
    IAM attributes, or as the table's default. An all-rows grant still prevails over a data cells
    filter's row predicate (the limitations page, read again), but not over an RLS policy: an attachment
    scopes down the principal's `SELECT` whichever grant carries it, named, LF-TBAC, ABAC or a data cells
    filter, and only `ALL` or `SUPER_USER` escapes it. Across the share a producer's attachment holds
    over a consumer administrator's full regrant, and the two accounts' filters intersect; inside one
    account attachments combine as a union, a data cells filter's rows included, so a second one only
    widens. RLS filters no column and governs reads alone, and AWS's best-practice page recommends it
    over data cells filters for rows. No provider resource and no CloudFormation type carries it (read
    the same day), so a policy and its attachments would be API objects outside every state, read by
    `ListRLSPolicyAttachments`, which the `aws` CLI carries from 2.38.0
    ([`upstream-releases.md`](../upstream-releases.md)). For the two candidates: an RLS policy attached
    to `DataScientistAccess` would narrow its `SELECT`, and 2.3's query still cannot run as it; the
    project role discriminates under the data cells filter only while it holds no other `SELECT` on the
    table, which (c)'s regrant gives it if it covers the table as the persona's `shared_tables` does
    (inferred), while an RLS policy holds either way. Whether the column filter, granted with all rows,
    voids an RLS policy on the same principal is unread. A member's session of the project role carries
    the person's id as `aws:SourceIdentity`, a worker's none (Stage 18 6.2; 6h verification xv); whether
    an RLS condition on IAM attributes reads it, putting the row half on a person, is unread.
    Recommended: **the project role of `avhvbqn37ty7m8`, taken together with 6f decision 1 as (c)**,
    the filter read as the project's and said so; its row half the written data cells filter while that
    role holds no other `SELECT` on the table, and an RLS policy attached to it once (c) regrants the
    table.
    **Re-read 2026-10-26: 6f decision 1 was taken as (b)**, a pilot that publishes `curated.trades` and
    leaves the LF-Tags off the catalog road (6f step 11), so the recommendation's premise is gone: no
    regrant to a project role is written in `sandbox/data/`. A project role's lake grant is now DataZone's
    fulfilment, `SELECT` on the subscribed table to Sandbox's `IAMPrincipals` under the subscribing
    project's `context.datazone.projectId` (Stage 18 7.2's shape), on `curated.trades` rather than on
    `sample_trades`, whose column the filters were written for. Both mechanisms are re-read against it:
    a data cells filter cannot narrow that grant, an all-rows `SELECT` prevailing over a filter's row
    predicate, while an RLS policy attached to the table binds whichever grant carries the `SELECT`, the
    subscription's included. And a `restricted` table reaches a project role on this road only after 6f
    decision due 2 admits `restricted` tables to the catalog. **The recommendation becomes**: the filtered
    principal is the subscribing project's context on a published table, its row half an RLS policy on
    that table, and the decision waits for 6f step 11's reading of the grant DataZone writes in the lake
    (11.9) and for 6f decision 2. The decision stays the user's.
    **Both inputs arrived on 2026-10-27** ([6f's log](../../log/log-stage-06f-data-governance.md)): 11.9
    read the grant as described above, and 6f decision 2 keeps `restricted` and `personal` data off the
    catalog road, on the table and on every column. So `sample_trades`, whose `counterparty` the filters
    were written for, is never published, and a filter on that road could only narrow an `internal`
    table. AWS documents a subscription approved with row and column filters as one data cells filter
    granted `SELECT` in place of the table, so it would narrow the subscription's own grant rather than
    sit beside it; never run here.
    **A third option put to the user on 2026-11-17**, by the plan's review: (c) the approver's row and
    column filters at the subscription's approval, SMUS's own form, which [Stage 19](stage-19-smus-native-data-product.md)
    names as the native one and hands back here; it is first exercisable at that stage's 4.12, on
    `trades_notional`, an `internal` table. **Recommended: (c)** under the direction to take SMUS's
    intended path: the filter is the grant DataZone writes, and the decision is moot for `restricted`
    data while 6f decision 2 keeps it off the catalog.
13. **The warehouse's query record** (5.1, `TM-16`, `EXC-16`) — the namespace's CloudWatch groups as
    configured, which have held 23 minutes of user activity since 2026-09-20 and nothing while a workgroup
    exists, or Redshift's system-table integration with S3 Tables (2026-08-20): per namespace, a hand
    `update-namespace --log-destination-type s3table`, delivering `SYS_QUERY_HISTORY`, `SYS_QUERY_TEXT`,
    `SYS_CONNECTION_LOG` and `SYS_USERLOG` to a service-managed table bucket in the account, written free
    and stored at S3 Tables rates (`docs/PRICING.md` §5), its key final at the first enable, neither
    provider carrying the setting, and whether `sandbox/warehouse/`'s next apply keeps it unread
    ([`upstream-releases.md`](../upstream-releases.md), 2026-10-18). `SYS_QUERY_TEXT` carries literals, the
    residual [5b](stage-05b-redshift-serverless.md) step 4 names for `useractivitylog`, so the feed is a DLP
    exposure where it lands. Recommended: **measure the integration in a Warehouse sitting before
    deciding**: one enable on the Sandbox namespace, a session through each door, the tables read back and
    a re-plan of `sandbox/warehouse/`, since the groups have never recorded a session and a decision on
    their behaviour is a decision on nothing (Lesson 13). Taken, the feed joins decision 3's map and 5.1's
    delivery question for the bucket it writes.
14. **Network isolation of a training, tuning or AutoML job and a model** (7, `TM-38`) — **taken
    2026-11-24 by the user: (b), the statement removed in Sandbox, Staging and Production**, *"Retirar em
    tudo"*. The user asked of every SageMaker job and model what [Stage 20](stage-20-dbt-lineage.md)
    decision 13 gave a processing job: a container that runs as the project role, with boto3 reaching the
    project's bucket and connections as a space does. Removing `DenySageMakerJobsWithoutNetworkIsolation`
    is the only change that allows it, and it changes no request: the applications' requests and the lint
    still ask for `true`. The options put: (a) remove it for the training, tuning and AutoML jobs in
    Sandbox, Staging and Production and for `CreateModel` in Sandbox alone, the `Workloads` SCP and the
    targets' boundaries keeping the model; (b) remove it everywhere. Recommended: (a). No target trains (Stage 17 decision 21
    (b)), so the training half binds Sandbox alone, while a target serves an archive a Sandbox project
    wrote, and `TM-33` was accepted with network isolation among its holds. Without it, whoever writes
    `app-ml-dev`'s `app-ml/models/latest/` runs code in Production as the deployment project's role, which
    can rewrite the application's code (`TM-32`), and a model's code acts as that role for every
    `InvokeEndpoint` caller. The user chose (b) with that consequence named. Isolation becomes the
    request's choice, and `app-ml` keeps it on its training job and its model. A side effect, inferred from
    the SDK's model (botocore 1.44.10, read 2026-11-24) and unmeasured: `CreateAutoMLJob` and
    `CreateAutoMLJobV2` carry no isolation field, so the `BoolIfExists` deny refused every AutoML create,
    and after 7.4 an AutoML job meets the other statements alone.
15. **The inference paths outside `DenySageMakerJobsOffVpc`** (7.7, `TM-39`) — **taken 2026-11-24 by the
    user: (d), the channel accepted**, against the recommendation of (b). A project role in
    Sandbox, Staging and Production may create an inference component on an endpoint configuration without
    a `VpcConfig`, and the component's container need not come from a `CreateModel`. It may also create an
    Inference Recommender job, whose Service Reference entry has no VPC key (simulated 2026-11-24). The
    options:
    - **(a)** Deny `sagemaker:CreateInferenceComponent` and `sagemaker:CreateInferenceRecommendationsJob`
      outright in `sagemaker-denies`, which reaches the persona sets, the `Workloads` SCP and the three
      boundaries.
    - **(b)** (a), plus the twelve creates of 7.7's list that no policy grants today. The eight whose entry
      carries `sagemaker:VpcSubnets` join `DenySageMakerJobsOffVpc`; `CreateAIBenchmarkJob`,
      `CreateCompilationJob`, `CreateLabelingJob` and `CreateOptimizationJob` are denied outright.
    - **(c)** Measure first, in a Sandbox sitting: a component with an image and no model, on a configuration
      without a `VpcConfig`, its container's reach read from inside. Then choose (a), (b) or (d).
    - **(d)** Accept, with the channel named.

    Recommended: **(b)**.
    - The two creates a project role holds serve nothing here: no account held either object on 2026-11-24.
    - The recommender offers no key that a narrower statement could test, and a capability nobody asked for
      is cheaper to refuse than to fence (Stage 9 3.7).
    - The eight keep their capability with a `VpcConfig`, which is the statement's intent.
    - Today the twelve are held off only by AWS-managed policies that AWS revises (the ML policy reads
      version 48), which is no control (Lessons 5 and 72).

    A narrower statement on the component, a `Null` deny on the `sagemaker:ModelArn` its entry carries,
    would admit a component that names a model, on a network nobody has read. A `Null` deny on an action
    whose key the service does not populate refuses every call, which fails in the safe direction, and each
    new action takes a battery row. A deny on `CreateEndpointConfig` without a `VpcConfig` is not an option
    before a measurement: whether a configuration whose variants name a model may carry one is unread, and
    Stage 17's endpoints (pass 4, 9.8) are of that kind.

    Under (d) nothing is applied: the component and the recommender stay allowed by AWS's managed policy in
    every account, the twelve stay held off only by that policy's lack of a grant, and what 7.7 left
    unmeasured stays so.
    `TM-39`'s triggers reopen the decision. The module's comment calling its list *"The VpcConfig-carrying
    creates"* is corrected at the module's next tag, not with a tag of its own: the list holds six of twenty.

## Verifications to answer while executing

Record every answer, including the ones that come out fine.

| # | Question | Step |
|---|---|---|
| i | Does Macie's auto-enable really leave existing accounts unenabled (the documented inverse of GuardDuty's `ALL`), and does the delegation alone enable Audit? | 1.1, 1.2 |
| ii | Does every Macie finding map onto a Stage 5a step 2 classification level — or which level did the scheme gain? | 1.5 |
| iii | Does the filtered grant hold on the SQL path at the Stage 5a decision 6 grain — filtered rows/columns returned, pandas still denied? **The column half answers on an empty table; the row half needs Stage 9's producer path to have written rows** (2.3's callout) | 2.3 |
| iv | Do the internal-access findings confirm D13 (no execution-role path under the catalog) and D19's reader list — and does the reading of the derived CMK's key policy match D31's enumerated list? | 2.1.5 |
| v | Is the step 4 block observed as written — org-wide enablement succeeding, Audit's own `UpdateDetector` denied naming `DenyGuardDutyTampering`? | 4.2, 4.3 |
| vi | After 4.3: do both features read `ENABLED` in every account, and do `GD-3` (flipped — `./aws/guardduty.py`; `VP-8` before the 2026-08-18 split) and `DP-6` agree? | 4.4 |
| vii | Does the mass-read alarm fire on the simulated loop and stay quiet through a normal session — and what did the normal session's `MatchedEvents` baseline measure? | 5.5, decision 8 |
| viii | Does presigned **use** arrive as `AuthenticationMethod=QueryString` and drive its rule — while creation, as predicted, appears nowhere? | 5.5 |
| ix | Do the trails read back data-event-only (`get-event-selectors`: no management events) with validation on, delivering cross-account into `awsds-data-logs`? | 5.3 |
| x | Does the Athena rule match Stage 5a decision 4's outcome — closed hole alarming on any occurrence, open hole alarming on non-maintenance principals only? | 5.2 |
| xi | After 7.4, does the battery read a training job without isolation authorized in Production, the processing row unchanged and every other job row as before, and does `make check` pass? | 7.4 |

## Risks

- **Two line items can silently dominate the floor**: Macie's per-GB discovery (the sampling depth is the
  only lever — and `sa-east-1` prices it at 2.25×) and the **USD 9.00/resource-month** internal analyzer —
  which is why 2.1.6's delete is a step, not housekeeping.
- **Step 4 and 5.4 both open the root SCP set** — the detach window and the amendment are covered by
  battery phases 1-3, and the sitting is not closed until the re-attach probes have run (the same rule
  `POLICIES.md` states for `Data`'s bucket deny).
- **An EventBridge rule without its trail is an alarm that can never fire** (Lesson 13's shape): the rules
  match only events a trail logs, which is why 5.5 fires every alarm once before the stage closes.
- **Alarm thresholds are a judgement about normal** — set blind they produce noise (ignored within a
  week) or silence (Lesson 5); decision 8 measures first.
- **The deterministic alarms only see the patterns this design named** — the unnamed ones belong to
  GuardDuty's anomaly half (step 4), and the threat model's residual column is the honest boundary between
  the two.
- **`./aws/dlp.py` cannot see Audit** (no profile, by design): Macie's job history, the analyzer and the
  org configuration are verified in the Audit console/CloudShell — the report's section "The accounts nothing
  here is measuring" names them, so a green run is not over-read.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
