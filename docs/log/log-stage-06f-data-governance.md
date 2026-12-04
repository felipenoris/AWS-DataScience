# Log — Stage 6f: data governance on the SageMaker Catalog

*The stage file is [`docs/plan/stages/stage-06f-data-governance.md`](../plan/stages/stage-06f-data-governance.md).
Every entry names whose hand wrote it. `[Claude]` is a reading or an authored change; `[Claude⚡]` is
an apply; `[user]` is something done by hand, with any measurement pasted verbatim.*

## 2026-09-12/13 — a database and a table from the portal, before the stage existed

*Taken in 6d's thirteenth sitting and moved here when this stage was written; the query and quota half of
that sitting stays in [`log-stage-06d-unified-studio-remainder.md`](log-stage-06d-unified-studio-remainder.md).
Times are UTC; the sitting ran from 2026-09-13 01:45Z.*

### A database from the catalog

- **[user] Create database.** *Data → Catalogs → AwsDataCatalog* showed the Athena workgroup
  `workgroup-avhvbqn37ty7m8-5hkjdsy3umpi1c`. *Create database* made `mydatabase`, location
  `s3://awsds-sandbox-smus-projects/dzd-d8yrvx1ko7im6o/avhvbqn37ty7m8/dev/data/catalogs/`. The
  questions: *"Entendi que isso se trata de uma base de dados no formato "Athena" que fica persistida no
  bucket S3 do projeto, correto?"* and *"O `mydatabase` aparece na interface como "Created by DataZone".
  Isso é Athena ou AWS Glue?"*

- **[Claude] A Glue database, written by the provisioning role.** `glue:CreateDatabase` at 01:45:38Z by
  `awsds-sandbox-smus-provisioning` through `datazone.amazonaws.com`: description *"Created by DataZone
  for project eighth-experimentation"*, `CreateTableDefaultPermissions: []`, no tables, and no object
  under `dev/data/`. The workgroup is the project's enforced one, with results in `dev/sys/athena/` under
  `alias/awsds-sandbox-project`.

- **[Claude] The project's `dev/` scope is LF-registered, and `GOVERNANCE.md` said it was not.**
  `lakeformation list-resources` in Sandbox returns one location, `…/avhvbqn37ty7m8/dev`, registered
  under `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` with hybrid access off. CloudTrail since
  2026-08-20 holds five `RegisterResource` calls by the provisioning role, this project's at its creation
  (2026-08-23 17:31:47Z), and four `DeregisterResource` calls for the deleted projects. Every grant in
  that window came from the provisioning role. The grants to `<account-id>:IAMPrincipals` and
  `arn:aws:identitystore:::user/*` all carry `context has datazone && context.datazone has projectId &&
  context.datazone.projectId=="<project-id>"`; the grants to `awsds-sandbox-smus-manage-access` carry no
  condition. For `mydatabase` the conditioned principals received `CREATE_TABLE`, `DESCRIBE` and `DROP`
  on the database, and `SELECT`, `INSERT`, `DELETE`, `ALTER`, `DROP` and `DESCRIBE` on its tables. The
  manage-access role's only Lake Formation call, `CreateLakeFormationOptIn` on `mydatabase` at 01:45:46Z,
  was refused *"because no identity-based policy allows the lakeformation:CreateLakeFormationOptIn
  action"*. Neither SMUS role granted, revoked or registered anything on `raw` or `curated`.

### A table from an upload

- **[user] A table by upload.** Uploading a Parquet file created `house-price`, and the file stayed at
  `dev/local-uploads/1789265679189/house-price.parquet`. The questions: *"Esse arquivo parquet é o local
  para onde o AWS Glue referencia, de forma que o Athena ao executar consultas lê diretamente deste
  arquivo? Se eu apagar este arquivo do bucket, a tabela "quebra"?"*

- **[Claude] The table points at the folder.** `glue:CreateTable` at 02:14:48Z, by the project role from
  the browser: `EXTERNAL_TABLE`, `ParquetHiveSerDe`, location `…/dev/local-uploads/1789265679189/`,
  `IsRegisteredWithLakeFormation: true`. The folder name is the upload's time in milliseconds
  (02:14:39Z), and the database's `LocationUri` was not used. The 9,249-byte file is the only copy of the
  data.

- **[Claude] Recorded the same sitting.** `GOVERNANCE.md` (the `dev/` row and the corrected registration
  sentence), `SMUS.md` §S3 item 1b, open question 24 (the trail reading), `AWS_STATE.md` and
  `REFERENCES.md`. `./aws/datalake.py` gained `DL-14` and was run: a `note` for the project's `dev/`
  scope, all checks passed.

## 2026-09-13 — the first sitting: publish to catalog, a data product, and what neither changed

*The user published the table and built a data product on it by hand, then asked what the features are.
Claude answered from the vendor documentation, read the trail once the user signed in again, and wrote
this entry at the user's request. Times are UTC.*

- **[user] Publish and a data product, by hand.** *"No menu Data -> Catalogs -> AwsDataCatalog ->
  mydatabase -> tables -> house-price. Acionei a opção `Publish to Catalog`. Notei que isso fez a tabela
  aparecer na lista de `assets`acessível pelo menu Manage -> Catalog Management -> Assets."* Then *create a
  new data product with this asset*, published. The questions: whether *Share* works only inside one
  SageMaker domain; whether a data product is a set of assets; *"é algo específico do SageMaker, ou é a
  feature do Glue Catalog?"*; its reach and its use cases; whether data products are only Parquet files in
  project S3; and how it fits an institution whose lake is in Redshift, and whether a data scientist
  should create databases there.

- **[Claude] Answered from the documentation** (the 2026-09-13 rows in `REFERENCES.md`). The SageMaker
  Catalog's scope is the domain, with discovery crossing the account and Region boundary; a Share makes S3
  data available to chosen projects *"right away, without needing a subscription process"*; a data
  product groups assets into *"well-defined, self-contained packages"*; no mechanism between domains is
  named.

- **[Claude] The session expired mid-reading.** `lookup-events` in `Data Governance` returned *"The SSO
  session associated with this profile has expired or is otherwise invalid."* Sandbox's trail, read up to
  04:25Z, held no catalog write, because the catalog's writes are logged in `Data Governance`.

- **[user]** *"sso infrastructure logado. pode realizar as leituras."*

- **[Claude] What the clicks created, from `Data Governance`'s trail**, every call as
  `awsds-data-studio-domain-execution` with the user's Identity Center id in the session name:
  - 04:06:38Z `CreateDataSource`: type `GLUE` over `mydatabase` with `INCLUDE *`, `dataAccessRole` the
    project role, `publishOnImport: false`, no schedule, `enableBusinessNameGeneration: true`, connection
    `5pf7uc0ugllsb4`. `list-data-source-runs` returns none.
  - 04:06:41Z `CreateAsset`, `amazon.datazone.GlueTableAssetType`, external identifier the table's ARN;
    04:06:42Z `CreateListingChangeSet` `PUBLISH`, listing `house-price`.
  - 04:06:44Z to 04:06:54Z, by `datazone.amazonaws.com`: two `CreateLineageNode`, three
    `CreateLineageNodeVersion` and three `UpdateLineageNode` calls.
  - 04:08:18Z `CreateDataProduct` `my-data-product`, one item, the asset; 04:17:06Z its
    `CreateListingChangeSet` `PUBLISH`.

- **[Claude] What they did not change.** Sandbox's trail for the same window holds reads only, as the
  project role: `GetTable` from the browser, `GetTables` from a `SYSTEM` session, and
  `lakeformation:ListPermissions` from an `AWSDataZone-Subscriptions` session. No Glue or Lake Formation
  write, and no call by either SMUS role. The table's grants are its creator's (the project role, `ALL`
  with the grant option), and `list-lake-formation-opt-ins` is empty. `search-listings` returns the two
  listings, both `ACTIVE`; `list-subscriptions`, `list-subscription-requests` and
  `list-subscription-grants` return 0 for each.

- **[Claude] The domain's IAM administrator cannot read a project's inventory.** From
  `InfrastructureAccess` in `Data Governance`, `get-asset` and `get-data-product` were refused by
  DataZone, *"User is not permitted to perform operation: GetAsset"*, while `search-listings` and
  `get-data-source` answered.

## 2026-09-13 — the second sitting: the stage written

- **[user] The instruction.** *"Crie um plano stage 6f para governança de dados, explorando as features
  DataZone V2, Glue Catalog, oferecidas pelo SageMaker. Crie um log para este estágio associado a estes
  passos que eu já executei."* With four concerns: *"(1) teoricamente o ambiente interativo sagemaker é
  apenas para maturação de projetos. Um produto de dados produzido deveria ser publicado pelo pipeline
  executado no runtime sagemaker de produção. Isso seria implementado através de associação de contas?
  (2) ainterqção com redshift: estes produtos de dados podem ficar visíveis no Redshift? Ou é o inverso:
  as bases redshift deveriam constar no glue catalog? Quais produtos de bases de dados aws são compatíveis
  com o catálogo glue? (3) no runtime produção sagemaker, ele terá um outro catálogo glue associado? (4)
  estas associações são permitidas apenas dentro de um mesmo domínio sagemaker?"*

- **[Claude] Read for the answers.** The DataZone user guide: an account *"can be associated with one or
  more"* domains, and *"Access management for the AWS Glue Data Catalog assets using the AWS Lake
  Formation LF-TBAC method is not supported"*. Redshift: the auto-mounted `awsdatacatalog` database is
  read-only, and a namespace registered to the Glue Data Catalog becomes a federated catalog. The Glue
  crawler's supported data stores. In this repository: `studio.py` `US-3` fails on any blueprint
  configuration in `Data Governance`, and `GovernanceManagerAccess` carries the subscription approval
  verbs.

- **[Claude] Written.** The stage file with its steps, verifications and decisions due; `INT-23` in
  `integrations.md`; the stage's rows in `GENERAL_PLAN.md` and `stages/INDEX.md`; this log and its row in
  `docs/log/INDEX.md`; the catalog half of 6d's thirteenth sitting moved here; the sources in
  `REFERENCES.md`.

- **[user] The catalog's scope and the domain's place.** *"SageMaker Catalog e Glue Catalog são coisas
  diferentes?"*; *"Se a publicação/assinatura/share ocorre apenas dentro do domínio sagemaker, então a
  instituição inteira teria que usar um único domínio sagemaker para utilizar esta feature de forma
  institucional?"*; *"Pode aplicar as alterações necessárias e subir no PR. O runtime de produção vai ser
  associado ao mesmo domínio sagemaker? Esse domínio mora em qual conta? Os dados dos lakes de produção
  estão desenhados para morar na conta data governance ou produção?"*

- **[Claude] Answered, and a row corrected.** The Glue Data Catalog is per account and Region, the
  SageMaker Catalog per domain. The domain lives in `Data Governance`, Production is never associated
  (D26, `DenyDataZoneEntirely`), and the lake's data live in `Data Governance` (D22). The domain-topology
  row of `institutional-delta.md` named a domain per business data domain; it now reads one DataZone
  domain for the institution with a domain unit per business data domain, and the lake-placement and
  approval rows say "business data domain" too. The stage's boundary item 4 gained the domain units.
  Committed to the PR with the stage.

- **[user]** *"Então os catálogos (glue e sagemaker) moram na conta data governance. O domínio SageMaker
  também. E as outras contas todas se associam a este domínio. A conta Data Governance deveria ter camada
  interativa para permitir configuração do catálogo do sagemaker?"*

- **[Claude] Answered: no.** Two premises corrected: each account holds its own Glue Data Catalog
  (`mydatabase` and `house-price` are in Sandbox's), and only the interactive accounts are associated.
  Configuring the catalog is DataZone control-plane work from the portal or the API, whose catalog calls
  already run in `Data Governance` as the domain execution role; D22 and D26 keep compute out of the
  account, and `US-3` fails on any blueprint configuration there. Nothing was written.

## 2026-09-15 — the third sitting: LF-Tags beside the catalog, and the data-product cycle in `GOVERNANCE.md`

*No AWS call was made. Claude answered from the repository and the vendor documentation and wrote the
files at the user's requests; this entry was written at the user's request. Times are UTC.*

- **[user] 02:06Z.** *"No quadro comparando Glue Data Catalog e SageMaker Catalog, onde se encaixa nesse
  processo o controle de acesso por LF Tags?"*

- **[Claude] Answered.** An LF-Tag is Lake Formation's: it is assigned to a Glue object, and Lake
  Formation holds it, its inheritance and the evaluation. Two grant forms reach the same Lake Formation:
  the register's TBAC, with the attribute on the data, and the named-resource grants SMUS writes under
  `context.datazone.projectId`, with the attribute on the session.

- **[user] 02:15Z.** *"Registre essa distinção (TBAC vs ABAC) no stage 6f e no SMUS.md. Considerando que
  o SMUS é utilizado como ferramenta de desenvolvimento de produtos de dados, fornecendo as features de
  governança, em qual momento no fluxo de desenvolvimento de um produto de dados pelo SageMaker seriam
  atribuídas as LF Tags? O SageMaker não é autosuficiente ?"*

- **[Claude] Written, and answered.** The distinction went into the stage's catalog section and
  `SMUS.md` §S3 1b. No act read on 2026-09-12/13 assigned an LF-Tag; the tag belongs to the table's
  declaration in `Data Governance`, before the promotion that writes it. SageMaker covers development
  and the catalog, and the lake's entitlement is policy in the register.

- **[user] 02:34Z.** *"Pode ajustar tb GOVERNANCE.md. Considerando estas limitações do SageMaker, isso
  inutiliza as features de governança de dados disponibilizadas pela interface do SageMaker?"*

- **[Claude] Written, and answered: no.** `GOVERNANCE.md` §Access control gained the second form. The
  catalog keeps discovery, business metadata, ownership and the request record, data products, lineage,
  domain units and access between projects' own tables; a subscription as the entitlement to a lake
  table is what stays out. A shape (d) was proposed: the lake published as unmanaged assets, with the
  grant made in the register.

- **[user] 03:19Z.** *"Sim, inclua a forma (d) na 6f. Revise `GOVERNANCE.md` considerando as discussões
  desta sessão."* The instruction asked for the development cycle, publishing and sharing, business
  metadata, promotion between environments, the rite for assigning LF-Tags and the infrastructure it
  changes, in a text that *"vai apoiar a criação de uma apresentação sobre o tema"*, with an outline:
  accounts, catalogs and Lake Formation, access controls and LF-Tags, the development cycle.

- **[Claude] Written.**
  - The stage: shape (d) in 3.1, with 3.2, 3.3, verification v and decision due 1, which now recommends
    (d) if 3.1 finds it possible and (c) otherwise; 7.1 points at the new cycle section; the three-system
    table moved to `GOVERNANCE.md`.
  - `GOVERNANCE.md`: §Accounts, a diagram and a table of what each account holds; §Catalogs, the three
    systems side by side, a data product beside the lake and a warehouse, and a subsection each, the
    SageMaker Catalog's with its features; §Access control, the two forms side by side; §"The
    development cycle of a data product", a diagram and four subsections, the last the rite for a
    curated table's tags. Both diagrams rendered in a local browser without a syntax error.
  - `CLAUDE.md`'s routing row for `GOVERNANCE.md`.
  - One premise of the outline was not carried: Staging writes nothing into `Data Governance` (D20).

- **[user] 11:58Z.** *"Sim, escreva o log e suba no PR."*

- **[Claude] Corrected before the commit, reading the new text against its sources.**
  - "Lake Formation has no deny" had no source. Lake Formation's metadata-permissions page states the
    rule the argument needs, that a principal's permissions are the union of its grants, named-resource
    and LF-Tag alike (`REFERENCES.md`); the stage, `SMUS.md` and `GOVERNANCE.md` carry that rule instead.
  - A fulfilment grant had been written as the conditioned form. DataZone documents it as a
    named-resource grant, and its condition is verification i.
  - The chat had said the catalog does not read LF-Tags; whether a published asset shows them is 4.1.
  - Sentences about Stages 7-10 were narrowed to what those stages say, and the rite is marked designed
    and not exercised.

## 2026-09-18 — `catalog.py`, the domain's authorization, and what a publish did not do

*Claude's sitting, read-only throughout, as `awsds-infra-data` and `awsds-infra-sandbox-1`. It closes
steps 1.1, 1.2 and 1.3 and answers verification vi ahead of step 4.1. Times are UTC.*

### The instrument

- **[Claude] `./aws/catalog.py` written and run.** Two fixed profiles, nine checks `CT-1`..`CT-9`,
  `aws/output/catalog.txt`. First run: `CT-1`, `CT-2`, `CT-4`, `CT-7`, `CT-8`, `CT-9` pass; `CT-3`,
  `CT-5`, `CT-6` are notes. Its row is in [`aws/INDEX.md`](../../aws/INDEX.md).

- **[Claude] `CT-1`'s first draft was wrong, and the way it was wrong is the finding.**
  `datazone list-domains` **in an associated member account returns the shared domain**, so the draft
  read the association as a second domain and failed `CT-1` against `D26`. The discriminator is
  `managedAccountId`, which names the owning account and reads the same on both sides of an
  association. Rewritten against that field: the consumer account **sees** the domain and **owns**
  none.

- **[Claude] The three classifiers were exercised against fabricated grants** (Lesson 13's discipline):
  `touches_lake` on seven cases — the lake's three databases, a tag expression and the registered raw
  prefix caught, the project's own database, table and `dev/` scope not — and `is_smus_principal` on
  six, with `DataScientistAccess` and `awsds-data-catalog-maintenance` as the negative controls. No
  account id reaches the report.

### 1.1 — the domain's authorization, read on the root domain unit

- **[Claude] Of the policy types that apply to a domain unit, one carries a grant and one carries the
  default.** `CREATE_PROJECT`, `CREATE_DOMAIN_UNIT`, `CREATE_GLOSSARY`, `CREATE_FORM_TYPE` and
  `CREATE_ASSET_TYPE` are **empty**; `CREATE_PROJECT_FROM_PROJECT_PROFILE` names **one Identity Center
  group**; and **`ADD_TO_PROJECT_MEMBER_POOL` reads `{"user":{"allUsersGrantFilter":{}}}`** — every user
  of the domain may be added to any project's member pool, which is DataZone's default and the axis
  open question 20 is written on.

- **[Claude] Both override types are empty**, so the owner project's approval is the control on the
  catalog road: `OVERRIDE_DOMAIN_UNIT_OWNERS` and `OVERRIDE_PROJECT_OWNERS` name nobody. `CT-9` is that
  reading.

- **[Claude] Two policy types are refused to `InfrastructureAccess`** — `CREATE_ENVIRONMENT` and
  `USE_ASSET_TYPE`, `AccessDeniedException` on `ListPolicyGrants` — and four are rejected as not
  applicable to a domain unit. The report prints `DENIED` for the first pair and does not ask for the
  second: a refused read and an empty policy are different facts (0.6's ceiling, measured again).

### 1.2 — the domain execution role, and what its managed policy carries

- **[Claude] `awsds-data-studio-domain-execution` holds one AWS-managed policy and no inline policy**:
  `SageMakerStudioDomainExecutionRolePolicy`, **at version 23**, trusted by `datazone.amazonaws.com`,
  with **no permissions boundary**. Three of its statements decide where decision due 5 can live:
  - `DataZonePermissions` grants the **whole approval cycle** — `AcceptSubscriptionRequest`,
    `RejectSubscriptionRequest`, `CreateSubscriptionGrant`, `DeleteSubscriptionGrant`,
    `RevokeSubscription` — **and `AddPolicyGrant` / `RemovePolicyGrant`**, so the role can change the
    domain's own authorization policies, the ones 1.1 just read.
  - It also grants `datazone:GetEnvironmentCredentials`, the API open question 20 is about, on the
    service's own role rather than on a persona.
  - `AmazonQPermissionsStatement` grants **`q:PassRequest`**, which lets Amazon Q act with the caller's
    credentials. [Stage 6d](../plan/stages/stage-06d-unified-studio-remainder.md) step 10.5 proposes
    denying that action on the argument that *"the managed policy does not grant it today"* — true of the
    **project** role's policy, and **false of this one**. The deny that step writes is therefore not
    redundant, and its target list is what the reading changes.
  - `AllowSetTrustedIdentity` grants `sts:SetContext`, trusted identity propagation's own action, on a
    role in a domain where the Tooling parameter is locked `"false"` (open question 13).

  The policy is AWS's and versioned, so every sentence above is dated to v23 (Lesson 11).

### The catalog as it stands, and what publishing did not change

- **[Claude] Two listings, no access act.** `house-price` (a `GlueTableAssetType`, revision 2) and
  `my-data-product`, both owned by `eighth-experimentation`. Subscriptions, subscription requests and
  subscription grants are **zero on both**, which confirms 0.4 from the other side: a publish is
  metadata, and nothing on the catalog road has granted anything.

- **[Claude] A second data source exists, and the blueprint wrote it.** Beside the Glue source 0.4
  recorded, `Tooling-default-sagemaker-modelpackagegroup-datasource` tracks
  `SageMakerModelPackageGroupAssetType` and **runs on `cron(32 17 * * ? *)`** — a daily schedule nobody
  in this repository chose, created with the project's Tooling environment (Lesson 17). It was `RUNNING`
  when read, at 17:38Z, with `lastRunAssetCount` 0. `CT-6` names it rather than leaving it to be
  discovered.

- **[Claude] The AI half of decision due 3 has a reading now**: the Glue source carries
  `enableBusinessNameGeneration: true` and the SageMaker source `false`. Neither publishes on import
  (`CT-4`), so no listing has ever been created without a person asking for it.

- **[Claude] `CT-7` passes, and it is the check the stage exists for.** Twelve grants are held by
  SMUS-managed principals — the conditioned `IAMPrincipals` entries, the project role, the provisioning
  role and the manage-access role — and **every one is on a project-owned object**: `mydatabase`,
  `default`, `mydatabase.house-price` and the project's `dev/` data location. None reaches `raw`,
  `curated`, `dropbox` or an LF-Tag. The lake and the catalog do not touch yet, measured rather than
  assumed.

- **[Claude] Every `IAMPrincipals` grant carries the project condition** (`CT-8`): all five read
  `context has datazone && context.datazone has projectId && context.datazone.projectId=="<project>"`,
  written by `awsds-sandbox-smus-provisioning`. Without that condition the principal is the whole
  account.

### Verification vi, answered before its step: a published asset shows no LF-Tag

- **[Claude] `get-listing` on `house-price` carries `lakeFormationDetails: {}`** — the field exists and
  is empty. The listing's forms are `AwsConfigurationForm`, `CommonDetails`, `DataSourceReferenceForm`,
  `GlueTableForm` and `SubscriptionTermsForm`; `GlueTableForm` carries the column names and types and
  no tag.

- **[Claude] There was nothing for it to show.** `list-lf-tags` in **Sandbox returns none** — the
  ontology (`layer`, `businessunit`, `classification`) is defined in `Data Governance` alone — and
  `get-resource-lf-tags` on `mydatabase.house-price` returns no assigned tag. So the answer to
  verification vi is **no**, and this reading cannot yet separate *the catalog does not display
  LF-Tags* from *this asset has none*: the separating case is a lake table published under decision 1,
  and 4.1 stays open for it. What follows today is 4.1's own alternative — `classification` and `layer`
  reach the catalog through a glossary or a required metadata form, not for free.

- **[Claude] `list-lineage-events` returns empty.** The two lineage nodes 0.4 recorded were written by
  the publish itself; no OpenLineage event was ever posted, which is 6.2's starting point.

### 3.1's API half, and what it leaves to the vendor pages

- **[Claude] Shape (a) has its targets.** Sandbox's Glue catalog carries the resource links `raw` and
  `curated`, both with `TargetDatabase` in the registry account's catalog — Stage 5 pass 4's objects,
  still there. Whether a DataZone Glue data source accepts a resource link as its `databaseName` is
  not answerable by reading and stays this step's first vendor question.

- **[Claude] Shape (b) starts from nothing.** `list-environment-blueprint-configurations` in
  `Data Governance` returns **zero**. That is `US-3` passing, and it is also (b)'s whole cost: the
  configuration would be the first object ever configured in that account, against D22.

- **[Claude] Shape (d) needs no custom asset type.** `search-types --managed --search-scope
  ASSET_TYPE` returns **23**, including `GlueTableAssetType` — the type `house-price` already carries
  — all owned by `dzd_amazon_datazone_domain_project`. What this does not settle is whether a Glue
  table can be published **unmanaged**, which is a property of the fulfilment and not of the type, and
  is the second vendor question.

- **[Claude] The manage-access role already writes the grant form 3.2 describes, on a project
  object.** `awsds-sandbox-smus-manage-access` holds `DESCRIBE` on `mydatabase.house-price` and
  `SELECT` on its columns, **both with the grant option**. So the shape (a) and (b) would need is one
  the service already produces for project-owned tables; the untested case is the same grant on a lake
  table across the account boundary, where every cross-account grant must carry the option anyway
  (Stage 5 pass 3's finding).

## 2026-09-18 — step 3.1's documentation half, and what it costs decision due 1

*Claude's sitting, no AWS call: four vendor pages read in the browser, recorded in
[`REFERENCES.md`](../REFERENCES.md) the same sitting.*

- **[Claude] A Glue data source takes any database by name, and the dropdown is the tell.** *"You can
  either choose an AWS Glue database from the dropdown or type a database name… If you want to bring
  assets from a database that is not created by the environment, then you must type the name of the
  database instead of selecting it from the dropdown."* The dropdown offers the environment's
  publishing and subscription databases and nothing else. So shape (a) is mechanically possible: the
  resource links `raw` and `curated` are local databases and can be typed.

- **[Claude] Creating the data source is an access act, and this is what the step did not know.**
  *"When an AWS Glue data source is created, Amazon DataZone creates the Lake Formation 'read only'
  permissions for the IAM role of the environment that is used to create the data source to access
  **all the tables** in the AWS Glue databases used in the data source."* That grant is written at
  **creation**, over the **whole database**, before any subscription exists and before anyone
  approves anything. Under shape (a) pointing a data source at the lake's resource links would grant
  a Sandbox environment role read over every table in `raw` or `curated` — wider than the TBAC share
  it sits beside, and invisible to the register unless somebody reads for it. `catalog.py`'s `CT-7`
  is what would report it.

- **[Claude] It also tags the database.** `DataZoneDiscoverable_${domainId}: true` on the Glue
  database, written when the grant is made. An attribute assigned to describe becomes a selector the
  moment a rule is written over it (Lesson 29), and this one is AWS's, on a database this repository
  owns.

- **[Claude] Shape (d) does not exist for a Glue table as this stage wrote it.** *Managed* is a
  property of the **asset type**, not a publisher's choice: the concepts page names Glue tables and
  Redshift tables and views as managed, and says that *"for all other asset types (unmanaged assets)"*
  DataZone emits an EventBridge event instead of fulfilling. The domain's 23 managed types include
  `GlueTableAssetType`, which is what `house-price` already carries. Publishing the lake unmanaged
  therefore needs a **custom asset type** standing for a table DataZone can see and has been told not
  to fulfil — at the price of a type whose schema the catalog does not derive and whose meaning no
  other tooling shares.

- **[Claude] Two riders, recorded because they will be looked for.** Cross-**Region** sharing of Glue
  assets is not supported; this estate's shares are cross-**account**, same Region, so it does not
  bite. And the manage-access role's requirement is four permissions, not two: `DESCRIBE` and
  `DESCRIBE GRANTABLE` on the database, `DESCRIBE`, `SELECT`, `DESCRIBE GRANTABLE` and
  `SELECT GRANTABLE` on the table — which is the shape 1.3 found it already holding on the project's
  own table.

- **[Claude] Decision due 1's recommendation is re-read, and it moved.** It recommended (d) if
  possible and (c) otherwise. (d) is not possible without a custom asset type; (a) is possible and
  costs more than the step credited it with — a grant at creation, over a whole database. So the
  recommendation is now **(c)**, the lake kept out of the catalog and read through TBAC re-grants,
  with **(d) as the shape to revisit** if discoverability of the lake turns out to matter more than
  keeping every lake grant in the register. The choice is the user's, and both remaining shapes leave
  the TBAC model intact.

- **[Claude] Step 5.1 is not closed.** The Glue data-source page names the switch — *Automated
  business name generation*, *"whether to automatically generate metadata for assets as they're
  imported from the source"* — and `CT-5` has read it **on**. What the sitting did not find is the
  page that says **where the generation runs and what it sends**, which is the half 5.1 exists for
  and the half decision due 3 needs. Four slug guesses missed and the doc search returned only API
  and SDK pages for `BusinessNameGenerationConfiguration`.

## 2026-09-18 — steps 6.2, 8.1 and 9.1, the three that needed no AWS call

*Claude's sitting. One vendor page read for 6.2 and recorded in [`REFERENCES.md`](../REFERENCES.md);
8.1 and 9.1 are written from what 1.1 and 1.3 already measured.*

### 6.2 — the engines, and a switch that is not where the step looked for it

- **[Claude] Lineage arrives three ways, and only one of them is a toggle.** Automatic capture from
  **AWS Glue and Amazon Redshift databases** added to the domain; **Spark ETL job runs in AWS Glue
  v5.0 and higher**, from the console or a notebook; and the **OpenLineage-compatible APIs** for
  anything else. Two node types carry it, a dataset node (auto-generated for published Glue and
  Redshift assets, hand-made for the rest) and a job (run) node with its history.

- **[Claude] The automatic half is configured on the blueprint.** *"Domain administrators can
  configure lineage while setting up data lake and data warehouse built-in blueprints, which ensures
  that all data source runs created from those resources are enabled for automatic lineage capture."*
  The eleven blueprint configurations here are **Terraform** (`US-3`), so turning lineage on is a
  reviewed code change to `sandbox/sagemaker/`, not a console click. That fits the reading this
  stage already had: `list-lineage-events` is **empty**, and the two nodes 0.4 recorded came from the
  publish itself.

- **[Claude] What the page does not say went to the stage that owns it** (Lesson 34): it names no
  orchestrator, and **MWAA Serverless is this estate's only one**. [Stage 10](../plan/stages/stage-10-orchestration-promotion.md)
  gained step **3.3** — run `app-etl` once, read `list-lineage-events`, and take one of three
  branches depending on whether the service emits, can be made to emit through Airflow's own
  OpenLineage provider, or emits nothing and the event becomes a line in the `app-etl` contract.

### 8.1 — the warehouse row

- **[Claude] Written into [`institutional-delta.md`](../plan/institutional-delta.md).** The lab builds
  **nothing** — D26 and D12 exclude `RedshiftServerless` — and the catalog is ready for it anyway:
  `RedshiftTableAssetType` and `RedshiftViewAssetType` are two of the 23 managed asset types 1.3 read.
  The institution registers the warehouse to the Glue Data Catalog as a **federated catalog**, which
  puts its schemas under the same Lake Formation permissions as the lake, publishes both asset types
  in one catalog, and lets scientists read governed schemas while writing only their own. The delta
  that matters: **one permission system over two storage engines**, and a warehouse outside Lake
  Formation needs its own grants, its own review and its own register, with the classification an
  LF-Tag carries stopping at the warehouse's edge. The revision trigger is the first workload Athena
  serves badly, and the reading to take then is whether federation preserves the TBAC expressions
  this estate grants by — DataZone's own Glue path already refuses LF-TBAC (3.2).

### 9.1 — what a domain unit scopes, written into Stage 14

- **[Claude] A domain unit is the object this estate's cardinality maps onto**, and
  [Stage 14](../plan/stages/stage-14-sandbox-vending.md) now says so beside the CIDR, the peerings and
  the zone: a vend adds a **domain unit**, never a second domain (the vendor documents no publishing,
  subscription or Share between domains). What it scopes, from the concepts page and from 1.1's
  reading of the live domain: the **authorization policies** per unit and per type — on this domain's
  root unit exactly one carries a grant — the **delegation** those policies exist for (*"a delegated
  authority from account owners to domain unit owners"*), and **glossaries, metadata forms and custom
  asset types** owned per unit.

- **[Claude] One thing a second vend has to look at first.** `ADD_TO_PROJECT_MEMBER_POOL` reads
  `allUsersGrantFilter` — every user of the domain. With one business unit that is the same set of
  people either way; with two it is the difference between units that can see each other's projects
  and units that cannot, and nothing in Stage 14's module touches it. Recorded there as the first
  reading the second vend takes, rather than as a decision taken now with N = 1.

## 2026-09-19 — the blueprint's own data source has been failing since the day it was created

*Claude's sitting, read-only, as `awsds-infra-data` and `awsds-infra-sandbox-1`, after the merge. It
began as a re-run of the instruments and turned up something no instrument was reading.*

### The three instruments agree, and one reading did not fit

- **[Claude] `catalog.py`, `studio.py` and `datalake.py` all clean.** `catalog.py` every check green;
  `studio.py` **0 checks FAILED** (`US-1`..`US-9`, with `US-2`'s two notes the resting state);
  `datalake.py` 30 passes and two notes, both recorded — `DL-13`'s two service-appointed Lake
  Formation seats and `DL-14`'s project `dev/` registration.

- **[Claude] What did not fit was `CT-6`'s subject.** The check named
  `Tooling-default-sagemaker-modelpackagegroup-datasource` as a cron nobody wrote, and the live
  `status` field read `RUNNING` — so the reading looked healthy. `list-data-source-runs` says
  otherwise: **25 `FAILED` and one `RUNNING`**, every run `SCHEDULED`, the oldest **2026-08-24**, the
  day after the Tooling environment created it.

### Why the live status hid it

- **[Claude] A run's `stoppedAt` equals its successor's `startedAt`.** The 2026-09-17 run started at
  17:38:11Z and stopped at 2026-09-18 17:38:11Z, when the next one fired. So a daily source always
  shows exactly one `RUNNING` run — the current 24-hour window — and **the field that describes the
  data source reads healthy however long it has been failing**. The history is the only place the
  failure is visible.

- **[Claude] The error is the same on every run**, read from 2026-09-17's:
  `VALIDATION_EXCEPTION`, *"Failed to run the data source. Please check if RAM share is correctly
  configured between Amazon SageMaker and Amazon DataZone"*. Its configuration snapshot tracks
  `SageMakerModelPackageGroupAssetType` over an **empty list**, with
  `enableBusinessNameGeneration: false`.

- **[Claude] It costs nothing and creates nothing**: `lastRunAssetCount` 0 on every run, no asset, no
  hourly meter. Recorded as [`AWS_STATE.md`](../AWS_STATE.md) **`EXC-11`** rather than fixed — the
  source tracks an asset type this estate has never produced, and the RAM share its error names
  belongs to a SMUS↔DataZone path no stage has built. It becomes a real gap when the Model Registry
  is used (Stage 9), and the alternative is a decision to delete the data source.

### The check that missed it, and the shape of the repair

- **[Claude] `CT-6` read the schedule and stopped there.** It was written to name a cron nobody
  wrote (Lesson 17) and passed over 26 days of daily failures, because it never asked how the runs
  ended. It now reads `list-data-source-runs` per source and judges on the **completed** runs.

- **[Claude] It is a note, not a failure, and the reason is Lesson 50.** A check that fails every run
  while a recorded exception stands teaches its reader to skip it. `FAILING_BY_EXCEPTION` names this
  one source with its exception id and date; `CT-6` reports it as a note citing `EXC-11`, and
  **fails on any other scheduled source whose completed runs have all failed**. Exercised against
  fabricated names, including a near-miss (`…-datasource-2`), which fails as it should. Closing
  `EXC-11` means deleting the row, and the check turns red the same day if the failure survives.

- **[Claude] The report's data-source table gained a `RUNS` column**, so the contrast that hid this —
  `STATUS RUNNING` beside `25 FAILED, 1 RUNNING` — is on one line.

## 2026-10-18 — readings with the environment down: the lineage nodes, 5.1, decision 5's DataZone half and `EXC-11` counted

*Claude's sitting (session `stage06f-readings`, started by the orchestrating session on the user's
instruction of the day to run the steps that need no environment), read-only throughout, as
`awsds-infra-data` and `awsds-infra-sandbox-1`, from about 19:45Z. Nothing was applied. The environment
was down (`make status` read 0.0000 USD/h). Vendor pages were read with the web fetch tool and are
paraphrased here; [`REFERENCES.md`](../REFERENCES.md) lists them. Times are UTC.*

### The instrument, re-run, and `EXC-11` counted

- **[Claude] `./aws/catalog.py` at 19:47Z: exit 0.** `CT-1`, `CT-2`, `CT-4`, `CT-7`, `CT-8` and `CT-9`
  pass; `CT-3`, `CT-5` and `CT-6` are notes. The domain has two projects, `eighth-experimentation` and
  `test-experimentation`; two listings, zero subscriptions, requests and grants; fourteen SMUS grants
  (twelve on 2026-09-18), all on project-owned objects, the two new ones being the second project's
  `default` entry and its `dev/` data location; seven `IAMPrincipals` entries (five), every one with the
  project condition. The domain's policy grants are as 2026-09-18: only
  `CREATE_PROJECT_FROM_PROJECT_PROFILE` names a group, `ADD_TO_PROJECT_MEMBER_POOL` is
  `allUsersGrantFilter`, both override types are empty.
- **[Claude] `CT-6` exempts by name, and the name now covers two sources.** The run printed both in one
  sentence and never said there were two. Per project, from `list-data-sources`, `get-data-source` and
  `list-data-source-runs`: `eighth-experimentation`'s, created 2026-08-23 on `cron(32 17 * * ? *)`, has
  **55 `FAILED` runs and one `RUNNING`**, the oldest 2026-08-24 (25 on 2026-09-19);
  `test-experimentation`'s, created 2026-10-15 06:06Z with its Tooling environment on
  `cron(6 6 * * ? *)`, has **2 `FAILED` and one `RUNNING`**, the oldest 2026-10-16. That is 57 failed
  runs, every one `SCHEDULED`, `lastRunAssetCount` 0. The newest failed run of each carries
  `VALIDATION_EXCEPTION` and the RAM-share message of 2026-09-19, word for word. Each project's
  Tooling environment creates one, so a third project adds a third.
- **[Claude] `catalog.py` now says how many.** The `CT-6` note groups the excepted sources by name and
  prints their number with each project and cron; an unexcepted failing source still fails the check and
  now names its project. Re-run once, `ruff` clean.

### 5.1 and verification viii — where the AI generation runs

- **[Claude] The page was `autodoc`.** The four slug guesses of 2026-09-18 missed it; a search for the
  feature's own name found it in the DataZone guide and in the Unified Studio guide. Both say the feature
  is powered by Bedrock and inherits its controls and automated abuse detection; both list US West
  (Oregon) among the supported Regions; both use Bedrock's cross-Region endpoint for US East (Ohio) alone
  for names and descriptions, and the Unified Studio page adds glossary-term generation, which uses it in
  every supported Region. Business names are switched on per data source or by `predictionConfiguration`
  at `CreateAsset`; the quotas are 50,000 name and 10,000 description generations a month.
- **[Claude] What it sends comes from AWS's launch post, not from the pages.** The post (2024-04-02)
  says table names, column names and the producer's optional metadata, and no table rows unless the user
  puts them in the metadata. It does not name the model (the service manages the choice and may change
  it) and says nothing about storage, training or opting out. The 2025-07-01 post for custom assets
  shows a table name, columns and types as the input and is silent on sample rows.
- **[Claude] The pricing page puts business names under compute.** Descriptions bill by token as
  `PRICING.md` has them (USD 0.015 input, 0.075 output per 1,000); names bill as compute, USD 1.776 per
  unit with 0.2 free a month, per completed ingestion or name-generation job.
- **[Claude] Against 6e and D1.** For `us-west-2` the pages use the in-Region endpoint, so D1 holds for
  names and descriptions; glossary-term generation would leave the Region and nothing here uses it. 6e's
  retention mode is a setting of the account's own Bedrock use, and no page says it reaches the service's
  calls. The model is not named, so the per-model exceptions on Bedrock's abuse-detection page (read
  again: Fable 5 and 5.1 retain all traffic up to 30 days, most OpenAI models retain the traffic a
  classifier flags) can be neither ruled in nor out for it.
- **[Claude] Nothing has generated here.** The Glue source (`CreateDataSource` at 2026-09-13 04:06:38Z,
  `enableBusinessNameGeneration: true`, `publishOnImport: false`) has no run; `CreateAsset` at 04:06:41Z
  carries no `predictionConfiguration`; 90 days of Data Governance's trail hold no `StartDataSourceRun`;
  and the only `bedrock.amazonaws.com` events in that window, in either account, are AWS Config's own list
  calls. The service's calls would not appear there, so the last reading is not evidence.

### 6.1 and verification ix — the two publish-time nodes

- **[Claude] The trail named them.** The publish's two `CreateLineageNode` calls (04:06:44Z and
  04:06:53Z, `invokedBy datazone.amazonaws.com`, `requestParameters` null) carry the node in
  `additionalEventData`: `69dcbz6ii1j6hc`, source `amazon.datazone.asset/dbund4fvvvt05s`, and
  `58w6xmloxbpvkg`, source `amazon.datazone.listing/cetyru4cvy1bio`, both
  `amazon.datazone.DatasetLineageNodeType`. Three `CreateLineageNodeVersion` and three
  `UpdateLineageNode` calls follow. No other lineage event is in 90 days of either trail, no
  `PostLineageEvent` either, and `list-lineage-events` returns `items: []`.
- **[Claude] `GetLineageNode` was not refused.** As `awsds-infra-data`, where `GetAsset` is refused,
  both nodes read; the lineage page says the two read operations are open to every domain user. The
  persona's read is therefore not owed.
- **[Claude] What they link.** The asset node has no name and no forms, `upstreamNodes: []`,
  `downstreamNodes: [58w6xmloxbpvkg]` and two versions in `list-lineage-node-history`. The listing node,
  named `house-price`, has the asset upstream, nothing downstream, one version and four forms:
  `ListingLineageForm` (asset revision 1, listing revision 2, owner `eighth-experimentation`,
  `GlueTableAssetType`, `ACTIVE`), `DatasetSchemaForm` (13 columns), `DatasetForm` (`datasetType`
  `LISTING`) and `ColumnLineageForm`, which makes each listing column's source the same-named asset
  column. So the publish links an asset to its listing, column by column, and nothing outside the
  catalog: no job, no run, no source table and no S3 object.

### 6.2's blueprint claim, corrected

- **[Claude] No lineage field exists where the stage looked.** `get-environment-blueprint-configuration`
  for `DataLake` in Sandbox returns the provisioning and manage-access role ARNs, the boundary, the Region
  and its parameters (AZs, subnets, VPC) and no lineage field; the installed CLI's help for
  `create-data-source` and `put-environment-blueprint-configuration` does not mention lineage; and
  `terraform-live` and `terraform-modules` hold no file that does.
- **[Claude] The Glue sync is a connection property, and it is on.** The DataZone service model carries
  `glueLineageSyncEnabled` on the IAM and lakehouse connection properties and `lineageSync` on Redshift's
  and Snowflake's. `ListConnections` as `awsds-infra-sandbox-1` returns, in both projects,
  `project.default_lakehouse` (`LAKEHOUSE`) and `project.iam` (`IAM`) with `glueLineageSyncEnabled: true`.
  Neither trail holds an `UpdateConnection` in 90 days, so the value is the creation default. The stage's
  *switched on in the blueprint (Terraform here)* was wrong twice: the setting is not in the blueprint,
  and no Terraform declares it. An empty `list-lineage-events` says that nothing emitted.
- **[Claude] The Redshift side, told by the 6h session and read again.** The 6h session
  (`warehouse-5b-6h`) answered the note about the membership with the state of the Redshift connection's
  lineage sync, which it had not recorded. `get-connection` on `redshift-serverless.redshift` returns
  `lineageSync` with `enabled: true`, `cron(43 3 * * ? *)` and a lineage job; `list-job-runs` on that job
  returns eight runs, one a day from 2026-10-11, **all `FAILED`**; `get-job-run` on the newest returns
  zero queries processed and a `RedshiftData` status 400, *"Redshift endpoint doesn't exist in this
  region."*, the workgroup being `[E]` and down. The Glue sync on, the Redshift sync on and failing,
  and no event in the domain are the same reading: nothing has emitted yet.

### Who can read what: a membership dated 2026-10-15

- **[Claude] `ListConnections`, `GetConnection` and `GetAsset` answer in Sandbox and are refused in Data
  Governance.** `list-connections` as `awsds-infra-sandbox-1` returned 11 connections for
  `eighth-experimentation` and 9 for `test-experimentation`; as `awsds-infra-data` it returns
  *"User is not permitted to perform operation: ListConnections"*. `get-asset` of `dbund4fvvvt05s` is
  refused in Data Governance (0.6, reproduced) and answers in Sandbox. The 6h log records
  `ListConnections` refused to `awsds-infra-sandbox-1` on 2026-09-21 and twice on 2026-10-10.
- **[Claude] What changed is a membership.** Each project lists three members: `PROJECT_OWNER`, the data
  scientist user; `PROJECT_CONTRIBUTOR`, the project's own role, an `IAM` user profile; and
  `PROJECT_CONTRIBUTOR`, a group profile whose `rolePrincipalArn` is the Sandbox `InfrastructureAccess`
  role. Data Governance's trail holds the two `CreateProjectMembership` calls for that group, as
  `awsds-data-studio-domain-execution` with the data scientist user's session name: 06:15:15Z on
  2026-10-15 for `test-experimentation` and 06:15:45Z for `eighth-experimentation`, a portal act. The
  refusals are DataZone's project-membership check, not IAM, and the Data Governance session is still
  not a member. The 6h session was told the same day.

### Decision due 5 — DataZone's half

- **[Claude] The project role is a DataZone user and a contributor of its own project.**
  `search-user-profiles` lists an `IAM` profile, `ACTIVATED`, for each of six `datazone_usr_role_*`
  roles (four belong to deleted projects) and for the `InfrastructureAccess` role of three accounts;
  `list-project-memberships` and `get-user-profile` put the two live project roles at
  `PROJECT_CONTRIBUTOR`.
- **[Claude] AWS's pages put the checks on membership**, read the same day: publishing needs owner or
  contributor and lets the publisher switch approval off; a request needs a project; approving,
  rejecting and revoking need the owning project; a request is approved at creation when the requester
  is owner or contributor of both projects.
- **[Claude] The IAM half, simulated, and the simulator's trap.** `iam simulate-principal-policy` on both
  project roles, with no context key: every action reads `explicitDeny` with
  `AllowedByOrganizations: False`, `glue:GetTable`, `datazone:GetDomain` and `bedrock:InvokeModel`
  among them, because the Region ceiling SCP tests `aws:RequestedRegion` and the key is absent. With
  `aws:RequestedRegion=us-west-2` supplied, `CreateSubscriptionRequest`, `RevokeSubscription`,
  `CreateListingChangeSet` and `CreateAsset` read `allowed` (`SageMakerStudioProjectRoleMachineLearningPolicy`
  v45 matched) and `AcceptSubscriptionRequest`, `RejectSubscriptionRequest`, `CreateSubscriptionGrant` and
  `AddPolicyGrant` read `implicitDeny`. The boundary `awsds-sandbox-project-boundary` v2 holds no
  `datazone:` statement. `SageMakerStudioProjectUserRolePolicy` v75 grants `datazone:PostLineageEvent`
  on the domain by principal tag, and the lineage page puts that write's authorization at IAM alone.
- **[Claude] No call as a project role exists to read.** The trail's `CreateListingChangeSet` (2),
  `CreateAsset` (1) and `CreateDataProduct` (1) are the portal calls of 2026-09-13; none of
  `CreateSubscriptionRequest`, `RevokeSubscription`, `AcceptSubscriptionRequest` and
  `CreateSubscriptionGrant` is in either trail. The call itself is a write from a space, owed with the
  environment up and the user's authorization.

### What the approval page changes for step 2

- **[Claude] A request by a member of both projects is approved at creation.** The two live projects
  share their owner and the `InfrastructureAccess` group, so a request as the data scientist user from
  `test-experimentation` to `house-price` would be approved with nothing to approve, and 2.2 would read
  the auto-approved path. Step 2.1 of the stage file now says so.

### Recorded the same sitting

- **[Claude]** The stage file (status, prerequisites, 0.6, 1.3, 2.1, 5.1, 6.1, 6.2, decisions 3 to 5,
  cost, boundary item 2, 8.1 and the closing list), `GOVERNANCE.md` (the catalog row, the recorded-in
  cell, three sentences that still called 4.1 and decision 1 open or `(d)` recommended), `AWS_STATE.md`
  `EXC-11`, `SMUS.md`'s catalog-surface section, `REFERENCES.md`, `PRICING.md`'s compute row,
  `aws/INDEX.md` and `catalog.py`.

## 2026-10-18 — decision due 3's last input: no condition key reaches business-name generation

*Claude's reading, in the task `stages-06fgh-readings` the orchestrating session ran on the user's
approval of 2026-10-18, with no AWS call: the Service Authorization Reference page for Amazon DataZone and
its machine-readable copy, read with the web fetch tool and paraphrased here, and the DataZone model of
the laptop's CLI, 2.37.12. [`REFERENCES.md`](../REFERENCES.md) lists both sources.*

- **[Claude] The condition keys.** The page defines six: `aws:RequestTag/${TagKey}`,
  `aws:ResourceTag/${TagKey}`, `aws:TagKeys`, `datazone:domainId`, `datazone:projectId` and
  `datazone:userId`, and one resource type, `domain`, with `aws:ResourceTag`. No action row names any of
  the three `datazone:` keys: the action-level keys are the tag keys on `CreateDomain`, `TagResource` and
  `UntagResource`, and `aws:ResourceTag` reaches the domain's own actions through `domain`. The
  machine-readable copy agrees, the three `datazone:` keys in its top-level list and in no action's
  `ActionConditionKeys`.
- **[Claude] The actions that carry the switch.** `CreateAsset`, `CreateAssetRevision`,
  `CreateDataSource`, `UpdateDataSource` and `StartDataSourceRun` take no resource type and no condition
  key. In the CLI model the switch is `--prediction-configuration businessNameGeneration={enabled=…}` on
  `create-asset` and `create-asset-revision`, and `--recommendation enableBusinessNameGeneration=…` on
  `create-data-source` and `update-data-source`.
- **[Claude] The generation's own actions.** `StartMetadataGenerationRun`, `CancelMetadataGenerationRun`,
  `GetMetadataGenerationRun`, `ListMetadataGenerationRuns`, `AcceptPredictions` and `RejectPredictions`
  take no resource type and no condition key. The CLI model gives `start-metadata-generation-run` a
  `--type` or `--types` of `BUSINESS_DESCRIPTIONS`, `BUSINESS_NAMES` or `BUSINESS_GLOSSARY_ASSOCIATIONS`,
  and no key reads it.
- **[Claude] What it leaves for the decision.** An IAM deny reaches generation only as a whole action,
  and no policy reaches the flag. Whether a data source's own run calls any IAM action to generate is not
  on the page. The decision stays the user's; the stage file's decision due 3 carries the reading.

## 2026-10-20 — the manage-access role's Glue policy in the module and applied, and the failed `DataLake` environments read

*Claude, in a session the Stage 18 session started, from the worktree `verificar-ambiente-down-e95914` on
the branch `claude/gifted-thompson-d4f635`, cut from `origin/main` at `fa69fe19`, the pull request
being #207. The requirement came from Stage 18 7.2's entries of the same night, read on PR #203's branch,
where they stay until it merges. AWS reads as the infrastructure user with `InfrastructureAccess` in
`Sandbox Account 1` (`awsds-infra-sandbox-1`), and in `Staging` (`awsds-infra-staging`) for the control
reading; Claude created, changed and deleted nothing in AWS, the one change being the user's apply
below. The first readings ran 02:10 to 02:15 UTC, their times read back from the trails.*

- **[Claude] The two policies** (`iam get-policy-version`). `awsds-sandbox-smus-manage-access` carries
  `AmazonDataZoneSageMakerManageAccessRolePolicy` alone, at v4 (updated 2026-02-12): thirteen statements
  over SageMaker, RAM, S3, ECR and KMS, and no `lakeformation:` action. `AmazonDataZoneGlueManageAccessRolePolicy`,
  v18 (updated 2026-02-12), lives under `service-role/`; its `LakeformationResourceSharing` statement
  grants `CreateLakeFormationOptIn`, `GrantPermissions`, `BatchGrantPermissions`, `RevokePermissions`,
  `RegisterResource` and the data cells filter actions on `*`, and its other statements reach Glue
  databases and tables in the role's own account, RAM shares made through Lake Formation, `iam:PassRole`
  of `datazone_usr_role*` to Lake Formation and Glue, and `kms:Decrypt` on keys tagged
  `datazone:projectId` `proj-all`. Stage 18 measured the pair in Staging the same night (7.2).
- **[Claude] The failed environments** (`datazone list-environments`, `get-environment`). Two, both from
  the `experimentation` profile's `DataLake` configuration (`40631117-4a84-42b1-b2dc-c2deef6c3d52`), both
  `CREATE_FAILED` with `provisionedResources` null and the failure *"Failed to deploy DataLake add-on for
  environment <id>: User: arn:aws:sts::<acct>:assumed-role/awsds-sandbox-smus-manage-access/AmazonDataZoneEnvironmentDeployer-<acct>
  is not authorized to perform: lakeformation:CreateLakeFormationOptIn … because no identity-based policy
  allows the lakeformation:CreateLakeFormationOptIn action"*:
  - `4lrapnc3syxd74`, `create-datalake-database-env-mydatabase-1789263919641`, in `eighth-experimentation`,
    `glueDbName` `mydatabase`, created 2026-09-13 01:45:21Z;
  - `d42fq38p5bkbdc`, `create-datalake-database-env-test-1792044496398`, in `test-experimentation`,
    `glueDbName` `test`, created 2026-10-15 06:08:17Z.

  The name's suffix is the portal's epoch in milliseconds. The domain's other two projects hold none:
  `GenerativeAIModelGovernanceProject`'s six Bedrock environments and `deploy-staging`'s two are `ACTIVE`.
- **[Claude] What each failure left, from Sandbox's trail** (`cloudtrail lookup-events`). 2026-09-13:
  `CreateStack` 01:45:33Z and `CreateDatabase` of `mydatabase` 01:45:38Z, both by the provisioning role
  through `datazone.amazonaws.com`; the manage-access role's `CreateLakeFormationOptIn` refused 01:45:46Z;
  `DeleteStack` 01:46:04Z; no `DeleteDatabase`. `mydatabase` exists, holding `house-price`. 2026-10-15: the
  same sequence for `test` (06:08:29 to 06:09:00Z), then `DeleteDatabase` of `test` at 06:08:58Z by
  `test-experimentation`'s project role from the laptop's address, as the portal acts; `get-database`
  answers `EntityNotFoundException`. Both stacks, `DataZone-Env-<id>`, read `DELETE_COMPLETE`.
- **[Claude] Whether deleting a failed environment takes its database, read in Staging.** Stage 18 7.2's
  failed `c2ej62w956q2a8` followed the same sequence (`CreateDatabase` of `glue_db_c2ej62w956q2a8`
  01:39:36Z, the opt-in refused 01:39:46Z, `DeleteStack` 01:40:04Z); its `DeleteEnvironment` at 02:01:00Z
  was followed by a second `DeleteStack` at 02:01:12Z and no `DeleteDatabase` through 02:06Z.
  `glue get-database` as the infrastructure user, no Lake Formation administrator there, answers
  *"Insufficient Lake Formation permission(s): Required Describe on glue_db_c2ej62w956q2a8"*, the same as
  for the `ACTIVE` environment's `glue_db_d6ogysnx78dguo`, and `EntityNotFoundException` for a name that
  does not exist: the database outlived both the failure and the deletion. A `get-databases` listing as
  that user shows neither (Lesson 62).
- **[Claude] Where a Glue subscription lands** (`datazone list-subscription-targets`). Each `Tooling`
  environment, in both Sandbox projects and in `deploy-staging`, carries two targets: one for
  `BedrockModelAssetType`, and `Tooling-default-target` for `SageMakerFeatureGroupAssetType` and
  `SageMakerModelPackageGroupAssetType`. Staging's `ACTIVE` `DataLake` environment carries
  `deploy-staging-lakehouse-default-target` for `GlueTableAssetType` and `GlueViewAssetType`. No Sandbox
  project holds a target for a Glue table, so 2.2's subscription to `house-price` has nowhere to land
  until the consumer project holds an `ACTIVE` `DataLake` environment.
- **[Claude] What a new environment adds**, read from Staging's: a database `glue_db_<environment id>`
  under the project's `dev/data/catalogs/`, the project-conditioned grants, and a Glue data source over
  that database alone, `cron(2 2 * * ? *)`, `publishOnImport` false, business-name generation off, its
  data access role the project role.
- **[Claude] The module change**, `terraform-modules/sagemaker-prereqs/roles.tf`: the Glue policy's ARN,
  with its `service-role/` path, added to `module "manage_access_role"`'s `managed_policy_arns`, and
  `blueprints.tf`'s comment that called the SageMaker policy the role's one policy corrected. `validate`
  passed. Planned from `sandbox/sagemaker/` against the local module (Recipe B step 1), 02:17:49 to
  02:18:20Z: *"Plan: 1 to add, 0 to change, 0 to destroy."*, the one resource
  `module.sagemaker_prereqs.module.manage_access_role.aws_iam_role_policy_attachment.managed["arn:aws:iam::aws:policy/service-role/AmazonDataZoneGlueManageAccessRolePolicy"]`.
  That plan was deleted unapplied, and the caller re-pinned to `v0.7.0` and re-initialised. The module
  committed at 02:19:10Z and tagged `sagemaker-prereqs-v0.8.0`, the next version read from
  `git ls-remote --tags origin` at tagging, `v0.7.0` the newest there.
- **[Claude] The push refused**: `git push` of the branch with the tag, and of the branch alone, both
  refused by the app's auto-mode classifier (*Out-of-Place Publication*). The caller's bump, its saved
  plan and the pull request wait on the tag reaching origin.
- **[Claude] Decision due 6 written** in the stage file, with step 2.0 before 2.2: the two environments'
  handling, the user's.
- **[Claude] Recorded the same sitting**, committed at 02:28:02Z: the stage file's step 2.0 and decision
  due 6; `SMUS.md` (the manage-access seat, the portal's *Create database*, the `DataLake` row);
  `INT-23`; open question 24's amendment; a platform bullet in `lessons.md`; `waiting-on-the-user.md`;
  `CLAUDE.md`'s 6f and Module tags bullets; the 6f rows of `GENERAL_PLAN.md`, `stages/INDEX.md` and
  `log/INDEX.md`.
- **[Claude] Handed to the Stage 18 session** through the shared notes folder: Staging's
  `glue_db_c2ej62w956q2a8` outlived its environment, 7.2's "no Glue database" having come from a
  listing Lake Formation filters; a later bump of `staging/studio/` past `v0.6.0` deletes its
  `manage-access.tf` in the same change, with a `moved` block to the module's attachment; and PR #203's
  `lessons.md` entry, which exists only on that branch, can point at `sagemaker-prereqs-v0.8.0`.
- **[user] The push authorized** in this session's chat: *"Autorizo o push do branch
  claude/gifted-thompson-d4f635 e da tag sagemaker-prereqs-v0.8.0 para origin. Depois siga com o bump do
  sandbox/sagemaker, o plan salvo e o PR."*
- **[Claude] Pushed**, the branch and the tag; `git ls-remote --tags origin sagemaker-prereqs-v0.8.0`
  answers `d9bfba01ba333ba5d10a8fb4b96041ca9f9b74e6`, the tagged commit.
- **[Claude] The caller bumped and planned**: `sandbox/sagemaker/main.tf` pins
  `sagemaker-prereqs-v0.8.0`, `init` fetched it from origin, and the plan as `awsds-infra-sandbox-1`,
  02:31:23 to 02:31:53Z, reads *"Plan: 1 to add, 0 to change, 0 to destroy."*, the same attachment as the
  local plan. Saved to `$HOME/tmp/s6f-sagemaker-prereqs-v080.tfplan` for the user's apply (step 2.0).
- **[Claude] The pull request**, #207, opened at 02:33:48Z with the module commit (02:19:10Z), the
  records (02:28:02Z) and the caller's bump (02:32:18Z); `make check` and `make check-docs` read `OK`,
  and every commit passed the hooks.
- **[user] 2.0's apply**, from the project folder on `main`, of the saved plan, as `awsds-infra-sandbox-1`:
  *"module.sagemaker_prereqs.module.manage_access_role.aws_iam_role_policy_attachment.managed["arn:aws:iam::aws:policy/service-role/AmazonDataZoneGlueManageAccessRolePolicy"]:
  Creation complete after 1s
  [id=awsds-sandbox-smus-manage-access/arn:aws:iam::aws:policy/service-role/AmazonDataZoneGlueManageAccessRolePolicy]"*,
  *"Apply complete! Resources: 1 added, 0 changed, 0 destroyed."*
- **[Claude] Read back.** The trail's `AttachRolePolicy` of the Glue policy on
  `awsds-sandbox-smus-manage-access`, by the `InfrastructureAccess` session, at 02:38:53Z; a lookup at
  02:40Z had not yet listed it (Lesson 62). The re-plan from this branch, 02:39:51 to 02:40:21Z, reads
  *"No changes. Your infrastructure matches the configuration."* (`-detailed-exitcode` 0), and
  `list-attached-role-policies` lists the Glue and the SageMaker manage-access policies. `main` still pins
  `v0.7.0`, so a plan of the slice from `main` would detach the policy until this branch merges.
- **[Claude] `./aws/catalog.py`**, 02:40:44 to 02:41:34Z: *"all checks passed"*. `CT-7` *"14 SMUS grants,
  all on project-owned objects"*, the count of 2026-10-18; `CT-8` *"all 7 carry context.datazone.projectId"*;
  `CT-4` all four data sources `publishOnImport` false; `CT-5` notes `mydatabase`'s data source, business-name
  generation on (decision due 3). No grant changed with the attachment: DataZone has not asked the role
  to act since.
- **[Claude] `mydatabase`'s data source**, for decision due 6: `6kk4bknmo46o0g`, created 2026-09-13
  04:06:38Z at the publish, on the connection `project.default_lakehouse` (`LAKEHOUSE`), whose environment
  is the project's `Tooling` (`5hkjdsy3umpi1c`), not the failed `4lrapnc3syxd74`.
- **[Claude] Recorded and pushed** at 02:42:50Z: the apply's date in the stage file, `SMUS.md`, `INT-23`,
  open question 24, `AWS_STATE.md` (the manage-access role's two policies), `CLAUDE.md` and the indexes;
  `waiting-on-the-user.md` lost the apply's row and gained PR #207's merge, since `main` pins `v0.7.0`.

## 2026-10-20 — decision due 6 taken, `test-experimentation`'s `DataLake` environment created

*Claude, in the same session and worktree, AWS as the infrastructure user with `InfrastructureAccess` in
`Sandbox Account 1` (`awsds-infra-sandbox-1`). The two writes below are `datazone delete-environment`
and `create-environment`, run on the user's decision; the Stage 18 session was told first, and no other
session on the laptop was running. Times are UTC.*

- **[user] Decision due 6**, after asking for its context: *"Vamos seguir sua recomendação ajustada"*,
  the adjusted recommendation being to delete `test-experimentation`'s failed record and create its
  `DataLake` environment now, and to leave `eighth-experimentation`'s record until step 2 ends.
- **[Claude] The Stage 18 session told**, before the writes: the two DataZone writes in Sandbox, nothing
  in Staging touched, and `main`'s `v0.7.0` pin on `sandbox/sagemaker/` until PR #207 merges.
- **[Claude] Before**, 02:49:45Z: `test-experimentation` holds `Tooling` `ACTIVE` and `d42fq38p5bkbdc`
  `CREATE_FAILED`; Lake Formation's administrators are the manage-access role, `InfrastructureAccess` and
  the provisioning role, both create-defaults empty, `Parameters` 4/`TRUE`; two registered locations, the
  projects' `dev/` prefixes; Glue lists `curated`, `default`, `mydatabase` and `raw`. Sandbox's `DataLake`
  configuration names blueprint `d8w7c3fmbsz5cg` and the manage-access role.
- **[Claude⚡] The failed record deleted**: `delete-environment` of `d42fq38p5bkbdc` at 02:50:03Z, exit 0;
  `DELETING` at 02:50:11Z and not found at 02:50:30Z. The trail: `DeleteEnvironment` 02:50:05Z, then a
  `DeleteStack` of the already deleted `DataZone-Env-d42fq38p5bkbdc` by the provisioning role at
  02:50:17Z, and no `DeleteDatabase`.
- **[Claude⚡] The environment created**: `create-environment` at 02:50:55Z with the `experimentation`
  profile's `DataLake` configuration (`40631117-4a84-42b1-b2dc-c2deef6c3d52`, blueprint `d8w7c3fmbsz5cg`),
  name `test-experimentation-lakehouse`, no user parameter: `4zojr4rr6bmnww` `CREATING`, and `ACTIVE` at
  02:51:33Z, 37 s after its creation, `lastDeployment` `SUCCESSFUL`.
- **[Claude] What it holds.** `provisionedResources`: `glueDBName` `glue_db_4zojr4rr6bmnww`,
  `glueOutputUri` `s3://awsds-sandbox-smus-projects/dzd-d8yrvx1ko7im6o/4gqfau9xuo6e4w/dev/data/catalogs/`,
  `userRoleArn` the project role, and the stack `DataZone-Env-4zojr4rr6bmnww` (`CREATE_COMPLETE`
  02:51:08Z), one resource, `GlueDatabase`. Its template, `DataZone-Amazon-SageMaker-DataLakeDefault-prod-20250618`,
  declares that database and an Athena workgroup this stack did not create, both with `DeletionPolicy`
  and `UpdateReplacePolicy` `Retain`: why every failed environment's database outlived its stack. The
  subscription target `test-experimentation-lakehouse-default-target` serves `GlueTableAssetType` and
  `GlueViewAssetType`, its `manageAccessRole` the project role. The Glue data source `3zp6fog9jep1qo`, on
  `project.default_lakehouse` (the `Tooling` environment's connection), covers the new database alone,
  `cron(51 2 * * ? *)`, the minute of its creation, `publishOnImport` false, business-name generation off,
  data quality import on, its data access role the project role.
- **[Claude] The grants, from the trail**, 02:51:13 to 02:51:24Z: `CreateDatabase` of
  `glue_db_4zojr4rr6bmnww` by the provisioning role; its `BatchGrantPermissions` to `<acct>:IAMPrincipals`
  and `arn:aws:identitystore:::user/*`, each under `context.datazone.projectId=="4gqfau9xuo6e4w"`,
  `CREATE_TABLE`, `DESCRIBE` and `DROP` on the database and `ALTER`, `DELETE`, `DESCRIBE`, `DROP`,
  `INSERT` and `SELECT` on its tables; its three `GrantPermissions` to the manage-access role,
  grantable `DESCRIBE` and `CREATE_TABLE` on the database and grantable `DESCRIBE` and `SELECT` on its
  tables. Then the manage-access role's `CreateLakeFormationOptIn` for the conditioned `IAMPrincipals` on
  the database, **passing**, its first call allowed in Sandbox, and its `RevokePermissions` of `ALL` from
  `IAM_ALLOWED_PRINCIPALS`, *"InvalidInputException"*, nothing to revoke under empty defaults. Last, the
  provisioning role's `TagResource` of the database with the four `AmazonDataZone*` tags. Staging's 7.2
  pattern, call for call, without its refused `UntagResource`.
- **[Claude] Lake Formation after**: the same three administrators, empty create-defaults, `Parameters`
  4/`TRUE`, two registered locations. The administrators came back in another order, and three more reads
  gave two orders with no `PutDataLakeSettings` in the trail since 2026-10-15: the list is unordered.
- **[Claude] `./aws/catalog.py`**, 02:53:44 to 02:54:43Z: *"all checks passed"*. `CT-7` *"21 SMUS grants,
  all on project-owned objects"*, the seven new ones on `glue_db_4zojr4rr6bmnww` (the provisioning role's
  creator grant among them); `CT-8` *"all 10 carry context.datazone.projectId"*; `CT-4` *"all 5 carry
  publishOnImport false"*; `CT-5` and `CT-6` note what they noted at 02:40Z, the new source not yet run.
- **[Claude] `./aws/datalake.py`**, 02:54:43 to 02:56:01Z: *"wrote aws/output/datalake.txt (some calls FAILED
  - see section 14)"*, exit 1. Section 14 holds seven `sts get-caller-identity` calls of the Control Tower,
  deploy, dev-env, governance and scientist profiles, whose SSO sessions were not signed in. Every check
  passes or notes: `DL-13` in Sandbox the required seat and the two SMUS seats, `DL-14` the two projects'
  `dev/` registrations, `DL-5` and `DL-6` passing in Sandbox.
- **[Claude] What 2.0 leaves for step 2**: `test-experimentation`, 2.1's recommended consumer, holds the
  Glue subscription target 2.2 needs; `eighth-experimentation` holds `house-price` and its failed record,
  whose deletion is 2.7.
- **[Claude] Recorded and pushed** at 02:56:35Z: decision due 6 taken and 2.7 in the stage file;
  `AWS_STATE.md` (the environment in the SMUS row, `CT-7` at 21); `SMUS.md` (the template's `Retain`, the
  seat's first calls); `INT-23`; open question 24; `lessons.md` (the database the template keeps, and the
  administrators' unordered list); `waiting-on-the-user.md` lost decision due 6's row; `CLAUDE.md` and the
  indexes. The Stage 18 session's note gained the template's `Retain`: Staging's two `DataLake` databases
  stay unless its unwinding deletes them by name.

## 2026-10-20 — the stage's remaining steps re-read against the session

*Claude, the same session, at the user's request; no AWS call. The reading of `CT-6` is
`aws/catalog.py`'s code.*

- **[user] The request**: *"Confira se o PR #207 tem no log todo o andamento desta sessão. Revise o plano
  das etapas que faltam deste estágio do plano considerando o andamento desta sessão e faça as correções
  necessárias. Revise novamente o log em relação ao andamento desta sessão e suba as alterações no PR."*
- **[Claude] The stage file corrected**:
  - the AWS writes carry `[Claude⚡]`, as "Who executes each action" defines it: 2.0's deletion and
    creation, and 2.7;
  - section 0: 0.1 names the `DataLake` environment behind a portal database, 0.9 the Glue subscription
    target, 0.10 the manage-access role acting in Lake Formation and the template's `Retain`;
  - 2.0 keeps one reading: the new data source's first run, 2026-10-21 at 02:51 UTC. `CT-6` fails on a
    scheduled source whose completed runs all failed unless `FAILING_BY_EXCEPTION` names it, and only
    `EXC-11`'s `Tooling` source is named; the run lists the database as the project role, whose
    conditioned grants need `context.datazone.projectId` on that session, unmeasured;
  - 2.1: a new consumer project needs its own `DataLake` environment; 2.2: the two Sandbox roles that can
    write the grant, and whether the subscribed table lands in `glue_db_4zojr4rr6bmnww`;
  - 3.1 (a) and decision due 1: the manage-access role holds the IAM half of the grants since
    2026-10-20, and Sandbox's TBAC shares carry the grant option, so under (c) the lake stays out of the
    catalog because nothing publishes it or points a data source at its resource links, which `CT-7`
    reads;
  - 5.1 and decision due 3: a `DataLake` environment's source arrives with generation off; decision due
    6: its execution; 10.2: each database a clean-up deletes by name;
  - Cost: a data source run is ingestion, billed in compute units per completed job (`PRICING.md` §5),
    which corrects the line of 02:28Z that counted requests alone; `SMUS.md`'s `DataLake` row and
    `AWS_STATE.md` carry the same.
- **[Claude] The log re-read against the session**: the two writes marked `[Claude⚡]`; the first entry's
  heading and provenance corrected, the user's apply being part of it; the pull request, the records,
  the checks and the hand-over to the Stage 18 session added to both entries.

## 2026-10-26 — decision due 1 taken as (b), and the pilot written and planned

*Claude, in a session started from another session with the user's decision relayed; AWS read as the
infrastructure user with `InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`) and
`Sandbox Account 1` (`awsds-infra-sandbox-1`), reads and `terraform plan` alone, and one write the user
authorized in this session's chat: the release of a state lock this session's plan had left. Times UTC.*

- **[user] Decision due 1**, relayed: shape (b), as a pilot, for SageMaker Unified Studio's native flow,
  subscription and approval in the portal granting and DataZone fulfilling, with no Terraform apply per
  grant; one `internal` table, `curated.trades`, published by a project in `Data Governance` and
  subscribed by `eighth-experimentation`, read before anything widens. The complement, in the user's
  words: *"vamos priorizar a solução nativa do SMUS, mesmo que isso implique em não utilizar as LF-TAGS"*.
- **[Claude] The lake account before**, read before 19:00Z: no VPC (`describe-vpcs` `[]`); zero blueprint
  configurations; the Data Catalog resource policy *"Policy not found"*; Lake Formation's administrators
  the `InfrastructureAccess` seat alone, `Parameters` 4/`TRUE`, `AllowFullTableExternalDataAccess` `true`
  since 2026-10-23 (Stage 9 decision 13, so the brief's "unset" was a reading from before that date),
  both default lists empty; the RAM shares it owns all `LakeFormation-V4-*`. The first `glue` call failed
  on the laptop's proxy and passed with `NO_PROXY='*'`.
- **[Claude] The two templates**, read with signed `s3 cp` from the blueprints' `templateUrl` (an unsigned
  `curl` is refused for SigV4): `ToolingDefault-prod-20260918` takes `vpcId`, `subnets` and
  `availabilityZones` with no default, creates `ToolingSecurityGroup` in the VPC unless
  `vpcConnectionSecurityGroup` is passed, and Glue network connections while `enableGlueNetworkConnection`
  is `true`, neither of them a user parameter; the project role reads `vpcId` in two tags alone; and
  `LakeFormationResourceToRegisterProjectsS3Location` carries no `DeletionPolicy`.
  `DataLakeDefault-prod-20250618` imports `s3BucketPath-<project>-<scope>`, which only the same account's
  Tooling stack exports. So shape (b) needs a VPC in `Data Governance`, and a project deleted there calls
  `lakeformation:DeregisterResource`, which the Data OU's `DenyLakeDeletionAndDeregistration` denies to
  every principal.
- **[Claude] The code** (the stage's step 11.1): `data-governance/publishing/`, a new `[P]` slice at rank
  46 holding the VPC `10.70.0.0/16` through `vpc-v0.4.0` with `public_internet_route = false` and no
  peering, its flow-log role, and `sagemaker-prereqs-v0.8.0` with `Tooling` alone; `governance/`'s
  profile `lake-publishing` and its create grant to `sso-group-governance-managers`; `data/`'s two SMUS
  seats and the publisher's grant (`publishing.tf`); `backend.py`'s `LAKE_PUBLISHERS`, its `VPC_CIDRS` and
  `ZONE_IDS` rows and the `publishing` emission; `layers.py`'s rank and row. The instruments with it:
  `US-3` and `US-4` (`studio.py`), `CT-7` (`catalog.py`), the projects bucket out of `DL-1` and `DL-2` and
  `DL-13`'s reason in the lake (`datalake.py`), `NT-1` (`networking.py`), `egress.py`'s text.
- **[Claude] The plans**, as `awsds-infra-data`, saved under the session's scratchpad. The switch off:
  `publishing/` *"Plan: 44 to add, 0 to change, 0 to destroy."*, `governance/` and `data/` *"No changes."*
  The switch on in the working copy, then restored and the tfvars regenerated: `publishing/` *"Plan: 46 to
  add, 0 to change, 0 to destroy."*; `governance/` *"Plan: 2 to add, 0 to change, 0 to destroy."*, the
  profile with `experimentation`'s six Tooling overrides and `enableSpaces` `false` locked, and its
  grant; `data/` refused at plan, *"reading IAM Role (awsds-data-smus-manage-access): couldn't find
  resource"* and the same for the provisioning role, the refusal the lookups exist for before 11.2.
- **[Claude] A lock left by a plan.** The first switch-on run lost DNS mid-plan (*"dial tcp: lookup
  cloudcontrolapi.us-west-2.amazonaws.com: no such host"*) and could not release `governance/`'s lock:
  the object `data-governance/governance/terraform.tfstate.tflock` read `Operation` `OperationTypePlan`,
  created 19:04:26Z by this run, with the four other sessions on the laptop idle.
- **[user]** Asked whether to release it, against `CLAUDE.md`'s rule on `force-unlock`: *"Sim, libere"*.
- **[Claude⚡] The lock released** at 19:22Z, `terraform force-unlock -force` on that lock's id as
  `awsds-infra-data`, and the object read gone; both switch-on plans re-run after, leaving no lock on
  `governance/` or `data/`.
- **[Claude] The instruments on today's estate**, with the amended checks: `./aws/catalog.py` *"all checks
  passed"*; `./aws/studio.py`'s checks all pass, `US-3` *"no blueprint configured in the domain account"*
  and `US-4` the two contracted profiles, its exit 1 from the sign-in of profiles other than the
  infrastructure user's; `./aws/datalake.py` no failure, `DL-1` and `DL-2` on the five lake buckets,
  `DL-5`, `DL-6` and `DL-7` passing, `DL-13` the lake's `InfrastructureAccess` seat alone;
  `./aws/networking.py` no failure, with no `NT-1` row, Data Governance holding no VPC. Both exit 1 on
  the same unsigned profiles.
- **[Claude] Recorded**: the stage file (status, decision 1 taken, decisions 2 to 5, step 11, the
  verifications x to xiii, 3.3 and 7.2, the cost); D22 and D26 amended, and D22's index row;
  `GOVERNANCE.md` (§Grants' catalog road, §Access control, the accounts and catalogs tables, the
  development cycle); Stage 11 decision 12 re-read; `SMUS.md`; `NETWORK.md`; conventions §6;
  `AWS_STATE.md` section C; `TM-27`; the producer README; `terraform-live/README.md`; `ORGANIZATION.md`.

## 2026-10-26 — 11.2: `data-governance/publishing/` applied

*Claude, the same session; AWS as the infrastructure user with `InfrastructureAccess` in `Data Governance
Account` (`awsds-infra-data`). The apply is Claude's, on the user's word below; the four other sessions on
the laptop were told first. Times UTC.*

- **[user]** *"Autorizo o 11.2: apply de data-governance/publishing/ com LAKE_PUBLISHERS vazio, como
  infrastructure user, conta Data Governance, InfrastructureAccess (awsds-infra-data), aceitando a VPC
  10.70.0.0/16."*
- **[Claude] The other sessions told** before the apply, each message delivered to its inbox: "Pendências
  estágios 7-10" (busy), "Chat lateral", "Worktrees para apagar" and "CI/CD CLI remedy" (idle).
- **[Claude] The plan**, 20:05:10Z, with `LAKE_PUBLISHERS` empty and `blueprints_enabled = false` in the
  regenerated tfvars: *"Plan: 44 to add, 0 to change, 0 to destroy."*, saved.
- **[Claude⚡] The apply** of the saved plan, 20:05:22Z to 20:06:53Z: *"Apply complete! Resources: 44
  added, 0 changed, 0 destroyed."* The re-plan at 20:07:29Z: *"No changes."* `data/` at 20:10:46Z and
  `governance/` at 20:11:25Z re-plan *"No changes."*, and no lock is left on any of the three states.
- **[Claude] Read back**, 20:07 to 20:08Z: `vpc-01b526900ef0ef311`, `10.70.0.0/16`, named
  `awsds-data-vpc`, not default; six subnets, private `10.70.0.0/18` and `10.70.64.0/18`, isolated
  `10.70.128.0/20` and `10.70.144.0/20`, public `10.70.160.0/24` and `10.70.161.0/24`, in `usw2-az1` and
  `usw2-az2`, none mapping a public address; every route table carrying the S3 and DynamoDB prefix lists
  alone, no `0.0.0.0/0`; the internet gateway attached and unrouted; both gateway endpoints `available`;
  the flow log `ACTIVE`, `ALL` traffic, into `awsds-data-vpc-flow-logs`; zero peerings. The roles, created
  20:05:31Z: `awsds-data-smus-provisioning` trusting `datazone.amazonaws.com` and
  `cloudformation.amazonaws.com` under `aws:SourceAccount` this account, with
  `SageMakerStudioProjectProvisioningRolePolicy`; `awsds-data-smus-manage-access` trusting
  `datazone.amazonaws.com` the same way, with the SageMaker and Glue manage-access policies;
  `awsds-data-vpc-flow-logs` trusting `vpc-flow-logs.amazonaws.com`. The boundary
  `awsds-data-project-boundary` at `v1`; `alias/awsds-data-project` `Enabled`, customer-managed;
  `awsds-data-smus-projects` versioned, all four public-access blocks on, `aws:kms` with the Bucket Key;
  `/awsds/data/studio` and `awsds-data-vpc-flow-logs` at 30 days. Unchanged: Lake Formation's settings,
  the `InfrastructureAccess` seat alone with 4/`TRUE`, the full-table flag `true` and both default lists
  empty; zero blueprint configurations.
- **[Claude] `./aws/datalake.py`**, done 20:09:54Z: no failure; `DL-1` and `DL-2` on the five lake buckets,
  `awsds-data-smus-projects` left out; `DL-7` nine shares out; `DL-13` the lake's seat alone. Exit 1 on the
  unsigned profiles, as before.

## 2026-10-26 — 11.3: the switch, and `data/`, `publishing/` and `governance/` applied

*Claude, the same session; AWS as the infrastructure user with `InfrastructureAccess` in `Data Governance
Account` (`awsds-infra-data`), and the directory read through `awsds-infra-identity`. The three applies are
Claude's, on the user's word below; the four other sessions on the laptop were told first. Times UTC.*

- **[user]** *"Autorizo o 11.3: LAKE_PUBLISHERS = ["data-governance"] e os três applies na ordem data/,
  publishing/, governance/, como infrastructure user, conta Data Governance, InfrastructureAccess
  (awsds-infra-data)."*
- **[Claude] 11.2's last instruments**, which finished as this step began: `./aws/networking.py` at
  20:14:25Z, no failure, `NT-1` a note on `vpc-01b526900ef0ef311` (`10.70.0.0/16`, the pilot's), `NT-5`
  six VPCs with no overlap, `NT-7` its flow log present; `./aws/studio.py` at 20:16:48Z, before the
  configuration existed, `US-2` no SageMaker domain in Data Governance and `US-3` no configuration
  there; `./aws/egress.py` at 20:17:54Z, no failure, `EG-1` the organization condition on both new
  gateway endpoints and `EG-4` the AWS-owned bucket allow on the S3 one. Each exits 1 on the unsigned
  profiles alone.
- **[Claude] The other sessions told** before the first apply, each message delivered: "Pendências estágios
  7-10" and "CI/CD CLI remedy" (busy), "Chat lateral" and "Worktrees para apagar" (idle).
- **[Claude] The switch**: `LAKE_PUBLISHERS = ["data-governance"]` in `backend.py`, the three tfvars
  regenerated: `lake_publishing_enabled = true` for `data/` and `governance/`, `blueprints_enabled = true`
  for `publishing/`.
- **[Claude⚡] `data/`**. Lake Formation before, 20:15:41Z: the `InfrastructureAccess` seat alone,
  `Parameters` 4/`TRUE`, the flag `true`, both default lists empty. The plan, 20:16:04Z: *"Plan: 0 to add,
  1 to change, 0 to destroy."*, `aws_lakeformation_data_lake_settings.this` with `admins` gaining
  `awsds-data-smus-manage-access` and `awsds-data-smus-provisioning` and *"(8 unchanged attributes
  hidden)"*. The apply, 20:16:21Z to 20:16:33Z: *"Apply complete! Resources: 0 added, 1 changed, 0
  destroyed."* The re-plan at 20:16:54Z: *"No changes."* Lake Formation after: the three seats,
  `Parameters` 4/`TRUE`, the flag `true`, both default lists empty.
- **[Claude⚡] `publishing/`**. The plan, 20:17:23Z: *"Plan: 2 to add, 1 to change, 0 to destroy."*: the
  `Tooling` configuration, its `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant, and the project key's policy
  gaining `awsds-data-studio-domain-execution` in two statements and the project-role statements
  (`GrantKMSPermissionsForAllProjectRoles` and its `kms:CreateGrant` sibling). The apply, 20:17:37Z to
  20:18:17Z: *"Apply complete! Resources: 2 added, 1 changed, 0 destroyed."* The re-plan at 20:18:37Z:
  *"No changes."*
- **[Claude⚡] `governance/`**. The plan, 20:19:20Z: *"Plan: 2 to add, 0 to change, 0 to destroy."*, the
  profile and its grant, nothing of `experimentation` destroyed. The apply, 20:19:31Z to 20:20:04Z: *"Apply
  complete! Resources: 2 added, 0 changed, 0 destroyed."* The re-plan at 20:20:36Z: *"No changes."*
- **[Claude] Read back**, from 20:20:50Z: the `Tooling` configuration (blueprint `4k186sfh08eqxc`),
  created 20:18:00Z, `us-west-2`, the boundary `awsds-data-project-boundary`, the two roles, and the
  regional parameters `AZs`, `KmsKeyArn`, `S3Location`, `Subnets`, `VpcId`; its grant to `CONTRIBUTOR`
  projects of the root domain unit `bzq0cbh2gd0f4g`, child units excluded; three profiles `ENABLED`, the
  model governance one, `experimentation` and `lake-publishing` (`cc45618tw9f7yo`), the last with `Tooling`
  `ON_CREATE` at order 0 in this account and `us-west-2`, and the overrides `sagemakerDomainNetworkType`
  `VpcOnly`, `lifecycleManagement` `ENABLED`, `idleTimeoutInMinutes` 60 (editable),
  `maxIdleTimeoutInMinutes` 120, `maxEbsVolumeSize` 100, `enableTrustedIdentityPropagationPermissions`
  `false` and `enableSpaces` `false`; on the root unit, `CREATE_PROJECT_FROM_PROJECT_PROFILE` for
  `lake-publishing` to the group the directory names `sso-group-governance-managers`, and for
  `experimentation` to `sso-group-data-scientists`, as before.
- **[Claude] The trail**: one `PutDataLakeSettings` in the lake since 20:00Z, at 20:16:31Z, the apply's, by
  the infrastructure user's session. The project key's policy holds nine statements, as Staging's did at
  Stage 18 2.5.
- **[Claude] The instruments after the three applies**: `./aws/studio.py` at 20:23:10Z, no failure, `US-3`
  a note on `Tooling`, the pilot's, and `US-4` passing with `lake-publishing`, `US-2` no SageMaker domain
  in Data Governance; `./aws/datalake.py` at 20:24:36Z, no failure, `DL-5` 4/`TRUE` and `DL-6` passing in
  the lake, `DL-13` a note on its required seat and the two SMUS seats, declared; `./aws/catalog.py` at
  20:25:42Z, *"all checks passed"*, `CT-7` 21 SMUS grants, all on project-owned objects, `CT-8` and `CT-9`
  passing. `studio.py` and `datalake.py` exit 1 on the unsigned profiles alone.
- **[Claude] Recorded**: the switch row in `backend.py`; the stage file (status, 11.3 done); `AWS_STATE.md`
  (the lake's three administrators, section C's row); `SMUS.md`; `GOVERNANCE.md`; conventions §6; D22; the
  producer README; the hand-over note.

## 2026-10-26 — 11.4: `governed-lake` created by the Governance Manager, and what its environment wrote

*The user in the portal as the Governance Manager user; Claude read AWS as the infrastructure user with
`InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`), reads alone. Times UTC.*

- **[user] The project**, in the portal as the Governance Manager user: `governed-lake` from
  `lake-publishing`. Then: *"Criei o projeto. Mas não sei qual Data Governance InfrastructureAccess é para
  adicionar. Aparecem os nomes com códigos, então não consigo saber qual é."*
- **[Claude] Which role**: the domain's `IAM` user profiles mapped to their accounts by ARN. Data
  Governance's `InfrastructureAccess` is `AWSReservedSSO_InfrastructureAccess_ba1899ccb658ab35` (profile
  `9e7cfd86-4ddb-4ea1-b43f-04417861d609`); `…_59e5b26af457128d` is Sandbox's and `…_7edd72025c361e9b`
  Staging's, a residue of Stage 18.
- **[user]** *"Adicionei AWSReservedSSO_InfrastructureAccess_ba1899ccb658ab35 no projeto"*.
- **[Claude] The project**: `3j4l4xmvz7fggg`, `ACTIVE`, created 20:30:00Z by an `SSO` profile, the Governance
  Manager user's; its stack `DataZone-Env-52webn93119ouo` started 20:30:14Z and `CREATE_COMPLETE`; the
  environment `Tooling` `52webn93119ouo` `ACTIVE`. Members: the Governance Manager as `PROJECT_OWNER`;
  the project role's `IAM` profile and the session group of Data Governance's `InfrastructureAccess`
  (`ASSIGNED`, the user's addition) as `PROJECT_CONTRIBUTOR`.
- **[Claude] The stack**, thirteen resources as Staging's at Stage 18 3.3: `ToolingUserRole`
  (`datazone_usr_role_3j4l4xmvz7fggg_52webn93119ouo`), `BedrockServiceRole` and
  `BedrockLambdaExecutionRole`, all three under `awsds-data-project-boundary`; `ToolingSecurityGroup` and
  its ingress rule; `GlueNetworkConnection0` and `1`; two Athena workgroups; the log group; the schedule
  group; `LakeFormationResourceToRegisterProjectsS3Location`; the CDK metadata. Its parameters: the pilot's
  VPC and its two private subnets, `enableSpaces` `false`, `enableAthena` `true`,
  `enableS3AccessGrantsForTools` `true`, the boundary, the projects bucket. No SageMaker AI domain.
- **[Claude] Outside the stack**: the S3 Access Grants instance `default`, created 20:31:21Z by DataZone's
  environment deployer session, with one location, the project's prefix, under the project role;
  `AWSServiceRoleForAmazonAthena`, created 20:30:53Z; nine connections in the project, `project.iam` and
  `project.default_lakehouse` among them; no data source, as Staging's project had none; two subscription
  targets on the `Tooling` environment, for Bedrock models and for feature groups and model package groups,
  none for Glue tables.
- **[Claude] Lake Formation and Glue, from the trail** (20:29 to 20:45Z), every write the provisioning
  role's: `CreateConnection` twice at 20:30:34Z; `RegisterResource` of
  `awsds-data-smus-projects/dzd-d8yrvx1ko7im6o/3j4l4xmvz7fggg/dev/` under the project role at 20:30:53Z;
  `CreateDatabase` of `default` in the lake's catalog at 20:31:21Z, no location and no create-table
  default; `BatchGrantPermissions` at 20:31:22Z, `DESCRIBE` on `default` and `DATA_LOCATION_ACCESS` on the
  project's `dev/` to `IAMPrincipals` and `arn:aws:identitystore:::user/*`, each under
  `context.datazone.projectId=="3j4l4xmvz7fggg"`. The creator's `ALL` on `default` is the provisioning
  role's. No `PutDataLakeSettings` since 20:17Z: with both seats declared, the provisioning wrote no
  settings. Neither seat granted anything on `raw`, `curated` or `dropbox`.
- **[Claude] The settings and the plan after**, 20:34Z: Lake Formation unchanged, the three seats,
  `Parameters` 4/`TRUE`, the flag `true`, both default lists and the read-only administrators empty;
  `data/` re-plans *"No changes."*. Verification x is answered: the first environment changed no setting
  `data/` declares and granted nothing on the lake.

## 2026-10-26 — 11.5: the publisher's grant applied

*Claude, the same session; AWS as the infrastructure user with `InfrastructureAccess` in `Data Governance
Account` (`awsds-infra-data`). The apply is Claude's, on the user's word below; the four other sessions on
the laptop were told first. Times UTC.*

- **[user]** *"Autorizo o 11.5: apply de data-governance/data/ com o grant do publicador (DESCRIBE em
  curated; DESCRIBE e SELECT com grant option em trades) ao papel do governed-lake, como infrastructure
  user, conta Data Governance, InfrastructureAccess (awsds-infra-data)."*
- **[Claude] The other sessions told**, each message delivered: "Pendências estágios 7-10", "Chat lateral"
  and "Worktrees para apagar" (idle), "CI/CD CLI remedy" (busy).
- **[Claude] Before**, 21:04:53Z: Lake Formation's three seats, `Parameters` 4/`TRUE`, the flag `true`,
  both default lists empty. `lake_publisher_role` defaults to
  `datazone_usr_role_3j4l4xmvz7fggg_52webn93119ouo`, read at 11.4; the plan, 21:05:23Z: *"Plan: 2 to add, 0
  to change, 0 to destroy."*, `publisher_database[0]` and `publisher_tables["trades"]`, the preconditions
  passing (the switch set, the role under `awsds-data-project-boundary`).
- **[Claude⚡] The apply**, 21:05:34Z to 21:06:10Z: *"Apply complete! Resources: 2 added, 0 changed, 0
  destroyed."* The re-plan at 21:06:36Z: *"No changes."*
- **[Claude] Read back**: `list-permissions` refuses a principal with no resource (*"Resource is mandatory
  if Principal is set in the input"*), so each resource was read and filtered to the role: `DESCRIBE` on
  `curated`, no grant option; `DESCRIBE` and `SELECT` on `curated.trades`, each with the grant option.
  Lake Formation at 21:06:49Z: three administrators, `Parameters` 4/`TRUE`, both default lists empty.
- **[Claude] The instruments**: `./aws/datalake.py` at 21:08:23Z, no failure, `DL-5`, `DL-6` and `DL-7`
  passing and `DL-13` noting the two declared seats; `./aws/catalog.py` at 21:09:31Z, *"all checks
  passed"*, `CT-7` a note naming the catalog road's three grants, the publisher role's on `curated` and
  on `curated.trades`, and `CT-8` twelve `IAMPrincipals` grants, all conditioned on a project (ten before
  `governed-lake`). `datalake.py` exits 1 on the unsigned profiles alone.
- **[Claude] Recorded**: the stage file (11.5 done), the grant register's two rows in `AWS_STATE.md`, the
  producer README.

## 2026-10-26 — 11.6: `trades` published from `governed-lake`

*The user in the portal as the Governance Manager user; Claude read AWS as the infrastructure user with
`InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`), a contributor of `governed-lake`
since 11.4, and in `Sandbox Account 1` (`awsds-infra-sandbox-1`), reads alone. Times UTC.*

- **[user] The step's menu was not there**: *"Entendi que é no SMUS, certo? Não encontrei menu "data
  sources" no SMUS."*
- **[Claude] The step corrected** to the path the portal offered on 2026-09-13 (this log's first sitting):
  *Data → Catalogs → AwsDataCatalog → `curated` → tables → `trades` → Publish to Catalog*, an act that
  creates its own data source with business-name generation on.
- **[user]** *"Executei estas etapas no portal"*, the path above, as the Governance Manager user.
- **[Claude] The trail**, every write as `awsds-data-studio-domain-execution` in the session
  `user-e8a1f320-…`, the Governance Manager's DataZone profile: `CreateDataSource` at 21:17:26Z,
  `CreateAsset` at 21:17:28Z, `CreateListingChangeSet` `PUBLISH` at 21:17:29Z; then two `CreateLineageNode`
  by `datazone.amazonaws.com` at 21:17:32Z. No `GrantPermissions`, `BatchGrantPermissions`,
  `RevokePermissions`, `RegisterResource`, `PutDataLakeSettings`, `CreateTable` or `UpdateTable` in the
  account from 21:15Z, read at 21:20:16Z with the creation events already delivered.
- **[Claude] The data source**: `aus07vzuom8ntc`, named after the account's catalog and `curated`, type
  `GLUE`, `READY`, over `curated` with `INCLUDE *`, `publishOnImport` false,
  `enableBusinessNameGeneration` true, the project role as its data access role, no schedule, no run.
- **[Claude] The asset and its listing**: `c9joopl3avwd1s`, `trades`, `amazon.datazone.GlueTableAssetType`,
  revision 1, external identifier the table's ARN suffixed with the project id; its forms `GlueTableForm`,
  `DataSourceReferenceForm`, `SubscriptionTermsForm` and `CommonDetails`, with `lakeFormationDetails`
  empty and nothing naming `classification` or an LF-Tag, though the table carries
  `classification=internal` (verification vi's lake half: the catalog shows no LF-Tag). The listing
  `b3bagfgnvev3tc` is `ACTIVE`, and Sandbox's `search-listings` finds it, owned by `3j4l4xmvz7fggg`.
- **[Claude] Lake Formation**, at 21:18:38Z, every grant on `curated`, on its table wildcard, on `trades`
  and on `sample_trades`: the publisher's three of 11.5, the Governance Manager's `DESCRIBE`s,
  `InfrastructureAccess`'s, the maintenance role's and Production's share, and nothing new. The source's
  creation wrote no grant (verification xi), as Sandbox's publish of 2026-09-13 wrote none.
- **[Claude] `./aws/catalog.py`** at 21:22:13Z, *"all checks passed"*: `CT-3` five access acts across nine
  listings; `CT-4` all five sources with `publishOnImport` false; `CT-5` noting two sources that generate
  business names, `mydatabase`'s and `curated`'s; `CT-7` the catalog road's three grants alone.

## 2026-10-26 — 11.7: `eighth-experimentation`'s `DataLake` environment

*Claude, the same session; AWS as the infrastructure user with `InfrastructureAccess` in `Sandbox Account 1`
(`awsds-infra-sandbox-1`), a contributor of `eighth-experimentation` since 2026-10-15. The write is Claude's,
on the user's word below; the five other sessions on the laptop were told first, the warehouse sitting's
message delivered into its running turn. Times UTC.*

- **[user]** *"Autorizo o 11.7: create-environment do DataLake no eighth-experimentation, como
  infrastructure user, conta Sandbox Account 1, InfrastructureAccess (awsds-infra-sandbox-1), mantendo o
  registro falho 4lrapnc3syxd74."*
- **[Claude] Before**, 21:25:00Z: the project's environments `Tooling` `ACTIVE`, `ml-demo-mlflow` `ACTIVE`
  and `4lrapnc3syxd74` `CREATE_FAILED`, the last on the `DataLake` configuration
  `40631117-4a84-42b1-b2dc-c2deef6c3d52`, which confirms the id (`GetProjectProfile` from Sandbox is refused,
  *"no resource-based policy allows the datazone:GetProjectProfile action"*); Lake Formation's three seats,
  `Parameters` 4/`TRUE`, both default lists empty; the Glue databases `curated`, `default`,
  `glue_db_4zojr4rr6bmnww`, `mydatabase` and `raw`, `mydatabase` holding `house-price`.
- **[Claude⚡] The create**, 21:25:23Z: `create-environment` with that configuration, blueprint
  `d8w7c3fmbsz5cg`, name `eighth-experimentation-lakehouse`; `blerpkhn9nj7o0` `CREATING` at 21:25:24Z and
  `ACTIVE` at 21:26:00Z, `lastDeployment` `SUCCESSFUL`. DataZone took a second environment from one
  configuration beside the failed record, so 2.7 did not have to come first.
- **[Claude] What it holds**: the database `glue_db_blerpkhn9nj7o0` under the project's
  `dev/data/catalogs/`, no create-table default; the stack `DataZone-Env-blerpkhn9nj7o0`; the subscription
  target `eighth-experimentation-lakehouse-default-target` (`3qjec3ymbu5p5c`) for `GlueTableAssetType` and
  `GlueViewAssetType`, its `manageAccessRole` the project role and its authorized principal
  `abac:CURRENT_PROJECT`; a Glue data source over the database, `5w1ic2yqcs5uog`, `READY`, daily
  `cron(25 21 * * ? *)`, the minute of its creation.
- **[Claude] The writes, from Sandbox's trail**: `CreateDatabase` at 21:25:41Z, two `BatchGrantPermissions`
  at 21:25:49Z and three `GrantPermissions` at 21:25:50Z, all the provisioning role's; the manage-access
  role's `CreateLakeFormationOptIn` at 21:25:50Z, passing, and its `RevokePermissions` from
  `IAM_ALLOWED_PRINCIPALS` at 21:25:51Z, *"InvalidInputException"*, nothing to revoke; the provisioning
  role's `TagResource` at 21:25:52Z. 2.0's pattern, call for call. On the database: `IAMPrincipals` with
  `CREATE_TABLE`, `DESCRIBE` and `DROP` under `eighth-experimentation`'s condition, the provisioning role's
  creator `ALL`, and the manage-access role's `CREATE_TABLE` and `DESCRIBE`, `DESCRIBE` grantable.
- **[Claude] After**: `mydatabase` still holds `house-price`; Lake Formation's settings unchanged.

## 2026-10-26 — 11.8 and 11.9: the subscription, its approval, and what the fulfilment wrote

*The user in the portal as the Data Scientist User and as the Governance Manager user; Claude read AWS as the
infrastructure user with `InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`) and in
`Sandbox Account 1` (`awsds-infra-sandbox-1`), contributor of both projects, reads and `terraform plan`
alone. Times UTC.*

- **[user]** *"Pedi a assinatura da trades como Data Scientist User no eighth-experimentation e aprovei como
  Governance Manager no governed-lake. Leia o 11.8 e o 11.9."*
- **[Claude] The request and its approval**: `blqgeezyxnosnk`, created 21:34:55Z by an `SSO` profile, the Data
  Scientist User's, for `eighth-experimentation`, reason *"test"*; `ACCEPTED` at 21:36:15Z, its reviewer the
  Governance Manager's profile. The subscription `6ubv3kbnjqjogg` `APPROVED`; its grant `d2zjuni9kjonio` to
  the target `3qjec3ymbu5p5c` `IN_PROGRESS` from 21:36:17Z and `COMPLETED`, the asset `GRANTED`, at
  21:37:18Z, 63 s after the approval.
- **[Claude] Verification vii, from the trail**: `CreateSubscriptionRequest` at 21:34:55Z and
  `AcceptSubscriptionRequest` at 21:36:15Z, both as `awsds-data-studio-domain-execution`, in sessions named
  after the person, `user-28f1b390-…` and `user-e8a1f320-…`. The approval ran as the domain execution role
  under DataZone's ownership check, and `GovernanceManagerAccess` made no call.
- **[Claude] The fulfilment in Data Governance**, the publishing role
  `datazone_usr_role_3j4l4xmvz7fggg_52webn93119ouo` in `AWSDataZone-Subscriptions` sessions with no source
  identity: `BatchGrantPermissions` and `ram:CreateResourceShare` at 21:36:50Z, then four
  `glue:PutResourcePolicy`, 21:36:50Z to 21:36:51Z, on `database/*` (twice), `table/*/*` and `catalog`,
  each with `enableHybrid` `TRUE`; nothing refused.
  - The grant: `SELECT` on `curated.trades` to Sandbox's `IAMPrincipals` under
    `context.datazone.projectId=="avhvbqn37ty7m8"`, no grant option.
  - The share: `LakeFormation-V5-ZKUYXYESG4`, created 21:36:49Z, `allowExternalPrincipals` false, resources
    the lake's `catalog`, `database/*` and `table/*/*`, its one principal Sandbox's account, three
    permissions; `ACTIVE` among Sandbox's received shares, no invitation pending.
  - The policies are per resource, not the account's: `glue get-resource-policy` still answers *"Policy not
    found"*, and `glue get-resource-policies` lists them. The new ones grant Sandbox's account root the
    Glue table and partition actions, reads and writes, on `catalog`, `database/*` and `table/*/*` under
    `aws:PrincipalOrgID`, and restate `AWSRAMPermissionLFTag…` statements for the three consumer accounts
    under `glue:EvaluatedByLakeFormationTags`. Per-resource policies already stood on `database/curated` and
    `table/curated/*` since 2026-10-22, from Production's named share. Lake Formation still gates every
    write: no Sandbox principal holds `ALTER` or `DROP` on a lake table.
- **[Claude] The fulfilment in Sandbox**, `eighth-experimentation`'s role in an `AWSDataZone-Subscriptions`
  session with no source identity, at 21:37:09Z: `CreateTable` of the resource link `trades` in
  `glue_db_blerpkhn9nj7o0`, targeting the lake's `curated.trades`, and `BatchGrantPermissions`, `DESCRIBE`
  on it to `IAMPrincipals` under the project's condition; the creator holds `ALL`, `DESCRIBE` and `DROP`,
  grantable. Glue reports the link's `CreateTime` as the target table's, 2026-10-22.
- **[Claude] The slices and the instruments**: `data/` re-plans *"No changes."* at 21:40:42Z, DataZone's
  grant, share and policies being no declared resource; `./aws/catalog.py` at 21:42:11Z, *"all checks
  passed"*, `CT-7` naming the catalog road's grants, the publisher's three and the fulfilment's `SELECT`,
  `CT-8` seventeen conditioned `IAMPrincipals` grants, `CT-3` seven access acts across nine listings;
  `./aws/datalake.py` at 21:43:36Z, no failure, `DL-5` 4/`TRUE`, `DL-7` ten shares out, `DL-13` the two
  declared seats.
- **[Claude] The warehouse sitting told** at 21:40Z that the subscription had run, with its times: it had
  asked the user to hold it until its 9.7 read after the re-grant.

## 2026-10-26 — 11.10: `eighth-experimentation` reads `curated.trades` through the subscription

*The user in the portal as the Data Scientist User; Claude read AWS as the infrastructure user with
`InfrastructureAccess` in `Sandbox Account 1` (`awsds-infra-sandbox-1`) and `Data Governance Account`
(`awsds-infra-data`), reads alone. Times UTC.*

- **[user]** *"A consulta rodou com sucesso quando selecionei Athena (SQL) como compute"*, in
  `eighth-experimentation`'s query editor, with no space.
- **[Claude] The query**: `f71c904f-7fa4-42f6-9526-413c8b7a4074` in `workgroup-avhvbqn37ty7m8-5hkjdsy3umpi1c`,
  *"SELECT * FROM "glue_db_blerpkhn9nj7o0"."trades" LIMIT 10"*, `SUCCEEDED`, submitted 21:47:19Z, 535 bytes
  scanned, 1,550 ms in the engine, Athena engine version 3.
- **[Claude] Sandbox's trail**: at 21:47:13Z an `ExecuteQuery` as `awsds-sandbox-warehouse-access-avhvbqn37ty7m8`,
  the project's Redshift connection, the editor's first compute; at 21:47:19Z `ExecuteQuery` and, invoked by
  `sqlworkbench.amazonaws.com`, `StartQueryExecution`, both as the project role
  `datazone_usr_role_avhvbqn37ty7m8_5hkjdsy3umpi1c` with the Data Scientist User's profile as source
  identity; at 21:47:20Z `lakeformation:GetDataAccess` for `SELECT`, invoked by `athena.amazonaws.com` on the
  resource link `glue_db_blerpkhn9nj7o0/trades` and by `glue.amazonaws.com` on the lake's `curated/trades`.
  No error.
- **[Claude] Data Governance's trail**: the same vend at 21:47:20Z, `GetDataAccess` for `SELECT` on
  `curated/trades` by `AWSAccount`, invoked by `glue.amazonaws.com`, the cross-account form Stage 18 7.2
  read. Verification xiii is answered: a Sandbox project reads a lake table through the catalog road, its
  project role holding no TBAC grant.

## 2026-10-26 — 11.6's follow-up: the data source's generation off, its filter on `trades`

*Claude, the same session; AWS as the infrastructure user with `InfrastructureAccess` in `Data Governance
Account` (`awsds-infra-data`), a contributor of `governed-lake`. The write is Claude's, on the user's word
below; the five other sessions on the laptop were told first. Times UTC.*

- **[user]** *"Autorizo o update-data-source da fonte aus07vzuom8ntc no governed-lake: geração de nomes por
  IA desligada e filtro restrito a trades, como infrastructure user, conta Data Governance,
  InfrastructureAccess (awsds-infra-data)."*
- **[Claude] Before**, 21:53:17Z, saved whole: `READY`, `enableBusinessNameGeneration` true,
  `publishOnImport` false, `enableSetting` `ENABLED`, no schedule, the connection `3gsa696gljypzk`, and a
  `glueRunConfiguration` of `curated` with `INCLUDE *`, the project role as data access role and the
  account's catalog.
- **[Claude⚡] The update**, its configuration built from the saved one with the filter alone changed: the
  first call, 21:53:31Z, refused, *"For Glue dataSources that use Connection, dataAccessRole must be
  null"*, nothing changed; the second, 21:53:45Z, without the role, `UPDATING`, then `READY` by 21:53:55Z.
  The trail holds the two calls as `InfrastructureAccess` and a third `UpdateDataSource` at 21:53:46Z with
  no session issuer, and no Lake Formation call.
- **[Claude] After**, diffed against the saved source: two fields moved, the filter to `INCLUDE trades` and
  `enableBusinessNameGeneration` to false; the data access role, read from the connection, and every other
  field as before. No run; the asset `trades` still `ACTIVE`. `./aws/catalog.py` at 21:55:40Z, *"all checks
  passed"*: `CT-5` notes `mydatabase`'s source alone, `CT-4` six sources with `publishOnImport` false.

## 2026-10-27 — decisions due 2 to 5 taken, the catalog road's checks written, and 11.11

*Claude, in a session started from another session; the four decisions are the user's, answered in this
session's chat. AWS read as the infrastructure user with `InfrastructureAccess` in `Data Governance
Account` (`awsds-infra-data`) and `Sandbox Account 1` (`awsds-infra-sandbox-1`): reads,
`iam simulate-principal-policy` and `terraform plan` alone, nothing applied and nothing written in AWS.
Times UTC.*

- **[Claude] Decision 5's input, the statement behind the fulfilment's calls.** `governed-lake`'s role
  `datazone_usr_role_3j4l4xmvz7fggg_52webn93119ouo` carries `awsds-data-project-boundary`, no inline
  policy and three AWS-managed ones: `SageMakerStudioProjectUserRolePolicy` (v75),
  `SageMakerStudioProjectRoleMachineLearningPolicy` (v45) and
  `SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy`. Its trust names `datazone.amazonaws.com` and
  `auth.datazone.amazonaws.com`, fourteen service principals under `aws:SourceAccount`, the Redshift pair
  and the role `awsds-data-smus-provisioning`. In v75: `LFResourceSharingPermissions` allows
  `lakeformation:BatchGrantPermissions`, `BatchRevokePermissions`, `ListPermissions`, `DescribeResource`
  and the data cells filter actions on `*`, with no condition; `XAcctLFCreate` allows
  `ram:CreateResourceShare` with `aws:CalledVia` `lakeformation.amazonaws.com` for the Glue resource
  types; `XAcctRAMGlue` allows `glue:PutResourcePolicy` and `DeleteResourcePolicy` on the catalog,
  databases and tables with `aws:CalledVia` `ram.amazonaws.com`. The simulator, with
  `aws:RequestedRegion=us-west-2` and no other key, reads `BatchGrantPermissions` and
  `BatchRevokePermissions` allowed by v75, `GrantPermissions`, `RevokePermissions`, `PutDataLakeSettings`,
  `glue:PutResourcePolicy`, `CreateSubscriptionGrant` and `AcceptSubscriptionRequest` an implicit deny on
  `*`, and gives `ram:CreateResourceShare` to v45's S3 Access Grants statement, whose `IfExists`
  condition passes with the key absent: the simulator's attribution, not the call's. So the one decisive
  allow is the unconditioned `BatchGrantPermissions`, bounded by what Lake Formation lets the role
  regrant: `DESCRIBE` and `SELECT` on `curated.trades`.
- **[Claude] The classifications, read live** with `get-resource-lf-tags --show-assigned-lf-tags`:
  `curated.trades` `internal` on the table, nothing on a column, `layer=curated` on the database;
  `curated.sample_trades` `internal` on the table and `restricted` on `counterparty`. DataZone fulfils by
  name and reads no LF-Tag, so a subscription to `sample_trades` would hand over `counterparty` whole.
- **[Claude] AWS's page on approval with filters** (SageMaker Unified Studio, *Grant access with
  filters*): a subscription to a Glue table approved with row or column filters is fulfilled as one Lake
  Formation data cells filter, the union of the filters, and `SELECT` granted on it. Never run here.
- **[Claude] The road's records.** The subscription `6ubv3kbnjqjogg` `APPROVED`, its `createdBy` the
  Governance Manager's profile; its request `blqgeezyxnosnk` `ACCEPTED`, requested by the Data Scientist
  User's profile and reviewed by the Governance Manager's, reason *"test"*; the grant `d2zjuni9kjonio`
  `COMPLETED`, the asset `GRANTED`. The listing `b3bagfgnvev3tc` at revision 2 carries `approvalRequired`
  `YES` in its `SubscriptionTermsForm`, and in its `DataSourceReferenceForm` the source's configuration as
  published, generation `true`, while the source itself reads `false`. `governed-lake`'s members: the
  Governance Manager's `SSO` profile as owner; the project role's `IAM` profile and the group of Data
  Governance's `InfrastructureAccess` as contributors.
- **[Claude] `./aws/catalog.py` before**: *"all checks passed"*; `CT-7` noting the four grants of the
  road, `CT-5` `mydatabase`'s source. `CT-7` took every grant on a published table as the road's, whatever
  its principal, and matched none to a subscription.
- **[Claude] The four decisions put to the user**, each with the stage file's recommendation and the
  readings above.
- **[user]** Decision 2: *"Por leitura; fora (Recomendado)"*. Decision 3: *"Off nas fontes do lake
  (Recomendado)"*. Decision 4: *"Nunca, como permanente (Recomendado)"*. Decision 5: *"Proibido; detecção
  (Recomendado)"*.
- **[Claude] The code.** `./aws/catalog.py`: `CT-5` fails on a source over a lake database that generates
  business names; `CT-10` judges every grant on a published lake table, whatever its principal, against
  `publishing.tf`'s declared read, the administrator's and creator's, and the approved subscriptions with
  a completed grant; `CT-11` reads each subscription to a lake listing against its request, the owning
  project's owner and members, and the listing's `approvalRequired`; `CT-12` reads the published list and
  each table's classification, table and columns; a data cells filter is read as a grant on its table;
  source names are masked, `CT-5`'s detail having carried an account id in one since 11.6; section 6
  prints the road. The new classifiers ran against fabricated grants and records, 34 cases, each as
  expected; `ruff` clean. `data/publishing.tf`: a precondition on `publisher_tables` over the declared
  classifications of each lake table.
- **[Claude] The plans**, `data/` as `awsds-infra-data`: *"No changes. Your infrastructure matches the
  configuration."* at 03:33:45Z. With `sample_trades` added to `published_tables` in the working copy, at
  03:34:15Z: *"Error: Resource precondition failed"*, *"curated.sample_trades is not public or internal on
  the table and on every column, or declares no classification here: 6f decision 2 keeps restricted and
  personal data off the catalog road."*; the file restored.
- **[Claude] `./aws/catalog.py` after**, 03:38:30Z: *"all checks passed"*. `CT-5` one source over the
  lake, generation off; `CT-10` five grants on `curated.trades`, the publisher's two, the
  administrator's two and the fulfilment; `CT-11` one listing requiring approval and one approved
  subscription, a project's request approved by the owner; `CT-12` `curated.trades` `internal`, no column
  outside `public` or `internal`. No account id in the report.
- **[Claude] 11.11, what DataZone wrote, read before anything widens**: at 03:38:55Z the share
  `LakeFormation-V5-ZKUYXYESG4` `ACTIVE`, not open to external principals, its one principal Sandbox's
  account, its resources the lake's `catalog`, `database/*` and `table/*/*`; `glue get-resource-policies`
  five per-resource policies, the three of 11.9 and Production's two on `curated` of 2026-10-22;
  `glue get-resource-policy` *"Policy not found"*. `TM-27` read against the measurement.
- **[Claude] Recorded**: the stage file (status, 11.11, decisions due 2 to 5 and their pointers);
  `AWS_STATE.md`'s grant register (the fulfilment as a class, the share and the catalog policies as
  DataZone's rows); `GOVERNANCE.md` §Grants' catalog road; `TM-27`; the producer README; `SMUS.md`'s
  catalog section; Stage 11 decision 12's input; the waiting list; `aws/INDEX.md`; `REFERENCES.md`.

## 2026-11-14 — `house-price`'s listing kept without approval; step 2's approval moot

No AWS write of Claude's. Claude's hand, in Stage 19's session, where the act and its readings are
logged ([`log-stage-19-smus-native-data-product.md`](log-stage-19-smus-native-data-product.md),
2026-11-14, `EXC-24`).

- **[user] The republication**: the owner added the form `classification` (`public`) to `house-price`
  and republished it, which turned its subscription terms from `approvalRequired` `YES` to `NO`, in the
  asset revision the portal wrote before the publication (listing `cetyru4cvy1bio`, revision 4).
- **[user] Kept so**, verbatim: *"Manter sem aprovação"*, the other answer offered being to republish with
  the approval required.
- **[Claude] Written**: steps 2.2 and 4.3's notes (a request to `house-price` is accepted at creation
  whoever makes it; an approval is read on a listing that requires one), and the waiting list's row on
  step 2's portal acts.

## 2026-11-22 — 11.12's residue accepted, and 2.1's consumer named

*Claude in a session the orchestrating session started for 6f's two items, reading AWS as the
infrastructure user with `InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`) and
`Sandbox Account 1` (`awsds-infra-sandbox-1`), reads alone; the user answered in the chat. Times UTC.*

- **[Claude] The residue's options**, put to the user before any write: accept the `dev/` registration the
  Data OU keeps at 11.12 step 4, or amend `DenyLakeDeletionAndDeregistration` for that sitting (battery
  phase 4b). Lake Formation's authorization reference, read for it (`REFERENCES.md`), defines no resource
  type and one condition key, `lakeformation:EnabledOnlyForMetaDataAccess`, and `DeregisterResource` takes
  neither. A carve-out could therefore name a principal and never a location, and that principal could
  deregister `raw` and `curated` too. After step 4 the project role is gone and after step 6 the bucket is
  empty, so the registration vends nothing. An amendment costs two `identity/org-policies` applies and
  battery 4b.
- **[user] The residue**, verbatim: *"Aceitar como resíduo (Recomendado)"*. No SCP was written.
- **[user] The consumer**, verbatim: *"test-experimentation (Recomendado)"*, the other answer offered being
  a new project from `experimentation`. No project was created.
- **[Claude] `mydatabase` in `test-experimentation`**, read while preparing 2.1: the environment
  `60j5234reuos9c`, created 2026-11-09 19:53:53Z by the Data Scientist User, read `VALIDATION_FAILED` 11 s
  later, *"Failed to validate environment 60j5234reuos9c: Glue database with name mydatabase already
  exists"*, `provisionedResources` null, its record left in the project (`SUP-184`, decision 6's note).
- **[Claude] Written**: 11.12 step 4's sentence, decision 6's note, `REFERENCES.md`'s line, and the
  waiting list's residue row removed.

## 2026-11-22 — 2.2 and 4.3: `house-price` subscribed inside Sandbox, `curated.trades` approved by the Governance Manager

*The user in the portal as the Data Scientist User, in a new tab of the day-2 browser profile, and as the
Governance Manager user, in a separate profile; Claude read AWS as the infrastructure user with
`InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`) and `Sandbox Account 1`
(`awsds-infra-sandbox-1`), reads alone. Times UTC.*

- **[Claude] The day-2 session** (`n9-dia2`) told before the acts and again after the reads; its browser
  stayed on one tab of `eighth-experimentation`.
- **[user]**, verbatim: *"Fiz os passos. O SELECT pelo governance manager no governed-lake falhou. O comando
  foi `SELECT * FROM curated.trades LIMIT 1;` utilizando `Athena (SQL)`. A mensagem de erro foi:"*

  ```text
  You are not authorized to perform: athena:StartQueryExecution on the resource. After your AWS administrator or you have updated your permissions, please try again. (Service: Athena, Status Code: 400, Request ID: e491b005-8891-4c79-a65b-397f347847a7) (SDK Attempt Count: 1)
  ```

- **[Claude] 2.2, the request and the subscription**: `3m9tub99v1uj68` on `house-price`
  (`cetyru4cvy1bio`), created and `ACCEPTED` at 02:18:34.984Z by the Data Scientist User for
  `test-experimentation`, reason *"access"*, no reviewer; the subscription `6exx6qof1bqads` `APPROVED` at
  the same instant.
- **[Claude] 2.2, the fulfilment**, in Sandbox, every call in an `AWSDataZone-Subscriptions` session with no
  source identity:
  - 02:19:07Z, `eighth-experimentation`'s role, the owner's: `BatchGrantPermissions`, `SELECT` on
    `mydatabase.house-price` to Sandbox's `IAMPrincipals` under
    `context.datazone.projectId=="4gqfau9xuo6e4w"`, no grant option.
  - 02:19:18Z, `test-experimentation`'s role: `CreateTable` of the link `house-price` in
    `glue_db_4zojr4rr6bmnww`, targeting `mydatabase.house-price`, and `BatchGrantPermissions`, `DESCRIBE` on
    it to `IAMPrincipals` and to `arn:aws:identitystore:::user/*` under the same condition.
  - The grant `c63tep9telqz68` to the target `ai0iw2p6vlxw5s`, created 02:18:37Z, read `COMPLETED` with the
    asset `GRANTED` at 02:19:28Z, 54 s after the request. The manage-access role made no call and no grant
    names a role: verification i in one account.
- **[Claude] 4.3, the request and its approval**: `3tir3xqbyeuids` on `trades` (`b3bagfgnvev3tc`), created
  02:19:05Z by the Data Scientist User for `test-experimentation`, reason *"subcribe"*; `ACCEPTED` at
  02:20:33Z, its reviewer the Governance Manager's profile. `AcceptSubscriptionRequest` ran as
  `awsds-data-studio-domain-execution` in the session `user-e8a1f320-…`, and `GovernanceManagerAccess` made
  no call (vii). The subscription `cjk51sow90f4wg` `APPROVED`.
- **[Claude] 4.3, the fulfilment**: in Data Governance at 02:20:38Z, `governed-lake`'s role made one
  `BatchGrantPermissions`, `SELECT` on `curated.trades` to Sandbox's `IAMPrincipals` under
  `context.datazone.projectId=="4gqfau9xuo6e4w"`, the entry carrying `CROSS_ACCOUNT_VERSION` `5`, and no
  RAM or Glue policy call. Between the snapshots of 01:59:37Z and 02:22:50Z the share
  `LakeFormation-V5-ZKUYXYESG4` kept its update time of 2026-10-26 21:36:49Z, and the five per-resource
  policies their hashes and update times. In Sandbox, `test-experimentation`'s role created the link
  `trades` in `glue_db_4zojr4rr6bmnww` at 02:20:48Z and its `DESCRIBE` grants at 02:20:49Z. The grant
  `bpw1y925dbfa4w`, created 02:20:35Z, read `COMPLETED` at 02:20:49Z, 16 s after the approval against 63 s
  for the first subscription (`SUP-195`).
- **[Claude] The lineage both fulfilments wrote**, `datazone.amazonaws.com` in Data Governance's trail. At
  02:19:34Z: a new `DatasetLineageNodeType` node `4xeji7wlcovwnk` for the `house-price` link's Glue ARN, its
  version dated 02:19:28Z, and a version of the listing's node `58w6xmloxbpvkg`
  (`amazon.datazone.listing/cetyru4cvy1bio`). At 02:21:03Z: versions dated 02:20:49Z of the `trades` link's
  node `3juvtmem73n1g0`, which dates from Stage 18 7.2's link of 2026-10-22, and of `5vrx7y3x3blg5s`. The
  `trades` node now lists two upstreams, the lake listing's node and that of Staging's listing
  `bx8v3rafykv3ww`, which `get-listing` answers `ResourceNotFoundException` (`SUP-415`).
- **[Claude] The Governance Manager's query**, Data Governance's trail, as `governed-lake`'s role with that
  user's profile as source identity: `GetDatabases` and `GetTables` at 02:21:40-41Z, `athena:GetWorkGroup`
  on `workgroup-3j4l4xmvz7fggg-52webn93119ouo` at 02:21:43Z answered, and `StartQueryExecution` at 02:21:46Z
  and 02:21:56Z, each `AccessDenied` in the wording above, which names no policy (`SUP-118`). The Data OU's
  `DenyUserCompute` denies `athena:StartQueryExecution` on `*` with no condition. The simulator as that
  role, with the Region and the role's tags in the context, read `explicitDeny` and
  `AllowedByOrganizations` false; the identity layer is not read past it (`SUP-008`). A membership in Data
  Governance reads no rows through Athena (open question 20).
- **[Claude] The same portal session in Sandbox**, at 02:21:05-21Z, as `eighth-experimentation`'s role with
  the Governance Manager's profile as source identity: `GetEnvironment`, `ListNotebooks`, the query
  editor's `CreateNotebook`, `CreateNotebookCell` and `PutTab`, `StartConversation`, and Glue catalog
  reads; no Athena call. `list-project-memberships` reads the Governance Manager a `PROJECT_CONTRIBUTOR` of
  `eighth-experimentation`, created by the Data Scientist User on 2026-11-14 at 03:35:22Z (Stage 19 pass 2,
  decision 5). Sandbox carries no Athena deny, so open question 20's door stands open in that project,
  unexercised.
- **[Claude] Not done**: 2.3's query of `house-price` from `test-experimentation`; Sandbox's trail holds no
  Athena call by that project's role to 02:25Z.
- **[Claude] The instruments**: `./aws/catalog.py` at 02:31:26Z, *"all checks passed"*. `CT-10` reads six
  grants on `curated.trades`, two of them fulfilments; `CT-11` two approved subscriptions, each a project's
  request approved by the owner; `CT-17` one fulfilment on `mydatabase.house-price`; `CT-8` 57 conditioned
  `IAMPrincipals` grants. `CT-16`'s note calls `6exx6qof1bqads` *"the owner's Share, a request made by a
  member of the owning project"*: the requester is a member of both projects, and the record does not
  separate a member's subscription on a listing with no approval from a Share. `./aws/datalake.py` at
  02:32:51Z, *"0 check(s) FAILED"*, `DL-7` eleven shares out and two resource links on the consumer side; it
  exits 1 because section 14 lists `get-caller-identity` for the profiles of the other sign-in sessions,
  none signed in.

## 2026-11-22 — 2.3 to 2.5: `house-price` queried and its subscription revoked, and `my-data-product` shared by its owner

*Claude, on the user's request of the session to run every step that needs nothing up, made the portal acts
as the Data Scientist User in the user's own Chrome session, which the user offered for SMUS acts; AWS read
as the infrastructure user with `InfrastructureAccess` in `Sandbox Account 1` (`awsds-infra-sandbox-1`) and
`Data Governance Account` (`awsds-infra-data`), reads and simulations alone. Times UTC.*

- **[Claude] 2.3, the query**, in `test-experimentation`'s query editor, a new tab: `SELECT * FROM
  "glue_db_4zojr4rr6bmnww"."house-price" LIMIT 10;` on *Athena (SQL)*, started about 08:29:35Z, 10 rows in
  1221 ms. The editor's *"Try the new Query Editor"* dialog was closed with *Later*.
- **[Claude] 2.3, the principal on `GetDataAccess`**, Sandbox's trail: two events at 08:29:37Z, one query id,
  as `test-experimentation`'s project role in a session created at 08:29:06Z whose source identity is the
  Data Scientist User's identity-store id, invoked by `athena.amazonaws.com`, with `requesterService`
  `ATHENA`, `LakeFormationTrustedCallerInvocation` `true` and `cellLevelSecurityEnforced` `true`, `SELECT` on
  the link `glue_db_4zojr4rr6bmnww/house-price`. The credential went to Athena, the trusted caller.
- **[Claude] 2.3, the other door**, by principal simulation as `test-experimentation`'s role, the bucket
  policy of `awsds-sandbox-smus-projects` (one statement, `DenyInsecureTransport`) as the resource policy, the
  Region and the role's tags in the context: `s3:GetObject` on `eighth-experimentation`'s upload,
  `dzd-d8yrvx1ko7im6o/avhvbqn37ty7m8/dev/local-uploads/<folder>/house-price.parquet` (9249 bytes), reads
  `implicitDeny` with no statement matching, the boundary and the organization allowing; on the role's own
  path, `dzd-d8yrvx1ko7im6o/4gqfau9xuo6e4w/dev/local-uploads/`, the same call reads `allowed` by
  `SageMakerStudioProjectUserRolePolicy` and `SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy`, the
  positive control. Without the Region key every call read `explicitDeny` (`SUP-008`). The managed policy's
  per-project path refuses the direct door at the identity layer.
- **[Claude] 2.3, Lake Formation's door**: Sandbox's settings read `AllowFullTableExternalDataAccess` `true`,
  `AllowExternalDataFiltering` `false`, `CROSS_ACCOUNT_VERSION` `4` and `SET_CONTEXT` `TRUE`, and
  `lakeformation:GetDataAccess` simulates `allowed` for the role by `SageMakerStudioProjectUserRolePolicy`.
  A session of the project role holding the full-table `SELECT` could ask for the table's S3 credentials
  outside Athena; only a space or the portal mints that session, so the door stays unexercised.
- **[Claude] 2.4, the revocation**, from `eighth-experimentation`'s *Manage → Catalog management →
  Subscription requests*, tab *Access*, the row `house-price` granted to `test-experimentation`, *Revoke*.
  The dialog *Revoke access* asks for the word *confirm* and carries no box keeping the asset in the
  subscriber's targets. `RevokeSubscription` at 08:42:33Z in Data Governance's trail, as
  `awsds-data-studio-domain-execution`, `retainPermissions` `false`; the subscription `6exx6qof1bqads`
  `REVOKED` at 08:42:33Z by the Data Scientist User; the grant `c63tep9telqz68` `REVOKE_IN_PROGRESS` at
  08:42:45Z.
- **[Claude] 2.4, the removal**, each call in an `AWSDataZone-Subscriptions` session: at 08:43:12Z
  `eighth-experimentation`'s role revoked the `IAMPrincipals` `SELECT` under `test-experimentation`'s
  condition (`BatchRevokePermissions`), 39 s after the revocation; at 08:43:22Z `test-experimentation`'s role
  deleted the link (`DeleteTable`), 49 s after. Lake Formation listed the owner's rows alone on
  `mydatabase.house-price` at 08:43:14Z, and at 08:43:36Z the subscription listed no grant and the link was
  gone.
- **[Claude] 2.4, a vended credential**: 2.3's query run again at about 08:44Z failed, *"TABLE_NOT_FOUND:
  line 1:15: Table 'awsdatacatalog.glue_db_4zojr4rr6bmnww."house-price"' does not exist"*. 2.3's
  `GetDataAccess` vended its credential to Athena for one query, so no session of the project held one past
  the revocation; one from Lake Formation's full-table door would, and that door is unexercised.
- **[Claude] 2.5, the Share**: as the owner, `my-data-product`'s *Actions* menu holds *Create subscription*,
  *Unpublish* and *Delete*, and no *Share*. *Create subscription* opens *"Create subscription for
  my-data-product"*, *"Grant access to a published data product by selecting projects or IAM roles"*: a
  principal type, *Project* by default; a project selector listing every project of the domain,
  `deploy-production`, `deploy-staging` and `governed-lake` among them; up to 10 principals; no full or
  filtered choice. `test-experimentation` selected, *Create* at 08:45:57Z: *"Subscription created
  successfully."*
- **[Claude] 2.5, the request**: `CreateSubscriptionRequest` at 08:45:57Z in Data Governance's trail as the
  domain execution role, for the project `4gqfau9xuo6e4w` on `czt1j8ttwsl8r4`. The request `bz5sykge8aqbyo`
  `ACCEPTED` at creation, 08:45:57.689Z, by the Data Scientist User, with no reviewer, no comment and an
  empty reason; the subscription `bgma38ycnwdvkg` `APPROVED`. No approver appears, as `SUP-362` measured on
  an asset.
- **[Claude] 2.5, the fulfilment**, in `AWSDataZone-Subscriptions` sessions: at 08:46:04Z
  `eighth-experimentation`'s role granted `SELECT` on `mydatabase.house-price` to `IAMPrincipals` under
  `context.datazone.projectId=="4gqfau9xuo6e4w"`; at 08:46:14Z `test-experimentation`'s role created the link
  and granted `DESCRIBE` on it to `IAMPrincipals` and to `arn:aws:identitystore:::user/*` under the same
  condition. The grant `4bd6l8194vby1c` read `COMPLETED`, the asset `GRANTED`, at 08:46:15Z, 17.5 s after
  the request against 2.2's 54 s, and the link was back at 08:46:25Z: 2.2's writes, the product's one item
  fulfilled by one grant.
- **[Claude] 2.6 not run**: `my-data-product` holds one asset, `house-price`, which 2.5's subscription
  fulfilled, so a request from `test-experimentation` would ask for what it holds. Whether one approval
  fulfils every item needs a product of several items, which no project holds (`catalog.md` §P).
- **[Claude] The instruments**: `./aws/catalog.py` at 08:53:35Z, *"all checks passed"*: `CT-16` notes
  `bgma38ycnwdvkg` as *"the owner's Share, a request made by a member of the owning project"*, `CT-17` one
  fulfilment on `mydatabase.house-price`, `CT-8` 57 project-conditioned `IAMPrincipals` grants, `CT-11` no
  direct Share on the lake. 2.7's deletion of `4lrapnc3syxd74` waits on the user's word (decision due 6).

## 2026-11-22 — 2.7: the user's decision to delete the failed record by the API

*The user's choice on a question card in the session "Decisões pendentes, uma de cada vez", relayed to this
session with the user's words; Claude read Sandbox as the infrastructure user with `InfrastructureAccess` in
`Sandbox Account 1` (`awsds-infra-sandbox-1`) and the domain from `Data Governance Account`
(`awsds-infra-data`), reads alone. Times UTC.*

- **[user] The decision**, at 13:37, verbatim: *"Autorizar a 2.7 (Recomendado)"*. The card's other options,
  not taken: *"Manter o registro falho"* and *"Adiar"* (until after 4.12's approval). The option as the card
  stated it: the deletion by the API, `datazone delete-environment --domain-identifier dzd-d8yrvx1ko7im6o
  --identifier 4lrapnc3syxd74`, not by the portal, whose client-side cleanup after *Create database* deleted
  a database once (`test`, 2026-10-15, `SUP-172`); `mydatabase` and `house-price` saved before and read back
  after, with the source `6kk4bknmo46o0g` and the trail's `DeleteDatabase` and `DeleteTable` in the minutes
  after (Lesson 86). The write runs on the user's word in the chat of the session that runs it, after the
  other sessions are told.
- **[Claude] Before**, 13:22 to 13:39: the record `CREATE_FAILED`, created 2026-09-13 01:45:21, updated
  01:46:15, `provisionedResources` null, its one user parameter `glueDbName` (default `mydatabase`), its last
  deployment's failure the manage-access role's `lakeformation:CreateLakeFormationOptIn`. `mydatabase`,
  created 2026-09-13 01:45:38, 17 s after the record, *"Created by DataZone for project
  eighth-experimentation"*, at the project's `dev/data/catalogs/`; its Lake Formation rows: `IAMPrincipals`
  `CREATE_TABLE`, `DESCRIBE` and `DROP` under `eighth-experimentation`'s condition, the provisioning role
  every permission grantable, the manage-access role `CREATE_TABLE` and grantable `DESCRIBE`. `house-price`,
  `EXTERNAL_TABLE` over the project's `dev/local-uploads/<folder>/`, 13 columns, version 0, updated
  2026-09-13 02:14:48; its rows: `eighth-experimentation`'s project role every permission and `SELECT`, each
  grantable, and `IAMPrincipals` `SELECT` under `test-experimentation`'s condition, the fulfilment of
  `my-data-product`'s subscription of 08:46 (`bgma38ycnwdvkg`). The source `READY`, never run, no schedule,
  no environment, on the connection `5pf7uc0ugllsb4`. The full `get-database` and `get-table` bodies were
  saved outside the repository.

## 2026-11-22 — 0.6: Sandbox's `InfrastructureAccess` kept a contributor of the Sandbox projects, the user's decision

*The user's choice on a question card in the session "Decisões pendentes, uma de cada vez", relayed to this
session with the user's words; Claude read Lake Formation in `Data Governance Account` (`awsds-infra-data`)
and the memberships from `Sandbox Account 1` (`awsds-infra-sandbox-1`), as the infrastructure user with
`InfrastructureAccess`, reads alone. Times UTC.*

- **[user] The decision**, at 13:40, verbatim: *"Manter, aceito por escrito (Recomendado)"*. The card's other
  options, not taken: *"Trocar por designation customizada"*, *"Remover a membership"* and *"Adiar este e
  os demais"*. The option as the card stated it: the membership stays, recorded with a revision trigger, a
  second operator who is not the lake's administrator, or a custom designation measured to cover the
  procedures' writes (2.7's `delete-environment`, `redshift-connection.md` §P 4a's `UpdateConnection`, the
  `create-environment` of decision due 6 and Stage 17 1.5); `institutional-delta.md` records that an
  institution would give its operators a read-only designation (Connections and Catalog). No AWS write
  follows.
- **[Claude] The facts it rests on**, read at 13:44: Data Governance's Lake Formation administrators are
  `awsds-data-smus-manage-access`, `awsds-data-smus-provisioning` and the `InfrastructureAccess` permission
  set's role, so a project membership widens nothing of that identity's reach over the governed data.
  `list-project-memberships`: `eighth-experimentation` and `test-experimentation` each hold one
  `PROJECT_CONTRIBUTOR` group, the Sandbox role's group profile of 0.6, and `app-etl-dev` and `app-dbt-dev`
  two, the second the bundle role's (INT-25); the deciding session read two in `app-ml-dev` and
  `app-genai-dev` as well. The waiting list's row named the domain's RAM share at version 10 (`SUP-360`); it
  is at version 13 since 2026-11-19 (Stage 19 4.12).
- **[Claude] Written**: 0.6's note, `institutional-delta.md`'s row, and the waiting list's Decisions row
  removed. 6h's `EXC-17` and `INT-25` hold no session of their own; their files are unchanged.

## 2026-11-22 — 0.6's record: `institutional-delta.md`'s row left to pull request #374

*Claude, with no AWS call. Amends the entry before this one, whose last bullet names a row this branch no
longer carries.*

- **[Claude] The row**: the session "Decisões pendentes, uma de cada vez" opened
  [pull request #374](https://github.com/felipenoris/AWS-DataScience/pull/374) with the decision's 6h half
  (6h's log and `EXC-17`'s disposition) and a row of its own in `institutional-delta.md`, *"The platform
  identity inside the data scientists' projects"*. This branch's row, *"An operator's reach into a
  project"*, was removed, so the file carries the decision once.

## 2026-11-22 — 2.7: the failed record deleted by the API, `mydatabase` and `house-price` read back unchanged

*Claude's write on the user's word in this session's chat, as the infrastructure user with
`InfrastructureAccess` in `Sandbox Account 1` (`awsds-infra-sandbox-1`), a contributor of
`eighth-experimentation`; the domain's trail read from `Data Governance Account` (`awsds-infra-data`). The
sessions "Preparação de infraestrutura SSO", "Stage 20 5.1: o modelo sobre a tabela assinada" and "Guia do
Governance Manager no portal (item 6)" were told from 14:53:07 to 14:53:11, before the write. Times UTC.*

- **[user] The word**, at 14:51, verbatim: *"Autorizo executar estes itens"*, the first of them *"6f 2.7:
  apagar o registro 4lrapnc3syxd74."*
- **[Claude] Before**, 14:52:40 to 14:52:47: the record `CREATE_FAILED`, `provisionedResources` null, its
  last deployment `FAILED` on the manage-access role's `lakeformation:CreateLakeFormationOptIn`, as read at
  13:22; `get-database` on `mydatabase` and `get-table` on `house-price` saved outside the repository, with
  their Lake Formation rows: three on the database and three on the table, `test-experimentation`'s
  `SELECT` under its condition among them; the source `6kk4bknmo46o0g` `READY`, no environment, the
  connection `5pf7uc0ugllsb4`, never run, no schedule.
- **[Claude] The deletion**: `datazone delete-environment --domain-identifier dzd-d8yrvx1ko7im6o
  --identifier 4lrapnc3syxd74` at 14:53:23, exit 0, the record `DELETING` with a `DELETE` deployment
  `PENDING_DEPLOYMENT` at 14:53:25.545; `IN_PROGRESS` at 14:53:45, and `get-environment` answering
  *"Environment not found"* at 14:53:56.
- **[Claude] After**, 14:53:56 to 14:54:04: the `get-database` and `get-table` bodies identical to the
  saved ones, and the Lake Formation rows on both identical; the source `READY`, no environment, the same
  connection, never run. `describe-stacks` on `DataZone-Env-4lrapnc3syxd74` answers *"Stack with id
  DataZone-Env-4lrapnc3syxd74 does not exist"*, and the stack list holds it `DELETE_COMPLETE`, created
  2026-09-13 01:45:32 and deleted 01:46:04.
- **[Claude] The trails**, read at 15:02 for 14:45 to 15:10: in Sandbox's, `datazone:DeleteEnvironment` on
  `4lrapnc3syxd74` at 14:53:25Z in the infrastructure user's `InfrastructureAccess` session, and
  `cloudformation:DeleteStack` of `DataZone-Env-4lrapnc3syxd74` at 14:53:37Z by
  `awsds-sandbox-smus-provisioning`'s session `AmazonDataZoneEnvironmentDeployer-<account>`, invoked by
  `datazone.amazonaws.com`; no `DeleteDatabase`, `DeleteTable`, `RevokePermissions`,
  `BatchRevokePermissions` or `DeleteDataSource`. In Data Governance's, the same `DeleteEnvironment` at
  14:53:25Z, its caller in another account recorded with no ARN. No error on any of them. The window's other
  `DeleteEnvironment` and `DeleteStack`, at 14:59, are 7.6's (Stage 17's log).
- **2.7 done**: the record is gone, and the database, the table, their grants and the source stand as
  before. The portal's client-side cleanup (`SUP-172`) was not on the path.

## 2026-11-23 — `SUP-365` given 2.4's revocation, nothing up

*Claude's hand, a side session of the session coordinating 2026-11-22's batch, on the branch
`claude/prep-pending-sittings-369d94`, at the user's request in that session's chat to review the pending
plan again; a subagent of this session read the stage text against the logs, and Claude read each
finding's two sides before writing it. No AWS call.*

- **[Claude] `SUP-365`** gains 2.4's reading of 2026-11-22 (the entry above): `retainPermissions` `false`,
  the grant revoked 39 s and the link deleted 49 s after `RevokeSubscription`, and *"TABLE_NOT_FOUND"*. The
  entry held Stage 19's reading of 2026-11-14 alone.

## 2026-12-02 — 11.12: the pilot rolled back, and `awsds-data-project` in `PendingDeletion`

*Claude's hand, in a session that the session running Stage 12's reduction of the KMS keys started for its
option C, on the branch `claude/amazing-pasteur-174b66`. Every write ran as the infrastructure user with
`InfrastructureAccess` in `Data Governance Account` (`awsds-infra-data`), but the two portal deletions,
which are the user's as the Governance Manager. The other sessions on the laptop were told before the first
write and after the last. Times UTC.*

- **[Claude] Before any write**, 21:00 to 21:13. No pending step of another stage reads the two
  subscriptions: Stage 9 8.1's and 6g iv's reads through `eighth-experimentation`'s ran (2026-10-30,
  2026-11-22) and both stages are closed, and Stages 17, 20 and 21 name the two projects for other objects.
  Stage 11 decision 12, the user's, had a candidate of 2026-10-26 binding its filter to a lake table
  published through the catalog; after the rollback that candidate needs a new publishing project, and the
  recommended (c) does not rest on the pilot. Read: both subscriptions `APPROVED`; `governed-lake`
  `ACTIVE` with its `Tooling` environment `52webn93119ouo`; the key `Enabled`, created 2026-10-26 20:05:41Z,
  rotation on (next 2027-10-26), no grant and no use in the trail after its creation day; the projects
  bucket under `aws:kms` with the Bucket Key on and SSE-C blocked, five versions and no delete marker (the
  `dev/` and `shared/` folder objects, `shared/.libs.json` 424 bytes, `README.md` 8,056 and
  `getting_started.ipynb` 78,753, all of 2026-10-26 20:31); `default` holding no table, with
  `IAMPrincipals`' `DESCRIBE` under `governed-lake`'s condition and the provisioning role's grantable `ALL`;
  three registrations, `raw` and `curated` under the registration role and `…/3j4l4xmvz7fggg/dev` under
  the project role; the administrators `InfrastructureAccess` and the two SMUS seats, 4/`TRUE`; the Access
  Grants instance `default` (2026-10-26 20:31:21Z) with one location and no grant; the log group
  `datazone-3j4l4xmvz7fggg-dev`, 731 days, 0 bytes, with no `/error` or `/output` sibling; three Athena
  workgroups and the Athena service-linked role of 2026-10-26 20:30:53Z; the stack
  `DataZone-Env-52webn93119ouo` `CREATE_COMPLETE` with 14 resources.
- **[Claude] The question**, put to the user with 11.12's six writes in order and the bucket's encryption
  once the key goes: SSE-S3, recommended, what S3 applies to every new bucket; SSE-KMS under `aws/s3`; or
  left naming the key, which closes nothing (Lesson 5).
- **[user] The answer**, verbatim, at 21:15: *"Autorizo, SSE-S3"*.
- **[Claude] Step 1**: `revoke-subscription --no-retain-permissions` on `6ubv3kbnjqjogg` at 21:16:15 and on
  `cjk51sow90f4wg` at 21:16:17, both `REVOKED`. Their grants `d2zjuni9kjonio` and `bpw1y925dbfa4w` read
  `REVOKE_IN_PROGRESS` from 21:16:33 and were gone at 21:17:22. In the trail, as `governed-lake`'s role in
  `AWSDataZone-Subscriptions` sessions: `BatchRevokePermissions` at 21:16:56 and 21:16:58, one entry each
  and no failure; `DeleteResourceShare` of `LakeFormation-V5-ZKUYXYESG4` at 21:16:57, the share `DELETED`
  at 21:16:59; six `glue:PutResourcePolicy` at 21:16:58 and 59. Read at 21:20: `curated.trades` holds the
  publisher's `DESCRIBE` and `SELECT` and `InfrastructureAccess`'s rows, no `IAMPrincipals` row; 10 shares
  `ACTIVE` out of 11; the resource policies on the catalog, `database/*` and `table/*/*` each lost its
  Sandbox statement, and Production's six and the LF-Tag statements stand; in Sandbox the `trades` links
  are gone from `glue_db_blerpkhn9nj7o0`, now empty, and from `glue_db_4zojr4rr6bmnww`, where 2.5's
  `house-price` link stays.
- **[Claude] Step 2**, as the project's contributor: the asset's `UNPUBLISH` at 21:20:56, the listing
  `b3bagfgnvev3tc` `INACTIVE` at revision 2; `delete-asset c9joopl3avwd1s` at 21:21:05 and
  `delete-data-source aus07vzuom8ntc` at 21:21:06, both read *not found* at 21:21:11; `search-listings` on
  `trades` answers `trades_notional` alone.
- **[Claude] Step 3**: `lake_publisher_role` back to null. `DL-5` read 4/`TRUE` in both accounts; the plan,
  21:21:35 to 21:22:02, *"Plan: 0 to add, 0 to change, 2 to destroy."* (`publisher_database[0]` and
  `publisher_tables["trades"]`); the apply, 21:23:20 to 21:23:34, *"Apply complete! Resources: 0 added, 0
  changed, 2 destroyed."*; the re-plan *"No changes."*; `curated.trades` holds `InfrastructureAccess`
  alone, and `curated` no publisher grant; `DL-5` 4/`TRUE` after.
- **[Claude] Step 4**: `delete-project --skip-deletion-check` refused at 21:24:15, *"User is not permitted
  to perform operation: DeleteProject DesignationPolicy does not allow access."*: the infrastructure user
  is `governed-lake`'s `PROJECT_CONTRIBUTOR` (`SUP-157`). The deletion went to the project's owner.
- **[user] The portal's deletion**, as the Governance Manager: `DeleteProject` at 21:41:26 as
  `awsds-data-studio-domain-execution` in the person's session, `skipDeletionCheck` `true`. Then
  `DeleteAccessGrantsLocation` at 21:42:50 as `SYSTEM@52webn93119ouo`, the provisioning role's
  `DeleteStack` at 21:43:05, and its `DeregisterResource` refused at 21:43:16. The user pasted the
  portal's error at 21:46, verbatim but for the account ids: *"A exclusão falhou com o erro:"*

  ```text
  ID do domínio: dzd-d8yrvx1ko7im6o
  Conta de domínio: <Data Governance>
  Região do domínio: us-west-2

  ID do projeto: 3j4l4xmvz7fggg
  ID do perfil de projeto: cc45618tw9f7yo

  The following resource(s) failed to delete: [LakeFormationResourceToRegisterProjectsS3Location]. , Resource handler returned message: "User: arn:aws:sts::<Data Governance>:assumed-role/awsds-data-smus-provisioning/AmazonDataZoneEnvironmentDeployer-<Data Governance> is not authorized to perform: lakeformation:DeregisterResource on resource: arn:aws:lakeformation:us-west-2:<Data Governance>:catalog:<Data Governance> with an explicit deny in a service control policy: arn:aws:organizations::<Management Account>:policy/o-4z1leiit0c/service_control_policy/p-gl01bcdm
  	Serviço: LakeFormation
  	Código de status: 400
  	ID da solicitação: a5af5e33-cf87-4543-8f3f-9934ae98e76c
  ```

- **[Claude] The stack**, read at 21:47:02: `DELETE_FAILED`, every resource deleted but
  `LakeFormationResourceToRegisterProjectsS3Location` (`DELETE_FAILED`), the user role and the log group.
  `delete-stack --retain-resources LakeFormationResourceToRegisterProjectsS3Location` at 21:47:20, the stack
  `DELETE_COMPLETE` at 21:47:22; the project role read `NoSuchEntity` at 21:47:47. The registration of
  `…/3j4l4xmvz7fggg/dev` stands with its role gone, the residue accepted on 2026-11-22.
- **[user] The deletion repeated**, verbatim at 21:54: *"Exclusão repetida"*. `DeleteProject` at 21:52:11,
  `skipDeletionCheck` `true`; at 21:54:59 the project and the environment both answer *not found*.
- **[Claude] By hand**, the objects 11.12 step 4 lists: the Access Grants instance `default`, holding no
  location and no grant, deleted at 21:55:16; `AWSServiceRoleForAmazonAthena` deleted at 21:55:30, its
  deletion task unreadable (*"Cannot find deletion status for given id."*) and the role `NoSuchEntity` at
  21:55:43, with `primary` the one workgroup left; the log group `datazone-3j4l4xmvz7fggg-dev`, 0 bytes,
  deleted at 21:55:30; `default`, holding no table, deleted at 21:56:02 after `InfrastructureAccess`
  granted itself `DROP` and `DESCRIBE` on it.
- **[Claude] Step 5**: `LAKE_PUBLISHERS = []`. `governance/`, 21:56:15 to 21:56:38, *"0 added, 0 changed,
  2 destroyed"*: the profile `lake-publishing` and its create grant. `publishing/`, 21:56:48 to 21:57:27,
  *"0 added, 1 changed, 2 destroyed"*: the `Tooling` configuration and its grant, and the key's policy.
  `data/`, 21:57:35 to 21:57:46, *"0 added, 1 changed, 0 destroyed"*: the administrators. Each re-planned
  *"No changes."*; Lake Formation's administrators read `InfrastructureAccess` alone, 4/`TRUE`.
- **[Claude] Step 6**: the bucket's five versions deleted at 21:59:25, five deleted and no error, the bucket
  then holding no version and no marker; `terraform state rm` of the bucket's six resources at 21:59:36;
  `put-bucket-encryption` at 22:00:00, `AES256` with SSE-C still blocked; `publishing/` destroyed from
  22:00:39 to 22:01:06, *"Apply complete! Resources: 0 added, 0 changed, 38 destroyed."*, its state empty.
  `ScheduleKeyDeletion` at 22:00:50 in the infrastructure user's session; `describe-key` at 22:01:13:
  `PendingDeletion`, deletion date **2027-01-01 22:00:50 UTC**. The VPC `10.70.0.0/16`, the two SMUS roles,
  the boundary and the slice's log groups are gone. The bucket stands empty with its versioning, Block
  Public Access, TLS-only policy and lifecycle, in no state.
- **[Claude] Read after**, 22:02:11: the domain's profiles `Generative AI model governance`,
  `experimentation`, `deployment-staging` and `deployment-production`, all `ENABLED`; no blueprint
  configuration in Data Governance; nine projects, none `governed-lake`; the domain's `IAM` user profile
  `88d4a3cb-e501-42e7-a2bb-f52db027c383` of the deleted project role still `ACTIVATED` (`SUP-165`). At
  22:11 the trail held the `ScheduleKeyDeletion`, and `describe-key` by the key's id read `PendingDeletion`
  with no alias.
- **[Claude] Step 7**, in this branch's commit: `terraform-live/data-governance/publishing/` deleted with its
  rows in `scripts/tfhygiene/backend.py` (`10.70.0.0/16`, Data Governance's zone ids, the network and VPC
  slice sets) and `layers.py`; `published_tables` empty in `data/publishing.tf` and `PUBLISHED_LAKE_TABLES`
  empty in `./aws/catalog.py`; the pilot's admissions taken out of `./aws/networking.py`, `./aws/egress.py`,
  `./aws/studio.py` (`US-3` fails a blueprint configuration in Data Governance again, `US-4` contracts no
  `lake-publishing`) and `./aws/datalake.py` (`DL-13` fails a SMUS seat in the lake); D22 and D26 record
  the revert. `data/` re-planned from this tree at 22:13, *"No changes."* The instruments after:
  `./aws/networking.py` at 22:16:30, five VPCs and none in Data Governance, *"0 check(s) FAILED."*;
  `./aws/studio.py` at 23:22:35, `US-3` *"no blueprint configured in the domain account"* and `US-4`
  pass; `./aws/datalake.py` at 23:23:49, `DL-13` *"the InfrastructureAccess seat alone"* and `DL-5`
  4/`TRUE`; `./aws/catalog.py` at 23:27:46, *"all checks passed"*, `CT-7` *"123 SMUS grants, all on
  project-owned objects"* and `CT-10` *"no grant on the road"*.
- **[Claude] What stands**: the projects bucket `awsds-data-smus-projects`, empty, `AES256`, in no state,
  kept by the Data OU's `s3:DeleteBucket` deny; the `dev/` registration with its role gone; the domain's
  `IAM` user profile, `ACTIVATED`; `publishing/`'s state object in `awsds-data-tfstate`, 1,690 bytes,
  written 22:01:06 and holding no resource.

## 2026-12-04 — 10.1: decisions due 1, 2 and 5 written as D42 to D44, with nothing up

*Claude's hand, on the user's "Fiz o merge do #456. Pode prosseguir, caso o trabalho não dependa do
ambiente no ar.", in the session executing the plan's items that need nothing up. No AWS call. Step 10.1.*

- **[Claude] What 10.1 found written**: `SMUS.md` §The catalog surface holds the objects' behaviour with
  its readings, the pilot's rollback among them; `GOVERNANCE.md` §SageMaker Catalog and §The catalog road
  hold the model and the road, withdrawn on 2026-12-02; `AWS_STATE.md`'s grant register holds decision 2's
  rule in its preamble and the pilot's rows struck. `./aws/catalog.py`'s `PUBLISHED_LAKE_TABLES` is empty,
  and `data/publishing.tf` keeps `lake_publishing_enabled` `false`, `lake_publisher_role` `null` and the
  precondition that refuses a `restricted` or `personal` table. No deny landed, decision 5 having chosen
  detection, so `POLICIES.md` is unchanged.
- **[Claude] The decision files**: [D42](../plan/decisions/D42-lake-in-the-catalog.md) for decision 1,
  taken 2026-10-26 as a pilot of (b) and reverted 2026-12-02 by 11.12;
  [D43](../plan/decisions/D43-fulfilment-grants.md) for decision 2 and
  [D44](../plan/decisions/D44-direct-share.md) for decision 5, both taken 2026-10-27, each with the
  products' road Stage 19 runs under the same checks. The decisions index, `GENERAL_PLAN.md` and
  `CLAUDE.md` read D1-D44, and each decision in the stage file points at its file.
- **[Claude] Left**: 10.2, the user's: keep or delete the consumer project `test-experimentation`, its
  `DataLake` environment and the test listings; then the close.

## 2026-12-04 — 10.2 decided as a delete: the project out of two slices, planned, and its objects read

*Claude's hand, on the user's "Apagar", answering whether to keep or delete `test-experimentation`, its
`DataLake` environment and the test listings. Plans and reads only, as Sandbox's `InfrastructureAccess`.
Step 10.2.*

- **[Claude] The code** (pull request #459): `4gqfau9xuo6e4w` removed from `sandbox/warehouse/`'s
  `projects` and its role from `sandbox/workflows/`'s `project_roles`, so the applies detach the two
  policies this estate attached to the role before the project's stacks delete it.
  `all_projects_tag_enabled` stays true, 6h decision 8 (a)'s standing answer.
- **[Claude] The plans**, from the branch:
  - `sandbox/warehouse/` at 16:59:59Z, both switches named: `0 to add, 2 to change, 7 to destroy`. The
    destroys are the access role, its two policies, three attachments and the `5439` rule. The changes are
    the namespace taking `AmazonDataZoneProject=avhvbqn37ty7m8` beside the wide tag, and
    `eighth-experimentation`'s policy, whose document names `aws_iam_role.project_access` and is read at
    apply.
  - `sandbox/workflows/` at 17:01:06Z: `0 to add, 0 to change, 1 to destroy`, the attachment of
    `awsds-sandbox-workflows`. Its first plan stopped on *"Module source has changed"*, `deploy-role-v0.6.0`
    (#455) not yet installed in the worktree; after `terraform init` the module planned no change.
- **[Claude] The project's objects**:
  - The project `ACTIVE` with five environments. `Tooling` (`bi356s1sacz0cw`),
    `test-experimentation-lakehouse` (`4zojr4rr6bmnww`), `SageMakerAIDomain` (`61sozk11eycnm8`) and one
    `create-datalake-database-env-test_project_database-…` are `ACTIVE`, and one
    `create-datalake-database-env-mydatabase-…` is `VALIDATION_FAILED`.
  - Three data sources: over `test_project_database`, over `glue_db_4zojr4rr6bmnww`, and the `Tooling`'s
    model package group source. Three unpublished assets: `trades_notional`, `house-price` and `trades`.
  - The subscription `bgma38ycnwdvkg`, `APPROVED` on `my-data-product`. Its grant `4bd6l8194vby1c` is
    `COMPLETED`: the resource link `glue_db_4zojr4rr6bmnww.house-price` to `mydatabase.house-price`.
  - Glue: `glue_db_4zojr4rr6bmnww` holds the link alone and `test_project_database` no table, both under
    the project's `dev/data/catalogs/`.
  - The projects bucket's prefix `…/4gqfau9xuo6e4w/`: 67 objects, 1,021,406 bytes.
  - Log groups: three under `/aws/mwaa-serverless/dzd-d8yrvx1ko7im6o-4gqfau9xuo6e4w/` (171,423, 0 and
    14,250 bytes) and `datazone-4gqfau9xuo6e4w-dev` with `/error` and `/output` (0, 817,795 and 11,728
    bytes).
  - One MWAA Serverless workflow, `houseprice_etl_test_experimentation_houseprice_etl`, `READY`.
  - Two SageMaker AI domains, `d-jaid1tvg20jv` and `d-lfgbdrjncmsu`, `InService`, with no space and no
    app: nothing bills by the hour.
  - Lake Formation's registration of `…/4gqfau9xuo6e4w/dev` under the project role.
  - Roles: the project role, carrying `awsds-sandbox-workflows` and
    `awsds-sandbox-warehouse-project-4gqfau9xuo6e4w`; two Bedrock roles tagged with the `Tooling`
    environment; and Terraform's `awsds-sandbox-warehouse-access-4gqfau9xuo6e4w`.
  - Members: the owner, the same SSO user as `eighth-experimentation`'s, with the project role and one
    group as contributors. A contributor's `DeleteProject` is refused (`SUP-157`, 2026-12-02), so the
    deletion is the owner's, in the portal.
- **[Claude] The test listings, `eighth-experimentation`'s**:
  - The data product `my-data-product` (`cqrp6eqjjpvvgw`), of one item.
  - The asset `house-price` (`dbund4fvvvt05s`), listing `ACTIVE`, over `mydatabase.house-price`.
  - The source `6kk4bknmo46o0g` over `mydatabase`, never run.
  - `mydatabase` holds `house-price` alone, whose data is the upload
    `…/avhvbqn37ty7m8/dev/local-uploads/1789265679189/house-price.parquet`, 9,249 bytes.
- **[Claude] Left**: `main` with the change, then the two applies on the user's word naming them, the
  catalog deletions, the owner's deletion in the portal, and the leftovers: the three databases, the
  prefix, the upload, the log groups and what the stacks leave.

## 2026-12-04 — 10.2: both slices applied from `main`, and the deletion after Stage 21's pass 9

*Claude's hand, on the user's "Autorizo os applies" and, after the merge of #459, "Fiz o merge do #459.
Pode prosseguir."; and on the user's "Depois do pass 9", answering whether the project's deletion waits
for Stage 21's pass 9 or that pass takes another consumer. As Sandbox's `InfrastructureAccess`. Step 10.2.*

- **[Claude] Before the writes**: `main` at `724050a8` (#459); the other sessions told at about 17:37 UTC;
  the `awsds` token's `expiresAt` read 18:29:22Z.
- **[Claude] The plans from `main`**, at 17:38 UTC:
  - `sandbox/warehouse/`, its three switches named at their defaults (`all_projects_tag_enabled=true`,
    `data_transfer_role_enabled=false`, `federated_catalog_read_enabled=false`): `0 to add, 2 to change,
    7 to destroy`, the branch's plan resource for resource.
  - `sandbox/workflows/`: `0 to add, 0 to change, 1 to destroy`.
- **[Claude⚡] The applies**, of the saved plans:
  - `sandbox/warehouse/` from 17:38:45Z to 17:38:56Z: `0 added, 1 changed, 7 destroyed`. The planned update
    of `eighth-experimentation`'s policy changed nothing once its document was read.
  - `sandbox/workflows/` by 17:39:06Z: `0 added, 0 changed, 1 destroyed`.
  - Both re-planned `No changes` by 17:39:36Z.
- **[Claude] Read back**:
  - The project role holds the three AWS policies alone. `awsds-sandbox-warehouse-access-4gqfau9xuo6e4w`
    reads `NoSuchEntity`, and no customer policy names the project.
  - The namespace wears `AmazonDataZoneProject=avhvbqn37ty7m8` and `for-use-with-all-datazone-projects=true`.
    No workgroup exists, the compute down.
  - The warehouse's group holds one ingress rule, `sgr-04e23a7b3a5b2e198`, `5439` from
    `eighth-experimentation`'s group; `sgr-0a6a5eee6dd9bb596` reads `InvalidSecurityGroupRuleId.NotFound`.
  - `./aws/warehouse.py awsds-infra-sandbox-1`: `WH-7`, `WH-9` and `WH-11` pass, the project tag
    `['avhvbqn37ty7m8']` beside the wide tag; `WH-12` a note without `--sql`; no failure.
- **[Claude] 6h's unwiring**: the first removal from the map (`redshift.md` §U step 3). The project's
  `GRANT` was revoked on 2026-11-22 (6h 5.2b), so whether a `GRANT` survives the removal stays unread
  (verification x). Its per-person user `IAMR:user-<Identity Center user id>@4gqfau9xuo6e4w` stands,
  holding nothing; §U step 1's `DROP USER` and step 5's `WH-12` with `--sql` need the warehouse up.
- **[Claude] The user's order**: the project's deletion follows Stage 21's pass 9 in SB2, which names it as
  its consumer (9.1, 9.5, 9.6). Pass 9 reads through Athena, which the removed access role and rule never
  served.
- **[Claude] Left**: the catalog deletions, on the user's word naming them; after pass 9, the owner's
  deletion in the portal and the leftovers; then the close.

## 2026-12-04 — 10.2: the test listings deleted and the consumer's subscription revoked

*Claude's hand, on the user's "Autorizo o passo 3", answering whether to revoke `bgma38ycnwdvkg` and delete
`my-data-product`, `house-price`, the source over `mydatabase` and
`houseprice_etl_test_experimentation_houseprice_etl`. As Sandbox's `InfrastructureAccess`; the times to the
second are the domain's trail, read in Sandbox and in Data Governance. Step 10.2.*

- **[Claude] Before the writes**: the other sessions told at 17:49 UTC, *Worktrees para apagar* and
  *Claude Sonnet 4.5 deprecation migration*, both idle. `bgma38ycnwdvkg` `APPROVED` on the listing
  `czt1j8ttwsl8r4`, its grant `4bd6l8194vby1c` `COMPLETED` with the link
  `glue_db_4zojr4rr6bmnww.house-price` to `mydatabase.house-price`; `my-data-product` `CREATED` at revision
  1, its one item the asset; `house-price` at revision 4, its listing `cetyru4cvy1bio` `ACTIVE`; the source
  `READY`, never run.
- **[Claude⚡] The revocation**: `RevokeSubscription` with `retainPermissions` `false` at 17:49:38. At
  17:49:44 the grant read `IN_PROGRESS`, its asset `REVOKE_IN_PROGRESS`; at 17:50:12 the subscription's
  grants were none and the consumer's database held no table; `GetSubscriptionGrant` answered
  *"subscriptionGrant entity not found"* at 17:50:26. Lake Formation's permissions on
  `mydatabase.house-price` name the owner's project role alone.
- **[Claude⚡] The product**: its `UNPUBLISH` change set at 17:50:50, the listing `INACTIVE`;
  `DeleteDataProduct` at 17:51:08, then `get-data-product` *"Requested dataProduct cannot be found in
  domain"*.
- **[Claude⚡] The asset**: its `UNPUBLISH` at 17:51:28, the listing `INACTIVE` at revision 4; `DeleteAsset`
  at 17:51:41, then `get-asset` `ResourceNotFoundException`.
- **[Claude⚡] The source**: `DeleteDataSource` at 17:51:58 answered `DELETING`, and `get-data-source`
  `ResourceNotFoundException` at 17:52:09. `eighth-experimentation` keeps three sources `READY`, two Glue and
  one SageMaker.
- **[Claude⚡] The workflow**: `mwaa-serverless delete-workflow` at 17:52:47 UTC, three runs on it. At
  17:52:56 the account's one `houseprice` workflow is `eighth-experimentation`'s, `READY`.
- **[Claude⚡] The listings**: after both deletes `get-listing` read `czt1j8ttwsl8r4` and `cetyru4cvy1bio`
  `INACTIVE`, and `search-listings` returned neither name. `DeleteListing` of the product's listing at
  17:53:27 exited 0, and `datazone.amazonaws.com` made a second `DeleteListing` at 17:53:28, as at Stage 21's
  rollback; the asset listing's own, at 17:53:28, answered *"The given deleting listing doesn't exist"*.
  At 17:53:33 both listings and the subscription `bgma38ycnwdvkg` answered not found. The portal's product
  delete calls `DeleteListing` itself (Stage 21's log, 2026-11-23); the CLI's `DeleteDataProduct` leaves the
  listing `INACTIVE` (`SUP-482`).
- **[Claude] The lineage**: `datazone.amazonaws.com` wrote `UpdateLineageNode` and
  `CreateLineageNodeVersion` at 17:50:20, 17:51:42 and 17:51:57, after the grant's removal, the asset's
  delete and the source's.
- **[Claude] What stays**: `mydatabase.house-price` and its upload; `test-experimentation`, with the assets
  its own sources imported; `eighth-experimentation`'s `houseprice_etl`. Left: after Stage 21's pass 9, the
  owner's deletion in the portal and the leftovers; then the close.

## 2026-12-04 — 10.2: 6d's 2.8 runs in the project too

*Claude's hand, a reading of the plan with no AWS call, while surveying what is pending at the user's
request. Step 10.2.*

- **[Claude] Found**: 6d's 2.8, written 2026-12-04, runs its steps 2 and 3 in `test-experimentation`: a
  JupyterLab space in its `Tooling` domain and one in its blueprint domain, then step 3's two repairs, the
  `project.spark.compatibility` connection and `test-experimentation-ai-domain`'s tag `ProjectS3Path`. The
  project's deletion follows that sitting as well as Stage 21's pass 9. 6d's 7.5, 7.7 and 6.1 (viii) run in
  `eighth-experimentation`.
- **[Claude] Written**: 10.2's bullet and the Status, 2.8's head in 6d's stage file, the waiting list's row
  and `CLAUDE.md`'s 6f row.
