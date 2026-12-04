# `consumer-data` — the lake's consumer side, one module for every consumer account

The Stage 5a pass 4 module ([stage file](../../docs/plan/stages/stage-05a-data-foundation.md); the governance
model's one copy is [`docs/GOVERNANCE.md`](../../docs/GOVERNANCE.md)). Called by
[`terraform-live/sandbox/data/`](../../terraform-live/sandbox/data/),
[`terraform-live/production/data/`](../../terraform-live/production/data/) and
[`terraform-live/staging/data/`](../../terraform-live/staging/data/) (Stage 9, applied 2026-10-22) — thin,
`[P]`, pinning the module **by git tag** — and by every further business unit's Sandbox once D35's N
passes 1. **The design lives here once; a slice says which account, never what.** That is why this
index is in the module and not in the slices: two copies of one design drift on the first divergence.
`sandbox/data/` has no README of its own; this file indexes what it passes.

> **The derived zone and the enforced workgroup are not here** ([D19 revised](../../docs/plan/decisions/D19-derived-zone.md),
> 2026-08-26): the zone is the SMUS project path (`awsds-<env>-smus-projects`,
> `terraform-modules/sagemaker-prereqs/`'s bucket), and the query surface is the SMUS project workgroup.
> `DL-8`/`DL-9` measure their **absence**; the tags up to `consumer-data-v0.5.0` carry the code that built them.

What lands in **each** consumer account when this module applies:

| Object | Name |
|---|---|
| the account's data CMK | `alias/awsds-<env>-data` — the module's own policy has **no persona statement**: every reader arrives through `additional_data_key_policy_statements` (Sandbox's in the `kms.tf` section below; Staging's and Production's in their slices' READMEs) |
| the account's own Lake Formation seat | `aws_lakeformation_data_lake_settings` — admins, `parameters`, the cleared create-defaults |
| the shared lake, made addressable | 2 resource links (`raw`, `curated`) + 4 re-grants |
| the filtered re-grants (Stage 11 step 2.1b) | one `SELECT` per entry of `data_cells_filter_grants`, plus `DESCRIBE` on the link for a reader that is not the persona; none while the caller passes nothing, which `sandbox/data/` does |

## The apply is two steps here as well, per account

`aws_lakeformation_data_lake_settings` owns values Terraform cannot state an intention about — the two
`Create*DefaultPermissions` blocks act at **creation** time, and **the first local catalog object in this
module is the resource link**. A link born while the defaults still stand defers to plain IAM, and clearing
them afterwards does not reach it. So, per consumer:

```bash
AWS_PROFILE=awsds-infra-sandbox-1 terraform -chdir=terraform-live/sandbox/data \
  apply -target=module.consumer_data.aws_lakeformation_data_lake_settings.this
```

then `./aws/datalake.py` — `DL-6` **for that account**, `DL-5` for the parameters — and only then the full
apply. If `DL-6` still names `IAM_ALLOWED_PRINCIPALS`, revoke before continuing. That is
[Lesson 27](../../docs/plan/lessons.md) and **Recipe D** in
[`docs/plan/runbooks/terraform-changes.md`](../../docs/plan/runbooks/terraform-changes.md), unchanged from
the producer side; the reasoning sits in `lakeformation.tf` beside the resource.

---

# The controls, one row each

**The same discipline
[`data-governance/data/README.md`](../../terraform-live/data-governance/data/README.md) keeps for the lake,
applied to its consumer half**: a key-policy statement, a bucket-policy statement, a settings attribute, a
workgroup setting or a re-grant that is added, removed, renamed or re-conditioned in the `.tf` files **is a
change to this file, in the same sitting**. The `.tf` files carry the *reasoning* in comments beside each
resource; this file is the **index** — what exists, and what it does once applied.

**What is not here**: applied grant triples with their dates, which live in
[`docs/AWS_STATE.md`](../../docs/AWS_STATE.md) §"Lake Formation grant register". This file describes what the
**code** declares; that one records what is **deployed**, in which account, on which date.

## A permission here is the intersection of documents in several accounts

The lake README's warning, one account further out. Lake Formation runs its own authorization layer on top
of IAM, so no single file answers "what can this persona do":

| Half | Where it lives | What it decides |
|---|---|---|
| the **IAM** action | `terraform-live/identity/sso/` — one permission set, provisioned into every account | whether the API **call** is permitted at all |
| the **Lake Formation** permission | the producer's `shares.tf` (to the account) **and** this module's re-grants (to the principal) | what the call **returns** |
| the **resource** policy | this module's key and bucket policies, and — for the drop-box — the lake's, in a third account | whether the object may be read or written |

The identity side's statements, `WriteIngestionDropBox` and `UseLakeDataKeyViaS3`, name the **lake's**
drop-box prefix and data key, read from `data-governance/data/`'s state; `identity/sso/` reads nothing of
this module's.
[Lesson 28](../../docs/plan/lessons.md): **verify the pair, and remember the two halves are in different
accounts.** `./aws/datalake.py` measures both sides — `DL-12` the identity half of the drop-box write,
`DL-5`/`DL-6`/`DL-7` the Lake Formation half, `DL-8`/`DL-9` the **absence** of the workgroup and the
derived bucket.

**Measured 2026-08-20**: the drop-box `PutObject` ran for the first time and needed all three rows at
once — the identity statement here, the lake's bucket policy, and the lake CMK's key policy — three
documents in **two** accounts on a single call. The **resource** row splits into a bucket half and a
*key* half whenever the target is encrypted, and only the key half is invisible on failure. A missing key
grant returns a **KMS** error naming an action that appears in neither the bucket policy nor the
statement being debugged; a successful write is where it becomes readable, in `SSEKMSKeyId`. **So the
review habit for anything in this module that writes: read the success response's key ARN, not the exit
code.** The same pass measured the drop-box's asymmetry from the persona — `PutObject` allowed,
`GetObject` / `ListObjectsV2` / `DeleteObject` each denied *implicitly* — so `WriteIngestionDropBox` is
exercised rather than merely declared.

## `kms.tf` — the account's data-key policy

One data CMK per **account** (`GOVERNANCE.md` §Encryption), aliased `alias/awsds-<env>-data`, uniform
with the lake's. It is **not** the lake's key — the reasons are in `kms.tf`, and the load-bearing one is
that the lake key's `AllowProductionPickupDecryptViaS3` grants `Decrypt` with **no bucket scoping**, so
these buckets under that key would put Production's job role over this account's materialised
`restricted` results.

| `Sid` | What it allows, and to whom |
|---|---|
| `EnableKeyAdministrationInThisAccount` | The account root, **administration only** — `Create*`, `Delete*`, `Put*`, `Describe*`, `Get*`, `List*`, `Enable*`/`Disable*`, `Revoke*`, `Tag`/`Untag`, `ScheduleKeyDeletion`, `CancelKeyDeletion`, `Update*` — and **no cryptographic action**: no `Encrypt`, `Decrypt`, `GenerateDataKey*`, `ReEncrypt*`. The module's default (and the lake key's first statement) grants root `kms:*`, which delegates *use* to whatever IAM policy happens to exist; that would leave D31 with nothing to enforce. The anti-lockout guarantee is intact and Terraform can still create, tag, re-policy and schedule deletion. What it does not close ([Lesson 18](../../docs/plan/lessons.md)): the administrator can call `kms:PutKeyPolicy`, so widening becomes an **edit with a diff** rather than a side effect of some other grant |
| — (absent) a persona statement | The persona reaches the sandbox lake **only** through vended, prefix-scoped access-role credentials, so a `Decrypt` here would be a KMS-layer path around that vending door. `AllowDataScientistUseViaS3` (D31) left with the derived zone on 2026-08-26 |
| *(caller-supplied)* `var.additional_data_key_policy_statements` | KMS holds **one** policy per key, so a second reader can only arrive through the module; the input is `any`, defaults **empty**, and is `concat`ed after `EnableKeyAdministrationInThisAccount`, the module's one statement. **Structure in the module, values in the slice**, as for `vpc-egress`'s DNS allow-list. It takes whole **statements**, because each reader carries its own `kms:ViaService` pin and action set. **Anything passed here is a widening of D31 and belongs in the calling slice's own row.** `sandbox/data/` passes `AllowSandboxLakeAccessRoleViaS3` — `awsds-sandbox-lake-access` with `Decrypt`/`GenerateDataKey`/`DescribeKey` under the S3 `kms:ViaService` pin, for [Stage 16](../../docs/plan/stages/stage-16-sandbox-lake.md)'s bucket — and `AllowRedshiftServerlessViaServiceInThisAccount` — the account root with `Encrypt`/`Decrypt`/`ReEncrypt*`/`GenerateDataKey*`/`CreateGrant`/`DescribeKey` under `kms:ViaService = redshift-serverless.<region>.amazonaws.com`, added at [Stage 5b](../../docs/plan/stages/stage-05b-redshift-serverless.md) step 1.1 for the warehouse namespace. Its `root` principal delegates to IAM for calls arriving through Redshift Serverless alone. A third, `GenerateDataKeyDecryptDataTransferRole`, rides `data_transfer_key_statement_enabled`, false between sittings ([Stage 21](../../docs/plan/stages/stage-21-redshift-s3-data-products.md) step 4.5, decision 4): AWS's statement for the key of a namespace whose federated catalog has data lake access, naming `awsds-sandbox-warehouse-data-transfer` directly with `GenerateDataKey`/`Decrypt` under `kms:ViaService = s3.<region>.amazonaws.com`, applied after `sandbox/warehouse/` creates the role and removed before it |

## The derived zone and the query path

The zone's contracts are [`docs/GOVERNANCE.md`](../../docs/GOVERNANCE.md) §"Derived zone". The
**`primary` workgroup was never adopted** (Lesson 5), and the presigned-URL cap exists only on the lake's
own buckets — the projects bucket's equivalent is `sagemaker-prereqs`' to decide, not this module's.

## `lakeformation.tf` — the settings, the links, the re-grants

### The settings — the account joins Lake Formation at all

| Attribute | What it does once applied |
|---|---|
| `admins` — *and the `lifecycle` block* | **The list is the service's; Terraform keeps one create-time seat** (2026-08-26). `admins` is replaced **wholesale**, like `parameters`, and SageMaker Unified Studio **adds itself to it**: the first project created in Sandbox (2026-08-22) left `awsds-sandbox-smus-manage-access` and `awsds-sandbox-smus-provisioning` standing as data lake administrators, with `allow_full_table_external_data_access = true` beside them. Nobody here asked for them ([Lesson 17](../../docs/plan/lessons.md)) and **no gate could see it** — `DL-5` reads `parameters`, not `admins`; `development/data/`, with no project, re-planned `No changes`, which attributed the cause. Adopting the seats as inputs would freeze the list, and the next apply would delete a seat the service added after. So `admins = [var.data_lake_admin_role_arn]` at create, `ignore_changes = [admins, allow_full_table_external_data_access]` after — the [`catalog.tf` Iceberg-columns shape](../../terraform-live/data-governance/data/catalog.tf), Lesson 23. **Measured**: with Sandbox holding **three** administrators live and the config declaring **one**, the plan reads `No changes`. `./aws/datalake.py` **`DL-13`** reads the list per account, fails on the required seat's absence, and reports every extra seat — the load-bearing seat's *loss* would otherwise go unnoticed (an account with no administrator sees an **empty catalog**, measured 2026-08-19). Whether SMUS *should* hold the seats is [open question 24](../../docs/plan/open-questions.md) |
| `admins` | `InfrastructureAccess` **alone** (decision 5), resolved by pattern in the caller. AWS requires at least one data lake administrator in the **receiving** account before a shared resource is visible there: measured `[]` on both consumers 2026-08-19, while both already held their shares `ACTIVE` and `glue:GetDatabases` returned nothing — an empty consumer catalog has two causes that look identical, and only the RAM side separates them (`DL-7` reports the branches apart) |
| `parameters` | `CROSS_ACCOUNT_VERSION = 4`, `SET_CONTEXT = TRUE`, written **from the reading** and never from memory. This resource replaces the whole `DataLakeSettings` structure: naming admins while omitting parameters resets the version to 1, after which every share appears to succeed and never arrives. **INT-11's hazard is symmetric**: both consumers read on 2026-08-19 already carried 4/TRUE, set by nobody in this repository |
| the two `Create*DefaultPermissions` blocks | **Omitted, which clears them.** Omission is the only expressible form (`= []` is refused because they are blocks, and `{}` declares one entry rather than zero), and they act at **creation** time — so a resource link created before they clear is born deferring to plain IAM, with no error anywhere. Hence the two-step apply above, per account |

### The resource links, and the absent `dropbox`

A resource link is a **local catalog database** pointing at a shared one; it is what makes the lake's `raw`
and `curated` addressable from an Athena query in this account. Without it the share is held and unusable.

| Link | Shape |
|---|---|
| `link["raw"]`, `link["curated"]` | Local name **= target name**, deliberately: a query reads identically in every consumer account and against the lake itself — a prefixed local name would give one table a spelling per account. The target is addressed through the producer's catalog id, resolved live by the caller's aliased provider |
| — (absent) `dropbox` | Filtered out of `var.lake_databases`, which is the lake slice's own output and names it ([Lesson 29](../../docs/plan/lessons.md)): the producer's share is gated on `layer ∈ {raw, curated}`, so the letterbox never travelled and a link to it would resolve nothing |

### The re-grants

A cross-account grant lands on the **account**, never on a principal inside it. Nothing here can read a row
until this account's own data lake administrator passes the permission on to a local principal — which is why
every producer-side grant carries the grant option, and why an administrator may pass on only what it
received with it. **Two grants per shared object, and they are not interchangeable**; the half people miss is
the first.

| Grant | Principal | Permission | What it buys |
|---|---|---|---|
| `link_describe` (×2) | `DataScientistAccess` | `DESCRIBE` on each **link** | Makes the local link **visible** in the catalog. Without it the persona sees no database at all, even holding every permission on the target |
| `shared_databases` | idem | `DESCRIBE` over `layer ∈ {raw, curated}`, on the **producer's** catalog id | The container, metadata only. **No `classification` gate**: `curated`'s database carries no classification (fail-closed by absence, decision 1), so an expression naming it would not match — and a database that does not match cannot be read through its link |
| `shared_tables` | idem | `SELECT` + `DESCRIBE` over `layer ∈ {raw, curated}` **AND** `classification ∈ {public, internal}` | The rows. Two `expression` blocks in one grant is an **AND**; two grants would be an OR and would hand back the drop-box the `layer` gate excludes. `restricted` and `personal` are absent **by enumeration**, which is what makes this also the column proof: `curated.sample_trades.counterparty` is expected to be missing from this persona's **column list** (verification x — read as a column list, the table having been applied empty) |
| `filter_select` (one per entry) | the entry's `principal_arn` | `SELECT` through a data cells filter, addressed on the **producer's** catalog id | The second hop of an explicit `restricted` grant: the lake grants the filter to the account with the grant option (`data-governance/data/filters.tf`), this passes it to one principal. Addressed on the target table because Lake Formation supports no cell-level security on a resource link. A row filter granted to the account and regranted here intersects with any predicate granted to the principal directly (AWS) |
| `filter_link_describe` (one per reader × database) | an entry's `principal_arn`, when it is not `DataScientistAccess` | `DESCRIBE` on the link | A reader with no link permission sees no database. Skipped for the persona, which holds `link_describe`: a second resource for the same triple would revoke it for both on destroy |

**A row filter narrows nothing for a reader that also holds an unfiltered `SELECT` on the table**: AWS
documents the all-rows grant as prevailing. `DataScientistAccess` holds `shared_tables`, so a row filter
regranted to it changes no row it sees. Who reads a filter is the caller's choice and its README row's
record; `sandbox/data/` passes nothing until the user makes it (Stage 11 log, 2026-10-18).

Two properties hold across every grant above. **The value lists are literal**, exactly as on the producer
side and for the same reason: they are a **subset**, and a `layer` or `classification` value added to the
ontology tomorrow must not join a persona's reach by inheritance. And **no
`permissions_with_grant_option` anywhere** — the account received the option so that its administrator
could pass the permission on, and these grants *are* that passing on; a resource shared with an account
may be granted only to principals **in** it, never onward.

## What the caller supplies, and what it republishes

Everything that differs between the callers is in `variables.tf` and nothing else is (Lesson 14) — the
descriptions there are the one copy. In the other direction, `outputs.tf` returns the data key's ARN and
alias and the resource-link names; a calling slice re-exports what other slices read through remote state
(`production/data/`'s `data_key_arn`, read by `production/warehouse/` and `production/sagemaker/`).

---

## Pointers

| Question | File |
|---|---|
| The governance model — the LF-Tag ontology, the grant rules, the grain | [`docs/GOVERNANCE.md`](../../docs/GOVERNANCE.md) |
| **What governs the lake itself** — its perimeter, the drop-box asymmetry, the tag assignments, the shares | [`terraform-live/data-governance/data/README.md`](../../terraform-live/data-governance/data/README.md) |
| **The identity half of every row above** | [`terraform-live/identity/sso/README.md`](../../terraform-live/identity/sso/README.md) — the persona's own statements; `./aws/datalake.py` `DL-12` measures the drop-box write's |
| Which triples are **applied**, in which account, on which date | [`docs/AWS_STATE.md`](../../docs/AWS_STATE.md) §"Lake Formation grant register" |
| The two-step apply, and the tag order a module change needs | [`docs/plan/runbooks/terraform-changes.md`](../../docs/plan/runbooks/terraform-changes.md) — Recipes D and B |
| Why a module is consumed by tag, and the rung order when a module calls a module | [`terraform-modules/README.md`](../README.md) |
