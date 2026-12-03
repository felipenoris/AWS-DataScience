# data-governance/data — the governed lake, layer `[P]`

The Stage 5a slice ([stage file](../../../docs/plan/stages/stage-05a-data-foundation.md); the
governance model's one copy is [`docs/GOVERNANCE.md`](../../../docs/GOVERNANCE.md)). Applied as
`awsds-infra-data`. **`./aws/datalake.py` `DL-5` brackets every apply of this slice** — read it
before and after; a reset `CROSS_ACCOUNT_VERSION` fails every share silently, days later (INT-11).

What lands here by pass:

| Pass | Content |
|---|---|
| 1 | the account data CMK (`alias/awsds-data-data`); the five buckets with the perimeter and drop-box statements; the settings resource (admins + parameters + emptied defaults, **before any database**); registrations + the LF-Tag ontology; databases `raw`/`curated`/`dropbox`; the sample Iceberg table with its `restricted` column; the maintenance role, its LF grants, two on-demand crawlers, the compaction optimizer |
| 2 | step 6 — the governance manager's own grants (`governance.tf`); the consumer TBAC grants are pass 3's, with the shares they ride on |
| 3 | step 7 — the cross-account shares (`shares.tf`) + the INT-11 after-reading |
| Stage 11 pass 1 | steps 2.1a and 2.1b — the data cells filters and their cross-account grants (`filters.tf`); nothing is created while `filter_shares` is empty, which it is until the user names the reading principal |

## The first apply is two steps

`aws_lakeformation_data_lake_settings` must clear the two `IAM_ALLOWED_PRINCIPALS` defaults **before any
database exists** — they act at creation time — and **the plan cannot prove it does** (both blocks are
Computed; an explicitly empty list is not expressible in `aws ~> 6.60`). So:

```bash
AWS_PROFILE=awsds-infra-data terraform -chdir=terraform-live/data-governance/data apply -target=aws_lakeformation_data_lake_settings.this
```

then `./aws/datalake.py` (`DL-5` parameters, `DL-6` defaults) — and only then the full apply. If `DL-6`
still names `IAM_ALLOWED_PRINCIPALS`, revoke and re-read first. The reasoning is in `lakeformation.tf`
beside the resource and in the stage file's 5.2 callout. **Measured 2026-08-18: omission clears.** The
read-back stays, because that is provider behaviour the plan does not state
([Lesson 27](../../../docs/plan/lessons.md); the procedure is the terraform-changes runbook's
**Recipe D**).

Every bucket here is **undeletable** while the Data OU SCP is attached — names are permanent.

---

# The controls, one row each

**The same discipline [`org-policies/POLICIES.md`](../../identity/org-policies/POLICIES.md) keeps for
organization policies, applied to this slice**: a statement, a tag assignment or a grant that is added,
removed, renamed or re-conditioned in the `.tf` files **is a change to this file, in the same sitting**.
The `.tf` files carry the *reasoning* in comments beside each resource; this file is the **index** — what
exists, and what it does once applied — so that "what governs this lake" can be answered without reading
every file in the slice.

**What is not here**: applied grant triples with their dates, which live in
[`docs/AWS_STATE.md`](../../../docs/AWS_STATE.md) §"Lake Formation grant register" — duplicating them
would produce a second, staler answer. This file describes what the **code** declares; that one records
what is **deployed**.

## A permission here is the intersection of two systems

Read this before any row below. Lake Formation runs its own authorization layer *on top of* IAM. For a
principal to do anything with the catalog, two independent grants must both exist:

| Half | Where it lives | What it decides |
|---|---|---|
| the **IAM** action | `identity/sso/` for personas; `maintenance.tf` / `lakeformation.tf` for service roles | whether the API **call** is permitted |
| the **Lake Formation** permission | this slice — `governance.tf`, `maintenance.tf` | what the call **returns**, or whether it succeeds at all |

The natural unit to read is a *slice*, and the slice is never the authorization unit: the two halves sit
in different accounts, different slices and different stages. A reading of
`identity/sso/policies-approvers.tf` alone says the governance manager may tag datasets; before pass 2
that was false, and the failure mode was an **empty catalog listing**, not an error. It runs in reverse
too: revoke an LF grant and the IAM policy still describes the capability. **Verify the pair.**

With Lake Formation enforcing, `glue:GetDatabases` and `glue:GetTables` return **only what the caller
holds LF permissions on**. A missing grant therefore looks like an empty list rather than an access
denial — [Lesson 13](../../../docs/plan/lessons.md)'s shape, so never read an empty catalog as "nothing
exists".

**Two is the floor: on this slice's write paths it is three.** Measured 2026-08-20, when the drop-box
`PutObject` first ran: the write needed the writer's identity policy, the drop-box bucket policy **and**
the lake CMK's key policy — three documents in two accounts, on one call. Every bucket here carries
SSE-KMS default encryption, and S3 calls `kms:GenerateDataKey` with the **caller's** credentials, so a
KMS half exists on every write to this slice, whoever the writer is. The KMS half is invisible on
failure — it surfaces as a *KMS* error naming an action nobody wrote in the policy being debugged, which
is how the first governed `INSERT` failed the day before — and legible only in a **successful**
`PutObject`'s `SSEKMSKeyId`. Read that field, not the exit code.

## `lakeformation.tf` — the settings, the registrations, the ontology

| Resource / attribute | What it does once applied |
|---|---|
| `aws_lakeformation_data_lake_settings` · `admins` | `InfrastructureAccess` **alone** (decision 5). The governance manager is absent — an approver who can already grant everything exercises no control (Lesson 9, D31). Stage 6's DataZone fulfilment principal is the named revision trigger. Stage 18 read it in `Staging`: the fulfilment acted as the publishing project's role and took no seat (2026-10-22), while the first `Tooling` environment's provisioning seated two SMUS roles by a full replace of these settings (2026-10-19), which this resource, with no `ignore_changes`, would plan to remove, as `sandbox/data/`'s first plan did on 2026-08-26. **The trigger fired with Stage 6f decision 1 (2026-10-26)**: behind `LAKE_PUBLISHERS` the list also names `awsds-data-smus-provisioning` and `awsds-data-smus-manage-access` (`publishing.tf`), declared before the publishing project's first environment writes them, so its re-plan reads the full replace (6f step 11.4); each seat can grant itself anything in `raw` and `curated` (`TM-27`). `LAKE_PUBLISHERS` is empty since 6f step 11.12: the list is `InfrastructureAccess` alone again, applied 2026-12-02 at 21:57 UTC (1 changed, `DL-5` 4/`TRUE` before and after) |
| — · `parameters` | `CROSS_ACCOUNT_VERSION = 4`, `SET_CONTEXT = TRUE`, written **from the reading** and never from memory. This resource **replaces the whole structure**: naming admins while omitting parameters resets the version to 1, after which every share appears to succeed and never arrives (INT-11, the silent failure `DL-5` brackets) |
| — · `allow_full_table_external_data_access` | `true` (Stage 9 decision 13): Lake Formation vends S3 credentials for a whole registered table to a caller holding full-table permissions on it, outside an integrated engine, which is the one mode a consumer's Glue Spark job writes `curated` in (Stage 9 2.4, 2.5; Stage 10's workflows). The owner's flag is the one the vend reads: Production's alone, on from 2026-10-23 to 2026-10-25, left the first write refused *"Verify the data lake settings for account"*. The residual is `TM-26`: `awsds-prod-job-exec` and `DataScientistProdAccess` hold full-table `SELECT` on `curated` through the shares and can read a table's objects by a direct vend, logged as `GetDataAccess` in their account's trail |
| — · the two default-permission blocks | **Omitted**, which clears them (measured). Their applied state grants `ALL` to `IAM_ALLOWED_PRINCIPALS` *at creation time*, so a database created before this lands is born deferring to plain IAM — D13 as decoration, with no error anywhere |
| `aws_lakeformation_resource.raw` / `.curated` | Registers the two prefixes: reads stop being "whoever holds `s3:GetObject`" and become "the engine asks Lake Formation". **`dropbox`, `artifacts` and `logs` stay unregistered by design** — D13's non-registered class, plain IAM/bucket-policy control. Deregistration is denied by the Data OU SCP |
| `aws_lakeformation_lf_tag.classification` | `public` / `internal` / `restricted` / `personal` — the DLP dimension. The default grant reaches the first two read-only; the other two travel only on enumerated grants |
| `aws_lakeformation_lf_tag.layer` | `dropbox` / `raw` / `curated` — pipeline position. **Does not gate the default read**: both registered layers are readable by consumers, the deviation argued in `institutional-delta.md` |
| — (absent) `businessunit` | **Reserved, not created**: an LF-Tag requires at least one value and the dimension has none at N=1 (D35) |
| — (removed) `security-zone` | Existed 2026-08-18/19 (`zn-lab` only) and was **withdrawn**: no TBAC expression ever used it, and no AWS mechanism ties an LF-Tag to a CMK — encryption is per account (`GOVERNANCE.md` §Encryption) |

## `catalog.tf` — the tag assignments

Tags **inherit downward** — database → tables → columns — unless overridden at the lower level, so what
a database carries is what every future table there starts with.

| Assignment | Applied tags | Why this shape |
|---|---|---|
| database `raw` | `layer=raw`, `classification=internal` | **Fail-open, the user's decision** (decision 1, against the recommendation): ETL development is not gated per dataset. The named consequence — an unclassified arrival is readable by every user until reclassified; Macie is the Stage 11 backstop |
| database `dropbox` | `layer=dropbox`, `classification=internal` | Same rationale — user-supplied arrivals. Its own database so crawler-inferred tables do not wear `raw`'s value wrongly |
| database `curated` | `layer=curated` — **no `classification`** | **Fail-closed by absence**, the designed asymmetry: an untagged curated table matches **no** TBAC expression and is therefore invisible to the default grants. Tables here are classified explicitly at creation |
| table `curated.sample_trades` | `classification=internal` | Declares its own, since the database carries none |
| table `curated.trades` | `classification=internal` | Stage 9 step 2.1: the table the governed write lands in (2.4's producer, 2.5's pickup), declared before its first write with the columns of `app-etl`'s input, its classification approved with the apply that created it, on 2026-10-22 |
| column `sample_trades.counterparty` | `classification=restricted` | **Most-specific wins.** This is the column the classification pair proves against: absent from a default session's result *and* from its column list, present after the explicit grant |

## `kms.tf` — the account data key policy

One key for the whole lake, drop-box included (decision 2: one data CMK per account, and this account
holds the five lake buckets). The policy is **passed, not defaulted**, because two cross-account
statements must ride on the key object itself.

| `Sid` | What it allows, and to whom |
|---|---|
| `EnableIamPolicyDelegationInThisAccount` | The account root — the standard delegation that lets IAM policies in this account govern the key. Without it the key is only governed by its own policy |
| `AllowDropBoxWritersViaS3` | The Sandbox root, narrowed by `ArnLike aws:PrincipalArn` to the writer roles: `GenerateDataKey` **and** `Decrypt`. Both are needed — SSE-KMS `PutObject` needs the first, a **multipart upload** needs the second, and the error otherwise names S3 rather than KMS. Scoped `kms:ViaService = s3`, so the persona cannot use the key outside an S3 call. **The resource half of a cross-account permission** — the identity half (`UseLakeDataKeyViaS3` in `DataScientistAccess`, the same two actions under the same `kms:ViaService = s3` condition) lives in `identity/sso/`, Stage 5a pass 4c; neither half works alone (Lesson 28). **Exercised 2026-08-20** by the first drop-box `PutObject`, whose response echoed this key's ARN as `SSEKMSKeyId` — the only place this statement is observable, since its absence would surface as a KMS error against the S3 call rather than as anything naming the drop-box |
| `AllowCloudWatchLogsEncryptionForGlue` | The **service principal** `logs.<region>.amazonaws.com`, scoped by the log-group encryption context to `/aws-glue/*` in this account. CloudWatch Logs encrypts with the key *itself*, so the crawler role's own KMS grant does not cover it — this exists because a crawler samples object contents and its logs therefore take the lake key |
| `AllowProductionPickupDecryptViaS3` | The Production root narrowed to `awsds-prod-job-exec`: `Decrypt`, for the drop-box pickup (INT-10, D25). **The role arrives at Stage 9** — until then the `ArnLike` matches nothing, the recorded "pickup half unexercised" state |

**What the single key costs** (decision 3's deviation): these grants land on the **account** key, so at
the KMS layer the matched principals reach every lake bucket. The drop-box's isolation rests on the S3
statements and Lake Formation **alone**. Revision trigger: the first dataset whose blast radius argues
for a key of its own.

## `buckets.tf` — the S3 permission controls

### The perimeter — on every bucket

| `Sid` | What it denies |
|---|---|
| `DenyInsecureTransport` | `s3:*` where `aws:SecureTransport = false` — the `s3-bucket` module's own statement, prepended to every bucket's single policy in both trees (the module README owns its reasoning; the consumer README carries the sibling row) |
| `DenyOutsideTrustedNetworks` | `s3:*` to every principal **unless** one of the branches below matches. It is a `Deny` with negated conditions, so a caller matching *no* branch is refused. On the drop-box it denies every action **but** `s3:PutObject`, and the put is split across the two statements of the drop-box's network deny |
| `DenyStalePresignedUrls` | `s3:*` where `s3:signatureAge > 900000` ms. A presigned link is a **bearer credential**; 15 minutes bounds how long a leaked one works. The preventive counterpart of Stage 11's presigned-URL detection |

The branches of `DenyOutsideTrustedNetworks`:

| Branch | Condition | The rule behind it |
|---|---|---|
| 1 | `aws:SourceVpce` ∈ `trusted_vpce_ids` — the consumers' **gateway** endpoint ids | **Never the `[E]` interface endpoints** ([Lesson 3](../../../docs/plan/lessons.md), INT-05): those change id on every `make up` and live in accounts this policy could never repair itself against. Anchored on `[P]` state, read live, never pasted. Each consumer's from the slice `backend.py` names for it (`DATA_CONSUMER_VPC_SLICE`): `foundation/` for Sandbox and Staging, `workloads/` for Production, whose `foundation/` is VPC-SharedServices (Stage 9 step 1.4) |
| 2 | `aws:PrincipalAccount` = this account | The stage's own "looser and easier to get right" option, taken over naming the maintenance role alone: the crawler runs in Glue with no VPC (D27's collision), and the infrastructure user works from any network. A role-only branch would lock the account's own administrator out of its own lake |

**No branch names an address** ([D39](../../../docs/plan/decisions/D39-access-by-identity.md)). The one laptop path the lake carries, D18's drop-box write, is admitted by principal on the drop-box alone (below).

The carve-outs the deny **must** carry, or it breaks the design it protects:

| Carve-out | Without it |
|---|---|
| `aws:ViaAWSService` (`BoolIfExists`, false) | D13 forces every tabular read through Lake-Formation-vended access, which arrives as a service-on-behalf call — a bare `SourceVpce` deny makes step 6 unusable |
| `aws:PrincipalIsAWSService` (`BoolIfExists`, false) | A service principal presents no VPC, no IP and no account. CloudTrail delivering Stage 11's data-event trails into `awsds-data-logs` would be eaten by the deny |

### The drop-box

Three principals, three statements, nobody holding two of the three. The asymmetry **is** the design
(D18, D25, D27): it keeps the drop-box from becoming the general-purpose exchange bucket D18 refuses to
build.

| `Sid` | Principal | Grants | The asymmetry |
|---|---|---|---|
| `AllowInteractiveWriterPutOnly` | Sandbox root, `ArnLike` to the writer roles | `s3:PutObject` on the dated prefix | **No read-back, no list, no delete.** Confirmation is the `PutObject` response; re-uploading a corrected file is an ordinary overwrite and versioning keeps the prior copy internally. **The resource half of a cross-account permission** — the identity half (`WriteIngestionDropBox` + the KMS pair, mirrored scoping) lives in `identity/sso/`, Stage 5a pass 4c. **Exercised 2026-08-20** (Stage 5a pass 4d), and the asymmetry holds in **three** verbs: `PutObject` succeeds while `GetObject`, `ListObjectsV2` and `DeleteObject` are each denied *implicitly*. The delete matters as much as the read — a writer that can retract is a writer that can launder. An object the pickup does not consume stays until a deliberate cleanup, as `EXC-02`'s proofs did until 2026-10-24; an uncollected object no log entry names is a finding |
| `AllowProductionPickupReadDelete` | Production root, `ArnLike` to `awsds-prod-job-exec` | `GetObject` + `DeleteObject` | Reads **and** empties — a letterbox nobody empties fills up. Stage 9's half |
| `AllowProductionPickupList` | idem | `ListBucket`, `s3:prefix` scoped | Listing is separate because it is a **bucket** action, not an object one |
| `AllowMaintenanceSchemaRead` | the maintenance role | `GetObject` + `ListBucket` | Reads to infer schema, **cannot delete**. Same-account IAM would suffice (its inline policy carries the read); the statement is here so the whole asymmetry is readable in **one place** |

The drop-box's network deny admits one call from any network, the writer's put (D39), and binds that
exemption to the action, the bucket and the prefix, so an allow added later inherits nothing:

| `Sid` | Principal | Denies, outside the trusted networks | Why it is its own statement |
|---|---|---|---|
| `DenyOutsideTrustedNetworks` | `*` | every action but `s3:PutObject`, on the bucket and its objects | The perimeter's statement, with the put carved out for the two below |
| `DenyLetterboxPutOutsideTrustedNetworksToAllButTheWriter` | `*`, `ArnNotLike` the data-scientist persona | `s3:PutObject` on the dated prefix | The persona's put is the call the lake admits from any network. It is named by `data_scientist_writer_pattern`, never by `writer_role_patterns`, which grows with workload roles that keep the network test |
| `DenyPutOutsideTheLetterboxOffTrustedNetworks` | `*` | `s3:PutObject` outside the dated prefix | Keeps the exemption on the prefix: a put anywhere else in the bucket still needs a trusted network |

**None of the three can be provoked from a laptop, measured 2026-09-18** (Stage 6g step 2.4). A refusal
here needs a principal that identity allows, that the lake CMK admits, and that is outside the trusted
networks; no laptop identity is all three at once. `DataScientistAccess` holds `s3:PutObject` on the dated
prefix alone, which is the call the deny exempts, and every other action on every lake bucket stops at its
own identity policy — *"because no identity-based policy allows"*, the wording that names no bucket policy.
`InfrastructureAccess` in Sandbox, which identity does allow, is refused by the **key** policy instead:
`kms:GenerateDataKey` is admitted to exactly two cross-account ARNs, `AWSReservedSSO_DataScientistAccess_*`
and `awsds-prod-job-exec`, both only `ViaService s3`. So these statements are verified by reading
(Lesson 22): the principal they are written against is a compute role holding lake grants and calling from
outside its VPC endpoint, which nobody can assume by hand.

**A bucket policy validates its `Principal`**, so statements naming roles that do not exist yet
(`awsds-prod-job-exec`, the Stage 6 project roles) name the **account root** and narrow with an `ArnLike`
condition. That is why the principals above read as roots.

## `maintenance.tf` and `lakeformation.tf` — the service roles

| Role | `Sid` | What it is for |
|---|---|---|
| `awsds-data-catalog-maintenance` | `GlueServiceOnly` (trust) | Trusts `glue.amazonaws.com` **alone** — the name is an SCP contract (D27's carve-out names it), so a typo fails closed, later |
| | `CrawlRawAndDropBox` | `GetObject`/`ListBucket` on the two crawled prefixes |
| | `CompactCuratedWarehouse` | Read **and write** on curated — compaction rewrites files (decision 4) |
| | `UseDataKey` | The account data CMK: everything above is SSE-KMS |
| | `CatalogReadWrite` | The Glue catalog calls a crawler and an optimizer make |
| | `ReadOwnSecurityConfiguration` | **A role must be able to read the security configuration it runs under.** `Resource = "*"` because Glue security configurations have no ARN to scope to. Nothing in the stage text said so — the first `CreateCrawler` failed on it |
| | `VendedDataAccess` | `lakeformation:GetDataAccess` — the registered-location read path |
| | `CrawlerLogs` | `/aws-glue/*` only, encrypted by the key-policy statement above |
| `awsds-data-lf-registration` | `LakeFormationService` (trust) | Trusts `lakeformation.amazonaws.com` alone, `aws:SourceAccount`-pinned to this account |
| | `S3ReadRegisteredLocations` | How Lake Formation **vends** governed reads of `raw` and `curated` |
| | `KmsDecryptDataKey` | The SSE-KMS half of the same path. The service-linked role cannot be granted the CMK cleanly, which is why this is a custom role |
| | `S3WriteRegisteredLocations` | The write half of the vending ceiling. The first governed write attempted was denied on 2026-08-19, measuring that no write path existed (stage 5a log). `PutObject`+`DeleteObject` on the two registered prefixes, object ARNs only. **A ceiling, not a grant**: LF grants stay the per-principal gate, and Stage 9's cross-account job writes through a session of this same role. `DeleteObject` is reasoned rather than measured — engine failure-cleanup and Iceberg maintenance delete files, and a put-only ceiling strands every failed commit |
| | `KmsGenerateDataKey` | The SSE-KMS half of the write path — the exact action the 2026-08-19 denial named. `Decrypt` alone reads; `GenerateDataKey` is what S3 calls to encrypt each new object |

### The maintenance role's own Lake Formation grants (`maintenance.tf`)

The IAM `Sid`s above are only one half (see §"A permission here is the intersection of two systems"):
with the IAM-fallback defaults emptied, catalog writes are governed by Lake Formation, so the role needs
grants of its own. All are **operational**: same-account and **named-resource, not TBAC** — tag-based
access is the *consumer* method, and this is machinery.

| Grant | Resource | Permission | What it buys |
|---|---|---|---|
| `maintenance_create_raw` | database `raw` | `CREATE_TABLE`, `DESCRIBE` | The whole crawler need: a crawler-created table grants its creator `ALL` automatically, so nothing has to be granted per table |
| `maintenance_create_dropbox` | database `dropbox` | `CREATE_TABLE`, `DESCRIBE` | Idem, for the drop-box crawler |
| `maintenance_raw_location` | the registered `raw` prefix | `DATA_LOCATION_ACCESS` | Creating tables that point **into** a registered location. `dropbox` is unregistered by design, so no location grant exists to need |
| `maintenance_compact_sample` | table `curated.sample_trades` | `SELECT`, `INSERT`, `ALTER`, `DESCRIBE` | The four verbs compaction rewrites files with (decision 4) |

Applied triples with their dates stay in [`docs/AWS_STATE.md`](../../../docs/AWS_STATE.md)'s grant
register, which already carries all four; these rows say what the **code** declares.

## `governance.tf` — the governance manager's grants (pass 2, step 6)

The first grants made to a **human persona**, and the delivery of decision 5's second half: the
governance manager is never an admin and receives *specific grants* instead. The set implements the
permission set's own one-line description — *"The catalog, never the rows."*

| Grant | Principal | Permission | What it buys |
|---|---|---|---|
| `gm_associate_*` (one per LF-Tag key; the `security-zone` grant left with the tag) | `AWSReservedSSO_GovernanceManagerAccess_*`, resolved **by pattern** | `ASSOCIATE` on each LF-Tag key | Assigning tags to datasets — the job `GOVERNANCE.md` gives the persona. Granting `ASSOCIATE` implicitly grants `DESCRIBE` on the tag. Values are read from the tag resources, so a value added to the ontology cannot be silently missing here |
| `gm_describe_database` (×3) | idem | `DESCRIBE` on `raw`/`curated`/`dropbox` | Without it the persona sees an **empty catalog** — the IAM half grants the call, Lake Formation decides what it returns |
| `gm_describe_tables` (×3) | idem | `DESCRIBE`, `wildcard = true` | Tables it has to tag, **including ones that do not exist yet** — crawler-inferred tables arrive without anybody re-granting |

**No `SELECT`, and no `permissions_with_grant_option`, anywhere in this file.** `DESCRIBE` returns the
name, the schema and the location — never a row — which keeps this inside D31; the routes from the
catalog to the rows stay closed by the persona's own IAM deny (`DenyReadingTheRows`: `athena:*`,
`lakeformation:GetDataAccess`, `s3:Get*`). The grant option is absent because re-granting is a
**delegation plane** nobody has decided; decision 5 named the persona's own grants and no more.

What a non-administrator must hold in order to **grant data permissions** through an LF-Tag expression
was answered 2026-08-19. AWS: *"You need to have `Grant with LF-Tag expressions` permission to grant
data permissions on Data Catalog resources by using the LF-TBAC method. The data lake administrator and
the LF-Tag creator implicitly receive this permission."* So this persona, holding `ASSOCIATE` and
`DESCRIBE` and no admin seat, **tags and does not grant**, which is what decision 5 intended. **One
ambiguity survives, still Stage 6's to settle by measurement:** the same sentence extends the implicit
permission to the *LF-Tag creator*, and this persona's IAM half carries `lakeformation:CreateLFTag` —
whether that makes it a "creator" for tags it did **not** create is stated nowhere. Only a real
governance-manager session answers it (the pages, and how they were read, are in
[`docs/REFERENCES.md`](../../../docs/REFERENCES.md)).

## `shares.tf` — the cross-account shares (pass 3, step 7)

One grant per consumer account per resource type. The principal is an **account**, resolved from the
aliased providers so no account id enters a tracked file. The consumers are Sandbox, Staging (read-only,
Stage 9 decision 3) and Production, whose read rides beside the governed write below; the two Stage 9
consumers' grants were applied on 2026-10-22.

| Grant | Expression | Permission | Why that shape |
|---|---|---|---|
| `share_databases` | `layer ∈ {raw, curated}` | `DESCRIBE` **+ grant option** | The container, metadata only. It may **not** carry the classification gate: `curated`'s database has no `classification`, so an expression naming it would not match — and a database that does not match cannot be resource-linked, which is the whole consumer side |
| `share_tables` | `layer ∈ {raw, curated}` **AND** `classification ∈ {public, internal}` | `SELECT`, `DESCRIBE` **+ grant option** | The rows. Two `expression` blocks in one grant is an **AND**; two separate grants would be an OR and would share the drop-box back |

| `production_write_database` | named: database `curated` | `DESCRIBE` **+ grant option** | Stage 9 step 2.1, D22: Production is the lake's only producer. Named rather than an expression, the exception Stage 5a decision 5 reserves: an expression over `classification` alone matched the drop-box (Lesson 29), and a write is the more dangerous direction |
| `production_write_tables` | named: every table of `curated` | `SELECT`, `INSERT`, `DELETE`, `ALTER`, `DESCRIBE` **+ grant option** | The governed write. `ALTER` rides with it, since an Iceberg commit rewrites the table's metadata; no `CREATE_TABLE`, since a curated table is declared in `catalog.tf` first. Production's administrator regrants it to `awsds-prod-job-exec` alone (`production/data/`, 2.3) |

**The grant option is required.** A cross-account grant lands on the *account*; nothing inside it can
use the share until that account's own data lake administrator passes it on, and an administrator can
only pass on what it received with the option — AWS states it as an imperative. Omitting it fails
mutely: the apply succeeds, the RAM share appears, the resource shows in the consumer catalog, and every
grant to a person fails afterwards. It is **not** a delegation of the share: a resource shared *with* an
account may be granted only to principals *in* that account, never onward.

**Why `layer` is in both expressions** — the drop-box database carries `classification=internal`
(fail-open, for arrivals), so a classification-only grant matched the letterbox. Nothing would have
leaked, because the drop-box bucket is unregistered and no consumer holds `s3:Get` on it, but the
metadata would have travelled. The full three-control account is in
[`docs/GOVERNANCE.md`](../../../docs/GOVERNANCE.md) §Drop-box.

**The value lists are written literally, the inverse of `governance.tf`.** There the lists are read from
the tag resources so an ontology value cannot go missing; here they are a **subset**, and a new `layer`
or `classification` value joining every consumer share by inheritance is the widening nobody decided.

**No Data Catalog resource policy is written by this slice.** The 7.1 prerequisite is conditional: the
`glue:ShareResource` statement is required of an account already sharing through an AWS Glue Data Catalog
resource policy (the version 1/2 path). Measured 2026-08-19 — `glue:GetResourcePolicy` →
`EntityNotFoundException` — and the grants then produced four **ACTIVE** RAM shares, held by both
consumers with no invitation, which is the falsifier not firing.

## `publishing.tf` — the catalog road's declared half (Stage 6f decision 1, step 11)

The lake-publishing pilot: `governed-lake`, a SageMaker project in this account, published
`curated.trades`, and DataZone granted each approved subscription (`GOVERNANCE.md` §Grants, the catalog
road). This file declares what DataZone needs and does not write; the fulfilment's own grants, RAM share
and per-resource catalog policies are DataZone's, registered by reading (6f decision 2, 2026-10-27): the
subscription is each grant's record, and `./aws/catalog.py` `CT-10` fails on a grant on a published table
that neither this file nor an approved subscription explains.
**Applied 2026-10-26**: the seats at 6f 11.3 (20:16 UTC: 1 changed, the admin list alone, `DL-5`
holding), and the publisher's grant at 11.5 (21:06 UTC: 2 added) to `governed-lake`'s role,
`datazone_usr_role_3j4l4xmvz7fggg_52webn93119ouo`, `lake_publisher_role`'s default.
**Rolled back 2026-12-02** (6f step 11.12): the publisher's grant at 21:23 UTC (2 destroyed,
`lake_publisher_role` back to null) and the seats at 21:57 UTC (1 changed, `LAKE_PUBLISHERS` empty), each
re-planned `No changes`; `published_tables` is empty, and the roles the seats named were destroyed with
`data-governance/publishing/`. Nothing in this file is applied.

| Resource / object | What it does once applied | The constraint behind its shape |
|---|---|---|
| `data.aws_iam_role.smus_seat` → `admins` | adds the two SMUS service roles of the deleted `data-governance/publishing/` to the settings above, behind `lake_publishing_enabled` | read by name, so a seat whose role does not exist yet fails at plan, naming it (measured 2026-10-26, before 11.2) |
| `aws_lakeformation_permissions.publisher_database` | `DESCRIBE` on `curated` to the publishing project's role, named in `lake_publisher_role` | the data source lists the table's database as that role; preconditions refuse a role while `LAKE_PUBLISHERS` is empty or one outside `awsds-data-project-boundary` |
| `aws_lakeformation_permissions.publisher_tables` (one per `published_tables` entry) | `DESCRIBE` and `SELECT` **+ grant option** on each listed table to the same role; the list is empty, `curated.trades` its one entry until 11.12 | DataZone's terms for publishing a Glue table, named rather than tagged since DataZone documents no LF-TBAC support for the assets it manages; the grant option bounds what a subscription, or any session of the role, can regrant |
| `local.declared_classifications` → `publisher_tables`' precondition | each lake table's classification as this slice assigns it, the table's and its columns' together; a table enters `published_tables` only when every value is `public` or `internal` | 6f decision 2: DataZone fulfils by name and reads no LF-Tag, so a `restricted` column on a published table reaches every subscriber whole. A table with no entry is refused too. Measured 2026-10-27: `sample_trades` added in the working copy is refused at plan on `counterparty` |

## `warehouse-share.tf` — the governed warehouse's share into the catalog (Stage 9 step 9.5)

Production's datashare `trades_lf` reaches this catalog as a federated database (decision 5's shape (ii),
decision 14), and the lake's TBAC grants reach it as they reach `curated`: Sandbox's account read it
through its tag grants alone (9.7). The producer's half, the authorization, is
`production/warehouse/datashare.tf`. Written 2026-10-25 from the objects made by hand that day.

| Resource / object | What it does once applied |
|---|---|
| `data.aws_redshift_data_shares.visible` | lists the shares this account sees; the share is the ARN ending in `/trades_lf`, since the ARN carries Production's namespace id, which no state here holds |
| `aws_redshift_data_share_consumer_association.trades_lf` | the share associated with this account's Data Catalog (`consumer_arn` the catalog's ARN), `ACTIVE`. Adopted from the association of 2026-10-25 01:52 UTC by an `import` block, removed after the apply; a producer-side revoke deletes it, and this slice's apply re-created it on 2026-10-26 at 22:01 UTC (verification xxiv). While the share is revoked, the data source above lists null and no plan of the slice runs |
| `aws_glue_catalog_database.governed_trades` | the federated database over the share (`connection_name` `aws:redshift`), with no description, which the API refuses beside a federation source, and no `create_table_default_permission`, the account's default list being empty (Recipe D). Its tables are the share's, `trades.trades_notional` today. Adopted the same way; the import plan adds the provider's five default tags and nothing else |
| — by hand: the registration | `register-resource` on the datashare's ARN, no role, `HybridAccessEnabled` and `WithPrivilegedAccess` false (2026-10-25 01:52 UTC), read back with `describe-resource`; `list-resources` does not list it. `aws_lakeformation_resource` has no importer (the provider's source at v6.60.0), deregistering is denied by the Data OU SCP, and a second registration of the ARN is a conflict, so the registration stays by hand until the provider gains an importer |
| — by hand: the LF-Tag assignments | `layer=curated` on `governed_trades` and `classification=internal` on `trades.trades_notional` (2026-10-25 01:54 UTC), the values `catalog.tf` gives a curated table; `aws_lakeformation_resource_lf_tags` documents no import, so the assignments are read with `get-resource-lf-tags`, not declared |

## `filters.tf` — the data cells filters (Stage 11 pass 1, steps 2.1a and 2.1b)

The explicit `restricted` grant, narrowed. The default share above carries `classification ∈ {public,
internal}`, so `counterparty` reaches a consumer only through a grant in two hops: this slice grants
`SELECT` through a filter to the consumer **account** with the grant option, and that account's
administrator regrants it to one principal (`consumer-data`'s `data_cells_filter_grants`). Column
restrictions the LF-Tag ontology already expresses stay on the tag-scoped grants; a filter carries only
a column subset or a row predicate within one table.

**Declared and not applied.** A filter is created only when `filter_shares` names a consumer account
for it, and the map is empty: who reads a filter inside Sandbox is the user's choice (Stage 11 log,
2026-10-18). With the map empty the slice plans `No changes`; a plan with Sandbox in it reads `4 to
add` (measured 2026-10-18, not applied).

| Object | What it holds or grants | The constraint behind its shape |
|---|---|---|
| filter `awsds-flt-sample_trades-counterparty` | `curated.sample_trades`: `trade_id`, `trade_date`, `instrument`, `counterparty`; all rows | Column restriction: the restricted column without `quantity` and `price`. An **include** list, because a column filter granted with the grant option takes no exclude list, and a column added to the table joins no filter by itself |
| filter `awsds-flt-sample_trades-trade-id-le-6` | all six columns; rows where `trade_id <= 6` | Row restriction. On `trade_id` because PartiQL row filters take no `DATE`; AWS's page also says a row filter on a table containing an unsupported type is an error, and this table carries `trade_date date`, which the first apply settles. The 12 rows' ids are recorded nowhere, so 2.3 compares against an unfiltered count of the same predicate |
| `filter_share` (one per consumer × filter) | `SELECT` **+ grant option** to the consumer account | The grant option is the only way that account's administrator can pass the filter on, and it reaches principals in that account only |

**A row filter narrows nothing for a principal holding an unfiltered `SELECT` on the same table**: AWS
documents the all-rows grant as prevailing. `DataScientistAccess` holds one through the default share,
so the row filter discriminates only for a reader the default share does not reach. The filter names
are the contract `./aws/dlp.py` `DP-2` reads (`awsds-flt-<table>-<what>`).
