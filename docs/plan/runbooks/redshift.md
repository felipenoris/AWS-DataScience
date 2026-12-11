# Runbook — Redshift Serverless: the warehouses, their place in SageMaker Unified Studio and their use

| | |
|---|---|
| **Scope** | The estate's Redshift Serverless warehouses, `awsds-sandbox-warehouse` in Sandbox and `awsds-prod-warehouse` in Production, as [`D40`](../decisions/D40-redshift-warehouse.md) decided them: what each is built from and what each setting does, raising and lowering the compute, the cost and its guards, the identities and the database users, a schema and a project's admission to it, SQL from the portal and from a notebook, loading data, the governed class and its datashare, the warehouse in the SageMaker Catalog, the other engines that reach it (Spark, Athena, the Data API) and what it reads of the lake, the network, the upkeep, a failure by its wording, and the instruments. The catalog's side of an asset, a subscription and lineage stays in [`catalog.md`](catalog.md); the sittings of a promotion in [`promotion.md`](promotion.md) §W and §N; an application's repository and pipeline in [`sagemaker-application.md`](sagemaker-application.md) |
| **Operator** | The **infrastructure user** (`felipenoris+infrastructure_user@…`), permission set `InfrastructureAccess`, through the profiles `awsds-infra-sandbox-1` (`Sandbox Account 1`), `awsds-infra-prod` (`Production`) and `awsds-infra-data` (`Data Governance`): every apply, every SQL statement as a namespace's admin, whose secret that identity alone reads, and every reading. The **data scientist**, a member of an admitted project, in the portal's Query editor and in a space. A **Production workload**: the pipeline's DDL job as `awsds-deploy-prod`, and the load job as the project role of `deploy-production` |
| **The rules** | **The compute exists only for a sitting**: Redshift Serverless has no pause, so `make down` destroys the workgroup, the one guard that is not a setting. **The base capacity stays at 4 RPU**: past 4 a warehouse never returns to 4 on its own. **A `GRANT` is SQL and no plan holds it**: it is written in [`AWS_STATE.md`](../../AWS_STATE.md)'s Redshift grant register in the sitting that runs it, and so is its revoke. **A session has two identities**: the IAM principal AWS's services authorize, and the database user Redshift grants to; a grant to one does nothing for the other. **The namespace role holds no policy** (D13): nothing in the warehouse reads or writes S3 as it. **The governed class is written by Production's workload alone and read through Lake Formation**: no project connection, tag or access role points at it. **The `RedshiftServerless` blueprint stays disabled**, and no database user but the admin holds a password. **A cost figure carries the free trial's status**: the trial absorbs the bill to 2026-12-19 in Sandbox and to 2027-01-21 in Production |
| **How a fact is marked** | *Measured*, with its date and the record that holds it (a stage's step or verification, a log, a `SUP-nnn`): it ran in this estate. *Read*, with its date: it was read in AWS's pages, in a policy, in a trail or in code, and nothing here ran it. *Unmeasured*: no record in this estate holds it. A phrase in italics and quotation marks is an API's, a log's or a vendor page's own wording |
| **The picture around it** | [`D40`](../decisions/D40-redshift-warehouse.md), what is and is not built. [Stage 5b](../stages/stage-05b-redshift-serverless.md), the Sandbox warehouse; [Stage 6h](../stages/stage-06h-redshift-connection.md), the connection and its layers; [Stage 9](../stages/stage-09-deployment-targets.md) step 9, the governed warehouse and its datashare; [Stage 19](../stages/stage-19-smus-native-data-product.md), the load as the deployment project's role and a subscribed product read in place; [Stage 21](../stages/stage-21-redshift-s3-data-products.md), a Redshift table as a data product, its lineage and the federated catalog. This file cites their steps, decisions and verifications by number, and their logs hold the runs. The applied grants: [`AWS_STATE.md`](../../AWS_STATE.md), "Redshift grant register". A platform behaviour by its id: [`AWS_SUPPLEMENT.md`](../../AWS_SUPPLEMENT.md), "Redshift Serverless". The network as built: [`NETWORK.md`](../../NETWORK.md); a rate: [`PRICING.md`](../../PRICING.md) §5; the connection's mechanism: [`SMUS.md`](../../SMUS.md) §Connections; the governance model: [`GOVERNANCE.md`](../../GOVERNANCE.md) |
| **Written** | 2026-12-04, from the slices as they stand, the stages' records and logs, and the runbook `redshift-connection.md`, which this file replaces and whose sections O, S, P, U, T, F, J, G and V keep their letters here; no AWS call was made for it |

| Section | Audience | What it holds |
|---|---|---|
| [§A](#a-how-to-read-this-file) | both | the estate's Redshift in one page, the vocabulary, the names |
| [§O](#o-the-pieces) | both | the warehouses, the slices, the layers a project's access crosses, which gate holds on which door |
| [§B](#b-the-warehouses-as-built) | the infrastructure user | the namespace, the workgroup and its parameters, the key and the admin secret, the audit groups, the alarms, the databases and schemas |
| [§L](#l-raising-and-lowering-the-compute) | the infrastructure user | `make up` and `make down`, what a raise re-creates and what survives, changing a setting |
| [§C](#c-cost-and-its-guards) | both | the meters and the rate, what bills while nothing runs, the guards and what each one stops, the free trial, reading a sitting's bill |
| [§I](#i-identities-doors-and-database-users) | both | who may do what in AWS, the roles of a session, the database user each door gives, the roles inside the database |
| [§S](#s-adding-a-schema) | the infrastructure user | the SQL that creates a themed schema, its quota |
| [§P](#p-wiring-a-project) | the infrastructure user | the procedure, layer by layer, and the connection the portal writes |
| [§U](#u-unwiring-a-project) | the infrastructure user | the revokes no plan performs |
| [§T](#t-projects-sharing-a-schema) | the infrastructure user | what a shared schema shares, default privileges |
| [§Q](#q-sql-from-the-portal) | the data scientist | the Query editor and the Data page: the session, what the tree lists, creating a table |
| [§J](#j-sql-from-a-notebook) | the data scientist | the connection through the access role, statements, pandas, what a cell costs |
| [§D](#d-loading-and-unloading-data) | both | the paths data takes into and out of a warehouse, a lake table read in place and copied, a materialized view, and the paths closed by design |
| [§W](#w-the-governed-warehouse-in-production) | the infrastructure user | the governed schema, the DDL job and the load job, the datashare from producer to lake, a revoke and its re-grant |
| [§G](#g-reading-a-governed-share-from-a-project) | both | the pieces a Sandbox project needs to read a governed table, admitting a project, a second governed database |
| [§K](#k-the-warehouse-in-the-sagemaker-catalog) | both | a Redshift data source, its assets, a data product, a subscription, the blueprint's workgroup, lineage |
| [§E](#e-other-engines) | both | each engine's path to a warehouse table: a Glue Spark job over JDBC, the Data API, the federated catalog for Redshift, Athena and Spark, a notebook's Spark session, the connector, dbt, workflows |
| [§N](#n-the-network) | the infrastructure user | the names and what each resolves to, the `5439` path and its security groups, an API call by client and proxy setting, the endpoint group, the paths that do not exist |
| [§M](#m-upkeep) | the infrastructure user | the admin secret's rotation, the audit export, the keys, space, patches, the provider, snapshots, a refused teardown, removing a warehouse |
| [§F](#f-a-failure-by-its-wording) | both | each refusal and symptom, its layer and where it is read |
| [§V](#v-the-instruments) | the infrastructure user | `./aws/warehouse.py` check by check, a SQL session from a laptop, the system views, the trail, the policy simulator, the JupyterLab door's script |
| [§Z](#z-what-is-unmeasured) | both | what no record in this estate holds |

---

## A. How to read this file

### The estate's Redshift on one page

Redshift is a second engine beside the lake, never its replacement: the Glue Data Catalog over Iceberg on S3
stays the warehouse of record, Athena stays the default engine, and a workload asks for Redshift by name
([`objectives.md`](../objectives.md), D40). Two warehouses exist, one per class of database, each in the
account whose boundary enforces the class:

```text
 Sandbox Account 1                                   Production
 awsds-sandbox-warehouse                             awsds-prod-warehouse
   database sandbox  (the sandbox class)               database governed  (the governed class)
     schema lab, …   written by admitted projects        schema trades    written by the release's jobs
   database governed_trades  ◄── consumer of ──┐          datashare trades_lf
     read under Lake Formation                 │                │ GRANT USAGE … VIA DATA CATALOG
                                               │                ▼
 SageMaker projects (domain awsds-studio)      │       Data Governance: the lake's Glue Data Catalog
   Query editor ── sqlworkbench ── access role │         federated database governed_trades,
   notebook ────── 5439 ────────── access role └──────── LF-Tags and tag grants, as for curated
```

A warehouse is a pair of slices. The namespace, layer `[P]`, holds the data, the database users, the roles
and the grants. The workgroup, layer `[E]`, is the compute: it bills 1.44 USD per query-hour at 4 RPU,
nothing while idle, and is destroyed at the end of every sitting. A SageMaker project reaches the Sandbox
warehouse as an existing compute resource through a connection, never through the `RedshiftServerless`
blueprint, and what it may write is decided by a SQL grant per schema and project.

### The vocabulary

| Term | Meaning in this file |
|---|---|
| namespace | Redshift Serverless's data half: databases, schemas, tables, database users, roles and grants, the encryption key, the admin secret. Its storage bills at rest |
| workgroup | the compute half: RPUs, subnets, a security group, the parameters, the endpoint a client connects to. Here it carries its namespace's name |
| RPU | a Redshift Processing Unit, 16 GB of memory; the unit of capacity and of the bill |
| class | D40's two kinds of database: **sandbox**, written by SageMaker projects under a grant per schema and project, and **governed**, written by a Production workload alone |
| class container | the Redshift database that holds a class's schemas: `sandbox` in Sandbox, `governed` in Production |
| themed schema | a Redshift schema, what [`objectives.md`](../objectives.md) calls a base. Its name follows the data it holds and names no project, so it is no authorization fact |
| layer | one of the systems a project's access crosses (§O): the tag, IAM, the SQL grant, and beside them the door |
| door | the path a session takes to the database: the portal's Query editor through `sqlworkbench`, a client on `5439/tcp`, or the Data API |
| project role | `datazone_usr_role_<project id>_<environment id>`, the role SageMaker Unified Studio creates for a project and its spaces and jobs run as |
| access role | `awsds-sandbox-warehouse-access-<project id>`, the role the portal's connection assumes and a notebook chains through; AWS's services authorize it, and its `RedshiftDbUser` tag names the project's database user |
| database user | the identity Redshift grants to. A session by IAM lands on a user named `IAMR:<value>`, the value its `RedshiftDbUser` tag carries, else the role's name |
| namespace role | `awsds-<env>-warehouse-exec`, the namespace's default IAM role, which `COPY`, `UNLOAD` and an external schema would run as. It holds no policy |
| admin | `dbadmin`, each namespace's superuser, the one password user; its password is in the Redshift-managed secret `redshift!<namespace>-dbadmin` |
| datashare | Redshift's object that shares schemas with another namespace or with the Glue Data Catalog. Production's `trades_lf` is shared `VIA DATA CATALOG`, so Lake Formation governs its readers |
| federated database | a Glue Data Catalog database whose tables are a datashare's: `governed_trades` in Data Governance (§W) |
| consumer database | the database a reading warehouse creates from a federated database: `governed_trades` in Sandbox's warehouse (§G) |
| federated catalog | a whole namespace registered to the Glue Data Catalog as a multi-level catalog, one child catalog per database; measured in Sandbox for two sittings and removed (§E) |
| data lake access | a federated catalog's switch that lets Iceberg engines read it. With it Glue creates a managed workgroup at 128 RPU outside the warehouse's guards, charging 7,680 RPU-seconds for each minute it computes (§E, §C) |
| managed workgroup | a Redshift Serverless workgroup a service creates and only `list-managed-workgroups` shows |

### The names

| Name | What it names |
|---|---|
| `awsds-sandbox-warehouse`, `awsds-prod-warehouse` | each account's namespace and its workgroup; the audit log groups' paths derive from it |
| `sandbox`, `governed` | the class containers |
| `warehouse`, `dev` | the databases every namespace is born with: the one `db_name` declares and the service's default. Both are inert |
| `awsdatacatalog` | the Glue Data Catalog as Redshift auto-mounts it |
| `lab`, `sbx_lab_owner`, `sbx_lab_rw` | Sandbox's exercise schema, its owner user and its role (§S) |
| `trades`, `gov_trades_owner`, `gov_trades_rw`, `gov_trades_ddl`, `trades_notional` | Production's governed schema, its owner, its roles and the application's table (§W) |
| `trades_lf`, `governed_trades` | the governed datashare; the federated database in Data Governance and the consumer database in Sandbox |
| `eighth-experimentation` (`avhvbqn37ty7m8`) | the project `sandbox/warehouse/`'s `projects` map admits |
| `test-experimentation` (`4gqfau9xuo6e4w`) | the map's second project from 2026-11-22 to 2026-12-04, removed ahead of the project's deletion (6f 10.2) |
| `redshift-serverless.redshift` | the name the portal gives a project's connection to the warehouse |
| `IAMR:datazone_usr_role_<project id>_<environment id>` | a project's database user: the portal's sessions and a notebook's chained ones |
| `IAMR:user-<Identity Center user id>@<project id>` | a person's database user in a project: a notebook's direct session and a project role's Data API call from a space |
| `IAMR:user-project@<project id>` | the database user of a project role's session that carries no session tag, a Glue job's |
| `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>` | the infrastructure user's session by IAM, a superuser nobody created |
| `deploy-production` (`d7qcazihvr3s7k`) | Production's deployment project, whose role loads the governed table |
| `awsds-<env>-warehouse-compute-capacity`, `awsds-<env>-warehouse-data-storage` | each warehouse's alarms |

---

## O. The pieces

### The warehouses and their slices

| | Sandbox | Production |
|---|---|---|
| Namespace and workgroup | `awsds-sandbox-warehouse` | `awsds-prod-warehouse` |
| The namespace's slice, `[P]` | `terraform-live/sandbox/warehouse/` | `terraform-live/production/warehouse/` |
| The workgroup's slice, `[E]` | `terraform-live/sandbox/warehouse-compute/` | `terraform-live/production/warehouse-compute/` |
| VPC | the Sandbox VPC's private tier, the projects' own VPC | `VPC-Workloads`' private tier |
| Class container | the database `sandbox` | the database `governed` |
| Written by | a SageMaker project's session, under a grant per schema and project (§P) | the release's jobs alone: the pipeline's DDL job and the load job (§W) |
| Read by | the admitted projects | nothing over the network from Sandbox; Lake Formation's grantees, through the datashare `trades_lf` (§W, §G) |
| Governed by | SQL grants in the namespace, written in the grant register; no catalog object, no LF-Tag | the same inside the namespace, and Lake Formation over the share: LF-Tags and tag grants in Data Governance |
| Data key | `alias/awsds-sandbox-data` | `alias/awsds-prod-data` |
| A project's connection | `redshift-serverless.redshift`, one per admitted project | none, by rule |
| Raised by | `make up ENV=sandbox GROUPS=redshift` | `make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift` |

Three more slices hold a piece of the picture. `sandbox/egress/` and `production/workloads-egress/` hold the
`redshift-serverless` interface endpoint, an optional group (§N). `terraform-live/data-governance/data/`
holds the lake's side of the governed share: the consumer association and the federated database (§W).
`production/studio/` holds the load job's grant on the deployment project's role (§W).

The classes sit in two accounts for reasons D40 records: a namespace is no boundary between its databases,
since a session writes to any database it holds a grant in, so one namespace holding both would make a
`GRANT` the only control over governed data; and a notebook reaches a warehouse only in its project's VPC,
which a warehouse in Production is outside.

### The layers a project's access crosses

The requirement is access granted per schema and project. No single mechanism expresses it: a project
writes a Sandbox schema through three layers and a door, each necessary and none sufficient (Lesson 28).

| # | Layer | Lives in | Grain | What its absence looks like |
|---|---|---|---|---|
| 1 | a tag on the workgroup and on the namespace: `AmazonDataZoneProject=<project id>` while the map holds one project, `for-use-with-all-datazone-projects=true` beside several. The wide tag stands since 2026-11-22 (Stage 6h decision 8 (a)) | Terraform: `sandbox/warehouse/`'s `projects` map and `all_projects_tag_enabled` write the namespace's, `sandbox/warehouse-compute/` the workgroup's from that slice's state | per warehouse; per account under the wide tag | AWS's managed policy on the project role stops matching: a direct `GetCredentials` or a Data API call as a project role outside the map reads an implicit deny. The portal still offers the workgroup in its form |
| 2 | the IAM reach: the policy `awsds-sandbox-warehouse-project-<project id>` on the project role and on the access role (`GetCredentials`, `GetWorkgroup`, `ListTagsForResource`, the two listings, and the assume of the access role), and the access role itself, which the portal's connection requires | Terraform, the same map | per project, on the access role alone | the portal's form finds no role but the project's own and fails *"Unable to assume AccessRole"*; with a wrong role every query fails at authentication (§F) |
| 3 | a database role per schema, granted to the project's database user | SQL, nowhere else | per schema and project | the project connects and the schema is not listed, or a statement reads *"permission denied for schema …"* |
| the door | an ingress rule on the warehouse's security group, `5439/tcp` from the project's own security group | Terraform, the same map | per project | a notebook's connection times out; the Query editor still works |

**Layer 3 is the requirement's grain, and no plan sees it.** Layers 1 and 2 and the door are code and
diff. A `GRANT` is state inside the namespace that Terraform never wrote: taking a project out of the map
revokes the other three at the next apply and leaves its role membership in place (§U).

**Layer 1 names one project or all of them.** AWS's instruction is to add *"1 of the following tags"*, and
a tag key holds one value on the workgroup and on the namespace alike, so no list of projects exists.
`projects` refuses a second entry while `all_projects_tag_enabled` is false, and the project tag is written
only while the map holds exactly one entry. The switch is true by default since 2026-11-22. The map holds
`eighth-experimentation` alone since `test-experimentation`'s entry was removed on 2026-12-04 (6f 10.2), so
the namespace wears that project's tag beside the wide one, and a second project is one entry (§P step 3).

**The tag is a condition, not a filter.** It is what AWS's `SageMakerStudioProjectUserRolePolicy`, attached
to every project role, tests (§I). The portal's *Add compute* form lists the workgroup to any project, since
`ListWorkgroups` takes no resource: on 2026-11-22, before the wide tag was applied, a project outside the
map was offered `awsds-sandbox-warehouse`, and its connection failed at the access role (Stage 6h
verification vi).

**The tag selects whatever wears it** (Lesson 29). A restored or cloned namespace that carries it inherits
the admission, and a secret that carries it becomes readable by every project role: `./aws/warehouse.py`
`WH-7` compares both objects' tags with the authored map and fails on either tag on the admin secret
(`INV-20`), and on either tag in Production.

### The gate that holds on each door

Under the standing wide tag every Sandbox project role passes IAM on the compute whenever it is up. What
still separates projects differs by door (measured 2026-11-22, Stage 6h step 7):

| Door | Layer 1 | Layer 2 | The network | Layer 3 |
|---|---|---|---|---|
| the portal's Query editor and Data page, through `sqlworkbench` | the wide tag, every project | the project's **access role**, which the map alone creates; no AWS policy grants that role's `GetCredentials` | none needed | the schema's grant |
| a notebook on `5439`, direct or chained | the wide tag, every project | direct: AWS's `ExistingRedshiftCompute`, every project role. Chained: the access role, the map's projects alone | the map's `5439` rule, per project security group | the schema's grant |
| the Data API as a project role | the wide tag, every project | AWS's `ExistingRedshiftCompute`, every project role | none: the call reaches the workgroup from AWS's side | **the schema's grant, the only gate per project** |

A project outside the map therefore runs a statement through the Data API from a space's terminal, is
answered *"permission denied for schema lab"*, and has spent compute doing it: the statement leaves a
database user behind and counts against the month's usage limit
([`AWS_STATE.md`](../../AWS_STATE.md), "What no control prevents on the warehouse"). Its notebook's socket
to `5439` times out. The register of who may connect is the map's access roles and `5439` rules, and
`WH-12`'s roles say what each session reads.

### What is not built

| Not built | Why, and where it is decided |
|---|---|
| the `RedshiftServerless` blueprint, a warehouse a project member creates in one click | D26 and D12, kept by D40. It was enabled for one project for one sitting on 2026-11-22 and removed (Stage 21 decision 1 (b)): its workgroup sits outside the usage limit and its deploy makes the project a superuser (§K) |
| a project connection to the governed warehouse | Stage 5b step 2: it would make a Redshift `GRANT` the control over governed data. `WH-7` fails on a project tag in Production |
| a database password for anybody but the admin | Stage 6h decision 2: a session is minted by IAM, so no secret is held by a connection or a person |
| the persona querying outside a project | Stage 6h decision 4: `DataScientistAccess` denies `GetCredentials` and the Data API (§I) |
| a policy on the namespace role | Stage 5b decision 5 and D13: `COPY`, `UNLOAD` and an external schema have no role to run as (§D) |
| a `redshift-data` interface endpoint | `terraform-modules/vpc-egress` leaves it out: the Data API runs SQL with no network path, which the `5439` rule and the proxy would not see (§N) |
| a federated catalog over a namespace, and its data lake access | measured in Sandbox on 2026-11-23 and 2026-12-04 and removed in the same sittings (Stage 21 passes 4 and 8, §E) |
| the `LakehouseCatalog` blueprint, zero-ETL integrations, a provisioned cluster | D26; zero-ETL takes no S3, Iceberg or Glue-catalog source (read 2026-10-28, Stage 19); `DenyRedshiftProvisionedClusters` at the organization's root |

---

## B. The warehouses as built

Both warehouses come from the same shape of code, so one table holds both; the differences follow it.
Stage 5b's steps 1 and 2 hold the reasoning for Sandbox, Stage 9 step 9 for Production.

### The namespace, `<env>/warehouse/`

| Setting | Value | What it does, and what a reading showed |
|---|---|---|
| name | `awsds-<env>-warehouse`, the workgroup's too | the audit log groups' paths derive from it, so a rename moves three log groups |
| `db_name` | `warehouse` | a first database beside the service's `dev`, never in place of it: every namespace holds both, inert. The class container is a third database, created in SQL (§S) |
| `kms_key_id` | the account's data key, read from `<env>/data/`'s state | the key's policy gives the account root no cryptographic action (D31), so the namespace needed a statement of its own: `AllowRedshiftServerlessViaServiceInThisAccount`, the root with `kms:ViaService = redshift-serverless.us-west-2.amazonaws.com`, passed by `<env>/data/` as an additional statement. Without it `CreateNamespace` reads *"Unable to create namespace. The key '…' is inaccessible."* (§F). AWS scopes this service by `kms:ViaService` alone, since Redshift Serverless passes no encryption context. The service then creates its own grant on the key |
| `admin_username`, `manage_admin_password` | `dbadmin`, `true` | Redshift creates and rotates the secret `redshift!<namespace>-dbadmin`. No password is in the state: `admin_user_password` is never set (`WH-5`) |
| `admin_password_secret_kms_key_id` | unset | the secret rides `aws/secretsmanager`. The data key refuses it, *"Unable to create namespace credential secret: The KMS key used to encrypt the secret is not accessible"*, and opening the key to the caller would have widened D31's read control for a secret nothing reads from another account |
| `log_exports` | `userlog`, `connectionlog`, `useractivitylog` | the three audit logs, on from creation |
| the audit log groups | `/aws/redshift/<namespace>/{userlog,connectionlog,useractivitylog}`, 30 days | created by the slice before the namespace exists: a group the service creates itself never expires. `WH-4` reads the retention. What the groups receive is §M |
| `iam_roles`, `default_iam_role_arn` | `awsds-<env>-warehouse-exec` | the namespace role, trusted by `redshift.amazonaws.com` and `redshift-serverless.amazonaws.com`, with no attached policy, no inline policy and no boundary (`WH-1b`). `COPY`, `UNLOAD` and an external schema have nothing to run as (§D) |
| tags | Sandbox: the admission tag (§O). Production: neither | `WH-7` |
| alarms | `awsds-<env>-warehouse-compute-capacity`, `ComputeCapacity > 4` on the `Workgroup` dimension; `awsds-<env>-warehouse-data-storage`, `DataStorage` above 426,667 MB on the `Namespace` dimension | the first is the only notice that the capacity ratchet moved. The second is 10 USD a month of storage, 417 GB, converted in `data.tf`; it reads with the compute down. Both notify the account's alerts topic, Sandbox's since 2026-10-18 (`WH-4b`, and `./aws/observability.py` `OB-3` for whether a person receives it) |

The slice also holds the workgroup's security group (§N), the values the compute slice reads through the
output `capacity` (the usage limit's amount and period, the capacities, `max_query_execution_time`), and
in Sandbox the roles and policies of layer 2 (§P).

### The workgroup, `<env>/warehouse-compute/`

| Setting | Value | What it does, and what a reading showed |
|---|---|---|
| `base_capacity` | 4 RPU | the documented floor, and the next step is 8. 4 RPU is 64 GB of memory. A precondition fails the plan on any other value. **Past 4 the warehouse never returns to 4 on its own** (AWS: *"Amazon Redshift won't scale your data warehouse back down to 4 RPUs"*); the remedy is a manual `UpdateWorkgroup`, which may cancel running queries. The service's own default is 128 RPU |
| `max_capacity` | 8 RPU | one step above the floor, so a query needing more completes and the worst hourly rate is 2.88 USD |
| `price_performance_target` | `enabled = false` | AWS enables it on a new workgroup at *Balanced* and does not recommend it at 4 RPU. Read back as `{"status": "DISABLED"}` with no `level` key |
| `subnet_ids` | the VPC's two private subnets, anchored on zone id | two subnets in two zones suffice while Enhanced VPC Routing is off; AWS asks for three with it, and the provider's page asks for three always, which the service does not enforce (measured 2026-09-20). The argument is optional and computed: left out, the service picks the default VPC, which no account here has (Lesson 27) |
| `security_group_ids` | `awsds-<env>-warehouse` | §N |
| `publicly_accessible`, `enhanced_vpc_routing` | `false`, `false` | no public endpoint. The tier has no default route and no NAT, so the workgroup has no path out either way |
| the patch track | the service's `current` | undeclared. On 2026-10-11 the workgroup read patch 205, version `1.0.477953` |
| the usage limit | `serverless-compute`, 10 RPU-hours, `monthly`, `breach_action = deactivate` | §C. In the same slice and apply as the workgroup, so a workgroup never exists without it |

The parameters the workgroup declares. `config_parameter` is a set the provider owns whole: the service
fills keys nobody declared, and a provider that reads them back plans their removal on every plan. So each
key the service filled is declared at the value read back; provider 6.66.0 and later keep only the declared
keys in state, and the compute slices are locked at 6.68.0.

| Parameter | Value | Note |
|---|---|---|
| `require_ssl` | `true` | a client that does not negotiate TLS is refused |
| `enable_user_activity_logging` | `true` | without it `useractivitylog` carries no SQL text |
| `max_query_execution_time` | `120` | seconds; valid from 1 to 86,399, and 86,399 is what a query with no limit gets. Enforced as a Query Monitoring Rule (§C). `statement_timeout` is another parameter, in milliseconds, and not in the Serverless list |
| `auto_mv` | Sandbox `true`, Production `false` | automatic materialized views: Redshift creates and refreshes them on its own judgement, on the compute's meter. Sandbox keeps the service's default, declared so that turning it off is a findable decision; Production turns it off (Stage 9 decision 7) |
| `datestyle` | `ISO, MDY` | as read back |
| `enable_case_sensitive_identifier` | `false` | as read back. Names fold to lowercase |
| `query_group` | `default` | as read back |
| `search_path` | `$user, public` | `PUBLIC` holds no `CREATE` on `public`, so an unqualified `CREATE TABLE` by a project's user fails: name the schema |
| `use_fips_ssl` | `false` | as read back |
| `enable_large_strings_opt_in` | undeclared | returned by the service as `""` since the creates of 2026-10-16. The declared set plans `No changes` against it (2026-11-22) |

### What differs between the warehouses

| | Sandbox | Production |
|---|---|---|
| Audit log groups' encryption | CloudWatch's own (a `checkov` skip of `CKV_AWS_158`) | the data key (Stage 9 decision 8) |
| `auto_mv` | `true` | `false` |
| Admission tags, access roles, connection | per the `projects` map | none; `WH-7` fails on either tag |
| Security group ingress on `5439` | one rule per admitted project's group | from the job group `awsds-prod-jobs` and from the deployment project's group (§N) |
| Extra objects in the `[P]` slice | layer 2's roles and policies, the switches of Stage 21's measurements, off (§E) | the datashare's authorization (`datashare.tf`) and the load's policy `awsds-prod-warehouse-load` (§W) |
| Free trial ends | 2026-12-19 | 2027-01-21 |

### The databases, schemas and database users as they stand

The applied rows, with their statements and dates, are [`AWS_STATE.md`](../../AWS_STATE.md)'s Redshift
grant register; this table is the map of it.

| Warehouse | Database | What it holds |
|---|---|---|
| Sandbox | `sandbox` | the class container. Schema `lab`, `QUOTA 1 TB`, owner `sbx_lab_owner`; role `sbx_lab_rw` with `USAGE, CREATE` on it, granted to `eighth-experimentation`'s user; tables `hello` and `hello_jupyter_via_access`. `PUBLIC` holds no `CREATE` on `public` and nothing on the database |
| Sandbox | `governed_trades` | the consumer database of Production's share, read under Lake Formation (§G) |
| Sandbox | `warehouse`, `dev` | inert |
| Sandbox | `awsdatacatalog` | the Glue Data Catalog, auto-mounted and read-only. A session reads through it only what Lake Formation grants its IAM identity (§G, §E) |
| Production | `governed` | the class container. Schema `trades`, `QUOTA 1 TB`, owner `gov_trades_owner`; roles `gov_trades_rw` and `gov_trades_ddl`; table `trades_notional`, owner `IAMR:awsds-deploy-prod`; datashare `trades_lf` (§W) |
| Production | `warehouse`, `dev` | inert; `PUBLIC` revoked from both and from `governed` on 2026-10-24 |

Database users nobody created exist in each namespace and are expected readings:
`IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>`, a superuser born at that identity's first session by
IAM; `rdsdb`, the service's; in Production `ds:trades_lf_acc_DC_<Data Governance>` with the role
`ds:trades_lf`, the datashare's consumer; and in Sandbox one `IAMR:user-<Identity Center user id>@<project id>`
per person who ever opened a direct session, holding nothing (§I).

### The service's limits

| Limit | Value | Read |
|---|---|---|
| Namespaces, workgroups per account | 25 each, adjustable (`L-96772D74`, `L-51089E7F`) | Service Quotas, 2026-09-20 |
| RPUs per account | 3,200, adjustable (`L-1854027F`); no quota on base capacity exists | Service Quotas, 2026-09-20 |
| Databases, schemas, tables per namespace | 100; 9,900; 200,000 | AWS's limits page, 2026-09-20 |
| Idle session, idle open transaction | 1 hour; 6 hours | AWS's limits page, 2026-09-20 |
| A schema's quota | from 2,048 MB to 524,288,000 MB; unlimited when not declared | measured 2026-09-20 |
| Storage at 4 RPU | up to 32 TB of managed storage; AWS recommends at most 100 columns a table | D40 |

---

## L. Raising and lowering the compute

Redshift Serverless has `create-workgroup` and `delete-workgroup` and nothing between them: no stop, no
suspend, no capacity of zero. Switched off means the workgroup does not exist, which is why the compute is
an `[E]` slice and why `make down` is the one guard that is not a setting.

### The commands

| Act | Command | What it does |
|---|---|---|
| Raise Sandbox's | `make hub-up`, then `make up ENV=sandbox GROUPS=redshift` | applies `sandbox/egress/` with the `redshift-serverless` endpoint and `sandbox/warehouse-compute/`: the workgroup and its usage limit. Other groups join the same list (`GROUPS=mwaa,redshift`) |
| Raise Production's | `make hub-up`, then `make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift` | the workgroup, and the `redshift-serverless` endpoint in `VPC-Workloads` that the load job calls |
| Lower either | `make down ENV=<env>` | destroys the workgroup and its usage limit with every other `[E]` slice of the account. The namespace is never touched |
| Read what is up | `make status` | prints the compute slice at 1.44 USD per query-hour while the workgroup exists, a ceiling and no rate: what a sitting ran up is `./aws/warehouse.py`'s burn line (§C) |

A session runs `make` with `AUTO=1` (`SUP-304`). The rules `scripts/tfhygiene/layers.py` applies:

- `make up` raises `warehouse-compute` only when `GROUPS` names `redshift` or `ONLY=` names the slice
  (refusal 11, `OPT_IN_BY_GROUP`). A plain `make up ENV=sandbox` neither raises nor lowers it: a workgroup
  already up stays up, and `make down` alone destroys it.
- `up` ascends the slices' ranks and `down` descends them: `warehouse` is 53 and `warehouse-compute` 54.
- A raise is two resources, `Plan: 2 to add`; with nothing up the namespace's slice plans `No changes`.
- Every portal tab is closed before `make down ENV=sandbox`, and the Query editor's among them: an open
  editor holds sessions (§C).

### What a raise re-creates and what survives

Measured at Stage 5b step 1.9 on 2026-09-20 and confirmed over every raise since:

| Survives a destroy | Re-created with a new value |
|---|---|
| the endpoint's host, `<workgroup>.<account>.us-west-2.redshift-serverless.amazonaws.com`, and port `5439` | the workgroup's id, and with it its ARN |
| the namespace: every database, schema, table, database user, role and grant | the usage limit's id, and with it the consumption counter, which starts at zero |
| the admin secret, the audit log groups, the security group, the alarms | the workgroup's managed VPC endpoint, its two network interfaces and their private addresses |
| a project's connection in the portal, which names the host | a workgroup's tags, written at the compute slice's apply from the namespace slice's state |

- **A workgroup's ARN carries the service's UUID, never the name.** A policy that names one workgroup's ARN
  stops matching after the first `make down`, with no diff anywhere. Layer 2's policy names `workgroup/*`
  in this account and Region, and the organization's cost-guard statement names `*`.
- **A destroy takes about half a minute and a create about two.** `DeleteWorkgroup` answers
  `ConflictException` two to five times before it succeeds, which Terraform retries. The old endpoint's two
  network interfaces stay `available` for under two minutes, still naming the namespace slice's security
  group: a destroy of `<env>/warehouse/` inside that window fails on a group in use.
- **The namespace serves no SQL alone.** With no workgroup, `GetCredentials`, the Data API and the Query
  editor answer *"Serverless workgroup awsds-sandbox-warehouse not found."*, and `./aws/warehouse.py`
  exits 0 with notes where a check needs the compute.
- **`get-workgroup` reports `port: null`** while its endpoint block reports `5439`: read the port from
  `workgroup.endpoint.port`.

### Changing a setting

| Setting | Where it is edited | How it reaches the workgroup |
|---|---|---|
| the usage limit's amount and period, `max_query_execution_time`, `base_capacity`, `max_capacity` | `<env>/warehouse/variables.tf` | the namespace slice publishes them in its output `capacity`, so its apply reads `0 added, 0 changed, 0 destroyed`; the value reaches a workgroup at the next raise, or at an apply of the compute slice while it is up, an `UpdateWorkgroup` |
| a `config_parameter`, the subnets, the tags | `<env>/warehouse-compute/main.tf`, or the map in `sandbox/warehouse/` | an apply of the compute slice |
| the usage limit on a live workgroup, in a hurry | `aws redshift-serverless update-usage-limit --usage-limit-id <id> --amount <n> --profile awsds-infra-<env>` | at once; a breached workgroup answers again on the next statement (§C). The next raise restores the declared amount |

`UpdateWorkgroup`, `UpdateUsageLimit` and `DeleteUsageLimit` are denied by the organization to every
principal but `InfrastructureAccess` (`DenyRedshiftCostGuardTamperingExceptInfrastructure`,
[`POLICIES.md`](../../../terraform-live/identity/org-policies/POLICIES.md)). No condition key exists for
the base capacity, so no policy can say "never above 4": the precondition in the slice, `WH-1` and the
`ComputeCapacity` alarm are what show a base above the floor, and a manual `UpdateWorkgroup` is what
restores it.

Before an apply of a compute slice while its workgroup is up, re-plan it: a planned change to the workgroup
is an `UpdateWorkgroup`, which may cancel running queries.

```bash
./scripts/gen-backend-hcl.py sandbox warehouse-compute && ./scripts/gen-tfvars.py sandbox warehouse-compute
```

```bash
AWS_PROFILE=awsds-infra-sandbox-1 terraform -chdir=terraform-live/sandbox/warehouse-compute init -backend-config=backend.hcl -input=false
```

```bash
AWS_PROFILE=awsds-infra-sandbox-1 terraform -chdir=terraform-live/sandbox/warehouse-compute plan -input=false
```

### Closing a sitting

1. Close the portal's tabs, and close every notebook's connection or stop its space: a session left open
   in a transaction bills (§C).
2. `./aws/warehouse.py awsds-infra-<env> --sql`: `WH-15` reads the last published interval; a `fail` is a
   statement still running (§C).
3. `make down ENV=<env> AUTO=1`, then `make status`: no workgroup, and 0.0000 USD/h for the account.
4. Write the sitting's grants and revokes in the grant register, and its entry in the stage's log.

---

## C. Cost and its guards

### The rates

Measured from the Price List on 2026-09-19 and 2026-09-20, the offer file published 2026-09-11
([`PRICING.md`](../../PRICING.md) §5):

| Item | `us-west-2` | Note |
|---|---|---|
| Compute | 0.36 USD per RPU-hour | billed per second of query time, with a 60-second minimum |
| at the base capacity of 4 RPU | 1.44 USD per query-hour, 0.024 a minute | the estate's most expensive hour |
| at the maximum of 8 RPU | 2.88 USD per query-hour | |
| A workgroup serving no query | 0.00 | measured: 2 RPU-seconds in a half hour with the workgroup `AVAILABLE` and nobody querying |
| Managed storage | 0.024 USD per GB-month | bills with no workgroup. A schema filled to its 1 TB quota is 24.58 USD a month; an empty namespace reads 130 MB |
| The admin secret; the audit groups | about 0.40 USD a month; cents | |
| The `redshift-serverless` interface endpoint | about 0.010 USD an hour while raised | one zone |
| A manual snapshot | 0.023 USD per GB-month | none is taken; recovery points under 24 hours are free |

### What bills while nothing seems to run

| Cause | What happens | Bound |
|---|---|---|
| a statement nobody is waiting for | **the Data API does not cancel a statement when its client stops polling.** On 2026-09-20 a catalog cross join submitted by a script ran 23,601 seconds after the script exited: 26.3 RPU-hours, 9.44 USD | `cancel-statement`, `pg_terminate_backend`, `make down`; `WH-15` sees it |
| an open transaction | AWS: a transaction left open *"continues to use RPUs"*; the service ends it at 6 hours, 8.64 USD at 4 RPU from one forgotten `BEGIN`. Unmeasured here | `COMMIT` or `ROLLBACK`; autocommit on in a notebook (§J) |
| a session held open | an idle session ends at 1 hour. On 2026-10-10 an hour's plateau at 4 RPU read 13,733 `ComputeSeconds` and 480 `ChargedSeconds`: metered, mostly uncharged | close the editor's tab and the notebook's connection |
| a keep-alive | AWS bills *"lightweight health-check queries sent by connection pools"* as user activity: a `SELECT 1` every minute is a workgroup that never idles | no pool, no health check on `5439` |
| a cancelled query | billed for the time it ran | |
| `auto_mv` | automatic materialized views refresh on the compute's meter; `true` in Sandbox | the parameter (§B) |
| a connection's `lineageSync` | a daily job per connection, at the minute the connection was created; a successful run is a scheduled query. Every run failed while it was on, and `WH-9` fails on a connection that has it enabled | `enabled: false` (§P step 4a) |
| a federated catalog's data lake access | Glue creates a managed workgroup at 128 RPU, the service's default base, outside every guard below (`ComputeCapacity`, read 2026-12-04, `SUP-474`). Each minute it computes charges 7,680 RPU-seconds, 0.768 USD: three failed previews of 2026-11-23 charged three minutes for 4 `ComputeSeconds`, and one Athena read of 2026-12-04 one minute for 305 (§E) | not built; `list-managed-workgroups` shows one |
| the `RedshiftServerless` blueprint's workgroup | a second workgroup with its own namespace, outside the usage limit (§K) | not enabled |

### The guards, and what each one stops

| Guard | Where | What it stops | What it does not |
|---|---|---|---|
| `make down` | the `[E]` slice | everything: no workgroup, no compute | storage |
| the usage limit, 10 RPU-hours a month, `deactivate` | the compute slice | every query that needs the compute nodes, once the limit's own counter reaches the amount: 2.5 hours of query time at 4 RPU, 3.60 USD | a statement on the leader node alone; storage; a managed or blueprint workgroup |
| `max_query_execution_time`, 120 s | the compute slice | one query on the compute nodes, about ten seconds past the value, a superuser's included: 0.048 USD | a statement on the leader node alone |
| `max_capacity`, 8 RPU | the compute slice | the hourly rate above 2.88 USD | |
| the `ComputeCapacity` alarm, above 4 | the namespace slice | nothing: it reports that the capacity ratchet moved | |
| the schema quota, 1 TB | SQL (§S) | one schema's growth, refused at commit | the number of schemas |
| the `DataStorage` alarm, 417 GB | the namespace slice | nothing: it reports 10 USD a month of storage | |
| the organization's cost-guard statement | `awsds-org-scp-baseline` | `UpdateWorkgroup`, `UpdateUsageLimit`, `DeleteUsageLimit` by anybody but `InfrastructureAccess` | `InfrastructureAccess` itself |
| `DataScientistAccess`'s denies | `identity/sso/` | a person creating a warehouse, or querying outside a project | |

**The usage limit** (measured at Stage 5b step 5 on 2026-09-20):

- A breach reads *"ERROR: Query reached usage limit"* to the client, with no limit id and no amount, while
  `get-workgroup` still reads `AVAILABLE`.
- A statement the leader node answers alone keeps answering through a breach: `select 1` and a count over
  `pg_attribute` finished while `CREATE TABLE` was refused. A health check of the shape "connect and
  `select 1`" therefore passes on a warehouse that runs no query.
- Recovery is immediate on raising the amount, with no wait for the period. Whether a breached workgroup
  recovers by itself when the month turns is unmeasured.
- The counter belongs to the limit object, not to the month or the namespace: a limit created by a raise
  starts at zero whatever the month has consumed, so the limit bounds a sitting, and several raises in a
  month can spend several times the amount.
- One `deactivate` limit per workgroup: a second is refused, *"Only one DISABLE usage limit allowed per
  feature"*. A second limit with `breach_action = log` is accepted and refuses nothing; `WH-3` fails on one.
- It is evaluated in whole RPU-hours: the counter read 1.0 against an amount of 1 and fired while the real
  usage settled at 1.32, so a limit of N bites between N-1 and N (`SUP-123`).

**`max_query_execution_time`** is enforced as a Query Monitoring Rule of that name on queries that reach the
compute nodes. Measured on 2026-11-22: a 10¹²-row join aborted at 130 seconds as the project's user and at
129 as the admin, *"cancelled by WLM abort action of Query Monitoring Rule "max_query_execution_time""*,
status `failed` in `sys_query_history`. A statement that reads catalog tables alone runs on the leader node
and is outside the rule and outside the usage limit's breach: the runaway of 2026-09-20 was one. What a
two-minute ceiling can abort on a real table is a `VACUUM`, a first `COPY` and a large aggregation; raising
it is one variable with a named requester (§L).

### Stopping a statement

```sql
select query_id, session_id, user_id, status, start_time, datediff(second, start_time, getdate()) as seconds,
       left(query_text, 80) from sys_query_history where status = 'running' order by start_time;
```

```sql
select pg_terminate_backend(<session_id>);
```

A Data API statement is also stopped by its id, which the same identity that submitted it holds:

```bash
aws redshift-data cancel-statement --id <statement id> --profile awsds-infra-sandbox-1
```

`make down ENV=<env>` ends everything. A statement is finished when `sys_query_history` says so, never when
the client stopped watching it.

### The meters

All in the namespace `AWS/Redshift-Serverless`.

| Metric | Dimension | What it is, and how it misleads |
|---|---|---|
| `ComputeSeconds` | `Workgroup` | RPU-seconds used. The namespace keeps one-minute sums for 15 days, a minute's compute landing about one minute after its statement (read 2026-12-03); `./aws/warehouse.py` reads it by half hour, where 7,230 an interval is 4 RPU sustained. A figure read right after a query under-reads it, by a factor of ten on 2026-09-20 |
| `ChargedSeconds` | `Workgroup` | RPU-seconds charged, absent from AWS's metric list. It carries the 60-second minimum, so it runs far above `ComputeSeconds` for short statements (9,956 against 1,494 on 2026-11-22) and below it for a held session. The trial's balance follows it within 0.02 USD (`SUP-143`) |
| `ComputeCapacity` | `Workgroup` | the average RPUs allocated over 30 minutes; the alarm's metric |
| `UsageLimitConsumed`, `UsageLimitAvailable` | `UsageLimitId`, `UsageType`, `Workgroup` | the limit's own counter; `UsageLimitAvailable` reads stale after an amount change |
| `DataStorage` | `Namespace` | megabytes, every 30 minutes. A `DROP` frees its space within the next interval; rows deleted from a table that stays are freed by `VACUUM` |
| `QueriesRunning`, `QueryDuration`, `QueriesCompletedPerSecond` | `Workgroup` and more | a statement that never completes leaves no duration: the runaway left two points of `QueriesRunning` in six and a half hours (Lesson 62) |
| any of them | `Workgroup = default` | a dimension that exists in both accounts with no workgroup of that name, zeros published while no workgroup exists (`SUP-478`). Its silence proves nothing |

A managed workgroup and a blueprint's workgroup report under their own `Workgroup` values, the first under
a UUID: list the dimension before summing (`aws cloudwatch list-metrics --namespace AWS/Redshift-Serverless
--metric-name ChargedSeconds`).

`./aws/warehouse.py` prints the burn from `ComputeSeconds` at a 1,800-second period, the day's sum and the
last interval, and `WH-15` judges that interval: `fail` at 3.5 RPU sustained or more, `note` while something
runs below that or no interval is published yet, `pass` when idle. A series that is still accruing has not
answered; read it again after the interval closes.

### The free trial

- AWS credits 300 USD to an account's first use of Redshift Serverless, for 90 days counted from the
  namespace's creation, not from the first workgroup (`SUP-145`): Sandbox's runs from 2026-09-20 to
  2026-12-19, Production's from 2026-10-23 to 2027-01-21. The credit is per account, and a namespace created
  ahead of its use spends the window.
- No API reports the balance, the Management account's Credits page does not show it, and Cost Explorer
  carries no Amazon Redshift line while it runs. The one instrument is the Redshift Serverless console's
  dashboard, *"Free trial credits remaining"*, read by a person signed in to the account.
- Sandbox's balance read 287.90 USD on 2026-10-17, 282.94 on 2026-11-23 after §N.10's two days, 282.65 on
  2026-12-04 before Stage 21's pass 8 and 281.57 after it: 1.08 USD, to the cent the `ChargedSeconds` of the
  warehouse, 3,120, and of the managed workgroup, 7,680. Production's read 299.15 that day. The trial absorbs
  a managed workgroup and a blueprint's workgroup with the warehouse.
- The first Redshift line this estate pays arrives after each date. Stage 5b's verification x and Stage 6h's
  xii read the bill then ([`promotion.md`](promotion.md) §N.12.1: a raise on 2026-12-25, read 2026-12-26).

### Reading a sitting's cost

1. `./aws/warehouse.py awsds-infra-<env>` for the burn line and `WH-15`.
2. `ChargedSeconds` by half hour for every `Workgroup` value over the sitting, times 0.0001 USD:

   ```bash
   aws cloudwatch get-metric-statistics --namespace AWS/Redshift-Serverless --metric-name ChargedSeconds --dimensions Name=Workgroup,Value=awsds-sandbox-warehouse --start-time <start, UTC> --end-time <end, UTC> --period 1800 --statistics Sum --profile awsds-infra-sandbox-1
   ```

3. While the trial runs, the console's balance before and after, read by the user. After it, Cost Explorer
   the next day, at 0.01 USD a call, never the same day: it holds no same-day data.

---

## I. Identities, doors and database users

A session has two identities, and a reading names both: the IAM principal that AWS's services authorize
(`GetCredentials`, the Data API, Glue, Lake Formation, KMS), and the database user that Redshift grants
to. Neither inherits what the other holds (Lesson 28).

### Who may do what in AWS

| Principal | Holds | Is refused |
|---|---|---|
| the infrastructure user, `InfrastructureAccess` | every API of the service; the admin secret, read through the Data API's `--secret-arn`; `UpdateWorkgroup` and the usage limit's calls, as the one exception to the organization's deny | nothing inside the account. A session of its own by IAM is a database superuser, `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>`, so what bounds it is the permission set, nothing inside Redshift |
| a person, `DataScientistAccess` | `ReadRedshiftServerlessStatus`: `GetNamespace`, `GetWorkgroup`, `ListNamespaces`, `ListWorkgroups`, `ListUsageLimits`, `ListTagsForResource` | `DenyMintingARedshiftDatabaseSession`: `redshift-serverless:GetCredentials`, the Data API's `ExecuteStatement`, `BatchExecuteStatement` and `GetStatementResult`, the provisioned-cluster credential calls. `DenyRedshiftCostGuardAndCompute`: creating, updating or deleting a namespace, a workgroup or a usage limit. A person queries through a project, never as the persona (Stage 6h decision 4; the real call refused on 2026-11-22, *"with an explicit deny in an identity-based policy"*) |
| a project role, `datazone_usr_role_<project id>_<environment id>` | AWS's `SageMakerStudioProjectUserRolePolicy` (the table below); for a project in the map, the slice's policy with `GetCredentials` on `workgroup/*` and the assume of its access role | `UpdateWorkgroup` and the usage limit's calls, by the organization; the admin secret, which wears neither admission tag (`INV-20`). The boundary `awsds-sandbox-project-boundary` names no Redshift action |
| an access role, `awsds-sandbox-warehouse-access-<project id>` | the slice's two policies (§P); no boundary | the same |
| the namespace role, `awsds-<env>-warehouse-exec` | nothing | everything |
| `awsds-deploy-prod`, the pipeline's deploy role in Production | `RunTheGovernedWarehouseDdl`, the Data API on the governed workgroup (§W) | |
| `deploy-production`'s project role | `awsds-prod-warehouse-load`: `GetCredentials` and `GetWorkgroup` on `workgroup/*` (§W). The boundary `awsds-prod-project-boundary` denies it the query editor and the Data API | |
| any principal in Staging | nothing: Staging holds no warehouse, and its project boundary denies every Redshift service | |

The organization adds two statements to every account: `DenyRedshiftProvisionedClusters` (no cluster is
created or restored) and `DenyRedshiftCostGuardTamperingExceptInfrastructure`. Creating a namespace or a
workgroup in another account is refused by no organization policy, since the deny would refuse Production's
own apply: `WH-8` reads every profiled account for one.

What AWS's managed policy gives every project role, read at v77 on 2026-11-19 with the same statements as
the v75 simulated on 2026-10-18 (`SUP-179`):

| Statement | Grants | Under the condition |
|---|---|---|
| `ComputeCredentials` | `redshift-serverless:GetCredentials` | the workgroup's `AmazonDataZoneProject` equals the caller's |
| `RedshiftDataActions` | the Data API: `ExecuteStatement`, `BatchExecuteStatement`, `DescribeTable`, `ListDatabases`, `ListSchemas`, `ListTables` | the same |
| `ExistingRedshiftCompute` | `GetCredentials`, the Data API, `GetWorkgroup`, `GetNamespace`, `ListTagsForResource` | the resource wears `for-use-with-all-datazone-projects=true` and no `AmazonDataZoneEnvironment` tag |
| `RssCreds` | `GetCredentials` on any workgroup | the call arrives through `redshift-data` or `sqlworkbench` |
| `SQLWorkBench` | `sqlworkbench:CreateConnection`, `DriverExecute` and eleven more query-editor actions | none |
| `AllowGetSecretForRedShift`, `DataConnectionAllProjectResources` | `secretsmanager:GetSecretValue` and `PutSecretValue` | the secret wears the caller's project tag, or the wide tag |

So the slice's policy on a project role duplicates a grant AWS's text carries and may move (open question
22), and layer 2 is per project on the access role alone, which no AWS policy reaches.

### The doors, and the database user each one gives

| Door | Path | Who calls `GetCredentials` | Database user |
|---|---|---|---|
| the portal's Query editor and Data page | `sqlworkbench`, AWS's side; no VPC path | the **access role**, in a session named `<Identity Center user id>@<environment id>` | `IAMR:datazone_usr_role_<project id>_<environment id>`, one per project |
| a notebook, chained (§J) | the space's network interface to the workgroup's on `5439` | the **access role**, assumed by the space's session with the project id as external id | the same per-project user |
| a notebook, direct | the same `5439` | the **project role**, session `SageMaker` | `IAMR:user-<Identity Center user id>@<project id>`, one per person and project, created at the first connection, holding nothing |
| the Data API from a space, as a project role | `redshift-data`, through the proxy | Redshift Data on the project role's behalf | the same per-person user, created by the call |
| a job as a project role, with no session tag | `5439` from the job's network interface | the **project role** | `IAMR:user-project@<project id>` |
| the Data API with the admin secret | from a laptop, outside every VPC | nobody: the secret authenticates | `dbadmin`, by password |
| the Data API as an IAM role with no `RedshiftDbUser` tag | AWS's side | Redshift Data on the role's behalf | `IAMR:<role name>`: `IAMR:awsds-deploy-prod`, `IAMR:AWSReservedSSO_InfrastructureAccess_<suffix>` |

- **The tag `RedshiftDbUser` decides the user, and Redshift prefixes its value with `IAMR:`** (`SUP-206`,
  measured 2026-10-10). No `GetCredentials` call names a database user. A role with no such tag lands on
  `IAMR:<its own name>`.
- **The deciding tag is a session tag.** A project role carries `RedshiftDbUser = user-project@<project id>`,
  which DataZone writes, and SageMaker Unified Studio overrides it at every assume with
  `user-<Identity Center user id>@<project id>`: editing the role's tag changes nothing for a person's
  session, and a job's session, which carries no session tag, takes the role's own.
- **No session tag is transitive**, so a chained session takes the access role's own tag, the project
  role's name. This is what puts the portal and a chained notebook on one user per project, the user layer
  3 grants to.
- **A database user is created when credentials are used**, not when they are minted, and with nothing: a
  connection that reads `Available` in the portal has created no user.
- **`RedshiftDbRoles` maps nothing here.** The portal's session passes `RedshiftDbRoles =
  datazone_env_<environment id>` and a space's does not; a role of that name, nested with `sbx_lab_rw`,
  stands unexercised in `sandbox`. Granting through it would cover one door.
- **A grant made for one door does not serve the other.** The house path is the per-project user: the
  portal reaches it by itself and a notebook by the chain. A direct notebook session fails at the schema,
  *"permission denied for schema lab"*, which is the convention's guard.

### Who a statement is attributed to

| Where | What it names |
|---|---|
| CloudTrail, `GetCredentials` | the person on every door: all 148 calls read on 2026-10-17 carry the data scientist's Identity Center user id as `sourceIdentity`, a chained session's included, since the access role's trust admits `sts:SetSourceIdentity` |
| `sys_query_history` joined to `pg_user` | the database user: the project on the portal and on a chained notebook, the person on a direct session |
| `sys_connection_log` | `user_name`, `auth_method` (`IAM AssumeUser` or password) and `application_name`: the editor's rows read *Amazon Redshift Query Editor V2 - <the access role's id>:<Identity Center user id>@<environment id>*, the Data API's *Amazon Redshift Data API - <statement id>* |
| CloudTrail, `redshift-data` events | a Data API statement's caller and statement id; a refused call hides its message and its parameters (`SUP-458`) |
| the CloudWatch audit export | nothing while a workgroup exists (`EXC-16`, §M) |

### Roles inside the database

| Role or user | Holds | Note |
|---|---|---|
| `dbadmin` | superuser | the only identity that creates a schema, sets a quota or grants a role. Reached through the Data API with the admin secret (§V) |
| `sbx_<schema>_owner`, `gov_<schema>_owner` | owns the schema; `PASSWORD DISABLE` | a user, since `AUTHORIZATION` takes no role (`SUP-132`); nobody signs in as it |
| `sbx_<schema>_rw` | `USAGE, CREATE` on the schema | granted to each admitted project's user, `admin_option` false, so a project cannot grant it on |
| `gov_trades_rw`, `gov_trades_ddl` | `USAGE`; `USAGE, CREATE` | the load's user and the DDL job's (§W) |
| `PUBLIC` | `USAGE` on each `public` schema, no `CREATE` | read from `pg_namespace.nspacl` in both namespaces; Production's database privileges revoked on 2026-10-24 |
| `sys:superuser`, `sys:operator` and the other system roles | Redshift's own | granted to no project. The blueprint's deploy grants `sys:superuser` to its environment's role (`SUP-471`), and a lineage connection's user needs `sys:operator` (§K) |
| `ds:<datashare>` and the user `ds:<datashare>_acc_DC_<account>` | created by Redshift for a share's Lake Formation consumer | they leave with a revoke of the share and return with its grant (`SUP-141`) |

Where a privilege is read: role grants in `svv_user_grants` and `svv_role_grants`, schema privileges in
`svv_schema_privileges`, table privileges in `svv_relation_privileges`, default privileges in
`svv_default_privileges`, database privileges in `svv_database_privileges`. The legacy columns are blind to
a grant made to a role: `pg_class.relacl` read null for two tables that carried `sbx_lab_rw / SELECT`, and
`pg_default_acl` returned no row after a `FINISHED` `ALTER DEFAULT PRIVILEGES` (`SUP-135`). A claim that a
table has no grant rests on the `SVV_` views.

---

## S. Adding a schema

A schema is what [`objectives.md`](../objectives.md) calls a base. Its name is **thematic**: chosen after
the data it holds, with no relation to a project, so a schema's name is no authorization fact, and the
relation between schemas and projects lives only in the `GRANT ROLE` statements and their rows in the grant
register.

Every statement runs in the class container, `sandbox` in Sandbox, as the namespace's admin (§V has the
command that gets a session). `<theme>` is the new schema's name.

```sql
-- The owner: a user that cannot sign in. CREATE SCHEMA ... AUTHORIZATION takes a user, and answers
-- `user "<name>" does not exist` when given a role. It is no person and no project's user: a schema
-- has one owner and may be shared.
CREATE USER sbx_<theme>_owner PASSWORD DISABLE NOCREATEDB NOCREATEUSER;

-- The schema, bounded. A superuser sets the quota, no project can raise it, and Redshift checks it
-- at commit. The valid range is 2048 MB to 524288000 MB, and a schema created without one is unlimited.
CREATE SCHEMA <theme> AUTHORIZATION sbx_<theme>_owner QUOTA 1 TB;

-- The role the grants live on, so that admitting or removing a project is one statement.
CREATE ROLE sbx_<theme>_rw;
GRANT USAGE, CREATE ON SCHEMA <theme> TO ROLE sbx_<theme>_rw;
```

Then add the rows to [`AWS_STATE.md`](../../AWS_STATE.md)'s Redshift grant register and run
`./aws/warehouse.py awsds-infra-sandbox-1 --sql`: `WH-12` lists the schema, its role and the role's
grantees.

A new class container is made once per namespace, before its first schema (Stage 6h steps 1.1 and 1.2,
Stage 9 step 9.3):

```sql
CREATE DATABASE sandbox;
-- then, connected to it:
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON DATABASE sandbox FROM PUBLIC;
```

### The quota

- **It bounds disk blocks, not logical bytes.** 1,024,000 incompressible rows of 1 KB read as 2,458 MB
  (measured 2026-09-20), so a 1 TB quota holds less than a terabyte of source data.
- **It refuses at commit**, after the usage passed it inside the transaction: *"Transaction 6250 is aborted
  due to exceeding the disk space quota in schema(s): (Schema: quotatest, Quota: 2048, Current Disk Usage:
  2458)."*
- **A test fill must be incompressible.** A fill of `repeat('x', 1000)` reached 4.2 million rows and
  breached nothing; `md5(random())` concatenated, in a column `ENCODE RAW`, breaches.
- **It cannot be read back.** `SVV_SCHEMA_QUOTA_STATE` and its `STV_` sibling answer *"permission denied
  for relation"* to the admin (`SUP-131`), and `svv_redshift_schemas.schema_option` is empty for a schema
  that has one. A quota is authored here and proven by a breach; `WH-13` is a permanent note.
- **A project cannot change it**: `ALTER SCHEMA lab QUOTA 1 TB` as the project's user reads *"Only superuser
  can alter schema quota."* (2026-11-22).
- **Nothing bounds the number of schemas**: the `DataStorage` alarm at 417 GB is the control over their sum
  (§C).

### Freeing space

`DELETE` frees nothing until `VACUUM` runs; `DROP` frees at once. AWS's caveat, *"disk space is freed up only
when `VACUUM` runs"*, is about rows removed from a table that stays, and at 4 RPU the vacuum has no boost.
Dropping the object is different: `DROP SCHEMA … CASCADE` over a 1.5 GB table took the namespace's
`DataStorage` from 1,596 MB to 129 MB at the next datapoint, with no `VACUUM` (`SUP-133`). Before raising
the compute to reclaim space, read `DataStorage`'s latest datapoint, never a `Maximum` over a window, which
reports the peak. A `VACUUM` on a large table runs past `max_query_execution_time`'s 120 seconds: raise the
value for the sitting that needs one (§L).

### Removing a schema

```sql
DROP SCHEMA <theme> CASCADE;
DROP ROLE sbx_<theme>_rw;
DROP USER sbx_<theme>_owner;
```

`DROP USER` is refused while the user owns an object, so the schema goes first. The register's rows are
struck in the same sitting. `DROP SCHEMA … CASCADE` ran on the test schemas of 2026-09-20 and 2026-11-22; no
themed schema has been removed with its role and its owner.

---

## P. Wiring a project

The order below puts layer 3 first: a `GRANT` to a database user that does not exist fails loudly, while
a project that connects before anything is granted reads "connects and sees nothing" for as long as the
grant is owed.

### What the map creates for a project

One entry of `sandbox/warehouse/`'s `projects`, keyed by the project id, creates these objects in that
slice and changes the workgroup's tags in the compute slice:

| Object | Name | What it is |
|---|---|---|
| the layer-2 policy | `awsds-sandbox-warehouse-project-<project id>` | `MintADatabaseSessionOnThisAccountsWarehouse`: `GetCredentials`, `GetWorkgroup`, `ListTagsForResource` on `workgroup/*` of this account. `ListingWorkgroupsHasNoResource`: `ListWorkgroups`, `ListNamespaces`. `AssumeThisProjectsAccessRole`: `sts:AssumeRole` on this project's access role. The Data API's family is left out on purpose |
| its attachment to the project role | | the role SageMaker Unified Studio created; the boundary stays (`WH-11`) |
| the access role | `awsds-sandbox-warehouse-access-<project id>` | trust: `TheProjectRoleAssumesThisRole`, the project role alone, with `sts:ExternalId` equal to the project id; `TheSessionCarriesTheUsersIdentity`, `sts:SetSourceIdentity` matching the session's `datazone:userId`; `TheSessionIsTaggedWithThisProjectAndDomain`, `sts:TagSession` with the project and the domain pinned. Tag `RedshiftDbUser` = the project role's name. No `RedshiftDbRoles`, no boundary |
| the layer-2 policy's attachment to the access role | | one document, two holders: the project role for a session from a space, the access role for the portal's |
| the portal policy | `awsds-sandbox-warehouse-access-portal-<project id>` | the table below |
| its attachment to the access role | | |
| the door | `aws_vpc_security_group_ingress_rule.project_5439["<project id>"]` | `5439/tcp` from the project's security group `datazone-<project id>-dev` |
| the tags | on the namespace, and on the workgroup at the compute slice's apply | §O |

The portal policy, statement by statement. It is the access role's alone, and the containment is the trust
policy: only this project's role assumes the role.

| Statement | Grants | Serves |
|---|---|---|
| `ReadThisAccountsNamespace` | `redshift-serverless:GetNamespace` on `namespace/*` | the portal's compute page |
| `OperateTheQueryEditorSession` | `sqlworkbench:CreateConnection`, `DriverExecute` and fifteen more query-editor actions, on `*` | the editor's session. CloudTrail names these calls `GetResources` and `ExecuteQuery`, which are event names and no IAM actions. The owner-scoped half, saved queries and notebooks, is withheld: `sqlworkbench:*` would let one project's session read and delete another principal's objects across the account |
| `ListTheCatalogsTheQueryEditorOffers` | `glue:GetCatalogs` on this account's catalog and its children | the editor's tree |
| `ReadTheGovernedShareCatalog` | `glue:GetDatabase(s)`, `GetTable(s)` on the lake's catalog, `governed_trades` | §G |
| `ReadTheSubscribedProductsCatalog`, `LakeFormationVendsTheSubscribedProductsData` | the same Glue reads on a subscribed product's link and target, and `lakeformation:GetDataAccess`; present for a project named in `subscribed_products` | §D |
| `ReadTheMaterializedViewsSources`, `WriteTheMaterializedViewsTable` | Glue reads on an Iceberg materialized view's source table, and `glue:CreateTable`, `UpdateTable` and `DeleteTable` on the view's one table; present for a project named in `iceberg_materialized_views`, which also brings `GetDataAccess` | §D |
| `ReadTheFederatedCatalog` | Glue reads on the catalog `stage21_warehouse`; behind `federated_catalog_read_enabled`, off | §E |
| `ImportTheWarehousesMetadataForADataSource`, `ReadTheDataSourcesOwnStatements` | the Data API's listings, `DescribeTable` and `ExecuteStatement` on `workgroup/*`, and the follow-up calls on the caller's own statements | a Redshift data source's run (§K, `SUP-460`) |
| `ResolveOwnPrincipalTagsThroughTheQueryEditor` | `tag:GetResources`, `tag:GetTagKeys` when the last caller is `sqlworkbench` | signing in with IAM credentials |

### The procedure

1. **Read the project's identifiers from the API, never from the portal's page** (Lesson 38). The id is
   the map's key and part of four names.

   ```bash
   aws datazone list-projects --domain-identifier <domain id> --profile awsds-infra-sandbox-1
   ```

   ```bash
   aws iam list-roles --profile awsds-infra-sandbox-1 --query 'Roles[?starts_with(RoleName, `datazone_usr_role_`)].RoleName'
   ```

   ```bash
   aws ec2 describe-security-groups --profile awsds-infra-sandbox-1 --filters 'Name=group-name,Values=datazone-*' --query 'SecurityGroups[].[GroupName, VpcId]'
   ```

   The project's group and the workgroup must share a VPC, or no notebook reaches `5439`. `iam get-role`
   on the project role shows its boundary; `list-roles` omits it.

2. **Layer 3, in SQL**, in the class container as the admin. The project's database user is `IAMR:` and
   the project role's name, the value the access role's `RedshiftDbUser` tag carries (§I).

   ```sql
   CREATE USER "IAMR:datazone_usr_role_<project id>_<environment id>" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
   GRANT ROLE sbx_<theme>_rw TO "IAMR:datazone_usr_role_<project id>_<environment id>";
   ```

   Creating the user beats letting the first connection create it: a wrong spelling then shows as a second
   user beside the hand-made one in `pg_user`, and the correction is one `DROP USER`.

   **2a. The sharing half, when the schema is shared.** A table belongs to its creator and the theme's
   role carries nothing at table level, so this statement is what lets another holder of the role read
   what this project creates (§T). One per admitted project:

   ```sql
   ALTER DEFAULT PRIVILEGES FOR USER "IAMR:datazone_usr_role_<project id>_<environment id>" IN SCHEMA <theme>
     GRANT SELECT ON TABLES TO ROLE sbx_<theme>_rw;
   ```

3. **Layers 1 and 2 and the door, in Terraform.** Add the entry to `projects` in
   `terraform-live/sandbox/warehouse/variables.tf`, merge, and apply the slice from `main` (Lesson 79); a
   `[P]` slice is applied by hand ([`terraform-changes.md`](terraform-changes.md)). Then apply
   `sandbox/warehouse-compute/` if the workgroup is up and its tags change; otherwise the next raise writes
   them.

   - A key that begins with a digit is quoted. The map validates that the role's and the group's names carry
     the key's project id.
   - The plan for a second project read `7 to add`, with the existing project's layer-2 policy shown "to
     change": its document is read during apply, and the apply counted it unchanged (`SUP-356`).
   - A plan that names one of the slice's switches takes the others at their defaults. The standing values
     are the defaults: `all_projects_tag_enabled` true, `data_transfer_role_enabled` and
     `federated_catalog_read_enabled` false.
   - EC2 refuses a rule description containing `>` or an apostrophe: the permitted set is
     `a-zA-Z0-9. _-:/()#,@[]+=&;{}!$*`. `validate` does not check it; `scripts/check-sg-descriptions.py`
     does, in `make check` and the commit gate.
   - `./aws/warehouse.py` reads the map from `variables.tf`, never from the state: `WH-7` and `WH-11` fail
     from the merge of a map change to its apply, with nothing wrong in AWS.

   **3a. The project's notebooks chain through the access role** (§J). A space's session carries a
   `RedshiftDbUser` per person, which nobody can change, so a direct connection lands on a user holding
   nothing. The chain is a convention with a loud failure, not a control.

4. **The connection, in the portal**, by a member of the project: this repository does not author it
   (`EXC-17`). *Compute → Data warehouse → Add compute → Connect to existing compute resources → Amazon
   Redshift Serverless*.

   | Field | What to give | What the form does |
   |---|---|---|
   | the compute | `awsds-sandbox-warehouse`, from the dropdown | fills the JDBC URL |
   | *Name* | `redshift-serverless` | required. The first connection reads `redshift-serverless.redshift` and a contributor's read `awsds-sandbox-warehouse.redshift`: the typed name with `.redshift` appended, an inference from those readings |
   | authentication | *IAM credentials* | *IAM Identity Center* is greyed: *"Trusted identity propagation is not enabled for this domain."* The API has no such credential type: `redshiftProperties.credentials` takes a secret or a username and password, and the portal's third option is the access role with its `RedshiftDbUser` tag, which is how a connection holds no credential |
   | *Access role ARN* | the project's entry of `terraform output project_access_role_arns` | required on a same-account connection, although AWS's same-account procedure names no access role and the field's help calls it optional (`SUP-201`). The selector offers the project role when no access role exists, and a role cannot assume itself (§F) |
   | *AWS Secret* | nothing | optional |

   What the form writes that it does not show:

   - **The database.** The first connection, of 2026-10-10, was written with `dev`; a contributor's of
     2026-11-22 read `sandbox`, by a path the record does not hold. The Query editor opens each session on
     the connection's database, a write across databases is refused by Redshift, and a session in `dev`
     reads no governed share for want of `TEMP` (`SUP-208`). Step 4a sets `sandbox`.
   - **`lineageSync` enabled**, on a daily schedule at the connection's creation minute, with no toggle in
     the form (`SUP-207`). A run that succeeds is a scheduled query on the compute's meter. Step 4a turns it
     off. A second connection in a project is a second job, and a connection's delete removes its job.
   - **`Available` is the object's health, not a session.** No database user exists until credentials are
     used: `pg_user` was unchanged after the first connection read `Available`.
   - **IAM credentials is no credential in the API.** `redshiftProperties.credentials` is a union of
     `secretArn` and `usernamePassword` alone (`create-connection`'s model, read 2026-09-21). The form's
     third choice is the object with neither: it reaches the database through `awsLocation.accessRole` and
     that role's `RedshiftDbUser` tag, so the connection holds no standing credential.

   Nothing at the domain's level governs who creates a connection: a project contributor created one on
   2026-11-22 (Stage 6h verification xi), and its owner deleted it. `WH-9` reads each admitted project's
   Redshift connections against the authored workgroup and access role.

   **4a. The update: database `sandbox` and `lineageSync` off**, right after step 4, as
   `awsds-infra-sandbox-1`. DataZone accepts it from Sandbox's `InfrastructureAccess`, a contributor of
   the Sandbox projects through a group profile since 2026-10-15 (`SUP-157`), and with the workgroup down
   (`SUP-387`), so it needs nothing up. It ran on `eighth-experimentation`'s connection on 2026-11-19
   (Stage 6h decision 3). The call passes every field the object holds (Lesson 60), from a reading this
   procedure takes, never from a file an earlier sitting kept (Lesson 61):

   ```bash
   D=<domain id>; J=<project id>; P=awsds-infra-sandbox-1
   aws datazone list-connections --domain-identifier $D --project-identifier $J --type REDSHIFT \
     --query 'items[].[connectionId, name]' --output text --profile $P
   C=<the connection id>
   aws datazone get-connection --domain-identifier $D --identifier $C --output json --profile $P > conn.json
   jq '{domainIdentifier: .domainId, identifier: .connectionId,
        awsLocation: (.physicalEndpoints[0].awsLocation | {accessRole, awsAccountId, awsRegion}),
        props: {redshiftProperties: {storage: .props.redshiftProperties.storage,
          databaseName: "sandbox", host: .physicalEndpoints[0].host, port: .physicalEndpoints[0].port,
          lineageSync: {enabled: false, schedule: .props.redshiftProperties.lineageSync.schedule}}}}' \
     conn.json > update.json
   aws datazone update-connection --cli-input-json file://update.json --profile $P
   aws datazone get-connection --domain-identifier $D --identifier $C --profile $P \
     --query 'props.redshiftProperties.[databaseName, lineageSync]'
   ```

   - The model declares the call `PATCH`; whether it keeps a field left out is unmeasured. The filter
     carries what the portal's object holds: no `credentials`, no `configurations`, and no `description`,
     which the update cannot pass back empty, its minimum being one character. An object that holds more
     needs it added to the filter.
   - The read-back differs from the first reading in four fields: `databaseName`, `jdbcUrl`, `jdbcIamUrl`
     and `lineageSync.enabled`. The schedule and the lineage job stay on the object, and no run follows.
     `redshiftTempDir` keeps its `dev` segment, which is the environment's stage and no database.
   - The domain's RAM share must carry `datazone:UpdateConnection`: versions 10 to 13 of
     `AWSRAMPermissionsAmazonDatazoneDomainExtendedServiceAccess` do. One `UpdateConnection` event lands in
     each account's trail, Sandbox's and Data Governance's.
   - An identity outside the project is refused by DataZone's own layer, not by IAM: *"User is not permitted
     to perform operation: ListConnections"*. Data Governance's `InfrastructureAccess` is in no project and
     reads that.

5. **Run `./aws/warehouse.py awsds-infra-sandbox-1 --sql`** and write the register's rows. Attribute the
   first statements to their user:

   ```sql
   select trim(u.usename), count(*) from sys_query_history q join pg_user u on u.usesysid = q.user_id group by 1;
   ```

### What must stay absent

Whatever else is granted: no `GRANT ALL ON DATABASE`; nothing on a schema the project's register rows do
not name; no `CREATE` on `public`, which `PUBLIC` holds in none of the databases; no `RedshiftDbRoles` on
the access role; no admission tag on the admin secret, and no `secretsmanager:GetSecretValue` on it for any
project role. A project role that reads the admin's credential holds the admin's rights, and layer 3 stops
meaning anything.

---

## U. Unwiring a project

Removing a project from the map removes layers 1 and 2 and the door at the next apply, and leaves layer 3
in place. Terraform never wrote the `GRANT`, so no plan sees it, and on a shared schema the revoke is the
only thing that tells a project that left from one that never came. Step 3 ran first on 2026-12-04, for
`test-experimentation` ahead of its deletion (6f 10.2): the apply destroyed its access role, its two
policies, three attachments and `5439` rule, and the namespace took `eighth-experimentation`'s tag beside
the wide one. That project's `GRANT` had been revoked on 2026-11-22, so steps 1 and 5 wait on a raise, and
Stage 6h's verification x keeps its `GRANT` half unread.

The wide tag stands by Stage 6h's decision 8 (a), which the user answered standing on 2026-11-22, and an
unwiring does not turn it off. A project taken out of `projects` keeps IAM's pass on the compute through
AWS's managed policy (§O): the apply removes its access role and its `5439` rule, and the revokes of step 1
are what close the Data API to it. Turning the tag off is a separate decision of the user's, and its commit
sets `all_projects_tag_enabled` false with at most one project left in the map, which the `projects`
validation requires.

1. **The SQL, first**, as the admin in the class container:

   ```sql
   REVOKE ROLE sbx_<theme>_rw FROM "IAMR:datazone_usr_role_<project id>_<environment id>";
   ALTER DEFAULT PRIVILEGES FOR USER "IAMR:datazone_usr_role_<project id>_<environment id>" IN SCHEMA <theme>
     REVOKE SELECT ON TABLES FROM ROLE sbx_<theme>_rw;
   -- when the project leaves the warehouse entirely:
   DROP USER "IAMR:datazone_usr_role_<project id>_<environment id>";
   ```

   `DROP USER` is refused while the user owns a relation: drop its tables or hand them to another owner
   first (`ALTER TABLE … OWNER TO …`). The project also leaves users nobody granted to, one
   `IAMR:user-<Identity Center user id>@<project id>` for each person who opened a direct session, each
   holding nothing; `DROP USER` them once they own nothing. A role `datazone_env_<environment id>`, where
   one was created for the project, goes with `DROP ROLE`.

2. **A project that reads a governed share (§G) holds grants in two more systems**, neither in a plan: the
   consumer database's `USAGE` and `sandbox`'s `TEMP` for its database user, and Lake Formation's grant to
   its access role.

   ```sql
   REVOKE USAGE ON DATABASE governed_trades FROM "IAMR:datazone_usr_role_<project id>_<environment id>";
   REVOKE TEMP ON DATABASE sandbox FROM "IAMR:datazone_usr_role_<project id>_<environment id>";
   ```

   ```bash
   aws lakeformation revoke-permissions --principal "DataLakePrincipalIdentifier=arn:aws:iam::<Sandbox>:role/awsds-sandbox-warehouse-access-<project id>" --resource '{"Table":{"CatalogId":"<Data Governance>","DatabaseName":"governed_trades","Name":"trades.trades_notional"}}' --permissions SELECT DESCRIBE --profile awsds-infra-sandbox-1 --region us-west-2
   ```

   and the same with `{"Database":{"CatalogId":"<Data Governance>","Name":"governed_trades"}}` and
   `DESCRIBE`. The table's `SELECT` is stored on its column wildcard: if the `Table` form leaves it, revoke
   it on `{"TableWithColumns":{…,"ColumnWildcard":{}}}`. Read the result back by resource, never by
   principal: a `list-permissions` filtered by principal returns nothing on these resources, held in Data
   Governance's catalog, even for a grant that works (2026-10-25). A Lake Formation grant to a role that no
   longer exists stays listed against its ARN, so the revoke comes before the apply that removes the access
   role.

3. **The map.** Remove the entry from `projects`, and from `subscribed_products` in the same edit, which
   the variable's validation requires; apply `sandbox/warehouse/` from `main`, then the compute slice if
   it is up. The access role goes with its policies and its `5439` rule.

4. **The connection, in the portal.** The object is DataZone's, no apply touches it, and this repository
   does not author it (`EXC-17`): a project member deletes it, and its lineage job goes with it. Until
   then it names an access role the apply destroyed, which `WH-9` reports.

5. **The register and the instrument.** Strike the rows in the grant register, and run
   `./aws/warehouse.py awsds-infra-sandbox-1 --sql`: `WH-12` lists the role grants that remain, and a
   membership nothing declares is the orphan this section exists to prevent.

---

## T. Projects sharing a schema

One schema may be shared, and admitting a second project is one `GRANT ROLE`. Sharing the schema shares
nothing in it: `sbx_<theme>_rw` carries `USAGE, CREATE` on the schema and nothing at table level, and a
table belongs to its creator. A second holder of the role creates its own tables and reads none of the
first's (`SUP-135`, measured 2026-10-10 on the first table a project wrote).

Redshift's answer is a default privilege, set per creating user: no `FOR ROLE`, no wildcard. A shared
schema therefore owes one statement per admitted project (Lesson 14), and `WH-14` notices the one nobody
wrote:

```sql
-- every future table that user creates in the schema
ALTER DEFAULT PRIVILEGES FOR USER "IAMR:datazone_usr_role_<project id>_<environment id>" IN SCHEMA <theme>
  GRANT SELECT ON TABLES TO ROLE sbx_<theme>_rw;
-- and each table that already exists
GRANT SELECT ON TABLE <theme>.<table> TO ROLE sbx_<theme>_rw;
```

`SELECT` and no more: read-across is what a shared base means, and letting one project write or drop
another's table is a semantic nobody asked for.

The measurement, with two projects in `lab` on 2026-11-22 (Stage 6h step 5.2b). `eighth-experimentation`'s
user was covered by the default privilege and `test-experimentation`'s, a per-person user on the direct
door, was not:

| Who, on whose table | Outcome |
|---|---|
| `test` reads `eighth`'s table | one row: the default privilege covers `eighth`'s user |
| `eighth` reads `test`'s table | *"permission denied for relation b52_test"*: no default privilege names that creator |
| either inserts into the other's table | `permission denied for relation …` |
| either drops the other's table | the same: `INSERT` and `DROP` are the owner's alone |

`test-experimentation`'s grant lived one step and was revoked; that project holds no schema, no connection
and no per-project database user.

Before writing any of this, read what the projects need: where "creates freely" means "creates and reads
its own", none of it is owed. Who approves a second project's grant on a shared schema is a governance
question, the Governance Manager's, and no step here decides it.

---

## Q. SQL from the portal

The portal's Query editor is the door with no network: its calls leave the browser for `sqlworkbench`, which
reaches the workgroup as an AWS service. The 239 `sqlworkbench` events of Sandbox's trail read on 2026-10-17
carry no `vpcEndpointId`, come from laptop addresses with a browser's user agent, and are made as the
project role or the access role, so no VPC endpoint serves this door and none is added (Stage 6d decision
due 2, taken 2026-11-17).

### What a session needs

| Piece | Where it comes from |
|---|---|
| the workgroup | `make up ENV=sandbox GROUPS=redshift` (§L). No space has to run: the editor needs neither JupyterLab nor the endpoint group |
| the project's connection, `redshift-serverless.redshift` | §P steps 4 and 4a |
| the access role and its portal policy | the project's entry in `projects` (§P) |
| the schema grant to the per-project user | §P step 3 |

### Opening a session

1. In the project, *Query Editor*. A prompt offering the new editor was answered *Later* on 2026-11-22;
   which editor a later release opens by default is unread.
2. The toolbar reads *Select connection* and *Database*. The connection list offers `Athena (SQL)` and
   `redshift-serverless.redshift`; choose the second.
3. The database selector then reads the connection's database, `sandbox`, with *Isolated* on. The editor
   opens every session on the connection's database, never on the one an earlier session selected
   (`SUP-208`), which is why §P's step 4a moves a new connection off `dev`.

The session is the access role's, and its database user is `IAMR:datazone_usr_role_<project id>_<environment
id>` (§I). The connection log names it: *Amazon Redshift Query Editor V2 - <the access role's unique
id>:<Identity Center user id>@<environment id>*.

### What the editor lists

| Entry | Reading |
|---|---|
| `sandbox` → `lab`, `public` | a schema the project's user holds no privilege on is not listed: `neg52`, existing on 2026-11-22 with no grant, was absent |
| `warehouse`, `dev` | listed to every user. A create in `warehouse`'s `public` was refused on 2026-11-22, *"permission denied for schema public"* |
| `governed_trades` | the governed share's consumer database (§G) |
| `awsdatacatalog` | the Glue Data Catalog's mount. *"failed to fetch database"* is the reading of a project with no lake grant for the access role (§G, §E) |

Switching the database runs three statements of the editor's own, which appear in `sys_query_history` under
the project's user.

### Behaviours to know before writing a statement

- **The cell's *Limit 100* toggle appends a `LIMIT 100` to the statement.** Turn it off for a `CREATE TABLE …
  AS`, an `INSERT` or any statement that is not a read.
- **The editor ran one statement behind once** (2026-11-22): the cell holding a `SELECT` re-ran the previous
  cell's `CREATE` and answered *relation "b52_eighth" already exists*. Read the result's statement before
  trusting it.
- **Two warnings stop nothing.** *"A problem occurred while getting autocompletion data"* with
  `autocompleteMsg.getMetadataErrorAccessDenied` is `glue:GetDatabase` refused by Lake Formation to the
  project role; *"Redshift Clusters is unreachable. Please contact your admin."* is cosmetic: the portal
  complains about provisioned clusters without calling their API, and `redshift.amazonaws.com` carried no
  event in the window (2026-10-10).
- **A statement is billed like any other**: the 60-second minimum applies to each, and
  `max_query_execution_time` ends one at about 130 seconds with the Query Monitoring Rule's wording. Stopping
  one sooner is §C's.

### Closing

Close every portal tab before `make down ENV=sandbox`. Opening the Query editor creates the project space's
JupyterLab app beside its own session, and the app sits in `PendingCheckout`, a state `DeleteApp` cannot
take to `Deleting`: the teardown's Studio-apps hook stopped twice on it on 2026-10-26 (`SUP-225`).

### Other surfaces of the portal

| Surface | What it is | Reading |
|---|---|---|
| the Data page's tree | the same `sqlworkbench` session, as a browser of databases, schemas, tables and columns | measured 2026-10-10: `sandbox → lab → hello` |
| the Data Explorer inside a space | *Connections → Redshift → sandbox → lab → tables*, navigated on 2026-10-10 | which identity and which door it takes is unread |
| *Query* on an asset's page | one action since the portal's redesign of 2026-10-20, where *Query in Athena* and *Query in Redshift* were two | [`catalog.md`](catalog.md) |
| the editor on `Athena (SQL)` | `sqlworkbench:ExecuteQuery` as the project role, then `athena:StartQueryExecution` from `sqlworkbench.amazonaws.com` | the door a federated catalog's Athena read takes (§E) |
| a Querybook | a notebook of SQL cells on compute `datazone:StartNotebookCompute` starts, a surface apart from the editor | its quotas read 0 until AWS raised them on 2026-11-19 (`SUP-182`); no Querybook has reached the warehouse |
| the SageMaker Data Agent, in the editor and in notebooks | an assistant whose prompts AWS stores in the domain's Region and may infer in another | `TM-23`, open |
| a deployment project's editor, in Staging and Production | refused: the project boundary denies `sqlworkbench` and the Data API in both targets, and every Redshift service in Staging | `DT-14` (§W) |

---

## J. SQL from a notebook

A notebook reaches the warehouse over the VPC, from the space's network interface to the workgroup's on
`5439`, with temporary credentials minted by `redshift-serverless:GetCredentials`. AWS states the
constraint: *"If you want to query the Amazon Redshift resources using JupyterLab within Amazon SageMaker
Unified Studio, the Amazon Redshift resource must use the same VPC as the Amazon SageMaker Unified Studio
project"*. Sandbox's warehouse is in Sandbox's VPC for that reason, and Production's, in `VPC-Workloads`,
is unreachable from a notebook by construction: Sandbox peers with no VPC that holds it.

### What a session needs

| Piece | Where it comes from |
|---|---|
| the workgroup and the `redshift-serverless` endpoint | `make up ENV=sandbox GROUPS=redshift`, after `make hub-up` (§L) |
| the `5439` rule from the project's security group | the project's entry in `projects` (§P); its absence is `TimeoutError: timed out` at the socket |
| the access role, assumable by the project role with the project id as external id | the same entry |
| the schema grant to the per-project user | §P step 3 |
| the driver | `redshift_connector`, declared in the house image since `default-v0.6.0` (2026-10-12) and locked at 2.1.16 in `default-v0.11.0`; AWS's SageMaker Distribution image carries it too, 2.1.10 on 2026-11-22 |

The house image holds no `psycopg2`, `sqlalchemy-redshift` or `awswrangler`, and no R or Julia driver for
Redshift (its lock and Dockerfile, read 2026-12-04). `amazon-sagemaker-sql-magic` and
`sagemaker-studio-dataengineering-sessions` are installed, and no `%%sql` cell or connection magic has been
run against the warehouse (§Z).

### The connection

```python
import boto3
import redshift_connector

WORKGROUP = "awsds-sandbox-warehouse"
DATABASE = "sandbox"  # the class container; the namespace's `dev` holds no schema of a project
REGION = "us-west-2"
PROJECT = "avhvbqn37ty7m8"  # the project id, from the portal's URL


def connect():
    """A session on the warehouse as the project's database user."""
    sts = boto3.client("sts", region_name=REGION)
    account = sts.get_caller_identity()["Account"]

    # The access role carries the per-project RedshiftDbUser tag, and no session tag is transitive,
    # so the chained session lands on the user the schema's role is granted to. The space's own
    # session carries a per-person tag and lands on a user that holds nothing.
    creds = sts.assume_role(
        RoleArn=f"arn:aws:iam::{account}:role/{WORKGROUP}-access-{PROJECT}",
        RoleSessionName="notebook",
        ExternalId=PROJECT,
    )["Credentials"]

    return redshift_connector.connect(
        iam=True,
        is_serverless=True,
        serverless_work_group=WORKGROUP,
        database=DATABASE,
        region=REGION,
        access_key_id=creds["AccessKeyId"],
        secret_access_key=creds["SecretAccessKey"],
        session_token=creds["SessionToken"],
    )
```

`select current_user` answers `IAMR:datazone_usr_role_<project id>_<environment id>`. An answer of
`IAMR:user-<a long id>@<project id>` means the chain was skipped, and the next statement on the schema
fails with *"permission denied for schema lab"*. The chain is the convention (Stage 6h decision 8a): one
`GRANT` per project serves the portal and every notebook of the project, where a grant to a per-person
user is one statement per person and schema, to a user that does not exist until that person first
connects (`SUP-205`).

### Statements

The driver does not autocommit. It opens `begin transaction` before the first statement, so a `create` or
an `insert` is lost without `conn.commit()`; `conn.autocommit = True` runs one statement at a time.

```python
conn = connect()

with conn.cursor() as cur:
    cur.execute(
        "create table if not exists lab.readings (ts timestamp, sensor varchar(32), v float)"
    )
    cur.execute(
        "insert into lab.readings values (%s, %s, %s)",  # paramstyle is `format`
        ("2026-10-11 12:00:00", "t-1", 21.5),
    )
conn.commit()
```

```python
with conn.cursor() as cur:
    cur.execute("select sensor, avg(v) as mean_v from lab.readings group by 1 order by 1")
    df = cur.fetch_dataframe()  # pandas; fetchall() gives tuples
```

```python
with connect() as conn, conn.cursor() as cur:
    cur.execute("select count(*) from lab.readings")
    print(cur.fetchone()[0])
```

Pass values as parameters, `%s` with a tuple, never through an f-string: a quoted literal built by string
formatting turns an apostrophe into a syntax error and an untrusted value into a statement.

### What a session costs

- **Each statement is billed at 0.36 USD per RPU-hour on four RPUs, with a 60-second minimum**: a cell run
  fifty times while debugging is fifty minimum charges (§C).
- **An idle session costs nothing, and an open transaction is not idle.** The driver opens one at the first
  statement, a read included, so a cell's work ends with `conn.commit()`, `conn.rollback()` or a closed
  connection. On 2026-10-10 the workgroup held 4 RPU from 17:57 to 18:56Z while a notebook session stayed
  open and no query longer than ten seconds completed.
- **A statement is ended about ten seconds past `max_query_execution_time`'s 120**, the admin's too, with
  *"cancelled by WLM abort action of Query Monitoring Rule "max_query_execution_time""*.
- **The month's ceiling is 10 RPU-hours.** Past it the workgroup refuses every query that needs the compute,
  `ERROR: Query reached usage limit`, until the infrastructure user raises it (§C).

### The door the credentials take

`GetCredentials` is an AWS API call, and which door it leaves by depends on the client's proxy variables,
never on whether the endpoint exists (Lesson 40). §N has the table. On the house image, whose `NO_PROXY`
names `redshift-serverless.us-west-2.amazonaws.com`, the call bypasses the proxy for the VPC endpoint, so
the endpoint group must be up. `5439` itself takes no proxy and no endpoint.

### The direct session and the Data API

| Call from a space | Database user | Use |
|---|---|---|
| `redshift_connector.connect(iam=True, …)` on the space's own credentials | `IAMR:user-<Identity Center user id>@<project id>`, created by the first connection, holding nothing | no grant is written for it; it is the reading that tells a skipped chain |
| `boto3.client("redshift-data").execute_statement(WorkgroupName=…, Database=…, Sql=…)` as the project role | the same per-person user, created by the call | answered through the proxy, with no endpoint, to any project while the wide tag stands. The schema `GRANT` is the only gate on this door (§O), so a statement outside a granted schema is refused inside Redshift |

### Readings that mislead

| Reading | Cause |
|---|---|
| `select current_user` comes back padded with spaces | the `name` type; `trim()` it before comparing |
| `inet_server_addr()` returns `NULL` | not implemented on Redshift Serverless; the server's address is the socket's peer, and `ipaddress.ip_address('None')` raises `ValueError` |
| `pg_class.relacl` is empty on a table a role can read | the legacy ACL is blind to role grants; `svv_relation_privileges` reads them |
| `pg_default_acl` is empty after `ALTER DEFAULT PRIVILEGES` | the privilege is in `svv_default_privileges` alone |
| `stl_connection_log` is refused | to a superuser too; `sys_connection_log` is the readable one, with the columns `user_name` and `auth_method` |
| a `drop table` raises `KeyError` first in the traceback | the driver's prepared-statement cache missing, then the real error below it: read the bottom frame |
| `InterfaceError: BrokenPipe: server socket closed` at the first statement | read once on 2026-10-10 and unexplained; §V's door script separates a socket that answers from a session that authenticates |
| a connection that prints nothing for a minute | read once on 2026-11-22: the session was *authenticated* in the connection log and the client hung; the retry answered in 2 s. Unexplained |

A notebook of SageMaker Unified Studio's own kind, the `DATA` notebook on AWS's
`smus-data-notebook-image-prod`, holds neither the house image's packages nor its `NO_PROXY` (`SUP-490`), and
none has reached the warehouse.

---

## D. Loading and unloading data

The warehouse has no bulk path to S3 as built: the role `COPY` and `UNLOAD` run as holds no policy, and the
warehouse's security group has no egress rule. Data enters by SQL over a session, and the paths below are
ordered from the one every project has to the ones a decision would open.

| Path | State | Where |
|---|---|---|
| `CREATE TABLE`, `INSERT`, `CREATE TABLE … AS` in a granted schema, from the Query editor or a notebook | measured, the Sandbox path | §Q, §J |
| `CREATE TABLE … AS` or `INSERT … SELECT` from a lake table read through `awsdatacatalog` | measured 2026-11-22: 10 rows in 1.5 s | below |
| a Glue Spark job that reads the lake and writes over JDBC | measured in Production since 2026-10-25: the governed load | §W, §E |
| a pipeline job's SQL through the Data API | measured in Production: the governed DDL | §W |
| the portal's *Create table → Redshift table*, a file upload | refused by KMS at the upload (`SUP-470`) | below |
| `COPY` from S3, `UNLOAD` to S3 | never run; closed by the empty namespace role | below |
| a materialized view over a lake table | the standard form refused over `awsdatacatalog` (`SUP-459`); the Iceberg form planned, unmeasured | below |
| zero-ETL | not built: it takes no S3, Iceberg or Glue-catalog source (read 2026-10-28) | Stage 19 |
| Athena's or Spark's write through a federated catalog | Athena's `INSERT` refused by KMS, Spark's never reached | §E |

### Making lake data hot

A table of the lake is read in place through `awsdatacatalog` and copied into the namespace's own storage by
SQL. AWS's page: *"You currently cannot use the COPY command to ingest the contents of an Apache Iceberg
table"*, so the copy is a `CREATE TABLE … AS` or an `INSERT … SELECT`.

```sql
CREATE TABLE lab.trades_hot AS
SELECT * FROM awsdatacatalog.<glue database>.<table>;
```

The session's IAM principal is the one Glue and Lake Formation evaluate, the access role on the portal and
on a chained notebook, never the project role the database user is named after and never the namespace role
(`SUP-461`). The read needs, for a table a project subscribed to in the catalog (Stage 19 pass 5):

| Piece | Where |
|---|---|
| the access role's Glue reads on the consumer's catalog, the subscription's database and its resource links, and on the producer's catalog, database and table | `sandbox/warehouse/`'s `subscribed_products` map, statement `ReadTheSubscribedProductsCatalog` |
| the access role's `lakeformation:GetDataAccess` | the same map, statement `LakeFormationVendsTheSubscribedProductsData` |
| Lake Formation's admission of the access role, by name: `DESCRIBE` and `SELECT` on the producer's table, `DESCRIBE` on the resource link | Lake Formation in both accounts. DataZone's subscription grant does not admit the session: it is conditioned on a DataZone context Redshift's session does not carry (Lesson 89) |
| `USAGE ON DATABASE awsdatacatalog` for the database user | SQL, as the admin |
| `TEMP ON DATABASE sandbox` for the same user | SQL, as the admin; the session's database holds the query's temporary objects |

With DataZone's grant alone the read answers *"AwsClientException: AccessDeniedException from glue -
Insufficient Lake Formation permission(s) on trades_notional"*, and the trail holds `BatchGetTable` with no
error and no `GetDataAccess`. After the named grants the same statement returned 10 rows in 2.7 s. The copy
measured 9 MB in `SVV_TABLE_INFO` for 10 rows, the Glue Data Catalog gained nothing, and each of its two
minutes charged 240 seconds for 11 computed. The grants and the copy were removed on 2026-11-23; the map's
entry stands in the code, so the access role keeps the Glue reads while Lake Formation admits nothing.

### A materialized view over a lake table

| Form | Reading |
|---|---|
| `CREATE MATERIALIZED VIEW lab.<name> AS SELECT … FROM awsdatacatalog.…` | refused, SQLSTATE `0A000`: *"The MV references an unsupported database: awsdatacatalog"* (measured 2026-11-22, `SUP-459`), to a user whose `SELECT` and `CREATE TABLE … AS` over the same table succeeded within the minute |
| `CREATE MATERIALIZED VIEW awsdatacatalog.<database>.<name> USING ICEBERG LOCATION '…' AS …` | read from Redshift's pages on 2026-12-04 and unmeasured: Redshift writes the view to S3 as an Iceberg table registered in the Glue Data Catalog, refreshed by hand. Its sources are Iceberg tables of format version 2 or lower in the view's own account and Region, with no Lake Formation filter, so a table read through a link to another account cannot be one. Read again 2026-12-11: the create and the drop are refused inside a transaction block, so a notebook's session goes into autocommit before its first statement (§J); only the owner refreshes or drops the view; the drop leaves the view's files in S3; the page on querying Iceberg tables lists federated identity as unsupported for writes |
| a view over an external schema mapped to the Glue database | untried; no external schema exists in either warehouse |

Stage 19's verification xiv runs the Iceberg form in Sandbox, in the sitting SB2: a view `trades_by_desk` in
`eighth-experimentation`'s Glue database over `app_etl.trades_notional`, the user's choice of 2026-12-04. Its
access-role statements were applied from `main` that day, the access role's portal policy reading `v9`: the
map `iceberg_materialized_views`, one entry per view, becomes `ReadTheMaterializedViewsSources` (the source's
Glue reads) and `WriteTheMaterializedViewsTable` (`glue:CreateTable`, `UpdateTable` and `DeleteTable` on the
view's one table), and an entry leaves the map once its view is dropped. The simulator allowed each on the
view's table and read `implicitDeny` on another table of the same database and on the source. Lake Formation's
grants to the access role are made in the sitting; the create, the refresh and the drop are unmeasured.

### The portal's file upload

*Data → Add → Create table → Redshift table* uploads a file and offers the connection's compute, a database
and a schema. On 2026-11-23, with a three-row CSV, the schema `lab` and the database `sandbox`, *Next*
answered *"Cannot infer schema"* over IAM's wording: the access role's session *"is not authorized to
perform: kms:GenerateDataKey … because no identity-based policy allows the kms:GenerateDataKey action"*, on
`alias/awsds-sandbox-project`, the default key of the projects bucket, invoked by `fas.s3.amazonaws.com`
(`SUP-470`). The upload goes to S3 as the access role, which holds no `s3:` and no `kms:` action, so the
refusal precedes any `COPY`: `sys_query_history` held none and the namespace's default role was never
reached. Nothing was granted. The bucket and prefix the portal uploads to, and the `COPY` it would run, are
unread.

### `COPY` and `UNLOAD`

Both run as an IAM role the namespace holds, the default one or one a statement names, and the namespace
holds one: `awsds-<env>-warehouse-exec`, with no policy (5b decision 5, `WH-1` and `WH-1b`). Opening either is
a decision with a named requester, and it owes three things: a policy on that role that names a bucket
outside the lake's registered prefixes, since a warehouse reading a lake prefix directly would be a second
reader outside Lake Formation (D13); an egress rule on the warehouse's security group toward the S3 gateway
endpoint's prefix list; and a value of `max_query_execution_time` above its 120 seconds for the sitting,
since a first load of any size runs past it. `UNLOAD` writes query results to S3 and is a copy leaving the
engine: [`threat-model.md`](../threat-model.md) is read before it is opened. Redshift's lineage capture
leaves both statements out (§K).

### Bulk inserts from a notebook

`redshift_connector`'s parameterised `INSERT` is the measured path, at a handful of rows. No bulk load from a
DataFrame has run, each statement pays the 60-second minimum, and the 120-second ceiling ends a long one
(§C).

---

## W. The governed warehouse in Production

`awsds-prod-warehouse` holds the governed class: the database `governed`, written by the pipeline's path and
read through a Lake Formation datashare. It has no project tag, no connection object and no access role
(`WH-7` reads the absent tag as the pass), and Sandbox peers with no VPC that holds it. What differs from
Sandbox's warehouse object by object is §B's table; a release's whole road is
[`sagemaker-application.md`](sagemaker-application.md) §P, §T and §X, and the sittings that built this are
[`promotion.md`](promotion.md) §W and §N.

### Who writes and who reads

| Act | Database user | IAM principal and door | Holds |
|---|---|---|---|
| the schema, its quota, the roles, the users, every `GRANT` | `dbadmin` | the infrastructure user, the Data API with the admin secret, in a warehouse sitting | superuser |
| the tables' DDL | `IAMR:awsds-deploy-prod` | the pipeline's deploy role on the deploy runner, the Data API by IAM. The runner has no path to `5439`: `VPC-SharedServices` and `VPC-Workloads` do not peer | `gov_trades_ddl`: `USAGE, CREATE` on `trades`. It owns `trades.trades_notional` |
| the load | `IAMR:user-project@d7qcazihvr3s7k` | `deploy-production`'s project role as the Glue job `app-etl-load-<project id>`, over `5439` from the project's security group | `gov_trades_rw`: `USAGE` on `trades`, and `SELECT, INSERT, DELETE` on the deployer's tables by default privilege |
| the read from Sandbox | a Sandbox project's database user, on Sandbox's own workgroup | the datashare `trades_lf` through Data Governance's catalog (§G) | Lake Formation's grant |
| nothing, since release F | `IAMR:awsds-prod-job-exec` | the job role of the retired release path | still `gov_trades_rw`, and the role still carries `ConnectToTheGovernedWarehouse` and its `5439` rules; no workflow runs as it |

The admin secret never reaches the pipeline: a pipeline holding it could grant itself anything, and IAM
authentication leaves no standing credential (Stage 6h decision 2). The load's database user is named after
the project, not after the role: a Glue job's session carries no session tag, so `GetCredentials` takes the
project role's own `RedshiftDbUser` tag, `user-project@<project id>`, which DataZone writes (§I). The name
is known before the first connection, so the user is created ahead:

```sql
CREATE USER "IAMR:user-project@<project id>" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
GRANT ROLE gov_trades_rw TO "IAMR:user-project@<project id>";
```

On 2026-11-16 the grant was first written for `IAMR:<the project role's name>`, the name the Data page gives
in Sandbox, and the load failed with *"ERROR: permission denied for schema trades"* as
`IAMR:user-project@d7qcazihvr3s7k`.

### The governed class's statements

Stage 9 step 9.3, run on 2026-10-24 as the admin, one statement per `execute-statement`. A new theme repeats
the block from `CREATE USER` down with its own names, and its rows go to the grant register in the same
sitting.

```sql
-- in warehouse, dev and governed: PUBLIC loses what a new database grants it
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON DATABASE warehouse FROM PUBLIC;
-- the class container, from warehouse
CREATE DATABASE governed;
-- in governed
CREATE USER gov_trades_owner PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
CREATE SCHEMA trades AUTHORIZATION gov_trades_owner QUOTA 1 TB;
CREATE ROLE gov_trades_rw;
GRANT USAGE ON SCHEMA trades TO ROLE gov_trades_rw;
CREATE ROLE gov_trades_ddl;
GRANT USAGE, CREATE ON SCHEMA trades TO ROLE gov_trades_ddl;
CREATE USER "IAMR:awsds-deploy-prod" PASSWORD DISABLE NOCREATEDB NOCREATEUSER;
GRANT ROLE gov_trades_ddl TO "IAMR:awsds-deploy-prod";
-- what the deployer's user creates, the load's role may write: per creating user, no FOR ROLE
ALTER DEFAULT PRIVILEGES FOR USER "IAMR:awsds-deploy-prod" IN SCHEMA trades
  GRANT SELECT, INSERT, DELETE ON TABLES TO ROLE gov_trades_rw;
```

Read each database's `public` ACL before the revokes (`select nspname, nspacl from pg_namespace where
nspname = 'public'`). Production's `warehouse` and `dev` read `=UC/rdsdb` before and `=U/rdsdb` after, as
Sandbox's `sandbox` did on 2026-09-20; Sandbox's `warehouse` and `dev` read `=U/rdsdb` on 2026-09-21 with no
revoke recorded in either, a reading nothing explains (`SUP-125`).

### A warehouse sitting

The infrastructure user, account `Production`, permission set `InfrastructureAccess` (profile
`awsds-infra-prod`), raises and lowers the compute. The pipeline does neither, and `awsds-deploy-prod` cannot
lift a breached limit.

```bash
make hub-up
```

```bash
make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift
```

```bash
make down ENV=production ONLY=workloads-egress,warehouse-compute
```

`GROUPS=redshift` adds the `redshift-serverless` endpoint to `workloads-egress/`, which the load's
`GetWorkgroup` and `GetCredentials` cross; the hub serves `make up`'s proxy check alone. The usage limit
counts from zero with each workgroup. The user reads the free trial's balance in the Redshift Serverless
console before the sitting, after its last half-hour interval has closed, and the next day: 299.15 of 300.00
on 2026-12-04, the trial ending 2027-01-21 (§C).

### The DDL job

`production-warehouse-ddl` is a manual job of the tag's pipeline, after `production-deploy`, allowed to
fail since the compute is raised by hand. It runs `warehouse/<table>.sql` through the Data API as
`awsds-deploy-prod`, polls `describe-statement` every five seconds, cancels at 300 seconds, and reads back
`current_user` and the table's count (§E has the loop). Every statement is `IF NOT EXISTS` or guarded: a
`GRANT` and a table are state no plan sees, and the job reruns on every release that plays it.

| Fact | Reading |
|---|---|
| the deploy role's statements | `RunTheGovernedWarehouseDdl`: `redshift-data:ExecuteStatement` and `redshift-serverless:GetCredentials` on `workgroup/*`, since the workgroup's id changes at every raise. `FollowItsOwnStatements`: `CancelStatement`, `DescribeStatement`, `GetStatementResult` on `*` under `redshift-data:statement-owner-iam-userid = ${aws:userid}` |
| the follow actions authorize on no resource | granted on `workgroup/*` they matched nothing, and the first run's `DescribeStatement` was refused after its `ExecuteStatement` had created the table (2026-10-25, `SUP-138`) |
| a statement is visible to the session that ran it | `describe-statement` on the job's ids as the infrastructure user answers *"Query does not exist"*. The record of a pipeline's statement is the job's own output and the trail's `ExecuteStatement` event |
| played | `v0.4.2` (2026-10-25, the table), `v0.4.6` (2026-10-26), `v0.5.2` (2026-11-16). Later releases left it unplayed: the table exists, and nothing is owed until the DDL changes |
| the cancel | never run: no statement has passed 300 seconds |

### The load

The workflow `app-etl-warehouse`, created by the `prod` stage's bootstrap alone, has one task: it creates or
updates the Glue job `app-etl-load-<project id>` from the deployed definition and runs
`glue/load_warehouse.py` as the project role. The job reads the product table through the Glue Data Catalog,
asks `GetCredentials` for 900 seconds on `governed`, connects over JDBC, and in one transaction deletes the
rows of the trade dates it carries and inserts its own; then it counts them, and a count other than its rows
fails the run (§E has the pattern). Staging has no warehouse, so nothing rehearses it below Production.

The chain `awsds-prod-chain-app-etl-warehouse` (`production/chains/`) starts the workflow. Its schedule,
`cron(30 7 * * ? *)`, is `DISABLED`: a scheduled run that meets no workgroup fails at `GetWorkgroup`. Every
run so far was started by hand, with the compute up:

```bash
aws stepfunctions start-execution --state-machine-arn "arn:aws:states:us-west-2:<Production>:stateMachine:awsds-prod-chain-app-etl-warehouse" --profile awsds-infra-prod --region us-west-2
```

```bash
aws glue get-job-runs --job-name app-etl-load-<project id> --max-results 3 --profile awsds-infra-prod --region us-west-2
```

| Run | Result |
|---|---|
| 2026-10-25, as the job role | `FAILED`, *"java.net.SocketTimeoutException: Connect timed out"*: the job's security group had no egress rule toward the warehouse's |
| 2026-10-25, again | *"0 row(s) deleted, 30 inserted, 30 counted for the load's dates, as IAMR:awsds-prod-job-exec"* |
| 2026-11-16, as the project role | `FAILED`, *"ERROR: permission denied for schema trades"*: the grant named the wrong database user |
| 2026-11-16, again | *"30 row(s) deleted, 10 inserted, 10 counted for the load's dates, as IAMR:user-project@d7qcazihvr3s7k"*, the Glue run 126 s |

The job's streams are under `datazone-<project id>-dev/output` and `/error`. A failed run mails
`awsds-prod-alerts` through `awsds-prod-chain-app-etl-warehouse-failed`; a run that never started fires
nothing.

### What reaches the warehouse from a deployment project

| Path | Verdict |
|---|---|
| `redshift-serverless:GetCredentials` and `GetWorkgroup` as a workflow's worker | allowed by `awsds-prod-warehouse-load` (`production/studio/warehouse.tf`), attached to each project role under the project boundary |
| `5439` from the project's security group | admitted by `projects_5439` (`production/warehouse/security-group.tf`), since 2026-11-12 |
| the Data API and the Query editor | denied by the project boundary's fence, `redshift-data` and `sqlworkbench`, in Staging and Production (`DT-14`) |
| a person's session of the project role | denied `GetCredentials` by the person-session policy |
| any Redshift service in Staging | denied by the boundary: Staging holds no warehouse |

Every application of a target runs as one project role, so every application's load lands on the same
database user and holds every role granted to it (`TM-32`).

### The datashare, producer side

The governed read leaves Production as the datashare `trades_lf`, managed by Lake Formation in Data
Governance (Stage 9 decisions 5 and 14). The first setup, 2026-10-25, in order:

1. **Production, as the admin in `governed`**:

   ```sql
   CREATE DATASHARE trades_lf;
   ALTER DATASHARE trades_lf ADD SCHEMA trades;
   ALTER DATASHARE trades_lf ADD ALL TABLES IN SCHEMA trades;
   ALTER DATASHARE trades_lf SET INCLUDENEW = TRUE FOR SCHEMA trades;
   GRANT USAGE ON DATASHARE trades_lf TO ACCOUNT '<Data Governance>' VIA DATA CATALOG;
   ```

   `ADD ALL TABLES` covers a table that already exists and `INCLUDENEW` the later ones.
2. **Production, the authorization** to `DataCatalog/<Data Governance>`: `production/warehouse/datashare.tf`
   since its adoption. `allow_writes` stays undeclared, since a declared `false` plans a replacement
   (`SUP-322`).
3. **Data Governance, its Lake Formation administrator**: the association of the share with the account's
   catalog and the federated Glue database `governed_trades` (connection `aws:redshift`, no description:
   `SUP-098`) are `data-governance/data/warehouse-share.tf`. By hand, and in the two registers: the Lake
   Formation registration of the share's ARN (`aws lakeformation register-resource --resource-arn <the
   share's ARN>`; the resource has no importer and the Data OU denies deregistering, `SUP-115`, `SUP-321`)
   and the LF-Tags, `layer=curated` on the database and `classification=internal` on the table.
4. **Sandbox**: §G.

The lake's tag grants to Sandbox reach the federated database with no named grant and no RAM invitation.
The consumer pays its compute and the producer its storage, and the share reads with the producer's
workgroup gone (`SUP-139`). Redshift's own row- and column-level security does not travel; Lake Formation's
filters do.

### Withdrawing a reader, and the producer's revoke

Withdrawing one reader is a Lake Formation revoke, in Sandbox for a project (§U) or in Data Governance for an
account. The producer's `REVOKE USAGE ON DATASHARE trades_lf FROM ACCOUNT '<Data Governance>' VIA DATA
CATALOG` removes the share for every consumer, and leaves a state no reading but `WH-16` notices (measured
2026-10-26, `SUP-140`):

| After the revoke | Reading |
|---|---|
| gone | the authorization, the association with the catalog, the federated table. `describe-data-shares` by ARN answers `InvalidDataShareFault` in both accounts |
| left | the Lake Formation registration, the database `governed_trades` with its creator's `ALL` and its tag, and every named grant in Sandbox |
| Sandbox's read | Glue's refusal, not Lake Formation's: *"EntityNotFoundException from glue - No glue catalog datashare is found with arn … and consumerId …"* |
| `production/warehouse/`'s plan | *1 to add*, the authorization |
| `data-governance/data/`'s plan | *"Error: Iteration over null value"* at `warehouse-share.tf`'s `for` (`SUP-323`): no plan of the lake's slice runs, for any change, until the share is back |

The re-grant is three acts in this order: the `GRANT USAGE ON DATASHARE` by SQL, which brings the consumer
back `PENDING_AUTHORIZATION`; `production/warehouse/`'s apply, which authorizes it; `data-governance/data/`'s
apply, which re-creates the association. Neither `authorize-data-share` nor `associate-data-share-consumer`
is run by command, or the states drift (Lesson 35), and `data-governance/data/` is planned from a tree that
carries every change applied to it (Lesson 79). The first read after the re-grant took 26 s and the next
0.2 s. The procedure is [`promotion.md`](promotion.md) §N.4a.

### A second table, theme or application

| Addition | Owes |
|---|---|
| a table in `trades`, created by the DDL job | nothing in the database: the default privilege covers it and `INCLUDENEW` shares it. Whether Sandbox reads it before a `classification` tag is put on it by hand is unmeasured |
| a table created by another creator | that creator's own `ALTER DEFAULT PRIVILEGES`, and a `GRANT` for each table that predates it (§T) |
| a new theme | the statements above for it, and for readers `ALTER DATASHARE … ADD SCHEMA` with `SET INCLUDENEW`, or a share of its own with its authorization, association, registration, federated database and tags |
| a second application that loads | in its repository, `warehouse/<table>.sql` with the DDL job, a load script and its test, a `<app>-warehouse` workflow created by the `prod` stage alone; here, a chain in `production/chains/`. Nothing in IAM or the security groups, which name `workgroup/*` and the project's group. Unbuilt as a procedure |

---

## G. Reading a governed share from a project

A governed table of Production's warehouse reaches Sandbox as the consumer database `governed_trades`,
created in Sandbox's warehouse from the federated database Data Governance registers (§W). The table's name
in Redshift is `governed_trades.trades.trades_notional`: the producer's schema, not the Glue database's.
The read needs Sandbox's workgroup alone; Production's may be down (`SUP-139`).

### What a project's session needs

Measured on 2026-10-25 (Stage 9 step 9.7). The two pieces that live in AWS belong to the **access role**,
the principal the portal's connection and a chained notebook use, never to the project role the database
user is named after: Redshift calls Glue and Lake Formation as the session's IAM principal (`SUP-139`).

| Piece | Lives in | Its absence reads |
|---|---|---|
| the access role's catalog read: `glue:GetDatabase`, `GetDatabases`, `GetTable`, `GetTables` on the lake's catalog, the federated database and its tables | `sandbox/warehouse/`'s `ReadTheGovernedShareCatalog`, on every project of the map | *"AccessDeniedException from glue - User: …assumed-role/awsds-sandbox-warehouse-access-<project id>/… is not authorized to perform: glue:GetTable"* |
| the access role's Lake Formation grant: `DESCRIBE` on `governed_trades`, `SELECT` and `DESCRIBE` on its tables | Sandbox's Lake Formation, granted by its administrator; the account holds the lake's tag grant with the grant option | Lake Formation's *"Insufficient Lake Formation permission(s)"* |
| `USAGE ON DATABASE governed_trades` for the project's database user | SQL, as the admin | the database is listed and refuses the query |
| `TEMP ON DATABASE sandbox` for the same user: the share's table is an external table, and the session's database holds the query's temporary objects | SQL, as the admin; `PUBLIC` holds no database privilege | *"Failed to incorporate external table "trades"."trades_notional" into local catalog. Error=permission denied to create temporary tables in database "sandbox""* |
| the producer's share | Production's SQL and the two adopted slices (§W) | *"EntityNotFoundException from glue - No glue catalog datashare is found with arn …"*, and `WH-16` fails. Every Lake Formation grant stays after a producer's revoke, so the grants prove nothing about the share |

### Admitting a project

The project is in the map and holds its connection (§P). As the infrastructure user in `Sandbox Account 1`,
permission set `InfrastructureAccess` (`awsds-infra-sandbox-1`), the account's Lake Formation administrator:

```bash
aws lakeformation grant-permissions --principal "DataLakePrincipalIdentifier=arn:aws:iam::<Sandbox>:role/awsds-sandbox-warehouse-access-<project id>" --resource '{"Database":{"CatalogId":"<Data Governance>","Name":"governed_trades"}}' --permissions DESCRIBE --profile awsds-infra-sandbox-1 --region us-west-2
```

```bash
aws lakeformation grant-permissions --principal "DataLakePrincipalIdentifier=arn:aws:iam::<Sandbox>:role/awsds-sandbox-warehouse-access-<project id>" --resource '{"Table":{"CatalogId":"<Data Governance>","DatabaseName":"governed_trades","Name":"trades.trades_notional"}}' --permissions SELECT DESCRIBE --profile awsds-infra-sandbox-1 --region us-west-2
```

Then, with the workgroup up, as the admin in `sandbox`:

```sql
GRANT USAGE ON DATABASE governed_trades TO "IAMR:datazone_usr_role_<project id>_<environment id>";
GRANT TEMP ON DATABASE sandbox TO "IAMR:datazone_usr_role_<project id>_<environment id>";
```

The table's `SELECT` reads back as `TableWithColumns` with the column wildcard, and a `list-permissions`
filtered by principal returns nothing on these resources: read the grants by resource. The rows go to both
registers of [`AWS_STATE.md`](../../AWS_STATE.md) in the same sitting. The read, from the project's Query
editor on `sandbox`:

```sql
SELECT current_user, count(*), min(trade_date), max(trade_date) FROM governed_trades.trades.trades_notional;
```

### Readings on this path

- **The session's database decides the read.** The Query editor opens on the connection's database, and in
  `dev` the read is refused for want of `TEMP` there (read 2026-10-26, while the connection named `dev`).
  The connection names `sandbox` since 2026-11-19; one the portal has just made is moved by §P's step 4a.
- **`awsdatacatalog.governed_trades…` is no route**: it answers *"permission denied for database
  awsdatacatalog"* to a user without `USAGE` there, and the consumer database is the designed one.
- **A password user is refused**: as `dbadmin`, *"ERROR: Current user is not authenticated with IAM
  credentials."* A share registered with Lake Formation is read by an IAM-derived user alone.
- **The account's Lake Formation administrator reads under the account's grant**, with no grant of its own:
  the infrastructure user's IAM session, a superuser in the database, read the 30 rows through the Data API.
- **A grant to the project role does nothing.** The first grant of 2026-10-25 named it, the read stayed
  refused until the access role held its own, and the project role's grant was revoked.
- **The first read after a re-grant of the share took 26 s**, the next 0.2 s.
- **A refusal is attributed from the trail's `errorMessage`**, never from `eventName`: Lake Formation's
  reads as *"Required Describe on <database>"*, Glue's as *"An unknown error occurred"*.

### A second governed database

Two pieces repeat once, whatever the number of projects: the consumer database in Sandbox's warehouse, a
statement of its own with no transaction, as the admin,

```sql
CREATE DATABASE <name> FROM ARN 'arn:aws:glue:us-west-2:<Data Governance>:database/<name>' WITH DATA CATALOG SCHEMA <name>;
```

and its database and tables among `ReadTheGovernedShareCatalog`'s resources, which name `governed_trades`
alone. Then the per-project grants above. A consumer grants on the whole database, and `SELECT` is the only
verb a shared object takes. Unwiring is §U.

### The other ways governed data reaches a project's session

| Path | Section |
|---|---|
| a lake table a project subscribed to in the catalog, read in place through `awsdatacatalog` and copied by `CREATE TABLE … AS` | §D |
| a Redshift table published as an asset and subscribed to by a project that holds a workgroup of its own | §K |
| the warehouse's own tables read by Athena or Spark through a federated catalog | §E |

---

## K. The warehouse in the SageMaker Catalog

A relation of the warehouse enters the catalog through a Redshift data source on a project's connection.
Every piece below was built in Sandbox for one sitting, in `eighth-experimentation` (Stage 21 passes 2 and 3,
2026-11-22 and 2026-11-23), and removed: no Redshift data source, asset, data product or subscription target
stands, the `RedshiftServerless` blueprint is disabled and the project's connection keeps `lineageSync` off.
The catalog's own procedures are [`catalog.md`](catalog.md), §A assets, §P data products, §S sharing and §L
lineage; this section holds what the warehouse adds to them.

| Piece | Reading | Date |
|---|---|---|
| a Redshift data source importing tables and a view | works, once the access role holds the Data API statements below (`SUP-460`) | 2026-11-22 |
| the assets published, alone and in a data product | works | 2026-11-22 |
| a subscription delivered to a consumer's workgroup | failed, *"Secret ARN can not be null or empty"*: the producer's connection authenticates by IAM (`SUP-469`) | 2026-11-22 |
| lineage from the warehouse's query history | works on a second connection, authenticated by a secret (`SUP-472`, `SUP-473`) | 2026-11-23 |
| the warehouse's table as a Glue table asset, through a federated catalog | imports; its subscription is unmeasured (`SUP-476`, §E) | 2026-11-23 |

The managed asset types are `amazon.datazone.RedshiftTableAssetType`, revision 18, and
`amazon.datazone.RedshiftViewAssetType`, revision 19, with the forms `RedshiftTableForm` and `RedshiftViewForm`.
`get-asset-type` refuses a member account's caller; `search-types --managed --search-scope ASSET_TYPE` answers
(`SUP-377`).

### A Redshift data source

*Manage → Data sources → Create* in the project's portal: Amazon Redshift, the connection
`redshift-serverless.redshift`, the database `sandbox`, a schema, an include rule (`trades_hot*` took a view
with the tables), *Publish assets to the Catalog* No, on demand. On a connection authenticated by IAM the
wizard notes *"This connection does not support importing data lineage because it does not use an Amazon
Redshift secret for authentication"*.

DataZone validates the source and runs it as the connection's **access role**, in a session named
`SYSTEM@<Tooling environment id>` that the project role opens, through the Data API:

| Moment | Calls, as the access role | Without the statement |
|---|---|---|
| the creation | `GetCredentials`, `redshift-data:ListDatabases`, `ListSchemas` | the source stands `FAILED_CREATION`, `VALIDATION_EXCEPTION`, IAM's wording naming `redshift-data:ListDatabases`, and never runs |
| a run | `redshift-data:ExecuteStatement` twice, each `statementName` `Console Query: <uuid>`, polled by `DescribeStatement` and read by `GetStatementResult`; no `ListTables`, no `DescribeTable` | *"Data source run failed - VALIDATION_EXCEPTION User: …assumed-role/awsds-sandbox-warehouse-access-<project id>/SYSTEM@<environment id> is not authorized to perform: redshift-data:ExecuteStatement …"*, after three attempts in 3 s |

Both statements are in `sandbox/warehouse/` for every project of the map:
`ImportTheWarehousesMetadataForADataSource` (the four metadata reads and `ExecuteStatement`, on the account's
workgroups) and `ReadTheDataSourcesOwnStatements` (`DescribeStatement`, `GetStatementResult`,
`CancelStatement` and `ListStatements` on `*`, under `redshift-data:statement-owner-iam-userid =
${aws:userid}`, the shape of AWS's `RSDataIAMSession`). The run's statement is a catalog query over
`svv_all_columns`, `svv_redshift_columns`, `pg_constraint` and `pg_attribute`, as the per-project database
user, so the source imports what that user's grants show. The run of 2026-11-22 added three assets in 9.4 s.

An asset's identifiers, in `AssetCommonDetailsForm`:

| Field | Value |
|---|---|
| `sourceIdentifier` | `arn:aws:redshift-serverless:us-west-2:<account>:table/awsds-sandbox-warehouse/sandbox/lab/<name>`, `view/` for a view |
| `externalIdentifier` | `<project id>:redshift:serverless:awsds-sandbox-warehouse:<account>:us-west-2:sandbox:lab:<TABLE or VIEW>:<name>` |

`get-asset` answers a contributor of the project (`awsds-infra-sandbox-1` in `eighth-experimentation`) and
refuses a non-member, Data Governance's infrastructure session included: *"User is not permitted to perform
operation: GetAsset"*. A source is deleted from *Manage → Data sources → Actions → Delete data source*, whose
dialog reads *"Deleting this data source will not delete assets it has already published, but no new runs will
occur."* A failed source is deleted before it is created again.

### Publishing a relation and a data product

Each asset's *Publish* opens with *Subscription approval* at *Required*; the listing reads `ACTIVE`, and the
toast calls a view a table. A data product takes the published assets, and its only metadata form here is
*Classification* (`catalog.md` §P). `./aws/catalog.py`'s `CT-18` reads `GlueTableAssetType` listings alone, so
neither a Redshift listing nor a product that holds only Redshift assets is in its reading; `CT-6` lists the
source with its runs.

Removal follows `catalog.md` §A's order, each object read on its page first: the data product unpublished and
deleted, each asset unpublished and deleted, then the source. A listing is not tied to its relation: on
2026-11-23 the product and its listings stood published for over an hour after their relations were dropped.

### A subscription to a Redshift asset

DataZone delivers a Redshift subscription as a datashare between the producer's and the consumer's
namespaces, written through a Redshift subscription target in the consumer's project. The target exists only
on a workgroup DataZone made, the `RedshiftServerless` blueprint's (below), never on the warehouse's
hand-built connection.

On 2026-11-22 `test-experimentation`, holding such a workgroup, requested the product
`sandbox-trades-hot`. The request was accepted at creation with no reviewer, the requester owning the
publishing project. The two grants read `GRANT_FAILED` 37 s later, each *"Secret ARN can not be null or
empty"*: the producer's assets came through a connection that authenticates by IAM and names no secret
(`SUP-469`). Neither namespace was written, no call reached Sandbox, and both portals read the subscription as
approved and shared, with no grant status. *Revoke* on the producer's *Subscriptions → Access* row removed the
failed grants.

A Redshift asset shared by subscription therefore needs a producer connection authenticated by a secret. The
retry was not run, the user's choice of 2026-11-23, so the path is unmeasured end to end, with the database
privileges that secret's user needs. The measured ways a project reads governed data in the warehouse are §G's
share and §D's copy.

### The blueprint's workgroup

D40 keeps the `RedshiftServerless` blueprint disabled. Stage 21's decision 1 (b) enabled it for one sitting
behind `redshift_serverless_enabled`, false by default, in `sandbox/sagemaker/` and
`data-governance/governance/`: the blueprint's configuration with its grant, AWS's
`AmazonDataZoneRedshiftManageAccessRolePolicy` on the manage-access role, the project key's statement for
Redshift, and an `ON_DEMAND` configuration in the profile `experimentation` whose `redshiftBaseCapacity` and
`redshiftMaxCapacity` are locked at `"4"`. The lock is the floor: the template reads a base of 128 and a
maximum of 0 as sentinels and the blueprint's own default maximum is `"512"`, so an unconfigured create gives a
workgroup on a price-performance target with a 512-RPU maximum (`SUP-378`).

With the switch on, a contributor of any `experimentation` project deploys one from *Resource blueprints →
Deploy → Redshift Serverless*, a form with a name and no capacity field. The deploy of 2026-11-22 took 1 minute
46 seconds and gave `test-experimentation`:

| Object | Reading |
|---|---|
| namespace `redshift-serverless-namespace-<environment id>` | database `dev`, an admin `admin` with a managed secret, the namespace and the secret under `alias/awsds-sandbox-project`, the project role its default and only IAM role, no log export |
| workgroup `redshift-serverless-workgroup-<environment id>` | base and maximum 4 RPU, in the project's security group (all traffic out), `search_path` `project, $user, public`, `max_query_execution_time` 14400 |
| connection `project.redshift` | database `dev`, `lineageSync` enabled on a daily schedule at the minute of its creation |
| subscription target `redshift.<name>-default-target` | applicable to both Redshift asset types, authorized principal `datazone_env_<environment id>`, its form naming the database `dev`, the admin secret, the workgroup and the schema `project` |
| database role `datazone_env_<environment id>` | granted `sys:superuser` by the deploy (`SUP-471`). A portal session carries that role as `RedshiftDbRoles`, so a member's session there would be a superuser session; unmeasured |

Such a workgroup is outside every guard of §C: the usage limit, the 120-second ceiling, `make down` and `make
status`. By their code, `./aws/warehouse.py`'s `WH-8` fails on any namespace or workgroup but the authored one
and `./aws/studio.py`'s `US-3` on the `RedshiftServerless` configuration while the switch is on; the recorded
readings are both passing after the removal. Removal is the portal's delete of the deployment (*"Deleting a
blueprint deployment is final and removes all connections created."*), which deletes the stack, the workgroup,
the namespace, the connection, its lineage job and the target, then the two applies in reverse. The sitting's
workgroup charged 960 `ChargedSeconds`, 0.10 USD.

### Lineage from the warehouse

A Redshift connection carries a `lineageSync` setting: a daily job that reads the warehouse's query history
and writes lineage to the domain (`catalog.md` §L). Its states here:

| Connection | `lineageSync` |
|---|---|
| the project's `redshift-serverless.redshift`, authenticated by IAM | off since 2026-11-19 (6h decision 3). The portal made it enabled, and its 39 daily runs from 2026-10-11 to 2026-11-18 each read `FAILED` with no error text, none opening a database session (`SUP-207`); §P's step 4a turns it off on a new connection |
| a connection authenticated by a secret | `null` until a data source on it is created with *Import data lineage* checked, which writes the job and its schedule at that minute |
| a blueprint's `project.redshift` | enabled at creation |

The lineage sitting of 2026-11-23, each piece removed within the half hour:

1. A database user for the pull, as the admin: `CREATE USER lineage_reader`, `GRANT ROLE "sys:operator"`,
   `USAGE ON SCHEMA lab`, `SELECT ON ALL TABLES IN SCHEMA lab`; its password in a secret tagged
   `AmazonDataZoneProject` with the project id. `sys:operator` reads every user's query text, so every member of
   the project reads it through that connection while it stands (`TM-40`, accepted for one sitting).
2. *Create connection* in the project, Redshift with *AWS Secrets Manager*. The form's JDBC URL names `dev`
   and is edited to `sandbox`.
3. A data source on that connection with *Import data lineage* checked. The first run started at the
   schedule's minute, read the seven days before its start, processed 19 statements in about three minutes and
   ended `PARTIALLY_SUCCEEDED`.

| Statement | In the graph |
|---|---|
| `CREATE TABLE … AS`, `INSERT … SELECT`, `CREATE VIEW` | an edge from each source to the target |
| `UPDATE`, `MERGE` | nothing |
| a statement with no input | a run into the table alone |
| `DROP TABLE` | a run whose output is the dropped table; the node stays |
| `CREATE TABLE … AS SELECT` from `awsdatacatalog` | the run's one failure, *"FATAL: Cannot connect to shared database "awsdatacatalog" created from Data Catalog ARN. …"* (`SUP-472`): a table copied from the lake has no upstream |

A table's node is `<database>.<schema>.<table>`, keyed by the Redshift ARN of the table above, and a statement's
is `query-hash-<hash>` with its text in a `QueryForm`. A Redshift asset joins its node because its
`sourceIdentifier` is the same ARN (`SUP-473`). The graph reaches neither the lake's table nor a Glue job's
events, and the Glue table asset a federated catalog gives the same relation is keyed by its Glue ARN and never
meets these nodes (`SUP-476`). AWS's page leaves out of the capture external tables, `COPY` and `UNLOAD`,
`MERGE` and `UPDATE`, datashares and events over 16 MB (read 2026-11-17).

The removal: the switch unchecked on the data source's *Edit connection* panel, which keeps the job and its
schedule; the source deleted; the connection removed; `REVOKE ROLE "sys:operator"`, the two `REVOKE`s on
`lab`, `DROP USER lineage_reader`; the secret deleted. The lineage nodes outlive all of it.

---

## E. Other engines

A query engine is a choice per workload (D40), and the warehouse is one of several the estate runs: Spark on
Glue, Athena, dbt on Athena, Python in a space. This section holds how another engine reaches the warehouse's
tables. Redshift reading another engine's tables is §D (`awsdatacatalog`) and §G (the governed share).

| Engine and direction | Path | State |
|---|---|---|
| a Glue Spark job writing the warehouse | JDBC from the job's driver, with `GetCredentials` | measured in Production, 2026-10-25 and 2026-11-16: the governed load |
| a pipeline job or a laptop running SQL | the Data API | measured: the governed DDL, every instrument of §V |
| a space running SQL | `redshift_connector`, or the Data API as the project role | measured, §J |
| Redshift reading its own namespace through a federated catalog | `"<database>@<catalog>"` | measured in Sandbox, 2026-12-04 (`SUP-475`) |
| Athena reading a warehouse table | the federated catalog with data lake access | measured, 2026-12-04; each read a minute of a managed workgroup at 128 RPU, 0.77 USD |
| Athena writing one | the same | refused by KMS before Lake Formation decides (`SUP-518`) |
| Spark on Glue 5.0 reading one, from a notebook | the federated catalog as an Iceberg catalog | measured, 2026-12-04: reached by neither endpoint (`SUP-516`, `SUP-517`) |
| Spark through the Spark-Redshift connector or a Glue Redshift connection | JDBC, a temporary directory in S3, `COPY` and `UNLOAD` | not built: the namespace role holds no policy (5b decision 5) |
| dbt | `dbt-redshift` | not taken: dbt runs on Athena (Stage 20 decision 1 (a)) |
| EMR Serverless, a Visual ETL flow, a Redshift operator in a workflow, a `%%sql` cell | | unmeasured |
| Athena for Apache Spark | | disabled: it runs outside every VPC (`SUP-117`) |
| Athena reading a Lake Formation-managed datashare | | unsupported by AWS: *"Athena doesn't support querying Amazon Redshift datashares managed by Lake Formation."* Production's governed class is that shape |

Nothing of the federated catalog stands. Stage 21 built it in Sandbox for two sittings, 2026-11-23 and
2026-12-04, and removed it in each; its pass 9 builds it once more in SB2, before 2026-12-19, to read a
subscription to its table (decision 6 (b)). The governed class keeps the datashare (Stage 9 decision 5). An
Iceberg engine over a warehouse stays a choice per workload, and D40 names what that choice weighs: 128 RPU
for each minute of reading, an AWS-owned key against [`GOVERNANCE.md`](../../GOVERNANCE.md) §Encryption, a
service role among Lake Formation's read-only administrators, and an interface endpoint for Spark.

### A Glue Spark job writing over JDBC

The only Spark path that reaches a warehouse here is a write: `examples/app-etl/glue/load_warehouse.py`, the
governed load of §W. The job reads the lake through the Spark catalog, collects the rows to the driver, asks
Redshift Serverless for temporary credentials and opens a JDBC connection with the driver Glue ships. It uses
no connector, no temporary directory, no `COPY`, no Data API and no role on the namespace.

```python
serverless = boto3.client("redshift-serverless")
endpoint = serverless.get_workgroup(workgroupName=WORKGROUP)["workgroup"]["endpoint"]
credentials = serverless.get_credentials(workgroupName=WORKGROUP, dbName=DATABASE, durationSeconds=900)

jvm = spark.sparkContext._gateway.jvm
jvm.java.lang.Class.forName("com.amazon.redshift.jdbc42.Driver")
properties = jvm.java.util.Properties()
properties.setProperty("user", credentials["dbUser"])
properties.setProperty("password", credentials["dbPassword"])
properties.setProperty("ssl", "true")
connection = jvm.java.sql.DriverManager.getConnection(
    f"jdbc:redshift://{endpoint['address']}:{endpoint['port']}/{DATABASE}", properties
)
connection.setAutoCommit(False)  # the delete and the insert commit together, or neither does
```

The load deletes the dates it carries, inserts in one batch, commits, and counts as `current_user`; any
exception rolls back. What the path needs, as built in Production:

| Layer | Piece |
|---|---|
| IAM | `redshift-serverless:GetCredentials` and `GetWorkgroup` on the workgroups: `ConnectToTheGovernedWarehouse`, on the deployment project's role |
| the API's network | the `redshift-serverless` interface endpoint in the job's VPC, `GROUPS=redshift` on `workloads-egress`; a Glue worker has no proxy |
| the data's network | the job's Glue network connections in the project's subnets, an egress rule on the job's security group toward the warehouse's, and the warehouse's `5439` ingress from it. Without the egress rule the job reads *"java.net.SocketTimeoutException: Connect timed out"* |
| Redshift | a role granted to the door's database user, `IAMR:user-project@<project id>` for a deployment project's job (`SUP-205`); the table is the deployer's |
| the compute | the workgroup up: a run with it down fails at `GetWorkgroup` |

The job is created and started by a workflow's `GlueJobOperator` on Glue 6.0 with two `G.1X` workers. Rows
travel through the driver's memory and one JDBC batch, so the pattern is no bulk path; 30 rows is the largest
load measured. In Sandbox the pattern is unmeasured from a Glue session or job: its pieces exist for a project
of the map, and which database user such a session lands on is unread.

### SQL through the Data API

The Data API runs a statement over HTTPS, with no path to `5439`. It is asynchronous and has no waiter: the
caller polls `describe-statement` and reads `get-statement-result`, and a statement goes on running, and
billing, after its caller stops polling (`SUP-137`). The pipeline's form, from the manual job
`production-warehouse-ddl`:

```bash
run_sql() {
  id="$(aws redshift-data execute-statement --workgroup-name awsds-prod-warehouse --database governed --sql "$1" --query Id --output text)"
  deadline=$(( $(date +%s) + 300 ))
  while :; do
    sleep 5
    status="$(aws redshift-data describe-statement --id "$id" --query Status --output text)"
    case "$status" in
      FINISHED) echo "$id FINISHED"; return 0 ;;
      FAILED|ABORTED) echo "$id $status: $(aws redshift-data describe-statement --id "$id" --query Error --output text)"; return 1 ;;
    esac
    if [ "$(date +%s)" -ge "$deadline" ]; then
      aws redshift-data cancel-statement --id "$id" --output text
      return 1
    fi
  done
}
```

| Caller | Identity in the database | What gates it |
|---|---|---|
| the infrastructure user from a laptop, with `--secret-arn` | the admin | the secret's read; no VPN is needed, a workgroup is |
| the same user without the secret | `IAMR:AWSReservedSSO_InfrastructureAccess_…`, a superuser | the permission set |
| the deploy role from the deploy runner | `IAMR:awsds-deploy-prod`, owner of the governed tables | the role's statement on the workgroup |
| a Sandbox project role, from a space | the per-person user, created by the call | the schema `GRANT` alone: AWS's managed policy admits the call on any workgroup wearing the wide tag (§O) |
| the access role, for a data source | the per-project user | §K's two statements |
| the human persona | none | refused by `DenyMintingARedshiftDatabaseSession` |
| a project role in Staging or Production | none | the fence denies `redshift-data` |

No VPC holds a `redshift-data` endpoint (`terraform-modules/vpc-egress/endpoints.tf`). A space's call leaves
through the proxy. A Glue worker and an MWAA Serverless worker have no proxy and their spokes no default
route, so the Data API is closed to a job and to a workflow's task. `DescribeStatement`, `GetStatementResult`
and `CancelStatement` take no resource and answer the identity that ran the statement alone (`SUP-138`):
another session's statement reads *"ResourceNotFoundException … Query does not exist"*.

### The warehouse as a federated catalog

A namespace registered to the Glue Data Catalog becomes a federated catalog, one child catalog per database
and one Glue database per schema. Lake Formation then governs its tables, and three kinds of engine read
them: Redshift itself, Athena, and Spark through Glue's Iceberg REST catalog. AWS's pages give read and
write to the outside engines and refuse them DDL. Stage 21's decision 3 (b) built it for a sitting, and its
decision 5 (b) kept the sitting to reads.

What stood on 2026-12-04, in the order it was made, as the infrastructure user in `Sandbox Account 1`,
permission set `InfrastructureAccess` (`awsds-infra-sandbox-1`), with `make up ENV=sandbox GROUPS=redshift`:

| Piece | How | Serves |
|---|---|---|
| the data transfer role `awsds-sandbox-warehouse-data-transfer` and the access role's `ReadTheFederatedCatalog` | `sandbox/warehouse/` with `data_transfer_role_enabled=true` and `federated_catalog_read_enabled=true`, naming `all_projects_tag_enabled=true` as every plan of that slice does (§P) | data lake access; Redshift's read |
| the transfer role on the account's data key, through S3 | `sandbox/data/` with `data_transfer_key_statement_enabled=true` (Stage 21 decision 4 (b)) | data lake access |
| `AWSServiceRoleForRedshift` among Lake Formation's read-only administrators | `put-data-lake-settings` with the whole structure as read, the role appended (Lesson 60). `sandbox/data/` plans no change over it (`SUP-520`) | Redshift's read |
| the registration | `redshift register-namespace`, then `associate-data-share-consumer` on the `INTERNAL` datashare `…/ds_internal_namespace` it creates, then `lakeformation register-resource` on that datashare | every engine |
| the catalog `stage21_warehouse` | `glue create-catalog` with `FederatedCatalog` `{Identifier: <the datashare>, ConnectionName: "aws:redshift"}` and empty default permissions | every engine |
| Lake Formation's grants | `DESCRIBE` on the catalog, on its child `stage21_warehouse/sandbox` and on the database `lab`; `DESCRIBE` and `SELECT` on the table; to the access role and to the project role | the access role for Redshift, the project role for Athena and Spark |
| data lake access | `glue update-catalog` with `DataLakeAccessProperties` `{DataLakeAccess: true, DataTransferRole: <the role>}` | Athena and Spark |

```bash
NSID='ServerlessIdentifier={NamespaceIdentifier=awsds-sandbox-warehouse,WorkgroupIdentifier=awsds-sandbox-warehouse}'
aws redshift register-namespace --namespace-identifier "$NSID" --consumer-identifiers "$A" --profile awsds-infra-sandbox-1
aws redshift describe-data-shares-for-consumer --consumer-arn "arn:aws:glue:us-west-2:${A}:catalog" --profile awsds-infra-sandbox-1
aws redshift associate-data-share-consumer --data-share-arn "$DS" --consumer-arn "arn:aws:glue:us-west-2:${A}:catalog" --profile awsds-infra-sandbox-1
aws lakeformation register-resource --resource-arn "$DS" --profile awsds-infra-sandbox-1
aws glue create-catalog --name stage21_warehouse --profile awsds-infra-sandbox-1 --catalog-input "$(jq -cn --arg ds "$DS" '{CreateDatabaseDefaultPermissions: [], CreateTableDefaultPermissions: [], FederatedCatalog: {Identifier: $ds, ConnectionName: "aws:redshift"}}')"
```

`$A` is the account id and `$DS` the datashare's ARN as the second command lists it. The whole block, with
the grants and the settings' `jq`, is [Stage 21](../stages/stage-21-redshift-s3-data-products.md)'s pass 8.

Readings that decide a step:

- **Prerequisites from AWS's pages**: the database under snapshot isolation (`svv_redshift_databases` read
  `dev`, `sandbox` and `warehouse` so), lowercase names, and a namespace in use, since one *"not being
  actively used"* is not mounted *"until the namespace is used again"*: the registration follows a statement.
  Redshift's Region list for Iceberg compatibility names US West (N. California) and not US West (Oregon),
  where every call here succeeded.
- **`get-catalogs --parent-catalog-id … --recursive` is refused**, *"GetCatalogsRecursive is supported only at
  the account level"*; without `--recursive` it lists the child catalogs.
- **`update-catalog` refuses the `CustomProperties` its own `get-catalog` returns**, *"CatalogCustomProperties
  and IcebergOptimizationProperties can only be present for root catalog."* The update passes `CatalogInput`'s
  other fields, and the property stays (`SUP-474`).
- **Data lake access creates compute.** In the same second Glue calls `CreateManagedWorkgroup`: a Redshift
  Serverless workgroup named `<account>:<catalog>`, under an AWS-owned key, `AVAILABLE` within 45 seconds. It
  appears in `list-managed-workgroups` alone, never in `list-workgroups`, `list-namespaces` or `make status`,
  and its metrics publish under its own UUID. No cluster is created, so `DenyRedshiftProvisionedClusters`
  refuses nothing.
- **A catalog federated over a datashare does not cross accounts whole**, and Redshift mounts one only in its
  own account and Region. Production's namespace registered to Data Governance would be permanent there
  (`DenyLakeDeletionAndDeregistration`) and would put compute in that account (D22).

Removal, each step read back absent: data lake access off by the same `update-catalog` with `{DataLakeAccess:
false}`, which deletes the managed workgroup in the same second; the grants revoked; `glue delete-catalog`;
`lakeformation deregister-resource`; `redshift disassociate-data-share-consumer`; `redshift
deregister-namespace`; the seat taken out of the settings, the result compared with the file saved before it,
arrays sorted (`SUP-108`); `sandbox/data/` back first, so the key policy never names a deleted role, then
`sandbox/warehouse/`.

#### Redshift through the catalog

Redshift's name for a federated database is `"<database>@<catalog>"`, and data lake access is not needed:

```sql
SELECT * FROM "sandbox@stage21_warehouse"."lab"."stage21_fed";
```

The Query editor's session read the three rows in 16.7 s on its first try, as `IAMR:` the project role, Glue's
`BatchGetTable` coming from the access role (`SUP-139`). `svv_redshift_databases` never lists the name, before
or after a read. The admin, a password user, is refused *"Current user is not authenticated with IAM
credentials."* On 2026-11-23, without the seat and with grants to the project role alone, the same statement
answered *"ERROR: "sandbox@stage21_warehouse" does not exist"*. Before the read of 2026-12-04, 28 minutes
after the grants, came the seat, the access role's grants, its Glue reads and the producer project's *Update
project*; which of the four the read needed is not separated (`SUP-475`). The editor's autocomplete fails over
a federated name whatever the grants: it passes Redshift's spelling to Glue as a catalog id (`SUP-493`).

#### Athena through the catalog

The portal's query editor, catalog `stage21_warehouse/sandbox`, database `lab`, the project's workgroup:

| Statement | Reading |
|---|---|
| `SELECT * FROM stage21_fed LIMIT 100` | `SUCCEEDED` in 14 s, the three rows, as the project role |
| the table's *Preview data*, before data lake access | *"GENERIC_INTERNAL_ERROR: No scheme for file system location: <table>"* |
| the same, with data lake access and without Redshift's pieces | *"GENERIC_INTERNAL_ERROR: Malformed request: ERROR: "sandbox@stage21_warehouse" does not exist"*, the managed workgroup's answer |
| `INSERT INTO stage21_fed VALUES (10, 'athena')` | `FAILED` in 4 s: the data transfer role *"is not authorized to perform: kms:GenerateDataKey"* on the project key, the key of the workgroup's results location, through S3 (`SUP-518`). The table kept its rows |

A read runs on the managed workgroup, not on the warehouse: the `SELECT` of 2026-12-04 was one `UNLOAD` there,
2.4 s, to a staging bucket `redshift-staging-bucket-<uuid>` that goes with the workgroup. The workgroup runs at
128 RPU (`ComputeCapacity`, read 2026-12-04, `SUP-474`), and each minute it computes charges 7,680 RPU-seconds,
0.768 USD, against the 0.024 USD a minute of the 4-RPU warehouse: three failed previews of 2026-11-23 charged
three minutes, 2.30 USD, for 4 `ComputeSeconds`, the read of 2026-12-04 one minute for 305, and the refused
`INSERT` nothing. Neither `list-managed-workgroups` nor the delete's response carries a capacity. The usage
limit, the 120-second ceiling and `make down` do not reach it; only data lake access off removes it. An
`INSERT` that lands would need the transfer role on the project key and an `INSERT` grant, and neither is
written: whether Lake Formation refuses an `INSERT` under `SELECT` is unmeasured, KMS refusing first.

#### Spark through the catalog

A notebook in a project's space, on the connection `project.spark.fineGrained` (Glue 5.0 under Lake
Formation's fine-grained access), with the catalog declared in the session's settings. Both forms failed on
2026-12-04, and no `INSERT` was sent:

| Catalog in the session | Reading |
|---|---|
| Iceberg's `glue` type: `glue.id` `<account>:stage21_warehouse/sandbox`, `glue.account-id`, `glue.catalog-arn`, `client.region` | the table resolves, the plan holding `RedshiftRelation("sandbox@stage21_warehouse"."lab"."stage21_fed")`; then *"SparkFGACException: Spark FGAC experienced an internal error(…) while executing this request"* two minutes later. The session reads through the Redshift Data API, `redshift-data.us-west-2.amazonaws.com`, from inside the VPC, where no endpoint and no default route exist (`SUP-516`) |
| Iceberg's `rest` type on `https://glue.us-west-2.amazonaws.com/iceberg`, `warehouse` `<account>:stage21_warehouse/sandbox`, SigV4 signing as `glue` | without `client.region`, *"Cannot initialize LakeFormationAwsClientFactory, please set client.region to a valid aws region"*; with it, *"Either glue.id or glue.account-id is set with non-default account. Cross account access with fine-grained access control is only supported with AWS Resource Access Manager."*, though the catalog is the session's own account's (`SUP-517`) |

Before the failure the session called `GetManagedWorkgroup` as the project role and the Data API's
`GetStagingBucketLocation` as the transfer role, and never `ExecuteStatement`. Lake Formation's notes give
Glue's extension endpoint, `https://glue.<region>.amazonaws.com/extensions`, as the only door to tables in
Redshift managed storage; a `rest` catalog on that URL was never configured.

A Spark read of the warehouse in Sandbox therefore owes, none of it decided:

1. a `redshift-data` interface endpoint in the spoke: a new entry in `vpc-egress`, a module tag, the caller's
   pin and the `NO_PROXY` list read again ([`sg-proxy.md`](sg-proxy.md));
2. the catalog with data lake access, which leaves a managed workgroup at 128 RPU, 0.77 USD for each minute
   it computes, under an AWS-owned key, and a service role among Lake Formation's read-only administrators for
   as long as it stands;
3. a session that starts (below);
4. the measurement itself: nothing after `ExecuteStatement` has been observed, the unload to the staging
   bucket and the session's read of it included.

Unmeasured over the catalog: `project.spark.compatibility`, a Glue job, EMR Serverless, and `pyiceberg`.

### A notebook's Spark session

A cell on `project.spark.fineGrained` or `project.spark.compatibility` opens a Glue interactive session: Glue
5.0, up to ten `G.1X` workers, an idle timeout of 60 minutes, as the project role, billed at 0.44 USD per
DPU-hour and unseen by `make status` (Lesson 81). It is stopped by hand. The sitting of 2026-12-04 used
5,447.685 `DPUSeconds`, 1.51 DPU-hours, for five sessions that read nothing.

From a space of a blueprint domain such a session fails at start, *"S3 bucket is not accessible for uploading
Spark Live UI log. Please check your S3 configuration."*: the library composes the session's two log paths
from the domain's `ProjectS3Path`, the bucket's root `shared/`, where no project role writes (`SUP-519`).
Turning the Spark UI off does not help. The standard path is a plain cell with no `%%configure`, and its
repair is Stage 6d's step 2.8 with decision 18, the user's. The sessions of 2026-12-04 opened on an interim
`%%configure` cell that carried both log paths under the project's own prefix (Stage 21's log); that cell is
not the path, and a notebook written for this estate does not carry it.

Spark under fine-grained access reads a lake table a project subscribed to by a plain cell, measured
2026-11-14 in a `Tooling` domain's space: a count of `trades_notional`'s ten rows, 3 minutes 6 seconds with
the session's creation. What fails is the warehouse's table through the federated catalog, not the engine.

### The Spark-Redshift connector and a Glue Redshift connection

Neither is used. Both read and write through `COPY` and `UNLOAD` against a temporary directory in S3, as an
IAM role attached to the namespace, and §D's three closed pieces close them: the namespace role holds no
policy, the warehouse's security group has no egress rule, and no decision has a requester. The project's
connection carries a `redshiftTempDir`, `s3://awsds-sandbox-smus-projects/<domain>/<project>/dev/redshift-tmp/`,
and nothing has been written there.

### dbt

dbt runs on Athena with `dbt-athena` (Stage 20 decision 1 (a), 2026-11-16), as a Bash task of a workflow, and
writes Iceberg tables in the lake; [`glue-dbt-lineage.md`](glue-dbt-lineage.md) is its runbook. `dbt-redshift`
1.11.2 exists for the same dbt Core and was not taken. It would need what the JDBC load needs, from the
MWAA Serverless worker: the `redshift-serverless` endpoint, `5439` from the worker's security group and a
grant to the door's database user. Its lineage would name
`redshift://<workgroup>.<account>.<region>.redshift-serverless.amazonaws.com:5439` and
`<database>.<schema>.<table>`, unmeasured against the domain's graph.

### Workflows, EMR Serverless and Visual ETL

- **A workflow's task** reaches a warehouse through a `GlueJobOperator` running the JDBC load, in Production
  alone. No workflow uses a Redshift operator: `RedshiftDataOperator` would need the Data API from a worker
  with no proxy and, in the targets, a hole in the fence; a SQL operator over `5439` would need the JDBC
  load's pieces.
- **EMR Serverless** is an enabled blueprint with an endpoint group of its own, and no application has been
  measured. AWS names it among the engines data lake access serves; whether its reader takes Glue 5.0's Data
  API route is unread.
- **A Visual ETL flow** reaches a target as a generated Glue job. No flow has read or written Redshift.
- **`%%sql` and the connection magics** are installed in the house image and unrun against the warehouse (§J).

---

## N. The network

A session reaches a warehouse on one of two planes: the database port, `5439/tcp`, inside the VPC, or an AWS
API (`redshift-serverless`, `redshift-data`, `sqlworkbench`) at that API's endpoint.
[`NETWORK.md`](../../NETWORK.md) holds the network as built; this section holds what a Redshift procedure
reads from it.

### The names and what each resolves to

| Name | Inside the VPC it resolves to | Carries |
|---|---|---|
| `<workgroup>.<account>.us-west-2.redshift-serverless.amazonaws.com` | the network interfaces of the workgroup's own managed VPC endpoint, one in each private subnet, in the warehouse's security group (`SUP-128`) | every `5439` session |
| `redshift-serverless.us-west-2.amazonaws.com` | the interface endpoint's one network interface while the group `redshift` is raised, public addresses otherwise | `GetCredentials`, `GetWorkgroup`, `GetNamespace` |
| `redshift-data.us-west-2.amazonaws.com` | public addresses: no slice holds that endpoint | the Data API |
| `sqlworkbench`'s API | nothing a VPC serves: the browser calls it from the laptop (§Q) | the Query editor |

The API's private name is a different subtree from the workgroup's host, so the interface endpoint's private
DNS does not capture the workgroup's address (measured 2026-10-10: the data host answered the workgroup's two
addresses while the API endpoint held `10.20.7.52`). The workgroup's addresses are new at every re-create, so
nothing names them. Its managed endpoint adds no hours to the account's VPC endpoint line (`SUP-455`).

### The `5439` path

A session on `5439` is a TCP connection from the client's network interface to the workgroup's. It takes no
interface endpoint and no proxy, and the workgroup requires TLS (`require_ssl`, `WH-2`): the endpoint answers
a PostgreSQL `SSLRequest` with `S`. What admits a client is the warehouse's security group, group to group and
never a CIDR, which would admit every network interface of the tier (Lesson 29).

| Account | Group | Ingress on `5439/tcp` | Egress |
|---|---|---|---|
| Sandbox | `awsds-sandbox-warehouse`, `[P]` in `sandbox/warehouse/` | one rule per project of the map `projects`, from the project's own group `datazone-<project id>-dev` (`project_5439`) | none |
| Production | `awsds-prod-warehouse`, `[P]` in `production/warehouse/`, in `VPC-Workloads` | from the job group `awsds-prod-jobs` (`jobs_5439`), and from each deployment project's group (`projects_5439`, since 2026-11-12) | none |

- **A client's own group must let the connection leave.** A project's group admits every destination. The
  job group `awsds-prod-jobs` admits the interface endpoints and the S3 gateway alone, so
  `production/warehouse/` writes that group's egress rule toward the warehouse
  (`jobs_to_warehouse_5439`, since 2026-10-25); without it the load read
  *"java.net.SocketTimeoutException: Connect timed out"*.
- **A missing ingress rule reads as a timeout**, `TimeoutError: timed out` at the socket, never as a
  denial: from `app-dbt-dev`, outside the map, on 2026-11-22. The wide tag opens no port.
- **A space's connection leaves the container through its own NAT**: the socket's local address read
  `169.255.254.1` and `169.255.254.3` on 2026-10-10, not a VPC address. The rule matches the space's network
  interface, which carries the project's group.
- **`inet_server_addr()` returns `NULL`** on Redshift Serverless, so a session does not read the workgroup's
  address from SQL; `socket.getaddrinfo` on the host does.
- **The warehouse originates nothing.** Neither group has an egress rule, the tier has no default route
  and no NAT, and the workgroup is neither publicly accessible nor on enhanced VPC routing (§B). `COPY`
  and `UNLOAD` would need an egress rule naming the S3 gateway endpoint's prefix list (§D).
- **EC2 refuses an apostrophe in a group's description and `>` in a rule's**, at apply;
  `./scripts/check-sg-descriptions.py` reads the permitted set. A group's description never changes after
  its creation, so Production's still names the job group alone.
- **The MWAA Serverless workers share Production's private subnets**, and no rule names their group: a
  workflow task reaches the warehouse through the Glue job it starts.

### An API call, by client

The door an API call takes is decided by the client's proxy variables and its `NO_PROXY`, never by whether an
endpoint exists (Lesson 40).

| Client | `redshift-serverless` | `redshift-data` |
|---|---|---|
| a space on the house image, whose `NO_PROXY` names `redshift-serverless.us-west-2.amazonaws.com` since `default-v0.5.0` (2026-10-10) | bypasses the proxy for the interface endpoint, so the group `redshift` must be raised: answered on 2026-11-22, its door unread in the trail. With the group down the name resolves to public addresses the tier has no route to; the timeout is [`sg-proxy.md`](sg-proxy.md)'s reading for other names, unmeasured for this one | through the proxy as a public call, the name being in no `NO_PROXY`: answered on 2026-11-22 |
| a space whose proxy variables are set and whose `NO_PROXY` lacks the name, the house image before `default-v0.5.0` | through the proxy as a public call, which the compute plane's `.amazonaws.com` entry admits: answered on 2026-10-10 (`Boto3/1.43.92`, no `vpcEndpointId`) | the same |
| a space with no proxy variables, AWS's image | the interface endpoint (measured 2026-10-10: `vpce-01b97415541ae0c2d`, `Boto3/1.43.75`); nothing answers without it | no path |
| a Glue worker, an MWAA Serverless worker | the interface endpoint: a worker has no proxy, which is why a load raises the group (§W) | no path: a Spark read through a federated catalog stops here (`SUP-516`, §E) |
| the laptop, the deploy runner | the client's own egress | the same. The Data API needs no path to the workgroup, so it runs SQL from outside every VPC (`SUP-136`); with no workgroup it answers *"Redshift endpoint doesn't exist in this region."* |

The two logs of 2026-10-10 disagree on whether the interface endpoint existed at the first `GetCredentials`
of that day; both read the call through the proxy and answered.

### The endpoint group `redshift`

`terraform-modules/vpc-egress` holds `redshift` as an optional group of one interface endpoint,
`redshift-serverless`, about 0.010 USD an hour while raised. `GROUPS=redshift` raises it in
`sandbox/egress/` and in `production/workloads-egress/` (§L).

| Caller | Needs the group |
|---|---|
| a notebook's `GetCredentials` on the house image (§J) | yes |
| a Glue job's `get_workgroup` and `get_credentials` (§W, §E) | yes |
| the Query editor (§Q), the Data API from a laptop or the deploy runner, `./aws/warehouse.py` | no |

Left out of the group, in `endpoints.tf`:

| Service | Reading |
|---|---|
| `redshift-data` | the file's reason is that no door calls it from inside a VPC. Two callers have since: a space, through the proxy, on 2026-11-22, and Glue 5.0's Spark, which found no path on 2026-12-04 (`SUP-516`). The Data API runs SQL with no `5439` rule in its way, and through an endpoint the proxy's log would not see the call either, so adding it is a decision, read against [`threat-model.md`](../threat-model.md) |
| `redshift` | the provisioned clusters' control plane, denied organization-wide |
| the `-fips` siblings | unused |

### The paths that do not exist

| From | To | Consequence |
|---|---|---|
| a Sandbox space | Production's warehouse | Sandbox's VPC and `VPC-Workloads` do not peer: governed data reaches Sandbox as §G's share |
| the deploy runner, in `VPC-SharedServices` | Production's `5439` | `VPC-SharedServices` and `VPC-Workloads` do not peer: the runner's door is the Data API by IAM (§W) |
| a laptop on the VPN | either `5439` | no rule admits the VPN's addresses: SQL from a laptop is the Data API as the infrastructure user (§V) |

A spoke's `make up` refuses while a hub host is stopped, the warehouse slices included, although a workgroup
uses nothing of the hub: the guard is `make`'s (§L).

---

## M. Upkeep

Nothing here runs on a schedule the estate owns: the service rotates the admin secret and patches the
workgroup, and the rest is read at a sitting. §B holds what each object is; this section holds what its upkeep
has read.

### The admin secret

Each namespace's admin, `dbadmin`, is the one password user, and Redshift owns its secret:
`redshift!<namespace>-dbadmin`, tagged `aws:secretsmanager:owningService`,
`aws:redshift-serverless:namespaceArn` and `Redshift`, under `aws/secretsmanager`, rotated every 30 days in a
two-hour window by the service-linked role `AWSServiceRoleForRedshift`.

| Namespace | Rotations | Next due |
|---|---|---|
| Sandbox's | 2026-10-20 at 01:22:07Z and 2026-11-19 at 00:23:23Z, both with no workgroup | 2026-12-19 at 01:59:59Z |
| Production's | 2026-11-22 at 01:17:08Z, with no workgroup since 2026-11-16 | 2026-12-22 at 01:59:59Z |

- **A rotation succeeds with no workgroup, and the database follows** (`EXC-13`, `SUP-129`). AWS's page says
  such a rotation fails and is never retried; here every one landed with the compute down, and at the next
  raise the Data API authenticated as `dbadmin` through the rotated secret (Sandbox 2026-10-25 and
  2026-11-22, Production 2026-11-22).
- **The reading after a rotation is `./aws/warehouse.py --sql`** at the next raise: its SQL authenticates
  with the secret. An authentication failure there is the secret and the database diverging, and the
  remedy is `secretsmanager rotate-secret` with the workgroup up, unexercised.
- **A date read from the CLI is in the laptop's zone** for Secrets Manager (`SUP-435`); `TZ=UTC` on the
  command gives UTC:

  ```bash
  TZ=UTC aws secretsmanager describe-secret --secret-id 'redshift!awsds-sandbox-warehouse-dbadmin' --query '[LastRotatedDate,NextRotationDate]' --output text --profile awsds-infra-sandbox-1 --region us-west-2
  ```

- **A rotation starts before its `NextRotationDate`**: Production's started 48 minutes ahead of it.
- **The secret never takes a project's tag or the wide tag**: either makes it readable by every project
  role through AWS's managed policy (§O), and `WH-7` fails on it.
- **Declaring the rotation off** is possible since provider 6.62.0 and unread on a Redshift-owned secret.

### The secret a failed create leaves

A `CreateNamespace` that fails after the secret is written rolls the namespace back and leaves the secret
(`SUP-121`). The next attempt reads *"Unable to create secret for the dbInstance because a secret with a
matching name exists"*, which is the residue of the first and not a name collision. The orphan is the secret
whose `aws:redshift-serverless:namespaceArn` tag names a namespace that no longer resolves; it is deleted
with a recovery window, never forced (`EXC-12`, closed 2026-09-20):

```bash
aws secretsmanager delete-secret --secret-id 'redshift!<namespace>-<admin username>' --recovery-window-in-days 7 --profile awsds-infra-sandbox-1 --region us-west-2
```

### The audit export

Each namespace exports `userlog`, `connectionlog` and `useractivitylog` to groups the slice creates with a
30-day retention. What they received:

| Account | Reading |
|---|---|
| Sandbox | nothing while a workgroup exists, since 2026-09-21 at 05:43:33Z (`EXC-16`, `SUP-144`): no session through the portal or a notebook was ever exported. The groups hold the namespace's own `rdsdb` sessions, about 29,000 a day, while no workgroup exists. The one window of user records is the admin's Data API sessions of 2026-09-21, 36 of the 268 `ExecuteStatement` calls CloudTrail holds for those two days |
| Production | its first session arrived (Stage 9 verification xxvi) |

The mechanism is unread and the configuration never changed. So the record of who connected and what ran is
never these groups:

| Question | Record |
|---|---|
| who minted a session, through which door | CloudTrail's `GetCredentials` events from `redshift-serverless`, with the person in `sourceIdentity` (§I) |
| which statements the Data API ran | CloudTrail's `redshift-data` events |
| which statements ran in the database, by any door | `sys_query_history`, as the admin, while the workgroup is up (§V) |
| which sessions opened | `sys_connection_log` (§V) |

A `FilterLogEvents` read of an empty group pages through empty responses with a `nextToken`: an empty first
page is not an empty group. Stage 11 rests no data-protection feed on these groups.

### The keys

Each namespace is encrypted with its account's data key, `awsds-sandbox-data` and `awsds-prod-data`, whose
automatic rotation is off since 2026-12-02 and 2026-12-03 (Stage 12 decision due 5). The key's policy admits
the namespace through the statement `AllowRedshiftServerlessViaServiceInThisAccount`, in `<env>/data/`, and
names `/aws/redshift/*` in its CloudWatch Logs statement where the audit groups ride the key. Both are owed
before a namespace's first apply: without the first, `CreateNamespace` fails with a text that names no key
policy (`SUP-127`, §F). A rotation on demand and a key's replacement are
[`kms-rotation.md`](kms-rotation.md); the replacement of a namespace's key is unmeasured there. A namespace
the `RedshiftServerless` blueprint makes lands under the project key (§K).

### Space

A schema's quota, what frees space and the `VACUUM` are §S. The `DataStorage` alarm reports 417 GB, 10 USD a
month, and nothing bounds the number of schemas.

### Patches and versions

The workgroup follows the service's `current` track, undeclared; nothing is scheduled and no maintenance
window is set. On 2026-10-11 it read patch 205, version `1.0.477953`. A workgroup is new at every raise, so
it starts on the track's version of that day.

### The provider and the parameter set

The workgroup's `config_parameter` is a set the provider owns whole (§B). Its upkeep:

1. **A parameter the service starts returning**, as `enable_large_strings_opt_in` since 2026-10-13: provider
   6.66.0 and later keep only the declared keys in state, and the plan reads `No changes` (2026-11-22). On
   6.65.0 and earlier the plan removes it at every run and `UpdateWorkgroup` answers *"ValidationException:
   You didn't specify any changes to the configuration parameters"*.
2. **A declared parameter's value is read back before it is trusted**: `get-workgroup --query
   'workgroup.configParameters'`, and `./aws/warehouse.py`'s `WH-11` for the session ceiling.
3. **The locks**: `sandbox/warehouse-compute/`, `production/warehouse-compute/` and `production/warehouse/`
   at 6.68.0, `sandbox/warehouse/` at 6.64.0. A lock moves with `terraform init -upgrade` and `terraform
   providers lock` for the platforms the repository names; `./scripts/check-provider-locks.py` reads them.
4. **A change is exercised by a plan of the slice**, with the compute up for the compute slices, and
   `-input=false` on every plan.

### Snapshots and recovery

No manual snapshot is taken. The service keeps recovery points, free under 24 hours, and
`delete-namespace` offers a final snapshot, the one place the snapshot meter could start (0.023 USD per
GB-month). No restore has run. Sandbox's tables are scratch by D40; Production's `governed` is rebuilt from
the lake by the DDL job and the load (§W), and what a rebuild does not carry is the SQL state: the users,
the roles, the grants and the datashare (§W's register).

### A teardown that is refused

- **`DeleteWorkgroup` answers `ConflictException`**, *"There is an operation running on the workgroup. Try
  to delete it later."*, for up to seventeen seconds after the usage limit's deletion, and the provider
  retries through it (`SUP-130`). A trail read after a clean `make down` carries these refusals.
- **The `redshift-serverless` endpoint's delete was refused `RequestLimitExceeded`** four times on a
  Production lowering of 2026-11-22 and then deleted.
- **A state lock on a warehouse or egress slice is a peer's**: wait. On 2026-11-22 a stale lock on
  `sandbox/egress` was released by the user's own `force-unlock`; a session never runs one.

### Removing a warehouse

No namespace has been removed since each was created, so the order is read from the code: the compute slice
down, the SQL state given up or snapshotted, the namespace slice destroyed with its access roles, security
group, alarms and log groups, then the admin secret, which `DeleteNamespace` leaves to its recovery window.
`DeleteNamespace` is denied to every principal but the infrastructure user, and a namespace created again
starts a free trial of its own only on an account that never had one (`SUP-145`).

---

## F. A failure by its wording

*The project cannot use the warehouse* is what a missing access role, a missing IAM action, a missing
`GRANT`, a missing security-group rule and a missing workgroup all look like. The wording separates them.

### Rules for reading a refusal

- **A workgroup that does not exist answers; it does not hang.** `make down` destroys it, and the API then
  reads `ResourceNotFoundException`. A timeout is a network path: a missing `5439` rule, or an endpoint a
  client's `NO_PROXY` sends it to (§N, Lesson 42).
- **The layers are read in §O's order**: the tag, IAM, the door, the SQL grant. `./aws/warehouse.py --sql`
  reads the first, the second and the fourth; no instrument reads the `5439` rules.
- **IAM's wording names one layer and may hide another** (`SUP-020`): the project role's `UpdateWorkgroup`
  read *"because no identity-based policy allows the redshift-serverless:UpdateWorkgroup action"* although
  the organization's policy also denies it.
- **Redshift Serverless hides a refused call's message in CloudTrail**: `errorMessage` reads
  `HIDDEN_DUE_TO_SECURITY_REASONS` and `requestParameters` `null` (`SUP-458`). The client's text is the
  evidence.
- **For `sqlworkbench`, the `eventName` is not the IAM action**: `GetResources` and `ExecuteQuery` events
  authorize `sqlworkbench:CreateConnection` and `sqlworkbench:DriverExecute`. Read `errorMessage`.
- **A refused `sts:AssumeRole` carries no target in the trail**: no `roleArn`, no `externalId`.
- **An absence by event name is checked by event source**: `lookup-events` by `EventName=GetResources`
  returned nothing where `EventSource=sqlworkbench.amazonaws.com` returned six (Lesson 62).
- **The portal's DataZone calls are in Data Governance's trail**, made by the domain's execution role in a
  session named `user-<Identity Center user id>`; the Redshift and STS calls are in Sandbox's.
- **The user agent separates the callers**: the house image's `Boto3`, AWS's image's, the portal's
  `aws-sdk-java`, the laptop's `aws-cli`.

### At a raise, a plan or a lowering

| Wording | Reading | Where |
|---|---|---|
| `awsds-prod-proxy stopped i-… <-- this one` | a spoke's `make up` refuses while a hub host is stopped: `make hub-up` first | §L |
| *"Error: Invalid value for variable"* on `variable "projects"` | a map of several projects with `all_projects_tag_enabled=false` | §P |
| a plan of `sandbox/warehouse/` shows changes nobody asked for | a plan that names one switch takes the other at its default: name both | §P |
| an existing project's policy reads *to change* when a project is added | its document is read at apply; the apply counts it unchanged (`SUP-356`) | §P |
| `WH-7` and `WH-11` fail with nothing wrong in AWS | the map changed in the code and its apply has not run; the instrument reads `variables.tf`, never the state | §P, §V |
| *"InvalidParameterValue: Invalid rule description. …"* | a `>` in a security-group rule's description, refused at apply | §N |
| *"Unable to create namespace. The key '…' is inaccessible."*, *"Unable to create namespace credential secret: The KMS key used to encrypt the secret is not accessible"* | the key's policy lacks the namespace's statement, or the secret was given the data key (`SUP-127`) | §B, §M |
| *"Unable to create secret for the dbInstance because a secret with a matching name exists"* | the secret a failed `CreateNamespace` left (`SUP-121`) | §M |
| *"ValidationException: You didn't specify any changes to the configuration parameters"* | a provider at 6.65.0 or earlier removing a parameter the service filled | §M |
| *"Only one DISABLE usage limit allowed per feature"* | a second usage limit with the `deactivate` action | §C |
| *"There is an operation running on the workgroup. Try to delete it later."* | `DeleteWorkgroup` right after the usage limit's deletion; the provider retries (`SUP-130`) | §M |
| *"No valid credential sources found"*, or a plan that stops at its first call | the `awsds` token is past its `expiresAt` (`SUP-465`), or `AWS_PROFILE` is unset | [`AWS-CLI.md`](../../../aws/AWS-CLI.md) |

### In the portal

| Wording | Reading | Where |
|---|---|---|
| *"Unable to assume AccessRole. User: …assumed-role/datazone_usr_role_… is not authorized to perform: sts:AssumeRole on resource: …role/datazone_usr_role_…"* | the form's *Access role ARN* holds the project role, which cannot assume itself: the project is not in the map and has no access role. The form lists the workgroup to such a project anyway, `ListWorkgroups` having no resource scope | §P |
| a `CreateConnection` `ValidationException` with no message, in Data Governance's trail | the same attempt, seen from the domain | §P |
| the connection reads `Available`, and `pg_user` holds no user for the project | the status is the object's; a database user is created when credentials are first used | §P |
| *"Trusted identity propagation is not enabled for this domain."* | the form's *IAM Identity Center* option, greyed: the access role is the only authentication | §P |
| *"Failed to fetch catalog"*, *"failed to fetch database"* under `awsdatacatalog` | the editor walking the lake's catalog as a role that holds no Lake Formation `DESCRIBE` there; by design | §Q |
| *"A problem occurred while getting autocompletion data"*, `autocompleteMsg.getMetadataErrorAccessDenied` | `glue:GetDatabase` refused to the session by Lake Formation; the SQL still runs | §Q |
| *"Redshift Clusters is unreachable. Please contact your admin."* | cosmetic: the provisioned service carries no event in the window | §Q |
| a schema is missing from the editor's tree | the session's user holds no privilege on it | §Q |
| *relation "…" already exists* on a statement that was not the one run | the editor ran one statement behind, once (2026-11-22) | §Q |
| *"User is not permitted to perform operation: ListConnections"* | DataZone's own authorization: the caller is not a member of the project (`SUP-157`, `EXC-17`) | §P |
| *"Cannot find connection with id: …"*, *"The given Job doesn't exist."* | a deleted connection took its lineage job with it (`SUP-207`) | §K |
| a lineage job's runs read `FAILED` with no error text | `lineageSync` on, on a connection authenticated by IAM (`SUP-207`) | §K |
| *"Cannot infer schema"* over *"…is not authorized to perform: kms:GenerateDataKey…"* | the file upload of *Create table*, as the access role (`SUP-470`) | §D |
| a querybook's create answers a quota error | the account's querybook quotas, 15, 10 and 5 since AWS's raise of 2026-11-19 (`SUP-182`) | [`SMUS.md`](../../SMUS.md) |
| *"State transition from [PendingCheckout] to [Deleting] is not allowed"* | the editor's own JupyterLab app, deleted too early (`SUP-225`) | [`sagemaker-application.md`](sagemaker-application.md) §D |

### In a notebook

| Wording | Reading | Where |
|---|---|---|
| `TimeoutError: timed out` at the socket, the name having resolved | no `5439` rule for the project's security group: the project is not in the map | §N, §P |
| a timeout in `connect()` with the socket test green | `GetCredentials` found no door: an image whose `NO_PROXY` names the service, with the group `redshift` down | §N |
| `ProgrammingError: {'S': 'ERROR', 'C': '42501', 'M': 'permission denied for schema lab', …}`, `current_user` reading `IAMR:user-…@<project id>` | a direct session lands on the per-person user, which holds nothing: chain through the access role (`SUP-205`) | §J |
| an `AccessDenied` naming `sts:AssumeRole` on the access role | the project is not in the map, or the external id is not the project id | §J |
| `InterfaceError: BrokenPipe: server socket closed. …` | measured once, 2026-10-10, on the driver's first statement after `connect()` returned; unexplained, and gone after the workgroup was rebuilt. The script's step 2b separates a session that died from a listener that is not Redshift | §V |
| the first `connect()` prints nothing for about a minute | measured once, 2026-11-22: the connection log read *initiating* and *authenticated* with no *disconnecting*, and the retry answered in 2 s; unexplained | §J |
| a `create` vanishes after the cell | the driver opens a transaction and does not autocommit: `commit()` | §J |
| a `KeyError` above the database's error in a traceback | the driver's statement cache; the real error is the one below it | §J |
| `ValueError` from `ipaddress.ip_address('None')` | `inet_server_addr()` returns `NULL` on Redshift Serverless | §N |
| `ComputeSeconds` holds about 4 RPU for an hour with no query | a session left open inside a transaction bills until the idle-session timeout | §C, §J |

### In SQL

| Wording | Reading | Where |
|---|---|---|
| *"ERROR: permission denied for schema <name>"* | the session's user holds no role on the schema; in `public`, `PUBLIC` holds no `CREATE` | §S, §P |
| *"permission denied for relation <table>"* | the reader's role holds no privilege on that table: no default privilege names its creator | §T |
| *"ERROR: Query reached usage limit"* | the workgroup's usage limit, breached: no query runs until the period turns or the limit is raised | §C |
| *"…cancelled by WLM abort action of Query Monitoring Rule "max_query_execution_time""* | the 120-second ceiling | §C |
| *"Transaction <n> is aborted due to exceeding the disk space quota in schema(s): (Schema: …, Quota: …, Current Disk Usage: …)"* | the schema's quota, at commit | §S |
| *"ERROR: Schema quota must be between 2048 and 524288000 MB"* | a quota under 2 GB or over 500 TB | §S |
| *"ERROR: Only superuser can alter schema quota."* | a project's user changing the quota | §S |
| *"permission denied for relation svv_schema_quota_state"* | the view is refused to a superuser too (`SUP-131`) | §S |
| *"ERROR: user "sbx_lab_owner" does not exist"* | `CREATE SCHEMA … AUTHORIZATION` given a role: a schema's owner is a user | §S |
| `DROP USER` refused | the user owns a relation: drop or reassign it first | §U |
| a query naming `username` on `sys_connection_log` is refused | the columns are `user_name` and `auth_method` | §V |
| `stl_connection_log` answers a missing column, then *permission denied* | refused to a superuser; `sys_connection_log` is the view | §V |
| `pg_default_acl` empty and `pg_class.relacl` null where a role reads | the legacy columns do not see a role: `svv_default_privileges`, `svv_relation_privileges` | §T |
| a cross-database write fails where the read works | Redshift writes in the session's database alone: the connection names `sandbox` (`SUP-208`) | §P |

### Through `awsdatacatalog` and a governed share

| Wording | Reading | Where |
|---|---|---|
| *"FATAL: Cannot connect to shared database "awsdatacatalog" …"* | it is no session database: three-part names from `sandbox` (`SUP-125`) | §D |
| *"permission denied for database awsdatacatalog"* | the database user lacks `USAGE ON DATABASE awsdatacatalog` | §D, §G |
| *"AwsClientException: AccessDeniedException from glue - Insufficient Lake Formation permission(s) on <table>"* | Lake Formation does not admit the session's IAM principal, the access role; a DataZone subscription's grant does not count (`SUP-461`) | §D |
| *"Insufficient Lake Formation permission(s): Required Describe on <table>"* one second after a grant on a resource link | the link's grant alone; the target table needs its own (`SUP-488`) | §D |
| *"AccessDeniedException from glue - User: …warehouse-access-<project id>/… is not authorized to perform: glue:GetTable"* | the access role's Glue statement does not name that database | §G, §D |
| *"Failed to incorporate external table … permission denied to create temporary tables in database "sandbox""* | the user lacks `TEMP` on the session's database | §G |
| *"ERROR: Current user is not authenticated with IAM credentials."* | a password user, the admin included, reading a share or a catalog that Lake Formation governs | §G, §E |
| *"EntityNotFoundException from glue - No glue catalog datashare is found with arn … and consumerId …"* | the producer's share is gone or not authorized: `WH-16` | §W |
| *"The MV references an unsupported database: awsdatacatalog"* (`0A000`) | a standard materialized view over the lake (`SUP-459`) | §D |

### The Data API

| Wording | Reading | Where |
|---|---|---|
| *"Redshift endpoint doesn't exist in this region."* | no workgroup | §L |
| a statement reads `FAILED`, *"ERROR: permission denied for schema lab"*, and a database user appears | a project role's call passed IAM under the wide tag and stopped at the schema's `GRANT`; the call created the per-person user | §O, §J |
| `DescribeStatement` `AccessDenied` after an `ExecuteStatement` that ran | the statement reads authorize on no resource: the owner condition's statement is missing (`SUP-138`) | §W, §E |
| *"ResourceNotFoundException … Query does not exist"* | another identity's statement id | §E |
| *"…with an explicit deny in an identity-based policy"*, naming no statement | the persona's `DenyMintingARedshiftDatabaseSession` | §I |
| an empty result from a warehouse that answers | a poll with no delay: the API has no waiter (`SUP-136`) | §V |
| a statement keeps running after its client stopped | the Data API cancels nothing: `cancel-statement` (`SUP-137`) | §C, §E |

### The catalog

| Wording | Reading | Where |
|---|---|---|
| a data source `FAILED_CREATION`, `VALIDATION_EXCEPTION`, naming `redshift-data:ListDatabases` | the access role lacks the Data API statements (`SUP-460`) | §K |
| *"Data source run failed - VALIDATION_EXCEPTION … is not authorized to perform: redshift-data:ExecuteStatement"* | the same, at a run | §K |
| *"Secret ARN can not be null or empty"* on a subscription's grants, `GRANT_FAILED` | the producer's connection authenticates by IAM (`SUP-469`) | §K |
| *"User is not permitted to perform operation: GetAsset"* | the caller is not a member of the owning project | §K |
| *"This connection does not support importing data lineage because it does not use an Amazon Redshift secret for authentication"* | the wizard's note on an IAM connection | §K |

### The federated catalog, Athena and Spark

| Wording | Reading | Where |
|---|---|---|
| *"GetCatalogsRecursive is supported only at the account level"* | `get-catalogs --recursive` under a parent catalog | §E |
| *"CatalogCustomProperties and IcebergOptimizationProperties can only be present for root catalog."* | custom properties on the nested catalog (`SUP-474`) | §E |
| *"Catalog id is invalid. The catalog id must be prepended with the account id prefix…"* | a catalog named without the account's prefix (`SUP-493`) | §E |
| *"… "sandbox@stage21_warehouse" does not exist"*, from Redshift or from Athena as *"GENERIC_INTERNAL_ERROR: Malformed request: ERROR: …"* | the session's principal does not yet see the catalog; which piece was missing is not separated | §E |
| *"GENERIC_INTERNAL_ERROR: No scheme for file system location: <table>"* | Athena on the catalog without its Redshift data lake access | §E |
| *"…is not authorized to perform: kms:GenerateDataKey"* on an Athena `INSERT` | the write's staging under a key the session does not hold (`SUP-518`) | §E |
| *"SparkFGACException: Spark FGAC experienced an internal error(…)"* | Glue 5.0's Spark calling `redshift-data` from a worker with no path (`SUP-516`) | §E |
| *"Cannot initialize LakeFormationAwsClientFactory, please set client.region to a valid aws region"*, *"Either glue.id or glue.account-id is set with non-default account. …"* | the `glue`-type Iceberg catalog's configuration (`SUP-517`) | §E |
| *"S3 bucket is not accessible for uploading Spark Live UI log. Please check your S3 configuration."* | a notebook's Spark session that never starts (`SUP-519`) | §E |

### A job in Production

| Wording | Reading | Where |
|---|---|---|
| *"java.net.SocketTimeoutException: Connect timed out"* | the job's group has no egress rule toward the warehouse, or the warehouse's has no ingress from it | §N |
| *"ERROR: permission denied for schema trades"* as `IAMR:user-project@<project id>` | the load's database user holds no role: the door, not the role's name, decides the user (`SUP-206`) | §W |
| *"Error: Iteration over null value"* in `data-governance/data/` | the share's data source read before the producer authorized it (`SUP-323`) | §W |
| *"Description and federation source cannot exist together in a database!"* | a description on the federated Glue database (`SUP-098`) | §W |
| `InvalidDataShareFault` | the datashare's association, out of order | §W |

### The policy simulator

A simulation that reads `explicitDeny`, organizations `false`, with no matched statement lacks a context key:
`aws:RequestedRegion`, the Control Tower Region ceiling, or `aws:PrincipalArn`, the organization's Redshift
statement (§V). In zsh a `:c` after a variable is a modifier: brace the name (Lesson 84).

---

## V. The instruments

Every instrument here reads. The infrastructure user runs them, permission set `InfrastructureAccess`, one
login on the `awsds` session covering `awsds-infra-sandbox-1` (`Sandbox Account 1`), `awsds-infra-prod`
(`Production`) and `awsds-infra-data` (`Data Governance`).

### `./aws/warehouse.py`

```bash
./aws/warehouse.py                        # both accounts, the checks that need no database session
./aws/warehouse.py awsds-infra-sandbox-1  # one account
./aws/warehouse.py --sql                  # adds WH-6, WH-12 and WH-14, through the Data API
```

It writes `aws/output/warehouse.txt` and exits 0 when every check passed, 1 when a call failed and 2 when a
check failed. A missing workgroup is a note, never a failure. `--sql` runs `SELECT`s on catalog views as the
admin, through the Data API with the admin secret: it needs the workgroup up, and each run is a query on the
meter (§C).

| Check | Reads | Fails when |
|---|---|---|
| `WH-8` | every namespace and workgroup of the account | one is not the authored `awsds-<env>-warehouse`: a warehouse the repository did not build has none of §C's guards, a blueprint's among them (§K). A federated catalog's managed workgroup is listed by `list-managed-workgroups` alone, and a provisioned cluster by neither |
| `WH-1` | the workgroup's shape | the base is not 4, no maximum, public, enhanced VPC routing, or fewer than two subnets |
| `WH-1b` | the namespace role `awsds-<env>-warehouse-exec` | it is missing, or holds any policy: it is what `COPY` and `UNLOAD` run as (§D) |
| `WH-2` | `require_ssl`, `enable_user_activity_logging`, `max_query_execution_time`, the price-performance target | any is off or unset, or the target is not `DISABLED` |
| `WH-3` | the usage limit | none, more than one, or a breach action other than `deactivate` |
| `WH-15` | the last 30-minute `ComputeSeconds` interval | 3.5 RPU or more sustained for the whole interval: something runs past the 120-second ceiling |
| `WH-4`, `WH-4b` | the audit groups' retention; the alarms | a group is missing or never expires; an alarm is missing |
| `WH-5` | the admin credential | it is not Secrets Manager's |
| `WH-7` | the tags on the namespace, the workgroup and the admin secret, against the map in `variables.tf` | the wide tag on one object and not the other, the project tag differing from the map, or either tag on the admin secret (`INV-20`) |
| `WH-11` | each mapped project's role: the slice's policy attached, the D13 boundary present | a role is gone (§U), the policy is detached, or the boundary is another |
| `WH-9` | each mapped project's Redshift connection | another workgroup, host or access role, a database other than `sandbox`, or `lineageSync` on (§P's step 4a). A note while `list-connections` is refused (`EXC-17`) |
| `WH-6` | the local databases (`--sql`) | the other class's container is present, the account's own is absent, or another local database exists |
| `WH-12` | the themed schemas, the role grants and the user-role grants (`--sql`) | never: it reports the counts, and the register is [`AWS_STATE.md`](../../AWS_STATE.md) |
| `WH-14` | every relation of a themed schema against the roles that read it (`--sql`) | a relation no role reads: §T's default privilege is owed for its creator |
| `WH-13` | nothing | never: a permanent note that a schema's quota cannot be read back (`SUP-131`) |
| `WH-16` | Production's governed datashare, with nothing up | the share is gone, its Data Catalog consumer is not `AUTHORIZED`, or the lake catalog's association is not `ACTIVE` (§W) |

No `WH-10` exists. What the instrument does not read:

- **Whether a project reaches the warehouse.** That is the intersection of §O's layers, and only a
  connection answers it (Lesson 28).
- **The `5439` rules**: no check reads a security group.
- **What AWS's managed policies add to a project role**: `WH-11` reads the repository's policy alone
  (Lesson 72).
- **The trial's balance**, which only the console shows (§C). Its burn line reads `ComputeSeconds` by
  30-minute interval, where the balance draws on `ChargedSeconds` by the minute (`SUP-143`).
- **The state**: `WH-7` and `WH-11` read the map from `variables.tf`, so both fail between a map change's
  merge and its apply, and whenever the map is passed by `-var-file`.

### Checks in the other instruments

| Check | Instrument | Reads |
|---|---|---|
| `US-3` | `./aws/studio.py` | a configured blueprint of the Redshift family (`RedshiftServerless`, `LakehouseCatalog`) in a member account. Its failure while §K's switch is on is read from the code; the recorded reading is the pass after the removal |
| `DT-10` | `./aws/deploytargets.py` | `DenyMintingARedshiftDatabaseSession` in the Production persona's set |
| `DT-14` | `./aws/deploytargets.py` | the project roles' boundary in a target: the fence, and the services it denies, the warehouse's doors among them (§W) |
| `CT-6`, `CT-15`, `CT-18` | `./aws/catalog.py` | a data source with its runs; a Redshift listing counted by owner, its grants judged by no check; Glue-table listings alone (§K) |
| `DL-5`, `DL-6` | `./aws/datalake.py` | an account's Lake Formation settings, after any apply or sitting that writes them: §E's federated catalog does |
| `OB-3` | `./aws/observability.py` | the alerts topic both warehouse alarms publish to |

### SQL as the admin, from a laptop

The Data API reaches the database with an IAM identity and the admin secret, from outside every VPC, with
the workgroup up:

```bash
S=awsds-infra-sandbox-1
SECRET=$(aws redshift-serverless get-namespace --namespace-name awsds-sandbox-warehouse --query namespace.adminPasswordSecretArn --output text --profile $S)
q() { aws redshift-data execute-statement --workgroup-name awsds-sandbox-warehouse --database sandbox --secret-arn "$SECRET" --sql "$1" --query Id --output text --profile $S; }
```

```bash
ID=$(q 'select current_user')
```

```bash
aws redshift-data describe-statement --id "$ID" --query '[Status,Error]' --output text --profile $S
```

```bash
aws redshift-data get-statement-result --id "$ID" --profile $S
```

- **The API has no waiter.** `describe-statement` is polled with a delay until `FINISHED`, `FAILED` or
  `ABORTED`; a poll with no delay reads an empty result from a warehouse that answers (`SUP-136`).
- **A statement outlives its client**: `cancel-statement --id` ends it (`SUP-137`).
- **One statement a call, in a transaction of its own**: `CREATE DATABASE`, which no transaction block
  takes, ran this way (§G).
- **A first statement after a raise took 12.5 s**, the session's cold start.
- **Production's** is the same with `awsds-infra-prod`, `awsds-prod-warehouse` and the database `governed`.
- **Without `--secret-arn`** the session is the caller's own IAM-derived user, a superuser for the
  infrastructure user's role: the form a read of a governed share needs (§G).

### The views that answer a question

As the admin, unless the row says otherwise.

| Question | Statement |
|---|---|
| who this session is | `select current_user` |
| which users exist, and which are superusers | `select usename, usesuper from pg_user`; `svv_user_info` adds each user's last DDL time |
| which roles a user holds, which roles a role holds | `svv_user_grants`, `svv_role_grants`, `svv_roles` |
| who reads a relation | `svv_relation_privileges`, with `svv_default_privileges` for the tables a creator has yet to make. `pg_class.relacl` and `pg_default_acl` do not see a role |
| who holds a database or a schema | `svv_database_privileges`, `svv_schema_privileges`; `svv_redshift_databases` and `svv_redshift_schemas` carry the ACL columns |
| a table's size | `svv_table_info` |
| what ran, as whom | `select q.query_id, trim(u.usename), q.status, q.elapsed_time/1000000.0, q.query_text from sys_query_history q join pg_user u on u.usesysid = q.user_id order by q.start_time desc` |
| what is running now | the same view, `where status = 'running'`; `pg_terminate_backend(<session id>)` ends one |
| who connected, through which door | `sys_connection_log`: `user_name`, `auth_method` (`IAM AssumeUser` for a minted session), `application_name`, which reads *Amazon Redshift Query Editor V2 - <access role id>:<session name>* for the editor and *Amazon Redshift Data API - <statement id>* for the Data API |
| what a datashare holds and who consumes it | `svv_datashares`, `svv_datashare_objects`, `svv_datashare_consumers`, `sys_datashare_change_log` |
| a schema's quota | not readable: `svv_schema_quota_state` and `stv_schema_quota_state` are refused to a superuser (`SUP-131`) |
| the connection log's legacy view | not readable: `stl_connection_log` is refused to a superuser |

### The trail

`cloudtrail lookup-events` by event source, one attribute a call, is
[`log-debugging.md`](log-debugging.md) §2.3; §F holds the reading rules. The sources:

| Event source | Holds |
|---|---|
| `redshift-serverless.amazonaws.com` | `GetCredentials`, with the role, the session name, the `sourceIdentity`, the `dbName` and the door (`vpcEndpointId`, the source address, the user agent); the workgroup's and the usage limit's lifecycle |
| `redshift-data.amazonaws.com` | every Data API call |
| `sqlworkbench.amazonaws.com` | the Query editor's calls |
| `sts.amazonaws.com` | the assumes of the access role, with their session tags |
| `datazone.amazonaws.com`, in Data Governance's trail | the connection's and the data source's lifecycle |

### What IAM would answer

`iam simulate-principal-policy` reads a role's verdict on a Redshift action with nothing up (measured
2026-10-18, 6h 5.3). It evaluates the identity policies, the permissions boundary and the organization's
SCPs, the last as one boolean, `AllowedByOrganizations`, that names no statement; it reads no RCP, no
session tag and no key policy.

| Context key | Why |
|---|---|
| `aws:RequestedRegion` = `us-west-2` | without it the Control Tower Region ceiling reads `explicitDeny`, organizations `false`, nothing matched |
| `aws:PrincipalArn` | the organization's `DenyRedshiftCostGuardTamperingExceptInfrastructure` is conditioned on it |
| `aws:PrincipalTag/<key>`, one per role tag | AWS's project policy compares them with the resource's |
| `aws:ResourceTag/AmazonDataZoneProject`, `aws:ResourceTag/for-use-with-all-datazone-projects` | the tags layer 1 puts on the workgroup and the namespace |

A workgroup that is down takes a made-up id in its ARN: every policy on the path wildcards the id. A
simulation over S3 also needs `aws:ResourceOrgID`, and a context past 2,000 characters is refused
(`SUP-006`).

### The JupyterLab door, from inside a space

The script separates the questions one *it worked* cannot: whether the workgroup's name resolves to private
addresses, whether `5439` opens, whether what answers speaks the protocol, and whether a session
authenticates and writes, first as the project role and then chained through the access role. It runs in
one cell, on the house image's kernel, in a project that holds the connection, with the workgroup and the
group `redshift` raised. `PROJECT` is the project's id. It leaves `lab.hello_jupyter` and
`lab.hello_jupyter_via_access`, the first owned by the caller's per-person user. Measured 2026-10-10.

```python
# The JupyterLab door to the Sandbox warehouse, step by step (Stage 6h step 3.3).
#
# Each step prints a verdict, and no step but the identity is fatal:
#   1   the workgroup's host resolves to private addresses
#   2   5439 opens: the security group rule and the route
#   2b  what answers on 5439 speaks the Redshift wire protocol
#   3   a session as the project role authenticates, and what its user holds
#   4   the same through the access role, the per-project grantee
#
# GetCredentials is an API call. On the house image, whose NO_PROXY names redshift-serverless, it needs
# the interface endpoint: make up ENV=sandbox GROUPS=redshift.

import ipaddress
import socket
import subprocess
import sys

WORKGROUP, DATABASE, SCHEMA = "awsds-sandbox-warehouse", "sandbox", "lab"
TABLE, REGION, PORT = "hello_jupyter", "us-west-2", 5439
PROJECT = "avhvbqn37ty7m8"

results = []


def say(step, verdict, detail):
    results.append(verdict)
    print(f"[{verdict:4}] {step:34} {detail}")


# ---------------------------------------------------------------- 0. who this notebook is
try:
    import boto3

    who = boto3.client("sts", region_name=REGION).get_caller_identity()
    arn = who["Arn"]
    account = who["Account"]
    say("identity", "ok", arn.split("/")[0].split(":")[-1] + " ... " + arn.split("/")[-1][:24])
    if "datazone_usr_role" not in arn:
        say("identity", "warn", "not the project role - a space normally runs as it")
except Exception as exc:
    # The one fatal step: the host below is derived from the account id.
    say("identity", "FAIL", f"{type(exc).__name__}: {exc}")
    raise SystemExit("no identity, so nothing below can be attributed")

# The host is derived, so this step makes no API call and cannot fail on a permission.
host = f"{WORKGROUP}.{account}.{REGION}.redshift-serverless.amazonaws.com"

# ------------------------------------------------- 1. does the name resolve, and to a private IP
try:
    addrs = sorted({ai[4][0] for ai in socket.getaddrinfo(host, PORT, socket.AF_INET)})
    private = [a for a in addrs if ipaddress.ip_address(a).is_private]
    if not addrs:
        say("1 dns resolves", "FAIL", "no A record")
    elif private:
        say(
            "1 dns resolves",
            "ok",
            f"{', '.join(private)} - private. These are the workgroup's "
            "own managed VPC endpoint ENIs, which carry the warehouse security group; the "
            "redshift-serverless API endpoint is a different address and is not what this name "
            "resolves to (measured 2026-10-10)",
        )
    else:
        say(
            "1 dns resolves",
            "FAIL",
            f"{', '.join(addrs)} - public. The workgroup's own managed endpoint answers "
            "private addresses in this VPC; a public answer was never observed here, so read "
            "the workgroup's endpoint.vpcEndpoints",
        )
except socket.gaierror as exc:
    say(
        "1 dns resolves",
        "FAIL",
        f"ENOTFOUND - {exc}. A name that does not resolve inside a "
        "compute VPC is the DNS Firewall or a missing endpoint, never a security group",
    )

# ------------------------------------------------------------------- 2. does the 5439 door open
try:
    with socket.create_connection((host, PORT), timeout=10) as s:
        peer = s.getpeername()[0]
        say(
            "2 port 5439 opens",
            "ok",
            f"{s.getsockname()[0]} -> {peer}:{PORT}, so the SG rule and the route both exist. The "
            "local address is the space's container NAT, not an ENI",
        )
except OSError as exc:
    say(
        "2 port 5439 opens",
        "FAIL",
        f"{type(exc).__name__}: {exc}. A timeout here is the "
        "security group (the warehouse admits only a mapped project's group on 5439); a refusal is a "
        "listener that is not there - check the workgroup is up",
    )

# ------------------------------- 2b. does what answers on 5439 speak the Redshift wire protocol
#
# Eight bytes of PostgreSQL SSLRequest - length 8, code 80877103 - and one byte back: `S` accepts
# TLS, `N` refuses it, and anything else is not this protocol. It separates a session the server
# dropped from a listener that never spoke Redshift, which a driver's BrokenPipe cannot.
try:
    import struct

    with socket.create_connection((host, PORT), timeout=10) as s:
        s.sendall(struct.pack("!ii", 8, 80877103))
        reply = s.recv(1)
    if reply == b"S":
        say(
            "2b speaks redshift",
            "ok",
            "SSLRequest accepted - TLS required, as the workgroup is set",
        )
    elif reply == b"N":
        say(
            "2b speaks redshift",
            "warn",
            "SSLRequest refused - the protocol is there and TLS is off",
        )
    else:
        say(
            "2b speaks redshift",
            "FAIL",
            f"answered {reply!r} - what listens on 5439 is not "
            "speaking the Redshift wire protocol, so a driver's BrokenPipe is this and not a session",
        )
except OSError as exc:
    say("2b speaks redshift", "FAIL", f"{type(exc).__name__}: {exc}")

# ------------------------------------------ 3. a session over that door, written and read back
#
# Each step below reports and goes on: steps 3 and 4 share nothing, and in a notebook a SystemExit
# prints a traceback notice in place of an exit.
#
# redshift_connector is declared in gitlab/awsds/dev-env/dev-env/python/pyproject.toml. The install
# below serves a kernel without it.
driver = None
try:
    import redshift_connector as driver

    say("3a driver present", "ok", "redshift_connector already importable")
except ImportError:
    proc = subprocess.run(
        ["uv", "pip", "install", "--quiet", "--python", sys.executable, "redshift_connector"],
        capture_output=True,
        text=True,
    )
    if proc.returncode:
        say(
            "3a driver present",
            "FAIL",
            f"install failed: {(proc.stderr or proc.stdout).strip()[-300:]} - PyPI is on the "
            "proxy allow-list, so a failure here is the proxy variables rather than the index",
        )
    else:
        import redshift_connector as driver

        say("3a driver present", "ok", "installed into this space's kernel, not into the image")


def open_session(creds=None):
    """A database session over 5439. `creds` chains through another role; None is this one."""
    extra = {}
    if creds:
        extra = {
            "access_key_id": creds["AccessKeyId"],
            "secret_access_key": creds["SecretAccessKey"],
            "session_token": creds["SessionToken"],
        }
    return driver.connect(
        iam=True,
        is_serverless=True,
        serverless_work_group=WORKGROUP,
        database=DATABASE,
        region=REGION,
        **extra,
    )


def measure(label, conn, table):
    """Read who this session is, what it holds, then write and read the table back."""
    with conn.cursor() as cur:
        cur.execute("select current_user")
        user = cur.fetchone()[0].strip()
        per_person = user.startswith("IAMR:user-")
        say(f"{label}c the grantee", "ok", f"{user} - per {'PERSON' if per_person else 'PROJECT'}")

        # The roles are read before the write, so a permission error names the layer.
        cur.execute("select role_name from svv_user_grants where user_name = current_user")
        roles = [r[0] for r in cur.fetchall()]
        say(
            f"{label}d the roles it holds",
            "ok" if roles else "FAIL",
            str(roles)
            if roles
            else "none, so the write below fails as `permission denied for schema`. A per-person user "
            "is granted nothing by anything: SMUS passes `RedshiftDbRoles` on the portal's "
            "session alone, not on the space's (runbook section I)",
        )

        try:
            cur.execute(f"drop table if exists {SCHEMA}.{table}")
            cur.execute(
                f"create table {SCHEMA}.{table} as "
                f"select 1 as n, current_user as by_whom, '{label}' as door"
            )
            conn.commit()
            cur.execute(f"select n, by_whom, door from {SCHEMA}.{table}")
            say(f"{label}e write and read", "ok", str(cur.fetchone()))
        except Exception as exc:
            conn.rollback()
            say(
                f"{label}e write and read",
                "FAIL",
                f"{str(getattr(exc, 'args', [exc])[0])[:180]} - with the roles empty this is "
                "layer 3, not the network",
            )
            return

        # WH-14's question, from inside: is what this session wrote readable by a role?
        cur.execute(
            "select identity_name, privilege_type from svv_relation_privileges "
            f"where namespace_name = '{SCHEMA}' and relation_name = '{table}'"
        )
        rows = cur.fetchall()
        say(
            f"{label}f readable by a role",
            "ok" if rows else "FAIL",
            f"{rows}"
            + (
                " - a role reaches it, so a second project holding the theme role reads "
                "this table: the schema's default privilege named this owner"
                if rows
                else " - empty. No default privilege names this owner, so a second project "
                "holding the theme role would see none of this table (runbook section T)"
            ),
        )


# ---------------------------------------- 3b-3f. as the project role itself: the per-person user
if driver is None:
    say("3b direct session", "FAIL", "no driver, so the 5439 SQL path cannot be measured")
else:
    try:
        conn = open_session()
    except Exception as exc:
        conn = None
        say(
            "3b direct session",
            "FAIL",
            f"{type(exc).__name__}: {str(exc)[:300]} - an "
            "AccessDenied naming redshift-serverless:GetCredentials is layer 2 on the project "
            "role; a timeout with steps 1 and 2 green is GetCredentials finding no interface "
            "endpoint (GROUPS=redshift), not the database",
        )
    if conn:
        say("3b direct session", "ok", f"peer {peer} - the VPC door, not the Data page's")
        measure("3", conn, TABLE)
        conn.close()

# ------------------- 4. the same door through the access role, which is the per-project grantee
#
# Redshift grants to database users, and the caller's `RedshiftDbUser` tag decides which user a
# session becomes. The space's session carries a per-person one, set by SMUS. The access role
# carries the per-project one, and the project role may assume it: its trust policy names the
# project role with the project id as the external id. No tag of the space's session is
# transitive (`transitiveTagKeys` is None, measured 2026-10-10), so the access role's own tag
# governs the chained session.
if driver is None:
    say("4a the chain", "FAIL", "no driver")
else:
    chained = None
    try:
        chained = boto3.client("sts", region_name=REGION).assume_role(
            RoleArn=f"arn:aws:iam::{account}:role/{WORKGROUP}-access-{PROJECT}",
            RoleSessionName="redshift-per-project",
            ExternalId=PROJECT,
        )["Credentials"]
        say("4a assumed the access role", "ok", "the per-project grantee's credentials")
    except Exception as exc:
        say(
            "4a assumed the access role",
            "FAIL",
            f"{type(exc).__name__}: {str(exc)[:220]} - an "
            "AccessDenied naming sts:AssumeRole is layer 2 on the project role; one naming the "
            "trust policy is the external id, which must equal the project id",
        )
    if chained:
        try:
            conn2 = open_session(chained)
        except Exception as exc:
            conn2 = None
            say("4b chained session", "FAIL", f"{type(exc).__name__}: {str(exc)[:300]}")
        if conn2:
            measure("4", conn2, f"{TABLE}_via_access")
            conn2.close()

print()
```

What a red step means:

| Step | Reading |
|---|---|
| 1 | DNS: the DNS Firewall or a workgroup that is not there, never a security group |
| 2, a timeout | the security group: the project has no `5439` rule (§P) |
| 2, a refusal | no listener: the workgroup is down |
| 2b, neither `S` nor `N` | what accepted the connection is not Redshift |
| 3b, an `AccessDenied` | IAM on the project role: `GetCredentials` |
| 3b, a timeout with 1 and 2 green | `GetCredentials` found no door (§N) |
| 3d empty, 3e refused | the per-person user holds nothing: expected, and why a notebook chains (§J) |
| 4a | the project is not in the map, or `PROJECT` is not its id |
| 4d empty | the per-project user holds no role: §P's SQL has not run for this project |
| 3f or 4f empty | no default privilege names the table's creator (§T) |

---

## Z. What is unmeasured

Each row is a claim this file does not make. A procedure that depends on one measures it first and writes
the reading where the row points.

### Owed, with a date or an owner

| Reading | Where it is owed | When |
|---|---|---|
| the bill of a sitting outside the free trial: `ChargedSeconds` against the invoice's line, and the 60-second minimum as billed | 5b verification x, 6h verification xii | Sandbox's trial ends 2026-12-19; a raise on 2026-12-25, read on 2026-12-26 ([`promotion.md`](promotion.md) §N.12.1) |
| a project's unwiring, end to end (§U) | 6h verification x | the map half read 2026-12-04 at `test-experimentation`'s removal; its steps 1 and 5 in SB2's warehouse block; the `GRANT` half the user's call, another project's removal or the half moot |
| a materialized view written as an Iceberg table over a lake table (§D) | Stage 19 verification xiv | the sitting SB2; the access role's statements applied 2026-12-04, Lake Formation's grants made in the sitting |
| a subscription to the Glue table asset a federated catalog gives a warehouse table, and the consumer's read through Athena (§K, §E) | Stage 21 pass 9, verification xi's second half | the sitting SB2, before 2026-12-19 |
| a plain cell's Spark session from a blueprint domain's space, a `SELECT 1` (§E); a lake table's read from one is owed by no step | Stage 6d step 2.8, decision 18 | 2.8's steps 2 and 3 in the sitting SB1 ([`promotion.md`](promotion.md) §N.12.1); decision 18 the user's after them |

### Cost and its guards

| Unmeasured | Section |
|---|---|
| the usage limit at a month's turn: whether a breached limit releases at the period's first second | §C |
| a breached limit in Production | §C |
| how long an open transaction bills past the hour read on 2026-10-10, against the idle-session timeout | §C |
| `sys_serverless_usage` against `ChargedSeconds` | §C |

### Identities, the connection and the portal

| Unmeasured | Section |
|---|---|
| `create-connection` by the infrastructure identity, in place of the portal's form | §P |
| `update-connection` as a partial update: the call of 2026-11-19 sent the whole object | §P |
| a second workgroup on the namespace for a second project | §O |
| how a form-made connection came to name `sandbox` on 2026-11-22, the form's default URL ending in `dev` | §P |
| the Data Explorer's identity toward the warehouse | §Q |
| a querybook, or a notebook of the `DATA` kind, on the warehouse | §Q |
| a portal session on a blueprint's workgroup, whose role holds `sys:superuser` | §K |
| `US-3` reading red while the blueprint's switch is on: the plan's expectation and the code's, never recorded | §K |
| the `PUBLIC` grant on Sandbox's `warehouse` and `dev`: read `=U` on 2026-09-21 with no revoke on record | §B |

### A notebook

| Unmeasured | Section |
|---|---|
| `GetCredentials` from the house image with the group `redshift` down, and the door the call takes with it up | §N, §J |
| the `%%sql` magic and the connection magics against the warehouse | §J |
| the `BrokenPipe` of 2026-10-10 and the one-minute silence of 2026-11-22: neither reproduced, neither explained | §F |
| a bulk load from a DataFrame | §D |
| the chain for a project with no per-project database user | §J, §T |

### Loading, unloading and the lake

| Unmeasured | Section |
|---|---|
| `COPY` and `UNLOAD`, by any role | §D |
| the portal's file upload past its KMS refusal: the bucket, the prefix and the `COPY` it would run | §D |
| a view over an external schema; no external schema exists | §D |
| a themed schema's removal | §S |
| a restore from a recovery point or a snapshot | §M |

### The governed warehouse

| Unmeasured | Section |
|---|---|
| a load past 30 rows, and a scheduled load: the chain's schedule stays `DISABLED` | §W |
| the DDL job's cancel on a timeout | §W |
| a second table, a second theme or a second datashare in `governed`, and whether a new table takes its `classification` tag by hand | §W |
| a task inside `VPC-Workloads` using the Data API, which needs a `redshift-data` endpoint | §N, §W |
| the removal of a namespace, and the replacement of a namespace's key | §M |

### The catalog

| Unmeasured | Section |
|---|---|
| a subscription to a Redshift asset whose producer connection authenticates by a secret, the privileges that secret's user needs, and the revocation of a grant that wrote a datashare | §K |
| why the audit export carries nothing while a workgroup exists (`EXC-16`) | §M |

### Other engines

| Unmeasured | Section |
|---|---|
| a Spark read of the warehouse with a `redshift-data` endpoint in the spoke: nothing after `ExecuteStatement` has been observed | §E |
| an Athena or a Spark `INSERT` that lands, and Lake Formation's refusal of one under `SELECT` alone | §E |
| a `rest` catalog on Glue's extension endpoint | §E |
| the federated catalog from `project.spark.compatibility`, a Glue job, EMR Serverless and `pyiceberg` | §E |
| which of the seat, the access role's grants and its Glue reads the first reads of 2026-11-23 lacked | §E |
| a federated catalog read from another warehouse or another account | §E |
| the Spark-Redshift connector and a Glue Redshift connection, with the connection's `redshiftTempDir` | §E |
| `redshift_connector`, or boto3's Data API, from a Glue driver | §E |
| the JDBC load from a Glue job or session in Sandbox, and the database user it lands on | §E |
| `dbt-redshift`, an EMR Serverless application, a Visual ETL flow and a Redshift operator in a workflow | §E |
| a catalog on Redshift managed storage with no warehouse behind it: Stage 21's decision 3 took the federated form | §E |
