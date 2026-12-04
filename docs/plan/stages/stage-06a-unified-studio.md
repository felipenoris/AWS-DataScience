# Stage 6a — SageMaker Unified Studio (what was executed)

| | |
|---|---|
| **Status** | **Closed as a record 2026-09-05** ([log](../../log/log-stage-06a-unified-studio.md)). The past tense of the old Stage 6: passes 0 to 2 ran on 2026-08-21/22, and pass 3's create path closed end to end on 2026-08-22. The stage left `production/registry/` (the `base` and `dev-env` ECR repositories, CodeArtifact `awsds-prod-packages`) with `default-v0.1.0` in both repositories (5.0); the `sagemaker-prereqs` slices (the blueprint roles, the D13 boundary, the project CMK, the projects bucket, and 11 blueprint configurations with their grants per member); step 3's deny fragment on the six persona sets; 1.6's Athena Spark SCP; and the domain `awsds-studio` (V2, Data Governance) with its project profiles and their grants. Two of its designs were removed later: the derived zone, by 2.6 itself (D19 revised, 2026-08-26/27), and `Development` as a member, unwound with the `engineering` profile by [6b](stage-06b-development-becomes-staging.md) on 2026-09-06. [6c](stage-06c-networking-hub.md) replaced pass 4's design A with the hub's proxy (D38). What the split left owed went to [6d](stage-06d-unified-studio-remainder.md) (3.3, pass 5's remainder, the open verifications) and to 6c (vii's closing choice). Verifications (xii) and (xiii) went to neither: the governance-manager session they need was still owed on 2026-08-26 (the log), and open question 18 stays open |
| **Prerequisites** | — (a record) |
| **Consumes** | [D5](../decisions/D05-sagemaker-egress.md), [D12](../decisions/D12-budget-ceiling.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D14](../decisions/D14-supply-chain-account.md), [D21](../decisions/D21-development-account.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | [INT-01](../integrations.md), [INT-02](../integrations.md) (consumer half), [INT-12](../integrations.md), [INT-15](../integrations.md), [INT-16](../integrations.md) (portal half), [INT-17](../integrations.md). Answered here: INT-12 (finding 1), INT-15 (verification v) and INT-16's portal half (1.7; INT-16 is superseded by [D39](../decisions/D39-access-by-identity.md)). INT-01 and INT-17 moved to 6d, which closed INT-01 on 2026-09-10; INT-02's consumer half stays idle ([Stage 7](stage-07-gitlab-runners-ecr.md) decision 6) |

*Read with [`docs/plan/conventions.md`](../conventions.md). The mechanical half of the readings below is
`./aws/studio.py` ([`aws/INDEX.md`](../../../aws/INDEX.md)), written for this stage: the one V2 domain in the
right account, the blueprint set inside decision 5's category 1 (`US-3`), the profiles (`US-4`), `VpcOnly`
and idle shutdown per runtime domain (`US-7`), the boundary on every blueprint-provisioned role (`US-8`),
the deny Sids in the six persona sets (`US-9`), images and apps.*

---

## What this stage built, and in which accounts

The objective as it stood: the data scientist's working environment, one SageMaker unified domain (DataZone
V2) with projects (D26), hardened to the data perimeter, plus the D5 egress comparison. The comparison's
verdict is 6c's: a spoke with no default route reaches the internet only through the institutional proxy.

The domain lives in **Data Governance** and runs no compute: a domain is a registry (projects, profiles,
blueprint configurations, the catalog), and the blueprints provision the working environments into the
account a project profile names, Sandbox for `experimentation` and, until 6b, Development for
`engineering`. The D21 boundary is a property of the project rather than of the URL a person opened. The
product mechanics behind the steps (Athena Spark's non-VPC default, the notebook identity grain,
`StartSession`, per-hour spaces) are `docs/plan/open-questions.md` items 12-15.

| Where | What | Layer |
|---|---|---|
| `production/registry/` + `terraform-modules/ecr-repo/` | Stage 7 step 5.a, applied at pass 0 because 5.0 pushes into it: the `base` and `dev-env` ECR repositories (tag-immutable, scan-on-push, KMS-encrypted), CodeArtifact `awsds-prod-packages` with `pypi`/`crates`, `alias/awsds-prod-registry`, and the D35-map consumer policies. The pull-through cache and the per-application repositories stayed at Stage 7 (5.b) | `[P]` |
| `sandbox/sagemaker/`, `development/sagemaker/` (`terraform-modules/sagemaker-prereqs/`) | the blueprint prerequisites (2.1): provisioning and manage-access roles, the D13 boundary, the VPC/subnet parameters, the project CMK, `/awsds/<env>/studio` (9.1); from v0.3.x the blueprint configurations (1.4), one `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant per configuration and the projects bucket `awsds-<env>-smus-projects` | `[P]` |
| `data-governance/governance/` | the DataZone V2 domain `awsds-studio`, its IAM roles, the project profiles (1.5) and `grants.tf`'s `CREATE_PROJECT_FROM_PROJECT_PROFILE` grants (2.4) | `[P]` |
| `identity/sso/` | step 3's deny fragment on the six persona sets | `[P]` |
| `identity/org-policies/` | 1.6's Athena Spark deny in `awsds-org-scp-ou-interactive`, through battery phase 4b, never a hand upload (`INV-15`) | `[P]` |
| `sandbox/data/`, `development/data/` | `consumer-data-v0.6.0` removed the derived bucket and the enforced workgroup and kept the data CMK minus its persona statement (2.6) | `[P]` |
| `sandbox/egress/`, `development/egress/` | design A's DNS Firewall (4.1); the `datazone` interface endpoint, added 2026-08-21 and removed 2026-08-25 (4.2) | `[E]` |
| the domain account's management console, by hand | the account associations: a RAM share the domain initiates, with no public API (1.3) | — |
| `scripts/` | the `layers.py` rows for the new slices (2.2); the body of `down-studio-apps.py` (8.2) | — |

## The passes

Pass 2 needed pass 1, because a blueprint configuration names the roles and VPC parameters the `sagemaker/`
slice creates; pass 3 needed pass 2's profiles and 5.0's image. Claude applied the Terraform of passes 0
to 2 on 2026-08-21 under the user's standing authorization for the stage, each from a saved plan and
re-planned to `No changes`.

| Pass | Steps | What | Where · layer | Applied |
|---|---|---|---|---|
| **0** | 0, Stage 7 5.a | the preflights (0.1a, 0.4); the registry | readings; `production/registry/` `[P]` | 2026-08-21, `awsds-infra-prod` |
| **1** | 2.1-2.3, 3, 5.0 | the prerequisite slices; the deny fragment, all six persona sets in one diff (Lesson 14); the hand-built images | `*/sagemaker/`, `identity/sso/` `[P]`; the buildbox | 2026-08-21; 5.0 by the user 2026-08-22 |
| **2a** | 1.1-1.2 | the domain and its two IAM roles; 0.1a's creation act | `data-governance/governance/` `[P]` | 2026-08-21, `awsds-infra-data` |
| **2b** | 1.3 | the account associations | the domain account's management console | 2026-08-21, the user |
| **2c** | 1.4 | the blueprint configurations, from each member | `*/sagemaker/` `[P]`, second apply | 2026-08-21; 11 stand per member (findings 7 to 9) |
| **2d** | 1.5, 1.7 | the project profiles; INT-16's portal reading | `data-governance/governance/` `[P]`; the browser | the profiles 2026-08-21 (finding 9); 1.7 on 2026-08-22 |
| **2** | 1.6 | the Athena Spark deny, battery phase 4b | `identity/org-policies/` `[P]` | 2026-08-21, `awsds-infra-identity`: the org policies are Terraform-owned and the delegation names one account (`INV-15`), so `awsds-infra-data` cannot write them |
| **3** | 2.4-2.7 | one throwaway project per profile: INT-15 (the boundary), INT-17 (the image) | the portal; `./aws/studio.py` | `experimentation`'s create path 2026-08-22; `engineering`'s never ran (6b) |
| **4** | 4, 5, 6 | egress design A, design B, the comparison that closes D5 | `egress/` `[E]` | design A's readings 2026-08-22 to 2026-08-30; design B and the comparison are 6c's |
| **5** | 8, 9 | idle shutdown, the teardown hook, observability | the profiles, `scripts/`, `sagemaker-prereqs` | 8.1, 8.2 and 9.1 on 2026-08-21; the rest is 6d's |

### Findings of passes 0 to 2

- **Finding 1** Verification (i) is answered in both directions, 2026-08-21. The `terraform apply` of
  `data-governance/governance/` created the domain from the `Data` OU, and the identical request shape
  replayed as `awsds-policy-canary` returned *"… with an explicit deny in a service control policy"*, naming
  `awsds-org-scp-baseline`'s id. `aws:PrincipalOrgPaths` populates for DataZone, and INT-12's forbidden
  one-domain-per-account fallback is closed. Both throwaway canary roles were deleted in the same sitting.
- **Finding 2** The 2026-08-20 wall was the missing `--service-role` (`SUP-146`): the replay passed both
  roles and reached authorization. The V1 fallback and the console plan B were never needed.
- **Finding 3** `awscc_datazone_environment_blueprint_configuration` carries
  `environment_role_permission_boundary`; the `aws` provider's resource does not. The service imposes the
  D13 boundary while it creates the project role, rather than after it (INT-15), and verification (v)
  narrowed to whether the boundary survives a reconciliation.
- **Finding 4** The blueprint configuration is applied from the member account:
  `PutEnvironmentBlueprintConfiguration` takes a `domainIdentifier` and no account parameter (`SUP-153`).
  The resources live in the `*/sagemaker/` slices, behind `SMUS_ASSOCIATED`.
- **Finding 5** `athena:UpdateSession`, from AWS's sample statement, is in no Athena API model and ships
  anyway; `athena:StartCalculationExecution` was added to the same statement (`SUP-119`).
- **Finding 6** `SageMakerStudioQueryExecutionRolePolicy`, an Athena federation role, is not created:
  nothing federates a query (Lesson 17). `data-governance/governance/iam.tf` names it.
- **Finding 7** The `awscc` identifier is the blueprint's name and the `aws` provider's is its id
  (`SUP-324`); `sagemaker-prereqs-v0.2.2` routes the name through the data source's `.name`.
  `sagemaker-prereqs-v0.2.1` is stillborn: cut while its commit was hook-blocked, it points at v0.2.0's
  content and nothing may ever reference it.
- **Finding 8** `EnvironmentRolePermissionBoundary` is write-only (`SUP-150`): a stripped boundary never
  surfaces as a plan diff, so the sentinel is `./aws/studio.py` `US-8`, never the plan.
- **Finding 9** The service refuses `ToolingLite`, a base variant, as an on-demand element of a profile
  (`SUP-148`). The user put it in category 3 the same day: decision 5 re-cut to 11/5/7,
  `sagemaker-prereqs-v0.2.3`, one configuration destroyed per member.
- **Finding 10** Enabling a blueprint does not touch `DataLakeSettings`: `get-data-lake-settings` read
  byte-identical before and after the 1.4 apply in both members (one admin, `CROSS_ACCOUNT_VERSION` 4,
  `SET_CONTEXT` TRUE), 2026-08-21. This is verification (xiv)'s enablement half; the manage-access seat
  question belongs to subscription time.
- **Finding 11** The two-subnet regional parameters, D9's two AZs, are accepted at configure time and
  persist in the read-back: verification (iii)'s first half.
- **Finding 12** The permission set's `aws:SourceIp` deny does not reach the portal (`SUP-180`), measured
  2026-08-22. With the tunnel down, a data-scientist persona, the domain's one `ACTIVATED` user profile,
  signed in and saw both profiles; with the tunnel up, the same. The same sitting's console contrast
  attributes it: `logs:DescribeLogGroups` in `us-west-2` was refused off VPN *"with an explicit deny in an
  identity-based policy"*, from a principal the message names as
  `assumed-role/AWSReservedSSO_DataScientistAccess_…`, and was clean on VPN; of the set's deny fragments
  only `DenyControlPlaneOffVpn` reaches `logs:`. Stage 4 step 8.3's CLI pair had read the same IAM sentence
  on 2026-08-17. It also settles Stage 4 verification (iv)'s residual: the console prints its own *"This
  IAM user does not have permission…"* line, then the IAM sentence unchanged.
- **Finding 13** The project profiles were uninstantiable: *Create project* answered *"User is not
  permitted to perform operation: CreateProject"*, the same on and off the VPN; `list-policy-grants` on the
  root domain unit was empty, and the only owner was the creating role's group profile (`SUP-156`).
  Creating from a profile is a `CREATE_PROJECT_FROM_PROJECT_PROFILE` grant, Terraform-able as
  `awscc_datazone_policy_grant` (checked in the CloudFormation registry before calling it a gap, Lesson 8;
  every field `createOnly`): `governance/grants.tf` (2.4).

---

## The passes that ran, step by step

### 0. Preflight — prove the SCP lets this account through

`DenyDataZoneDomainOutsideDataOu` (1c, organization root) had never been exercised: DataZone validates
`--domain-execution-role` before it authorizes, so 1c's probe never reached the SCP. Its condition is
`ForAllValues:StringNotLike` on `aws:PrincipalOrgPaths`, and `ForAllValues:` over a key that does not
populate evaluates true, so the untested failure was the deny catching every account, Data Governance
included.

- **0.0** Checked against the live organization on 2026-08-20, so that a probe failure is never misread as
  the SCP:

  | Checked | Answer |
  |---|---|
  | Does the RCP block DataZone assuming the execution role? | No. `EnforceOrgIdentitiesOnRoleAssumption` carries `BoolIfExists: aws:PrincipalIsAWSService=false`, which excludes the service |
  | Does the `Data` OU document interfere? | No. Its statements (`DenyUserCompute`, `DenyCatalogMaintenanceRunsExceptMaintenanceRole`, `DenyLakeDeletionAndDeregistration`) name no `iam:`, `datazone:` or `sts:` action |
  | Does tag enforcement gate `iam:CreateRole`? | No. Both statements of `awsds-org-scp-tag-enforcement` cover `ec2:RunInstances` only |
  | Where is the managed policy? | Under `service-role/`: `arn:aws:iam::aws:policy/service-role/AmazonDataZoneDomainExecutionRolePolicy` |

- **0.1** The positive half, in Data Governance (`awsds-infra-data`). DataZone validates the execution role
  before it authorizes, so the role had to be real: a throwaway role trusting `datazone.amazonaws.com` for
  `sts:AssumeRole` and `sts:TagSession`, `aws:SourceAccount` on the account, carrying the managed policy
  above. On 2026-08-20 every variant (two role names, the trust with and without the condition, V2 and V1)
  answered the byte-identical `Cross-account pass role is not allowed`, in Data Governance and in
  `Policy Canary` alike: the flat contrast meant neither call reached authorization. The cause was the
  missing `--service-role` (finding 2). The probe roles were deleted and `list-domains` read 0 in both
  accounts.
- **0.1a** The instrument that replaced the CLI pair, 2026-08-21. The positive half rode step 1.2's own
  `CreateDomain`, the domain applied first (Recipe D,
  [`terraform-changes.md`](../runbooks/terraform-changes.md)); the negative half replayed the successful
  request's CloudTrail shape in `Policy Canary`, the role trust and policies copied, as
  `awsds-policy-canary`, which holds the instrument constant across the two accounts. It answered
  verification (i) in both directions (finding 1), and the plan B, a console-created domain adopted by
  `terraform import`, was not needed. The working canary probe, with both roles, is
  [`scp-battery.md`](../runbooks/scp-battery.md)'s `DenyDataZoneDomainOutsideDataOu` probe.
- **0.2** The negative half runs in `Policy Canary`, never in a member account: `create-domain` is
  creation-shaped with no `--dry-run`, which [`aws/probes/README.md`](../../../aws/probes/README.md)'s
  `safety` rule refuses outside `Policy Canary`, and a deny that failed to fire would leave a second
  interactive entry point. The pair, not the wording of one half, attributes the result (Lesson 24).
- **0.3** The re-key to `aws:PrincipalAccount` against Data Governance, owed only if the positive half was
  denied, was not needed.
- **0.4** The plan of `data-governance/governance/` was read for anything SageMaker-shaped on 2026-08-21:
  none, five resources, all `aws_datazone_domain` and `aws_iam_role*`. The premise: `awsds-org-scp-ou-data`
  denies `sagemaker:Create*` in Data Governance (1c step 7.6), free because no blueprint is enabled there.
  A SageMaker resource in that plan calls for re-checking "no blueprint enabled in the domain account",
  never for weakening the OU document; `./aws/studio.py` `US-2` keeps the reading.

### 1. The unified domain — the registry, its associations, its profiles (D26, INT-12, INT-16)

- **1.1** The domain and Identity Center share a Region, `us-west-2`, and neither can move afterwards.
  Multi-Region needs an external IdP connected to Identity Center, which this project does not use, and
  trusted identity propagation does not cross Regions.
- **1.2** `data-governance/governance/`: the domain `awsds-studio` (`aws_datazone_domain`, `V2`, IdC
  sign-on) and its execution and service roles, applied 2026-08-21 as `awsds-infra-data`, `AVAILABLE`; the
  apply was 0.1a's creation act. They are written directly rather than through
  `aws-ia/sagemaker-unified-studio/aws` (verification ii): the module's root requires `vpc_id`/`subnet_ids`
  and enables Tooling in the domain account, which D22 forbids. The reasoning's one copy is
  `conventions.md` §6's `governance/` comment, and the same test applies to any future AWS-published
  module. The query execution role is not created (finding 6).
- **1.3** The account associations, made by the user on 2026-08-21 in the domain account's management
  console, `https://console.aws.amazon.com/datazone` (View domains → `awsds-studio` → Account associations
  → Request association), not in the domain's portal: DataZone publishes no association API
  (`aws datazone` has no association-shaped verb, re-read 2026-08-21). The choices were *AWS Organization-only
  RAM share* and *IAM users can access APIs only*. The share, `DataZone-EXTENDED_ACCESS-…-ORG-ONLY`, carries
  `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess` v10 and auto-accepted with no invitation, so
  no member-side step ran and the V1 guide's 7-day expiry never started; the permission names the V1 guide
  gives do not exist (`SUP-147`, Lesson 38). The permission is a ceiling, never access (Lesson 28): no
  persona set names its actions. `list-environment-blueprint-configurations` succeeding from both members
  proved the association (`SUP-152`), and `US-2` failed because it worked, since an associated domain lists
  from every member (`SUP-151`). The state is a measured row in `backend.SMUS_ASSOCIATED`, added after the
  association, which arms 1.4 and 1.5. A rebuild repeats this by hand: one request in the domain account.
  The console's offers to build the environment on acceptance (*Configure*, *DefaultDataLake* and
  *DefaultDataWarehouse* with new IAM roles) are not taken: their objects are 1.4's, and that path skips
  `environment_role_permission_boundary` (Lesson 17). D28 then kept Staging and Production unassociated;
  both are associated since Stage 19 decision 6 (b) (`SMUS_ASSOCIATED`).
- **1.4** The blueprint configurations, applied from each member account (finding 4) on 2026-08-21 with
  the `awscc` resource, the one with a boundary field (finding 3). Each names the provisioning role, the
  manage-access role (on every configuration since v0.3.1), the regional parameters `VpcId`, `Subnets` and
  `AZs` (plus `S3Location` and `KmsKeyArn` on `Tooling` alone, v0.3.2) and, since v0.3.0, one
  `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant per configuration, all read from the `sagemaker/` slice outputs
  through `terraform_remote_state`. The enabled set is decision 5's category 1 against the measured roster
  (`datazone list-environment-blueprints`, runnable once the domain existed): four names taken from
  documentation prose did not resolve (`SUP-149`, Lesson 38), and 11 configurations stand per member after
  finding 9. Bedrock's `PRICING.md` row was filled before the apply (Lesson 6). `DataLake` writes on Stage
  5a's Lake Formation surface: Stage 5a pass 4's default-clearing had to land first, because Lake
  Formation's defaults act at creation time (`DL-6`, verification xv), and a manage-access seat among the
  data lake administrators, if ever needed, follows verification (xiv)'s rule.
- **1.5** The project profiles, created from the domain account (only its admins can) on 2026-08-21, after
  1.4's configurations: `experimentation` into Sandbox and `engineering` into Development (removed by 6b),
  names contracted with `US-4`. `Tooling` is the only base, `ON_CREATE`, with eleven configurations each.
  Locked non-editable in `Tooling`'s parameters, the flag that makes a value a control rather than a default
  (Lesson 5): `sagemakerDomainNetworkType=VpcOnly` (the default, locked so that nobody flips it to
  `PublicInternetOnly`), `lifecycleManagement`, `maxIdleTimeoutInMinutes=120`, `maxEbsVolumeSize=100` and
  `enableTrustedIdentityPropagationPermissions=false` (decision 2); `idleTimeoutInMinutes=60` is the one
  editable default. The first create refused `ToolingLite` (finding 9). `lifecycleManagement` went in as
  `"true"` against the template's `ENABLED`/`DISABLED`, and the 2026-08-22 fix met `UpdateProjectProfile`'s
  validation of the required parameters, so `S3Bucket.bucketName` and `S3TableCatalog.catalogName` entered
  as editable placeholders (`SUP-155`).
- **1.6** Athena Spark disabled without Athena SQL (decision 3): AWS's own statement,
  `DenyAthenaSparkStartSession` on `athena:StartSession` and `athena:UpdateSession`, plus
  `athena:StartCalculationExecution`, `Resource` `arn:aws:athena:*:*:workgroup/*`, in
  `awsds-org-scp-ou-interactive`. Applied 2026-08-21 through battery phase 4b as `awsds-infra-identity`
  (Recipe A), its `POLICIES.md` row written in the same sitting. `./aws/probes/scp-battery.py --phase ou`
  read 25 as expected and 0 unexpected: the trio read `DENY-NOT-SCP` in Development and in Sandbox (the
  nested-OU inheritance) and `ALLOWED reached-authorization` in Production, so `StartSession` authorizes
  before it validates (`SUP-118`); the negative probe, `athena:StartQueryExecution` still reaching
  authorization in Development, showed that D13's query path survived. The documented alternatives lost:
  the `Tooling` blueprint's Athena flag removes Athena SQL and reaches new projects only, and removing the
  Spark permissions from project policies is a grant-shaped edit on blueprint-authored policies (Lesson 11).
  The network half: Athena Spark's three session endpoints (`athena.sessions`, `athena.dashboard`,
  `athena.persistent-dashboard`) stay uncreated, a commented exclusion beside `extra_services` in
  `sandbox/egress/main.tf`. Athena SQL rides the required `athena` API endpoint, so the two paths never
  meet, except that `GetSessionEndpoint` and `GetResourceDashboard` travel over that endpoint too: an
  endpoint policy written there must not catch the SQL actions. The 2026-04 PrivateLink release moved the
  client's path to a session, not where it runs (`SUP-117`). The Spark workgroup each project receives
  exists and is inert because of this SCP (finding C).
- **1.7** INT-16's portal half, read by the user on 2026-08-22, the first day the surface existed: the
  portal opened with the tunnel down for a data scientist, while the console refused the persona's
  `logs:DescribeLogGroups` under `DenyControlPlaneOffVpn` (findings 12 and 13). In the evening the whole
  surface answered identically on and off VPN: the project provisions, the space starts and JupyterLab is
  usable with the tunnel down, because `VpcOnly` governs the app's traffic and not the user's ingress
  through the Studio front end. Fallback (i)'s documented candidate, read 2026-08-16 and its third
  condition 2026-08-19, was AWS's `DenyUserAccessFromUnauthorizedVPCs` on the domain execution role, with
  three conditions (`StringNotEquals aws:SourceVpc`, `BoolIfExists aws:ViaAWSService=false`, and
  `StringLike aws:userid = *:user-*`, which confines it to portal users and spares the catalog service
  running on the same role), re-keyed on `aws:SourceIp`. 6c step 6.6 found that AWS's statement, verbatim,
  denies the portal outright, and the user chose recorded acceptance there on 2026-09-07 (verification vii).

### 2. The project roles — prerequisites, the D13 boundary, INT-15

D13 is real only if the execution role's S3 reach can be constrained, and D26 moved role authorship to a
blueprint (Lesson 11); this step built the mechanism least likely to be overwritten, a permissions boundary
delivered from a slice this repository owns, and measured whether it holds.

- **2.1** `terraform-modules/sagemaker-prereqs/`, consumed by `sandbox/sagemaker/` and
  `development/sagemaker/`, applied 2026-08-21: the blueprint provisioning and manage-access roles, whose
  trust guard is `aws:SourceAccount` equal to the domain account since v0.3.3 (`SUP-164`); the project CMK
  `alias/awsds-<env>-project`, whose key policy follows SMUS's key-permissions page minus the Redshift and
  Airflow statements since v0.3.3; the VPC/subnet parameters 1.4 consumes; and the D13 boundary
  `awsds-<env>-project-boundary` (`US-8`'s name contract): no `s3:*` on Lake Formation-registered prefixes,
  step 3's statements mirrored, and the drop-box `PutObject` on the dated prefix plus
  `kms:GenerateDataKey`/`kms:Decrypt` on the lake's data key under `kms:ViaService=s3` allowed (D18,
  mirroring `WriteIngestionDropBox` and `UseLakeDataKeyViaS3`; `docs/GOVERNANCE.md` §Drop-box, INT-10). The
  slice declares prerequisites only, never a project environment, which DataZone owns (conventions §6). The
  resource side was not amended: `writer_role_patterns` in `data-governance/data/locals.tf` admits no
  project role.
- **2.2** The `RANKS` entries and `SLICES` rows in `scripts/tfhygiene/layers.py` for `sagemaker` and
  `governance`, `[P]`, ranked after `foundation`, landed with the slices on 2026-08-21: a slice with no row
  fails `make check`, and a name with no rank raises at import.
- **2.3** Both slices applied 2026-08-21, as `awsds-infra-sandbox-1` and `awsds-infra-dev`.
- **2.4** One throwaway project per profile, provisioned by the user in the portal as that profile's
  persona, so that the readings say what a data scientist can do. Creating a project from a profile is its
  own grant (finding 13): `terraform-live/data-governance/governance/grants.tf`, one
  `CREATE_PROJECT_FROM_PROJECT_PROFILE` per profile on the root domain unit, `experimentation` to
  `sso-group-data-scientists` and `engineering` to `sso-group-deployment-managers` (the user's decision;
  [`docs/SMUS.md`](../../SMUS.md) §"Who may create a project"), applied 2026-08-22 as `awsds-infra-data`.
  DataZone took the Identity Center group id directly. Only `experimentation`'s project ran; `engineering`'s
  never did before 6b removed the profile.

  **The create path, measured end to end on 2026-08-22.** Each attempt failed one layer further in, on a
  field the console's wizard fills and `PutEnvironmentBlueprintConfiguration` does not require:

  | The attempt's error | Cause | Fix | Behaviour |
  |---|---|---|---|
  | `Caller is not authorized to create environment using blueprintId <Tooling's>` | the API call emits no `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant, where the console's enable flow does | `sagemaker-prereqs-v0.3.0`'s `grants.tf`: one grant per configuration (`for_each`), entity `<member-account>:<blueprint-id>`, principal every root-unit project as `CONTRIBUTOR`, copied from `aws-samples/sample-automate-sagemaker-unified-studio-using-iac`; `11 added` in each member, re-plan `No changes`, and 22/22 configurations carry one grant | `SUP-154` |
  | `Manage Access Role Arn for environment blueprint id <Tooling's> not defined`, on deploy and on delete | v0.2.x passed `null` for `Tooling`'s manage-access role | `v0.3.1`: the role on every configuration. An existing configuration is immutable through `awscc` (`NotUpdatableException`), so a user-authorized full-object `put-environment-blueprint-configuration` per member reconciled it, read back field by field with the manage-access role the only change, then `No changes` | `SUP-153` |
  | `Invalid S3 path provided null` | no pass had provisioned the wizard's "S3 bucket for projects" | `v0.3.2`: `awsds-<env>-smus-projects` per member (house `s3-bucket` module, SSE under the project CMK, its first consumer), and `S3Location` + `KmsKeyArn` on `Tooling` alone: `6 added` per member and the predicted `NotUpdatableException` on `Tooling`, reconciled by a second Put pair, read back with those two fields the only change, re-plan `No changes`. The name is free: the project role reaches the bucket through the principal tag `DomainBucketName`, never by its name (the log, 2026-08-26; `docs/SMUS.md`'s S3 section) | `SUP-153` |
  | `Failed to remove EMR EKS IAM roles…` and `Could not resolve KMS key…` | both service-role trusts pinned to the member account; the project CMK's policy reached neither the `datazone` service principal nor the domain execution role | `v0.3.3`: the trusts to the domain account, the key policy rebuilt, inputs `domain_account_id` and `domain_execution_role_arn`; `3 changed` per member in place, no `awscc` resource and no Put, the trusts and the key policy's nine Sids read back, re-plan `No changes` | `SUP-164` |
  | `Parameter 'lifecycleManagement' must be one of AllowedValues` (CloudFormation) | the profile locked `"true"` against the template's enum | `ENABLED`, and the two required parameters as placeholders (1.5); `2 changed` in place as `awsds-infra-data`, the grants untouched, `ENABLED` and the placeholders read back, re-plan `No changes` | `SUP-155` |

  The fifth attempt, `fifth-experimentation`, was created end to end: the project `ACTIVE` at 20:58 UTC as
  the data-scientist identity, the `Tooling` environment `ACTIVE`, its stack `CREATE_COMPLETE` in about four
  and a half minutes. The role's tags read `DomainBucketName = awsds-sandbox-smus-projects` and `KmsKeyId`
  = the project CMK.

  **The path reading, 2026-08-26**, read-only from `awsds-infra-sandbox-1` against the one live project,
  answered verification (xviii); [`docs/SMUS.md`](../../SMUS.md) §S3 holds the shape. Three findings came
  with it:
  - **Finding A**: a deleted project keeps its storage (`SUP-165`). Five project prefixes stood against
    one project, one of them holding a complete `.git` tree, and the bucket has no rule that expires a
    current version. Stage 11 inherits it, written into its scope the same day.
  - **Finding B**: the project's own Athena workgroup is enforced and writes to
    `…/<project-id>/dev/sys/athena/` in the projects bucket, not to the derived zone (decision 6).
  - **Finding C**: the Spark workgroup `sagemaker-studio-spark-workgroup-<project>` exists, enforced, with
    no output location; 1.6's SCP makes it inert, not its absence.
- **2.5** The read-back of what the blueprint attached is `./aws/studio.py` `US-8`, one `iam get-role` per
  role (`list-roles` omits the boundary, `SUP-150`), discovering the roles by the service's
  `AmazonDataZoneDomain` tag; its readings are verification (v). The role policies were read on
  2026-08-26 for open question 21: the `Tooling` stack's three roles and this repository's two service
  roles carry eleven AWS-managed documents and no inline policy. `AddPolicyGrant`, `RemovePolicyGrant` and
  `DeleteEnvironmentBlueprintConfiguration` are in none of them, and `GetDomainExecutionRoleCredentials` is
  in `SageMakerStudioProjectUserRolePolicy` (`SUP-147`, `SUP-177`), so a blanket deny on it breaks every
  project: the four verbs are a recorded ceiling with no blanket deny, and the SCP decision is the user's
  (open question 21). Open question 20, whether `datazone:Get*` in `GovernanceManagerAccess` reaches
  `GetEnvironmentCredentials`, is verification (xvii).
- **2.6** The derived zone's removal ([D19 revised](../decisions/D19-derived-zone.md): the zone re-homed
  onto the SMUS project path, the user's decision on 2026-08-26 after 2.4's reading), executed
  2026-08-26/27. Nothing the old step would have added survived: the data key's second `Decrypt`, the
  scoped `PutObject` into derived prefixes, and Stage 5a step 9.3's extension point. The order:
  1. both derived buckets emptied by hand, console *Empty bucket*, because they are versioned and the house
     module sets `force_destroy = false`: `awsds-sandbox-derived` held 8 versions and `awsds-dev-derived` 4;
  2. `identity/sso/` first, as `awsds-infra-identity` after `./scripts/gen-tfvars.py identity sso`: its
     plan read the consumer `data/` states' workgroup and bucket outputs, so applying the slices first
     would have broken it;
  3. `consumer-data-v0.6.0` (Recipe B), then `sandbox/data/` and `development/data/`: the bucket and the
     workgroup destroyed, the persona statement out of the key policy;
  4. an act the order did not predict: the destroy refused both workgroups, because `DeleteWorkGroup`
     counts query history (4 executions in Sandbox, 2 in Development) and `force_destroy` had left the
     configuration with the resource (`SUP-120`), and the apply aborted before the key-policy edit.
     `aws athena delete-work-group --recursive-delete-option`, then the re-apply.

  Read back: both workgroups gone, `AllowDataScientistUseViaS3` gone from both key policies, the three
  slices `No changes`, `DL-8` and `DL-9` pass. The Lake Formation machinery (`DataLakeSettings`, resource
  links, re-grants) stays: SMUS subscriptions ride it.
- **2.7** INT-15's answer is recorded in the log and in `docs/plan/integrations.md`: every
  blueprint-provisioned role carries the boundary (verification v).

### 3. What a notebook can create — the deny fragment (open questions 12/14)

A VPC-only domain constrains Studio itself, not the jobs a notebook launches through the API with their
own network configuration, and one `ml.p4` parameter costs about USD 30/hour.

- **3.1** The shared fragment, `terraform-modules/sagemaker-denies/` composed in `identity/sso/`, applied
  2026-08-21 to the six persona sets in one diff (Lesson 14). Two of `sagemaker-denies-v0.1.0`'s five Sids
  are contracted with `US-9`: `DenySageMakerJobsOffVpc`, denying job and app creation when
  `sagemaker:VpcSubnets`/`sagemaker:VpcSecurityGroupIds` are null; and `DenySageMakerInstanceCeiling`, an
  allow-list on `sagemaker:InstanceTypes`, a key that covers `CreateApp`, `CreateSpace`, `UpdateSpace` and
  `CreateTrainingJob`: the only control that stops an oversized instance inside its first hour. The other
  three required `sagemaker:NetworkIsolation`, `sagemaker:InterContainerTrafficEncryption` and
  `sagemaker:VolumeKmsKey` where the workload carries them, one statement each, since conditions inside one
  statement are ANDed; no statement asks for network isolation since Stage 20 decision 13 and Stage 11
  decision 14 (`sagemaker-denies-v0.4.0`). 2.1's boundary composes the same module: the persona set governs
  humans, the boundary the project roles the blueprint writes.
- **3.2** The remote-IDE channel is scoped rather than denied (open question 14), by AWS's documented SMUS
  policy: `sagemaker:StartSession` on `space/*` conditioned on
  `aws:ResourceTag/AmazonDataZoneProject = ${aws:PrincipalTag/AmazonDataZoneProject}` and
  `aws:ResourceTag/AmazonDataZoneUser = ${aws:PrincipalTag/datazone:userId}`, so a user attaches only to
  their own space; applied with 3.1. The
  residual for Stage 11's threat model: remote sessions authenticate with IAM credentials even in IdC
  domains and persist up to 12 hours after portal logout, and the kill switch, if ever needed, is the
  `sagemaker:RemoteAccess` condition key on `CreateSpace`/`UpdateSpace`.
- **3.3** Prove the deny pair: not run here; it is [6d](stage-06d-unified-studio-remainder.md) step 1.1.

---

## The dated readings of passes 4 and 5

Each ran on the date it names. The half still owed when this file was cut went to
[6c](stage-06c-networking-hub.md) (egress) and [6d](stage-06d-unified-studio-remainder.md) (Studio).

- **4.1** Design A's Route 53 Resolver DNS Firewall in both Interactive `egress/` slices: a domain
  allow-list, default deny, the block action logged; applied in Sandbox on 2026-08-22 at
  `vpc-egress-v0.2.1` and on 2026-08-23 at `vpc-egress-v0.3.0`, after which each slice declares its own
  list (the module default is empty, so a caller that declares nothing gets the catch-all alone). The
  firewall evaluates the whole CNAME chain and its query log blames the queried name (`SUP-077`), and every
  package ecosystem serves its artifacts from a shared CDN whose namespaces are self-service: under the
  default `INSPECT_REDIRECTION_DOMAIN`, design A had no path for pip downloads, cargo, rustup, CRAN, apt or
  ECR Public, while conda, Julia through its regional server (`JULIA_PKG_SERVER`), uv/ruff, DuckDB
  extensions and the PyPI index worked.
  `vpc-egress-v0.4.0` (2026-08-23) made `FirewallDomainRedirectionAction` an input, both slices passing
  `TRUST_REDIRECTION_DOMAIN` (`EXC-05`); it was applied in no account by 2026-08-29. The estate also
  blocked its own control plane: `datazone.<region>.api.aws` was refused 52 times in one session before it
  was listed. Design A is gone since 6c step 5.1, and 6c step 5.7 re-cut the firewall to closing the VPC's
  resolver (`terraform-modules/vpc-egress/dns-firewall.tf`).
- **4.2** The `datazone` interface endpoint joined both `extra_services` lists on 2026-08-21 as "required"
  by AWS's network-isolation page, whose required table is scoped to its own premise of no public egress
  (design B), never to `VpcOnly` (Lesson 41). Its private zone shadowed `agent.datazone.<region>.api.aws`,
  a name the portal's client plane needs (`SUP-078`, `SUP-181`), so it left on 2026-08-25 (issue #39);
  the removal was measured on 2026-08-26 ([`docs/NETWORK.md`](../../NETWORK.md) §5). The rule that
  outlives it: no endpoint whose private zone shadows a name the client plane requires may live in the VPC
  the client resolves through. The layer beneath, measured the same day: the remaining endpoints answer
  the portal's names with private addresses, and Chrome's Local Network Access gates every such request
  from the public portal origin with *"TypeError: Failed to fetch"* (`SUP-330`; open question 23; Lesson
  43). AWS's required list has one copy, [`docs/SMUS.md`](../../SMUS.md) §VpcOnly, and an entry is added
  only when verification (viii) shows it exercised; `s3` is verification (xix)'s. The three Athena Spark
  session endpoints stay uncreated (decision 3). The `q` entry pairs with
  `com.amazonaws.us-east-1.codewhisperer`, which a `us-west-2` VPC cannot reach through an interface
  endpoint.
- **4.3** Design A's working session, run by the user on 2026-08-23 in a project's JupyterLab terminal:
  `uv pip install pandas` resolved the index and died fetching the wheel, and `apt install htop` died on
  `archive.ubuntu.com`, one mechanism (4.1). A paired probe from a second host in the VPC attributed it,
  because the query log could not tell the two candidate causes apart (Lesson 24). The friction half it
  still owed under `v0.4.0` lapsed with design A.
- **5.0** The first `base` and `dev-env` images, built and pushed by the user once, on 2026-08-22, as
  `default-v0.1.0` into `awsds-prod-ecr-base` and `awsds-prod-ecr-dev-env` (the digests are in the log; the
  release ledger is [`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md) §*The
  releases*). It is the one artifact that reached an account without a pipeline; Stage 8's pipeline
  builds the same `Dockerfile`s. The build code, written 2026-08-21 under `images/`, is the GitLab project
  `awsds/dev-env` since 2026-10-14. The user decided the tag convention, `<flavour>-v<semver>`, at this
  push, because an `IMMUTABLE` repository spends a tag the first time it lands (`docs/SMUS.md` §Custom
  images). The build ran on `terraform-live/sandbox/buildbox/`, an `[E]` `t3.xlarge` in Sandbox's isolated
  tier with no ingress rule, because the SageMaker Distribution publishes no `arm64` tag and the laptop is
  `arm64` without docker; it reached the internet only through the WireGuard host, which
  `wireguard-v0.4.0` made a NAT instance for that tier, and it was retired at Stage 7 step 6.5. The CA root
  left this step for Stage 7 step 2.6 (D36 §3): the only names it lets a container trust are
  `gitlab.prod.internal` and `*.pages.internal`, so the `Dockerfile` keeps its CA-install layer with an
  empty source. The BYOI requirements (a `sagemaker-distribution` base ≥ `2.6-cpu`, no `ENTRYPOINT`, AWS's
  paths, the EBS mount) are the README's and `docs/SMUS.md`'s; the activity-monitor extension, which idle
  shutdown needs, is asserted by the build rather than installed (verification x). The push split by
  identity: the registry grants the Interactive accounts a pull only (`AllowConsumerAccountsToPull`), and
  a same-account push needs no resource statement. On 2026-08-22 no organization policy conditioned the
  push on `aws:SourceVpce`, `aws:SourceVpc` or `aws:SourceIp`, and the S3 gateway endpoint is not on the
  push path: S3 carries the layer download, which is why AWS's documented minimum for that endpoint is
  `s3:GetObject` on `prod-us-west-2-starport-layer-bucket`. Step 5.1, making the image selectable
  (`CustomImages`), never ran here: it is 6d step 2.

## Idle shutdown, teardown and log groups (pass 5)

- **8.1** Idle shutdown is enforced through `Tooling`'s parameters, locked with 1.5 on 2026-08-21:
  `lifecycleManagement` on, `idleTimeoutInMinutes` 60 as the editable default, and `maxIdleTimeoutInMinutes`
  120 as the ceiling a member cannot raise. The detection half rides on 5.0's activity monitor, and
  `./aws/studio.py` `US-7` reads it back per domain. The ceiling is 525600 since 2026-11-22
  (`data-governance/governance/variables.tf`); whether shutdown fires is 6d step 5.1's.
- **8.2** The body of `scripts/down-studio-apps.py`, paying Stage 2 step 8.6's debt, landed 2026-08-21:
  for the environment's discovered SageMaker AI domains, `ListApps` then `DeleteApp` through the account's
  own profile, the enclosing spaces only with `--spaces`, a `--dry-run`, the owner read off each app, and a
  `fail_to_look` path so that an unreadable account stops `make down` instead of passing through it. It
  encodes 8.3's layer split: only the running apps are `[E]`; a space is a home directory and stays. The
  discovery half was exercised read-only on 2026-08-26 (`--dry-run` found `d-p6gthxc82ckg` and reported
  `no running app`); the delete path is verification (xi), answered at 6d step 5.2.
- **9.1** `/awsds/<env>/studio`, created in each member by `sagemaker-prereqs` (`logs.tf`) in pass 1 with
  30-day retention, matching Stage 3's flow-log decision. The apps write to AWS's default group instead
  (`EXC-10`).

---

## Decisions due while executing

Each was settled in the stage, or ahead of it, and written into the log.

1. **The notebook Spark runtime replacing Athena Spark** (1.4, open question 12). **Taken 2026-08-21 as
   `EmrServerless`, in the form keep-or-remove.** The readings meant to settle it need the blueprint
   enabled first: which of EMR Serverless's four optional endpoints a working session exercises (Glue
   interactive sessions need one, `glue.sessions`; the delta is about USD 0.06/h across the Interactive
   accounts under Stage 3's single-AZ rule, while the `egress/` slices are up), and whether a `fineGrained`
   EMR-S connection works from an IdC-domain notebook. Enabling costs nothing, since a configuration starts
   no application, and removal is one commit: `US-3`'s allow-list, `docs/SMUS.md`, the 1.4 map, and the
   configuration the slice drops. Keep was the default because EMR-S was the only engine whose SMUS page
   documented `project.spark.fineGrained`; the notebook's Spark Connect path documents fine-grained access
   and TIP as unsupported on every engine. A third reading joined on 2026-08-22: whether the runtime flips
   `Tooling`'s `createEmrResourceInTooling`, whose two EMR roles are born with no boundary (`SUP-150`).
   `docs/SMUS.md`'s `EmrServerless` row carries the idle tail and the 2026-11-14 reading that puts
   `project.spark.fineGrained` on Glue interactive sessions.
2. **`enableTrustedIdentityPropagationPermissions`** (1.5, Stage 5a decision 6's mechanism). Follow the
   grain Stage 5a chose, the role-and-project grain: TIP is off, locked non-editable at 1.5 on 2026-08-21,
   and remote access keeps working, which it does not with TIP on.
3. **The Athena Spark disable set** (1.6). **Decided in full 2026-08-19 by the user**, after a re-read of
   AWS's page and of the 2026-04 Athena Spark PrivateLink release:
   - the mechanism is AWS's SCP statement via battery phase 4b, with `Resource` at
     `arn:aws:athena:*:*:workgroup/*`, since narrowing it to `us-west-2` would permit Spark elsewhere, and
     the `Tooling` blueprint's Athena flag stays on (1.6);
   - not pulled forward into Stage 5a's phase-4b sitting: the amendment and its probes ran at 1.6;
   - the boundary gets no Athena Spark clause, Lesson 20 over defence in depth: an OU SCP reaches every IAM
     principal in the member accounts, project roles included, so the clause would deny nothing more while
     reading as coverage. The boundary stays for the job it exists for, D13's `s3:*` exclusion on the
     registered prefixes. Revision trigger: the first principal in these accounts that an OU SCP does not
     reach;
   - the deny's own revision trigger is Athena Spark gaining an equivalent of `NetworkConfiguration`,
     executors in our subnets under our security group, never a PrivateLink headline (`SUP-117`);
   - the endpoint abstention is written rather than tacit: a commented exclusion beside `extra_services`
     in the `egress/` slices (Lesson 5).
4. **Which Lakehouse blueprint the catalog and SQL surface needs** (1.4). **Decided 2026-08-19 by the
   user: `DataLake` alone** (console `LakeHouseDatabase`: per-project Glue databases, Lake Formation
   permissions and an Athena workgroup, the shape that lands on Stage 5a's substrate). `LakehouseCatalog`
   provisions a catalog on Redshift Managed Storage and is disabled, in decision 5's category 3 beside
   `RedshiftServerless`. The first recommendation had the two inverted, as had D26's wording, revised the
   same day (Lesson 16).
5. **The blueprints deliberately left off** (1.4). **Decided 2026-08-19 by the user as categories, every
   blueprint owned.** `US-3`'s allow-list holds category 1; a category-2 blueprint joins it in the commit
   that enables it, on its named trigger (Lesson 14); enabling a category-3 one amends this decision, its
   price measured first; `RedshiftServerless` reopens D26/D12. The measured roster (`SUP-149`) and finding
   9 re-cut it on 2026-08-21 to:
   - **category 1**: `Tooling`, `DataLake`, `S3Bucket`, `S3TableCatalog`, `EmrServerless` (decision 1),
     and six of the seven `AmazonBedrock*` blueprints (`ChatAgent`, `Evaluation`, `Flow`, `Function`,
     `Guardrail`, `Prompt`), which deliver the generative-AI objective, `AmazonBedrockGenerativeAI` being a
     console grouping with no API object;
   - **category 2**: `Workflows` (trigger: D28's last-rung fallback), `MLExperiments` and `MLflowApp` (the
     same capability twice, moved together; the tracking server's price measured first),
     `AmazonBedrockKnowledgeBase` (a vector store that bills while it exists) and `LakehouseAdmin` (an
     account-wide ingest-and-catalog one click from a project member; not Lake Formation's data lake
     administrator);
   - **category 3**: `EmrOnEc2`, `EmrOnEks`, `PartnerApps`, `QuickSight`, `ToolingLite`, and never
     `RedshiftServerless` and `LakehouseCatalog`.

   The Bedrock family is split across categories 1 and 2, so nothing may reason about "the Bedrock
   blueprints" as one thing. [`docs/SMUS.md`](../../SMUS.md) §Blueprint categories is the reference table.
6. **Dissolved 2026-08-26: the derived zone's per-project prefix shape** (2.6). D19 revised re-homed the
   zone onto the SMUS project path and removed `awsds-<env>-derived`, so the question's subject no longer
   exists; the number stays retired. The reading that dissolved it is 2.4's: the project path is the
   service's `<domain-id>/<project-id>/<scope>/` inside the projects bucket, and the project's enforced
   Athena workgroup writes there (finding B). The projects bucket thereby became a fourth designed
   destination: its `docs/GOVERNANCE.md` §Encryption row already existed, and an expiry (open question 25)
   and a place in Stage 11's Macie and data-event scope (its steps 1 and 5) were booked the same day. The
   in-code scope note that the derived zone's bucket carried was never written beside the projects bucket
   (`terraform-modules/sagemaker-prereqs/s3.tf`). Whether the project workgroup's output location is ours
   to re-point stayed open: the workgroup is blueprint-created, so a re-point inherits verification (vi)'s
   reconciliation question.

## Verifications — the answers this stage produced

*Answered here: i, ii, iv, v, vii's first half, x's 5.0 half, xviii and xx. Carried to
[6d](stage-06d-unified-studio-remainder.md) with their subjects re-cut: iii, vi, viii, ix, xi, xiv, xv, xvi,
xvii and xix; vii's closing choice went to [6c](stage-06c-networking-hub.md). Never answered: xii and
xiii.*

| # | Question, and the answer | Step |
|---|---|---|
| i | Does the `CreateDomain` carve-out admit Data Governance and deny an account outside `Data`, by wording? **Yes, measured 2026-08-21** (finding 1): created from Data Governance; refused for `awsds-policy-canary` *"with an explicit deny in a service control policy"*, naming the policy | 0.1, 0.2 |
| ii | Can the `aws-ia` module be consumed with no VPC in the domain account? **No; answered 2026-08-21.** The five domain resources are written directly (1.2); the reasoning's one copy is [`docs/plan/conventions.md`](../conventions.md) §6's `governance/` comment. The provider split stands: `aws` for the domain and IAM, `awscc` for the project profiles | 1.2 |
| iii | Does the blueprint configuration accept D9's two AZs, or does the ≥3-subnet recommendation bind? The configure-time half: accepted, 2026-08-21 (finding 11). The provisioning half went to 6d step 6.1 | 1.4 |
| iv | Is the account association console-only? **Yes; answered 2026-08-21.** `aws datazone` carries no association-shaped verb, and the association leaves a RAM trace (one `DataZone-EXTENDED_ACCESS-…-ORG-ONLY` share, auto-accepted, no invitation) readable through `ram get-resource-shares`, `ram list-resource-share-permissions` and `datazone list-domains`, which shows the shared domain by its owning ARN. There is no write path, so the state is a measured row in `backend.SMUS_ASSOCIATED` rather than a resource | 1.3 |
| v | Does the D13 boundary survive a blueprint reconciliation (INT-15)? **First reading 2026-08-22**: the boundary is on the provisioned role, injected by the service into the stack template as `ToolingUserRole`'s `PermissionsBoundary` (the conditional Bedrock roles too); the template's two conditional EMR roles carry none, AWS's template (`SUP-150`). **2026-08-26**: all three roles of the `Tooling` stack are bounded, found by the `AmazonDataZoneDomain` tag (`US-8`: `all 3 blueprint-provisioned role(s) bounded`). What remained was the survival-across-reconciliation half | 2.5 |
| vi | Which call makes the dev-env image selectable, does it survive reconciliation, and does the cross-account pull work (INT-01/INT-17)? Went to 6d step 2 | 5.1 |
| vii | Does the portal open with the tunnel down (INT-16's portal half), and does the domain-execution-role deny hold with the on-behalf carve-out intact? **First half answered 2026-08-22: it opens, and create, space and JupyterLab work identically on and off VPN** (1.7; `SUP-180`). The second half, fallback (i) against recorded acceptance, went to 6c; INT-16 is superseded by D39 | 1.7 |
| viii | Does a VPC-only space start on our endpoint set, and which entries of AWS's required list (the one copy: `docs/SMUS.md` §VpcOnly) do the flow logs show exercised? `s3` is (xix)'s. Went to 6d step 6.1 | 4.2 |
| ix | Under design B: does anything miss the AL2023 mirror path, and does `lakeformation` leave Stage 3's core list (its verification (ii))? Went to 6d step 3.7 | 5.3 |
| x | Does idle shutdown fire on the hand-built image? **The 5.0 half is answered, 2026-08-22**: the build-time assertion found `jupyter-activity-monitor-extension 0.3.2 pyhd8ed1ab_1 conda-forge` in the distribution, not installed over it. Whether the shutdown fires is 8.1's, a separate measurement (Lesson 5), answered at 6d step 5.1 | 5.0 ✔, 8.1 |
| xi | Does `down-studio-apps.py` delete every running app, and does the lifecycle diff hold? Went to 6d step 5.2 | 8.2, 8.4 |
| xii | Does the governance manager's `lakeformation:CreateLFTag` make it an "LF-Tag creator", and so able to grant data it is itself denied from reading (`DenyReadingTheRows`)? Open question 18: AWS gives `Grant with LF-Tag expressions` implicitly to "the data lake administrator and the LF-Tag creator", and never says whether a creator is a principal able to create tags or the creator of the tag in question. Settled only by attempting the grant in a governance-manager session. **Not answered**: that session was still owed on 2026-08-26 (the log) | 1, 2 |
| xiii | Can the governance-manager persona tag a dataset? Stage 5a pass 2's owed behavioural proof, a claim about the pair, the IAM statement and the Lake Formation `ASSOCIATE` grant (Lesson 28), needing (xii)'s session. **Not answered**, with (xii) | 1, 2 |
| xiv | Must the blueprint's manage-access role be a Lake Formation data lake administrator in each member account, or a grantor in the producer? If so, it goes into the one settings resource each side has (`consumer-data`'s `admins`, widened to a list by a module tag; `data-governance/data/`'s, whose `admins` row names this stage as its revision trigger), never a second `aws_lakeformation_data_lake_settings`, which replaces `admins`, `parameters` and both default blocks wholesale (INT-11). The enablement half is answered: enabling touches no `DataLakeSettings` (finding 10). The rest went to 6d step 6.1 | 1.4 |
| xv | Does a database or table the blueprint creates in a member account come out with no `IAMAllowedPrincipals` grant? The defaults act at creation time and clearing them later does not reach what exists (Lesson 27); the precondition, `DL-6` clear in both members, is measured since 2026-08-19. Went to 6d step 6.1 | 1.4, 3 |
| xvi | When the portal fulfils an approved subscription, is the Lake Formation grant it writes named-resource or an LF-Tag expression? An expression on `classification` alone would reach `layer=dropbox` (Lesson 29). Went to 6d step 6.1 | 1, 7.4 (Stage 5a) |
| xvii | Does `datazone:Get*` in `GovernanceManagerAccess` reach `GetEnvironmentCredentials`, and does vending hand back a principal `DenyReadingTheRows` never touches (open question 20)? The statement below it denies the sibling vending API, `lakeformation:GetDataAccess`, by name. An attempt, never a read. Went to 6d step 6.1 | 2.4, 2.5 |
| xviii | Where does the project S3 path land, which hand creates it, and under which key? **Answered 2026-08-26, read-only**: `s3://awsds-sandbox-smus-projects/<domain-id>/<project-id>/<scope>/` with two live scopes (`shared/`, `dev/`) and no per-person grain; the bucket is ours (Terraform, v0.3.2) and the tree inside it the service's; the key is `alias/awsds-sandbox-project`, the project CMK, with `BucketKeyEnabled` and SSE-C blocked, the exception `docs/GOVERNANCE.md` §Encryption names, confirmed by measurement. Findings A to C are at 2.4 | 2.4 |
| xix | Which `aws:SourceVpce` does an S3 call from a project subnet present, and do `trusted_vpce_ids` and the projects bucket's condition carry it? Flow logs cannot answer it, since gateway traffic crosses no ENI; the field is CloudTrail's `vpcEndpointId`. On 2026-08-27 the app plane's S3 object traffic was found to leave no management event, so the instrument is a management-classified call from a notebook, `GetBucketLocation` on the projects bucket (Stage 5a step 4e's choice). Went to 6d step 6.1 | 4.2 |
| xx | Does any blueprint regional parameter, or any `Tooling` parameter, accept the project CMK? **Answered 2026-08-22: `Tooling`'s `KmsKeyArn`.** It encrypts the projects bucket's contents and the blueprint-provisioned volumes, and the first provisioned role's `KmsKeyId` tag read it back; the no-consumer branch is closed | 1.4, 1.5, 2.4 |

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
