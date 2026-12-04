# D43 — How a catalog fulfilment enters the grant register

**Status:** Decided 2026-10-27 by the user, *"Por leitura; fora (Recomendado)"*
([Stage 6f](../stages/stage-06f-data-governance.md) decision 2). Its lake half has had nothing to read
since [D42](D42-lake-in-the-catalog.md)'s revert on 2026-12-02;
[Stage 19](../stages/stage-19-smus-native-data-product.md) applies the same rule to the products'
listings.

**In one line:** A fulfilment is registered by reading: DataZone's subscription is each grant's record,
the grant register carries the fulfilments as one row by class, and `./aws/catalog.py` fails on a grant
no approved subscription explains; `restricted` and `personal` data stay off the catalog road, on the
table and on every column.

**Related decisions:** [D13](D13-lake-formation-enforcement.md), [D22](D22-data-governance-account.md),
[D42](D42-lake-in-the-catalog.md), [D44](D44-direct-share.md)

**Referenced by stages:** [Stage 6f](../stages/stage-06f-data-governance.md) (decision 2, step 11),
[Stage 19](../stages/stage-19-smus-native-data-product.md) (decisions 4 and 11)

---

## The question

A grant on the register road is written by Terraform and carries a row in `docs/AWS_STATE.md`'s grant
register. A fulfilment is written by DataZone at approval, with no apply. The options were to register
every fulfilment grant by reading it, or to publish only `public` and `internal` tables as managed assets
and keep the rest unmanaged, approved by the Governance Manager and granted by Terraform.

## The readings

Read 2026-10-27, before the question was put (6f's log):

- `CT-7` listed every grant on a published table as the catalog road's, whatever its principal, and
  matched none to a subscription.
- The publishing role regrants what it holds with the grant option in any session
  ([D44](D44-direct-share.md)).
- `curated.sample_trades`, `internal` on the table, carries `restricted` on `counterparty`, which a
  fulfilment by name hands over whole, and the portal shows the approver no LF-Tag (6f verification vi).
- AWS documents a subscription approved with row and column filters as one data cells filter granted
  `SELECT`; never run here.

## The decision

- **By reading.** DataZone's subscription is each grant's record. The register carries the fulfilments
  as one row by class (`AWS_STATE.md`, the grant register's preamble), and the RAM share and the catalog
  policies a fulfilment writes are rows too, marked DataZone's.
- **The join.** `CT-10` fails on a grant on a published lake table that neither `publishing.tf` nor an
  approved subscription with a completed grant explains. A fulfilment is `SELECT` or `DESCRIBE`, no grant
  option, to the consumer account's `IAMPrincipals` under the subscribing project's context.
- **Off the catalog road.** No `restricted` or `personal` table, on the table or on any column, enters
  the catalog road. A precondition in `data/publishing.tf` refuses such a table at plan (measured with
  `sample_trades` added in the working copy, 2026-10-27 03:34:15Z), `CT-12` reads the live tags, and the
  TBAC rule stays their only path.

The option not taken, a `restricted` column kept out by a filter at approval, needs that approval
measured first.

## The products' road

Stage 19 applies the rule where a project lists a table of its own database. Its decision 11 keeps a
Sandbox project's fulfilments outside the register, DataZone's subscription their record, and gives
Production's one register row by class. `CT-17` is `CT-10`'s join made in the account that holds the
table, and `CT-18` is `CT-12`'s rule read from the listing's classification form (decision 4), since a
project's table carries no LF-Tag.

## Revision trigger

A `restricted` column a subscriber needs through the catalog, which reopens the option not taken; or a
fulfilment shape that `CT-10` and `CT-17` cannot join, such as a data cells filter.
