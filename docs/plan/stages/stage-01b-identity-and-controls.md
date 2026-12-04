# Stage 1b — Identity Center, permission sets, and the alarm above them

| | |
|---|---|
| **Status** | **Done 2026-08-12** ([log](../../log/log-stage-01b-identity-and-controls.md)). It left the Identity account as the Identity Center delegated administrator (step 1); this project's users and groups beside Control Tower's (step 2); `InfrastructureAccess`, created by hand, and the design of record for the six persona sets Stage 2 step 5 writes (step 3); no persona assignment on Management (step 4); the `awsds-infra-*` and `awsds-policy-canary` profiles (step 5); the organization external-access analyzer in Audit (8.2); and the unfiltered alarm on Identity Center membership and assignment changes (8.3). Verifications (i), (ii), (a) and (ix) were answered in the stage. (vi) closed 2026-09-06 at [Stage 6b](stage-06b-development-becomes-staging.md) step 3.5: a Control Tower *Update account* re-creates the direct `AWSAdministratorAccess` assignment 5.1 removed, so it is recorded as a permanent property of a vended account and not deleted again (`SUP-032`) |
| **Prerequisites** | [Stage 1a](stage-01a-landing-zone.md). `Staging` was unvended, so steps 3, 5 and 6 skipped it; the account arrived by Stage 6b's rename of `Development`, and `terraform-live/identity/sso/locals.tf` fills 3.1's `Staging` cells |
| **Consumes** | [D10](../decisions/D10-identity-center-delegation.md), [D11](../decisions/D11-lab-lifecycle.md), [D14](../decisions/D14-supply-chain-account.md), [D16](../decisions/D16-break-glass.md), [D18](../decisions/D18-data-scientist-access.md), [D19](../decisions/D19-derived-zone.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D22](../decisions/D22-data-governance-account.md), [D29](../decisions/D29-policy-canary.md), [D30](../decisions/D30-scp-recovery.md), [D31](../decisions/D31-approver-read.md), [D32](../decisions/D32-account-factory-sso-user.md), [D33](../decisions/D33-control-tower-admin-user.md), [D34](../decisions/D34-account-vending.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | Nothing cross-account; this stage is what makes every later stage reachable. Step 5's profiles are the precondition for Stage 1c, Stage 1d and everything from Stage 2 onwards |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

---

The step numbers are the landing zone's: step 7 is [Stage 1c](stage-01c-preventive-policies.md)'s and
steps 9 to 11 are [Stage 1d](stage-01d-org-wide-enablement.md)'s. 5.1 is the one number added here, the act
3.8 describes. 8.3 ran first, before step 1 (8.3 says why).

## Steps

### Step 1 — Register the Identity account as delegated administrator of IAM Identity Center (D10)

- The registration ran from Management once 8.3's alarm existed:
  `aws organizations register-delegated-administrator --account-id <Identity> --service-principal sso.amazonaws.com`.
  `aws sso-admin list-instances --profile awsds-infra-identity` returning the instance from Identity is
  what proves the delegation took effect rather than merely being recorded. It is reversible with
  `deregister-delegated-administrator`. Steps 2 to 4 ran from the Identity account.
- **The blast radius.** An Identity Center delegated administrator can manage groups assigned to the
  Management account, `AWSControlTowerAdmins` included, so whoever administers the Identity account can
  make themselves Management administrator by editing a group membership. 8.3's alarm is the only control
  over that path. Stage 2 step 5.1 (INT-20) widened the account a second time with a resource-based
  delegation policy on the organization, which reaches organization policy, Control Tower's guardrails
  included; the alarm does not see that path, whose control is the CloudTrail record alone
  ([`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md), measured 2026-08-15).
- Verification (i): the delegation raises no Control Tower drift (landing zone 4.0, `IN_SYNC`).

### Step 2 — Create this project's users and groups in IAM Identity Center, beside Control Tower's

- The directory was not empty: enabling Control Tower (1a step 3) created it and populated it with
  Control Tower's groups (`AWSAccountFactory`, `AWSControlTowerAdmins`, the auditor and per-account
  administrator groups), its permission sets and a first administrator. Control Tower owns those objects
  and may re-create them; this stage owns its five groups.
- Four users were created, not five (D32). The infrastructure user already existed: Account Factory
  created it in 1a step 4 from the `SSOUserEmail` field, with a direct administrator assignment on every
  vended account, and here it only joined `sso-group-infrastructure`. A second address for the same human
  would give one person two administrators, one of them unwatched. An Identity Center user cannot be
  created without an e-mail address; the addresses stay in `secrets/`.
- The groups: `sso-group-infrastructure`, `sso-group-data-scientists`, `sso-group-deployment-managers`,
  `sso-group-governance-managers`, `sso-group-dev-env-stewards`. The per-business-unit group is deferred
  (D35): at N = 1 only `sso-group-data-scientists` exists, a second unit adds
  `sso-group-data-scientists-<bu>` covering that unit's Sandbox alone, and
  [Stage 14](stage-14-sandbox-vending.md) owns the naming.
- MFA is required at every sign-in and at registration, `AWS Control Tower Admin` included, whose MFA
  (1a step 3) is a standing control.
- No project persona joins or repurposes a Control Tower group. Those groups arrive with their assignments
  made, so a membership edit is an organization-wide grant: `AWSControlTowerAdmins` is administrator on
  Management, Log Archive and Audit, and `AWSSecurityAuditPowerUsers` is `AWSPowerUserAccess` on every
  account. Empty is not the same as harmless.
- `AWS Control Tower Admin` (D33) is the sixth identity and stays (D34). It owns Control Tower
  administration, creating OUs and vending accounts, joins no project group and holds no project set; its
  footprint is the two Control Tower groups it arrived with. The narrow alternative is documented and
  unused: `AWSAccountFactory` alone reaches the Account Factory product through the Service Catalog
  console, enough to vend into an existing OU, but not the Control Tower console, where OUs are created,
  which AWS documents as reachable only by `AWSControlTowerAdmins` members.
- Nobody sits in more than one approver group, or in one of them plus `sso-group-data-scientists` or
  `sso-group-infrastructure`. The approver groups split along release (lifecycle), data access (ownership)
  and runtime image (supply chain); one person in all of them could write a job that reads restricted data
  and approve its release, its data access and its runtime image alone, and nothing in AWS warns.
- The four persona users joining their groups on 2026-08-10 were the first membership edits and fired
  8.3's alarm; the infrastructure user joining `sso-group-infrastructure` fired it again.

### Step 3 — Create the administrator permission set, and specify the persona sets

The step created one permission set and specifies seven. 3.1 to 3.7 are the design of record for all
seven, which Stage 2 step 5.2 and `terraform-live/identity/sso/` point back at; the six persona sets are
written in code there and were never typed into a console (3.9).

#### 3.1 — The sets, their groups and the accounts they are assigned on

| Permission set | Group | Assigned on | Created | Shape |
|---|---|---|---|---|
| `InfrastructureAccess` | `sso-group-infrastructure` | Sandbox, Development, Data Governance, Staging*, Production, Identity | Here, by hand | The builder. The one named exception to "nothing gets `AdministratorAccess`" (`docs/plan/conventions.md`), the one set that attaches it |
| `DataScientistAccess` | `sso-group-data-scientists` | Sandbox and Development (D21) | Stage 2 step 5 | Studio use, scratch/derived read-write, Athena, ECR pull. Not `PowerUserAccess`, not `AmazonSageMakerFullAccess` |
| `DataScientistStagingAccess` | `sso-group-data-scientists` | Staging* (D20) | Stage 2 step 5 | Read-only, no write of any kind, not even a drop-box |
| `DataScientistProdAccess` | `sso-group-data-scientists` | Production (D18) | Stage 2 step 5 | Data plane read, no compute, no control plane |
| `DeploymentManagerAccess` | `sso-group-deployment-managers` | Sandbox, Development, Staging*, Production (D31) | Stage 2 step 5 | Diagnosis, not reading. Nothing on Data Governance |
| `GovernanceManagerAccess` | `sso-group-governance-managers` | Data Governance only | Stage 2 step 5 | The catalog, never the rows |
| `DevEnvStewardAccess` | `sso-group-dev-env-stewards` | Production, plus read-only on Sandbox and Development | Stage 2 step 5 | The artifact, never the data |

\* `Staging` cells waited for the account. Since Stage 6b the assignments as built are
`terraform-live/identity/sso/locals.tf`'s: `Development` became `Staging`, `DataScientistAccess` is on
Sandbox alone and `DevEnvStewardAccess` on Production and Sandbox. The sets' grants as built are the
`policies-*.tf` files beside it.

The groups were created by hand in step 2 because that is the seam. A group and a membership are
person-shaped: in a real environment they arrive from the corporate IdP over SCIM and grow with headcount.
A permission set and its assignment are entitlement-shaped, fixed by the design. The directory objects
stay outside Terraform and the entitlements go into it, the assignment resolving its group by display
name rather than by GUID (`docs/plan/conventions.md`, "The identity seam"), so nothing here changes if
the directory is replaced.

`Policy Canary` (D29) is reached with no group behind it. Vending it with the infrastructure user's
`SSOUserEmail` (1a step 4) left a direct assignment of Control Tower's `AWSAdministratorAccess` there, so
this step confirmed it (`aws sso-admin list-account-assignments`) rather than creating anything. A direct
assignment is the right shape: the account is outside the Terraform-managed set, has no `awsds-infra-*`
profile and is reached only through `awsds-policy-canary`. It must be an administrator or Stage 1c
measures the wrong thing: an SCP is a ceiling, and a deny a restricted principal could not have exercised
anyway proves nothing about it.

#### 3.2 — The name collision with Control Tower's `AWSAdministratorAccess`

The name is `InfrastructureAccess`, decided 2026-08-10 before execution (decision 2, Lesson 16). Control
Tower already owns a set called `AWSAdministratorAccess`, and this one was to be `AdministratorAccess`:
two administrator sets four characters apart, where an assignment made against the wrong one still works
and nothing reports it. Three reasons decided the rename:

- Step 5's evidence and 5.1's precondition are both "read the ARN and tell which set it is".
  `AWSReservedSSO_InfrastructureAccess_*` next to `AWSReservedSSO_AWSAdministratorAccess_*` cannot be
  missed; `AWSReservedSSO_AdministratorAccess_*` is a prefix nobody reads carefully at the moment they
  remove the assignment known to work (Lesson 13).
- It restores the `<Persona>Access` shape the other six follow, so the administrator set is not the one
  named after a permission level, which would invite a wide reading of `conventions.md`'s one-group
  exception.
- The collision had already produced drift in prose before the object existed: `docs/ORGANIZATION.md` and
  D29 named this project's set as the one on `Policy Canary`, where it is Control Tower's.

Two rules survive the rename. Control Tower's set is never edited or reused: it is theirs, and a
landing-zone update may reset it. `AWSAdministratorAccess` is still what every Account Factory direct
assignment points at (D32) and what `awsds-policy-canary` is bound to permanently (3.1).

#### 3.3 — One permission set object is one policy, however many accounts it is assigned to

`DataScientistAccess` was one set on Sandbox and Development, and `DevEnvStewardAccess` one set on
Production, Sandbox and Development. So a grant is scoped by resource ARN and by condition, never by "this
account will not have that resource": a grant harmless in one account because nothing matches it appears
the day something does.

#### 3.4 — `DataScientistAccess` does not start as `PowerUserAccess`

`PowerUserAccess` contradicts `docs/ORGANIZATION.md` ("no permissions to perform infrastructure changes,
except for artifacts managed by AWS SageMaker") and would let the data scientist create a public S3 bucket
or an internet-facing EC2 instance. `AmazonSageMakerFullAccess` grants `s3:*` on any bucket with
"sagemaker" in the name plus a broad `iam:PassRole`. The set started as SageMaker Studio use, read-write on
the account's scratch and derived prefixes, Athena, ECR pull and nothing else, with a **permissions
boundary** and `PassRole` scoped per `docs/plan/conventions.md` §6.

The boundary's mechanics decide where it is declared. A boundary on a permission set
(`aws_ssoadmin_permissions_boundary_attachment`) is an AWS-managed policy or a customer-managed one
referenced by name, and a customer-managed reference needs an IAM policy of that name and path in every
account the set is provisioned into; miss one and provisioning fails there, in an account nobody is
looking at. Those `aws_iam_policy` objects belong to each account's `foundation/` slice, one more copy per
business unit (D35): a cross-slice ordering dependency, which Stage 2 step 5 carries as a decision row.

#### 3.5 — The approver sets and what they deny

An approver who can already read everything is not exercising a control when they approve.

- **`DeploymentManagerAccess` (D31)** replaces the AWS-managed `ReadOnlyAccess`, which reaches the D19
  derived zones (where the output of a query over `restricted` data lives, and is `restricted`) and
  `athena:GetQueryResults`, other people's query output. `ReadOnlyAccess` grants no
  `athena:StartQueryExecution` and no `kms:Decrypt`, so the exposure was prevented by encryption rather
  than by design, until the first bucket created without a CMK. The replacement has
  `DataScientistProdAccess`'s shape: CloudWatch Logs read including Logs Insights, SageMaker
  job/pipeline/Model Registry status, Glue catalog metadata, ECR image metadata and scan findings, Step
  Functions and EventBridge Scheduler execution status, and `s3:GetObject` on enumerated prefixes only
  (build artifacts and test reports, never a bucket wildcard). Denied explicitly rather than by omission:
  `athena:*`, `kms:Decrypt`, `secretsmanager:GetSecretValue`, `ssm:GetParameter*`, the Terraform state
  buckets and the control plane in full. There is no `DeployApprover` set: the deploy approval gate lives
  in GitLab (Stage 8), driven by GitLab group membership, and consumes no AWS permission; this set is for
  diagnosis, reading why a promotion failed before deciding whether to release it.
- **`GovernanceManagerAccess`.** The governance manager approves who may read data, so their reach stops at
  the catalog: Glue catalog metadata read, Lake Formation LF-Tag and permission administration, DataZone
  domain ownership, Macie findings read, and no `s3:GetObject` on lake prefixes and no Athena workgroup.
- **`DevEnvStewardAccess`.** The steward approves the `dev-env` image, in GitLab, and the set exists to
  judge the artifact: ECR image metadata and enhanced-scanning findings, the build pipeline's CloudWatch
  Logs, and read access to the `aws_sagemaker_image` / `app_image_config` resources to confirm what is
  registered. Denied explicitly, because they would turn the gate into theatre: `ecr:PutImage`,
  `ecr:BatchDeleteImage`, `sagemaker:CreateImage`, `sagemaker:CreateImageVersion` and
  `sagemaker:UpdateAppImageConfig`. The pipeline holds those and runs only after the approval, so a steward
  holding them could ship an image nobody reviewed, their own included. Also denied: `athena:*`,
  `kms:Decrypt`, and `s3:GetObject` on lake or derived prefixes; approving a runtime never requires reading
  data.

#### 3.6 — The remaining data scientist sets (D18, D20)

- **`DataScientistProdAccess`** is a different shape, not a weaker copy: data plane read, no compute, no
  control plane. CloudWatch Logs read, Glue catalog metadata read, SageMaker job/pipeline/Model Registry
  status read, `s3:GetObject` on named application-output prefixes, and Athena on the dedicated workgroup
  from Stage 9. It denies explicitly the control plane, `sagemaker:Create*Job`,
  `sagemaker:CreatePresignedDomainUrl`, `glue:StartJobRun` and `lakeformation:GrantPermissions`. GitLab and
  ECR access (D14) fold into this set. The ingestion drop-box moved with the lake to Data Governance (D22)
  and is granted by bucket policy, not by this set.
- **`DataScientistStagingAccess`** is read-only, with no write of any kind, not even a drop-box: Staging is
  written by the pipeline and read by a human working out why it failed, and a staging environment a person
  can write to stops being evidence of what the pipeline does. Same denies as the Production set, minus
  every write grant.

#### 3.7 — What nobody gets

- `sso-group-data-scientists` has no assignment on Data Governance (D18, D22); the lake is read through the
  Lake Formation share.
- `sso-group-deployment-managers` has nothing on Data Governance: a release approver has no business in the
  account that grants data access. `sso-group-governance-managers` is the mirror image: the one account the
  deployment manager cannot enter is the only one they can.
- `sso-group-dev-env-stewards` has nothing on Staging, Data Governance, Identity, Audit, Log Archive or
  Policy Canary: the artifact it judges is a container image, not an environment.
- No project persona has anything on Identity, Audit, Log Archive or Policy Canary except the
  infrastructure user on Identity. An account whose purpose is to have broken permissions is not somewhere
  a second persona should sign in and draw conclusions.
- Control Tower's own permission sets stay untouched: editing them causes landing-zone drift.

#### 3.8 — The direct assignments Account Factory left behind (D32)

Every vended account carried a direct assignment of Control Tower's administrator set to the
infrastructure user, created in 1a step 4, outside the group model.

- None was removed until the group path was proven end to end: `sso-group-infrastructure` →
  `InfrastructureAccess` → `aws sts get-caller-identity` under each step 5 profile. Removing them first was
  the cheapest way to lock the only administrator out of an account whose remaining recovery path is the
  Management root (D16; D30 reverted). The removal is [step 5.1](#step-51--retire-the-account-factory-direct-assignments-or-record-that-they-cannot-be).
- `Policy Canary`'s is permanent: there is no group and no `awsds-infra-*` profile behind it (3.1), so
  removing it removes the only way in, and D29's battery with it.
- The Identity account's direct assignment bootstrapped this stage, letting steps 2 to 4 happen at all.
- Verification (vi), whether a removal sticks: **it does not.** On 2026-09-06 a Control Tower *Update
  account* on the renamed `Staging Account` ([Stage 6b](stage-06b-development-becomes-staging.md) step
  3.5) re-created `AWSAdministratorAccess` → the infrastructure user, `(USER)`, 25 days after 5.1 removed
  it (`./aws/list-identities.py`). An Account Factory account's direct admin assignment is re-asserted by
  any account update, so its absence survives only until the next one and no gate may assume otherwise
  (`SUP-032`). It is recorded as permanent and not deleted again. It is the infrastructure user's, not a
  persona's, and D32's argument stands (one administrator, one MFA device, one credential): no `awsds-*`
  profile is ever pointed at it, every profile reaching its account through `InfrastructureAccess`.

#### 3.9 — Why the administrator set is by hand and the persona sets are code

Terraform cannot run before an administrator can sign in, which justifies one group and one permission set
by hand, not seven. Typing the other six into a console and re-expressing them in code, with Stage 2 step
5.5 demanding a byte-for-byte match, would be the same work twice with a gate designed to fail on JSON
whitespace.

- Nothing before Stage 5a needed the other six: until then only `AWS Control Tower Admin` and the
  infrastructure user execute anything. The data scientist and the governance manager first sign in at
  Stage 6, and the GitLab approvers consume no AWS permission until they diagnose something (Stage 8).
- So the six are authored in `terraform-live/identity/sso/` at Stage 2 step 5, created rather than
  imported, against 3.1 to 3.7.
- What is imported is `InfrastructureAccess` and its assignments, which keeps the whole entitlement plane in
  code (Lesson 5) and exercises the import on objects whose worst failure is that a person cannot sign in.
- The administrator set is not authored in code because it is the credential the code applies as: a set
  whose only source is the state file that needs it to be applied is a cycle.

### Step 4 — No project persona holds an assignment on the Management account — the infrastructure user included

- No assignment was created. Management work belongs to `AWS Control Tower Admin`, and what D34 buys is that
  the infrastructure user gains no standing reach there; Management is bootstrap-only and console-only
  (principle 1), so an `awsds-infra-*` profile has nothing to do in it.
- The delegated administrator cannot manage assignments targeting the Management account. A probe deleting
  a nonexistent Management assignment from Identity was refused with an explicit deny in a resource-based
  policy, scoped by target account (`arn:aws:sso:::account/<Management>`), to a principal holding
  `AdministratorAccess` in Identity: the restriction cannot be lifted from inside Identity. It constrains
  creating an assignment, not group membership: `AWSControlTowerAdmins` already carries
  `AWSAdministratorAccess` on Management, and step 1 records that the delegated administrator can edit who
  is in it. The preventive path into Management is closed and the membership path is not, which is why
  8.3's alarm is the control over it.
- Reads are not restricted. From the delegated administrator the Organizations, `sso-admin` and
  `identitystore` reads all answered, the assignments targeting Management included: the boundary is
  manage-vs-read (`SUP-018` for the Organizations read surface).
- Verification (a): five permission sets are provisioned to Management, behind five Control Tower groups,
  with no `sso-group-*` and no `USER` principal. The only human reaching Management is
  `AWS Control Tower Admin`, through `AWSControlTowerAdmins` and `AWSAccountFactory`;
  `AWSSecurityAuditPowerUsers` and `AWSSecurityAuditors` are empty. Empty groups are state, not a control;
  8.3's alarm observes them.

### Step 5 — Configure the local SSO profiles

- The profiles: `awsds-infra-sandbox-1`, `awsds-infra-dev` (`awsds-infra-staging` since Stage 6b step 5.0),
  `awsds-infra-prod`, `awsds-infra-data` and `awsds-infra-identity`, on the `awsds` `sso-session`, plus
  `awsds-policy-canary` (D29). The sandbox profile alone carries an ordinal (`docs/plan/conventions.md`,
  settled 2026-08-11): `Sandbox` is the account that multiplies (D35), `-1` names the account AWS calls
  `Sandbox Account 1`, and the second unit gets `awsds-infra-sandbox-2`.
- `aws configure sso` stores an `sso_role_name`, so a profile is bound to one named set. Every
  `awsds-infra-*` profile is bound to `InfrastructureAccess`, reached through `sso-group-infrastructure`,
  which is what made 5.1 a cleanup rather than a lockout. `awsds-policy-canary` has only the direct
  assignment (3.1) and is bound to `AWSAdministratorAccess` permanently. It is not an `awsds-infra-*`
  because `Policy Canary` is not Terraform-managed and nothing is applied into it; the profile runs Stage
  1c's battery, and the name keeps that visible in shell history.
- The evidence is the assumed-role ARN, not the account id (Lesson 13): `AWSReservedSSO_AWSAdministratorAccess_*`
  and `AWSReservedSSO_InfrastructureAccess_*` both work, and only the second means the group path resolved.
  `aws sts get-caller-identity --profile <each>` returned `AWSReservedSSO_InfrastructureAccess_*` for the
  five `awsds-infra-*` profiles and `AWSReservedSSO_AWSAdministratorAccess_*` for `awsds-policy-canary`.

### Step 5.1 — Retire the Account Factory direct assignments, or record that they cannot be

- The removals run as `AWS Control Tower Admin` on Management, not from Identity (measured 2026-08-12):
  the delegated administrator cannot alter a permission set provisioned into the management account (IAM
  Identity Center User Guide, "Delegated administration"), and Control Tower's `AWSAdministratorAccess` is
  provisioned there for `AWSControlTowerAdmins`. The protection is anchored on the permission set ARN, not
  on the target account, so it reaches that set's assignments in every account. Both principals available in
  Identity were denied, so it is not a property of the caller. The error tells this boundary from step 4's:
  this one names `arn:aws:sso:::permissionSet/<...>` with no explicit-deny clause, an implicit deny scoped by
  permission set. `InfrastructureAccess` is not provisioned into Management, so the delegated administrator
  keeps full control of the set Stage 2 step 5 imports and manages from `awsds-infra-identity`.
- Done 2026-08-12, once every step 5 profile had returned an ARN naming `InfrastructureAccess` (a profile
  still bound to `AWSAdministratorAccess` leaves the group path untested in its account): the direct
  `AWSAdministratorAccess` user assignment removed from Sandbox, Development, Production, Data Governance
  and Identity, never from `Policy Canary` (3.8). The re-check from a cleared cache returned the same ARNs
  as step 5, so the group path carries every account with no direct assignment behind it, and the set was
  deprovisioned cleanly in each account, with no orphaned role.
- If the assignments come back, the step's instruction is to stop removing them and record the direct
  assignment as a permanent property of an Account Factory-vended account, in the log and in D32. They came
  back on 2026-09-06 (3.8, verification vi).

### Step 6 — Check the AZ name-to-ID mapping

- AWS maps AZ names to physical datacenters independently per account, so a position in
  `data.aws_availability_zones` can name different datacenters in two accounts, and a peering bills
  USD 0.01/GB each way across AZs.
- Read 2026-08-12 in every profiled account (`Sandbox Account 1`, `Development`, `Production`,
  `Data Governance`, `Identity`, `Policy Canary`): the same mapping everywhere, `us-west-2a` → `usw2-az2`,
  `b` → `usw2-az1`, `c` → `usw2-az3`, `d` → `usw2-az4`. [`./aws/AZs.py`](../../../aws/INDEX.md) runs
  `aws ec2 describe-availability-zones` under every `awsds-*` profile and compares them, so each vend is a
  re-run.
- Stage 3 anchors subnets on `zone_id` anyway (its step 1.5): the measurement speaks only for the accounts
  that exist, every vended account gets its own mapping, and the failure is silent, cross-AZ transfer with
  no error (Lesson 5). `docs/plan/architecture.md` §4.1 carries the reasoning; open question 3 is closed on
  it.

### Step 8 — Security delegation, IAM Access Analyzer, and the alarm on Identity Center changes

Principle 9, as amended 2026-08-08: prevention has precedence, and only the free detective half is enabled
here. Between this stage and Stage 5a there was no governed data, only empty accounts, VPCs and state
buckets, while Stages 2-3 were the heaviest `terraform apply` period of the project.

#### 8.1 — Delegation is not free of consequence

Delegating a security service to the Audit account can enable it. Read against the documentation, one of
them is a free organization-level act:

| Service | Does delegation enable it? | Where the delegation happens |
|---|---|---|
| IAM Access Analyzer | No: registering the delegated administrator creates no analyzer | Here, 8.2 |
| GuardDuty | Yes: "GuardDuty gets enabled automatically … in the current AWS Region" for the administrator account | [Stage 15](stage-15-guardduty.md), with the enablement |
| Security Hub | Yes: designating the administrator "enables Security Hub CSPM in the current AWS Region for the delegated administrator account" | Stage 5a step 13, with the enablement |
| Macie | Expected the same; to verify at Stage 11, since nothing here touches Macie | Stage 11, with the enablement |

Each later stage needs one visit to the Management console for it. Delegating GuardDuty here would have
started its meter and its 30-day free trial over empty accounts, the one window in which its real cost for
this environment could be measured (Lesson 7).

#### 8.2 — IAM Access Analyzer, external-access findings, org-wide from the Audit account

- `access-analyzer.amazonaws.com` is registered with the Audit account as delegated administrator, and the
  organization-level external-access analyzer `awsds-org-external-access` was created in Audit, in
  `us-west-2`, on 2026-08-12, by `AWS Control Tower Admin` through `AWSAdministratorAccess` on Audit; the
  infrastructure user has no assignment there.
- The external-access findings are free, so they follow the preventive rule rather than the detective one,
  and they catch the class of mistake Stages 2 and 3 create: a bucket or trust policy granting to a
  principal outside the organization. AWS names them as the thing to read before attaching RCPs.
- Unused-access findings are the paid half and stay in Stage 12.

#### 8.3 — The alarm on Identity Center membership and assignment changes (D33, D34)

It was built first, before step 1, because it depends on nothing in the stage (the groups it watches are
Control Tower's, since 1a, and the log group is the one 1a step 5 used), and building it first closed the
unobserved window by construction (Lesson 5). Step 2's first membership edit was then its test, instead of
a deliberate edit to `AWSControlTowerAdmins`, the most dangerous group in the organization.

- **Why it exists.** Control Tower's groups are pre-wired: one membership edit puts a person into
  `AWSAdministratorAccess` on Management, Log Archive and Audit, or `AWSPowerUserAccess` on every account,
  with nothing to review. `AWSControlTowerAdmins` permanently holds the vending owner, so the alarm is what
  tells the expected member from a second one somebody added.
- **No preventive control is above it.** After step 1 the delegated administrator in Identity can place
  themselves in `AWSControlTowerAdmins`; step 4 closes the assignment path into Management and leaves the
  membership path open. The control is detective, and it is one of the things `docs/ORGANIZATION.md` names
  as containing the infrastructure user itself (Lesson 18).
- **A metric filter on the organization trail's log group, not a local EventBridge rule.** After the
  delegation the membership calls are made from the Identity account, so an EventBridge rule in Management
  would report nothing while looking healthy (Lesson 13). The organization trail collects member-account
  events into `aws-controltower/CloudTrailLogs-*` in Management. The filter matches three event sources,
  since AWS's documentation says to consider both the public and the console API:

  | Event source | Events | Emitted by |
  |---|---|---|
  | `sso-directory.amazonaws.com` | `AddMemberToGroup`, `RemoveMemberFromGroup` | the Identity Center console |
  | `identitystore.amazonaws.com` | `CreateGroupMembership`, `DeleteGroupMembership` | the API, the CLI and Terraform |
  | `sso.amazonaws.com` | `CreateAccountAssignment`, `DeleteAccountAssignment` | either |

  Matching only the console pair would miss every change after Stage 2 moved identity into
  `terraform-live/identity/sso/`, where membership changes arrive through `identitystore`.
- **No filter by group: the six events and nothing else**, settled 2026-08-09 (Lesson 16). Precision buys
  nothing at this size, where every membership change is worth a notification. A filter keyed on a group's
  GUID has a hidden expiry: replacing the identity source re-creates the groups with new ids and leaves a
  pattern that matches nothing, and CloudTrail's Identity Center payloads already changed once, in January
  2025, in the fields a name-based filter would key on. A noisy alarm is read and tuned; a silent one is
  trusted. This inverts at scale, where an unfiltered alarm firing on every SCIM onboarding is muted within
  a fortnight; `docs/plan/institutional-delta.md` carries the row, and the revision trigger is an external
  identity source, not a headcount.
- **The objects**: the filter `Identity Center membership and assignment changes`, namespace
  `AWSDS/Security`, metric `IdentityCenterChangeCount`, value `1`, default value left empty, so the custom
  metric is metered only in the hours it publishes; the alarm `Identity Center membership and assignment
  change`, Sum over 1 minute `≥ 1`, missing data `notBreaching` (the price of the empty default value),
  notifying `awsds-org-break-glass-alerts`, the break-glass alarm's topic. They live in Management by hand:
  Terraform never holds Management credentials (Stage 2).
- **How it behaves.** An alarm notifies on a state transition, not per datapoint, so a burst (steps 2 and
  3, Stage 2's first apply of `identity/sso/`) produces one notification: step 3's five
  `create-account-assignment` calls on 2026-08-11 gave one `OK → ALARM → OK`. The path is CloudTrail → S3 →
  CloudWatch Logs → metric filter → alarm, so it fires minutes late, like 1a's break-glass alarm.
- Verification (ix): after the delegation, Identity Center events still land in Management's org-trail log
  group. Step 3 ran from Identity and the alarm in Management fired, so the fallback (a second filter in
  Identity, pointed cross-account at the same topic) is not needed. `identitystore.amazonaws.com` and
  `sso.amazonaws.com` were confirmed; `sso-directory.amazonaws.com`, the console path, was never exercised.

#### 8.4 — Not enabled here

- GuardDuty → [Stage 15](stage-15-guardduty.md), with its delegation (8.1); the trade is argued in
  `docs/plan/institutional-delta.md`.
- Security Hub → Stage 5a step 13, with the first governed data, since its standards checks report on
  resources. Its checks are AWS Config rules, adding evaluations on top of Control Tower's recording during
  the stages that create and destroy the most resources. Its delegation goes with it.
- Macie → Stage 11, delegation included.
- An institution enables all of it on day one (`docs/plan/institutional-delta.md`); the mitigation here is
  that each service names the step that enables it.

---

## Decisions due while executing

| # | Decision | Step | Settled |
|---|---|---|---|
| 2 | The name of this project's administrator permission set | 3.2 | `InfrastructureAccess`, 2026-08-10, before execution. The reasoning is in 3.2; the naming rule it produced is in `docs/plan/conventions.md` |

The numbering is the landing zone's: decisions 1, 5 and 6 are made in
[Stage 1c](stage-01c-preventive-policies.md), and 3 and 4 in [Stage 1d](stage-01d-org-wide-enablement.md).

## Risks

- Step 1's delegation widens the Identity account's blast radius, and 8.3's alarm is the only control above
  the membership path.
- Nothing here is torn down between sessions: everything 1b creates is `[P]` (D11). Account e-mails cannot
  be reused after an account is closed (Stage 14 step 6), which is why D11 keeps accounts in the persistent
  layer.

## Verifications to answer while executing

The numerals are the landing zone's: iii, iv, v, vii and viii are asked in Stages 1c and 1d.

| # | Question | Step |
|---|---|---|
| i | Does the Identity Center delegation coexist with the landing zone without raising drift? **Yes**: landing zone 4.0, `driftStatus` `IN_SYNC` after the delegation | 1 |
| ii | Are Management-targeted assignments the only thing the delegated administrator cannot manage? **No** (5.1, 2026-08-12): a permission set provisioned into Management is out of reach in every account, an implicit deny scoped by permission set beside step 4's explicit one scoped by account | 4, 5.1 |
| a | Does any project persona reach the Management account? **No**: no `sso-group-*` and no `USER` assignment there; the only human is `AWS Control Tower Admin`, through its two Control Tower groups | 4 |
| vi | Does removing an Account Factory direct assignment stick, or is it re-created? **Re-created**, 2026-09-06: a Control Tower *Update account* re-asserts it (Stage 6b step 3.5, `SUP-032`), so it is a permanent property of a vended account | 3.8, 5.1 |
| ix | Are Identity Center membership events recorded in Management's org-trail log group after the delegation, and under which event sources? **Yes**: the alarm in Management fired on calls made from Identity; `identitystore` and `sso` confirmed, `sso-directory` never exercised | 8.3 |

---

*Stage index: [docs/plan/stages/INDEX.md](INDEX.md) · Next: [Stage 1c](stage-01c-preventive-policies.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
