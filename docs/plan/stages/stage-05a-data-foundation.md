# Stage 5a — Data foundation

| | |
|---|---|
| **Status** | **Done 2026-08-20**; passes 0 to 4e and 6 ran 2026-08-18/20 ([log](../../log/log-stage-05a-data-foundation.md)). It left the governed lake in Data Governance (`data-governance/data/`: one data CMK, the four lake buckets and the drop-box, the Glue databases `raw`, `curated` and `dropbox`, `curated.sample_trades` with 12 synthetic rows, the maintenance role with two unscheduled crawlers, Glue automatic compaction, Lake Formation enforcing with `InfrastructureAccess` its only administrator); LF-TBAC read shares to Sandbox and Development, received by the `consumer-data` module; the drop-box write's identity half in `DataScientistAccess`; `athena:StartQueryExecution` in `DenyUserCompute`; and Security Hub CSPM organization-wide by central configuration from Audit. Since then D19's revision destroyed the consumers' workgroups and derived buckets (2026-08-26/27), Stage 6b destroyed `development/data/` (2026-09-06), Stage 9 delivered the write share and the drop-box pickup, and the FSBP standard is paused since 2026-10-09 (`EXC-14`). Owed: 13.3's triage, when the standard returns ([`security-hub.md`](../runbooks/security-hub.md) §R), and the crawlers' demander, open question 19, with verification (iv). The NFS requirement left `objectives.md` on 2026-08-17 with [D24](../decisions/D24-shared-filesystem.md), retiring pass 5, steps 10-12 and verification (vii). The lifecycle diff of `./aws/datalake.py` across `make down`/`make up` never ran; the three slices are `[P]` (`scripts/tfhygiene/layers.py`), outside `make down` |
| **Prerequisites** | Stage 3, the `[P]` gateway-endpoint ids its `foundation/` slices export (INT-05) and the `data-perimeter` shapes of its step 9. Stage 4, the WireGuard Elastic IP, the bucket policy's address branch until Stage 6g removed it. Stage 1d step 11: org-wide RAM sharing, and the LF cross-account version read `4` |
| **Consumes** | [D6](../decisions/D06-dlp-approach.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D18](../decisions/D18-data-scientist-access.md), [D19](../decisions/D19-derived-zone.md), [D22](../decisions/D22-data-governance-account.md), [D25](../decisions/D25-drop-box-consumer.md), [D26](../decisions/D26-unified-studio.md), [D27](../decisions/D27-catalog-maintenance.md), [D31](../decisions/D31-approver-read.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | [INT-03](../integrations.md) (the two read shares; the write share is Stage 9's), [INT-05](../integrations.md), [INT-11](../integrations.md) (its remaining half: the version defence and the first grant against the RCP), [INT-10](../integrations.md) in part (the writer and maintenance statements; the Production pickup is Stage 9's) |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).
The lake's model (accounts, buckets, encryption, the LF-Tag ontology, the grants, the drop-box, the derived
zone) is [`docs/GOVERNANCE.md`](../../GOVERNANCE.md); the slices' indexes are
[`terraform-live/data-governance/data/README.md`](../../../terraform-live/data-governance/data/README.md)
and [`terraform-modules/consumer-data/README.md`](../../../terraform-modules/consumer-data/README.md).*

The stage builds where data lives and how it is catalogued: the substrate the domain, the portal and the
pipelines sit on.

**The consumer side is per business unit (D35).** Sandbox multiplies, so the share list is N + 2 in general
(INT-03), the bucket policy's endpoint list is a map keyed by consumer (`var.consumers` in
`data-governance/data/`), and `sandbox/data/` is a call to the `consumer-data` module that a second
unit's slice would repeat. A literal written for unit 1 is a rewrite at unit 2.

## What this stage builds, and in which accounts

The governed lake is built in the Data Governance account, not in Sandbox (D22). The environment accounts
get its consumer side, which proved the sharing shape before Stage 9 repeated it for Production.

| Where | What | Layer |
|---|---|---|
| `data-governance/data/` | the account data CMK, the four lake buckets and the drop-box, the Glue catalog, the crawlers and the maintenance role, Iceberg, Lake Formation (settings, registrations, LF-Tags), the cross-account shares | `[P]` |
| `sandbox/data/`, `development/data/`, one module (`consumer-data`) | the account's `DataLakeSettings`, the resource links and their local re-grants, the account's data CMK (`alias/awsds-<env>-data`); until 2026-08-26/27 also the enforced Athena workgroup and the derived-zone bucket | `[P]` |
| `identity/sso/` (pass 4c) | the drop-box write's identity half and its KMS pair; the Athena and derived-zone families it also carried left on 2026-08-26 (D19 revised) | `[P]` |
| Management and Audit, by hand | Security Hub CSPM delegated administration and central configuration (step 13) | — (no slice, no profile) |

The drop-box asymmetry (three principals, three statements, nobody holding two) is `GOVERNANCE.md`
§Drop-box, and the accounts diagram is its §Accounts.

## Passes

Pass 4 follows pass 3, because a resource link to a share that does not exist resolves nothing, and pass 3
follows pass 1's step 5. Pass 6 ran last so its first standards report covered a lake that exists.

| Pass | Steps | What | Slice · applied as | Result |
|---|---|---|---|---|
| **0** | 2, 5.4's first reading | the classification scheme on paper; the INT-11 before-reading | — | 2026-08-18: decisions 1-6 taken |
| **1** | 1, 3, 4, 5 | the lake: keys, buckets, policies, drop-box; catalog, maintenance role, crawlers; Iceberg; Lake Formation | `data-governance/data/` · `awsds-infra-data` | 2026-08-18, `58 to add`, applied in two steps (5.2) |
| **2** | 6 | D13 made real: the governance manager's own grants, the grain map, the `identity/sso/` reading | idem | 2026-08-19, `9 added`. Whether the persona can tag went to [Stage 6](stage-06a-unified-studio.md) verification (xiii) |
| **3** | 7 | the read shares and the INT-11 after-reading | `data-governance/data/` (`shares.tf`) + RAM · idem | 2026-08-19, `4 added`, with two corrections to the decided form (7.2) |
| **4a/4b** | 8, 9 | `consumer-data` v0.1.0 applied in each consumer | `sandbox/data/`, `development/data/` · `awsds-infra-sandbox-1`, `awsds-infra-dev` | 2026-08-19, Recipe D per account; `DL-5` and `DL-6` extended to every account |
| **4c** | 6.2, 9.2 | the persona's identity-side grants | `identity/sso/` · `awsds-infra-identity` | 2026-08-19, seven statements in `DataScientistAccess`, their ARNs read from the lake's and the consumers' state (`backend.py`'s `lake` and `data_consumers`), never wildcarded |
| **4d** | 1.4, 3.3, 8 | the behavioural proofs as the persona, tunnel up: groups A (Sandbox) and B (Development) | `identity/sso/` | 2026-08-19/20. `DenyControlPlaneOffVpn`'s single `aws:SourceIp` test refused every direct S3 call over the tunnel, whose S3 traffic leaves through a gateway endpoint (`SUP-042`); its `aws:SourceVpce` amendment (`0 to add, 6 to change`, 2026-08-20) unmasked the drop-box asymmetry and D13's implicit deny. Stage 6g removed the statement on 2026-09-17 (D39) |
| **4e** | 4.3 | `athena:StartQueryExecution` into `DenyUserCompute` | `identity/org-policies/`, Recipe A | 2026-08-20 |
| **5** | 10-12 | the shared EFS | — | removed 2026-08-17 with the NFS requirement |
| **6** | 13 | Security Hub org-wide | by hand: Management, then Audit, as `AWS Control Tower Admin` | 2026-08-20 |

---

## Steps

### `data-governance/data/` — layer `[P]`; the KMS CMKs it uses live in the same account

#### 1. Keys, buckets, the perimeter policy, the drop-box

**1.1 — One data CMK, `alias/awsds-data-data`**, under every lake bucket, with S3 Bucket Keys on: without
them a data environment issues a KMS request per object operation (`docs/plan/cost-model.md`). Applied
2026-08-18. The per-domain aliases first planned were never applied (decision 2; `GOVERNANCE.md`
§Encryption).

**1.2 — The four lake buckets**, `awsds-data-raw`, `awsds-data-curated`, `awsds-data-artifacts` and
`awsds-data-logs`, from the `s3-bucket` module: versioning, SSE-KMS, lifecycle rules, `prevent_destroy`,
public access blocked. The drop-box (1.4) is the fifth.

> Every bucket in this account is undeletable while `awsds-org-scp-ou-data` is attached to the `Data` OU:
> `DenyLakeDeletionAndDeregistration` denies `s3:DeleteBucket` with no principal carve-out,
> `InfrastructureAccess` included, so a `terraform destroy` of anything here stops at the first bucket with
> an `AccessDenied` naming the OU policy. To delete a bucket: detach the policy from the `Data` OU, delete,
> re-attach, and re-run phase 4 of [`scp-battery.md`](../runbooks/scp-battery.md); the re-attach is done
> only when the probes have run again. Buckets here are named as if permanent.

**1.3 — The bucket policy: one deny, `DenyOutsideTrustedNetworks`, with legitimate branches**, the
resource-side half of the trusted-networks axis (`docs/plan/architecture.md` §4.2), in the
`data-perimeter-policy-examples` shape:

| Branch | Who it admits | Why |
|---|---|---|
| `aws:SourceVpce` ∈ the consumers' gateway endpoints | callers inside the consumer VPCs | the `[P]` ids from each consumer's `foundation/` outputs, never the `[E]` interface endpoints, which change id on every `make up` (Lesson 3, INT-05) |
| `aws:SourceIp` = the WireGuard Elastic IPs | the laptop over the tunnel (D18) | removed at Stage 6g step 2.1 on 2026-09-17: no branch names an address (D39) |
| `aws:PrincipalAccount` = Data Governance | the account's own principals | a Glue crawler, optimizer or statistics run executes in the Glue service with no VPC and no address; chosen over naming the maintenance role alone, so the account's administrator keeps its console path to the lake (`buckets.tf`) |

The deny carries the `aws:ViaAWSService` carve-out, or it refuses Athena and Lake Formation vended access,
the path D13 forces every tabular read through. `DenyStalePresignedUrls` caps `s3:signatureAge` at 15
minutes, the preventive counterpart of Stage 11's presigned-URL detection. `buckets.tf` holds the current
form. A negative probe runs as another account's principal, because the `aws:PrincipalAccount` branch
admits the lake's own: on 2026-08-19 Sandbox's `InfrastructureAccess` was refused `GetObject` on
`awsds-data-curated` off the tunnel by an explicit deny in the bucket policy, and on the tunnel implicitly
(*"because no resource-based policy allows"*).

**1.4 — The ingestion drop-box (D18, D25, D27)**: its own bucket, `awsds-data-dropbox` (decision 3), and
three statements for three principals, nobody holding two:

1. the writer, `AllowInteractiveWriterPutOnly`: the consumer accounts' persona roles, `PutObject` on dated
   prefixes, no read, no list, no delete;
2. the reader-deleter: the Production job execution role, `GetObject` and `ListBucket` on the dated
   prefixes and `DeleteObject`, since a letterbox nobody empties fills up (D25, INT-10). It names
   `awsds-prod-job-exec`, the exact name Stage 9 step 3 contracts, written before the role existed;
3. the reader: the maintenance role (D27), `GetObject` and `ListBucket` on the same prefixes, so the
   drop-box crawler can infer a schema.

The writer and the pickup are cross-account, so each needs a statement on the lake data key's policy,
`AllowDropBoxWritersViaS3` (`GenerateDataKey` for the SSE-KMS `PutObject`, `Decrypt` for a multipart
upload) and `AllowProductionPickupDecryptViaS3`, mirrored by an identity-side allow in its own account
(pass 4c's `UseLakeDataKeyViaS3`; Stage 9's job role). The maintenance role is same-account and covered by
the root delegation. A missing KMS half surfaces as an `AccessDenied` against S3. The asymmetry was measured
in three verbs on 2026-08-20, with the key policy as a third grant on the write (Lesson 28; `GOVERNANCE.md`
§Drop-box).

**1.5 — Not created here: an `athena-results` bucket.** Query output accumulating inside the governed
account would be a copy zone owned by nobody; each consumer's results land in its own account (D19). Since
pass 4e no principal here can run a query (4.3).

#### 2. The classification scheme — before the LF-Tags

The classification is the decision and the LF-Tags its mechanism, so the scheme was settled on paper first
(pass 0, decision 1): tags written first take the shape of the first table, and Stage 11's Macie findings
need levels to map onto. The owner is the governance manager (7.4). The ontology is `GOVERNANCE.md`'s: keys
`classification`, `layer` (with a `dropbox` value) and `businessunit` (reserved for a second unit). The two
dimensions are orthogonal, and every grant is an expression over both (6.1). Sandbox and Development read
both layers, a deviation from the raw-zone guidance decided 2026-08-17 and recorded in
`docs/plan/institutional-delta.md` ("Raw-zone access"): Sandbox is where the raw→curated ETL is first
developed. A fourth key, `security-zone`, was created with decision 2 and withdrawn 2026-08-19: no AWS
mechanism ties an LF-Tag to a CMK.

#### 3. The catalog, the maintenance role, the crawlers

**3.1 — Glue Data Catalog databases `raw`, `curated` and `dropbox`**, applied 2026-08-18. The drop-box
crawler (3.6) writes its inferred tables into `dropbox`, which the share's `layer` gate keeps out.

**3.2 — The maintenance role's name is a contract: `awsds-data-catalog-maintenance`.** The `Data` OU SCP
attached in [Stage 1c step 7.6](stage-01c-preventive-policies.md)
(`DenyCatalogMaintenanceRunsExceptMaintenanceRole`) denies `glue:StartCrawler`, `StartCrawlerSchedule` and
the column-statistics runs to every principal except that exact ARN in this account. A role under another
name fails closed at the first crawl, with an `AccessDenied` naming the OU policy, not the role. Its trust
policy admits `glue.amazonaws.com` alone (statement `GlueServiceOnly`), so nobody assumes it (D27).
`./aws/datalake.py` `DL-4` checks the name and the trust.

**3.3 — The carve-out's positive half is unreachable** by any principal that exists (read 2026-08-19, pass
4d): the SCP admits only the maintenance role or a service principal, the role trusts Glue alone, and both
crawlers read `Schedule: null` with no trigger and no workflow. The negative half was exercised the same day,
`StartCrawler` as `InfrastructureAccess` in Data Governance refused *with an explicit deny in a service
control policy*. Verification (iii) carries both. A file delivered into the drop-box is catalogued by
nothing: the demander is open question 19.

**3.4 — The carve-out's guard:** the SCP statement carries `BoolIfExists: aws:PrincipalIsAWSService=false`
beside the ARN test (amended 2026-08-13), because a run Glue initiates itself presents no principal ARN to
match. Unmeasured: the schedule that would provoke it does not exist.

**3.5 — The role's protection.** Whoever holds `iam:UpdateAssumeRolePolicy` on the maintenance role can add
themselves to its trust policy and inherit the SCP exemption. Stage 2's shared deny fragment
(`identity/sso/policies-shared.tf`, `DenyIamPrincipalMutation`) denies it, with all IAM principal mutation,
to every persona set (verification vi). A resource policy on the role is owed only if this account gains a
second administrator; `iam:PassRole` for anything that runs as the role is scoped where it is granted.

**3.6 — Crawlers only where schema arrives from outside (D27):** one over the raw zone, one over the
drop-box, none on an Iceberg table, which is catalog-native. None runs on a standing schedule: a run bills
per DPU-hour with a 10-minute minimum, so cron-always would out-cost the storage it catalogs; `DL-3` checks
they are unscheduled. The `Data` OU denies `lambda:CreateFunction`, so an event trigger cannot be
EventBridge→Lambda; the candidate is S3 → EventBridge → a Glue workflow, whose run Glue initiates and should
land on 3.4's guard side, which is verification (iv), unanswered.

**3.7 — Lake Formation blueprints are unusable in this account:** a blueprint workflow creates and runs Glue
jobs, which `DenyUserCompute` denies. An ingestion that wants one runs from an environment account and
writes across the boundary, as D25's pickup does.

**3.8 — The ingestion path has no data-quality gate** (declared 2026-08-17): nothing between the drop-box
and `curated` checks schema drift, nulls, duplicates or freshness beyond the crawler's schema inference.
Glue Data Quality runs as Glue jobs, denied here (3.7), so the gate belongs to the pipeline: Stage 8's
`app-etl` pipeline (its 2.2) carries the hook, and `docs/plan/institutional-delta.md` ("Data quality") the
institutional answer.

#### 4. Iceberg tables, and their maintenance owner

**4.1 — `curated.sample_trades`**, applied 2026-08-18 through the Glue API's Iceberg path, with no Athena DDL
in this account: six columns, `counterparty` tagged `classification=restricted`, so the share's proof is
entitlement scoped by the scheme (verification x). It holds 12 synthetic rows since 2026-08-20, loaded by
an in-account Athena `INSERT` on the user's decision, against the recommendation to wait for Stage 9's
producer path. The first attempt was refused because the registration role shipped read-only (`SUP-105`,
Lesson 34); the write ceiling `registered-locations-write`, Stage 9's 2.4 prerequisite, was applied the same
day. The commit stamps Iceberg field parameters onto the columns, so the table ignores column changes
(`SUP-313`). Production-shaped data arrives only with Stage 9's write.

**4.2 — Table maintenance is Glue's automatic compaction** under the maintenance role (decision 4), the
table-optimizer runs the D27 carve-out names: an Iceberg table nobody compacts degrades quietly and pays for
every dead snapshot. Amazon S3 Tables is not used, because D13's registered/unregistered prefix split leans
on general-purpose buckets (`docs/plan/institutional-delta.md`).

**4.3 — `athena:StartQueryExecution` joined `DenyUserCompute`** on 2026-08-20 (pass 4e), in the `Data` and
`Identity` OU documents in one sitting, by [Recipe A](../runbooks/terraform-changes.md) and battery phase
4b: `0 to add, 3 to change, 0 to destroy`, the third a declared rider (the RCP's `description`). While
Athena was allowed, a principal here could read any table the catalog exposes and write the result to S3;
decision 4 removed the reason the allow existed. The cost is in
[`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md): nothing in Data Governance runs
an Athena query, `InfrastructureAccess` included, so the `count(*)` over the sample rows runs from a
consumer over the share. Athena's refusal
names no policy, so a contrast call from Sandbox attributes it (`SUP-118`), and `probes.py` reports the two
denies as `note`.

#### 5. Lake Formation — the permission model, made real

**5.1 — The registered locations** are the `raw` and `curated` prefixes, with step 2's LF-Tags: `layer` on
the databases, `classification` per table and column.

**5.2 — The IAM-fallback defaults are cleared**, or every grant is decoration: a fresh account answers
catalog requests through `IAMAllowedPrincipals` and creates databases with "use only IAM access control"
on. `aws_lakeformation_data_lake_settings` carries empty `create_database_default_permissions` and
`create_table_default_permissions`, and no database or table carries an `IAMAllowedPrincipals` grant. The
provider cannot write the blocks empty and its plan does not say what omitting them does (`SUP-311`), and
the defaults act at creation, so pass 1 applied the settings alone under `-target`, read them back with
`./aws/datalake.py` (`DL-5`, `DL-6`), then applied the rest. Omission cleared both lists. Recipe D in
[`terraform-changes.md`](../runbooks/terraform-changes.md) is the procedure.

**5.3 — The data lake administrators**: `InfrastructureAccess` alone (decision 5). The governance manager
holds LF grants (7.4), not administration (Lesson 9).

**5.4 — The INT-11 defence lives here.** `aws_lakeformation_data_lake_settings` replaces the whole
`DataLakeSettings`, and the account already read `CROSS_ACCOUNT_VERSION = 4`, `SET_CONTEXT = TRUE`, values
nobody set: a resource that names `admins` and omits `parameters` resets both, after which every grant
appears to succeed and no share arrives, with no error anywhere (`SUP-101`). The slice carries
`parameters = { CROSS_ACCOUNT_VERSION = "4", SET_CONTEXT = "TRUE" }`, written from a read, and every apply
is bracketed by readings before and after:
`aws lakeformation get-data-lake-settings --profile awsds-infra-data --query 'DataLakeSettings.Parameters'`,
mechanised as `./aws/datalake.py` `DL-5`. This stage took three: before pass 1, after the settings apply,
after the first share (verification i).

#### 6. Implement D13 — make Lake Formation enforceable

**6.1 — The grant model.** The environment accounts do not contain the lake buckets, and neither the
SageMaker execution roles nor the persona sets hold any S3 permission on Data Governance buckets except the
drop-box `PutObject`: tabular access goes through Athena, Glue or EMR, which ask Lake Formation across the
account boundary. The grants are LF-TBAC expressions over step 2's dimensions (decision 5): the consumer
default reaches `layer ∈ {raw, curated}` and `classification ∈ {public, internal}`, and `restricted` and
`personal` travel only on explicit grants to enumerated principals, recorded in the log and in
`docs/AWS_STATE.md`'s grant register. The applied form is 7.2's. The scheme is a control from Stage 6 on,
and Stage 11's filters narrow within the restricted grants rather than begin enforcement.

**6.2 — The permission-set half, read 2026-08-19:** every `s3:` mention in the persona sets sat inside a
`Deny` (`DenyTerraformStateAccess`, `DenyMakingStorageOrImagesPublic`, the data scientists'
`DenyEveryWrite`, the approvers' `DenyReadingTheRows`), so D13's premise held by absence. The drop-box
`PutObject`, granted by bucket policy, was half a write: the persona and the bucket sit in different
accounts, and a cross-account write needs an allow on both sides (Lesson 28). Pass 4c added
`WriteIngestionDropBox` and `UseLakeDataKeyViaS3` to `DataScientistAccess`. The execution-role half waited
for Stage 6 (INT-15).

**6.3 — Exceptions go through Lake Formation hybrid access mode**, recorded, never by widening a role.

**6.4 — The grain** (decision 6, open question 13). `objectives.md` asks to restrict who can read which
database, table, column and row, a statement about a person, while Unified Studio notebooks do not support
trusted identity propagation: the principal Lake Formation sees there is the project role. A row filter on a
role shared by four people is Lesson 5 with a `WHERE` clause. The per-user options are mapped in
`GOVERNANCE.md` §"The grain" (verification viii).

#### 7. The cross-account shares (D22, INT-03, INT-11)

**7.1 — Prerequisites:** org-wide RAM sharing (Stage 1d step 11, `INV-09`) and cross-account version 4,
which 5.4 keeps; without them a grant appears to succeed and nothing arrives, with no error. A Glue Data
Catalog resource policy is not needed (`SUP-104`): `glue:GetResourcePolicy` read `EntityNotFoundException`
on 2026-08-19, so none exists and nothing is set to `EnableHybrid`. One added to be safe would be a real
permission surface.

**7.2 — The read shares to Sandbox and Development**, applied 2026-08-19 to the accounts, not the OU
(decision 5), as two grants each: `DESCRIBE` on databases matching `layer ∈ {raw, curated}`, and `SELECT` +
`DESCRIBE` on tables matching that and `classification ∈ {public, internal}`. The apply corrected the decided
form twice (`GOVERNANCE.md` §Grants):

- every cross-account grant carries the grant option: it lands on the account, whose data lake
  administrator can pass on only what it received with the option. Omitted, the apply succeeds, the RAM
  share appears, and every grant to a person fails a pass later, in another account;
- the `layer` gate keeps the drop-box out: its database carries `classification=internal` (decision 1), so a
  classification-only expression shared the letterbox's metadata. The database grant carries no
  classification gate, because `curated`'s database has none and a database that does not match cannot be
  resource-linked.

Verified against the API: four rows, the grant option on each. Development's grant was revoked at Stage 6b
step 2.3 (2026-09-06).

**7.3 — The readings around the first grant**, 2026-08-19: the parameters held (verification i); four
`LakeFormation-V4-*` RAM shares owned by Data Governance were `ACTIVE`, each consumer's RAM holding its two,
and `ram get-resource-share-invitations` found none anywhere, so the org-sharing path did the work (INT-11);
the RCP's `sts:SetContext` statement left version-4 vending untouched (verification ii), read with a fresh
session because the CLI's credential cache serves stale successes. The consumer catalogs read empty,
correctly: neither account had a data lake administrator (`SUP-102`; `DL-7` reports held shares and
administrator counts as separate branches). Stage 1d 11.4's two items were not needed: the grantor,
`InfrastructureAccess`, already holds what `AWSLakeFormationCrossAccountManager` grants, and no invitation
was left to accept.

**7.4 — The catalog's second storey is SageMaker Catalog** (D26, Stage 6). For managed assets an approved
subscription is fulfilled by a Lake Formation grant DataZone writes, so the LF-Tags, registrations and
shares built here are what the portal's approvals resolve to. The approvals are the governance manager's,
who also owns the classification scheme and the LF-Tag assignments: a taxonomy owned by someone who does
not answer for the grants is decoration.

### `sandbox/data/` and `development/data/` — the consumer side, layer `[P]`, one module for both

#### 8. Workgroup, resource links, the derived zone's prefixes

Applied 2026-08-19 as `terraform-modules/consumer-data/` v0.1.0, called by both slices; the module's README
indexes what it builds today. Each consumer opens with its own `aws_lakeformation_data_lake_settings`,
because a share is invisible in an account with no data lake administrator (7.3), and meets the producer's
two hazards: `Parameters` is replaced wholesale (both consumers already read `CROSS_ACCOUNT_VERSION=4` /
`SET_CONTEXT=TRUE`, so INT-11's reset is symmetric), and the create-defaults must be cleared before the first
local catalog object, the first resource link (Recipe D per account). `DL-5` and `DL-6` read every account
since 2026-08-19: `DL-6` had read Data Governance alone, reporting `pass` over both consumers' uncleared
defaults. Then come the resource links to `raw` and `curated` and their local re-grants.

The enforced workgroup (`awsds-<env>-athena`) and the derived bucket (`awsds-<env>-derived`) were destroyed
on 2026-08-26/27, when D19's revision re-homed the derived zone onto the SMUS project path (`consumer-data`
v0.6.0, Stage 6 step 2.6); `DL-8` and `DL-9` check their absence. What they established:

- **`scratch` is a prefix, not a bucket.** Its origin is D13, not D19: *"non-registered prefixes (scratch,
  artifacts, model outputs) keep ordinary IAM access"*. The bucket held `results/`,
  `derived/${aws:userid}/` and `scratch/`.
- **An enforced workgroup has one result location**, which every holder of the persona set reads, whatever
  the SQL path filtered: the system's grain is `min(SQL grain, derived-zone grain)`, which decision 6
  consumes.
- **`EnforceWorkGroupConfiguration` overrides the client's `OutputLocation` rather than refusing it**
  (2026-08-19, both consumers: a query asking for `scratch/hijack/` recorded `results/`), so the reading is
  the execution's `OutputLocation`, never an error code.

**The pandas pair**, the evidence that D13 holds with the account boundary underneath it, answered
2026-08-19/20 in both consumers: the persona's Athena query over the `curated` link returned `SUCCEEDED`,
and the same session was refused `s3:ListBucket` on `awsds-data-curated`, after pass 4d's amendment by the
implicit deny (*"because no identity-based policy allows"*), D13's own mechanism. The contrast was
`GetBucketLocation`, a management event that CloudTrail carries, succeeding on the account's own derived
bucket; a re-run needs another bucket the account owns and Lake Formation does not govern, such as
`awsds-sandbox-lake`.

#### 9. The derived zone (D19, D31), in each Interactive account

The derived zone built here was re-homed onto the SMUS project path on 2026-08-26/27
([D19 revised](../decisions/D19-derived-zone.md)); `GOVERNANCE.md` §Derived zone describes it now.

**9.1 — Why it exists:** D13 makes the entitlement real and does nothing about what happens after the read,
when people store results, which is the job. So the copy destination was designed rather than left over.

**9.2 — What landed**, 2026-08-19: the derived bucket, written per principal (`…/derived/${aws:userid}/`) and
read persona-wide (decision 6); a 30-day lifecycle expiry, so the shadow lake does not silently become
permanent; the account's data CMK (`alias/awsds-<env>-data`, D31), granting `kms:Decrypt` to
`DataScientistAccess` alone and delegating administration to the root with every cryptographic action
withheld, because a `kms:*` root statement would let any IAM policy in the account grant `Decrypt`;
`s3:PutObject` scoped to the prefixes on the permission set (pass 4c); and the prefixes in Stage 11's
Macie and CloudTrail data-event scope, since sensitive copies accumulate outside the account Macie mainly
watches.

**9.3 — What waited for Stage 6:** the project execution roles' key-policy `Decrypt` and scoped
`PutObject`, behind an extension point in the key policy naming Stage 6 step 2; whether blueprint-provisioned
roles can be constrained is INT-15. The re-homing left the extension point unconsumed (Stage 6 step 2.6).

**9.4 — The output of a query over `restricted` data is `restricted`:** a policy nothing enforces at this
scale; `docs/plan/institutional-delta.md` records that a catalog with lineage enforces it in an institution.

### `sandbox/nfs/` — removed

Steps 10-12 were the shared EFS. The NFS requirement left `docs/plan/objectives.md` on 2026-08-17 with
[D24](../decisions/D24-shared-filesystem.md), so no filesystem exists in any account; the step numbers stay
retired. File exchange is S3 and git. `./aws/datalake.py` `DL-10` checks the absence of any EFS in the VPN
home, naming rather than failing the home filesystem a Studio domain creates and retains (conventions §5.1
rule 2, the `ManagedByAmazonSageMakerResource` tag).

### Security Hub — outside the data foundation, enabled at this stage

#### 13. Enable Security Hub org-wide — by hand, from Management and Audit

Security Hub's value is its standards, so it was enabled once its first report would cover resources that
last (principle 9). Management and Audit hold no CLI profile (D33/D34): every act was the user's, as
`AWS Control Tower Admin` → `AWSAdministratorAccess`, CloudShell, `us-west-2`, on 2026-08-20. The service's
life since is [`security-hub.md`](../runbooks/security-hub.md), and the documentation read for this step is
in [`docs/REFERENCES.md`](../../REFERENCES.md) under Security Hub CSPM.

**13.0 — The product is AWS Security Hub CSPM**, the one that runs standards; the CLI carries both API
generations (`describe-hub` beside `describe-security-hub-v2`). The v2 product is not enabled: with both on,
CSPM creates a service-linked recorder, `AWSConfigurationRecorderForSecurityHubCSPM`, in every account and
Region and stops using the customer-managed one, here Control Tower's
`aws-controltower-BaselineConfigRecorder`, a recorder nobody chose with its own bill (Lesson 17). Turning v2
on is a Config-recorder decision, Stage 12's. `./aws/datalake.py` `DL-11` fails on v2's arrival.

**13.0a — The Config prerequisite**, read 2026-08-20 in every governed account holding a profile:
`aws-controltower-BaselineConfigRecorder`, `allSupported: true`, `includeGlobalResourceTypes: true`,
`CONTINUOUS`, status `SUCCESS`. Without recording, CSPM's controls return `WARNING` findings that evaluate
nothing.

**13.1 — Audit is the delegated administrator**, designated from Management in `us-west-2`, beside its
`access-analyzer` and `config` delegations; the management account cannot be one. `securityhub` appears in
no policy of this organization (checked 2026-08-20). The designation enabled the hub in Audit and turned on
trusted access for `securityhub.amazonaws.com` (`SUP-036`). A second Region repeats it with the same account.

**13.1a — Central configuration, from Audit.** Local configuration, the default, auto-enables only new
accounts in the current Region (verification ix); central configuration reaches existing and future accounts
through one policy on the root. Home Region `us-west-2`, aggregator `NO_REGIONS`. CloudShell, not the
console: the console's workflow requires a Region linked to the home Region, where the policy would try to
enable Security Hub and the `us-west-2` ceiling refuses it, while the CLI takes no linked Region.

**13.1b — The configuration policy, `awsds-fsbp-only`, on the root**: Security Hub CSPM on, the FSBP
standard (`arn:aws:securityhub:us-west-2::standards/aws-foundational-security-best-practices/v/1.0.0`) and
nothing else, with an empty `DisabledSecurityControlIdentifiers` so future FSBP controls arrive enabled.
That is AWS's recommended policy, offered only by the console; over the CLI a delegated administrator writes
the same content as a custom policy. `describe-standards` also lists
`azure-foundational-security-best-practices`, a multicloud standard a configuration policy cannot carry:
read the ARN, never match the word *foundational*. Every OU and every live account settled `SUCCESS`; the
root row and the suspended `Sandbox` stayed `PENDING` (`SUP-037`, `EXC-01`), unread since that account left the
organization, by 2026-12-04.

**13.1c — Management is self-managed** (`SELF_MANAGED_SECURITY_HUB`), decided by the user 2026-08-20. It is
unrecorded by AWS Config (Stage 1d decision 8; `INV-13`), and enabling CSPM records nothing, so the root
policy would give it a bill and controls returning `WARNING`: apparent coverage, worse than a declared gap
(Lesson 5). Management stays outside Security Hub until Stage 12 takes up the recorder; `DL-11` cannot see
it, and only Audit's organization view shows the gap. Stage 1d decision 8 names this step as a reason to
record Management; it does not fire, because only the v2 product creates a recorder, and 13.0 refuses it.

**13.1d — The acts** are in the log's 2026-08-20 transcript (Pass 6, legs 1 and 2), the reusable sequence;
account ids stay out of the repository (`check-identifiers.py`). In Management: `organizations
list-roots`, `describe-organization` and `list-accounts` filtered on `Name=='Audit Account' &&
Status=='ACTIVE'` (an empty answer stops the run), then `securityhub enable-organization-admin-account`.
Both ids are read there because Audit, a member account, is refused `list-roots`. In Audit: `describe-hub`,
`create-finding-aggregator --region-linking-mode NO_REGIONS`, `update-organization-configuration
--no-auto-enable` with `ConfigurationType: CENTRAL`, `create-configuration-policy`, then
`start-configuration-policy-association` on the root and, with the reserved identifier
`SELF_MANAGED_SECURITY_HUB`, on Management.

**13.2 — Ingestion, nothing yet:** GuardDuty is Stage 15, so the integration starts producing when Stage 15
enables it, and an empty-findings reading before then is expected.

**13.3 — The first report's triage**: which controls to disable as not applicable, recorded in the log. A
centrally managed account cannot run `BatchUpdateStandardsControlAssociations` or `UpdateStandardsControl`,
so a disable is an entry in `awsds-fsbp-only`'s `DisabledSecurityControlIdentifiers`. Never run: the
standard is paused since 2026-10-09 (`EXC-14`), and the triage waits for its return (`security-hub.md` §R).

**13.4 — `INV-09`** gained `securityhub`, delegated to Audit, on 2026-08-20, then its ninth principal and
fourth delegation (`./aws/org-trusted-access-services.py`); `docs/AWS_STATE.md` holds the current list.

---

## Decisions due while executing

Each was decided during the stage and written into the log (Lesson 16).

1. **The classification scheme** (step 2) — decided 2026-08-18 by the user; `docs/GOVERNANCE.md` holds it:
   values `public / internal / restricted / personal`, owner the governance manager; the default consumer
   grant reaches `public` and `internal` read-only, all else by explicit enumerated grant. The `raw`
   database default is `internal`, fail-open, chosen against the fail-closed recommendation so ETL
   development is not gated per dataset: an unclassified arrival is readable until reclassified, with Macie
   (Stage 11) the backstop. `curated` carries no database default, so an untagged table there matches no
   expression. The ontology was renamed with it: `zone` → `layer` (gaining `dropbox`), `domain` →
   `businessunit`.
2. **How many data domains, therefore how many CMKs** (1.1) — decided 2026-08-18 by the user, amended twice
   on 2026-08-19: one data CMK per account, `alias/awsds-data-data` for the lake and `alias/awsds-<env>-data`
   in each consumer (`GOVERNANCE.md` §Encryption). The `security-zone` LF-Tag that first carried CMK
   granularity was withdrawn, since no AWS mechanism associates a CMK with an LF-Tag and Terraform assigns
   the key per bucket. Sharing the lake's key with the consumers was declined: `AllowProductionPickupDecryptViaS3`
   carries no bucket scoping. Segregation at N>1 is the `businessunit` dimension's.
3. **The drop-box container** (1.4) — decided 2026-08-18 by the user: its own bucket, `awsds-data-dropbox`,
   under the lake account's CMK, a deviation from the own-CMK recommendation that follows from decision 2.
   The cost: INT-10's key grants (the Production job role, the maintenance role) reach every lake bucket at
   the KMS layer, so the drop-box's isolation rests on the S3 statements and Lake Formation. Revision
   trigger: the first dataset whose blast radius argues for a key of its own.
4. **The Iceberg maintenance path** (4.2) — decided 2026-08-18 by the user, before pass 1: Glue automatic
   compaction under the maintenance role, with no scheduler in a no-compute account. Athena's scheduled
   `OPTIMIZE`/`VACUUM` was declined with it, which let `athena:StartQueryExecution` join `DenyUserCompute`
   (4.3).
5. **The data lake administrators, account-vs-OU grants, and the grant method** (5.3, 6.1, 7.2) — decided
   2026-08-18 by the user, the recommendation adopted whole: administrators `InfrastructureAccess` only; the
   governance manager never one (Lesson 9, D31), holding specific grants, each in the register; grants to
   the named accounts, since an OU grant buys nothing at N=1 (revisited at a second unit; per-account is INT-11's
   fallback shape); LF-TBAC by default, named-resource grants reserved for recorded exceptions (6.3).
   Revision trigger: the DataZone fulfilment principal joining the permission plane at Stage 6 (D26).
6. **The grain** (6.4, open question 13) — decided 2026-08-18 by the user, by reframing the target:
   entitlement follows the toolset's practice, grants to roles and projects assumed by people and services,
   and per-user attribution is an exploration, not a requirement. The objective's "who can read which
   database, table, column and row" is met at the grain of the assumable role or project, the difference
   written down (`GOVERNANCE.md` §"The grain"). Pass 2 mapped the per-user options (verification viii), and
   step 8's ceiling, the results zone per persona, stood as recorded fact.

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Do the three parameter readings bracket the applies unchanged: before pass 1, after 5.4's apply, after the first share? — Yes, 2026-08-19: `CROSS_ACCOUNT_VERSION=4` / `SET_CONTEXT=TRUE` all three times | 5.4, 7.3 |
| ii | Does the first cross-account grant arrive on the consumer side with a fresh session, the RCP's `sts:SetContext` statement leaving version-4 vending untouched? — Yes, 2026-08-19: the metadata at pass 3 (four shares `ACTIVE`, no invitation), the data at pass 4d's first Athena query over the `curated` link (`SUCCEEDED`, `Reason: null`), in Sandbox and in Development | 7.3 |
| iii | Does the maintenance role start the raw crawler (the phase-4 positive half), and is the same call denied for a persona session? — The positive half is unreachable by any principal that exists (3.3; open question 19). The persona's `StartCrawler` is refused by the absence of a `glue:Start*` allow, the personas sitting outside the `Data` OU, so the carve-out was exercised as `InfrastructureAccess` in Data Governance, refused by the SCP (2026-08-19). `glue:StartCrawler` authorizes before it validates (`SUP-001`) | 3.3 |
| iv | Which compute-free trigger shape starts the drop-box crawler on object creation, and does its run land on the service-guard side of the carve-out? — Unanswered; open question 19 holds it | 3.6 |
| v | Do the resource links appear with no pending RAM invitation anywhere? — Yes, 2026-08-19 (pass 4b): `DL-7` read four shares out, four resource links, no invitation; `glue:GetTables` through the `curated` link returned `sample_trades` from both accounts | 7.3, 8 |
| vi | Does `DenyIamPrincipalMutation` cover `iam:UpdateAssumeRolePolicy` for all six persona sets (a reading of `identity/sso/`, Lesson 22)? **Yes**: `DenyIamPrincipalMutation` in `identity/sso/policies-shared.tf` lists the action and the six persona documents compose it as `shared_denies`, as Stage 2's log records on 2026-08-16 (its decision 4); no sitting of this stage read it | 3.5 |
| vii | *(removed: the NFS requirement was withdrawn 2026-08-17)* | — |
| viii | Can a per-user LF filter be expressed and observed on the SQL path at all? — Answered 2026-08-19 by the written map (`GOVERNANCE.md` §"The grain"): expressed only through TIP, which reaches the SQL path and not JupyterLab and costs remote access, so reachable and not adopted; a filter alone attaches to the role. `${aws:userid}` prefixes are the per-user control, over copies. Observed: not claimed, nothing was run | 6.4 |
| ix | Does Security Hub's auto-enable cover existing members and later vends, and which FSBP controls were disabled in the first triage? — No, by documentation, 2026-08-20, before the step ran: auto-enable is a local-configuration setting reaching new accounts in the current Region only, and central configuration with a root policy covers both (13.1a). The triage half is open (13.3) | 13 |
| x | Does the default consumer grant exclude the `restricted` column, and does the explicit grant admit it? — Yes, read on the column list, since the table was empty (2026-08-19). `sample_trades` carries six columns in Data Governance and five through the link in both consumers, as each consumer's `InfrastructureAccess` and as the persona, in `glue:GetTable` and in the query's `ResultSetMetadata.ColumnInfo`: `counterparty` never crosses the account line, and the filter holds at the engine. A `classification=restricted AND layer IN (curated, raw)` table grant to the Sandbox account alone took its list to six while Development, read in the same minute, stayed at five; revoked, both returned to five. Granting in one account excludes time, catalog caching and a stale session. Not measured: the persona grain of an explicit grant, which needs a consumer-side re-grant `consumer-data` does not carry | 6.1, 7.2 |

## Risks

- **A reset `CROSS_ACCOUNT_VERSION`** breaks every share days later with no error anywhere (5.4); `DL-5`
  (Data Governance, Sandbox) and `./aws/deploytargets.py` `DT-5` (Staging, Production) are the readings to
  take before and after every apply of a slice carrying `aws_lakeformation_data_lake_settings`; neither runs
  by itself.
- **Two contracts are spelled, not enforced:** the maintenance role's exact name (3.2) and the drop-box
  statements' principals (1.4). A typo fails closed, later, with an error naming a policy rather than the
  typo.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
