# Stage 6b — `Development` becomes `Staging`

| | |
|---|---|
| **Status** | **Done 2026-09-06**, every pass in one day ([log](../../log/log-stage-06b-development-becomes-staging.md)). The account is `Staging Account` in `Workloads`, with no SMUS surface, lake share, read-write persona or vending policy; `terraform-live/development/` is `staging/` on `awsds-staging-tfstate`, and `awsds-dev-tfstate` is destroyed. The VPC kept `10.50.0.0/16`, both `[P]` gateway-endpoint ids survived the folder rename, the state migration and the token flip, and Production's peering kept its `pcx-` id; `10.40.0.0/16` stays unallocated (6c step 0.2). Later stages reversed two outcomes: Stage 9 gave Staging a read share of the lake (D20, amended 2026-10-22), and the account is associated with the domain again since 2026-11-11, holding a deployment project (Stage 19 decision 6 (b)). Left to a later policy change: `development` is still an allowed `Environment` tag value (3.7) |
| **Prerequisites** | [6a](stage-06a-unified-studio.md) — what is unwound here was built there. 6c is not a prerequisite, but this stage ran first: see "Why this stage precedes 6c" below |
| **Consumes** | [D17](../decisions/D17-interactive-vs-runtime.md), [D18](../decisions/D18-data-scientist-access.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D22](../decisions/D22-data-governance-account.md), [D26](../decisions/D26-unified-studio.md), [D32](../decisions/D32-account-factory-sso-user.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | Nothing new crosses an account boundary. Retired: [INT-04](../integrations.md) (merged into INT-07), the Development halves of INT-01/02/12/15/17/18/19, INT-03's third consumer, and [INT-09](../integrations.md)'s premise (a Studio project cloning GitLab), whose peering 6c re-purposes |

*Read with [`docs/plan/conventions.md`](../conventions.md) (§6's slice tree) and
[`docs/plan/runbooks/terraform-changes.md`](../runbooks/terraform-changes.md): Recipe E (moving a slice
between folders) was written for this stage, Recipe F (a staged `awscc` destroy) was not needed, and
Recipe G (a whole-slice teardown) is step 1.7's form.*

---

## What this stage changed, and in which account

| Object | Where | Became |
|---|---|---|
| 11 blueprint configurations + 11 authorization grants | the member account, `development/sagemaker/` | destroyed while the account was still in `Interactive` (1.2) |
| The `engineering` project profile + its grant | `data-governance/governance/` | destroyed (1.1) |
| The SMUS account association | the domain, Data Governance | disassociated in the console (1.4) |
| The `DataScientistAccess` and `DevEnvStewardAccess` **assignments** | `identity/sso/` | `DataScientistStagingAccess` alone; the steward seat removed (2.1) |
| The lake share (2 TBAC triples, 2 resource links, 4 re-grants) | `data-governance/data/` + `development/data/` | revoked, then the consumer slice destroyed (2.3, 2.4) |
| `awsds-org-project-storage-vending` | `development/foundation/` | destroyed (2.2) |
| The account's name and OU | Organizations / Control Tower | `Staging Account`, OU `Workloads` (3.2, 3.4) |
| `terraform-live/development/` on `awsds-dev-tfstate` | the tree | `terraform-live/staging/` on `awsds-staging-tfstate` (pass 4) |

The stage did not touch the network (6c owns it), built none of Staging's runtime (Stage 9) and created no
data share.

## Why this stage precedes 6c

Run second, it would have cost two edits instead of one and put a rename inside a network cut-over:

- 6c writes the peering map once. `backend.py`'s map (6c step 3) was authored with `staging` already in
  it; the other order would have had 6b rewrite both sides of the same peering and the literal provider
  aliases a week later.
- `production/foundation/peers.tf` finds a peer by the tag `awsds-<env>-vpc`, which the token flip (4.4)
  renamed to `awsds-staging-vpc` before 6c authored the accepter side.
- 6b destroyed the slices 6c would otherwise have reasoned about: `sagemaker/`, `data/` and the
  Interactive surface behind them.

The one object the two stages share is the `Development ↔ Production` peering; this stage touched no route
table, and 6c re-cut the peering.

---

## Steps

### 0. Measure what the account holds before anything is removed

- **0.1** `./aws/studio.py`, 2026-09-05: no project and no SageMaker AI domain in the member, so pass 1
  needed no project delete.
- **0.2** `./aws/datalake.py`, 2026-09-05: the member had no service-appointed Lake Formation admin, unlike
  Sandbox, so `OQ 24` did not reach the conversion.
- **0.3** `./aws/list-identities.py`, 2026-09-05: no direct `AWSAdministratorAccess` assignment (1b step
  5.1's removal holding), the negative baseline for 3.6.
- **0.4** `./aws/rename-check.py`, the stage's instrument, read the BEFORE verdict on 2026-09-05,
  `0 check(s) FAILED`.
- **0.5** The organization's two switches, read with the instruments that already read them (Lesson 33).
  - **0.5a** `account.amazonaws.com` trusted access, `./aws/org-trusted-access-services.py` section 1 as
    `awsds-infra-identity`: absent on 2026-09-05, so step 3.1 ran. It is the prerequisite for
    `put-account-name --account-id`, which is how Management renames a member (3.2).
  - **0.5b** Account auto-enrollment, `./aws/cloudshell/management-landing-zone-drift.sh` section 2,
    CloudShell in Management as `AWS Control Tower Admin` / `AWSAdministratorAccess`:
    `remediationTypes: INHERITANCE_DRIFT` on 2026-09-06, so auto-enrollment is on (`INV-17`). With it on,
    an Organizations move no longer leaves the source OU's Config-rule controls attached, but
    auto-enrollment neither updates the Account Factory provisioned product nor prevents
    `Moved member account` drift between two OUs that differ, as `Interactive` and `Workloads` do, so
    Control Tower's *Update account* stayed the supported path (3.4; the feature's limits are in
    [`docs/REFERENCES.md`](../../REFERENCES.md), "Control Tower account auto-enrollment").
- **0.6** The readings are the log's 2026-09-05 entry.

### 1. Unwind the SMUS surface inside `Interactive`

The pass ran while the account was still in `Interactive`, the only window in which the deletes were
permitted. `Workloads` denied `datazone:*` to every principal (`awsds-org-scp-ou-workloads`,
`DenyDataZoneEntirely`; Stage 19 decision 13 (b) later excepted three principal patterns), and only the
member can delete its blueprint configurations, so an account moved with a configuration attached could
never delete it, and an incomplete configuration pins its dependents in both directions (Lesson 39). The
recovery would have been a temporary OU move back. The order reverses 6a's build — profile,
configurations, association, vocabulary — with a read-back after each, because an error and an empty list
are different outcomes.

- **1.1** The `engineering` project profile and its `CREATE_PROJECT_FROM_PROJECT_PROFILE` grant left
  `data-governance/governance/` with the `development` row of `local.member_account_ids`,
  `data.aws_caller_identity.development` and the `aws.development` provider alias; applied as
  `awsds-infra-data` 2026-09-06, `2 to destroy`. `studio.py` fails if `engineering` returns
  (`RETIRED_PROFILE_NAMES`).
- **1.2** The eleven blueprint configurations and their eleven grants were destroyed in
  `development/sagemaker/` as `awsds-infra-dev` on 2026-09-06: `1 to change, 22 to destroy` in one plan, so
  Recipe F was not needed (verification 1). The flag that does it, `blueprints_enabled`, is generated as
  `account in SMUS_ASSOCIATED` into the git-ignored tfvars, which `slices.py`'s `prepare()` regenerates
  before every `init`, so a hand edit is overwritten and the edit is 1.6's. The one change is the project
  CMK's inline policy: with the flag false the slice nulls the domain inputs, and `sagemaker-prereqs`'
  `kms.tf` drops the domain execution role from `AllowKmsKeyUsageForSageMakerDomain` and every statement
  gated on `var.domain_id`.
- **1.3** The member read back 2026-09-06: `list-environment-blueprint-configurations` returned 0 items,
  succeeding while the association stood. `list-policy-grants` on a grant's entity
  (`ENVIRONMENT_BLUEPRINT_CONFIGURATION`, identified `<account>:<blueprintId>`) cannot return empty once
  the configuration is gone: it raises
  `ValidationException: Environment Blueprint Configuration with id: … does not exist in account: …`, and
  that error is the call's success.
- **1.4** The user disassociated the account in the console on 2026-09-06, signed in as the Infrastructure
  User, account Data Governance, permission set `InfrastructureAccess`, the identity that made the
  association ([6a's log](../../log/log-stage-06a-unified-studio.md), 2026-08-21): *SageMaker Unified
  Studio → domain `awsds-studio` → Account associations*, or the **Amazon DataZone** console → *View
  Domains → `awsds-studio` → Account Associations*; select the member → **Disassociate**, typing
  `disassociate`. `GovernanceManagerAccess` cannot: its `datazone` actions are subscription-shaped. No
  DataZone API call does it (`SUP-349` reads the console's association as one RAM call), and AWS names no
  prerequisite for it, which is why the configurations went first.
- **1.5** Read back 2026-09-06: `list-environment-blueprint-configurations` from the member raises
  `UnauthorizedException: Unauthorized` (verification 2, `SUP-152`), and RAM holds no DataZone share.
- **1.6** The vocabulary edit, taken at 1.2: `development` left both `SMUS_MEMBERS` and `SMUS_ASSOCIATED`
  in `scripts/tfhygiene/backend.py` in one commit, and `data-governance/governance/` re-planned
  `No changes`. `profiles_enabled` is `set(SMUS_MEMBERS) <= set(SMUS_ASSOCIATED)`, so shrinking one list
  alone flips it false and destroys `experimentation` too. `PERSONA_VENDING_ACCOUNTS`, derived as
  `list(SMUS_MEMBERS)`, would have dropped the vending policy's tfvar while `DataScientistAccess` was still
  assigned, leaving a destroy blocked by `prevent_destroy` for a pass, so it held the literal
  `["sandbox", "development"]` until 2.2 restored the derivation; `SMUS_ASSOCIATED` disagreed with AWS
  until 1.4. `backend.py`'s comments carry both windows for the next account to leave.
- **1.7** The rest of `development/sagemaker/` was destroyed 2026-09-06, `14 destroyed`, every line a
  delete, its projects bucket holding no version and no delete marker. The bucket comes from
  `terraform-modules/s3-bucket`, which hard-codes `prevent_destroy`, so the module call was removed rather
  than a flag lifted. The runbook's two-commit rule did not survive the gates: with the call gone, the
  slice's remaining data sources and variable fail tflint's `terraform_unused_declarations`, so a
  whole-slice teardown applies from the working tree and commits the end state, the folder and its
  `layers.py` row deleted (Recipe G).
- **1.8** `./aws/studio.py` closed pass 1 on 2026-09-06, `0 check(s) FAILED`.

### 2. Make the account read-only

D18 makes Staging read-only and D20 kept it off the lake share; the account held the opposite of both. Two
orders mattered: an assignment goes before the customer-managed policy it references by name, and the
share is revoked from the producer side before the consumer slice is destroyed.

- **2.1** In `terraform-live/identity/sso/locals.tf` the assignment `data-scientist@development` kept its
  key and its `account` field and changed only `set` to `data_scientist_staging`
  (`DataScientistStagingAccess`: `DenyEveryWrite`, no `athena:` action); `dev-env-steward@development` was
  deleted. Applied as `awsds-infra-identity` 2026-09-06, `1 added, 0 changed, 2 destroyed`: the
  permission-set change replaces the assignment, and the unchanged key keeps its address; the keys moved at
  4.6 behind `moved {}` blocks. The steward seat left for D14's reason: the images it curates live in
  Production's ECR, and Staging has no registry to steward.
- **2.2** `awsds-org-project-storage-vending` left `development/foundation/` in two commits on 2026-09-06:
  the first lifted `prevent_destroy` and planned `No changes`; the second removed the resource, its
  variable and 1.6's literal together and applied `1 destroyed`. The variable is `nullable = false` with no
  default, so a configuration that declares the resource while the tfvar is no longer emitted does not load
  (*no value for required variable*).
- **2.3** `development` left `consumer_accounts` and `writer_role_patterns` in
  `terraform-live/data-governance/data/`; applied as `awsds-infra-data` 2026-09-06,
  `0 added, 6 changed, 2 destroyed`. The two destroyed are the TBAC triples
  (`share_databases["development"]`, `share_tables["development"]`). The six changed are the five lake
  bucket policies and the data CMK's key policy: `local.consumer_vpce_ids` iterates the consumer remote
  states, so the account's root principal and its S3 gateway endpoint left `local.trusted_vpce_ids`,
  INT-05's `aws:SourceVpce` allow-list. The grant-register rows in `docs/AWS_STATE.md` are annotated
  **REVOKED 2026-09-06**, never deleted.
- **2.4** `terraform-live/development/data/` was destroyed 2026-09-06, `5 destroyed`: the two
  resource-link databases, the account's `aws_lakeformation_data_lake_settings`, and the data CMK with its
  alias `alias/awsds-dev-data`; Stage 9 created Staging's CMK under its own name. The slice stopped loading
  once 2.3 stopped emitting its `lake` variable (`nullable = false`, no default), so its configuration was
  stripped as at 1.7; `data.tf`'s `one()` over `AWSReservedSSO_DataScientistAccess_*` would not have
  stopped it, since `one()` returns null on an empty collection. The four re-grants went with the resource
  links and the share, with no separate revocation and no orphan (`list-permissions` read 0). The settings'
  destroy reset the account from version 4 to AWS's defaults, `CROSS_ACCOUNT_VERSION=1` and no
  administrator (`SUP-316`).
- **2.5** On 2026-09-06 `./aws/datalake.py` read `0 check(s) FAILED`, and `./aws/rename-check.py` read
  `RC-5` and `RC-6` `pass`, leaving `RC-1` and `RC-2` to pass 3.

### 3. Rename the account and move the OU

`identity/sso/locals.tf` resolves the account by its exact name behind a precondition that fails the
plan, and `aws/import-ids.py` maps the same string, so the rename and the code edit ran in one sitting.

- **3.1** The user enabled trusted access for Account Management on 2026-09-06, CloudShell in Management
  as `AWS Control Tower Admin` / `AWSAdministratorAccess`; success prints nothing:

  ```bash
  aws organizations enable-aws-service-access --service-principal account.amazonaws.com
  ```

  It is the prerequisite for the Account Management API's `--account-id` against a member
  ([`docs/REFERENCES.md`](../../REFERENCES.md), "Account Management: trusted access and `PutAccountName`").
  `INV-09` records it, with no delegation.
- **3.2** The user renamed the account to `Staging Account` on 2026-09-06, and changed its root e-mail to
  a `staging` address in the same sitting. The rename, from Management (*Organizations → AWS accounts →
  the member → Actions → Update account name*) or:

  ```bash
  aws account put-account-name --account-id <the account> --account-name "Staging Account"
  ```

  The call's permission and name constraints are in the same `docs/REFERENCES.md` entry. The ` Account`
  suffix is the vended-name pattern the SSO slice resolves. `RC-1` read the new name by exact match
  against the `ACTIVE` roster the same day, with no propagation delay (`SUP-031`).
- **3.3** The two name-keyed sites changed their values and kept their keys: `development = "Staging Account"`
  in `terraform-live/identity/sso/locals.tf`, and the `aws/import-ids.py` row, whose key is the AWS name and
  whose value the folder. `identity/sso/` re-planned `No changes` as `awsds-infra-identity`.
- **3.4** The user moved the account to `Workloads` on 2026-09-06, "via console AWS". The supported path
  for an Account Factory account is Control Tower's *Update account* with the registered OU `Workloads` (or
  the Service Catalog update of the provisioned product with `ManagedOrganizationalUnit = Workloads`),
  never `aws organizations move-account`, which leaves the provisioned product on the old OU under the old
  name and raises `Moved member account` drift (`ACCOUNT_MOVED_BETWEEN_OUS`) between OUs that differ, and
  auto-enrollment (0.5b) clears neither. The account read back in `Workloads` the same day. Which console
  the user took cannot be read outside Management, which holds no CLI profile; 3.5's *Update account* ran
  either way.
- **3.5** The user ran Control Tower *Update account* on 2026-09-06. `Display Name` and `Account Email`
  are read-only there and still hold `Development Account` and the old root address, so the provisioned
  product disagrees with Organizations on both fields permanently, the treatment D32 gives the direct
  assignment (decision 1, `SUP-032`). The editable fields, OU and access configuration, already held the
  right values; the update ran anyway, as the supported reconciliation that clears any `Moved member
  account` drift and the controlled way to fire the event Stage 1b verification (vi) waited on.
- **3.6** `./aws/list-identities.py` §5.2 read no direct `USER` assignment on the morning of 2026-09-06,
  before any account update had run (Lesson 13: that reading cannot tell a trigger that produced nothing
  from one that never fired). After 3.5 it read the row `AWSAdministratorAccess` → the infrastructure user
  `(USER)`, closing Stage 1b verification (vi) in the affirmative: a Control Tower account update
  re-asserts the direct Account Factory assignment (`SUP-032`). It is recorded as permanent in `D32` and
  `docs/AWS_STATE.md` and never deleted again; its absence on the other vended accounts is not a control,
  and no gate may assume it.
- **3.7** The battery follows the account: the token is `staging` in `scp-battery.py`'s `PROFILES` (a
  missing token stops the run) and in `probes.py` (every probe's second argument), and the full battery
  read `89 as expected, 0 unexpected, 10 not measured` on 2026-09-06. The move cost the account
  `DenyClassicNotebookInstances`, absorbed by `DenyInteractiveSageMakerSurface`, which denies the same two
  actions, and gained that Sid and `DenyDataZoneEntirely`; it kept `DenyAthenaSparkStartSession` because
  3.8 ran first. The battery's Interactive sample is `sandbox1`, an inherited one since nothing sits
  directly in `Interactive`, and no weaker, since an SCP only denies and `Sandboxes` carries no document of
  its own. `development` stays an allowed value in `awsds-org-tag-policy` though nothing carries it:
  removing one is a policy change with its own `POLICIES.md` row and battery run, not this stage's.
- **3.8** `DenyAthenaSparkStartSession` joined `awsds-org-scp-ou-workloads`, applied as
  `awsds-infra-identity` 2026-09-06 before the OU move, so the account never spent a moment in `Workloads`
  without the deny it had in `Interactive`. The Sid is copied verbatim from the `Interactive` document
  (Lesson 33): `athena:StartSession`, `athena:UpdateSession` and `athena:StartCalculationExecution` on
  `arn:aws:athena:*:*:workgroup/*`. The reason is the SMUS network-isolation guide, *"Amazon Athena for
  Apache Spark does not currently support Amazon VPC"*: a Workload account that can start a session has an
  unproxied path out of the account that holds deploy credentials. `EXC-03`'s Athena contrast moved from
  Production, which now inherits the deny, to `Policy Canary` (`Policy Test` carries no project SCP). SQL
  stays open: Stage 6 step 1.6's `athena:StartQueryExecution` probe, the battery's watch on D13's query
  path, still read *"STILL WORKS"* on 2026-09-06.

### 4. Migrate the tree from `development/` to `staging/`

The folder name is the Terraform state key and the token is every physical name, so Recipe E migrates
first, proves it with an empty plan, and only then flips the token.

- **4.1** `CIDRS` in `scripts/tfhygiene/backend.py` is keyed by account folder. `CIDRS["staging"]` became
  `10.50.0.0/16` in 4.3's `git mv` commit, because the tfvars are generated from the folder key and a
  `staging/` folder reading the old `10.40` would have planned a VPC replacement. The `development` row
  left in 4.5's commit: `production/foundation/peers.tf` read `var.peers["development"]` by literal (Recipe E
  step 8, applied to the one table another account reads). The account keeps `10.50` because a VPC CIDR is
  immutable and a replacement rebuilds every subnet, route table, endpoint and the peering;
  `10.40.0.0/16` stays unallocated (6c step 0.2).
- **4.2** `terraform-live/staging/bootstrap/` created `awsds-staging-tfstate` and
  `alias/awsds-staging-tfstate` (`8 to add`, the user's apply, 2026-09-06), then phase 2 of the bootstrap
  pattern: backend uncommented, `init -migrate-state` into the new bucket, re-plan `No changes`.
  `./scripts/check-bootstrap-parity.py` compares a bootstrap slice with its comment markers stripped, so
  prose added inside the commented backend block reads as divergence; it tolerates the commented and the
  live form only.
- **4.3** `foundation/` moved by Recipe E on 2026-09-06. Its baseline (`init` on the old backend, plan
  `No changes`) was taken before the move, so a non-empty plan afterwards could only be the migration; then
  came the `git mv` of `foundation/`, `egress/` and `probes/`, `init -migrate-state`, and the gate,
  `No changes` with the same gateway-endpoint ids. Only `gen-backend-hcl.py` ran: the untracked
  `terraform.auto.tfvars` moved with the folder still reading `env = "dev"`, and `./scripts/slices.py`
  cannot run this step because its `prepare()` regenerates the tfvars, which is the token flip. The `[E]`
  slices `egress/` and `probes/` hold no resources between sittings (D11) but were migrated too, with no
  plan gate: an empty state still has a lineage, and their `.terraform/` pointed at the bucket 4.7
  destroys.
- **4.4** The token flip, `env = "staging"` and `environment_tag = "staging"`, planned
  `8 to add, 16 to change, 8 to destroy` and was applied by the user 2026-09-06. The VPC, its six subnets,
  both `[P]` gateway endpoints, the four route tables, the IGW and the peering requester changed tags in
  place and kept their ids (INT-05's anchors). The eight replacements are one class, every resource whose
  name is built from the env token plus whatever binds them: four security groups, the flow-log log group,
  the flow-log IAM role (`awsds-dev-vpc-flow-logs`), its inline policy and the flow log. Re-plan
  `No changes`, both gateway-endpoint outputs byte-identical to the baseline.
- **4.5** `development` was a `for_each` key in `production/foundation/peers.tf`, so the rename was an
  address change: without `moved {}` blocks the plan destroys and re-creates the accepter and its Route 53
  authorizations (Recipe E step 5b). Five blocks moved eight addresses: the accepter's literal key, the two
  authorization keys (`prod.development`, `pages.development`), and `aws_route53_zone_association.development`
  and `aws_route.development_forward`, whose names carry the token while their keys do not.
  `aws_route.return` is the deliberate exception: its keys embed `[P]` subnet ids
  (`"<route-table>|development-private-<subnet-id>"`), which the file's header forbids pasting (Lesson 3),
  so its routes were re-created with unchanged destinations. Applied 2026-09-06,
  `4 added, 1 changed, 4 destroyed`, the change the accepter's tag; `describe-vpc-peering-connections` read
  the same `pcx-` id, `active`. Provider aliases cannot be iterated, so the hand-written ones moved in one
  commit with the `backend.py` lists (Lesson 14); `production/registry/`'s alias reaches the same account
  and planned `No changes`.
- **4.6** `identity/sso/moved.tf` holds three `moved {}` blocks: the assignment keys
  `data-scientist@development` → `data-scientist-staging@staging` and `deployment-manager@development` →
  `deployment-manager@staging`, and `aws_ssoadmin_account_assignment.infrastructure["development"]` →
  `["staging"]`, moved by the `accounts` map key because that resource `for_each`es over `local.accounts`.
  Without the third, the plan read `1 to add, 0 to change, 1 to destroy`, revoking and re-granting
  `InfrastructureAccess`, the assignment the apply runs through. Applied 2026-09-06, re-plan `No changes`.
- **4.7** `awsds-dev-tfstate` and `alias/awsds-dev-tfstate` were destroyed 2026-09-06, the user running the
  destroy; `terraform-live/development/` was deleted and every `development` vocabulary row left in one
  commit. Object Lock read off (`ObjectLockConfigurationNotFoundError`), the one property that would have
  made the step unexecutable. Before deleting, `development/sagemaker`'s state read
  `serial 11 | resources: 2`: both entries `mode: data`, `terraform_remote_state` reads, which an apply
  re-reads rather than destroys, so nothing was orphaned and 1.7's record stands. The step departed from
  Recipe E step 7 three ways:
  - The state left the bucket by returning `development/bootstrap/` to local state, phase 1 of the bootstrap
    pattern in reverse, since a slice being destroyed has no destination that outlives it.
  - `force_destroy` emptied the versioned bucket as a reviewable line in the diff, in place of
    `delete-objects` calls by hand.
  - The two-commit shape failed `check-bootstrap-parity.py` both ways: a bootstrap slice with
    `prevent_destroy` lifted is no longer a copy, and one dropped from the check's lists is an unknown
    folder. The teardown committed its end state, as 1.7's did.
- **4.8** `scripts/check-bootstrap-parity.py` requires `staging` since the `git mv` commit.

### 5. Close the stage: instruments, vocabularies and documents

A role change is the trigger to re-read every instrument in the same sitting (Lesson 31); each was
re-scoped at the pass that broke it rather than here, since a check red for four passes is one nobody reads
on the fifth (Lesson 50).

- **5.0** The user renamed `awsds-infra-dev` to `awsds-infra-staging` in `~/.aws/config`, the name the
  scripts carry as a literal (`git grep -n awsds-infra-staging -- aws scripts`). The file's section
  headers, read 2026-12-03, hold `awsds-ctadmin-orgfull-staging` and neither `awsds-ctadmin-orgfull-dev`
  nor `awsds-scientist-dev`, whose `DataScientistAccess` left the account at 2.1.
- **5.1** Every instrument naming the account was re-scoped by 2026-09-06. `networking.py`'s
  `NT-3`/`NT-5`/`NT-6` assert that nothing routes or peers into `10.40.0.0/16` (`UNALLOCATED_CIDR`).
  - **The refused instruction.** The step said to remove the Staging slice from `dns-allowlist.py`, since a
    headless target resolves whatever its pipeline resolves. `terraform-live/staging/egress/main.tf` still
    declared `dns_firewall = true` with an allow-list, so dropping the row would have left a list nothing
    reads (Lesson 31): the row was retargeted and the question went to 6c (its step 5.6a).
  - **`DT-8`**, `deploytargets.py`: on 2026-09-06 its D20 half passed and its mirror half read
    *"DIVERGES (missing 1, extra 0)"* against a mirror Stage 9 had not built, so nothing had drifted
    (Lesson 13). Since Stage 9 decision 3 it checks that Staging reads the lake through its share and
    writes none of it.
- **5.2** `./aws/rename-check.py` printed the AFTER verdict on 2026-09-06, `0 check(s) FAILED`, with no
  MIXED verdict at any point in the stage.
- **5.3** The documents that stated the account as a fact were revised on 2026-09-06. `README.md`'s
  reference-architecture summaries still name a development account on purpose: they say what AWS's
  samples say.
- **5.4** The log holds the console acts of passes 1, 3 and 4 with their read-backs, each act's hand
  named.

---

## Decisions due while executing

1. **Whether the provisioned product's `AccountName` follows the out-of-band rename** (3.5). It does not:
   on 2026-09-06 *Update account* rendered `Display Name` and `Account Email` read-only, so the divergence
   is recorded as permanent (`SUP-032`); the code reads Organizations, not Service Catalog.
2. **Whether `athena:UpdateSession` stays in the new Sid** (3.8). Yes, applied 2026-09-06: AWS's own
   example carries it and the deny costs nothing, though the action is in no Athena API model (`SUP-119`).

## Verifications to answer while executing

1. Does a blueprint configuration with an attached grant destroy in one plan, or does it need Recipe F?
   **Answered 2026-09-06 (1.2): one plan, one apply.** The provider destroys each grant before its
   configuration, and Recipe F stays unexercised.
2. Does `list-environment-blueprint-configurations` fail rather than return empty after disassociation?
   **Answered 2026-09-06 (1.5): it fails, `UnauthorizedException: Unauthorized`**, naming no policy
   (`SUP-152`).
3. Does the OU move through Control Tower re-baseline the account by itself, or does it depend on account
   auto-enrollment? (0.5 + 3.4.) **Unanswerable, 2026-09-06**: auto-enrollment is on, so both paths
   re-baseline, and producing the failing case would take an `update-landing-zone`, a write nobody takes as
   a measurement (Lesson 22). What stayed measurable was answered: the account carries the `Workloads`
   SCPs (3.7), and the provisioned product's parameters do not follow (3.5).
4. Does the direct `AWSAdministratorAccess` assignment return after the account update? (3.6, D32.)
   **Answered 2026-09-06: yes.** Absent on 2026-09-05 and that morning, it was back after 3.5's *Update
   account*, closing Stage 1b verification (vi) in the affirmative (`SUP-032`).

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
