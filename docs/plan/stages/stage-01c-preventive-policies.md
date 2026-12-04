# Stage 1c — Preventive policies: SCP, RCP, tag and declarative

| | |
|---|---|
| **Status** | **Done 2026-08-14**, 7.0 to 7.8 on 2026-08-13 and 2026-08-14 ([log](../../log/log-stage-01c-preventive-policies.md)). Ten documents across the four policy types: six on the organization root and one SCP on each of `Workloads`, `Data`, `Interactive` and `Identity`; Control Tower's Region control (`CT.MULTISERVICE.PV.1`, `us-west-2`) and both root-user controls on those four OUs and `Policy Test`; account-level S3 Block Public Access in every account but `EXC-01`'s suspended one. The full battery read **93 as expected, 0 unexpected, 0 untested** on 2026-08-14, read-back clean. **7.8's RCP locked every SSO user out of every member account** by naming `sts:AssumeRoleWithSAML`/`TagSession`, the only actions an `AWSReservedSSO_*` trust policy permits; it was rescoped to `sts:AssumeRole` + `sts:SetContext` after AWS's `CT.STS.PV.1`, and **no `sts:` action is added to that document without reading that control's exclusion note** (Lesson 24, `SUP-012`). Stage 2 step 5.5 imported the ten documents and their attachments into [`terraform-live/identity/org-policies/`](../../../terraform-live/identity/org-policies/README.md), where later stages amend them; what each statement does is [`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md). Left to others: the revision triggers written here (a member-account trail for CloudTrail, `http_tokens_enforced`, `guardduty:UpdateDetector` against Stages 15 and 11) are kept in `POLICIES.md`; a new account's BPA is [D34](../decisions/D34-account-vending.md)'s post-vend baseline, item 3; `Security`'s missing Region ceiling went to [Stage 1d](stage-01d-org-wide-enablement.md) step 12 as open question 16 |
| **Prerequisites** | [Stage 1b](stage-01b-identity-and-controls.md), closed 2026-08-12: the six SSO profiles of its step 5, `awsds-policy-canary` among them, and an administrator in the canary account (1b step 3.1). No policy written here names a permission set |
| **Consumes** | [D6](../decisions/D06-dlp-approach.md), [D10](../decisions/D10-identity-center-delegation.md), [D15](../decisions/D15-tls-internal.md), [D16](../decisions/D16-break-glass.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D19](../decisions/D19-derived-zone.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D22](../decisions/D22-data-governance-account.md), [D23](../decisions/D23-ou-structure.md), [D25](../decisions/D25-drop-box-consumer.md), [D26](../decisions/D26-unified-studio.md), [D27](../decisions/D27-catalog-maintenance.md), [D28](../decisions/D28-workflow-contract.md), [D29](../decisions/D29-policy-canary.md), [D30](../decisions/D30-scp-recovery.md), [D33](../decisions/D33-control-tower-admin-user.md), [D34](../decisions/D34-account-vending.md), [D35](../decisions/D35-sandbox-cardinality.md), [D37](../decisions/D37-nested-ou-inheritance.md) |
| **Proves** | **Constrains** [INT-12](../integrations.md): the root deny on `datazone:CreateDomain` (7.5) closes its fallback of one domain per Interactive account unless the policy is amended first. **Touches [INT-01](../integrations.md) and [INT-07](../integrations.md)**: the RCP covers ECR and admits both cross-account image paths by `aws:PrincipalOrgID`, while ECR's own fetches pass its `aws:PrincipalIsAWSService` carve-out |
| **Log** | [`docs/log/log-stage-01c-preventive-policies.md`](../../log/log-stage-01c-preventive-policies.md): every policy id, recorded beside its file name as it was attached, and every probe's outcome |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, IAM rules),
[`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md) for what each statement denies and
why, and [`docs/plan/runbooks/scp-battery.md`](../runbooks/scp-battery.md) for the battery.*

---

This stage is one step and keeps its number, step 7: the landing zone's second half was one stage until
2026-08-09, so a `Stage 1b step 7` reference elsewhere means this file's `Stage 1c step 7`. Navigate by
**7.0-7.8**.

## What the stage attached, and where

| Object | Target | Step |
|---|---|---|
| Account-level S3 Block Public Access, all four flags | every account but `EXC-01`'s suspended one | 7.4 step 1 |
| `awsds-org-scp-baseline`, `awsds-org-scp-perimeter` (SCP) | organization root | 7.5, 7.5a |
| `awsds-org-scp-ou-workloads`, `-data`, `-interactive`, `-identity` (SCP) | the OU each names | 7.6, 7.6a |
| `CT.MULTISERVICE.PV.1` (`us-west-2`), `AWS-GR_RESTRICT_ROOT_USER` with `ExemptAssumeRoot`, `AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS` | `Policy Test`, `Workloads`, `Data`, `Interactive`, `Identity` | 7.7 |
| `awsds-org-scp-tag-enforcement` (SCP), `awsds-org-rcp-perimeter` (RCP), `awsds-org-tag-policy` (tag policy), `awsds-org-declarative-ec2` (EC2 declarative policy) | organization root | 7.8 |
| Nothing of this project's | `Security` (Control Tower's guardrails only), `Policy Test` (candidates under test only), `Sandboxes` (inherits `Interactive`, D37) | 7.6, 7.7 |

Everything here is `[P]` (D11): nothing is torn down between sittings.

## Recovery from a bad deny

A policy attached here has no in-account repair. A bad `Deny` is undone by a detach from the Management
account, which SCPs and RCPs never reach (D16), and since D30 was reverted that detach is the whole recovery
path. The procedure is therefore the runbook's "Before the first attach": the Management console open as
`AWS Control Tower Admin` and the `detach-policy` command written down before an attach, the policy id
recorded in the log as it is attached, and the candidate exercised against `Policy Canary` first (D29).

---

## Steps

### Step 7 — Preventive policies

#### 7.0 — Preflight: measure the ground, then write

Run 2026-08-13, before any document was written, with two read-only scripts that are re-run rather than
remembered: [`aws/org-policy-baseline.py`](../../../aws/INDEX.md) (steps 1, 2, 3 and 5) and
[`aws/account-bpa.py`](../../../aws/INDEX.md) (step 4). The ids they collected are in the log.

**1. The organization's coordinates.** `FeatureSet` is `ALL`, which RCPs require. The tree is two levels
deep (`Sandboxes` under `Interactive`, `INV-03`), so OUs are listed once per level. 7.5's `datazone`
carve-out needs the `Data` OU's full path, which `render.py` fills from the API (7.1).

**2. What Control Tower had already attached** (verification (iii)): one `aws-guardrails-*` SCP beside
`FullAWSAccess` on every OU but `Sandboxes`. Read with `describe-policy`:

- Config is already denied: `GRCONFIGENABLED` covers the recorder, the delivery channel and the retention
  configuration, carved out for `AWSControlTowerExecution`. So is tampering with the `aws-controltower-*`,
  `*AWSControlTower*` and `stacksets-exec-*` roles, the Control Tower log groups, SNS topics, EventBridge
  rules, Lambda functions and buckets. 7.5 duplicates none of it: a second copy spends SCP budget and adds a
  second place to get the carve-outs wrong, and those carve-outs keep the landing zone able to update itself.
- CloudTrail is denied nowhere (no `cloudtrail:` action in any guardrail) and GuardDuty is covered by
  nothing; 7.5 settles each.
- `Identity` carries the standard eight-statement guardrail, the same as `Workloads`, `Data`, `Interactive`
  and `Policy Test`, so it is registered. `Security` adds three statements, `CTSNSPV1`, `CTS3PV7` and
  `CTS3PV8`, on the log-archive, access-logs and CloudTrail buckets and the centralized-logging SNS topic;
  none means anything for an account holding neither, so no elective control is owed to `Identity`.
- Every Organizations policy read answered from the Identity account (verification (x)).

**3. Each OU's enabled controls**, which only Management answers: from a member account `controltower
list-enabled-controls` fails with *"you must create a landing zone first"* (`SUP-023`). Run as
`python3 aws/org-policy-baseline.py -` in CloudShell on Management as `AWS Control Tower Admin`, 2026-08-13:
the same nine `AWS-GR_*` controls, all `SUCCEEDED`, on `Workloads`, `Data`, `Interactive`, `Identity` and
`Policy Test`; on `Security` those nine plus `CT.S3.PV.7`, `CT.S3.PV.8` and `CT.SNS.PV.1`, the control half of
its three extra statements; on `Sandboxes` an empty list, not an error, which left its registration to 7.7's
`enable-control` (verification (xi)).

**4. Account-level Block Public Access before 7.4.** Every account with a profile, the canary included, read
`NoSuchPublicAccessBlockConfiguration` on 2026-08-13, so 7.4 step 1 had work in each. `./aws/account-bpa.py`
reports that answer as `NOT SET` and never counts a `(failed)` profile as compliant; Management, Log Archive
and Audit hold no profile and are read with `-` in their own CloudShell. It is re-run at every vend.

**5. The policy quota.** Service Quotas publishes no policy quota for `organizations` (`SUP-023`), so the
budget is AWS's documented number: since May 2026, **10 SCPs per node and 10 240 characters per policy**,
with RCPs unchanged at **5 and 5 120** ([`docs/REFERENCES.md`](../../REFERENCES.md)). At attachment the root
carries four SCPs (`FullAWSAccess`, baseline, perimeter, tag enforcement) and each OU four (`FullAWSAccess`,
its Control Tower guardrail, its tier, the Region control's document). Count again before a fifth document
goes to a node; the RCP budget is the tighter one.

#### 7.1 — The rules that survive from D30

- **No `Deny` carries a blanket exemption for any principal** (D30, reverted). Carve-outs are per function
  and per statement: the catalog-maintenance role against the `Data` OU's crawler runs (D27), the `Data` OU
  against `datazone:CreateDomain` (D26), the `InfrastructureAccess` role against the BPA deny (decision 7).
- **A condition that appears in several documents is generated, not typed** (Lesson 14). The tracked files in
  `policies/` (and `canary/` for throwaway candidates) carry placeholders; `render.py` fills them from the API
  into untracked `aws/output/rendered-policies/`, refuses to leave one unsubstituted and prints each
  document's size against its limit. The paste came from the rendered copy.
- **A document is a file before it is pasted.** Every statement gets a row in `POLICIES.md` in the same
  sitting, because JSON carries no comments, and the returned policy id goes into the log beside the file
  name, which made the detach command executable and let Stage 2 step 5.5's import compare a document with
  itself.
- **An ARN condition enumerates its principals and never uses a wildcard account**, except where a decision
  argues one: decision 7 was the first, and `docs/plan/conventions.md` records each beside the rule it bends.
- **One well-`Sid`-ed document per node** rather than several thin ones, against 7.0 step 5's budget. How a
  document reaches an OU or account added later is D34's rule, written into `docs/plan/conventions.md` at
  Stage 2.

#### 7.2 — Preconditions

Done 2026-08-13 as `AWS Control Tower Admin` in Management's CloudShell: `aws organizations
enable-policy-type` on the root for `RESOURCE_CONTROL_POLICY`, `TAG_POLICY` and `DECLARATIVE_POLICY_EC2`, the
three types Control Tower leaves off (only `SERVICE_CONTROL_POLICY` was enabled, measured 2026-08-11), after
which `list-roots` read all four `ENABLED`. RCPs also need the organization's all-features set (7.0 step 1).
The Identity account could read this state and not change it. The battery's own preconditions were the
canary profile answering as `AWSReservedSSO_AWSAdministratorAccess_*` (1b step 3.1) and 7.4 step 1's BPA.

#### 7.3 — The battery, run against `Policy Canary` before anything reaches a real OU (D29)

The executable form is [`docs/plan/runbooks/scp-battery.md`](../runbooks/scp-battery.md), run by
`./aws/probes/scp-battery.py` and re-run whenever a policy is amended; it holds every probe with its two
distinguishable outcomes. The rules it encodes:

- **One policy at a time, from an administrator principal**: an SCP is a ceiling, so a deny exercised by a
  principal that lacked the permission proves nothing. **Both directions**: what must now fail, and what
  must still succeed: `sts:GetCallerIdentity`, `s3:ListAllMyBuckets` (`s3:ListBucket` is a different action,
  about the objects in one bucket), `ec2:DescribeVpcs`, and the `us-east-1` reads `iam:ListRoles`,
  `budgets:DescribeBudgets` and `ce:GetCostAndUsage`.
- **`--dry-run` wherever the API takes it**; where it does not, the cleanup is planned before the call.
  Throwaway objects in `Policy Canary` (a bucket, a repository, an IAM user) are the one exception to that
  account staying empty, deleted in the same sitting (`docs/plan/conventions.md`).
- **The denial's wording is read, never the exit code**: *"with an explicit deny in a service control
  policy"* followed by the policy id (`SUP-020`).
- **The trusted-resources deny is tested by its complement.** No bucket outside the organization exists to
  write to, and `s3:PutObject` is a CloudTrail data event the Control Tower trail does not record. The
  canary copy `canary/awsds-canary-scp-perimeter-inverted.json` differs from the real statement by one
  comparison (`StringEqualsIfExists` for `StringNotEqualsIfExists`) and must deny a write to a bucket and a
  repository the organization owns; the ECR run is separate because key population is a property of each
  service. A write to a genuinely external bucket being denied rests on that one-character review.
- **Every condition naming a principal is exercised in both directions.** `aws:PrincipalArn` of an Identity
  Center session is the IAM role ARN, not the `assumed-role` form `sts:GetCallerIdentity` prints, so a
  condition written from that output matches nothing (the runbook's phase 2).
- A root document reaches `Policy Canary` too, so every later candidate is tested on top of the attached
  ceiling (the runbook's "The canary's permanent limitation").

Phases 0 to 3 ran 2026-08-13 for the root set. Phase 1's inverted perimeter on `Policy Test` (`p-539eaz19`)
denied `s3:PutObject` and `ecr:InitiateLayerUpload`, naming itself: the `IfExists` pair evaluates as
written, the deny reaches an ordinary principal and `aws:ResourceOrgID` populates on an ECR request. Phases 2
and 3 are 7.5's. The throwaway bucket and repository were deleted the same sitting and the canary read back
empty.

#### 7.4 — The order of attachment. This is an instruction, not a listing order

Two pairs interlock, and attaching in listing order breaks one of them.

1. **Account-level S3 Block Public Access in every account, before the root deny on changing it.** Done
   2026-08-13: from the laptop under `awsds-infra-sandbox-1`, `-dev` (the account is `Staging` since Stage
   6b), `-prod`, `-data` and `-identity` through `InfrastructureAccess` and under `awsds-policy-canary`, and
   as `AWS Control Tower Admin` in the CloudShell of Management, Log Archive and Audit; `./aws/account-bpa.py`
   then read all four flags `true` in every profiled account. `EXC-01`'s suspended account is not ours and
   was left out. There is no cross-account API for the setting, so each call runs inside the account it
   configures, and an account vended later owes the same call ([D34](../decisions/D34-account-vending.md)
   item 3), which decision 7's carve-out makes possible after the root deny:

   ```bash
   aws s3control put-public-access-block --account-id <ACCT> --profile <PROFILE> \
     --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
   ```

   The setting is hand-managed: **`aws_s3_account_public_access_block` is never declared in a slice**. The
   root deny would not stop such an apply, since it exempts the principal Terraform runs as, and the setting
   would then have two owners, the hand-made one and a state file (`docs/plan/conventions.md`,
   `scripts/check-tf-conventions.py`). The module-level block of Stage 2's `s3-bucket` covers only the
   buckets it creates; this one is the blanket.
2. **Then the organization-root SCP set (7.5).** In the other order its deny on
   `s3:PutAccountPublicAccessBlock` blocks the call that sets what it protects, in every account at once.
3. **Then** the per-OU sets: `Workloads`, `Data`, `Identity` and `Interactive` (7.6).
4. **Then** the Control Tower controls (7.7).
5. **Then** the RCP, the tag policies and the declarative policy (7.8).

The same interlock reaches 7.7: the Region control's exemption list must hold
`s3:PutAccountPublicAccessBlock` and `s3:ListAllMyBuckets`, account-level calls evaluated outside any Region,
and it does.

#### 7.5 — The organization-root SCP set

Attached to the root on 2026-08-13, after 7.4 step 1: `awsds-org-scp-baseline`, then `awsds-org-scp-perimeter`.
Two documents rather than one because the perimeter is the statement most likely to be amended, so it is
detached and re-attached on its own. The root carries no Control Tower
guardrail, so its budget is this project's alone. Each `Sid`, with what it denies and why, is a row of
[`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md); what this step settled beyond those
rows:

- **`DenyLeaveOrganization`** answers a measured path: every vended account carries
  `AWSOrganizationsFullAccess` → `AWSControlTowerAdmins` (`docs/AWS_STATE.md` A.1), and one
  `LeaveOrganization` call from a member account drops every SCP and control on it. Never probed, its allowed
  outcome being the damage. What else that managed policy reaches was open question 11, measured at Stage 2.
- **Config, GuardDuty and CloudTrail** follow 7.0 step 2: Config is Control Tower's and is not written again;
  GuardDuty is covered by nothing, so its denies are in the baseline, inert until Stage 15 turns the service
  on; CloudTrail is left undenied by decision (see Decisions). A deny on `access-analyzer:DeleteAnalyzer`,
  protecting the organization analyzer 1b step 8.2 created in Audit, was considered and not adopted: the
  analyzer is re-created in one call, its deletion is a management event the trail records, and the deny
  would bind the Audit administrator who would re-create it.
- **The perimeter's condition** is `StringNotEqualsIfExists` on `aws:ResourceOrgID` beside `BoolIfExists`
  `aws:PrincipalIsAWSService` `false`: a plain `StringNotEquals` is true when the key is absent, and the
  second pair keeps the deny off calls AWS services make on the organization's behalf. Writes only, since a
  read-side deny of this shape breaks `docker pull` and package installs. Because an `IfExists` or negated
  condition is true when the key is absent, an action that does not populate the key is denied
  unconditionally, so the action list is enumerated and **an action wildcard is forbidden**: `s3:Put*` would
  deny `s3:PutAccountPublicAccessBlock` everywhere, beyond decision 7's carve-out in the other document.
  That rule, found writing this statement, is in `docs/plan/conventions.md`.
- **Snapshot and AMI sharing is denied unconditionally at the root**: a snapshot handed to an outside account
  in two API calls is the one exfiltration route no network control sits on, and RCPs cover neither EC2 nor
  RDS, so the deny is an SCP and not part of 7.8's RCP (D6, D19). 7.5a added the export half.
- **`ecr-public:*` is denied as a namespace**: the perimeter cannot see a publication, because a public
  repository is inside the organization and `aws:ResourceOrgID` matches. 7.7 found the Region control exempts
  the namespace, so this statement is its only deny.
- **`DenyAccountBpaChangeExceptInfrastructure`** carries decision 7's carve-out, `ArnNotLike` on
  `aws:PrincipalArn` =
  `arn:aws:iam::*:role/aws-reserved/sso.amazonaws.com/*AWSReservedSSO_InfrastructureAccess_*`. The `*` after
  the service path absorbs the Region segment Identity Center inserts, IAM wildcards not being path-aware.
  One action covers both directions: the `DeletePublicAccessBlock` API is governed by
  `s3:PutAccountPublicAccessBlock`.
- **`DenyDataZoneDomainOutsideDataOu`** makes D26's one domain a control. `CreateDomain` alone, never
  `datazone:*` at the root, because the Sandbox accounts need `PutEnvironmentBlueprintConfiguration`; the
  carve-out is a condition on the root deny (`aws:PrincipalOrgPaths` admitting the `Data` OU's full path),
  never an `Allow` in the `Data` set. It forbids INT-12's fallback of one V2 domain per Interactive account:
  taking that fallback means amending this policy first.

The battery, 2026-08-13: the baseline denied `iam:CreateUser`, `ec2:ModifyImageAttribute`,
`ecr-public:DescribeRegistries`, `guardduty:DeleteDetector` and the canary's BPA change, each naming
`p-1fp032g8`, while `InfrastructureAccess` (`awsds-infra-dev`) still set BPA, so the carve-out matches the
role-ARN form. With the perimeter attached as well, the in-org `s3:PutObject` and `ecr:InitiateLayerUpload`
still succeeded. Two probes measured nothing because the service validates before it authorizes (`SUP-001`):
`ec2:ModifySnapshotAttribute` (verification (xii)) and `datazone:CreateDomain`, whose two directions were
exercised at [Stage 6](stage-06a-unified-studio.md) step 0 on 2026-08-21.

##### 7.5a — the root document, re-read against AWS's action list (2026-08-13)

The review held after 7.6's attachments, run over the root documents against the machine-readable action
list, amended `awsds-org-scp-baseline`; the perimeter stood unchanged.

- **`DenyGuardDutyTampering`** named the deprecated `DisassociateFromMasterAccount` and not its replacement;
  both spellings exist as actions. Added: `DisassociateFromAdministratorAccount`, the current member-detach
  pair `DisassociateMembers` and `StopMonitoringMembers`, and `DeletePublishingDestination` and
  `UpdatePublishingDestination`, which kill or redirect the export of findings without touching a detector.
- **Sharing is one way an image leaves the organization; writing it to a bucket is the other.** A new `Sid`,
  `DenyImageAndSnapshotExport`, denies `ec2:CreateStoreImageTask`, `ec2:ExportImage`,
  `ec2:CreateInstanceExportTask` and `rds:StartExportTask`, apart from the sharing statement because the
  mechanisms and their probes differ and the log names the old statement.

A root document reaches `Policy Canary`, so the amendment went back through phases 1 to 3, not phase 4b
(the runbook). Every probe was denied naming `p-1fp032g8`: `DisassociateFromAdministratorAccount`,
`UpdateDetector`, `StopMonitoringMembers`, `ExportImage`, `CreateInstanceExportTask`, `CreateStoreImageTask`
and `rds:StartExportTask`. GuardDuty authorizes before validating its detector id, so its probes worked with
an invented id while the service is off; `CreateStoreImageTask` reached authorization only with a real
public AMI; `ec2:StartInstances` stayed untested (`SUP-001`, Lesson 21).

`guardduty:UpdateDetector` is denied unconditionally on the root, so it reaches Audit, the GuardDuty
administrator: organization-wide administration is unaffected, but a feature change on Audit's own detector
is denied, which [Stage 15](stage-15-guardduty.md) decision 1 and [Stage 11](stage-11-dlp.md) step 4 both
meet. It stays unconditional because a carve-out would name a role that did not exist; the procedure is the
note under the baseline table of `POLICIES.md`.

#### 7.6 — The per-OU sets

One tier per OU policy set (D23), on top of the root set. Four documents, attached 2026-08-13 to their OUs
after being parked together on `Policy Test` for phase 4, and re-probed from each OU's own account once moved.
The `Sid`s are `POLICIES.md`'s; what each OU's set was written against:

- **`Workloads`** (D17, D20): the interactive SageMaker surface, enumerated (`CreateDomain`,
  `CreateUserProfile`, `CreatePresignedDomainUrl`, `CreateSpace`, `CreateApp`, `StartSession` and decision 1's
  two actions), never `sagemaker:Create*`, because `CreateModel`, `CreateEndpoint` and `CreateTrainingJob` are
  what deployment targets are for. `datazone:*` as a whole namespace, since DataZone gains APIs and an
  enumerated deny goes stale toward the false negative; it closed a local domain, a blueprint configuration
  (`PutEnvironmentBlueprintConfiguration` mints provisioning and manage-access roles even where provisioning
  fails) and the non-ML blueprints, none of which passes through `sagemaker:*`. The gate is the target account
  being unable to configure a blueprint, not a RAM invitation: shares inside the organization arrive without
  one (Stage 1d step 11). Stage 19 decision 13 (b) later excepted three principal patterns.
- **`Data`** (D22): nothing runs there, so `DenyUserCompute` takes `sagemaker:Create*` plus `StartSession`
  (which the wildcard does not match), the Glue dev-endpoint, job (D25) and interactive-session actions, and
  ECS and Lambda creation; a second statement denies `s3:DeleteBucket` and `lakeformation:DeregisterResource`. Two
  per-statement carve-outs: `datazone:*` stays reachable (D26), and the crawler and column-statistics
  **runs** are allowed to `awsds-data-catalog-maintenance` alone (D27). The carve-out is on the run and not
  the creation, because creating a crawler is `InfrastructureAccess`'s work and the run is what samples
  object contents; the role name is a contract with [Stage 5a](stage-05a-data-foundation.md).
- **`Interactive`** (D21): decision 1's one statement. No SCP implements "human infrastructure changes
  denied" there: `DataScientistAccess` and its permissions boundary, an identity policy, do (Lesson 5).
  `StartSession` is denied in the other three documents and not here, because the remote IDE is a feature
  `CLAUDE.md` asks for; its file-transfer channel to a laptop is [open question](../open-questions.md) 14 and
  a Stage 11 threat-model item. Attached to `Interactive` and never to `Sandboxes`: inheritance governs a
  unit vended later on arrival, and a set attached twice diverges (D23, D35, D37).
- **`Identity`** (D10, D23): the account was refused a vend into the foundational `Security`, so it sits in
  an OU of its own, which 7.0 step 2 found registered. Its set is `Data`'s `DenyUserCompute`, since only
  Terraform managing Identity Center runs there; not `Data`'s whole set, whose bucket and Lake Formation
  denies and carve-outs mean nothing in an account holding neither.

What the run settled, beyond the deny half working:

- The denial message names the policy id, so attribution needs no CloudTrail. When several attached
  documents deny one call it names one of them: parked together on `Policy Test`, the `Interactive` document
  decided nothing until it reached its own OU (`SUP-020`, Lesson 20).
- Decision 1 costs no feature: from `awsds-infra-dev` and `awsds-infra-sandbox-1`,
  `sagemaker:CreateNotebookInstance` is denied while `sagemaker:CreateSpace` and `datazone:ListDomains`
  succeed.
- `Sandboxes` is governed by inheritance: the same deny fires in `awsds-infra-sandbox-1`, the SCP half of
  verification (xi).
- `Data` and `Identity` differ exactly where written: `glue:StartCrawler` and
  `lakeformation:DeregisterResource` are denied in Data Governance and allowed in Identity, so neither leaks
  from the root; `datazone:*` is denied in `Workloads` and allowed in `Data`.
- Untested: `s3:DeleteBucket` (S3 answers `NoSuchBucket` before authorizing, `SUP-001`; its `Sid` is proven
  through `DeregisterResource`) and the D27 carve-out's positive half, which `POLICIES.md` records as
  verified by reading.

**The Unified Studio surface, by API rather than by feature name** (verified 2026-08-13), the evidence behind
decision 1 and verification (viii):

| Feature `CLAUDE.md` names | What it calls |
|---|---|
| Jupyter notebooks, as many as the user likes | a space plus an app, `sagemaker:CreateSpace` and `sagemaker:CreateApp`; not `CreateNotebookInstance`, the standalone pre-Studio product |
| VS Code, a local VS Code included | the same pair with a Code Editor app, plus `sagemaker:StartSession` for the remote connection, which matches neither `sagemaker:Create*` nor `datazone:*` |
| catalog, explorer, SQL | `datazone:*` for the catalog; `athena:*`, `glue:Get*`, `redshift-serverless:*` for the query |
| S3 buckets from the SMUS UI | project buckets provisioned by a blueprint's own role, not by the user |
| workflows and Visual ETL | MWAA and Glue, the surface of D7, D28 and Stage 10 |
| AI models | `bedrock:*` and the SageMaker inference actions |

##### 7.6a — the amendment the post-attachment review produced (2026-08-13)

Re-reading the four documents against what the probes had measured found no error and three gaps of scope,
two of them amended in `awsds-org-scp-ou-data` and `awsds-org-scp-ou-identity`:

- **`DenyUserCompute` did not hold its own name** (Lesson 5): `ec2:RunInstances` is one launch door of
  several. `CreateFleet`, `RequestSpotInstances` and `RequestSpotFleet` start instances without calling it,
  and `StartInstances` restarts a stopped one; all four were verified as real names against the
  machine-readable list and added to both documents. An Auto Scaling group launches through a service-linked
  role, which SCPs do not reach, and stays the residual (`POLICIES.md`).
- **The D27 carve-out lacked the service guard** the root's conditioned statements carry: an `ArnNotEquals`
  carve-out exempts only principals it can spell, so a crawler run initiated by Glue itself would have
  fallen on the deny side. `BoolIfExists` `aws:PrincipalIsAWSService` `false` was added; nothing can measure
  it.
- **Two absences were written down** in `POLICIES.md`: `athena:StartQueryExecution`, allowed in `Data` then
  for Stage 5a's Iceberg maintenance and denied since 2026-08-20 (Stage 5a pass 4e), and EMR, EMR Serverless
  and Batch, which nothing in the design uses.

Uploaded and re-probed the same day in each OU's own account (phase 4b; the canary cannot reach these OUs),
from `awsds-infra-data` and `awsds-infra-identity`: `ec2:RequestSpotInstances` and `ec2:CreateFleet` denied in
both, naming each OU's document; `ec2:StartInstances` untested, validated first; `glue:StartCrawler` still
denied in `Data`, so the guard did not invert the carve-out, and allowed in `Identity`; the floor intact.
`CreateFleet --dry-run` authorizes before resolving its launch template, so the door this amendment was
written for is proven directly (`SUP-001`). Nothing was created.

`s3:DeleteBucket` stays unconditional in `Data` although it reaches every bucket in the account and stops a
`terraform destroy`: a statement scoped to a bucket-name pattern would leave anything outside the pattern
unprotected, and binding the builder is what makes it a control. The amendment procedure is Stage 5a's.

#### 7.7 — The Control Tower managed controls: use theirs, do not hand-roll them

A managed control is enabled only on a registered OU (7.0 step 3). Each enablement is a Control Tower
operation, serialized and minutes long, that blocks other landing-zone operations while it runs; a control
is reversible from the Control Tower console.

**Region restriction**, `us-west-2` only, by `CT.MULTISERVICE.PV.1` per OU (decision 6). A hand-written one
fails three ways: global services answer in `us-east-1`, so the exemption has to be `NotAction` on their
prefixes, never `us-east-1` among the allowed Regions, which would permit `ec2:RunInstances` in a Region with
no Config recorder, GuardDuty or endpoints; that list has to stay complete as AWS ships services, and AWS
maintains its own; and the landing zone's roles need principal exemptions. Enabled 2026-08-13 on `Policy Test`
first, then on `Interactive`, `Workloads`, `Data` and `Identity`. The control lands as an ordinary SCP, `Sid`
`CTMULTISERVICEPV1`, read back per OU with `organizations describe-policy` from Identity (verification (vii),
`SUP-024`):

- **86 `NotAction` entries**, all AWS's, and no `ExemptedActions` of ours. Every global prefix this project
  calls is present: `iam`, `organizations`, `sts`, `kms`, `sso`, `config`, `access-analyzer`, `route53`,
  `route53domains` (Stage 13's domain registration, `us-east-1` only), `acm`, `cloudfront`, `shield`,
  `waf`/`wafv2`, the billing family (`billing`, `budgets`, `ce`, `cur`, `pricing`, `tax`), `support`,
  `health`, `account`, `notifications`, the three S3 account-level actions 7.4 depends on
  (`PutAccountPublicAccessBlock`, `GetAccountPublicAccessBlock`, `ListAllMyBuckets`), and `ecr-public:*`.
- **The condition**: `StringNotEquals` on `aws:RequestedRegion` = `us-west-2`, with `ArnNotLike` on
  `aws:PrincipalARN` (AWS's spelling; IAM keys are case-insensitive) exempting `AWSControlTowerExecution`,
  `aws-controltower-ConfigRecorderRole`, `aws-controltower-ForwardSnsNotificationRole` and
  `AWSControlTower_VPCFlowLogsRole`.
- **Not exempt, so denied outside `us-west-2`**: `sagemaker`, `glue`, `datazone`, `lakeformation`, `ecr`,
  `ram`, `guardduty`, `securityhub`, `macie2`, `ssm` (`ssm:GetParameter` included), `cloudshell` and
  `servicequotas`, so a CloudShell in a governed account is opened in `us-west-2`.

The probe is `./aws/probes/scp-battery.py --phase region`: `ec2:CreateKeyPair --dry-run`, which needs no
resource (resolving a public AMI through `ssm:GetParameter` is itself denied in `us-east-1`), must be refused
in `us-east-1` and read `DryRunOperation` in `us-west-2`, with the global floor intact. Before the enablement
the `us-east-1` row read allowed, the baseline that marks the control as not yet on; after it exactly that
row flipped, which separates the control from the loose construction that adds `us-east-1` to the allowed
list.

**`Sandboxes`** (verification (xi), D37): it accepted `enable-control`, proving it a registered target, and
the control was then disabled, which deleted its document. Nothing is attached or enabled on `Sandboxes`
unless its configuration differs from `Interactive`'s; sameness is inherited, never copied. The cost is
Control Tower's reporting: an enablement is per OU and not inherited, only its statements are, so
`Sandboxes` reads as zero controls while its accounts are governed, and the parent is what is read
([`docs/plan/architecture.md`](../architecture.md) carries the rule).

**The root-user controls**, `AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS` and `AWS-GR_RESTRICT_ROOT_USER`,
strongly recommended and off by default. The second denies `*` where `aws:PrincipalArn` matches
`arn:*:iam::*:root`, which in a member account includes the `sts:AssumeRoot` session 1a step 6 recovers
through, so it is enabled with **`ExemptAssumeRoot`** (1a step 6.7), which ANDs
`"Null": {"aws:AssumedRoot": "true"}` into its condition. The parameter exists only on that control, is set
per OU at enable time, so an OU enabled without it loses the recovery path, and takes no `false`: present
means exempt. The access-key control takes no exemption, rightly: a root access key minted inside a
privileged session would be a standing, SCP-immune credential (D16). Management, where the break-glass root
lives, is SCP-exempt either way.

On `Policy Test` the control was first enabled without the parameter and corrected the same day; Control
Tower edited the same document, `p-kve97k0o`, in place (`SUP-022`). The omission was nearly free: 1a step 6.4
measured that no member account holds root credentials, so the unexempted control denied exactly the
`AssumeRoot` path, and only in the canary. No probe sees either state, because no Identity Center role
matches a root ARN: the document read is the instrument (Lesson 22; the runbook's read-instead table;
[`aws/org-policies.py`](../../../aws/org-policies.py)). Enabled with the parameter on `Workloads`, `Data`,
`Interactive` and `Identity` on 2026-08-13 and read back per OU: `aws:AssumedRoot` is present wherever
`GRRESTRICTROOTUSER` is.

Control Tower packs these statements inconsistently, into the original guardrail on `Policy Test`,
`Workloads` and `Interactive` and into the `CT.MULTISERVICE.PV.1` document on `Identity` and `Data`, so a
document's id does not say what it holds: read its `Sid` list (`SUP-021`, Lesson 23).

`Security` was never a 7.7 target, which left `Log Archive` and `Audit` with no Region ceiling; open
question 16 took that to [Stage 1d](stage-01d-org-wide-enablement.md) step 12, which closed it.

#### 7.8 — RCPs, tag policies, declarative policies

Four documents on the root, attached one at a time on 2026-08-14, each measured with the runbook's phase 5
before the next. The battery gained `--phase tags`, `--phase rcp` and `--phase decl`; the tag
policy has no phase, since it refuses nothing.

**`awsds-org-rcp-perimeter`** (RCP), the trusted-identities axis of the data perimeter
([`docs/plan/architecture.md`](../architecture.md)): S3, STS, KMS, SQS, Secrets Manager, DynamoDB and ECR are
denied to principals outside the organization (`aws:PrincipalOrgID`), in four statements so that a future
carve-out reaches only the service that needs it.

- The condition is `StringNotEqualsIfExists` on `aws:PrincipalOrgID` beside `BoolIfExists`
  `aws:PrincipalIsAWSService` `false`. Service-linked roles are exempt from RCPs and service principals are
  not: without the pair, CloudTrail and Config writing into the Log Archive bucket break first, and the
  organization Access Analyzer in Audit (1b step 8.2) reads resource policies under
  `access-analyzer.amazonaws.com` through the same pair (`INV-10` reads it `ACTIVE`).
- ECR is load-bearing: INT-01 and INT-07 cross an account boundary to the Production registry (D14) and
  are admitted by `aws:PrincipalOrgID`, while pull-through cache fetches and replication writes are ECR's own
  and pass the service carve-out. With 7.5's push deny, ECR is covered on both axes. DynamoDB was inert on
  attachment, no table existing (D3 chose S3-native state locking).
- EC2, RDS and EFS are outside RCP reach, which is why the snapshot route is an SCP (7.5). RCPs do not apply
  to Management, so nothing here protects it or can lock it out.
- **The lockout, 2026-08-14.** As first written, `EnforceOrgIdentitiesOnRoleAssumption` also denied
  `sts:AssumeRoleWithSAML`, `AssumeRoleWithWebIdentity`, `SetSourceIdentity` and `TagSession`. An
  `AWSReservedSSO_*` trust policy permits only `AssumeRoleWithSAML` and `TagSession`, and a SAML assertion
  carries no AWS credentials, so `aws:PrincipalOrgID` did not populate, `IfExists` matched, and every SSO
  user lost every member account (*"ForbiddenException ... GetRoleCredentials: No access"*) while the console
  on Management kept working. It was latent: a role credential vended before the attach lives 4 h in the CLI
  cache, so the probes right after it passed. The document was detached from the root, rescoped to
  `sts:AssumeRole` + `sts:SetContext`, the two actions AWS's `CT.STS.PV.1` names, and re-attached under the
  same id (`p-023nwzshh9`), the credential cache cleared before probing. **No `sts:` action is added to this
  document without reading `CT.STS.PV.1`'s exclusion note** (`SUP-012`, `SUP-013`, Lesson 24).
- Its deny half is never probed: an out-of-organization principal is an identity this project cannot
  produce (Lesson 22), so only its floor is measured.

**The tag policy and the tag-forcing SCP.** A tag policy constrains tagging operations and cannot force a
resource to be created with tags, so `awsds-org-tag-policy` fixes the five mandatory keys' capitalisation
and the values of `Environment`, `Project` and `ManagedBy`, without `enforced_for`, refusing nothing; the
forcing function is
`awsds-org-scp-tag-enforcement`, an SCP on `aws:RequestTag` (decision 5). It is the one document in 7.5-7.8
that binds the builder as hard as anyone, and written broadly it breaks a create API that takes no tags (a
deny full stop), resources provisioned by principals this project does not control (D26's blueprints, the
buckets the SMUS UI creates) and the landing zone's own machinery. Its before-reading in `Development`,
2026-08-14: `ec2:RunInstances --dry-run` in four tag forms all read `DryRunOperation`. After the attach the
untagged and single-tag forms are denied and the fully tagged one is not; a run where every form is denied is
the over-broad `Resource` failure (`SUP-002`). The `Environment` value is a decision of its own, below.

**`awsds-org-declarative-ec2`** (EC2 declarative policy): snapshot block public access `block_all_sharing`,
image block public access `block_new_sharing`, IMDSv2 as the account default (`http_tokens: required`), and
the serial console off, beyond the plan's list because it reaches an instance through no network. A
declarative policy is the only way to set these account-level, Regional attributes in every account and
Region at once, and inside an account they can no longer be changed. **Snapshot block public access does not
prevent private sharing**, as AWS states: it stops the public snapshot, and sharing with a named outside
account is closed by 7.5's SCP; the two are not substitutes (Lesson 5). `http_tokens_enforced` is unset, so
IMDSv2 is a default a launch may override, not yet a ceiling; the revision trigger is `POLICIES.md`'s.
Before-reading, 2026-08-14 with `./aws/declarative-ec2.py`: image block public access already read
`block-new-sharing` and the serial console was already off in each account read (the canary's token had
expired), so only the snapshot setting and `http_tokens` moved state. The policy is measured by reading,
because the battery shows only that a change is refused, never what the setting is (`SUP-025`);
`describe-effective-policy` answers `{}` with the type enabled and nothing attached (`SUP-019`).

The full battery on 2026-08-14 read 93 as expected, 0 unexpected, 0 not measured, with the read-back clean on
all ten documents.

---

## Decisions

The numbering is the landing zone's: decision 2 belongs to [Stage 1b](stage-01b-identity-and-controls.md),
3, 4 and 8 to [Stage 1d](stage-01d-org-wide-enablement.md). Each was written into the log as it was
applied.

| # | Decision | Settled as | Step |
|---|---|---|---|
| **1** | Whether the `Interactive` OU gets a policy set of its own | **Yes, one statement** (2026-08-13): deny `sagemaker:CreateNotebookInstance` and `CreatePresignedNotebookInstanceUrl`. An SMUS notebook is a space plus an app, so the classic notebook instance is a product this design uses nowhere; denying it removes an interactive surface that bypasses the domain, the VPC-only app configuration and the `dev-env` image gate, costs no feature `CLAUDE.md` names and needs no carve-out, binding `InfrastructureAccess` as hard as anyone. Any broader deny there would have to exempt the builder, D30's reverted shape. Measured costless in 7.6. Revision trigger: an SMUS surface that provisions a classic notebook instance on the user's behalf | 7.6 |
| **5** | Whether the tag-forcing SCP is adopted, and over which create actions | **Yes, on `ec2:RunInstances` alone** (2026-08-13, by measurement): one `Null` statement each on `aws:RequestTag/Environment` and `aws:RequestTag/Project`, `Resource` `instance/*`, and nothing else. The scope is the create actions whose API carries tags and whose cost is attributed: `rds:CreateDBInstance` maps the key and is inert (no RDS); `s3:CreateBucket` maps it too and stays out until Terraform's provider is shown to send the tags on the create call rather than through `PutBucketTagging` afterwards, or the first thing denied is Stage 2's own state bucket. The service reference maps `aws:RequestTag` to none of EC2's actions, a gap in the instrument, so `RunInstances` was settled by probe (`SUP-002`) | 7.8 |
| **6** | Which Region deny control is used | **`CT.MULTISERVICE.PV.1`, per OU** (user, 2026-08-13): the only one of the two that can be exercised on `Policy Test` before it reaches anything real (D29), parameterized (`AllowedRegions`, `ExemptedActions`, `ExemptedPrincipalARNs`), and no landing-zone update. `GRREGIONDENY` applies to every registered OU at once through *Landing zone settings → Modify settings*, takes a Region list only, and is not enabled; enabling both is what would be hard to undo, AWS calling their interaction unpredictable | 7.7 |
| **7** | Whether the `s3:PutAccountPublicAccessBlock` deny carries a carve-out | **Yes** (user, 2026-08-13), on the `InfrastructureAccess` Identity Center role, by `ArnNotLike` on `aws:PrincipalArn` (7.5), and it was **the design's first wildcard-account ARN** (three more followed: Stage 5b decision 3, Stage 8 decision 29, Stage 19 decision 13 (b)). The role's ARN carries a suffix minted per account (the five measured at 1b step 5 all differ), so the accounts that matter most, those not yet vended, cannot be enumerated. Without it an account vended after the root deny could never set account-level BPA, since no principal inside it could call the action and no cross-account API exists. The residual: a principal able to create an IAM role in a governed account could mint a matching one, and that principal is already the account's administrator, which is `InfrastructureAccess`. Stage 2 step 9.2's wildcard check whitelists this `Sid` by name; an account vended later sets BPA from its own `InfrastructureAccess` profile (D34 item 3) | 7.4, 7.5 |
| — | The `Environment` tag value for Sandbox units | **`sandbox`, one value for every business unit** (user, 2026-08-13): `sandbox-<n>` would split cost reports by unit but need an organization-policy edit at every vend, and forgetting it is an `AccessDenied` on the new account's first apply; per-unit cost is read by account. The enumeration is `sandbox`, `development`, `data`, `staging`, `production`, `org`, as `docs/plan/conventions.md` writes it. Closes the `Environment` half of open question 10 | 7.8 |
| — | The perimeter RCP's service scope | **Seven, not five**: S3, STS, KMS, SQS and Secrets Manager, the set RCPs launched with, plus **DynamoDB and ECR** (user, 2026-08-12). ECR is load-bearing and its service carve-out is exercised in normal operation; DynamoDB is inert on attachment | 7.8 |
| — | The perimeter SCP's service scope | **S3 and ECR** (user, 2026-08-12): ECR's four push actions, not `PutImage` alone, because the layers are the data. No carve-out: a pull-through cache writes into the organization's own registry | 7.5 |
| — | Publication to ECR Public | **Denied outright**, `ecr-public:*` in the baseline (user, 2026-08-12). Anonymous gallery pulls involve no IAM action and are unaffected; an authenticated pull for the higher rate limit would be the amendment | 7.5 |
| — | Whether the baseline denies CloudTrail tampering | **No** (user, 2026-08-13, on 7.0's finding that Control Tower denies nothing there): the trail is organization-level and lives in Management, which is SCP-exempt, so a member-account deny binds nothing reachable; Control Tower protects the destination, the `*aws-controltower*` log groups and the log-archive buckets. Revision trigger: a member-account trail, tracked in `POLICIES.md` | 7.5 |

## Verifications

The numerals are the landing zone's, so they are not contiguous here.

| # | Question | Step | Answer |
|---|---|---|---|
| iii | Do the hand-written SCPs and RCPs conflict with, or duplicate, the SCPs Control Tower manages? | 7.0 step 2 | **Duplicate on Config, nothing on CloudTrail or GuardDuty**, no conflict (2026-08-13), so 7.5 wrote no Config deny. A candidate composing badly with a guardrail shows as a *must still succeed* failure in the battery |
| vii | What does the Region control's exemption list hold? | 7.7 | Read 2026-08-13 from the attached document (`aws-guardrails-njKkvb`, `p-q3y11w1n`) with `describe-policy`, not from the console's `Artifacts` tab: **86 `NotAction` entries, no `ExemptedActions` of ours, every global prefix this project calls present**, and `ecr-public:*` exempt, which falsified the prediction that the Region control already denied it (`SUP-024`). Its earlier form, whether the Region deny is landing-zone-wide and so untestable on `Policy Test`, is decision 6's: `GRREGIONDENY` is, `CT.MULTISERVICE.PV.1` is not |
| viii | Which namespace does each Unified Studio action evaluate under, asked of `Data` as well as `Workloads`? | 7.6 | **The domain is `datazone:*`** (2026-08-13, read off AWS's machine-readable action list, `https://servicereference.us-east-1.amazonaws.com/v1/<service>/<service>.json`): `datazone:CreateDomain` with two roles the administrator supplies, `AmazonSageMakerDomainExecution` and `AmazonSageMakerDomainService`, and no `sagemaker:Create*` in the path, so the `Data` wildcard stands and no carve-out is widened. `sagemaker:*` appears in the account a project profile targets, which D26 keeps out of Data Governance; a project provisioned there would meet the `Data` deny. `CreateSpace`, `CreateApp` and `StartSession` are real names; the API describes `StartSession` as initiating a remote connection between a local IDE and a SageMaker space |
| x | Does the Organizations policy read surface answer from the Identity account? | 7.0 step 2 | **Yes**, all of it (2026-08-13): `ListPoliciesForTarget`, `DescribePolicy`, `DescribeOrganization`, `ListRoots` and `ListOrganizationalUnitsForParent`, so 7.0 is a script except its `controltower` section (`SUP-018`, `SUP-023`) |
| xi | Is a control enabled on `Interactive` inherited by the nested `Sandboxes` OU? | 7.6, 7.7 | **Both halves, 2026-08-13.** SCP half (7.6): `Interactive`'s document denies `sagemaker:CreateNotebookInstance` in `awsds-infra-sandbox-1` with nothing on `Sandboxes`. Registered-target half (7.7): `Sandboxes` accepted `enable-control` and carried `aws-guardrails-yvYgxw` (`p-h7lc62d0`), its first policy, while the `us-east-1` deny in Sandbox Account 1 still named `Interactive`'s `p-umksvu5a`: attribution answered coverage, not registration (`SUP-020`, Lesson 20). D37 then removed the enablement: a nested OU can carry its own controls and does not need to in order to be governed |
| xii | Does `ec2:modify-snapshot-attribute --dry-run` evaluate permissions before validating the snapshot id? | 7.3, 7.5 | **No**: an invented id is rejected as `InvalidSnapshotID.Malformed` before authorization, `--dry-run` included (`SUP-001`). The statement is exercised through its AMI sibling `ec2:ModifyImageAttribute`, the same unconditioned `Sid`; [`docs/plan/runbooks/scp-battery.md`](../runbooks/scp-battery.md) records why that was accepted |

---

*Stage index: [docs/plan/stages/INDEX.md](INDEX.md) · Previous: [Stage 1b](stage-01b-identity-and-controls.md) · Next: [Stage 1d](stage-01d-org-wide-enablement.md)*
