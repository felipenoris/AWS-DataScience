# Stage 1d — Audit trail, Config scope, org-wide enablement

| | |
|---|---|
| **Status** | **Done 2026-08-14/15**, closing the landing zone ([log](../../log/log-stage-01d-org-wide-enablement.md)). The organization CloudTrail bucket in Log Archive carries S3 Object Lock, `COMPLIANCE` / 90 days, written through `AWSControlTowerExecution` assumed from Management (step 9, decisions 3 and 9, `INV-14`). The Config recorder is Control Tower's and left alone, and Management stays unrecorded (step 10, decisions 4 and 8, `INV-13`). RAM sharing is organization-wide, and the Lake Formation cross-account version already read 4 (step 11, `INV-09`, INT-11). `Security` carries the Region ceiling and both root-user controls (step 12, decision 10, `INV-12`). Left: the second halves of verifications (iv) and (xiv), settled only by the next landing-zone update, account update or re-enrollment. Decision 3 binds Stage 12 step 3.2 (the bucket's lifecycle never below 90 days), and the recorder's review is Stage 12 step 6 |
| **Prerequisites** | [Stage 1b](stage-01b-identity-and-controls.md): every step runs inside a member account and needs its step 5 profiles. Stage 1c was not a prerequisite; it closed the same day, and the RCP it attached and the Control Tower guardrails read around it shaped 9.6, 10.2 and 11.2 |
| **Consumes** | [D12](../decisions/D12-budget-ceiling.md), [D16](../decisions/D16-break-glass.md), [D22](../decisions/D22-data-governance-account.md), [D23](../decisions/D23-ou-structure.md) (step 12), [D29](../decisions/D29-policy-canary.md), [D33](../decisions/D33-control-tower-admin-user.md), [D34](../decisions/D34-account-vending.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | The two organization-level halves of [INT-11](../integrations.md): org-wide RAM sharing, and the Lake Formation cross-account version, already true before the stage started. Closes [D16](../decisions/D16-break-glass.md)'s last deliverable (10.4, by decision 8) and [open question 16](../open-questions.md) (step 12). The third INT-11 item went to Stage 5a step 7 and was not needed (11.4) |
| **Log** | [`docs/log/log-stage-01d-org-wide-enablement.md`](../../log/log-stage-01d-org-wide-enablement.md) |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

---

The steps are 9, 10, 11 and 12, the landing zone's numbering ([Stage 1a](stage-01a-landing-zone.md)), and
they are independent of each other. Each is organization-level and manual, outside Terraform, and nothing
here is torn down between sessions. Log Archive and Audit hold no CLI profile, since the infrastructure
user has no assignment there (`docs/ORGANIZATION.md`): what this stage read or wrote in them, and in
Management, ran in CloudShell as `AWS Control Tower Admin` → `AWSAdministratorAccess`, step 9's write
through `AWSControlTowerExecution` assumed from Management (9.6), and the rest from the laptop through
Stage 1b step 5's profiles.

## Steps

### Step 9 — Make the audit trail tamper-evident

#### 9.1 — The bucket, and the ones left alone

The lock is on the CloudTrail log bucket, `aws-controltower-cloudtrail-logs-<account>-<suffix>` in Log
Archive, which the organization trail `aws-controltower-BaselineCloudTrail` (home Region `us-west-2`)
writes to. Its name is resolved from the trail, the only source that cannot be stale:

```bash
aws cloudtrail describe-trails --region us-west-2 \
  --query "trailList[?Name=='aws-controltower-BaselineCloudTrail'].[S3BucketName,IsOrganizationTrail,LogFileValidationEnabled]" --output text
```

- `aws-controltower-logs-*` is the predecessor landing zone's name and matches nothing here; a
  `list-buckets` filtered on it returns `None`, which reads like a failed lock.
- The access-log bucket, `aws-controltower-cloudtrail-access-logs-*` in the same account, is never locked:
  a bucket with Object Lock cannot be an S3 server access log destination. `get-bucket-logging` over every
  `aws-controltower-*` bucket showed the CloudTrail bucket only as a source, its target the access-log
  bucket (2026-08-15).
- The Config logs bucket, `aws-controltower-config-*`, is in Audit (the landing-zone 4.x split), protected
  by `CTS3PV7` apart from the log buckets' `CTS3PV8`; Log Archive held exactly two `aws-controltower-*`
  buckets on 2026-08-15.
- The trail's `S3KeyPrefix` is the organization id, which appears twice in every delivery key (`SUP-041`).
- The before-state was read 2026-08-14: no Object Lock (`ObjectLockConfigurationNotFoundError`),
  versioning `Enabled`, a precondition since `CTS3PV8` denies `s3:PutBucketVersioning`, and one lifecycle
  rule, `RetentionRule`, expiring current and noncurrent versions at 365 days, the ceiling for decision 3.

#### 9.2 — Compliance mode, which is what limits D33

`AWSControlTowerAdmins` administers the Log Archive account and holds `s3:BypassGovernanceRetention`, so
governance mode would not stop it. In compliance mode nobody, the account's root included, can delete or
overwrite a locked object version, and D34 makes that administrator permanent. The step is not redundant
with Control Tower's guardrail: `CTS3PV8` protects the buckets' configuration and leaves
`s3:DeleteObject` and `s3:DeleteObjectVersion` allowed to every principal (`SUP-026`), the exposure the
lock closes.

#### 9.3 — Constraints of a compliance-mode lock

Compliance mode cannot be shortened and Object Lock cannot be disabled once enabled, so the retention is a
detection window, not a retention policy. The retention stays below the bucket's lifecycle expiration, or
the landing zone's own expirations fail against locked versions (decision 3). Object Lock is enabled in
place on an existing bucket with `put-object-lock-configuration`, and its default retention binds only the
objects written after it.

#### 9.4 — CloudTrail log file validation

`LogFileValidationEnabled` read `true` on the organization trail on 2026-08-14, from Identity as
`awsds-infra-identity`: a member account sees the organization trail's configuration. The flag is verified,
never enabled, because editing the trail is landing-zone drift. The re-check is 9.1's command, whose third
column is this flag, and a `false` there is a finding about the landing zone.

#### 9.5 — Verification (iv): the retention on a delivered object

`get-object-lock-configuration` proves the configuration exists, not that the default retention reaches
CloudTrail's deliveries or that delivery still works. `get-object-retention` on the newest key under the
trail's prefix answers both: on 2026-08-15 an object delivered at 03:12, after the write, carried
`COMPLIANCE` to 2026-11-13, with three deliveries that day. A pre-existing object returning
`NoSuchObjectLockConfiguration` is correct. The drift half is in the verification table.

#### 9.6 — `CTS3PV8` denies the write to every principal but one

`CTS3PV8`, in the Control Tower guardrail on the `Security` OU (`aws-guardrails-rFWRFL`, `p-2xyaqn66`),
denies `s3:PutBucketObjectLockConfiguration` on the log buckets to every principal but
`arn:*:iam::*:role/AWSControlTowerExecution` (`SUP-026`; `./aws/org-policies.py` condenses the document by
`Sid`). No policy edit fixes that, because the account is administered by the identity the deny is written
against. `AWSControlTowerExecution` exists in every member account and trusts Management, so
`AWS Control Tower Admin` assumed it from Management's CloudShell, and the exemption matched the session
because `aws:PrincipalArn` carries the role ARN (1c decision 7, exercised here). The write, 2026-08-15, from
that session in Log Archive:

```bash
aws s3api put-object-lock-configuration --region us-west-2 --bucket "$BUCKET" \
  --object-lock-configuration '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"COMPLIANCE","Days":90}}}'
```

The borrowed credentials stayed exported in the shell and made the next errors name the wrong account
(Lesson 25), and the account id was derived from the trail's bucket name because the account's
`Account.Name` is `Log Archive Account` (`docs/ORGANIZATION.md`, "Account names in AWS"). Decision 9 holds
why the role was borrowed rather than the residual accepted.

### Step 10 — Decide what the AWS Config recorder records — starting by measuring it

#### 10.1 — Config's cost shape

AWS Config is the landing zone's main recurring cost ([`docs/plan/cost-model.md`](../cost-model.md)):
USD 0.003 per configuration item, recorded in every governed account. 10.3 measured what drives it.

#### 10.2 — No console switch scopes the recorder

Control Tower enables and owns the recorder in every enrolled account, and from landing zone 3.0 records
global resources in the home Region only. Editing the recorder by hand is drift, and denied outright:
`GRCONFIGENABLED`, in every governed OU's guardrail, denies `config:PutConfigurationRecorder`,
`DeleteConfigurationRecorder`, `StopConfigurationRecorder`, the delivery channel and the retention
configuration to every principal but `AWSControlTowerExecution` (1c verification (iii), read 2026-08-13).
The documented path is a deployed solution: a Lambda driven by Control Tower lifecycle events
(`UpdateLandingZone`, `CreateManagedAccount`, `UpdateManagedAccount`) that re-applies a resource-type list
through each account's `AWSControlTowerExecution`.

#### 10.3 — The measurement, and the decision it fed

The readings are of 2026-08-14; the log holds the composition by resource type.

- **Spend**: Cost Explorer in Management showed one usage type, `USW2-ConfigurationItemRecorded`, no rule
  evaluation, a USD 2.20 enrollment day (2026-08-09) and about USD 0.5/month after it, under the
  USD 2.50-5.00 band `docs/PRICING.md` §2 projected. Cost Explorer answered `AWS Control Tower Admin` only
  after the root user activated *IAM user and role access to Billing* in Management that day; a billing
  reading that needs root again means the toggle was reverted.
- **Volume**: each account recorded 79 to 86 resources, a third of them AWS service defaults recorded once
  and never changed (`INV-13`), read with `aws configservice select-resource-config --expression
  "SELECT COUNT(*)"` per `awsds-infra-*` profile and, for Log Archive and Audit, with
  `select-aggregate-resource-config` on Audit's `aws-controltower-ConfigAggregatorForOrganization`.
- **The recorder's shape**: Control Tower's recorder reads `allSupported: true`,
  `includeGlobalResourceTypes: true`, `recordingFrequency: CONTINUOUS`, `recordingScope: PAID` (`INV-13`). `recordingFrequency: DAILY` would
  multiply the line at this change rate (`docs/PRICING.md` §2: the break-even is four changes per resource
  per day), and `GRCONFIGENABLED` denies either lever.

The cost is event-driven: an idle account bills almost nothing, and enrollment or an apply storm is what the
recorder charges for. Decision 4 left the recorder alone. Unenrolling an account cuts the bill and is the
wrong lever: unenrolling `Policy Canary` would remove the Control Tower control baseline that makes D29's
battery a valid test.

#### 10.4 — `iam-root-access-key-check`, not built

[D16](../decisions/D16-break-glass.md) makes an access key on the Management root an invariant and named the
AWS Config managed rule `iam-root-access-key-check` as its instrument. Decision 8 declined the rule on
2026-08-14, once verification (xiii) found Management with neither a recorder nor a delivery channel. What
still governs that choice:

- `IAM_ROOT_ACCESS_KEY_CHECK` is periodic and parameterless, so it is independent of the recorder's scope.
- The rule would have to live in Management, which is exempt from SCPs, so `GRCONFIGENABLED` does not stop a
  hand-made recorder there. An organization rule from Audit's delegated administrator cannot deploy into
  Management, because AWS Config does not create the service-linked role in the management account by
  itself (`docs/REFERENCES.md`).
- The rule and 1a's alarm answer different questions. `awsds-org-root-activity` (1a step 5) sees the act
  of creating a root key, and only while the chain trail → S3 → Logs → filter → alarm is intact; the rule
  would report whether a key exists now.
- The state read in its place is `aws iam get-account-summary --query 'SummaryMap.AccountAccessKeysPresent'`
  from Management, `0` on 2026-08-14, and step 4 of [`break-glass.md`](../runbooks/break-glass.md) §6.

### Step 11 — Enable organization-wide resource sharing, so the Lake Formation shares of Stage 5a can exist (D22, INT-11)

#### 11.1 — `ram:EnableSharingWithAwsOrganization`, called from the *Management* account

`aws ram enable-sharing-with-aws-organization`, run 2026-08-14 in Management as `AWS Control Tower Admin`,
returned `true`, added `ram.amazonaws.com` to the trusted-access list and created
`AWSServiceRoleForResourceAccessManager` (`SUP-100`, `INV-09`). It is an organization setting, not a Data
Governance one. Without it, a Lake Formation grant to another account raises a RAM invitation that someone
accepts by hand, again at every re-creation of the share; with it, accounts in the organization receive
shares directly.

#### 11.2 — Lake Formation cross-account version

Versions below 3 grant only to an explicit list of account ids, never to an Organization or an OU, and the
consumers grow by one per business unit (D35). `aws lakeformation get-data-lake-settings --profile
awsds-infra-data --region us-west-2` read `CROSS_ACCOUNT_VERSION: 4` and `SET_CONTEXT: TRUE` in Data
Governance on 2026-08-14, with no lake, no administrator and both default-permission lists granting `ALL`
to `IAM_ALLOWED_PRINCIPALS`; nothing was written (`SUP-101`).

`put-data-lake-settings` replaces the whole `DataLakeSettings` structure: a call carrying only `Parameters`
clears `DataLakeAdmins` and both default-permission lists, so a write is get-modify-put. Its Terraform face,
`aws_lakeformation_data_lake_settings`, resets both parameters when it names `admins` and omits
`parameters`, after which a grant succeeds on the producer side and no share arrives (`SUP-101`). Stage 5a
step 5.4 took up the instruction this step left: `terraform-live/data-governance/data/lakeformation.tf`
declares `parameters = { CROSS_ACCOUNT_VERSION = "4", SET_CONTEXT = "TRUE" }` beside `admins`, and `DL-5`
in `./aws/datalake.py` reads them back. Writing these settings takes a data lake administrator or
`lakeformation:PutDataLakeSettings`, which the infrastructure user holds through `InfrastructureAccess`.

Version 4 vends credentials through `sts:SetContext`, an action `awsds-org-rcp-perimeter`'s
`EnforceOrgIdentitiesOnRoleAssumption` names. Stage 5a verification ii closed that on 2026-08-19: the RCP
leaves version-4 vending untouched.

#### 11.3 — The checks that answer

`aws ram get-resource-share-associations` lists the associations of shares that exist, so with no share it
returns an empty list whether sharing is on or off (Lesson 13). The two checks that answer:

```bash
aws organizations list-aws-service-access-for-organization --query "EnabledServicePrincipals[?ServicePrincipal=='ram.amazonaws.com']"
aws lakeformation get-data-lake-settings --profile awsds-infra-data --query 'DataLakeSettings.Parameters'
```

The first answers from Identity (`awsds-infra-identity`) as well as from Management and must list
`ram.amazonaws.com`, absent before 11.1 and present after it on 2026-08-14 (`INV-09`). The second must read
a cross-account version of 3 or above.

#### 11.4 — The third INT-11 item

`AWSLakeFormationCrossAccountManager` on the grantor and `ram:AcceptResourceShareInvitation` on each
consumer's data lake administrator are the fallback if 11.1 or 11.2 is ever unavailable. Neither role existed
in this stage, so the item went to Stage 5a step 7, and on 2026-08-19 neither was needed (Stage 5a step 7
and [INT-11](../integrations.md) carry the reading).

#### 11.5 — Why this step is in the landing zone

The step is organization-level and manual, and Stage 5a step 7 assumes it: without it a Lake Formation
grant succeeds on the producer side and the resource never appears on the consumer side, with no error
anywhere.

#### 11.6 — Verification (v)

Verification (v) was void before execution, 2026-08-14: the version read 4 in an account with no lake.
What moved into Stage 5a instead is the defence of a value nobody set (11.2).

### Step 12 — The Region ceiling on `Security`, the OU 7.7 never targeted (open question 16)

Decision 10, taken 2026-08-14, put three controls on `Security`, enabled from Management's Control Catalog
as `AWS Control Tower Admin`: `CT.MULTISERVICE.PV.1` allowing `us-west-2`, `AWS-GR_RESTRICT_ROOT_USER` with
`ExemptAssumeRoot`, and `AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS` without it (D16). 1c step 7.7 had left
`Security` out of its targets, so Log Archive and Audit, the accounts holding the immutable trail and the
organization's findings, were the only governed accounts where a resource could be created in any Region.
`Security` accepted `enable-control` although it is Control Tower's foundational OU, and Control Tower put
the Region control into a new document, `aws-guardrails-KAmzSQ` (`p-idgyiios`), and the root-user controls
into the pre-existing `aws-guardrails-rFWRFL` (`p-2xyaqn66`), a third packing shape (`SUP-021`, `INV-11`).

#### 12.1 — The exemptions, read against the roles that operate there

`Security`'s guardrail is AWS's, not this project's, and Control Tower places resources in those accounts
itself, so the ceiling constrains the service that manages the landing zone. The `CTMULTISERVICEPV1`
statement, read with `describe-policy` from Identity, exempts four Control Tower roles and exempts
`config:*`, `access-analyzer:*`, `iam:*`, `kms:*` and `organizations:*` entirely (`SUP-024`), so the Config
aggregator and `awsds-org-external-access` in Audit are untouched in any Region. It does not exempt
`guardduty`, `securityhub` or `macie2`: Security Hub, delegated to Audit since Stage 5a, and GuardDuty
(Stage 15) and Macie (Stage 11), each to be delegated there, run in `us-west-2` or are denied. A reading
binds to the `Sid`, never to a document id or name (`SUP-021`).

#### 12.2 — Measuring accounts the battery cannot reach

`./aws/probes/scp-battery.py` maps each probe to a CLI profile, and Log Archive and Audit hold none, by
design, so no probe will ever regress-test what `Security` carries. The ceiling was measured once by hand,
2026-08-14, in CloudShell in each account as `AWS Control Tower Admin` → `AWSAdministratorAccess`:

```bash
aws ec2 create-key-pair --key-name probe-region --dry-run --region us-east-1   # explicit deny in a service control policy, naming p-idgyiios
aws ec2 create-key-pair --key-name probe-region --dry-run --region us-west-2   # DryRunOperation
```

`create-key-pair --dry-run` authorizes on a name alone and needs no AMI lookup in the denied Region. The
standing instrument is the document read from Identity, `CHK-1`, `CHK-2` and section 4 of
`./aws/org-policies.py`, where a `Security` row reading `-` is a regression. No profile is created for
these accounts to make the battery work: it would be an SSO assignment into the most sensitive member
accounts, bought to save two commands.

#### 12.3 — The root-user controls

Member accounts hold no root credentials since 1a step 6.4, so the controls' one live effect is on
`sts:AssumeRoot` sessions, which is why `ExemptAssumeRoot` is set on `AWS-GR_RESTRICT_ROOT_USER`
(`SUP-022`). No probe can confirm it: every principal here is an Identity Center role, and `ArnLike …:root`
never matches one. `CHK-1` reads `GRRESTRICTROOTUSER` ANDing `Null: aws:AssumedRoot = true` with the
root-ARN test, and `CHK-2` reads the access-key control carrying no exemption, as D16 requires; both passed
on 2026-08-14.

#### 12.4 — The control is reversible

Disabling a control deletes the document Control Tower created for it, as 1c step 7.7 measured on
`Sandboxes` (`p-h7lc62d0`, `SUP-021`), so getting decision 10 wrong costs one disable.

#### 12.5 — Verification (xiv)

12.2's probe answers the first half of verification (xiv), and 12.1's exemption reading the second.

## Decisions

*The numbering is the landing zone's: decision 2 belongs to [Stage 1b](stage-01b-identity-and-controls.md),
and 1, 5, 6 and 7 to [Stage 1c](stage-01c-preventive-policies.md).*

| # | Decision | Step | Reversible? |
|---|---|---|---|
| 3 | The Object Lock retention: 90 days, compliance mode, taken 2026-08-15. Its cost is zero: the bucket already expires current and noncurrent versions at 365 days, so a retention below 365 adds no storage, and 90 days gives a quarter of detection window with wide clearance. It binds the lifecycle, which may never be shortened below the retention, or the landing zone's own expirations fail against locked versions, unfixably (Stage 12 step 3.2, `INV-14`) | 9.3 | No: compliance mode cannot be shortened and Object Lock cannot be disabled |
| 4 | Whether the Config recorder is changed after the measurement: left alone, taken 2026-08-14, revisited at Stage 12 step 6. About USD 0.5/month stood against a lifecycle-event Lambda with a StackSet and a role per account, and a wrong exclusion list breaks a detective control silently, since Control Tower's controls and Security Hub consume Config. The obvious exclusion list, the third of each account's items that are AWS service defaults, saves under a dollar across the organization in total, because they are recorded once. The revision signal is EC2/ENI churn, not the resource count | 10.3 | Yes |
| 8 | Whether a Config recorder is turned on in Management for one rule: no, taken 2026-08-14. Management has neither a recorder nor a delivery channel, so the rule meant a bucket, a bucket policy, a delivery channel, a recorder and the rule, hand-made in the account kept out of Terraform, to answer one boolean. `AccountAccessKeysPresent` read `0`, which closes for good the one window the alarm cannot see, a key created before 1a step 5. The invariant rests on 1a's alarm plus the state read in [`break-glass.md`](../runbooks/break-glass.md) §6 step 4. The residual: if the alarm chain breaks silently and a root key is created in that window, nothing reports it until a human looks. Management's missing configuration history is a row of [`institutional-delta.md`](../institutional-delta.md). Revision trigger: if Management becomes recorded for any other reason, the rule costs nothing and goes on then. Its named candidate, Stage 5a's Security Hub central configuration, was checked on 2026-08-20 and does not fire: Security Hub CSPM records no account, and the one path that creates a recorder, the v2 product beside CSPM, is refused (Stage 5a steps 13.0 and 13.1c). Management stays unrecorded and outside Security Hub, with no candidate left before Stage 12 | 10.4 | Yes |
| 9 | Whether step 9 runs, and as which principal: borrow `AWSControlTowerExecution` from Management, taken 2026-08-15. Declining leaves open what the step closes, since `CTS3PV8` allows `s3:DeleteObject` and `s3:DeleteObjectVersion` to everyone and D34 made the defended-against principal permanent; a project-owned second trail solves by duplication what one call solves. The borrow costs precedent, not privilege: whoever performs it already administers that account, and the session adds exactly the set `CTS3PV8` denies. It is the only sanctioned by-hand use of that role, and any future one is a new decision. Object Lock cannot be undone by this project or by Control Tower, so a landing-zone update can fail on it but not revert it | 9.6 | The choice is; its consequence is not (decision 3) |
| 10 | Whether `Security` gets the Region ceiling, and the root-user controls with it: yes, taken 2026-08-14. The ceiling was free, everything in Log Archive and Audit being `us-west-2`, against those two accounts staying the only governed ones without it. It commits GuardDuty, Security Hub and Macie to `us-west-2` (12.1). `ExemptAssumeRoot` is set, and only a document read confirms it (12.3) | 12 | Yes: disabling a control deletes its document (12.4) |

## Verifications

*The numerals are the landing zone's, so they are not contiguous here.*

| # | Question | Step | Answer |
|---|---|---|---|
| iv | Does Object Lock on the Control Tower-managed bucket raise landing-zone drift, and does it survive a landing-zone update, an account update or a re-enrollment? | 9.5 | The first half was read 2026-08-15: the lock reaches new deliveries (9.5), and `get-landing-zone` read `ACTIVE`, `driftStatus: IN_SYNC`, version 4.0 equal to the latest. `IN_SYNC` is a weak negative: drift detection watches a closed list of what Control Tower owns (its `aws-guardrails-*` policies, OU and account placement, `AWSControlTowerExecution`, the Config recorder, the log bucket's policy, the trail's configuration), so it confirms nothing was tripped and predicts no update, which re-applies the baseline without consulting drift; the same fact is why 1c's customer SCPs never raised drift. The second half stays provisional until the next landing-zone update, account update or re-enrollment; since Control Tower cannot remove Object Lock either, the failure would be an update erroring, not reverting |
| v | Can the Lake Formation cross-account version be raised to 3 or above with no lake in the account? | 11.6 | The question was void, answered 2026-08-14 before execution: the version read 4, with `SET_CONTEXT: TRUE`, in an account with no lake and no administrator |
| xiii | Does the Control Tower landing zone record the Management account at all? | 10.4 | No. From Management as `AWS Control Tower Admin` on 2026-08-14, `aws configservice describe-configuration-recorders` and `describe-delivery-channels` both return an empty list, the answer rather than an error, and the organization aggregator in Audit lists every governed account but not Management (`INV-13`). `docs/plan/cost-model.md`'s assumption, and its Config row's account count, hold |
| xiv | Does a Region control on `Security` deny `us-east-1` and leave `us-west-2` working in both Log Archive and Audit, without touching Control Tower's own operations there? | 12.5 | The first half was answered 2026-08-14 in both accounts by 12.2's probe: `us-east-1` denied naming `p-idgyiios`, `us-west-2` `DryRunOperation`. The second half is provisional: 12.1's reading exempts the four Control Tower roles and `config:*` entirely, and it is re-checked at the next landing-zone update, account update or re-enrollment, as (iv) and 1b's (vi) are |

---

*Stage index: [docs/plan/stages/INDEX.md](INDEX.md) · Previous: [Stage 1c](stage-01c-preventive-policies.md) · Next: [Stage 2](stage-02-terraform-foundation.md)*
