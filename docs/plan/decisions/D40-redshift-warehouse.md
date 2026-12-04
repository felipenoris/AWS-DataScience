# D40 — A Redshift Serverless warehouse beside the lake, built by hand and never by blueprint

**Status:** Decided (2026-09-19, user; the requirement written into
[`objectives.md`](../objectives.md) on 2026-09-20, which settled three readings this file had made on its
own — see below): the estate gets a Redshift Serverless warehouse, at the documented
floor of **4 base RPUs**, holding two classes of database — **governed**, written only by a Production
workload, and **sandbox**, written by SageMaker project roles under a grant made per database × project.
The `RedshiftServerless` and `LakehouseCatalog` **blueprints stay disabled**, and the D26/D12 argument that
disabled them is unchanged.

**In one line:** what D26 and D12 refused was a warehouse **any project member could provision in one
click**, and refusing that is compatible with building **one** warehouse whose capacity, cost ceiling and
grants are written down here.

**Related decisions:** [D12](D12-budget-ceiling.md), [D13](D13-lake-formation-enforcement.md),
[D17](D17-interactive-vs-runtime.md), [D22](D22-data-governance-account.md),
[D26](D26-unified-studio.md), [D31](D31-approver-read.md), [D35](D35-sandbox-cardinality.md)

**Referenced by stages:** [Stage 5b](../stages/stage-05b-redshift-serverless.md),
[Stage 6h](../stages/stage-06h-redshift-connection.md), [Stage 9](../stages/stage-09-deployment-targets.md),
[Stage 11](../stages/stage-11-dlp.md) (the audit-log feed), [Stage 12](../stages/stage-12-observability-finops.md),
[Stage 21](../stages/stage-21-redshift-s3-data-products.md) (the blueprint's workgroup and the federated catalog,
measured)

---

## What is being reversed, and what is not

`docs/SMUS.md`'s blueprint table carries `RedshiftServerless` as a **Never**, on the strength of D26 and
D12, and `docs/GOVERNANCE.md` said *"No warehouse is built here"*. The user asked for a warehouse on
2026-09-19 and the requirement was written into `objectives.md` on **2026-09-20**
([Stage 5b](../stages/stage-05b-redshift-serverless.md) step 0.0). Reading the exclusion's own words decides
how much of it has to go.

**The requirement is a revision of a sentence that already named a warehouse** — *"Use AWS Glue Data Catalog
with data stored on S3 buckets, using ICEBERG format, as Data Warehouse"* — and the revision keeps it:
**Redshift is a second possible engine, the lake stays the warehouse of record, and the governance model does
not fork.** So this decision extends D13, D22 and the producer path rather than re-opening them, and three of
its readings stopped being assumptions on 2026-09-20:

- *"A query engine is a choice per workload, not per estate"*, with Athena the default — so a governed schema
  with no workload Athena served badly is this decision's own revision trigger, restated by the brief.
- *"One Redshift environment from a data scientist's point of view… where its databases physically live is an
  implementation matter"* — which is what makes the two-account split below **admissible** rather than a
  deviation to be argued.
- *"The controls do not change — Redshift is one more execution environment"*, not a new class of reader. That
  narrows `INT-24` to the mechanisms Lake Formation governs, a federated catalog read by Athena or a Lake
  Formation-managed datashare (Stage 9 decision 5), and rules out the cross-account connection, which would
  have been a second control path over governed data.

D12's argument was a **per-query RPU minimum on top of Athena's bill**, and it is correct: at
**USD 0.36/RPU-hour** in `us-west-2`, four RPUs bill **USD 1.44 for every hour a query is running**
(`docs/PRICING.md` §5, read 2026-09-19). D26's argument was that a blueprint puts the object **one click
from a project member**, sized by the service, with no central cap — the same argument that put
`LakehouseAdmin` in category 2 and `EmrOnEc2` in category 3.

Those two arguments separate cleanly:

| | The blueprint | One hand-built warehouse |
|---|---|---|
| Who creates it | any project member, per project | Terraform, once, in a `[P]` slice |
| How many exist | one per project that asks | one per account that has one |
| Base capacity | the blueprint's default (**128 RPUs** is the service default) | `base_capacity = 4`, in code |
| Cost ceiling | none | `max_capacity` **and** a `redshift-serverless` usage limit with `breach_action = deactivate` |
| Who may write which database | whatever the blueprint grants | a `GRANT` per database × project, registered |

**So the blueprints stay disabled** — the row in `docs/SMUS.md` keeps its `Never` and its `US-3` failure
message, with its trigger reworded to name this decision rather than D26/D12 — and the warehouse arrives
as an *existing compute resource* that a SageMaker project reaches through a **connection**
([Stage 6h](../stages/stage-06h-redshift-connection.md)). That is the same shape Stage 16 used for the
sandbox lake: the portal mounts something Terraform owns, rather than provisioning something nobody sized.

## 4 RPUs, and why the number is not arbitrary

**4 is the documented floor**, and it is available in `us-west-2` — one of the ten Regions AWS lists
(`docs/REFERENCES.md`, the 2026-09-19 Redshift rows). Base capacity takes 4, then units of 8 from 8
upward, so **there is no value between 4 and 8**: the next step up is a doubling of the hourly rate.

What 4 RPUs buys, from the same page: 64 GB of memory, up to 32 TB of Redshift Managed Storage, and a
recommendation of **at most 100 columns per table**. All three are far above this lab.

Two properties of the floor shape the rest of the design:

- **AI-driven scaling is not recommended at 4 base RPUs** — AWS says so explicitly — and yet the
  price-performance target *"is enabled by default for all new Serverless workgroups and is set to
  **Balanced**"*. The default therefore contradicts the recommendation for the only capacity this estate
  uses, so the target is set deliberately rather than left alone.
- **The ratchet.** *"Once you scale your data warehouse beyond 4 RPUs, your data warehouse will continue to
  use more RPUs, and Amazon Redshift won't scale your data warehouse back down to 4 RPUs."* One expensive
  query therefore moves the floor permanently, and nothing in the billing data announces it. This is why
  `max_capacity` is set, why the usage limit exists, and why `ComputeCapacity` gets an alarm
  ([Stage 5b](../stages/stage-05b-redshift-serverless.md) pass 3).

## Nothing at rest, and what makes that stop being true

Compute is metered per second with a **60-second minimum charge**, and a workgroup serving no query bills
no compute — with only Redshift Managed Storage billing at rest, **USD 0.024/GB-month**.

**But "bills nothing" is conditional, so the warehouse is two slices rather than one** (2026-09-20, on the
user's question of whether the compute can be switched off): the **namespace** is `[P]` because it holds the
data, the schemas, the database users, the roles and the `GRANT`s — state no plan re-creates — and the
**workgroup plus its usage limit** is `[E]`, destroyed by `make down` and created by `make up` with
`GROUPS=redshift`, the group of its API endpoint.
**Redshift Serverless has no pause**: `create-workgroup` and `delete-workgroup` and nothing in between, no
stop, no suspend, no zero-capacity setting. So *powered off* means *does not exist* — which is `[E]` by
definition and also the strongest guarantee available, because an object that does not exist cannot receive a
query and none of the three ways below has anything to arrive at. What `make down` does **not** stop is the
storage: RMS bills while the data exists, and a schema filled to its 1 TB quota is 24.58 USD a month with no
workgroup in the account at all.

The three documented ways an idle warehouse bills anyway are all named so an instrument can look for them:

1. **An open transaction.** *"If you don't end or roll back an open transaction, Amazon Redshift Serverless
   continues to use RPUs."* `SESSION TIMEOUT` ends an idle session at 3600 s and an open transaction at
   21600 s — six hours of RPUs, which at 4 RPUs is **USD 8.64**, from one forgotten `BEGIN`.
2. **Connection pooling.** *"Amazon Redshift Serverless treats all incoming queries as billable user
   activity, including lightweight health-check queries sent by connection pools."* A `SELECT 1` keep-alive
   is a billed query.
3. **A cancelled query.** *"If you run a query and cancel it before it finishes, you are still billed for
   the time the query ran."*

None of these is a reason not to build it; each is a reason the cost guards are part of the build rather
than of Stage 12.

## The classes of database, and why they do not share an account

The requirement names two classes. The account is the only hard boundary in this estate
(`README.md` §Account segregation), and the two classes are on the two different axes this plan already
separates:

| Class | Written by | Lives in | Governed by | Stage |
|---|---|---|---|---|
| **sandbox** — themed **schemas** in a `sandbox` database | SageMaker project roles, per **schema × project**, and **one schema may be shared by several projects** | `Sandbox` — `sandbox/warehouse/` | **nothing in the catalog.** `objectives.md` (2026-09-20) has the sandbox class **bypass the catalog and Lake Formation**: access goes directly to the project role, and a member *"creates tables freely inside that schema"*. The grants sit on a **role per schema**, the schema is owned by a non-login role, and its **1 TB `QUOTA`** — which only a superuser may change — is what bounds a free hand | [5b](../stages/stage-05b-redshift-serverless.md) builds the warehouse, [6h](../stages/stage-06h-redshift-connection.md) the first schema |
| **governed** — a `governed` database | a Production workload alone | `Production` — `production/warehouse/` | **Lake Formation**, through the federated registration — *"the governance model does not fork"* | [9](../stages/stage-09-deployment-targets.md) builds both |

> **A Redshift `schema` is what the brief calls a *base***, settled 2026-09-20. So the Redshift `database` is
> only a class container — `sandbox` and `governed`, one per account, no name prefixes — every grain in this
> decision is per schema, and a schema's **thematic name carries no authorization information at all**, which is
> both what lets a schema be shared and what makes `sandbox/warehouse/`'s map the only record of who uses it.

**The asymmetry is a requirement, not a compromise this decision made to save work.** It is the same one
`awsds-sandbox-lake` already carries (Stage 16, a compensated shadow store outside Lake Formation by design):
governed data is governed, and a project's working data is the project's. What makes it safe here is that the
two classes are in two accounts, so *"creates freely"* and *"never written from the sandbox"* are enforced by
the account boundary rather than by a `GRANT` somebody has to keep right.

**One namespace holding both was considered and declined on two documentation readings.** Neither is a
measurement — nothing has been applied — so both are named with the page they come from, and both are
verifications [Stage 5b](../stages/stage-05b-redshift-serverless.md) and
[6h](../stages/stage-06h-redshift-connection.md) have to answer for real.

- **A namespace is not a boundary between its databases.** The cross-database query page says, of an
  unconnected database, *"you have read access only to those database objects"* and, two bullets later,
  *"You can write from databases that you are connected to, and also write from any other database that you
  have permissions to."* The page carries both sentences, so the boundary between a governed and a sandbox
  database in one namespace is **the `GRANT` and nothing else** — no account line, no policy layer, no
  Lake Formation. Lesson 41's shape, on one page.
- **JupyterLab needs the warehouse in the project's own VPC.** AWS: *"If you want to query the Amazon
  Redshift resources using JupyterLab within Amazon SageMaker Unified Studio, the Amazon Redshift resource
  must use the same VPC as the Amazon SageMaker Unified Studio project."* The project's VPC is Sandbox's,
  and **Sandbox does not peer with `VPC-Workloads`** — an absence `docs/NETWORK.md` §3 keeps as a control.
  So a single namespace either sits in Sandbox, putting governed data in the least-governed account against
  D22 and D17, or sits in Production, where no notebook can reach it.

Two warehouses cost no more than one at rest: compute meters per query and storage per namespace, so the
second namespace adds cents, not a second floor.

**What the split costs, and it is a real cost.** A governed warehouse in Production is the **first governed
store outside Data Governance**, which is D22's line. The compensation is that the governed namespace
reaches readers through a **Lake Formation-managed datashare registered in Data Governance's catalog as a
federated database** (Stage 9 decisions 5 and 14, taken 2026-10-22 and 2026-10-24), so Lake Formation
governs its schemas and tables exactly as it governs the lake's — the shape
[`institutional-delta.md`](../institutional-delta.md) already described as the institutional answer, now
half-built. The grantor for those tables is Data Governance, so the Lake Formation grants keep one grantor
without the VPC Data Governance would need to host the warehouse, which was declined for the same reasons
D26 declined it for INT-13: a CIDR, two peerings, a child zone and an `egress/` slice, bought for tidiness.
The `GRANT`s inside the namespace are Production's.

## D13 is not weakened, and the reason has to be written down

D13 says a principal running a query holds **no S3 permission on Lake Formation-registered prefixes**, or
every filter is decoration. A Redshift namespace introduces a new principal — the IAM role attached to the
namespace, which `COPY` and `UNLOAD` run as — and that role is exactly the kind of principal D13 is about.
**It holds no S3 on any lake prefix**, in either account, and its reach into the catalog is whatever Lake
Formation grants it and nothing else ([Stage 5b](../stages/stage-05b-redshift-serverless.md) 2.4). The
auto-mounted `awsdatacatalog` database does not run as it: Redshift calls Glue and Lake Formation as the
session's IAM principal, a project's access role in both measurements (`SUP-139` on 2026-10-25, `SUP-461`
on 2026-11-22), whose policies in `sandbox/warehouse/` hold no S3 action, so it reads a lake table with
the credentials Lake Formation vends it.

Redshift's own read of the Data Catalog is read-only by documentation — *"Queries against the
`awsdatacatalog` database can only be read-only"* — so the warehouse cannot become a write path into the
lake that bypasses the producer path.

## Cost

Measured 2026-09-19 from the Price List bulk API, offer file published 2026-09-11
(`docs/PRICING.md` §5):

| Item | `us-west-2` | `sa-east-1` | Ratio |
|---|---|---|---|
| Redshift Serverless compute | **0.36 USD/RPU-hour** | 0.5976 | 1.66 |
| — at `base_capacity = 4` | **1.44 USD per query-hour** | 2.3904 | |
| Redshift Managed Storage (serverless) | **0.024 USD/GB-month** | 0.043 | 1.79 |
| A workgroup serving no query | **0.00** | 0.00 | |

At the USD 50 ceiling this is **the most expensive thing in the estate per unit of time** — 1.44 USD/h
against the WireGuard host's 0.0052 and the whole `egress/` estate's 0.410. Ten hours of querying in a
month was 14.40 USD at the 40 RPU-hours first applied, roughly a third of the ceiling; it is **3.60 USD** at the 10 in force since 2026-09-20, lowered by the user after one forgotten query reached 26.3 RPU-hours in a single sitting (`log-stage-05b`, the third amendment). The guard is therefore a **hard** one: a usage limit
whose breach action is `deactivate`, not a budget notification (D12's own open defect, which
[Stage 6e](../stages/stage-06e-claude-code-bedrock.md) 8.3 re-opened). Hard for the compute only: a breach refuses every query that needs it, while the 2026-09-20 runaway, a catalog query that runs on the leader node alone, kept running through 5.1's two minutes of breach (`log-stage-05b`, 2026-10-18).

## The blueprint's workgroup and the federated catalog, measured in Sandbox

[Stage 21](../stages/stage-21-redshift-s3-data-products.md) ran both paths this decision keeps closed, each for
one sitting and removed in it. Neither changes this decision.

- **The `RedshiftServerless` blueprint** (Stage 21 decision 1 (b), 2026-11-22 and 23): enabled for
  `test-experimentation` with its base and maximum locked at 4 RPU, the form offering no capacity field. One
  click made a workgroup outside the usage limit, `make down` and `make status`, its deploy granted the portal
  session's database role `sys:superuser` (`SUP-471`), and its subscription target received no grant
  (`SUP-469`). It charged 960 RPU-seconds, 0.10 USD, inside the free trial, and was removed with the blueprint's
  configuration at 2.9, `US-3` green.
- **The federated catalog** (passes 4 and 8, 2026-11-23 and 2026-12-04): the namespace registered to the Glue
  Data Catalog. Redshift reads its tables by `"<database>@<catalog>"` in an IAM session once
  `AWSServiceRoleForRedshift` holds Lake Formation's read-only seat (`SUP-475`). Athena reads through data lake
  access, which makes Glue create a managed workgroup at **128 RPU**, the service default this decision
  refused, under an AWS-owned key and outside every guard above: each Athena statement that reached it billed a
  minute at 128 RPU, 7,680 RPU-seconds or 0.77 USD, 32 times the floor's rate (`SUP-474`,
  [`PRICING.md`](../../PRICING.md) §5). Spark reads through neither endpoint while the spoke has no
  `redshift-data` endpoint (`SUP-516`, `SUP-517`).

The governed class keeps the Lake Formation-managed datashare (Stage 9 decision 5). An Iceberg engine over the
warehouse stays a choice per workload, and its decision rests on these readings: 128 RPU per minute of reading,
an AWS-owned key against `GOVERNANCE.md` §Encryption, a service role among Lake Formation's read-only
administrators, and an interface endpoint for Spark.

## Revision trigger

- **The usage limit fires more than once.** That means the design is under-capacity rather than
  mis-configured, and the question becomes 8 RPUs with a re-priced ceiling — not a bigger limit.
- **A query pattern Athena serves adequately.** If the warehouse's only queries would have run on Athena at
  5.00 USD/TB, the warehouse is paying an hourly rate for a per-scan workload and should go.
- **The governed class stays empty past Stage 10.** A warehouse with one class of database is one
  namespace, in Sandbox, and `production/warehouse/` should not be built to hold nothing.
- **Trusted identity propagation becomes affordable** (open question 13). TIP carries the Identity Center
  user into Redshift, which would replace the per-project database user of
  [Stage 6h](../stages/stage-06h-redshift-connection.md) with a per-person identity — and `--enable-trusted-identity-propagation`
  exists **per connection**, not only per project profile, which is new information against that question's
  premise.

---

*Decision index: [INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
