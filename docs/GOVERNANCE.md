# Data governance — the model

The governance of data in this estate: what each account holds, the systems that describe and control
the lake (the Glue Data Catalog, Lake Formation, the SageMaker Catalog), the LF-Tag ontology, the
classification rules, the grant model, the two designed copy destinations (drop-box in, derived zone
out), and the cycle a data product follows from a Sandbox project to a governed table. The ontology and
the grant model were decided by the user on 2026-08-18 (Stage 5a decisions 1-3, recorded in
[`docs/log/log-stage-05a-data-foundation.md`](log/log-stage-05a-data-foundation.md)). The dimension the
plan called `zone` is `layer`, and `domain` is `businessunit`; stage text predating 2026-08-18 reads
accordingly.

The `security-zone` dimension was withdrawn by the user on 2026-08-19. The ontology has no encryption
dimension: encryption is per account (one data CMK per account, §Encryption), assigned to buckets by
Terraform, and no catalog attribute carries it. Text predating the revision reads `security-zone=zn-lab`
where §Encryption now answers.

*Read with [`docs/plan/stages/stage-05a-data-foundation.md`](plan/stages/stage-05a-data-foundation.md)
(the lake's build steps), [`docs/plan/stages/stage-06f-data-governance.md`](plan/stages/stage-06f-data-governance.md)
(the catalog's measurements and open decisions) and [`docs/plan/conventions.md`](plan/conventions.md)
(naming). The applied grants are registered in [`docs/AWS_STATE.md`](AWS_STATE.md) §"Lake Formation
grant register". §"The development cycle of a data product" rests on Stages 7 to 10 and 19: Stages 7 to
10 are done and Stage 19 is in progress, so a sentence about a step not yet run names that step.*

## Accounts — where each thing lives

The account is the only hard boundary (`README.md` §Account segregation), and governance uses it on two
axes: the lake sits on the ownership axis, in one account that holds state and no compute (D22); the
places code runs sit on the lifecycle axis, Sandbox → Staging → Production (D17, D20). The SageMaker
Unified Studio domain sits with the lake, a registry and never a runtime (D26). The Sandboxes are
associated with it, and Staging and Production since 2026-11-11, each holding one deployment project
(Stage 19 decision 6 (b), step 4.2).

```mermaid
flowchart LR
    subgraph DG["Data Governance · ownership axis · D22, D26<br/>no user compute · no interactive sign-in"]
        LAKE["the lake: raw · curated · dropbox · artifacts · logs<br/>Iceberg on S3 · alias/awsds-data-data"]
        GLUE["Glue Data Catalog + Lake Formation<br/>LF-Tags · registrations · the grant register"]
        DOM["SMUS domain awsds-studio<br/>SageMaker Catalog · profiles · blueprints"]
        CRAWL["crawlers · optimizers<br/>awsds-data-catalog-maintenance · D27"]
    end
    subgraph SBX["Sandbox · one per business unit · D35<br/>the only interactive account · D17"]
        PRJ["SMUS projects: apps · dev/ and shared/ · project databases<br/>awsds-sandbox-smus-projects"]
        SLK["awsds-sandbox-lake<br/>per-group prefixes · Stage 16"]
        SCAT["Glue Data Catalog<br/>resource links raw, curated"]
    end
    subgraph STG["Staging · Workloads · D20 · Stages 9, 19"]
        SMIR["deploy-staging · the application under test<br/>its tables, created by its runs<br/>the lake read in place, read-only"]
    end
    subgraph PRD["Production · Workloads · Stages 7-10, 19"]
        SUP["GitLab · runners · ECR · CodeArtifact · D14"]
        JOB["deploy-production · MWAA Serverless · the product listed<br/>awsds-prod-job-exec · awsds-prod-outputs · resource links"]
    end
    GLUE ==>|"LF/RAM share · read · TBAC · INT-03"| SCAT
    GLUE -.->|"LF/RAM share · read + governed write · Stage 9"| JOB
    GLUE -.->|"LF/RAM share · read only · Stage 9 decision 3"| SMIR
    DOM ==>|"account association · blueprints provision here"| PRJ
    DOM -.->|"association since 2026-11-11 · one deployment project"| SMIR
    DOM -.->|"association since 2026-11-11 · one deployment project"| JOB
    CRAWL -->|"schema inference"| LAKE
    SBX -.->|"the persona · PutObject only · drop-box"| LAKE
    JOB -.->|"writes curated · empties the drop-box"| LAKE
    PRJ -->|"git · graduation · D21"| SUP
    SUP -->|"the promotion pipeline · the CI/CD CLI deploys · Stage 8"| SMIR
    SMIR -->|"the gate · Deployment Manager"| JOB
```

| Account | Holds, on the governance side | Reaches the lake | In the domain |
|---|---|---|---|
| Data Governance | the lake buckets (§Persistence), the lake's Glue Data Catalog, Lake Formation with the LF-Tags and the D13 registrations, the drop-box, the crawlers (D27), the domain and the SageMaker Catalog. No user compute, no interactive sign-in (D22). Stage 6f decision 1's pilot added the publishing project `governed-lake`, a `Tooling` environment with spaces off, and the VPC its template requires (step 11, 2026-10-26); its rollback removed them on 2026-12-02 (11.12) | owns it | hosts it; the portal's catalog calls run here as `awsds-data-studio-domain-execution` (measured 2026-09-13) |
| Sandbox | the projects' apps, the projects bucket `awsds-sandbox-smus-projects`, a Glue Data Catalog of its own holding each project's databases and the resource links to `raw` and `curated`, and the sandbox lake `awsds-sandbox-lake`, outside Lake Formation by design (Stage 16) | read, through the TBAC share and the local re-grants (§Grants), which name the persona role: no project role holds one (Stage 6f 0.7). No project reads a lake table by the catalog road since its rollback (6f 11.12, 2026-12-02); `eighth-experimentation`'s subscription to `curated.trades` was fulfilled by DataZone and read from its query editor on 2026-10-26 (6f 11.9, 11.10). `eighth-experimentation`'s warehouse access role holds `DESCRIBE` and `SELECT` on the lake catalog's `governed_trades` alone, the governed warehouse's share, read through Redshift (Stage 9 9.7, 2026-10-25). The one write is the persona's `PutObject` into the drop-box | associated; every project of the `experimentation` profile provisions here |
| Staging | its own Glue Data Catalog, with resource links to `raw` and `curated` (Stage 9 4.1) and `deploy-staging`'s database `app_etl`, which the release's runs fill (D20 as amended 2026-11-17) | read, through the TBAC share and the local re-grants to the job role, `DESCRIBE` and `SELECT` alone (Stage 9 decision 3, D20 as amended 2026-10-22, `TM-25`). The project role holds no lake grant, so release F's run reads its inbox (Stage 19 decision 22 (a)) | associated since 2026-11-11: `deploy-staging` imports the release's catalog unlisted (Stage 19 decisions 6 (b) and 19 (c)) |
| Production | the supply chain (D14), the job execution role, the chains that start the workflows (`production/chains/`, Stage 10), `awsds-prod-outputs`, a Glue Data Catalog of its own with resource links to the lake (Stage 9 1), and `deploy-production`'s database `app_etl`, the product's home (Stage 19 decisions 6 (b) and 12) | read and the governed write as the job role, the producer path (Stage 9 2); the drop-box pickup (D25). The project role holds no lake grant (Stage 19 decision 22 (a)) | associated since 2026-11-11: `deploy-production` lists the product's asset since `v0.5.2` (2026-11-16); its data product is release G's (Stage 19 decisions 20 (b) and 26 (b)) |

The Staging and Production rows describe Stage 9, whose data slices were applied on 2026-10-22, and
Stage 19's deployment projects, created on 2026-11-11.

**The warehouse adds a store to two of those rows** (D40). **`Sandbox`'s exists since 2026-09-20** ([Stage 5b](plan/stages/stage-05b-redshift-serverless.md) pass 1); **Production's namespace exists since 2026-10-23** ([Stage 9](plan/stages/stage-09-deployment-targets.md) 9.1), with the `governed` database and the schema `trades` (1 TB, owner `gov_trades_owner`, the roles `gov_trades_rw` and `gov_trades_ddl`) since 2026-10-24 (9.3). **What the brief calls
a *base* is a Redshift `schema`** (`objectives.md`, 2026-09-20), so the Redshift `database` is only a class
container and every grain below is per schema. `Sandbox` gains `awsds-sandbox-warehouse` with one `sandbox`
database of themed schemas, outside Lake Formation like the sandbox lake beside it;
`Production` gains `awsds-prod-warehouse` with the `governed` database, inside Lake Formation through a
datashare Data Governance registers as a federated database (Stage 9 decisions 5 and 14). `Data Governance` gains **nothing** — a Redshift Serverless workgroup needs subnets, that account has
no VPC by decision, and the same absence that sends INT-13 to its manual fallback sends the warehouse to the two
accounts whose VPCs carry traffic. `Staging` gains nothing either: it reads the governed lake through its share, and
a warehouse it has no writer for would hold nothing of its own.

## Persistence — the buckets

Two bucket families, split by the account line. "Who may read" is expressed by a different mechanism on
each side: in the lake it is Lake Formation and the bucket policies; in the consumer accounts it is a
CMK's key policy (D31 — the project CMK since D19's 2026-08-26 revision, the account data CMK before it).
Both tables carry a delete column: in a governed store, who may remove data is as designed a fact as who
may write it.

### The lake — Data Governance account

All five live in the Data Governance account, encrypted SSE-KMS under that account's data CMK
(§Encryption), versioned, public access blocked, and undeletable while the `Data` OU SCP is attached
(`DenyLakeDeletionAndDeregistration`), so every name below is permanent. No object expires: the only
lifecycle rule is the module's 90-day expiry of noncurrent versions. At the object grain, delete exists
at two points, both in the table; one of them is still Stage 9's.

| Bucket | What it holds | Who writes | Who reads | Who deletes |
|---|---|---|---|---|
| `awsds-data-dropbox` | `raw`-layer files published by users for pipeline consumption | Interactive-OU personas, `PutObject` only (§Drop-box) | the crawler (schema); the Production job, Stage 9 | the Production job, Stage 9 — the pickup that empties the letterbox. The writer holds no delete, no read-back, no list |
| `awsds-data-raw` | untreated bases — copies of legacy-system data | the governed producer path only (Stage 9's write share; nothing writes today) | consumers via LF (both layers are readable — data engineers develop the raw→curated ETL) | nobody — no principal holds `s3:DeleteObject`; whether Stage 9's producer path needs one is that stage's to write |
| `awsds-data-curated` | transformed bases, built by ETL routines from `dropbox`+`raw` | the governed producer path only (Stage 9) | consumers via LF — the primary read surface | the maintenance role, on `warehouse/*` only (`CompactCuratedWarehouse`): Iceberg compaction rewrites data files and removes the superseded ones (D27) |
| `awsds-data-artifacts` | non-tabular artifacts that must live under the lake's governance. No designed writer is wired yet: the bucket exists from Stage 5a's four-bucket set, and its first writer is named by the pipeline stage that needs it (8/9 — Stage 9's *model* artifacts live in Production, not here). Since 2026-08-20 it holds a handful of Athena result/metadata objects under `athena-results/`, written by `InfrastructureAccess` in-account queries during the sample-row load — an incidental writer, gone since pass 4e closed in-account Athena the same day | — (none today) | — | — |
| `awsds-data-logs` | the Stage 11 CloudTrail data-event trails, delivered cross-account under `AWSLogs/<account>/` | CloudTrail (from Stage 11 on) | Stage 11's detection tooling | nobody today — a retention rule, if one ever arrives, is Stage 11's to write |

`raw` and `curated` are LF-registered locations — access only through Lake Formation (D13). `dropbox`,
`artifacts` and `logs` are not registered: plain IAM/bucket-policy control (D13's non-registered class).

### The derived zone — the SMUS project path

The lake's exit side, seen as persistence. Until 2026-08-26 it was `awsds-<env>-derived`, one designed
bucket per consumer account with three prefix families (`results/`, `derived/${aws:userid}/`,
`scratch/`), applied at Stage 5a pass 4 through the `consumer-data` module.
[D19's revision of that date](plan/decisions/D19-derived-zone.md) removed it: Stage 6 step 2.4's reading
found the Tooling blueprint already builds, per project, an enforced results location and a mounted
working folder, and the user kept the service's. The old zone's who-does-what table is D19's and the
module history's.

The derived zone is `awsds-<env>-smus-projects` — one bucket per Interactive member account (Stage 6,
`sagemaker-prereqs` v0.3.2), the tree inside it managed by SMUS as `<domain-id>/<project-id>/<scope>/`:

| Scope | What it holds | Who writes | Who reads | Who deletes |
|---|---|---|---|---|
| `<project>/dev/` | the project's system outputs — its enforced Athena workgroup writes query results to `dev/sys/athena/` (`EnforceWorkGroupConfiguration = true`, measured 2026-08-26), connectors beside it; the portal's file uploads under `dev/local-uploads/<epoch-ms>/`, each folder the location of the Glue table the upload created; `dev/data/catalogs/`, the `LocationUri` of a database created in the portal (both measured 2026-09-12) | the project role (Athena stages results with the querying session's credentials — always the project role in SMUS) | project members, through the project role; Athena through Lake Formation, because the scope is LF-registered (below); the laptop via a per-project S3 Access Grant (`docs/SMUS.md` §S3 item 1a) | nobody today — no lifecycle rule reaps a current object, and a deleted project keeps its prefix (measured; open question 25) |
| `<project>/shared/` | the project's working files — mounted as the shared folder in JupyterLab and Code Editor (the old `scratch/` role, at project grain) | the project role | idem | the project role (ordinary working-folder semantics, SMUS's) |

Where it stands against the removed zone's design differences:

- the CMK is the **project CMK**, `alias/awsds-<env>-project` — the §Encryption exception, and since the
  re-homing also D31's carrier: its policy names the datazone service principals, the domain execution
  role and the project roles — not the persona, not the approver (whose own `kms:Decrypt` deny is D31's
  surviving half);
- nothing expires — the one difference that is a gap rather than a design, and it is open question 25:
  the removed zone shed at 30 days so a copy was never permanent; this bucket holds the same class of
  data indefinitely, orphaned project prefixes included. The bucket is Terraform's, so a rule is addable
  without touching what SMUS manages;
- the write/containment grain is the project, not the person — Stage 5a decision 6's grain one level up;
  per-write attribution is Stage 11's data events;
- `<project>/dev/` is LF-registered and `shared/` is not (measured 2026-09-12). SMUS registers the
  `dev/` scope when it creates a project, with the project role as registration role and hybrid access
  off, and deregisters it when it deletes the project, leaving the prefix. The service grants over that
  scope, and over the databases and tables a project creates, to every IAM principal and Identity
  Center user of the account under a condition naming the project (`docs/SMUS.md` §S3 item 1b). Athena
  reads a table under `dev/` with credentials Lake Formation vends. A direct S3 call is decided by IAM,
  the managed policies' principal-tag scope (`<bucket>/<domain-id>/<project-id>/*`, `docs/SMUS.md` §S3
  item 1), the project CMK and S3 Access Grants over the project prefix.

Stage 11 inherits the bucket by name (Macie scan scope, data-event trail map — `./aws/dlp.py` `DP-4`
reads it): Stage 11 cannot discover a destination nothing points at, and an orphaned prefix is invisible
to any scope written from the live project list.

## Encryption — one data CMK per account

Every data bucket encrypts SSE-KMS under the data CMK of the account it lives in — decided 2026-08-19 by
the user, replacing the `security-zone` dimension. One alias pattern, `alias/awsds-<env>-data`: the
lake's five buckets under `alias/awsds-data-data` in Data Governance; `alias/awsds-sandbox-data` carries
the sandbox lake (Stage 16), and carried the derived zone until D19's 2026-08-26 revision removed it;
`alias/awsds-dev-data` was destroyed with `development/data/` at Stage 6b step 2.4, and Stage 9 creates
Staging's (`alias/awsds-staging-data`) and Production's (`alias/awsds-prod-data`, that stage's re-read).
The state buckets' AWS managed key `aws/s3` (Stage 12 decision due 6, in place of Stage 2's `tfstate`
keys since 2026-12-04), the PKI key (D36)
and each Interactive account's project CMK (`alias/awsds-<env>-project`, Stage 6 — the SMUS projects
bucket `awsds-<env>-smus-projects` and the blueprint-provisioned volumes sit under it since 2026-08-22;
its key policy carries the documented SMUS statement set and is
`terraform-modules/sagemaker-prereqs/kms.tf`'s; Staging and Production hold one each since 2026-11-11,
for their deployment project, Stage 19 step 4.4) are separate objects: "the account's data CMK" is one
key per account for *data*, not a merger of every key in the account. A key that also served Terraform
state and every other job in the account could not express "who may read derived data" (D31). The
lake's own `logs` bucket *is* data and sits under the data key.

The binding is mechanical and per bucket: each bucket's default-encryption configuration points at the
account key (the `s3-bucket` module's `kms_key_arn`), so a bucket belongs to exactly one key and the key
boundary is a bucket boundary. A writer can still put an object under another key, which no bucket
statement refuses: a SageMaker processing job whose `ProcessingOutputConfig` names no `KmsKeyId` uploads
under the AWS managed key `aws/s3`, over the bucket's default, and any principal the bucket policy admits
reads that object without the data key's grant (`EXC-22`, read 2026-10-25 in `awsds-prod-outputs`). No
catalog attribute is involved anywhere in the chain.

What the single key costs (Stage 5a decision 3's deviation): INT-10's key grants — the Production job
role and the maintenance role need the drop-box's key — land on the account key, so at the KMS layer
those principals reach every lake bucket. The drop-box's isolation therefore rests on the S3 statements
and Lake Formation alone; the KMS layer separates accounts, not buckets. Revision trigger: the first
dataset whose blast radius argues for a key of its own — S3 Bucket Keys make re-keying a bucket-level
change, not a migration.

The consumer key is not the lake's key. Sharing the lake's key across the account line was declined
(2026-08-19) on a measurement: `AllowProductionPickupDecryptViaS3` on the lake key grants `kms:Decrypt`
to `awsds-prod-job-exec` with no bucket scoping — only `kms:ViaService=s3` and the role ARN — so a
consumer's derived zone under that key would put Production's job role over that account's materialised
`restricted` copies, with S3 as the only remaining barrier. It would also put a cross-account KMS
dependency under a local working bucket. Per-account keys close both.

D31 is what the per-account key delivers: the key policy in each consumer account delegates
administration to the account root while withholding every cryptographic action, so no IAM policy in
the account can grant `Decrypt` behind it. Since `consumer-data-v0.6.0` it names no persona, and every
use of the key is a statement the calling slice adds: in Sandbox, the sandbox lake's access role through
S3, and any principal whose IAM allows it through Redshift Serverless, the one delegation to IAM
(`sandbox/data/`). The copies, and the project roles that read them, moved to the project CMK with D19's
2026-08-26 revision (§The derived zone).

The rule's origin (withdrawn 2026-08-19, the user's revision): encryption entered the ontology on
2026-08-18 as the LF-Tag `security-zone` (one value, `zn-lab`), on the premise that the tag carried the
key. It never did: an LF-Tag attaches to catalog objects and gates TBAC grants; a CMK is assigned to a
bucket by Terraform; no AWS mechanism connects the two, and no TBAC expression ever used the tag. The
tag, its `zn-lab` value and the `ASSOCIATE` grant on it were removed, and the keys were renamed from
`awsds-<env>-zn-lab` to `awsds-<env>-data` — the same key objects, an alias rename, no re-encryption,
no cost change.

## Catalogs — the Glue Data Catalog, Lake Formation and the SageMaker Catalog

The systems that describe and control the lake, and the word "catalog" names two of them: the first
holds the objects, the second the permissions over them, the third the business view of them.

| | Glue Data Catalog | Lake Formation | SageMaker Catalog (DataZone V2) |
|---|---|---|---|
| Holds | databases, tables, schemas, S3 locations, resource links; since 2026-11-29, a lineage graph of its own ([`catalog.md`](plan/runbooks/catalog.md) §L) | grants on those objects, LF-Tags, registered locations, data cells filters | assets, listings, data products, glossaries, metadata forms, subscriptions, lineage nodes, domain units |
| Scope | one per account and Region | one per account and Region | the domain, across its associated accounts and Regions |
| In this estate | the lake's, in Data Governance; each consumer's own, holding resource links and, in Sandbox, the projects' databases | the register's TBAC shares from Data Governance; the conditioned grants SMUS writes in Sandbox | the domain `awsds-studio` in Data Governance; the Sandboxes associated, and Staging and Production since 2026-11-11, one deployment project each (Stage 19 4.2, 4.6) |
| Written by | Terraform, the crawlers (D27), the engines, the SMUS provisioning role and the project role | Terraform (the register), the SMUS service roles | the portal, as `awsds-data-studio-domain-execution`; in the deployment projects, the CI/CD CLI's catalog import and the `publish` task, as Production's project role (Stage 19) |
| Its question | what tabular data exists, and where | who may read which database, table, column and row | what the data means, who owns it, who asked for it and who approved |

A publish writes to the third column only (measured 2026-09-13). Access reaches the second column when a
subscription or a Share is fulfilled (INT-23: a subscription measured across accounts on 2026-10-22, a Share inside one account on 2026-11-14), and Lake Formation answers every query,
whichever column the request came through.

A data product, the lake and a warehouse are different things. A data product is a catalog object, a
set of assets under one listing, and stores nothing. The lake is where the governed tables live,
Iceberg on S3 in the lake's Glue Data Catalog. A Redshift warehouse is a store and an engine: it reads
the Glue Data Catalog through its auto-mounted `awsdatacatalog` database, read-only, and a namespace
reaches the catalog under Lake Formation either registered as a federated catalog or through a Lake
Formation-managed datashare mapped to a federated database, the shape this estate built (Stage 9 decision 5).
Stage 21 measured the first in Sandbox for one sitting each on 2026-11-23 and 2026-12-04: Redshift and Athena
read a table through it, Athena through a managed workgroup at 128 RPU, and Spark did not
([`redshift.md`](plan/runbooks/redshift.md) §E).

**A warehouse is built — the Sandbox one since 2026-09-20 — and the `RedshiftServerless` blueprint stays
disabled** ([D40](plan/decisions/D40-redshift-warehouse.md)): [Stage 21](plan/stages/stage-21-redshift-s3-data-products.md)
configured it in Sandbox for one sitting, 2026-11-22 and 23, with base and maximum locked at 4 RPU, and removed
it. [`objectives.md`](plan/objectives.md) carries the
requirement since 2026-09-20 and its wording is what this section implements: Redshift is a **second possible
engine**, the lake stays the **warehouse of record**, *"the governance model does not fork"*, and *"the
controls do not change — Redshift is one more execution environment"*, not a new class of reader. Two rules
follow and they are requirements rather than readings: a **governed** Redshift database is read by whoever the
grant register already admits, **through Lake Formation**, and it is therefore never reached by a SageMaker
connection; the **per database × project** grant is the sandbox class's rule and *"the only new rule here"*. The distinction is the whole of that decision: what D26
and D12 refused was a warehouse **any project member could provision in one click**, which the blueprint's
unconfigured create puts on a price-performance target with no base and a 512-RPU maximum (`SUP-378`). What
exists instead is **one warehouse per account that has one**, written by
Terraform at the documented floor of 4 base RPUs with a usage limit in the same apply, reached by a SageMaker
project through a **connection** to an existing compute resource — the same shape Stage 16 used for the
sandbox lake. Two classes of database, on the two axes this file already separates:

| Class | Account | Written by | Under Lake Formation | Stage |
|---|---|---|---|---|
| **sandbox** — themed **schemas** in the `sandbox` database | `Sandbox` | SageMaker project roles, per **schema × project**, and one schema may be shared by several projects | **no, and the catalog is bypassed entirely** — `objectives.md` (2026-09-20) grants the project role directly and lets a member create tables freely in the schema, which carries a **1 TB `QUOTA`** and is owned by a **non-login database user**, never by a project. Like `awsds-sandbox-lake`, outside Lake Formation by design | [5b](plan/stages/stage-05b-redshift-serverless.md), [6h](plan/stages/stage-06h-redshift-connection.md) |
| **governed** — the `governed` database | `Production` | `deploy-production`'s project role since 2026-11-16, as the user `IAMR:user-project@<project id>` holding `gov_trades_rw` (Stage 19 decision 16 (b), verification xxxii), `awsds-prod-job-exec` before it (9.4); into tables the pipeline's DDL job creates, owned by `IAMR:awsds-deploy-prod` (9.4) | **yes** — a Lake Formation-managed datashare, `trades_lf`, mapped to the federated database `governed_trades` in Data Governance (Stage 9 decision 5's shape (ii), decision 14) | [9](plan/stages/stage-09-deployment-targets.md) step 9 |

**Two things the first build corrected, both measured 2026-09-20.** *Ownership is a user, not a role*:
`CREATE SCHEMA … AUTHORIZATION` takes a database **user** and answers `user "<name>" does not exist` when
given a role, so a shared schema is owned by a non-login user created for the purpose and the grants live on
a role — which is what keeps the relation many-to-many. And *layer 1 admits one project*: AWS's admission tag
`AmazonDataZoneProject` is a **single-valued tag key**, on the workgroup and on the namespace alike, and its
only alternative is `for-use-with-all-datazone-projects=true`, which admits every project in the account. So
the per schema × project grain is real at layer 3 and the compute-admission gate in front of it is not; that
tension arrives with the **second** project, and 6h decision 8 (a) settles it with the wide tag: the second
project is still a map entry, for its access role and its `5439` rule, and the tag admits it to the compute.

Consequences this file has to carry rather than leave to a stage:

- **The two classes are governed by different systems, by requirement.** A governed schema is a Lake Formation
  resource; a sandbox schema is **outside the catalog altogether**, and what stands between two schemas there
  is a **role per schema**, granted to each admitted project, with the schema's **1 TB `QUOTA`** bounding how
  much may be written into it. Two projects sharing one schema is the normal case, not the exception. Reading a sandbox schema
  as if the register described it is the mistake to avoid: it does not, and `WH-13` is what says so.
- **A Redshift `GRANT` is a fourth permission system**, beside IAM, Lake Formation and S3 Access Grants. It
  carries no LF-Tag, it is not readable by `list-permissions` — only from `SVV_*` inside a database session —
  and nothing in a Terraform plan shows it. It gets its own register table in
  [`docs/AWS_STATE.md`](AWS_STATE.md) rather than a row beside the LF grants.
- **Sharing a sandbox schema grants read-across, and nothing more.** The schema's role carries `USAGE,
  CREATE` and nothing at table level, so a table belongs to the database user that created it, and another
  project reads it only through a default privilege written for that creator: `SELECT`, never `INSERT` or
  `DROP`, and widening it is [6h](plan/stages/stage-06h-redshift-connection.md) decision 8's. Measured
  2026-10-10 on the first tables a project wrote, and with two projects in `lab` on 2026-11-22 (6h 5.2b):
  the second read the first's table through the default privilege, the first was refused the second's, and
  neither wrote or dropped the other's. The account's second project, `test-experimentation` (2026-10-15),
  was D41's `test` stage until 2026-11-11 ([Stage 19](plan/stages/stage-19-smus-native-data-product.md)
  decision 19 (c)). `sandbox/warehouse/`'s map held it from 6h decision 8 (a) on 2026-11-22 to 2026-12-04,
  its `GRANT` on `lab` lived that one step and was revoked, and its deletion was decided on 2026-12-04 (6f
  10.2).
- **A sandbox schema's grantee is a project, by convention.** The Data page, and a notebook that first
  assumes the project's access role, reach the database as one per-project user; a notebook that connects
  directly reaches it as a per-person user SMUS creates, holding nothing (6h decision 8a, measured
  2026-10-10). So the database attributes work to a project, never to a person, while CloudTrail still
  names the person on every door, the chained session included (6h verification xv, read 2026-10-17).
  The SQL itself would be in the warehouse's audit export, which carries nothing while a workgroup exists
  (`EXC-16`), so [Stage 11](plan/stages/stage-11-dlp.md) has no Redshift feed to build on yet.
- **The governed class is the first governed store outside Data Governance**, which is D22's line. The
  datashare Data Governance registers and grants is the compensation (Stage 9 decisions 5 and 14), so **the
  Lake Formation grants keep one grantor**; the `GRANT`s inside `governed` are Production's. Withdrawing a
  reader is a Lake Formation revoke in Data Governance. Production's `REVOKE` of the share shuts every
  reader at once and leaves each grant standing, so the next re-grant restores them all (Stage 9 xxiv,
  measured 2026-10-26).
- **A sandbox schema is D19's shape in a fourth store**: a project can write into it anything it can read,
  a governed copy included. The copy is not prevented; the destination is inside the perimeter, under the
  account's own data CMK, and Lesson 1 applies — a copy somewhere less governed is not a hole to be closed.

Stage 6f step 8 wrote the institutional pattern this half-implements, and
[`plan/institutional-delta.md`](plan/institutional-delta.md)'s warehouse row carries what is still missing:
one permission system over both storage engines, which is exactly what the sandbox class does not have.

### Glue Data Catalog

The technical catalog: a regional, per-account metadata store with the hierarchy database → table
(schema, S3 location, format) → columns. Everything that queries the lake — Athena, Glue, EMR — reads
schemas from it; the lake's tables are Iceberg, which is catalog-native (table state lives in the
catalog plus metadata files, so no crawler ever points at one). A resource link is a local database
object pointing at a database in another account's catalog, the consumer side of every share here.

Its role in the plan: the single source of what tabular data exists, and the substrate every Lake
Formation permission attaches to. Databases in the lake's catalog: `raw`, `curated` and `dropbox` — the
letterbox's metadata home (§Drop-box); its bucket stays unregistered. Crawlers (under
`awsds-data-catalog-maintenance`, D27) infer schema only where it arrives from outside — the drop-box
and the raw zone. In Sandbox's catalog a project's databases are written by the SMUS provisioning role
and its tables by the project role (`docs/SMUS.md` §S3 item 1b). The business catalog is a storey on
top; this catalog remains the foundation.

### Lake Formation

What it provides, in the order this plan uses it:

1. **Registration** of S3 locations — turns "whoever holds `s3:GetObject` reads the files" into "the
   engine asks Lake Formation" (the mechanism behind D13);
2. **The permission layer** — grants at database/table/column grain (row filters arrive at Stage 11),
   in two attribute-based forms (§Access control);
3. **LF-Tags** — the attribute system below, with inheritance and tag-based grants (LF-TBAC);
4. **Cross-account sharing** through RAM — how Sandbox reaches the lake (INT-03; Development's share
   was revoked on 2026-09-06 at Stage 6b step 2.3), with the version-4 parameters `DL-5` defends
   (INT-11).

Its role: the enforcement point. Execution roles hold no S3 permission on registered prefixes, so every
tabular read goes through an LF-aware engine and meets the grants — what makes the fine-grained access
objective a control rather than a decoration (D13). A principal's effective permissions are the union of
every grant it holds, named-resource and LF-Tag alike, data filters included, and a request has to pass
both IAM and Lake Formation (`docs/REFERENCES.md`, Lesson 28).

### SageMaker Catalog

The business catalog, an Amazon DataZone V2 domain: `awsds-studio`, in Data Governance (D26). Its unit
of work is the project: a project owns what it publishes, its members approve who reads it, and every
project is provisioned into an associated account: the experimentation projects into Sandbox, and
since 2026-11-11 one deployment project into each of Staging and Production (`docs/SMUS.md`). What it
offers, and where each stands here:

| Feature | What it is | Here |
|---|---|---|
| Asset and listing | a catalog entry for a Glue table, a Redshift table or view, or a custom asset type; *publish* creates the listing other projects search | `house-price` published 2026-09-13, metadata only, no grant written; it and `my-data-product` over it were unpublished and deleted on 2026-12-04 (6f 10.2). The first lake table, `curated.trades`, was Stage 6f step 11's, published by `governed-lake` on 2026-10-26 and withdrawn on 2026-12-02 (11.12). The first table a workflow creates, `app_etl.trades_notional`, listed since 2026-11-10 (Stage 19 pass 1), and in Production by `deploy-production` since `v0.5.2` (2026-11-16) |
| Business metadata | business names and descriptions, generated on request, glossary terms, metadata forms, a README per asset | the metadata form type `classification`, a `String`, created 2026-11-10 and carried from the asset to its listing (Stage 19 decision 4, verification iv), and a table a data product lists alone takes the product's (decision 4 extended 2026-11-23); the generation off on every lake source (Stage 6f decision 3, 2026-10-27, `CT-5`) |
| Data product | a set of assets published and subscribed as one | `my-data-product`, 2026-09-13 to 2026-12-04; `trades-notional`, created and published 2026-11-14 over `app_etl.trades_notional` (Stage 19 pass 2); Production's is release G's `publish` task (Stage 19 decision 26 (b)) |
| Subscription | a consumer project requests, the owner project approves, DataZone fulfils: a Lake Formation grant in the table's account for a managed asset (INT-23), an EventBridge event for an unmanaged one, whose owner grants | across accounts on 2026-10-22 ([Stage 18](plan/stages/stage-18-staging-deployment-project.md) 7.2, revoked the same night): `SELECT` under the subscribing project's context, a RAM share of the producer's whole catalog, Data Catalog resource-policy statements and a resource link, each by its side's project role. The catalog road's, from Data Governance to Sandbox, approved and fulfilled 2026-10-26 (6f 11.8, 11.9). Inside one account on 2026-11-14 (Stage 19 verification vi): `SELECT` to the account's `IAMPrincipals` under the consumer's context, by the owner's project role, and a resource link by the consumer's, no RAM share and no catalog policy. An S3 Object Collection, inside one account on 2026-11-23 (Stage 21 5.4, 5.6): an S3 Access Grant on the producer project's location to the consumer's project role at the collection's prefix, written by the owner's project role, `READ` for a product's subscription and `READWRITE` when the request on the collection's own listing asked for write; `GetDataAccess` vends the producer role's sessions under a session policy (`SUP-481`), and `catalog.py` `CT-20` explains each grant by its subscription. A product of a Redshift table and a view, inside one account on 2026-11-22 (Stage 21 2.5): nothing in either namespace, its grants failing *"Secret ARN can not be null or empty"* while both portals read it shared (`SUP-469`); what a fulfilled one writes, a datashare and a view by the asset's page, is unmeasured |
| Direct Share | the owner gives an asset (S3, Glue, QuickSight) to chosen projects, users or groups; for S3, without a subscription request. For a Glue-table data product it is a request the owner makes for the project, accepted at creation with no reviewer (measured 2026-11-14, `SUP-362`) | none on the lake (Stage 6f decision 5, 2026-10-27, `CT-11`); the owner's Share of `trades-notional` to `test-experimentation`, 2026-11-14 (Stage 19 pass 2) |
| Lineage | OpenLineage nodes from instrumented engines and from publishing (§Data lineage) | two nodes, an asset and its listing, written by the publish of 2026-09-13. The first engine's events on 2026-10-19: 12 from a Glue job in Staging's project, through a `datazone` endpoint (Stage 18 7.1, `SUP-097`); since 2026-11-10 the Glue job's lineage is linked to `app_etl.trades_notional` (Stage 19 decision 10, pass 1) |
| Domain units and authorization policies | who may create projects, glossaries and forms, and where; one unit per business data domain in the institutional pattern | Stage 6f step 9, `institutional-delta.md` |

What it does not do: grant by an LF-Tag. DataZone documents no LF-TBAC support for the Glue assets it
manages, and its grant is a named-resource grant (§Access control). Publishing wrote nothing to Lake
Formation (measured 2026-09-13), and a published asset showed no tag on 2026-09-18, though it had none
to show (Stage 6f 4.1). From Stage 6f decision 1 (2026-10-26, the user's, as a pilot) to its rollback
(6f 11.12, 2026-12-02) a lake table published in the catalog was also reached through DataZone's grants,
which prevailed over the TBAC model for what entered that way (§Grants, the catalog road); every other
read of the lake stays the register's.

## LF-Tags

An LF-Tag is a key-value pair Lake Formation uses to control data access by attribute: data is grouped
and protected through these labels instead of being permissioned per table or column.

An LF-Tag is assigned to databases, tables and columns. Assignments inherit downward — database → its
tables → their columns — unless overridden at the lower level. The Glue Data Catalog holds the objects;
Lake Formation holds the tags, the inheritance and the grant evaluation.

| Tag key | Description |
|---|---|
| `classification` | Information classification for **DLP** purposes |
| `layer` | Where in the data pipeline the dataset sits — its maturity degree |
| `businessunit` | The owning business unit — **reserved**, no values at N=1 |

A third key, `security-zone`, existed 2026-08-18/19 and was withdrawn — encryption is per account and
carries no catalog dimension (§Encryption).

Assigning LF-Tags to datasets is the Governance Manager's responsibility.

### `classification`

| Value | Meaning |
|---|---|
| `public` | public data — could be published without harm |
| `internal` | ordinary working data |
| `restricted` | leakage causes real damage |
| `personal` | contains identifiable-person data (LGPD scope) |

The default-grant rule: `public` and `internal` carry a read-only grant for all users by default. Every
other classification is denied by default — access exists only through an explicit, enumerated grant
(§Grants).

`classification` says how sensitive a thing is, not whether it is a thing people read; the default grant
therefore carries a `layer` gate as well (§`layer`, §Grants). The drop-box is the case that proved it:
it carries `classification=internal` for the fail-open reason below, and a grant written on
`classification` alone would have shared the letterbox (found 2026-08-19, at the apply).

Unclassified `raw` bases receive `classification=internal` by default: the `raw` database carries the
tag and new tables inherit it. This is the fail-open choice (2026-08-18, against the fail-closed
recommendation), so ETL development is not gated per dataset; its consequence is that an unclassified
arrival is readable by every user until someone reclassifies it, and the detective backstop (Macie)
only arrives at Stage 11.

`curated` carries no database default: tables there are classified explicitly at creation. An untagged
curated table matches no TBAC expression and is invisible to the default grants — fail-closed by
absence, the designed asymmetry between the two registered layers.

### `layer`

| Value | Meaning |
|---|---|
| `dropbox` | data supplied as unstructured user files |
| `raw` | untreated bases — legacy-system copies |
| `curated` | transformed bases, built by ETL from `dropbox`+`raw` |

`layer` states pipeline position and gates the default read at one point: the default consumer share is
gated on `layer ∈ {raw, curated}`, and `dropbox` is outside it. The consumers read `raw` and `curated`
— the raw-zone deviation argued in [`docs/plan/institutional-delta.md`](plan/institutional-delta.md) —
and never `dropbox`, a letterbox rather than a layer people read from (§Drop-box). Which catalog
database holds the drop-box crawler's inferred tables is fixed at Stage 5a pass 1.

### `businessunit`

Reserved. No values while N=1; when the second business unit arrives (D35), its values join
the ontology and carry per-unit segregation — settled 2026-08-17: no separate `unit` key, and decoupled
from encryption, which is per account (§Encryption).

## Access control — LF-TBAC and named-resource grants

LF-TBAC (Lake Formation Tag-Based Access Control) manages Data Lake permissions through the LF-Tags.
Permissions are granted by matching tags between the data and the principal's grant, instead of per
database, table or column:

1. **Tag the data** — a resource receives an LF-Tag (e.g. a table gets `classification=restricted`);
2. **Tag the grant** — a principal is granted permissions over a tag *expression*
   (e.g. "may `SELECT` where `classification=restricted`");
3. **Lake Formation matches them** at query time: expression satisfied → access; otherwise denied.

TBAC is the default method here. Named-resource grants (per table/column) stay available for the
exceptions hybrid access mode covers (Stage 5a step 6.3) — used, they are recorded like every grant. The
catalog road was the other place they lived (§Grants): a lake table published in the SageMaker Catalog
was granted by DataZone, named, at each approved subscription (Stage 6f decision 1, 2026-10-26, to its
rollback by 11.12 on 2026-12-02).

Lake Formation's other attribute-based form, ABAC, puts the attribute on the caller's session instead of
on the data: a named-resource grant under a Cedar condition. SMUS writes it for every project
(`context.datazone.projectId == <project-id>`, [`docs/SMUS.md`](SMUS.md) §S3 1b). DataZone documents a
subscription fulfilment as a named-resource grant, with no LF-TBAC support for the Glue assets it
manages; across accounts it carried the subscribing project's `context.datazone.projectId` (Stage 18 7.2, 2026-10-22), and inside one account the same condition on a grant to the account's `IAMPrincipals` (Stage 19 verification vi, 2026-11-14). Lake Formation
evaluates a principal's permissions as the union of its grants, named-resource and LF-Tag alike
(`docs/REFERENCES.md`), so a tag on a table neither gates nor blocks a named-resource grant. The forms
meet in one account's Lake Formation without reading each other: the register holds TBAC, and a
named-resource grant on a lake table belongs to the catalog road (§Grants, Stage 6f decision 1).

| | LF-TBAC, the register's form | Named-resource grants, the catalog's form |
|---|---|---|
| The attribute sits on | the data: an LF-Tag on a database, table or column | the caller's session, in the grants SMUS writes: `context.datazone.projectId` (measured 2026-09-12); a fulfilment's condition is the subscribing project's, across accounts (2026-10-22) and inside one (2026-11-14) |
| The grant | `[principal, tag expression, permissions]`, standing, reaching every object that carries the tags | a named database, table or location, per project or per approved subscription |
| Written by | Terraform: `data-governance/data/` and the consumer slices | the SMUS provisioning role at project creation (measured); DataZone at fulfilment, as each side's project role (measured across accounts 2026-10-22 and inside one 2026-11-14) |
| Governs here | the lake, `raw` and `curated` | a project's own databases and its `dev/` scope in Sandbox; from Stage 6f step 11 to its rollback (11.12, 2026-12-02), the lake tables published in the catalog, for the projects that subscribed |
| The control | the tag and the expression | the project id the condition reads, which every session of the project role read so far met, a person's, `SYSTEM`'s and a Glue worker's with no session tag (Stage 18, 2026-10-21/22), so it comes from the role (inferred); for a subscription, the owner project's approval |
| Recorded in | the grant register, `AWS_STATE.md` | no register row: `DL-14` reads the registrations, and `./aws/catalog.py` `CT-7` and `CT-8` read the grants a SMUS principal holds (14 on 2026-10-18, all on project-owned objects) |

## Grants

A grant is the triple `[principal, tag expression, permission list]`.

The permission vocabulary (what the third element can contain):

| On | Permissions |
|---|---|
| tables | `SELECT`, `DESCRIBE`, `INSERT`, `DELETE`, `ALTER`, `DROP` |
| databases | `DESCRIBE`, `CREATE_TABLE`, `ALTER`, `DROP` |
| registered locations | `DATA_LOCATION_ACCESS` (create tables pointing into them) |

Any of them can carry the *grantable* option (permission to re-grant). Every cross-account grant carries
it (corrected 2026-08-19, at the apply that needed it). A cross-account grant lands on the account;
nothing inside that account can use the share until its own data lake administrator passes it on to a
local principal, and an administrator can only pass on what it received with the option — AWS states it
as an imperative (`docs/REFERENCES.md`). Without it the share applies cleanly, appears in RAM, shows up
in the consumer's catalog, and can never be granted to anybody. It is not a delegation of the share: a
resource shared with an account may be granted only to principals in that account, never onward to
another account or to an organization. Stage 9's two-step (account-level grant, local regrant to the
job role) is the shape of every share here; what remains particular to Production is the governed write
in its permission list.

The receiving account has a prerequisite of its own, which is not a grant and is easily mistaken for a
broken one (measured 2026-08-19, both consumers at once): an account with no data lake administrator
does not see a shared resource at all. Its RAM holds the share, `ACTIVE`; its `glue:GetDatabases` and
`list-lf-tags` return nothing. An empty consumer catalog therefore has two causes that look identical —
the share never arrived, or the account is not yet a Lake Formation account — and only the RAM side
separates them. Every consumer account carries its own `aws_lakeformation_data_lake_settings`: an
administrator, the `Parameters` map carried explicitly (INT-11 — the resource replaces the whole
structure), and the two `Create*DefaultPermissions` cleared before its first local catalog object
exists, because they act at creation time.

**The principals** (who the first element can be): the consumer accounts — `Sandbox Account 1`;
`Staging Account`, read-only since Stage 9 4.1 (decision 3, 2026-10-22), which left the list on
2026-09-06 as `Development`; Production, with the read and the governed write (Stage 9 2.1); plus one
more per business unit at N>1 (INT-03's N+2) — for the cross-account shares; inside accounts, the persona permission-set roles;
`awsds-data-catalog-maintenance` for catalog work; from Stage 6, the project execution roles; from
Stage 9, `awsds-prod-job-exec` (read + the governed write), and a project's warehouse access role on the
governed share it reads through Redshift (9.7); from Stage 19, each deployment project's role on its own
product database. Lake Formation gives a table's creator its permissions and nobody else (Lesson 75):
`app_outputs`, where the deploy roles created tables and `InfrastructureAccess` held `DROP` on them,
was removed from both targets with release T's Terraform path (Stage 19 item 31, 2026-11-17). LF-Tags never gate the read/write direction
— the verbs in the permission list do; the tags say what the data *is*.

**The grain.** Entitlement follows the toolset's own practice: grants go to roles and projects, assumed
by people and services — the unit the whole chain (IAM, Lake Formation, SMUS projects) is built around.
Per-user attribution is not a target of this design (Stage 5a decision 6, 2026-08-18): where a per-user
option exists — TIP on the SQL engines, `${aws:userid}` prefix scoping in the derived zone — it is
mapped and priced at Stage 5a pass 2 as exploration, adopted only if it earns its place (TIP's documented
cost: remote access stops working). The objective's "who may read what" is met at the grain of the
assumable role/project.

The surfaces that could express a per-person grant (verification viii, written at pass 2):

| Surface | What it can express per *person* | What it costs | Status |
|---|---|---|---|
| **LF row/column filters** (data cells filters) | Nothing by itself. A filter attaches to a principal, and the principal Lake Formation sees is the role — so a filter on a role shared by four people applies to all four. It becomes per-user only when the surface below carries a user identity into the engine | — | **available, wrong grain alone**; Stage 11 narrows *within* the restricted grants using it |
| **Trusted identity propagation (TIP)** | The real lever: carries the Identity Center user into Athena, Redshift, Glue and EMR (since 2025-09), so LF sees the human and a filter becomes per-user. Enabled per project profile — `enableTrustedIdentityPropagationPermissions` | **Remote access stops working** (documented). JupyterLab and Visual ETL resolve through the project role either way, so it buys the SQL path only — a two-grain design | **not adopted.** Stage 6 decision 2 records which yields; remote access favoured by default (open question 13) |
| **`${aws:userid}` prefix scoping** (derived zone, D19/9.2) | Per-user on the write side — a copy can be materialised only under its author's prefix; the read was left at the persona grain (applied pass 4c, following decision 6), so a colleague can read a colleague's copy. Containment of where a copy lands, not separation of who may read it | An IAM condition per statement — cheap, and already the derived zone's shape | **adopted on the write half only**, as containment rather than as entitlement — the per-user `s3:GetObject` scoping 9.2 offered was declined with the grain decision |

Read together: the only surface that makes Lake Formation see a person is TIP, it reaches one of the
two paths people use, and its price is an objective this project holds. The derived zone's
per-principal write prefixes are what remains genuinely per-user, and they govern the copy rather than
the source (Lesson 1).

**The default grants** — the standing expressions that implement the classification rule:

- `[each consumer account, layer ∈ {raw, curated}, DESCRIBE]` on databases — the container, metadata
  only;
- `[each consumer account, layer ∈ {raw, curated} AND classification ∈ {public, internal}, SELECT +
  DESCRIBE]` on tables — the rows, read-only, granted once per consumer;
- everything else (`restricted`, `personal`) travels only on explicit TBAC grants to enumerated
  principals, each recorded in the stage log and in the grant register.

Two expressions rather than one on `classification ∈ {public, internal}` alone (corrected 2026-08-19,
at the first apply against a catalog that carried tags):

- the `layer` gate keeps the drop-box out. The drop-box database carries `classification=internal` —
  decision 1's fail-open rule for user-supplied arrivals — so the classification-only expression matched
  it, and the letterbox whose contract is *write, never read back* would have been shared read-only to
  both consumers. The rows would still not have arrived (the drop-box bucket is unregistered, so a query
  falls back to plain IAM and no consumer holds `s3:Get` on it), but the metadata would have;
- the database grant must not carry the classification gate. `curated`'s database has no
  `classification` at all (fail-closed by absence), so an expression naming `classification` does not
  match it — and a database that does not match cannot be resource-linked, which is the whole consumer
  side. The classification gate belongs where the rows are.

The value lists in the applied grants are written literally, not read from the ontology: they are a
subset, and a new `layer` or `classification` value must not join a consumer share by inheritance.

Every applied triple is registered in [`docs/AWS_STATE.md`](AWS_STATE.md) §"Lake Formation grant
register" — one row per grant, written in the same sitting as the grant, the discipline `POLICIES.md`
keeps for policy statements. It carries the catalog's own operational grants from Stage 5a pass 1; the
governance manager's grants landed at pass 2, the first cross-account grants — the TBAC expressions
above — at pass 3, and each consumer account's own re-grants at pass 4.

### The catalog road

Decided by the user on 2026-10-26 as a pilot ([Stage 6f](plan/stages/stage-06f-data-governance.md)
decision 1, shape (b)), in the user's words: *"vamos priorizar a solução nativa do SMUS, mesmo que isso
implique em não utilizar as LF-TAGS"*. A lake table published in the SageMaker Catalog is reached by
subscription: a consumer project requests, the publishing project's owner approves in the portal, and
DataZone fulfils with named-resource grants, so no Terraform apply is owed per grant. For what enters
this way, those grants prevail over the TBAC model, and the rule above that keeps named-resource grants
for exceptions does not apply to them. The TBAC shares stay whole for every reader they already reach.

| | On the catalog road |
|---|---|
| The publisher | `governed-lake`, a project provisioned into Data Governance from the profile `lake-publishing`, owned by the Governance Manager (6f step 11); deleted 2026-12-02 (11.12) |
| What Terraform declares | the publisher role's `DESCRIBE` on the table's database and `DESCRIBE` and `SELECT` with the grant option on each published table, one list in `data-governance/data/publishing.tf`; the two SMUS service roles as Lake Formation administrators, which the first environment in the account writes anyway |
| What DataZone writes, at each approval | `SELECT` on the table to the consumer account's `IAMPrincipals` under the subscribing project's `context.datazone.projectId`, a RAM share of the lake's whole catalog to that account and per-resource Data Catalog policies on its `catalog`, `database/*` and `table/*/*` (`glue get-resource-policies`), the account's policy staying absent, all as the publishing role (measured 2026-10-26, 6f 11.9); in the consumer account, a resource link and `DESCRIBE` on it to the project's context (Stage 18 7.2's shape, measured across accounts on 2026-10-22) |
| The control | the owner project's approval, with no direct Share on a lake listing (6f decision 5, 2026-10-27); the publisher's grant option bounds what DataZone, or any session of the publishing role, can regrant |
| Recorded in | the grant register by class: DataZone's subscription is each fulfilment's record (6f decision 2, 2026-10-27). `./aws/catalog.py` `CT-10` fails on a grant on a published table that neither `publishing.tf` nor an approved subscription explains, `CT-11` on an access act that skipped the owner's approval, and `CT-7` on any other SMUS grant on the lake |
| Out of it | `restricted` and `personal` data, on a table or on a column (6f decision 2): `data/publishing.tf` refuses such a table at plan, `CT-12` reads the live tags, and the TBAC rule above stays their only path. AI name generation, off on every source over the lake (6f decision 3, `CT-5`) |

The pilot is one `internal` table, `curated.trades`, subscribed by `eighth-experimentation`; what DataZone
wrote was read before anything widened (6f step 11.11, 2026-10-27). **Rolled back 2026-12-02** (6f step
11.12): both subscriptions revoked, the listing withdrawn, `governed-lake` deleted, and the publisher's
grant and the two seats destroyed. No lake table is on the catalog road, and the TBAC shares are the
lake's one path. The rows above stand for the road's return, which needs `data-governance/publishing/`
restored first.

## Drop-box

The ingestion letterbox: the only governed path for a file to enter the lake from the work accounts. The
writer (a scientist in Sandbox) may only `PutObject` into dated prefixes — no read-back, no list, no
delete. The crawler (maintenance role, D27) reads it to infer schema. The Production job (Stage 9) reads
and deletes — a letterbox nobody empties fills up.

Three principals, three statements, nobody holding two of the three — the asymmetry is what keeps the
drop-box from becoming a general-purpose exchange bucket (D18/D25). Own bucket `awsds-data-dropbox`,
under the account's data CMK (decision 3 — the KMS trade is §Encryption's). Re-uploading a corrected
file is an ordinary overwrite (`PutObject` covers it; versioning keeps the prior copy internally); the
writer's confirmation is the API response, since read-back does not exist.

The writer's permission is two-sided, because the write crosses the account line (Stage 5a pass 4c,
2026-08-19). The three statements above are the resource half; cross-account evaluation also requires
an allow in the writer's own identity policy, so `DataScientistAccess` carries the mirror — `PutObject`
on the dated prefix, plus `GenerateDataKey`/`Decrypt` on the lake's data key via S3 — in
`identity/sso/`. Each half is scoped by the other: the bucket policy names the persona roles, the
permission set names the one prefix and the one key. The identity half grants no read-back, no list, no
delete.

Measured 2026-08-20 (Stage 5a pass 4d), from a persona session with the tunnel up: `PutObject` into the
dated prefix succeeds, and `GetObject` on that same object, `ListObjectsV2` on the prefix and
`DeleteObject` on it are each denied — all three implicitly, because nothing grants them rather than
because a rule intervenes. The delete is the verb that carries the D18 argument: a writer that can
retract is a writer that can launder, so "put-only" is a claim about retraction as much as about
reading. Two consequences:

- The write needs a third allow, not two. The bucket policy, the identity policy and the lake CMK's key
  policy all fire on one call, because the drop-box is SSE-KMS and S3 calls `kms:GenerateDataKey` with
  the caller's credentials. This term is invisible on failure — it surfaces as a KMS error against the
  S3 call — and legible only in a successful `PutObject`'s `SSEKMSKeyId`.
- The letterbox's collector is Stage 9's `awsds-prod-job-exec`, whose pickup first ran on 2026-10-23
  and consumes CSV objects alone. The writer cannot clean up after itself by design, so anything the
  pickup does not consume stays until a deliberate `InfrastructureAccess` cleanup, as the proof objects
  `EXC-02` declared did until 2026-10-24. This is the drop-box working, not failing; the crawler that
  would at least catalogue the arrivals has no demander (open question 19).

The catalog half of the asymmetry: the drop-box has a catalog database and a crawler, so it has metadata
that a grant can reach even though its bucket holds nothing a consumer may read. The controls that keep
the letterbox shut on that side are not interchangeable:

| | What it does | What it does not do |
|---|---|---|
| **the `layer` gate** in the default share (§Grants) | keeps `layer=dropbox` out of every consumer grant — the control | — |
| **the unregistered location** — `awsds-data-dropbox` is not registered with Lake Formation | a query falls back to plain IAM, and no consumer persona holds `s3:Get` on the bucket, so no row is ever vended | it does not hide the metadata: table names, schema and S3 paths travel with a catalog grant |
| **`classification=internal`** on the database | states the sensitivity of user-supplied arrivals, fail-open (§`classification`) | it is not a statement that the drop-box may be read, and reading it as one is what produced the near-miss |

The near-miss (2026-08-19): the default share was written on `classification` alone, and applied
literally it matched the drop-box database. Nothing would have leaked — the second row above holds —
but the metadata would have travelled.

## Derived zone

Query results are the copy the design manages rather than forbids — saving results is the job
(Lesson 1). The designed destination is the SMUS project path
([D19 revised](plan/decisions/D19-derived-zone.md), the user's decision, 2026-08-26) —
`awsds-<env>-smus-projects/<domain-id>/<project-id>/<scope>/`, one folder per project, the tree managed
by the service. Until that date it was `awsds-<env>-derived` with three prefix families; Stage 6 step
2.4's reading found the Tooling blueprint already provisions, per project, an enforced Athena workgroup
(results to `dev/sys/athena/`) and a mounted `shared/` folder — the same shape, one per project, by the
service's hand — and two designed destinations for the same class of data is what the enforced-location
argument forbids. The user kept the service's.

The six practices, as they stand on the new home (the re-reading is D19's revision):

- **the output location is not the user's choice** — per project: the project workgroup enforces its
  configuration, and the write scoping is the managed user role policy's principal-tag scope
  (`DomainS3BucketPermissions`) plus S3 Access Grants, both project-grained;
- **per-principal prefixes — withdrawn**: the path has no person grain; the containment grain is the
  project, and per-write attribution is Stage 11's CloudTrail data events;
- **lifecycle expiry — absent, open question 25**: no rule reaps a current object and a deleted project
  keeps its prefix (both measured 2026-08-26);
- **Macie scan scope + data events** (Stage 11) — the projects bucket, by name;
- **classification inherits** — the output of a query over `restricted` data is `restricted`: a written
  norm for people, not something AWS executes (§Data lineage);
- **the CMK is the read control (D31)** — the project CMK, whose policy names the service principals
  and project roles, with the approver set's explicit `kms:Decrypt` deny as the surviving approver-side
  half.

The perimeter contains the copy either way: wherever it lands inside the organization, it cannot leave
it.

## Data lineage

The AWS-native lineage feature arrives with Stage 6's domain: SageMaker Catalog (the DataZone layer)
provides data lineage — OpenLineage-compatible, capturing derivation events from instrumented engines
and drawing the table/column graph in the portal. A Glue job's events reach the domain through a
`datazone` endpoint: 12 from `app-etl`'s Glue task in Staging's project on 2026-10-19 (Stage 18 7.1,
`SUP-097`), and since 2026-11-10 the domain links the job's lineage to the product's asset (Stage 19
decision 10, pass 1). Since 2026-11-29 the Glue Data Catalog keeps a lineage graph of its own, which a
Glue 6.1 job feeds by default and whose relation to the domain's graph no AWS page read states;
[Stage 20](plan/stages/stage-20-dbt-lineage.md)'s pass 9 measures it on `app-etl`'s job
([`catalog.md`](plan/runbooks/catalog.md) §L). Two limitations keep the rule above human:

1. **Lineage records the graph; it does not propagate classification.** It shows that a table derives
   from a restricted source — it does not tag, re-grant or deny the derivative. Auditing aid, not
   enforcement.
2. **Lineage is cooperative instrumentation, not passive observation.** Only event-emitting paths appear
   in the graph; a notebook writing a DataFrame with plain `boto3`/pandas emits nothing and is invisible
   to it.

Classification inheritance on derived data therefore remains: the 9.4 rule (people), the derived zone's
containment (design), and Macie (detection, days later) — in that order.

## The development cycle of a data product

SageMaker Unified Studio is the development tool, the SageMaker Catalog its governance surface, and the
pipeline the only way into a deployment target. The cycle below joins them. Stages 7-10 and 19 build the
pipeline half and Stages 6f and 19 measure the catalog half: a step is dated where it has run and named
by its stage where it has not.

```mermaid
flowchart LR
    A["1 · Sandbox project<br/>notebooks · project tables · sandbox lake<br/>reads the lake through the share"]
    B["2 · SageMaker Catalog<br/>project assets published · business metadata<br/>data products · share and subscribe"]
    C["3 · GitLab, group awsds/<br/>graduation through git · D21<br/>D28 artifacts · schema and proposed tags"]
    R["4 · the register, for a new lake table<br/>curated table declared and tagged<br/>Governance Manager approves"]
    D["5 · Staging · deploy-staging<br/>the CI/CD CLI deploys the bundle · integration tests<br/>the catalog imported unlisted · tables created by its runs"]
    E["6 · Production · deploy-production<br/>Deployment Manager's gate · the CLI deploys<br/>the product in the project's database"]
    F["7 · the lake, Data Governance<br/>rows in a declared table<br/>consumers read through TBAC"]
    G["8 · SageMaker Catalog<br/>Production's product listed<br/>discovery · request record"]
    A --> B
    A --> C
    C --> R
    R --> D
    C -.->|"no new lake table"| D
    D --> E
    E -->|"publish · release F"| G
    E -.->|"the job role · Stage 9 2.4"| F
    F -.->|"the share and the re-grants"| A
    G -.->|"a subscription"| A
```

### Development in the Sandbox

- **The project is the unit.** A data scientist works in a Unified Studio project provisioned into
  Sandbox: JupyterLab or Code Editor on the house image (`docs/SMUS.md`), the project bucket
  `awsds-sandbox-smus-projects/<domain-id>/<project-id>/`, an enforced Athena workgroup, and the project
  execution role every call runs as (`docs/ORGANIZATION.md` §"The families of IAM role").
- **Project data lives in Sandbox's own catalog.** A database created in the portal is a Glue database
  under `dev/data/catalogs/`, written by the provisioning role; an uploaded file becomes an external
  table over its upload folder; the `dev/` scope is LF-registered, and the project's location, databases
  and tables are granted to every IAM principal and Identity Center user of the account under a
  condition naming the project (measured 2026-09-12/13, `docs/SMUS.md` §S3 item 1b). These tables carry
  no LF-Tag, and the register does not name them.
- **The lake is read from here, never written.** The TBAC share reaches the account and the local
  re-grants make it readable (§Grants); they name the persona role, and a project role holds none
  (Stage 6f 0.7). A project reads a lake table only by the catalog road, which serves none since the
  pilot's rollback on 2026-12-02 (6f 11.12); `eighth-experimentation` read `curated.trades` through it on
  2026-10-26 (6f 11.10). The one write toward the lake is the
  drop-box's `PutObject` (§Drop-box).
- **The sandbox lake is the group's own store**: `awsds-sandbox-lake`, per-group prefixes, wired to a
  project as an S3 connection, outside Lake Formation by design; moving data between it and the lake is
  a deliberate act ([`docs/plan/runbooks/sandbox-lake.md`](plan/runbooks/sandbox-lake.md)).
- **Nothing promotes out of Sandbox.** Work graduates through git into a repository (D21); Stage 8 step
  2.4 makes `layers.py` refuse any pipeline profile that applies a `sandbox/` slice.

### Publishing and sharing inside the domain

- **Publish is a catalog act.** *Publish to Catalog* creates an asset and a listing; a data product
  groups assets under one listing. Neither touches Glue, Lake Formation or S3 (measured 2026-09-13).
- **A data product's name is the domain's.** `CreateDataProduct` refuses a name another project holds,
  as its API reference states, and every stage shares the one domain: a promoted product's data product
  belongs to one project, Production's for Stage 19's (decision 26 (b); measured 2026-11-16,
  `SUP-369`).
- **Business metadata is the owner project's.** Business names and descriptions, glossary terms,
  metadata forms and the README are edited on the asset by the project that owns it; a glossary is owned
  by the project that creates it and visible to the domain (Stage 6f 4.2). A published asset showed no
  LF-Tag on 2026-09-18, though that asset had none to show (Stage 6f 4.1); until a lake table is
  published, `classification` in the catalog is description for people, and the tag is the control
  (Lesson 5).
- **Access between projects is the catalog's own.** A consumer project subscribes, the owner project
  approves, and DataZone writes the grant for a managed asset as the owner project's role (INT-23, measured across accounts on 2026-10-22 and inside one account on 2026-11-14). For a
  project's own tables this is the designed mechanism, since the register does not reach them, and from
  Stage 6f decision 1 (2026-10-26) to its rollback (6f 11.12, 2026-12-02) it was also how a published lake table was read (§Grants, the catalog road). The Governance Manager approves as a member of the owner
  project or through `GovernanceManagerAccess`'s domain ownership; which policy decides is Stage 6f 4.3. A member acts as the project role in the portal, whose query editor reads the project's tables (Stage 18 6.1, 7.2), so that route reaches rows D31 keeps from the persona.
- **The domain is the boundary.** Publish, subscribe and Share work inside one domain. Staging and
  Production are associated to it and each holds a deployment project since 2026-11-11
  ([Stage 19](plan/stages/stage-19-smus-native-data-product.md) decision 6 (b), steps 4.2 and 4.6).
  Production lists the product's asset since `v0.5.2` (2026-11-16), creates its data product from
  release G, and approves what Sandbox subscribes to; Staging imports the catalog unlisted; neither
  target subscribes to anything: the `Workloads` SCP denies the request (decision 13 (b)).

### Promotion — Sandbox → Staging → Production

- **The repository is the promotion vehicle** (D21, D28, D41). The application is a SageMaker application
  on the `app-etl` template in the GitLab group `awsds/` (Stages 7-8), and the deployable set is D28's
  artifact classes, carried by the repository and its bundle, never by the portal: the image, the
  workflow definitions, the code their tasks read from S3 and the catalog's export. In each target the
  CI/CD CLI creates the workflows in the deployment project, which runs them as its project role, and
  `<env>/chains/` holds each chain's state machine and schedule (Stage 19 decision 6 (b), release F). The
  application's own cycle, from a space to Production, hand by hand, is
  [`plan/runbooks/sagemaker-application.md`](plan/runbooks/sagemaker-application.md).
- **The pipelines** (Stage 8): the `dev-env` pipeline releases the runtime image behind the Dev Env
  Steward's gate; the application pipeline tests, lints and builds the image and the application's code
  package on a release tag, then has the CI/CD CLI make the bundle from the tag's files, deploying and
  running nothing in Sandbox (Stage 19 decision 19 (c)), and stores the bundle in Production's releases
  bucket, which the tag's GitLab release names, before Staging (Stage 8 step 2.5, decisions 19 and 20);
  the promotion pipeline waits at a manual gate (decision 28), has the CI/CD CLI deploy that bundle into
  `deploy-staging` as `awsds-deploy-staging` (`staging-deploy`), imports its catalog unlisted
  (`staging-catalog`) and runs the integration tests (`staging-test`), the release's first run, with
  `staging/egress/` raised and destroyed by the user around the leg (decision 27); it pauses at the
  Deployment Manager's manual gate (`production-gate`) with the test results in front of them, deploys
  into `deploy-production` as `awsds-deploy-prod` (`production-deploy`) and lists the asset
  (`production-catalog`).
- **A workflow is authored in the application repository** (Stage 10 steps 2.1-2.2, D41): the CI/CD CLI
  deploys it into the Sandbox `dev` project and bundles it, `awsds-workflows lint` checks it against what
  the targets' boundary refuses before the deploy, and in each target the CLI creates it in the deployment
  project, where MWAA Serverless runs it as the project role, started by its chain's state machine.
- **Staging reads the lake in place.** It holds the governed lake read-only through the LF-Tag share
  Sandbox holds and writes only its own catalog, buckets and key (Stage 9 decision 3, D20 as amended
  2026-10-22); its tables are the ones the release's runs create in `deploy-staging`'s `app_etl` (D20 as
  amended 2026-11-17). Release F's run reads its inbox, as every stage's does, and the governed read
  returns in a later release with a lake read for each project role (Stage 19 decision 22 (a), item 32);
  the integration test then meets the definitions, rows and grants Production reads, `restricted`
  excluded or filtered (`TM-25`).
- **Production writes the product into its deployment project.** Since release F (`v0.5.2`,
  2026-11-16) the Glue job runs as `deploy-production`'s project role and writes
  `app_etl.trades_notional`, an Iceberg table of the project's database, which the `publish` task lists
  in the SageMaker Catalog (Stage 19 decisions 2, 6 (b) and 20 (b)); the project path is the product's
  home (decision 12), and its input is the inbox's sample until the governed read returns (decision 22
  (a)). The job execution role keeps the read and the governed write through Stage 9's share, regranted
  locally (Stage 9 2.1-2.3), the path 2.4's producer job wrote `curated.trades` through on 2026-10-23.
  Production's local outputs, model artifacts among them, stay in Production (Stage 9 1.1).

### Assigning the LF-Tags

The rite below ran once, for `curated.trades`: declared with `classification=internal` in
`data-governance/data/` before its first write, written by Stage 9 2.4's producer job on 2026-10-23, and
published by `governed-lake` on 2026-10-26 (6f step 11), then withdrawn on 2026-12-02 (11.12). It is
`curated`'s, where a governed table lands;
a product a deployment project creates is a project table, classified by Stage 19 decision 4's form. A
`raw` table is catalogued by the raw crawler (D27) and
inherits `classification=internal` from its database, readable through the default share until the
Governance Manager reclassifies it (§`classification`).

A curated table exists before its first write. Production's write grant carries `DESCRIBE`, `SELECT`,
`INSERT`, `DELETE` and `ALTER` and no `CREATE_TABLE` (Stage 9 2.1), so the table and its tags are
declared in the register; a table without `classification` matches no expression and is invisible to
every consumer (§`classification`), so the tag is part of the product's delivery. Nothing in the portal
or the pipeline assigns one: publishing wrote nothing to Lake Formation (measured 2026-09-13), the
project role holds no lake grant (Stage 19 decision 22 (a)), and the job role holds the producer grants
and nothing else on the catalog (Stage 9 2.3).

| Moment | Act | Whose hand | Recorded in |
|---|---|---|---|
| The product is designed, in Sandbox | the table's schema and its proposed classification, column overrides included, go into a merge request on the versioned schema source (Stage 9 decision 3) | Data Scientist | the merge request |
| Before the promotion that first writes the table | the table and its tags are declared in `data-governance/data/` (`aws_glue_catalog_table`, `aws_lakeformation_resource_lf_tags`) from that source, and Staging's mirror takes the same definition (Stage 9 4.1) | the Governance Manager approves the classification; the infrastructure user applies as `awsds-infra-data`, inside `DL-5`'s bracket, and as `awsds-infra-staging` | the producer README, a row per tag assignment, in the same sitting; the grant register when a grant changes |
| The promotion | the job writes the rows, and no grant changes | the pipeline, behind the Deployment Manager's gate | the pipeline run |
| After the first write | while the catalog road stands, the table is published in the SageMaker Catalog with its business metadata (Stage 6f decision 1, shape (b); the pilot published `curated.trades` at step 11 and was rolled back at 11.12), and the table joins `data-governance/data/publishing.tf`'s list, which grants the publisher | the Governance Manager, owner of the publishing project (`governed-lake` until 11.12); the infrastructure user applies the publisher's grant | the catalog; the producer README and the grant register |
| Any later time | reclassification, a tag change in the register under the same approval. A table moved to `restricted` leaves the default share at the apply, with no grant edited | the Governance Manager approves; the infrastructure user applies | the producer README |

Who may open a merge request on the schema source is not decided; Stage 9 decision 3 recommends keeping
the source in the repository. The Governance Manager also holds `ASSOCIATE` on both tag keys (Stage 5a
pass 2) and can tag by hand, the path for the crawler's `raw` tables. On a table the register declares,
a hand change is outside the code: the slice's next plan is expected to show it as drift and an apply to
restore the declared value (unmeasured).

What changes in the infrastructure, per new curated table:

- **In the register**: its declaration and its tags.
- **In the consumer grants, nothing for a `public` or `internal` table**: the standing expressions on
  both sides of the share (§Grants) reach it the moment it carries the tag, which is what TBAC buys. A
  `restricted` or `personal` table, or a column tagged `restricted` as `sample_trades.counterparty` is,
  stays out of the default share and is read only through an explicit TBAC grant to enumerated
  principals, one register row each.
- **In Production, nothing** while Stage 9 2.1's write grant covers `curated`'s tables as a set; a grant
  naming tables would take a row per product.
- **In the catalog, one grant per published table** while the catalog road stands, none since 6f 11.12
  (§Grants, the catalog road): the publisher's, in `data-governance/data/publishing.tf`. Every
  subscription after it is DataZone's grant, with no apply.
  A table with `restricted` or `personal` data, on the table or on a column, is never published (Stage
  6f decision 2, 2026-10-27): the slice's plan refuses it.

The Governance Manager's place in the cycle is the taxonomy and the tags (this section), the approval
of every tag and data grant in the register, and the approvals in the catalog (`docs/ORGANIZATION.md`
§"Governance Manager user"); no compute anywhere in it. The persona sees the catalog and never the rows.

---

*Stages: [stage-05a-data-foundation.md](plan/stages/stage-05a-data-foundation.md) ·
[stage-06f-data-governance.md](plan/stages/stage-06f-data-governance.md) · Grant register:
[AWS_STATE.md](AWS_STATE.md) · Plan core: [GENERAL_PLAN.md](GENERAL_PLAN.md)*
