# Stage 16 — The sandbox lake

| | |
|---|---|
| **Status** | **Done 2026-08-26**, passes 0 to 6 in four sittings of one day ([log](../../log/log-stage-16-sandbox-lake.md)); each step's result is in its entry below. The stage left `awsds-sandbox-lake` (`sandbox/lake/`, `[P]`) with no current-object expiry, under `alias/awsds-sandbox-data`; the access role `awsds-sandbox-lake-access`; the Access Grants location over the bucket and one standing grant per roster group; the data key's `AllowSandboxLakeAccessRoleViaS3` (`sandbox/data/`); the first project wired; the runbook [`runbooks/sandbox-lake.md`](../runbooks/sandbox-lake.md) and `./aws/sandboxlake.py` (`SL-1`–`SL-5`). `docs/AWS_STATE.md` holds the register. [6c](stage-06c-networking-hub.md) re-measured the vending paths in its pass 6 (step 6.5, 2026-09-07/08): unchanged in mechanism, changed in address (the laptop's `s3control:GetDataAccess` through the proxy, its S3 through `VPC-Networking`'s gateway endpoint). Left open: §R's trust half, until a real project dies, and §T's refusal from a second project holding no grant, both in the runbook; verification (iv)'s object-level half, which waits on Stage 11's S3 data events |
| **Prerequisites** | None blocked. Stage 5a's consumer side (`sandbox/data/`: the data CMK and its `DataLakeSettings`); Stage 6's project create path; `s3-read-write`, merged 2026-08-24 and pass 5's instrument unchanged; and the account's Access Grants instance, SMUS-born on 2026-08-22 (`SUP-090`), which nothing here creates (Lesson 17) |
| **Consumes** | [D11](../decisions/D11-lab-lifecycle.md), [D12](../decisions/D12-budget-ceiling.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D19](../decisions/D19-derived-zone.md), [D21](../decisions/D21-development-account.md), [D31](../decisions/D31-approver-read.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | No `INT-nn` row: every object lives in one account. The stage measured the portal's **S3-connection surface** for the first time, a path into S3 beside the governed catalog path (D13) and the project path (`awsds-<env>-smus-projects`) |

*Read with [`docs/plan/conventions.md`](../conventions.md) and [`docs/GOVERNANCE.md`](../../GOVERNANCE.md),
whose derived-zone contract this bucket departs from on purpose. The recurring procedure is
[`runbooks/sandbox-lake.md`](../runbooks/sandbox-lake.md); the mechanism sources are the 2026-08-26 rows in
[`docs/REFERENCES.md`](../../REFERENCES.md).*

---

**Objective:** a fourth Sandbox bucket, `awsds-sandbox-lake`, for **permanent** artifacts, one prefix per SSO
group (`s3://awsds-sandbox-lake/<sso-group>/`, read-write for that group's members), each prefix mountable
into a SageMaker Unified Studio project through the portal's S3 connection and readable and writable from a
laptop through `s3-read-write` with no project in the path, plus the runbook and the instrument that wire
and unwire projects as they appear.

## Why this bucket exists, and what its existence costs

Before this stage no store a data scientist could write was both permanent and shareable: the project path
in `awsds-sandbox-smus-projects` (the derived zone since D19's 2026-08-26 revision) is keyed by project id
and its access dies with the project, a space's EBS volume dies with the space, and the governed lake is
reached through the catalog, not mounted. Maturing work, a model or a dataset in progress, had nowhere to
live between sessions and projects until it was ready for the promotion chain (D21). Copies land somewhere
regardless (Lesson 1); the design chooses only whether the destination is managed.

The stage accepts a permanent, ungoverned, group-writable store beside the governed lake: a shadow lake.
D19's practice (iii), lifecycle expiry, is absent on the project path (open question 25) and given up by
design here, so this bucket's compensations are different:

- **It never leaves the account**: no sharing mechanism, no catalog registration, no cross-account
  principal; BPA and TLS-only from the house module (pass 1).
- **The key is the read control** (D31's idiom): the bucket encrypts under `alias/awsds-sandbox-data`,
  whose hand-written key policy names who may read, whatever prefix list is forgotten (pass 2).
- **Nothing reads or writes it under a standing identity statement**: access is only by vended,
  prefix-scoped, expiring credentials, one Access Grant per prefix and principal, each a registered and
  revocable object, so the entitlement is an enumerable register and a grant nobody authorized is a
  finding (`SL-4` reads the shape and the orphans; `AWS_STATE.md` carries the authorized half).
- **Detection is scheduled where detection lives**: Stage 11's Macie scope and data-event map name this
  bucket (Lesson 34).
- **Permanence is not a serving path and not an archive of record**: what matures leaves by the promotion
  chain, and a source's classification follows its copies in (decision 4).

The governed lake's rules do not change: this bucket is D13's non-registered class, plain IAM plus the key
policy, no LF-Tag, and D13's denies on registered prefixes are untouched. The institutional shape of the
trade is a row in [`institutional-delta.md`](../institutional-delta.md).

## What this stage built, and where

| Where | What | Layer |
|---|---|---|
| Sandbox, `sandbox/lake/` (new slice) | the bucket `awsds-sandbox-lake` (house `s3-bucket` module, no expiry), the access role `awsds-sandbox-lake-access`, the Access Grants location and one grant per roster group (decision 3) | `[P]` |
| Sandbox, `sandbox/data/` (amended) | one data-key-policy statement admitting the access role, through a `consumer-data` input that defaults empty | `[P]` |
| Sandbox, by hand, per project | one Access Grant per project role and group prefix, cut as projects appear and revoked when they die (runbook §W, §R) | — |
| The portal, per project | the S3 connection: name, URI `s3://awsds-sandbox-lake/<sso-group>/`, Region, the access role | — |
| This repository | the runbook, `./aws/sandboxlake.py`, the slice README under the `POLICIES.md` discipline | — |

Pass *n* is section *n*'s steps below; passes 1 and 3 were applied in one act.

## Steps

### 0. Preflight — the spec, the roster, and what is only documentation

- **0.1** The user wrote the requirement into [`objectives.md`](../objectives.md) on 2026-08-26, as a bullet
  in the SageMaker Unified Studio list: *"connect to user's `sso-group` S3 bucket using SageMaker to
  read-write data to group's `sandbox-lake`"*. It carries the per-group contract and the SMUS mount, not
  permanence: the durability half is measured against this file's argument and the institutional-delta row.
- **0.2** The prefix roster is derived from the deployed assignments, never invented. `./aws/list-identities.py`
  and `iam list-roles` read three groups on 2026-08-26, each one-to-one with a permission set whose reserved
  role is provisioned in Sandbox: `sso-group-data-scientists` → `DataScientistAccess`,
  `sso-group-deployment-managers` → `DeploymentManagerAccess`, `sso-group-dev-env-stewards` →
  `DevEnvStewardAccess`. `sso-group-infrastructure` is the bucket's operator, not a tenant, and takes no
  prefix, which makes `var.tenants` this slice's decision rather than a copy of `identity/sso/`'s table. A
  group with no principal in the account gets its prefix when it gains one. Only `DataScientistAccess`
  carries the vending policy `awsds-org-project-storage-vending`, so the other two groups have no laptop
  path until `identity/sso` extends the reference.
- **0.3** Three readings before anything was built, 2026-08-26. (i) The D13 boundary
  `awsds-sandbox-project-boundary` names nothing of this bucket, and its `DenyLakeDataKeyExceptThroughS3`
  names the lake account's key alone, so the pin over this account's data CMK is the key policy's and the
  access role's (pass 2), with no third document behind them. (ii) The data key policy has no
  delegate-to-IAM statement (D31), so no identity policy in the account can grant `kms:Decrypt` on it, and
  2.2's statement is load-bearing. (iii) `./aws/sandboxlake.py`'s first run read `SL-5` `pass`: no
  `DataScientistAccess` document names the bucket, so vended-only held on the identity side before
  anything existed.
- **0.4** Verifications (ii) to (vi) were documentation-derived claims until pass 4 measured them.

### 1. The bucket — `sandbox/lake/`, a new `[P]` slice

- **1.1** The slice uses the house `s3-bucket` module with `bucket_name = "awsds-${var.env}-lake"`, the data
  CMK resolved by data source against `alias/awsds-sandbox-data`, and no `expiration_days`; the module's
  90-day noncurrent-version expiry and multipart abort stand. Its `layers.py` row is `[P]`, ranked after
  `data`, which creates the key.
- **1.2** Applied 2026-08-26 together with 3.1 and 3.2: `12 added`, re-plan `No changes`;
  `./aws/sandboxlake.py` read every row `pass`, `SL-1` reading no expiry on current objects.
- **1.3** The paperwork of the same sitting: `docs/AWS_STATE.md`'s lake row and the slice README, one row
  per statement, role and grant.

### 2. The access role, and the key that must recognize it

Reach is an intersection (Lesson 28): a vended read of an SSE-KMS object needs the S3 grant and the key
policy, and the halves live in two slices.

- **2.1** `awsds-sandbox-lake-access`, in `sandbox/lake/`, is both the location's vending role and every
  connection's access role: one principal for the key policy to name, one session identity in every trail
  row. A SMUS-born project location vends as the project role itself; this location needs a dedicated
  role, because a bucket shared across projects cannot vend through any one project's identity. Its trust is AWS's documented location-role statement
  (`access-grants.s3.amazonaws.com`, `sts:AssumeRole` + `sts:SetSourceIdentity`, `aws:SourceAccount` and
  the stricter `aws:SourceArn` of the instance) plus, per entry of `var.wired_projects`, the three
  documented project statements: `sts:AssumeRole` under `sts:ExternalId` = the project id,
  `sts:SetSourceIdentity` matched to the caller's `datazone:userId` tag, and `sts:TagSession` for
  `AmazonDataZoneProject`/`AmazonDataZoneDomain`, carried whole because an assume that sends session tags
  or a source identity is rejected by a trust that merely names the role. Never a wildcard principal
  (`SL-2`). The provider has no data source for the Access Grants instance, so `aws:SourceArn` is built
  from partition, Region and account (`iam.tf`). Permissions: object and list actions on the bucket, and
  `kms:Decrypt`/`GenerateDataKey`/`DescribeKey` on the data CMK via S3. The `S3AG*` statements and the
  `iam:PassRole` of AWS's documented option-1 role are left out, the location being pre-registered:
  connection creation needed none of them (verification (ii), `SUP-199`).
- **2.2** `consumer-data` gained `additional_data_key_policy_statements` (type `any`, default `[]`,
  concatenated after the standing statements: structure in the module, values in the slice), and
  `sandbox/data/` passes `AllowSandboxLakeAccessRoleViaS3`, applied 2026-08-26. The first build ran
  `data` → `lake` → `data`, because KMS validates a key policy's principals and the role must exist first
  (the `lake` rank comment in `layers.py`). **The Lake Formation administrator finding**: `sandbox/data/`'s
  first plan would have removed the two administrators SMUS had added for itself at the first project,
  `awsds-sandbox-smus-manage-access` and `awsds-sandbox-smus-provisioning`, and reset
  `allow_full_table_external_data_access` from `true` (`SUP-106`); no gate saw it, because `DL-5` reads
  `parameters` and not `admins`. Adoption (`consumer-data-v0.4.0`) froze the list as it stood, so a seat the
  service added later would be deleted by the next apply; the same day `consumer-data-v0.5.0` replaced it,
  declaring the one create-time seat and ignoring changes to `admins` and
  `allow_full_table_external_data_access`, so the list goes through the service. `./aws/datalake.py`
  `DL-13` defends it: it fails on the required seat's absence and on any seat nobody granted, and notes the
  SMUS seats open question 24 owns.
- **2.3** The negative control ran 2026-08-26 as a contrast pair with every grant standing, the
  before-grants window having closed when the applies proceeded. Three refusals at three layers, each
  attributable from its wording: the persona's direct `ListObjectsV2`/`GetObject`/`PutObject`, *"because no
  identity-based policy allows"*, an implicit deny; a vend for another group's prefix, refused in the grant
  register's wording, *"You do not have READWRITE permissions to the requested S3 Prefix: …"*; and the
  vended session outside its prefix, *"because no session policy allows"*. The own-prefix vend succeeded
  as `assumed-role/awsds-sandbox-lake-access/access-grants-…`.

### 3. The location and the per-group grants

- **3.1** The Access Grants location, scope `s3://awsds-sandbox-lake/`, role the access role, is in
  Terraform (decision 3). The instance stays out of state: SMUS created it and keeps writing to it.
- **3.2** One standing grant per roster group: `<sso-group>/*`, `READWRITE`, grantee the reserved role of
  that group's permission set in Sandbox (decision 2).
- **3.3** Every location and grant is registered in `docs/AWS_STATE.md`. `SL-4` reads the shape: a standing
  grant's grantee must be that group's own permission set and its scope exactly `<group>/*`, project grants
  are a second class, and orphans fail. Whether a well-shaped grant was authorized is a human diff of the
  grant list against the register.

### 4. Wire the first project, and the in-project test

- **4.1** §W's first exercise, 2026-08-26, on the Stage 6 test project (`eighth-experimentation`): the role
  name and project id read off the project's overview page, the trust entry applied through
  `var.wired_projects` (the role name, never the ARN, which would carry the account id into a tracked
  table), and the grant `sso-group-data-scientists/*` `READWRITE` to the project role cut by hand, since it
  dies with the project.
- **4.2** The user created the connection in the portal; it worked first try with four fields, Name, S3 URI
  `s3://awsds-sandbox-lake/<sso-group>/`, Region and the access role from a dropdown (`SUP-199`), and the
  portal's S3 browser read and wrote through it.
- **4.3** What creation did was read back from the Access Grants listings and the full CloudTrail JSON: it
  reused the pass-3 location, cut no grant, and both documented doors carried the access role
  (verifications (ii) to (iv)).
- **4.4** The notebook test: the other group's vend refused in the register's wording. A "direct" S3 call
  from the notebook succeeds through the image's `aws_s3_access_grants_boto3_plugin` (`SUP-093`), so the
  direct refusal is tested from the laptop alone (verification (vii)). On 2026-08-26 the project role
  carried no inline policy and three AWS-managed ones naming nothing of the lake: connection creation
  attached nothing, and no identity allow sat beside the vend path.

### 5. The out-of-project test

- **5.1** `s3-read-write`'s `examples/demo.py` against `s3://awsds-sandbox-lake/sso-group-data-scientists/*`,
  as the persona, unchanged, 2026-08-26: discovery listed the lake grant first (verification (ix)), the vend
  returned a session of the access role where the project-path vend returns the project role, and write,
  list and read-back succeeded. `head-object` read `aws:kms` under the data CMK with `BucketKeyEnabled`, so
  the grant, the role's policy and the key policy's statement were exercised on one object.

### 6. Revoke, and the paperwork

- **6.1** §R's grant half ran 2026-08-26 against a sacrificial grant on `sso-group-data-scientists/probe/*`
  whose grantee, the operator's reserved role, holds no standing grant: with a tenant grantee the standing
  `<group>/*` grant answers every re-vend after the delete, and the refusal is unmeasurable. The timings
  are verification (viii).
- **6.2** The record closed in the same sitting: `docs/AWS_STATE.md`'s rows, the runbook's dates,
  `./aws/sandboxlake.py` all `pass`.
- **6.3** The stage log.

## Decisions due while executing

1. **Which key encrypts the bucket**: (a), the account data CMK `alias/awsds-sandbox-data`, taken
   2026-08-26, its admitting statement arriving as a `consumer-data` input that defaults empty.
   `GOVERNANCE.md` §Encryption's rule, every data bucket under the data CMK of its account, holds unamended,
   and D31's key-as-read-control idiom extends to the new reader. Rejected: (b) the project CMK
   `alias/awsds-sandbox-project`, the SMUS project surface whose boundary the split keeps; (c) a third CMK,
   which Lesson 32 priced for the derived zone.
2. **The grantee grain**: (a), the IAM grain, taken: the reserved role of the group's permission set in
   Sandbox, membership-blind within the group, which is the contract's unit (group and permission set are
   one-to-one per account). (b) Directory grantees (`DIRECTORY_GROUP`) would give per-human attribution
   but need `associate-access-grants-identity-center` on the SMUS-born instance, which open question 13
   reserves for its own decision; whether the plain-IAM `GetDataAccess` path matches a directory grant is
   unmeasured, so a future choice is measured first, on a probe prefix.
3. **Where the durable Access Grants objects live**: (a), Terraform, taken: the location and the per-group
   grants are standing `[P]` objects in `sandbox/lake/`, the tree's first `s3control` resources, defended
   by a plan; the instance stays out of state. Per-project grants are hand-made under either answer: they
   die with projects, and the runbook owns their lifecycle.
4. **The graduation norm**, recorded in the runbook's §G: what matures leaves by the promotion chain (git
   for code; the governed ingestion path for data, which open question 19 leaves without a demander),
   nothing here is a serving path, and a source's classification follows its copies in. A norm, not a
   lifecycle rule: the enforcement is Stage 11's detection and Stage 12's bill.

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | What does the persona's attempt answer before any grant exists? **Answered 2026-08-26 in the contrast form** (2.3), the before-grants window having closed unmeasured: *"because no identity-based policy allows"*, an implicit deny, measured with every grant standing | 2.3 |
| ii | Does connection creation reuse the pass-3 location or register a second one? **Reused** (2026-08-26): the locations read two, the lake's and the project's own, before and after. Whether an overlapping registration refuses was never attempted. Creation demanded none of the `S3AG*`/`iam:PassRole` statements (`SUP-199`) | 4.3 |
| iii | Does connection creation cut an Access Grant of its own? **No** (2026-08-26): the connection rode §W's hand-made grant, so a SMUS-born grant on this bucket is not an expected class, and `SL-4` fails on one | 4.3 |
| iv | Which principal do the bucket's events name through the connection? **At the management plane, a session of the access role, always** (2026-08-26): two direct assumes by the project role (`externalId` the project id, session tags, a scoping session policy, 1800 s) and a service assume after each answered vend (`invokedBy` `access-grants.s3.amazonaws.com`, `sourceIdentity` the DataZone userId); a refused vend produced no assume. Read from full CloudTrail JSON, because a `ResourceName` lookup misses service-side assumes (`SUP-199`). `SmusProjectAssume` and `SmusProjectTagSession` are exercised; `SmusProjectSourceIdentity` is attached and unexercised, the direct path carrying no `sourceIdentity`. The direct assumes (19:31:22-23Z) ran as sessions `<datazone-userId>@…` and `SYSTEM@…`; the seven `GetDataAccess` events of 19:48:28-19:53:05Z came from the kernel's session `SageMaker` and the portal UI's `<userId>@…`. The object-level half waits for Stage 11's S3 data events | 4.3, 4.4 |
| v | Does a connection whose URI is a prefix confine listing to it? **Confined at the credential layer** (2026-08-26): by the grant's scope-down (2.3, *"because no session policy allows"*) and by the connection's own session policy on the direct assume. What the UI displays above the prefix is cosmetic | 4.4 |
| vi | Does the D13 boundary let the project role through this path? **Yes** (2026-08-26): 0.3 read nothing naming the bucket, and 4.4's read and write through the Studio UI confirmed it | 0.3, 4.4 |
| vii | Is the persona's direct S3 call on the bucket refused with every grant in place? **Yes** (2026-08-26, at 2.3): `ListObjectsV2`, `GetObject` and `PutObject` `AccessDenied` *"because no identity-based policy allows"*, with the own-prefix vend succeeding in the same sitting | 2.3 |
| viii | What does deleting a grant cut, and how fast? **Answered 2026-08-26 at 6.1** (`SUP-092`): the vend door closes between +1 s and +19 s after the delete, the +1 s re-vend minting a fresh 900 s credential; credentials already vended survive the revocation, listing, reading and deleting an object at +40 s and again at +5:51, and die only at their own expiry (`ExpiredToken`); the residual horizon is `delete + propagation + duration` | 6.1 |
| ix | With two grants discoverable per caller, does `s3-read-write`'s first-grant convenience mislead? **Yes** (2026-08-26): discovery listed the lake grant first, so `grants[0]` would vend into a different bucket with no code change; the README says to match `grant_scope`, never position | 5.1 |

## Risks

- **The store grows without bound, by design**: no expiry, no quota; the compensations are Stage 11's
  detection and Stage 12's bill, and a day the bucket holds something `restricted` that Macie has not seen
  is the accepted window ([`TM-15`](../threat-model.md)).
- **Access is membership-blind and bearer-shaped** ([open question 14](../open-questions.md)): a grant
  admits the whole group's role, and vended credentials outlive a revocation (verification (viii)).
- **The name is a singleton** (D35): bucket names are global, so a second business unit's lake cannot be
  `awsds-sandbox-lake` ([open question 10](../open-questions.md)'s token).
- **Two authors write to one instance**: SMUS provisions project locations beside this stage's objects;
  `SL-4` classifies every grant, and an unclassifiable grant is a failure to attribute, never a row to
  tidy.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
