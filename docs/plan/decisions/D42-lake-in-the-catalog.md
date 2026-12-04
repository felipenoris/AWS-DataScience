# D42 — How the governed lake enters the SageMaker Catalog

**Status:** Decided 2026-10-26 by the user: shape (b), as a pilot
([Stage 6f](../stages/stage-06f-data-governance.md) decision 1). **Reverted 2026-12-02** (6f step 11.12,
called by the user with [Stage 12](../stages/stage-12-observability-finops.md)'s reduction of the KMS
keys, option C): nothing publishes the lake, and its TBAC shares are its only road.

**In one line:** The lake published `curated.trades` from its own account, DataZone's grants prevailing
over the TBAC model on that road, from 2026-10-26 until the rollback of 2026-12-02; the file stays as the
record of the pilot and its price.

**Related decisions:** [D13](D13-lake-formation-enforcement.md), [D22](D22-data-governance-account.md),
[D26](D26-unified-studio.md), [D43](D43-fulfilment-grants.md), [D44](D44-direct-share.md)

**Referenced by stages:** [Stage 6f](../stages/stage-06f-data-governance.md) (decision 1, steps 3, 11 and
11.12), [Stage 11](../stages/stage-11-dlp.md) (decision 12, whose recommendation assumed (c)),
[Stage 12](../stages/stage-12-observability-finops.md) (the rollback's call),
[Stage 18](../stages/stage-18-staging-deployment-project.md) (the price of (b), measured in `Staging`)

---

## The shapes

Stage 6f's step 3 read four shapes on 2026-09-18, and Stage 18 measured the price of (b) in `Staging` from
2026-10-19 to 2026-10-22.

| Shape | What it is | What it costs |
|---|---|---|
| (a) | A data source in a project over the lake's resource links | Creating it grants the environment role read on every table in the database: an access act wider than a subscription and earlier than any approval. SMUS *"does not support subscriptions to resource links"* (read 2026-10-17) |
| (b) | The lake publishes its own tables, through a project in its own account | D22 reversed. The first `Tooling` environment seats two SMUS roles as Lake Formation administrators by a full replace of the settings; a subscription across accounts shares the producer's whole catalog through RAM and writes per-resource catalog policies (`SUP-195`), Lake Formation's `SELECT` alone scoping the read |
| (c) | Nothing publishes the lake | Discoverability in the catalog; no grant is written |
| (d) | The lake's tables published unmanaged | Not available for a Glue table: `GlueTableAssetType` is managed, so it needs a custom asset type whose schema the catalog does not derive |

The recommendation was (c), with (d) as the shape to revisit: the two leave the TBAC model intact.

## The pilot

The user took (b) as a pilot for the native flow: subscription and approval in the portal grant, DataZone
fulfils, and no Terraform apply is owed per grant. The user's complement: *"vamos priorizar a solução
nativa do SMUS, mesmo que isso implique em não utilizar as LF-TAGS"*. On that road DataZone's
named-resource grants prevailed over the TBAC model, and `GOVERNANCE.md` §Grants' rule that keeps
named-resource grants for exceptions stopped applying; the TBAC shares stayed whole for every reader they
already reached.

The pilot was one `internal` table, `curated.trades`, published by the project `governed-lake` and
subscribed by `eighth-experimentation` (6f step 11, 2026-10-26). Stage 18's measurements became its terms:
the Lake Formation administrators declared in `data/`, the full-table flag already on in the lake
(`TM-26`), the RAM share and the catalog policies read at 11.9, and the grants read into the register by
`./aws/catalog.py`. The managed `Tooling` template takes a VPC, so Data Governance gained one with no route
out (D22's amendment).

## The revert

Step 11.12 ran on 2026-12-02: both subscriptions revoked, the listing, the asset and the source deleted,
`governed-lake` and its environment deleted, and the publisher's grant, the two administrator seats, the
profile, the configuration, the VPC, the roles and the project key destroyed, `awsds-data-project`
`PendingDeletion` until 2027-01-01. D22's and D26's amendments are marked reverted. The Data OU's denies
keep the projects bucket, emptied, and the deleted project's `dev/` registration (`SUP-165`, `SUP-166`).

## What stands

- Nothing publishes the lake: `./aws/catalog.py`'s `PUBLISHED_LAKE_TABLES` is empty, and `CT-7` fails on
  any SMUS-managed grant on a lake database, table or LF-Tag.
- `data/publishing.tf` keeps its switch off (`lake_publishing_enabled` `false`, `lake_publisher_role`
  `null`) and its precondition, which refuses a `restricted` or `personal` table at plan.
- [D43](D43-fulfilment-grants.md) and [D44](D44-direct-share.md), taken while the pilot was live, stand for
  a lake listing and govern the products' listings of
  [Stage 19](../stages/stage-19-smus-native-data-product.md).

## Revision trigger

The lake's discoverability in the catalog mattering more than keeping every lake grant in the register,
the trigger the recommendation of 2026-09-18 named for (d). A second pilot of (b) re-reads its price
first, the objects the Data OU keeps past a rollback among them.
