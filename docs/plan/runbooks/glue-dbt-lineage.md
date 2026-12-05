# Runbook — Glue, Spark and dbt posting lineage to the SageMaker Catalog through OpenLineage

| | |
|---|---|
| **Scope** | What a Glue Spark job and a dbt project on Athena do inside a SageMaker Unified Studio project of this estate, read through the lineage events each posts to the domain `awsds-studio`: the engines and their settings, the names their events carry, dbt as a task of a serverless workflow, the OpenLineage configuration of each engine, the graph the domain builds from the events, and each failure by its symptom. The catalog's side of lineage (the capture mechanisms, the node types, who may post and read, the limits) stays in [`catalog.md`](catalog.md) §L; the workflow service in [`serverless-workflows.md`](serverless-workflows.md); an application's repository, pipeline and promotion in [`sagemaker-application.md`](sagemaker-application.md). The worked example is [`examples/app-dbt/`](../../../examples/app-dbt/README.md) |
| **Operator** | The **data scientist**, a member of the application's `dev` project in Sandbox, who writes the Glue script and the dbt project and deploys from a space as the project role. The **infrastructure user** (`InfrastructureAccess`, the `awsds-infra-*` profiles), who raises the session, applies the grants a project needs and reads runs, events and trails back. An **application's tasks**, as the project role of the project the CI/CD CLI deployed them into |
| **The rules** | **Lineage is cooperative**: the domain holds the events an engine or a client posted and the nodes its own acts wrote, and a workflow posts nothing of its own. **A dataset meets an asset by its name**: both engines name a Glue table in a `symlinks` facet, and the domain makes the node the table's ARN. **A post is the project role's, through its VPC's `datazone` endpoint, and never fails a run**: a job or a task whose posts fail ends in success with no event. **dbt runs as one Bash task on the worker**, from an archive that carries dbt, its adapter and OpenLineage's wrapper. **The dbt project names no account, stage or domain**: each such value reaches the task on its command line. **An application's dbt events carry the job namespace `<application>-<stage>`** |
| **How a fact is marked** | *Measured*, with its date and the record that holds it (a stage's step or verification, a log, a `SUP-nnn`): it ran in this estate. *Read*, with its date: it was read in AWS's or OpenLineage's pages, in released code or in a policy, and nothing here ran it. *Unmeasured*: no record in this estate holds it. *Simulated*: Stage 20's runs against simulated services on a host outside this estate (its 0.8 and 0.16). A phrase in italics and quotation marks is a log's, an API's or a vendor page's own wording |
| **The picture around it** | [Stage 18](../stages/stage-18-staging-deployment-project.md) step 7.1, a Glue job's first posts and the endpoint they need; [Stage 19](../stages/stage-19-smus-native-data-product.md), a job's table as an asset and the settings kept in every stage (its decision 10); [Stage 20](../stages/stage-20-dbt-lineage.md), dbt on a worker and its events, with [its log](../../log/log-stage-20-dbt-lineage.md); [Stage 10](../stages/stage-10-orchestration-promotion.md) verification xix, a workflow that posts nothing. This file cites their steps, decisions and verifications by number, and their logs hold the runs. A platform behaviour by its id: [`AWS_SUPPLEMENT.md`](../../AWS_SUPPLEMENT.md); the network as built: [`NETWORK.md`](../../NETWORK.md); a rate: [`PRICING.md`](../../PRICING.md); an acronym: [`GLOSSARY.md`](../../GLOSSARY.md) |
| **Written** | 2026-12-03, from those stages' records and logs, from the application under `examples/app-dbt/`, and from AWS's and OpenLineage's pages read again that day (the table that closes §O); no AWS call was made for it |

| Section | Audience | What it holds |
|---|---|---|
| [§O](#o-the-pieces) | both | the path of an event, the pieces, what posts and what does not, the vendor pages behind this file |
| [§E](#e-events-and-the-names-they-carry) | both | an event's parts, the names each engine gives its jobs and datasets, the symlink that joins a dataset to an asset, the job namespace of an application |
| [§G](#g-a-glue-spark-job) | the data scientist | the job a workflow creates, its script, its identity and network, what a run posts, the other Spark surfaces |
| [§D](#d-dbt-on-athena) | the data scientist | the versions and the lock, the profile, a model as an Iceberg table, a later run's swap, descriptions, sources and tests, a source over a subscription's link, a run by hand |
| [§W](#w-dbt-in-a-workflow) | both | the procedure: what the project needs first, the package, the archive, the task, the manifest's values, the deploy and the run, the asset, the targets, a run past the worker's hour |
| [§L](#l-the-openlineage-configuration) | both | what both engines need, a Glue job's settings one by one, dbt's `openlineage.yml` and its variables, the checks after a first run, what a failed post does, turning the capture off |
| [§N](#n-the-graph-the-domain-builds) | both | the nodes and the forms an event leaves, one graph across the engines and across the accounts, a target's nodes, the portal's drawing |
| [§F](#f-a-failure-by-its-symptom) | both | each failure, how it shows and where it is read |
| [§V](#v-the-readings) | the infrastructure user | the commands that read a run, a table, an event, a node and a trail back |
| [§C](#c-cost) | both | what a run and its session bill |
| [§U](#u-what-is-unmeasured) | both | what no record in this estate holds |

---

## O. The pieces

### The path of an event

```text
a Glue Spark job, in the project's subnets        dbt-ol in a Bash task, on the worker, same subnets
  session GlueJobRunnerSession                      session AmazonMWAAServerless
  OpenLineageSparkListener, while the job runs      OpenLineage's dbt wrapper, after dbt ends
               │                                                   │
               └─────────── datazone:PostLineageEvent ─────────────┘
                                     │
                  the VPC's datazone interface endpoint
                                     │
             the domain awsds-studio, in Data Governance:
             the event, then dataset, job and job-run nodes,
             a dataset node joined to the asset of the same table
```

Each engine builds OpenLineage RunEvents in its own process and posts them itself, as the project role.
Nothing stands between the engine and the domain: Stage 20 decision 4 (a) took OpenLineage's own transport,
against the API Gateway, queue and Lambda of AWS's blog of 2025-06-24. The domain answers a post with the
event's id, processes the event (`processingStatus` `SUCCESS` or `FAILED`) and creates or versions the
nodes the event names (measured 2026-10-19, Stage 18 7.1; 2026-11-21, Stage 20 2.3 and 2.4).

### The pieces

| Piece | What it is here | Record |
|---|---|---|
| The domain | `awsds-studio` (`dzd-d8yrvx1ko7im6o`), in Data Governance ([D26](../decisions/D26-unified-studio.md)). Every event lands there, whichever account posted it, and a post shows in the poster's trail and in Data Governance's as one shared event | measured 2026-11-16, Stage 19 xxi |
| The door | `datazone:PostLineageEvent`, through the `datazone` interface endpoint of the poster's VPC: [`sandbox/egress/`](../../../terraform-live/sandbox/egress/main.tf), [`staging/egress/`](../../../terraform-live/staging/egress/main.tf) and [`production/workloads-egress/`](../../../terraform-live/production/workloads-egress/main.tf). No VPC has a route out ([D38](../decisions/D38-single-egress-hub.md)), so without the endpoint no post leaves | measured 2026-10-19, `SUP-097` |
| The permission | the project role holds `datazone:PostLineageEvent` through `SageMakerStudioProjectUserRolePolicy`; the domain checks a post against no dataset's owning project | read 2026-10-19, Stage 18 7.1; measured 2026-11-21, `SUP-402` |
| The Glue job | `<application>-<project id>`: Glue 6.0, `glueetl`, two `G.1X` workers, on the project's two network connections, created and updated by the workflow's `GlueJobOperator` task; it runs as the project role's session `GlueJobRunnerSession` | measured, `SUP-096`; Stage 20 2.3 |
| The worker | MWAA Serverless's task worker, in the project's subnets, as the project role's session `AmazonMWAAServerless`: Python 3.12.16, glibc 2.34, boto3 1.43.1, `apache-airflow` 3.0.6, no internet and no proxy; 250 MB of code and 3,600 s a task ([`serverless-workflows.md`](serverless-workflows.md) §O) | measured 2026-11-21, Stage 20 2.2 |
| dbt | dbt Core 1.11.16, `dbt-athena` 1.11.1 and `openlineage-dbt` 1.55.0, whose console command is `dbt-ol`, the wrapper; the three locked in the application's `uv.lock` | measured 2026-11-21, the task's log |
| Athena | the project's workgroup, the one its `project.athena` connection names (`workgroup-<project id>-<Tooling environment id>`): engine version 3, its output enforced under the project's `dev/sys/athena/` | measured 2026-11-21, Stage 20 2.2 |
| The product database | a Glue database of the project, `app_dbt` in the example, at the project's catalogs folder, `s3://<projects bucket>/<domain id>/<project id>/dev/data/catalogs/`; Lake Formation grants on it go to the account's `IAMPrincipals` under a condition on the session's project | measured, `SUP-184`; Stage 20 2.1 |
| The source and the asset | the database's data source imports each table as an asset (`GlueTableAssetType`), daily and on a member's run; the portal draws a graph only from an asset | measured 2026-11-21, Stage 20 2.4 |
| A space | a person's JupyterLab on the house image, where the dbt project is written and run by hand, as the project role's session `SageMaker` ([D17](../decisions/D17-interactive-vs-runtime.md)) | measured 2026-11-21, Stage 20 2.6 |
| The tools | [`awsds-workflows`](serverless-workflows.md) (`lint`, `package-task`, `scripts/space_values.py`), pinned by commit; the CI/CD CLI `aws-smus-cicd-cli` 1.0.9, through the application's `scripts/dev-cli.sh`; [`./aws/catalog.py`](../../../aws/catalog.py), whose `CT-21` to `CT-24` read the events and the nodes | [`serverless-workflows.md`](serverless-workflows.md) §T; [`catalog.md`](catalog.md) §V |

The worker's size has two readings: [`serverless-workflows.md`](serverless-workflows.md) §O gives 1 vCPU and
3 GiB, and a task's own read on 2026-11-21 gave 2 CPUs, `MemTotal` 7,952,724 kB and no cgroup limit file
(Stage 20 2.2). What the service enforces between the two is unmeasured; a `dbt build` of one model peaked
at 290,516 kB of resident memory (Stage 20 2.3).

### What posts, and what does not

| What runs | Does it post? | Record |
|---|---|---|
| A Glue Spark job that carries the listener's settings (§L) and uses Spark DataFrames | yes, while the job runs | measured 2026-10-19 (Stage 18 7.1), 2026-11-10 (Stage 19 v), 2026-11-21 (Stage 20 2.3) |
| The same job with no settings | no | measured 2026-10-25, Stage 10 xix: nine workflow runs whose Glue job carried none left no event |
| A Glue job on DynamicFrames | no: *"Dynamic DataFrames are not supported"* | read 2026-12-03, AWS's page |
| `dbt` started through the wrapper, for `run`, `seed`, `snapshot`, `test`, `build` and `retry` | yes, after dbt ends; any other command passes to `dbt` untouched | read 2026-11-16, Stage 20 0.9; measured for `build`, `run` and `debug` (Stage 20 2.3, 2.6) |
| `dbt` started by its own name | no: dbt Core's own lineage is its `manifest.json`, which it sends to no tool | read 2026-11-16, Stage 20's second question |
| A dbt seed, under the wrapper | no event, and no input edge into the model that reads it | simulated 2026-11-08, Stage 20 0.8 |
| An Athena statement by itself, from the query editor or a boto3 call | no: Athena has no row in AWS's support matrix | read 2026-11-16 |
| MWAA Serverless, a workflow and its Python or Bash tasks | no, unless a task's code calls the API | measured 2026-10-25, Stage 10 xix |
| A SageMaker processing or training job | no: neither has a row in the support matrix | read 2026-11-16 |
| A notebook on a Glue Spark session, a Visual ETL flow, the query editor on Redshift | AWS's pages: automated | read 2026-11-16 and 2026-12-03; unmeasured here (§G, §U) |
| A data source with *Import data lineage* (`glueLineageSyncEnabled`) | the crawlers that fed its tables; no project here runs a crawler | [`catalog.md`](catalog.md) §L |
| The catalog's own acts: an asset, a listing, a subscription's grant | yes, as nodes DataZone writes: `amazon.datazone.asset/<id>`, `amazon.datazone.listing/<id>`, a subscription target's node | measured 2026-11-14 (Stage 19 v), 2026-11-22 (Stage 20 5.2) |

### The vendor pages behind this file

[`REFERENCES.md`](../../REFERENCES.md) holds each page's quotations.

| Page | Read | What this file takes from it |
|---|---|---|
| AWS, [Automate lineage capture from tools](https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/datazone-data-lineage-automate-capture-from-tools.html) | 2026-10-19, 2026-11-16, 2026-12-03 | the Spark settings and what each is for, the Glue versions, a notebook's `%%configure` cell, Visual ETL, EMR's release labels |
| AWS, the lineage section's other pages: the support matrix, the `sourceIdentifier` rule, linking a node to an asset, permissions, troubleshooting, the graph | 2026-11-16, 2026-11-17 | through [`catalog.md`](catalog.md) §L |
| OpenLineage 1.55.0, the Spark integration: [its parameters](https://openlineage.io/docs/integrations/spark/configuration/spark_conf), [its transports](https://openlineage.io/docs/integrations/spark/configuration/transport), [its circuit breakers](https://openlineage.io/docs/integrations/spark/configuration/circuit_breaker) and [its Glue quickstart](https://openlineage.io/docs/integrations/spark/quickstart/quickstart_glue) | 2026-12-03 | a setting's meaning and default, the transport's parameters, the timeout a listener can be given, the form of a Glue job's `--conf` |
| OpenLineage 1.55.0, the Python client's [configuration](https://openlineage.io/docs/client/python/configuration) and the [dbt integration](https://openlineage.io/docs/integrations/dbt) | 2026-11-16 (dbt), 2026-12-03 | where the client finds its configuration, the transports' parameters, the wrapper's switches |
| OpenLineage 1.55.0's released wheels | 2026-11-16, Stage 20 0.9 | the wrapper's commands, names and exit code, the DataZone transport's behaviour |
| `dbt-athena` 1.11.1's released wheel and dbt's pages for Athena | 2026-11-16, Stage 20 0.13 | the profile's keys, the Iceberg materialization, `native_drop` |

---

## E. Events and the names they carry

### An event's parts

The domain takes OpenLineage RunEvents alone, from OpenLineage 1.22.0 onwards, each under 300 KB
([`catalog.md`](catalog.md) §L). An event names a run, the job the run belongs to, and the datasets the
run read and wrote. A dbt model's `COMPLETE` event, abridged to the parts this file reads, with `…` for
what is left out (the names as measured 2026-11-21, `SUP-391`):

```json
{
  "eventType": "COMPLETE",
  "run": {"runId": "…", "facets": {"parent": "…", "dbt_run": "…", "dbt_version": "…", "processing_engine": "…", "tags": "…"}},
  "job": {"namespace": "app-dbt-dev", "name": "awsdatacatalog.app_dbt.app_dbt.notional_by_desk.build.run"},
  "inputs": [{
    "namespace": "awsathena://athena.us-west-2.amazonaws.com",
    "name": "awsdatacatalog.app_dbt.trades",
    "facets": {"symlinks": {"identifiers": [
      {"namespace": "arn:aws:glue:us-west-2:<Sandbox>", "name": "table/app_dbt/trades", "type": "TABLE"}]}}
  }],
  "outputs": [{
    "namespace": "awsathena://athena.us-west-2.amazonaws.com",
    "name": "awsdatacatalog.app_dbt.notional_by_desk",
    "facets": {"symlinks": "…", "schema": "…", "columnLineage": "…"}
  }]
}
```

The event types are `START`, `RUNNING`, `COMPLETE` and `FAIL`. A facet is a named block of metadata on the
run, the job or a dataset: `schema` holds the columns, `columnLineage` the source columns of each output
column, `symlinks` another name of the same dataset, `dataQualityAssertions` a test's result.

### The names each engine gives

| | A Glue Spark job, through the listener | dbt on Athena, through the wrapper |
|---|---|---|
| Job namespace | `default` (measured); `spark.openlineage.namespace` names another (read 2026-12-03) | `OPENLINEAGE_NAMESPACE`, `dbt` when unset (read, Stage 20 0.9); the application sets `<application>-<stage>` |
| Job name | the value of `spark.glue.JOB_NAME` with each `-` turned to `_`, `app_dbt_<project id>`, and one job per Spark action beneath it: `app_dbt_<project id>.overwrite_by_expression.glue_catalog_app_dbt_trades` and `….atomic_replace_table_as_select.app_dbt_trades` (measured, Stage 20 2.4) | a parent job `dbt-run-<dbt project>`; a model's job `<database>.<schema>.<project>.<model>`, with `.build.run` under `dbt build` and `.build.test` for its tests, and neither suffix under `dbt run` (measured, Stage 20 2.3 and 2.6) |
| A Glue table | namespace `s3://<bucket>`, name the table's location, with a `symlinks` facet naming the Glue table | namespace `awsathena://athena.<region>.amazonaws.com`, name `awsdatacatalog.<database>.<table>`, with the same `symlinks` facet |
| An S3 path | namespace `s3://<bucket>`, name the path: the application's inbox | none: dbt reads tables |
| What marks the engine | the environment variables §L's setting adds to the event, `GLUE_VERSION` among them (read, AWS's page) | the run facets `dbt_run`, `dbt_version`, `parent`, `processing_engine` and `tags`, and no environment properties (measured, `SUP-391`) |
| Events of one run | 12 for a job with one write, 4 `START`, 4 `RUNNING` and 4 `COMPLETE` (Stage 18 7.1); 14 for the example's `load.py` (Stage 20 2.3) | 6 for a `dbt build` of one model with one test, a `START` and a `COMPLETE` for the command, the model and the model's tests; 4 for a `dbt run` (Stage 20 2.3, 2.6) |
| When the events leave | while the job runs, the first 4.7 s after the application started (Stage 18 7.1) | after dbt ends, in about 2.5 s for six events (Stage 20 3.3) |

Other adapters name their datasets otherwise, and only the Athena adapter's events carry the Glue symlink
([`catalog.md`](catalog.md) §L, "The names other adapters give their datasets").

### The symlink that joins a dataset to an asset

Both engines name the Glue table in the dataset's `symlinks` facet: namespace
`arn:aws:glue:<region>:<account>`, name `table/<database>/<table>`, type `TABLE`. The domain gives the
dataset's node the `sourceIdentifier` `arn:aws:glue:<region>:<account>:table/<database>/<table>`, the
table's ARN, and an asset a source imported from that table carries the same ARN, so the node and the asset
join ([`catalog.md`](catalog.md) §L, "How a dataset meets an asset").

- AWS's `sourceIdentifier` page reserves the symlink to an event that carries Glue's environment
  properties and gives every other dataset `<namespace>/<name>` (read 2026-11-16). The domain honoured the
  symlink in dbt's events, which carry none: the model's node is the table's ARN and dbt's input is the
  node the Spark job wrote (measured 2026-11-21, `SUP-391`).
- The account in the Glue job's symlink is `spark.glue.accountId` (§L). The account in dbt's is the
  profile's `assume_role_arn` or the answer of `sts:GetCallerIdentity`, and the wrapper leaves the symlink
  out when neither answers (read, Stage 20 0.9): the `sts` endpoint is part of the lineage path.
- A node's `DatasetForm` keeps both names as `alternateIdentifiers`, and a `ColumnLineageForm` names its
  source table by the Athena name, which the portal resolves to the table's node (measured, `SUP-391`;
  Stage 20 2.4).
- The application carries a transformer that renames each dataset in the client,
  [`app_dbt.lineage.GlueTableNames`](../../../examples/app-dbt/src/app_dbt/lineage.py), for a domain that
  would not honour the symlink (Stage 20 decision 3 (b)). No run needed it, and every stage posts the
  events as the wrapper builds them, `LINEAGE_NAMES` `as-built`.

### The job namespace of an application

A job's node is `<namespace>.<name>` ([`catalog.md`](catalog.md) §L), so runs of one dbt project posted
under one namespace share one job node, whichever account ran them. Each stage of the application
therefore posts under its own namespace (Stage 20 decision 16 (c)):

| Stage | Namespace | How it is set |
|---|---|---|
| `dev`, a run of the workflow | `app-dbt-dev` | the shell's `LINEAGE_NAMESPACE`, exported before the run |
| `dev`, a run by hand from a space | `app-dbt-by-hand` | `run-dbt.sh --namespace` |
| `staging` | `app-dbt-staging` | a literal in the manifest's stage |
| `prod` | `app-dbt-prod` | a literal in the manifest's stage |

The Glue job posts under `default` in every stage, and the project id in its name, `app_dbt_<project id>`,
separates the stages. `./aws/catalog.py`'s `CT-21` lists the last seven days' events by `processingStatus`
and job namespace: 279 events on 2026-11-24, `default` 218, `app-dbt-dev` 22, a Redshift namespace 16,
`app-dbt-prod` 12, `app-dbt-staging` 6, `app-dbt-by-hand` 4 and one posted by hand at Stage 20 3.4
(Stage 20's log).

---

## G. A Glue Spark job

### The job a workflow creates

A Glue job of an application is a task of its workflow, and the operator creates it. The `load` task of
[`app-dbt.yaml`](../../../examples/app-dbt/workflows/app-dbt.yaml), abridged:

```yaml
load:
  operator: airflow.providers.amazon.aws.operators.glue.GlueJobOperator
  job_name: app-dbt-{proj.id}
  script_location: "{proj.connection.default.s3_shared.s3Uri}app-dbt/glue/load.py"
  iam_role_arn: "{proj.iam_role_arn}"
  update_config: true
  script_args:
    "--SOURCE_PATH": "{proj.connection.default.s3_shared.s3Uri}app-dbt/inbox/"
    "--TABLE_DATABASE": "{env.PRODUCT_DATABASE}"
    "--TABLE_NAME": trades
  create_job_kwargs:
    GlueVersion: "6.0"
    WorkerType: G.1X
    NumberOfWorkers: 2
    Connections:
      Connections:
        - datazone-glue-network-connection-{env.SUBNET_AZ1}-{proj.id}-dev
        - datazone-glue-network-connection-{env.SUBNET_AZ2}-{proj.id}-dev
    DefaultArguments:
      "--custom-logGroup-prefix": datazone-{proj.id}-dev
      "--datalake-formats": iceberg
      "--conf": "<the Iceberg catalog's settings> --conf <the listener's settings, §L>"
    Tags:
      AmazonDataZoneProject: "{proj.id}"
  retries: 0
```

- **The operator** creates the job at the first run and updates it from the definition at each later one
  (`update_config: true`). It reads the job by name first, `glue:GetJob`, which the blueprint allows a
  project role only on a job tagged with its project, and a name not yet taken carries no tag. The
  project's role therefore needs the statement `GetAGlueJobNoProjectHolds`, which admits an untagged job
  whose name ends with the caller's project id: `sandbox/workflows/`'s `project_roles` in Sandbox,
  `<env>/studio/workflows.tf` in the targets ([`serverless-workflows.md`](serverless-workflows.md) §G).
- **The job's name** ends with the project id and its `Tags` carry `AmazonDataZoneProject`, the tag the
  blueprint's statements read.
- **`--conf`** is one argument. Glue takes one `--conf` key, so each further setting rides inside its
  value as ` --conf key=value`, the form OpenLineage's Glue quickstart gives. The same page: *"AWS Glue may
  ignore the properties if they are specified in the application source code."* (read 2026-12-03). The
  settings belong in the job's arguments, never in the script's `SparkSession.builder`.
- **`create_job_kwargs`** is a template field: the job's `--conf` carries the account rendered from the
  run's `ACCOUNT_ID` (measured 2026-10-19, Stage 18 4.5). Every `{env.VAR}` a workflow names is declared
  by every stage of the manifest, which the lint checks
  ([`sagemaker-application.md`](sagemaker-application.md) §W).
- **Glue 5.0 and later** carry OpenLineage's libraries (read 2026-12-03, AWS's page); the job here is 6.0
  and adds no jar.
- **Glue 6.1** sends each table write's lineage to the Glue Data Catalog's own graph by default, and AWS's
  migration page tells a job that posts to DataZone to remove *"the Amazon DataZone properties"* (read
  2026-12-01; [`catalog.md`](catalog.md) §L, "The Glue Data Catalog's lineage"). The jobs here stay on 6.0
  until Stage 20's pass 9 reads both graphs and decision 18 is taken.

### The script

[`load.py`](../../../examples/app-dbt/glue/load.py) reads every CSV under `--SOURCE_PATH` into a DataFrame,
writes it as the Iceberg table `glue_catalog.<database>.<table>` with
`trades.write.format("iceberg").mode("overwrite").saveAsTable(name)`, and reads the table back to compare
its count. What makes its lineage:

- **Spark DataFrames and Spark SQL.** The listener captures those alone; AWS's page excludes DynamicFrames
  (read 2026-12-03).
- **A write through the Spark catalog `glue_catalog`**, Iceberg's `GlueCatalog` over the account's Glue
  Data Catalog, declared in the same `--conf`. The write is the job's own `glue:CreateTable`, under the
  database's conditioned `CREATE_TABLE`, and the event's output carries the Glue symlink (measured
  2026-11-21, Stage 20 2.3). A second run is an `UpdateTable`: the data is replaced and the table kept
  (Stage 20 2.5).
- **A job that writes an S3 path alone** posts S3 datasets, none of which is an asset, so the portal draws
  nothing (measured 2026-10-19, Stage 18 7.1).
- **The table's files** land at the database's location followed by the table's name, whatever
  `warehouse` the `--conf` names: `…/dev/data/catalogs/trades` (measured 2026-11-10, Stage 19's log;
  2026-11-21, Stage 20 2.3).

### The identity and the network

The job runs as the project role's session `GlueJobRunnerSession` (`SUP-096`), on the project's two Glue
network connections, from an address in the project's subnets. Its session carries the project's context,
so the database's conditioned Lake Formation grants answer it (Stage 20 0.7). It calls `glue` and
`datazone` through the VPC's interface endpoints (measured in the trail, Stage 20 2.3), vends its Lake
Formation credentials through `lakeformation`'s, and reaches S3 through the gateway endpoint
([`NETWORK.md`](../../NETWORK.md)).

### What a run posts, and where it shows

| Reading | Value | Record |
|---|---|---|
| The driver's line for each event | *"Successfully posted a LineageEvent: \<id\> in Domain: \<domain id\>"*, in the log group `datazone-<project id>-dev/error`, the job's `--custom-logGroup-prefix` | measured 2026-10-19, Stage 18 7.1 |
| A job with one write | 12 events, 4 `START`, 4 `RUNNING` and 4 `COMPLETE`, for the job and four of its Spark sub-jobs | Stage 18 7.1 |
| The example's `load.py` | 14 events a run, under `default`, from `app_dbt_<project id>` | measured 2026-11-21, Stage 20 2.3 and 2.5 |
| `app-etl`'s job | 92 events in Sandbox once the table was an asset; 69 in Production and 46 in Staging | Stage 19 v (2026-11-10) and xxi (2026-11-16) |
| The task's duration | `load` 103 s, 76 s of them the Glue run's execution; a second run 219 s and 173 s | Stage 20 2.3 and 2.5 |
| The trail | `CreateTable` through `glue`'s endpoint and one `PostLineageEvent` per event through `datazone`'s, each as `GlueJobRunnerSession` | Stage 20 2.3 |

### The other Spark surfaces

AWS's page gives the same listener for other surfaces (read 2026-12-03). No record here holds a run of
any of them.

| Surface | What AWS's page gives |
|---|---|
| A notebook on a Glue Spark session | a `%%configure --name <compute> -f` cell holding the same `--conf` value, the compute `project.spark.compatibility` or `project.spark.fineGrained`. *"Sessions in notebooks does not have a concept of a job. You can map the Spark executions to lineage events by generating a unique job name for the notebook."* The capture is automated when the notebook is scheduled with a workflow, *"in shared environment using remote workflows"*. A session bills per DPU-hour while it lives (`SUP-368`) |
| A Visual ETL flow | the settings *"are automatically added to the job being executed"*, after *Save to Project* and *Run*, with the job named `${projectId}.${pathToNotebook}`. The support matrix gives Glue's compatibility mode as automated and the fine-grained mode as *"Not supported"* (read 2026-11-16) |
| EMR Serverless from 7.5, EMR on EC2 from 7.11, EMR on EKS from 7.12 | the same listener and transport as Spark properties; `spark.glue.accountId` when Glue is the metastore; for EMR Serverless a `spark.jars` naming `/usr/share/aws/datazone-openlineage-spark/lib/DataZoneOpenLineageSpark-1.0.jar` |
| A job in another Region than the domain | `spark.openlineage.transport.region`, the domain's Region. Every job here and the domain are in `us-west-2` |

---

## D. dbt on Athena

dbt is a client: it compiles each model to SQL, sends the SQL to an engine and keeps no data itself. Here
the engine is Athena over the project's Glue Data Catalog, through the adapter `dbt-athena` (Stage 20
decision 1 (a)); Redshift and Glue's Spark are a later revision's.

### The versions and the lock

[`pyproject.toml`](../../../examples/app-dbt/pyproject.toml) names the three packages by range,
`dbt-core>=1.11,<1.12`, `dbt-athena>=1.11,<1.12` and `openlineage-dbt>=1.55,<2`, under
`requires-python = ">=3.12,<3.13"`, the worker's Python, and `uv.lock` holds dbt-core 1.11.16, `dbt-athena`
1.11.1 and OpenLineage 1.55.0 among 84 packages since 2026-11-18 (86 at Stage 20 0.15).

- **The archive** leaves out what the worker pre-installs, boto3 and botocore among them, so the adapter
  and the transport call AWS with the worker's boto3 1.43.1. The DataZone transport needs boto3:
  *"The `AmazonDataZoneTransport` requires `boto3` package to be additionally installed."* (OpenLineage's
  client page, read 2026-12-03).
- **dbt Core 1.12** does not build into an archive today. dbt-core 1.12.8 requires
  `dbt-core-experimental-parser` from 2.0.11, and PyPI holds every release of it from `2.0.0a5` to 2.0.15,
  of 2026-12-03, as a source distribution alone, while `package-task` installs wheels alone (read
  2026-11-16, 2026-12-01 and 2026-12-04, Stage 20 0.10 and its log). dbt
  Core 1.11's critical support ends on 2026-12-18, and the next reading is 2026-12-15
  ([`waiting-on-the-user.md`](../waiting-on-the-user.md)).

### The profile

[`profiles.yml`](../../../examples/app-dbt/src/app_dbt/project/profiles.yml) holds no value of an account
or a stage. One output serves every stage, and what differs between stages arrives through `env_var()`:

```yaml
app_dbt:
  target: dev
  outputs:
    dev:
      type: athena
      database: awsdatacatalog
      threads: 1
      region_name: "{{ env_var('AWS_DEFAULT_REGION') }}"
      schema: "{{ env_var('APP_DBT_DATABASE') }}"
      work_group: "{{ env_var('APP_DBT_WORKGROUP') }}"
      s3_data_dir: "{{ env_var('APP_DBT_DATA_DIR') }}"
```

| Key | What it means on Athena | Record |
|---|---|---|
| `database` | Athena's data catalog, `awsdatacatalog`: dbt's database is not the Glue database | the events' names, Stage 20 2.3 |
| `schema` | the Glue database, the product database of the stage | the same |
| `work_group` | the project's workgroup. The adapter calls `athena:GetWorkGroup` to learn whether the workgroup enforces an output location; `skip_workgroup_check: true` leaves the call out | read, Stage 20 0.13; the call measured in the trail, 2.3; the switch simulated, 0.16 |
| no `s3_staging_dir` | the adapter does not require it: no statement carries a `ResultConfiguration`, and the workgroup's enforced output places the query results | simulated, 0.16; measured, 2.3 |
| `s3_data_dir` | the root of an Iceberg table's location, which the adapter writes itself: `<s3_data_dir><schema>/<table>/<uuid>`. `run-dbt.sh` sets it to the product database's own location, read from Glue | read, 0.13; measured, 2.3 |

### A model as an Iceberg table

```sql
{{ config(materialized='table', table_type='iceberg', native_drop=true) }}

select desk, round(sum(price * quantity), 2) as notional
from {{ source('app_dbt', 'trades') }}
group by desk
```

- **Iceberg through Athena engine version 3**, as a table or an incremental materialization (dbt's page,
  read 2026-11-16); the example is a table. The materialization refuses a naming without `unique` and any
  `external_location` (read, Stage 20 0.13).
- **The table's files** land at `…/dev/data/catalogs/<database>/<table>/<uuid>`, inside the `dev/` prefix
  the project's creation registers with Lake Formation; the Glue job's table sits beside it at
  `…/dev/data/catalogs/<table>` (measured 2026-11-21, Stage 20 2.3).
- **`native_drop=true`** keeps the worker off the data ([D28](../decisions/D28-workflow-contract.md)).
  With it the adapter drops an Iceberg table by an Athena statement and skips its own S3 deletion before a
  create. By default it lists the new location in S3 and deletes what it finds, and drops a relation by
  deleting every object under the table's location and calling `glue:DeleteTable`, as the caller and
  outside Lake Formation's vending (read, Stage 20 0.13). A Hive table has no drop by statement.
- **A first run** sends three statements: the create (`DDL`), a constant `SELECT` that carries the row
  count, and the test's query, each under the workgroup's enforced output (measured, Stage 20 2.3).
- **Athena** acts for the caller. The trail holds `CreateTable` and `GetDataAccess` as the task's session,
  invoked by `athena.amazonaws.com`: Lake Formation vends the data access to Athena, and the dbt client
  itself made no S3 call (measured, Stage 20 2.3; simulated, 0.16).
- **The grants** are the database's, never dbt's: *"dbt doesn't manage Lake Formation permissions"* (dbt's
  page, read 2026-11-16). The portal's *Create database* gives the account's `IAMPrincipals`, under the
  project's condition, `CREATE_TABLE`, `DESCRIBE` and `DROP` on the database and `ALTER`, `DELETE`,
  `DESCRIBE`, `DROP`, `INSERT` and `SELECT` on its tables (measured 2026-11-21, Stage 20 2.1).

### A later run's swap

On a table that exists, the materialization creates `<table>__ha`, renames the table to `<table>__bkp`,
renames the new one into place and drops the backup (read, Stage 20 0.13; measured 2026-11-21, 2.5).

- **Each rename** is a create and a delete. The trail holds an `UpdateTable` refused
  `UnsupportedOperationResponse`, *"RenameTable endpoint is not supported for Glue Catalog."*, then a
  `CreateTable` of the new name and a `DeleteTable` of the old, each invoked by `athena.amazonaws.com`,
  while every statement reads `SUCCEEDED` (`SUP-400`). A refusal in the trail beside a run that succeeded
  is this one.
- **The table** is a new Glue object at a new location after each run, with the first table's Lake
  Formation grants; the bucket's versioning keeps the earlier run's files as noncurrent versions.
- **The asset** keeps its id and takes a new revision, naming the new location, at the source's next run.
- **The graph** keeps its nodes: a dataset node is the table's ARN, which names the table and not its
  location, and each run adds its job runs under the same jobs and a version to each node.

### Descriptions, sources and tests

| dbt's feature | What it writes | Where it shows in the catalog | Record |
|---|---|---|---|
| `persist_docs` (`relation: true`, `columns: true`, in [`dbt_project.yml`](../../../examples/app-dbt/src/app_dbt/project/dbt_project.yml)) | the adapter's `glue:UpdateTable`: the model's and its columns' descriptions as the Glue table's comments | the asset's `GlueTableForm`, `tableDescription` and each `columnDescription`, at the source's next import; the asset's own `description` stays empty | measured 2026-11-21, Stage 20 2.4 (xvi) |
| A source's descriptions (`sources.yml`) | nothing in Glue: `persist_docs` writes a model's alone | the lineage node's `DatasetSchemaForm` alone | measured, Stage 20 2.4 |
| A test (`data_tests`), run by `dbt build` after its model | a `dataQualityAssertions` facet in the test's event | the model's node, as `DataQualityResultForm`; the asset's *Data quality* tab stays empty | measured, Stage 20 2.4 (vii) |
| A test that fails | dbt's exit code 1, which is the wrapper's, the script's and the task's; three `START`, one `COMPLETE` and two `FAIL` events | the test's job run, `FAIL` | simulated, Stage 20 0.16 |
| A seed | no event, and no input edge into the model that reads it | nowhere | simulated, Stage 20 0.8 |
| `dbt docs` | dbt's own graph, from `manifest.json`: models alone, no Glue job, no asset | outside the catalog ([`catalog.md`](catalog.md) §L) | read 2026-11-16; not run here |

The source is declared in the model's own database, `schema: "{{ target.schema }}"`, so the Glue job's
table and the model's sit in one Glue database and one data source imports both.

### A source over a subscription's link

A subscription's fulfilment writes a resource link in the consumer's database, and a model can read it as
a source. Measured on 2026-11-22 with `app_dbt.trades_notional`, a link to Production's
`app_etl.trades_notional`, on a branch no tag carries (Stage 20 5.1 to 5.3):

- **The read** ran under the subscription's grant. Production's trail holds `GetDataAccess`, `SELECT` on
  Production's table, for `requesterService` `ATHENA`, its principal the consumer's project role in the
  session `AmazonMWAAServerless`.
- **The event** names the link, in the consumer's catalog: `awsdatacatalog.app_dbt.trades_notional`, its
  symlink `table/app_dbt/trades_notional`. The node of that ARN is the subscription target's, which the
  grant's completion wrote, and its upstream is the listing's node: one graph from Production's Spark job
  to the dbt job, with no transformer (`SUP-391`).
- **A link** reads `TableType` present and empty. A `build` beside it runs, since the adapter reads only
  the relations of its own models; `dbt docs generate` over the schema fails while the link stands, on
  *"Table type cannot be None for table …"* (`SUP-453`).
- The run posted ten events for two models and two tests, peaked at 316,152 kB and took 58 s.

### A run by hand from a space

The space's terminal holds the project role's credentials, so the same script runs there, from the
archive unpacked beside the space's own Python, under a namespace of its own:

```bash
mkdir -p /tmp/app-dbt-hand && python3 -m zipfile -e code/app-dbt.zip /tmp/app-dbt-hand
export ATHENA_WORKGROUP=<the project's workgroup>
PYTHONPATH=/tmp/app-dbt-hand bash /tmp/app-dbt-hand/run-dbt.sh --region us-west-2 --account "$ACCOUNT_ID" --database app_dbt --workgroup "$ATHENA_WORKGROUP" --domain "$LINEAGE_DOMAIN" --names "$LINEAGE_NAMES" --namespace app-dbt-by-hand -- debug
```

The dbt command follows `--`, `build` when none is given. The archive's compiled modules are the
worker's, so the space runs Python 3.12 on Linux x86_64. Measured on 2026-11-21 (Stage 20 2.6):

- `debug` posts nothing, *"This dbt command produces no lineage; running it without OpenLineage events"*,
  and ends on *"All checks passed!"*: the check of the profile and of the connection before a first run.
- `run` posted four events as the project role's session `SageMaker`, through the space's VPC endpoints.
  The domain names the person's profile (type `SSO`) as the events' creator, where a workflow's carry the
  role's (type `IAM`).
- The run joins the workflow's graph as a job of its own, `app-dbt-by-hand.<model's job>`, between the same
  dataset nodes: the namespace is what separates a person's run from the workflow's.
- A run by hand moves the table to a new location, as any later run does.

---

## W. dbt in a workflow

No operator of the service runs dbt. The form here is one `BashOperator` task on the worker, started from
an archive that carries dbt, its adapter and the wrapper (Stage 20 decision 2 (a)). A Bash task's
`python3` is a process of its own whose path starts with the archive, so dbt meets its own dependencies;
in a Python task the worker's pre-installed packages win over the archive's copies, and Airflow 3.0.6's
constraints pin `click`, `protobuf` and `sqlparse` below dbt-core 1.11's floors (Stage 20's fourth
question). The steps below build `app-dbt`; another application follows them with its own names.

### What the project needs first

| What | How | By whom |
|---|---|---|
| The application's `dev` project in Sandbox | the portal, from the profile `experimentation` | the data scientist |
| The product database | the portal, the project's *Data → Catalogs → AwsDataCatalog → Create database*. It deploys a `DataLake` environment, the database at the project's catalogs folder, the conditioned Lake Formation grants and a daily data source (`SUP-184`; Stage 20 2.1). A refusal that names the project profile is `SUP-390` | the data scientist |
| The Glue task's grant | the project role's name in `sandbox/workflows/`'s `project_roles`, planned and applied after the project exists ([`serverless-workflows.md`](serverless-workflows.md) §G). The dbt task calls none of that policy's actions | the infrastructure user, `InfrastructureAccess` in Sandbox (`awsds-infra-sandbox-1`) |
| The endpoints | `sandbox/egress/` up: `athena`, `glue`, `lakeformation`, `sts` and `datazone` are in its always-on set, and the `mwaa` group serves the deploy from a space | the infrastructure user: `make hub-up`, then `make up ENV=sandbox ONLY=egress GROUPS=mwaa` |
| A space with the application's tree | JupyterLab on the house image, the checkout by `git clone` or as a tar ([`sagemaker-application.md`](sagemaker-application.md) §D) | the data scientist |

The dbt task itself needs no grant written for it: on 2026-11-21 its Athena, Glue and DataZone calls met no
refusal as the project role (Stage 20 2.3).

### The package

```text
<application>/
├── pyproject.toml, uv.lock       dbt-core, dbt-athena and openlineage-dbt, by range and by lock
├── src/<package>/
│   ├── project/                  the dbt project, as package data: dbt_project.yml, profiles.yml, models/
│   ├── bin/dbt                   dbt Core's console script, stored executable
│   └── lineage.py                the transformer of §E, optional
├── code/run-dbt.sh               what the Bash task calls, stored executable
├── glue/load.py                  the Glue task's script
├── workflows/<application>.yaml  the tasks
└── manifest.yaml                 the storage items, the workflows, the stages and their variables
```

- **The dbt project** is package data, so the archive holds it beside dbt and the script finds it by
  importing the package. dbt writes `target/` and `logs/` beside the project it runs, so the script copies
  the project to a temporary folder first.
- **The package** carries dbt Core's own console script,
  [`bin/dbt`](../../../examples/app-dbt/src/app_dbt/bin/dbt). The wrapper starts `dbt` by name as a
  subprocess, and `package-task` removes console scripts. The file is a Python script on purpose: the
  wrapper reads dbt's version from a Python script without starting it, and runs `dbt --version` on a shell
  script, 1.9 s and a request to PyPI (simulated, Stage 20 0.16). It travels inside the package because
  dbt-core installs a folder `dbt/` at the archive's root, where `--include` would put a file of that name
  (Stage 20 0.15).
- **Both scripts** are committed with the executable bit, `git update-index --chmod=+x <file>` where the
  file system keeps none, since `package-task` copies a file's mode into the archive.

### The archive

`awsds-workflows` builds the archive from the uv project, at the commit the pipeline pins
([`serverless-workflows.md`](serverless-workflows.md) §T and §C), from the application's folder:

```bash
TOOL="awsds-workflows @ https://github.com/felipenoris/awsds-workflows/archive/4401f91ffdf3b742c231e08bfe3443b05de4afec.zip"
uvx --from "$TOOL" awsds-workflows lint .
uvx --from "$TOOL" awsds-workflows package-task . code/app-dbt.zip --platform x86_64-manylinux_2_28 --include code/run-dbt.sh
python3 -c 'import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); print(len(z.infolist()), sum(i.file_size for i in z.infolist()), [oct(z.getinfo(n).external_attr >> 16) for n in ("run-dbt.sh", "app_dbt/bin/dbt")])' code/app-dbt.zip
```

- **The platform** is `x86_64-manylinux_2_28`: the wrapper imports OpenLineage's SQL parser, whose only
  Linux x86_64 wheel asks for glibc 2.28, and the worker reads glibc 2.34 (Stage 20 0.15 and 2.2).
- **The check** prints the entries, the unzipped bytes and `['0o100755', '0o100755']`. The pipeline's
  build of 2026-11-23 held 5,102 entries, 26,129,230 bytes and 82,844,337 unzipped, against the worker's
  250 MB (Stage 20's log).
- **The pipeline's `build-task-code`** runs `chmod 0755 code/run-dbt.sh` before `package-task` and fails
  on another mode: the runner's checkout left the file at `0777`, and `v0.1.0`'s pipeline stopped on
  *"FATAL: run-dbt.sh at mode 0o100777"* (measured 2026-11-23, Stage 20's log).
- **The archive** is out of git (`code/*.zip` in `.gitignore`) and is rebuilt at a change of the lock, of
  the dbt project or of the script.

### The task

The `transform` task of [`app-dbt.yaml`](../../../examples/app-dbt/workflows/app-dbt.yaml):

```yaml
transform:
  operator: airflow.providers.standard.operators.bash.BashOperator
  dependencies: [load]
  bash_command: "bash /usr/local/airflow/dags/run-dbt.sh --region '{domain.region}' --account '{env.ACCOUNT_ID}' --database '{env.PRODUCT_DATABASE}' --workgroup '{proj.connection.project.athena.workgroupName}' --domain '{env.LINEAGE_DOMAIN}' --names '{env.LINEAGE_NAMES}' --endpoint '{env.LINEAGE_ENDPOINT}' --attempts '{env.LINEAGE_ATTEMPTS}' --namespace '{env.LINEAGE_NAMESPACE}'"
  retries: 0
```

- **The command** starts `bash` on the script's full path. The worker extracts the archive to
  `/usr/local/airflow/dags`, and the mode the extraction leaves on the file then plays no part.
- **Each value** sits in single quotes, and the command never ends in `.sh`, which the operator reads as
  the name of a template file (Stage 20 0.1).
- **The values** travel on the command line. `{domain.region}` and
  `{proj.connection.project.athena.workgroupName}` are the CLI's, resolved at the deploy (Stage 20
  decision 17 (b)); each `{env.VAR}` is a stage variable, filled at every run the CLI starts. The CLI 1.0.9
  sets no environment variable on a workflow: a CLI-made workflow's Bash task read 36 variable names,
  `PYTHONPATH` and `TMPDIR` among them and none of the application's (measured 2026-11-21, Stage 20 2.2).
- **`dependencies: [load]`** orders the model after the Glue task that writes its source, and
  **`retries: 0`** is the lint's rule for every task ([`sagemaker-application.md`](sagemaker-application.md)
  §W).

### What `run-dbt.sh` does

[`run-dbt.sh`](../../../examples/app-dbt/code/run-dbt.sh) takes the options above and, after `--`, the dbt
command, `build` when none is given:

1. It copies the package's `project/` to a `mktemp -d` folder.
2. It puts the folder of the `dbt` console script first on `PATH`: the package's own when the extraction
   kept its mode, else a copy it marks executable.
3. It exports `AWS_DEFAULT_REGION`, `DO_NOT_TRACK=1` (dbt's telemetry waits up to 5 s a send),
   `OPENLINEAGE_NAMESPACE`, the profile's `APP_DBT_DATABASE` and `APP_DBT_WORKGROUP`, and
   `AWS_MAX_ATTEMPTS` when `--attempts` names a number.
4. It reads the product database's location with `glue:GetDatabase` and exports it as `APP_DBT_DATA_DIR`,
   the profile's `s3_data_dir`.
5. It writes `openlineage.yml` in the temporary folder and names it in `OPENLINEAGE_CONFIG` (§L).
6. It runs the wrapper, `python3 -c 'import sys; from openlineage.dbt import main; sys.exit(main())'`,
   with the dbt command, `--project-dir` and `--profiles-dir`, as the child of a process that prints the
   peak resident memory and the exit code.

| Exit code | When |
|---|---|
| 2 | an option it does not know, one left out or without a value, or a `--names`, `--endpoint`, `--attempts` or `--namespace` outside its forms |
| 3 | the product database has no location in Glue |
| 1 | `glue:GetDatabase` refused or unanswered, before dbt starts |
| dbt's | past those, the wrapper's code, which is dbt's: 1 when a model or a test fails. A failed post leaves it alone (§L) |

A good run's log, in order (measured 2026-11-21, Stage 20 2.3): *"run-dbt.sh: dbt from
/usr/local/airflow/dags/app_dbt/bin, this script executable"*; the line of the values it ran with;
*"Running OpenLineage dbt wrapper version 1.55.0"*; *"Running with dbt=1.11.16"*; *"Registered adapter:
athena=1.11.1"*; *"Done. PASS=2 WARN=0 ERROR=0 SKIP=0 NO-OP=0 TOTAL=2"*; one *"Successfully posted a
LineageEvent: … in Domain: dzd-d8yrvx1ko7im6o"* per event; *"Emitted 6 OpenLineage events"*; *"Underlying
dbt execution returned 0"*; *"run-dbt.sh: peak memory 290516 kB, exit code 0"*.

### The manifest's values

[`manifest.yaml`](../../../examples/app-dbt/manifest.yaml) names the archive as the workflow's code
(`code: code/app-dbt.zip`, the storage item `code` holding the archive alone) and gives each stage the
variables the workflows read:

| Variable | What reads it | `dev` | `staging` and `prod` |
|---|---|---|---|
| `SUBNET_AZ1`, `SUBNET_AZ2` | the Glue job's network connections | the space's values, by `space_values.py` | `${<PREFIX>_SUBNET_AZ1}` and `_AZ2`, which the leg fills from the deployment project |
| `ACCOUNT_ID` | the Glue job's `spark.glue.accountId`; the script's `--account` | the space's value | `${<PREFIX>_ACCOUNT_ID}`, the leg's |
| `PRODUCT_DATABASE` | both tasks | the literal `app_dbt` | the same literal |
| `LINEAGE_DOMAIN` | `--domain`, the transport's `domainId` | `$DOMAIN_ID` | `${DOMAIN_ID}` |
| `LINEAGE_NAMES` | `--names` | `as-built` | the literal `as-built` |
| `LINEAGE_ENDPOINT` | `--endpoint` | `default` | the literal `default` |
| `LINEAGE_ATTEMPTS` | `--attempts` | `default` | the literal `default` |
| `LINEAGE_NAMESPACE` | `--namespace` | `app-dbt-dev` | the literals `app-dbt-staging` and `app-dbt-prod` |

- **Every stage** declares every `{env.NAME}` a workflow reads, since the deploy resolves every workflow
  the manifest names; the application's `tests/test_manifest.py` holds each stage to the list.
- **The CLI** refuses a manifest whose `${VAR}` is unset or empty, the stage the command does not target
  included, so a switch at rest holds the word `default`.
- **A switch turned between two runs in `dev`** is an `export` and a `run`, never a deploy: the CLI fills
  each `{env.VAR}` from the shell at every run it starts, and a run spends none of the workflow's 50
  versions.
- **The catalog block** is `enabled: true`, `connectionName: project.default_lakehouse` and
  `skipPublish: true`: a release carries the assets' curation to each target and lists nothing (Stage 20
  decision 14).

### The deploy and the runs from a space

In a JupyterLab space of the `dev` project, the tree unpacked with its archive
([`sagemaker-application.md`](sagemaker-application.md) §D holds each step's reasons and the `NO_PROXY`
names):

```bash
git clone --depth 1 https://github.com/felipenoris/awsds-workflows /tmp/awsds-workflows
/opt/conda/bin/python /tmp/awsds-workflows/scripts/space_values.py > /tmp/space_values.json
eval "$(/opt/conda/bin/python -c 'import json; v = json.load(open("/tmp/space_values.json")); print("\n".join("export %s=%s" % p for p in (("DOMAIN_ID", v["DOMAIN_ID"]), ("DOMAIN_REGION", v["REGION"]), ("SUBNET_AZ1", v["SUBNET_AZ1"]), ("SUBNET_AZ2", v["SUBNET_AZ2"]), ("ACCOUNT_ID", v["ACCOUNT_ID"]))))')"
export DEV_PROJECT_NAME=<the dev project>
export LINEAGE_DOMAIN="$DOMAIN_ID" LINEAGE_NAMES=as-built LINEAGE_ENDPOINT=default LINEAGE_ATTEMPTS=default
export LINEAGE_NAMESPACE=app-dbt-dev
scripts/dev-cli.sh deploy --manifest manifest.yaml --targets dev --skip-validation --no-events
scripts/dev-cli.sh run --manifest manifest.yaml --targets dev --workflow app-dbt-probe
scripts/dev-cli.sh run --manifest manifest.yaml --targets dev --workflow app-dbt
```

- **The deploy** copies the files under the project's `shared/app-dbt/` and creates both workflows. It
  printed *"aws-smus-cicd-cli 1.0.9 on /opt/awsds/venv/bin/python"*, uploaded one copy of the archive per
  `workflow.create` under `shared/operatorFiles/`, and ended on *"Deployment completed successfully!"*
  with both workflows `READY` (measured 2026-11-21, Stage 20 2.2).
- **The probe** goes first. [`app-dbt-probe`](../../../examples/app-dbt/workflows/app-dbt-probe.yaml) is
  one inline Bash task with no archive: it prints the worker's tools, glibc, memory and distributions,
  then tries `sts:GetCallerIdentity`, `athena:GetWorkGroup`, `glue:GetDatabase`, a `SELECT 1`, a count of
  the source table and `datazone:ListLineageEvents`, each once, each answer or `REFUSED` on one line, and
  ends `SUCCESS` whatever a call answered. Its count of `trades` reads `TABLE_NOT_FOUND` before the first
  run of `app-dbt`.
- **`run`** returns once the service accepts the start, after refusals of `ListTagsForResource` on other
  projects' workflows that change nothing. The run's state lags its tasks by about two and a half minutes
  (measured 2026-11-21, Stage 20 2.5); §V reads a run back.
- **A workflow the CLI made** is read in the portal and never saved or run there
  ([`sagemaker-application.md`](sagemaker-application.md) §D).
- **Every portal tab** is closed before `make down ENV=sandbox`.

### The asset that gives the graph

The events of a first run name tables no asset describes yet, and the portal draws a graph only from an
asset. The database's source imports the tables at its daily run, or when a member runs it in the portal,
the project's *Manage → Data sources*. On 2026-11-21 the run of 04:14 UTC posted its events, the source's
run of 04:34 added both assets, and the asset's *Lineage* tab then drew one graph (Stage 20 2.4): the
domain keeps the nodes of events posted before the asset exists.

### The targets

A release carries the application to `deploy-staging` and `deploy-production` through the template's
pipeline ([`sagemaker-application.md`](sagemaker-application.md) §P and §T). What a dbt application adds to
that runbook's §S, each applied by the infrastructure user before the first tag:

| What | Where |
|---|---|
| The product database in each deployment project: a `DataLake` environment, `aws datazone create-environment --domain-identifier <domain> --project-identifier <project> --environment-configuration-id <the profile's DataLake configuration> --environment-blueprint-identifier <the DataLake blueprint> --name deploy-<env>-<application> --user-parameters name=glueDbName,value=<database>` | Staging and Production, a write (Stage 20 8.3, 2026-11-19) |
| The deploy role's read of the product tables | `staging/studio/`'s `product_databases` and both `foundation/` slices' `deployment_product_databases`, after the database exists |
| The chains that start the workflows | `staging/chains/` and `production/chains/` |
| `athena` in the targets' endpoint lists | `staging/egress/` and `production/workloads-egress/`, there since Stage 20 decision 15 (a), beside `glue`, `lakeformation`, `sts` and `datazone` |

Measured on 2026-11-23 with `v0.1.1` (Stage 20's log):

- Each target's run posted six dbt events, each `SUCCESS`, under `app-dbt-staging` and `app-dbt-prod`,
  as its deployment project's role through its own VPC's `datazone` endpoint, beside the Glue job's under
  `default`.
- **A target's first import** creates no asset (`SUP-369`): the leg's `*-catalog` job runs the project's
  source, which creates the two assets, then imports again, *"0 created, 2 updated"*.
- Production's bootstrap and its catalog job each run `app-dbt`, so a release there ends on the second
  run's swap.
- A target's job and table nodes are its own; what its asset node hangs from is §N's.

### A run past the worker's hour

A task is capped at 3,600 s, and no pass measured a dbt run past it. The forms that carry one further, a
processing job behind a waiting task, several Bash tasks each building a part of the project, and a Glue
job as dbt's runtime, are desk readings in [`catalog.md`](catalog.md) §L, "A dbt run past the worker's
hour".

---

## L. The OpenLineage configuration

### What both engines need

| Requirement | A Glue Spark job | dbt on the worker | Record |
|---|---|---|---|
| An OpenLineage producer | the listener built into Glue 5.0 and later | `openlineage-dbt` in the archive; the DataZone transport exists from OpenLineage 1.33.0 | read 2026-12-03 and 2026-11-16 |
| The right to post | the project role's `datazone:PostLineageEvent` (`SageMakerStudioProjectUserRolePolicy`), as `GlueJobRunnerSession` | the same statement, as `AmazonMWAAServerless` | read 2026-10-19; measured, Stage 20 2.3 |
| A path to the domain | the `datazone` interface endpoint of the VPC the engine runs in, which answers for `datazone.us-west-2.amazonaws.com` and `datazone.us-west-2.api.aws` | the same endpoint | measured 2026-10-19, Stage 18 7.1 |
| The domain | `spark.openlineage.transport.domainId` | `domainId` in `openlineage.yml` | below |
| The account of the Glue Data Catalog, for the symlink | `spark.glue.accountId` | the caller's, from `sts:GetCallerIdentity` through the `sts` endpoint | §E |
| An asset over the table, for the portal's graph | the database's source imports it | the same | §W |

Nothing is switched on in the domain: its event list read empty until the first job posted, and each post
since was taken (measured 2026-10-18 and 2026-10-19; [`catalog.md`](catalog.md) §L). The domain takes
RunEvents alone, from OpenLineage 1.22.0, each under 300 KB.

### A Glue job's settings

The settings ride in the job's `--conf` argument, after the Iceberg catalog's, in the workflow's
`create_job_kwargs` (§G). They stand in every stage (Stage 19 decision 10). One setting per line:

```text
--conf spark.extraListeners=io.openlineage.spark.agent.OpenLineageSparkListener
--conf spark.openlineage.transport.type=amazon_datazone_api
--conf spark.openlineage.transport.domainId={domain.id}
--conf spark.glue.accountId={env.ACCOUNT_ID}
--conf spark.openlineage.facets.custom_environment_variables=[AWS_DEFAULT_REGION;GLUE_VERSION;GLUE_COMMAND_CRITERIA;GLUE_PYTHON_VERSION;]
--conf spark.openlineage.columnLineage.datasetLineageEnabled=True
--conf spark.glue.JOB_NAME=app-dbt-{proj.id}
```

| Setting | What it does | Source |
|---|---|---|
| `spark.extraListeners` | registers the listener: *"OpenLineageSparkListener will be created and registered with Spark's listener bus"* | AWS's page |
| `spark.openlineage.transport.type` | names the transport that posts to `PostLineageEvent`. OpenLineage's default is `console`, which prints the events | AWS's page; OpenLineage's parameters page |
| `spark.openlineage.transport.domainId` | *"establishes the domain to which the API transport will submit the lineage events to"*; `{domain.id}` is the CLI's, resolved at the deploy | AWS's page |
| `spark.glue.accountId` | *"Account Id of the Glue Data Catalog where the metadata resides. This account id is used to construct Glue ARN in lineage event."* The stage's `ACCOUNT_ID` fills it | AWS's page |
| `spark.openlineage.facets.custom_environment_variables` | adds the named environment variables to the event, which AWS's `sourceIdentifier` rule reads to treat the event as Glue's. OpenLineage 1.55.0's parameters page lists no setting of this name, its nearest being `spark.openlineage.facets.variables` | AWS's page; OpenLineage's parameters page |
| `spark.openlineage.columnLineage.datasetLineageEnabled` | *"Makes the dataset dependencies to be included in their own property `dataset` in the column lineage pattern."* Its default is `false`, and OpenLineage recommends `true` | OpenLineage's parameters page |
| `spark.glue.JOB_NAME` | *"Job name of the lineage event"*. The job's node takes it with each `-` turned to `_` (measured, Stage 18 7.1) | AWS's page |

Settings the pages give and no job here carries (read 2026-12-03):

| Setting | What it does |
|---|---|
| `spark.openlineage.transport.region` | the domain's Region, when it differs from the job's (AWS's page) |
| `spark.openlineage.namespace` | *"The default namespace to be applied for any jobs submitted"*; without it the jobs here post under `default` (measured) |
| `spark.openlineage.appName` | *"Custom value overwriting Spark app name in events"* |
| `spark.openlineage.circuitBreaker.timeoutInSeconds` and the other circuit breakers | a cap on the time OpenLineage's code may take, from OpenLineage 1.9.0. With none set, an unreachable endpoint held the listener about 33 s per attempt (`SUP-097`) |
| `spark.openlineage.facets.<facet name>.disabled` | leaves a facet out; `debug`, `spark.logicalPlan` and `spark_unknown` are off by default |

### dbt's `openlineage.yml`

The wrapper reads OpenLineage's Python client configuration. `run-dbt.sh` writes the file at each run, from
the task's options, and names it in `OPENLINEAGE_CONFIG`:

```yaml
transport:
  type: amazon_datazone_api
  domainId: dzd-d8yrvx1ko7im6o
  region: us-west-2
```

| Key | What it does | Source |
|---|---|---|
| `type: amazon_datazone_api` | *"This transport will send event to DataZone / SageMaker Unified Studio domain."* It needs boto3, the worker's own | OpenLineage's client page, read 2026-12-03 |
| `domainId` | the domain's id, required; the task's `--domain` | the same |
| `region` | the client's Region; without it the AWS SDK's own resolution applies | the same |
| `endpointOverride` | another endpoint URL for the client, written when `--endpoint` is not `default`. With it the client is given no Region, which then comes from `AWS_DEFAULT_REGION` | the same; the released code, Stage 20 0.9 |

- **The credentials** are the task's own: the transport's boto3 client is built with botocore's defaults,
  so it signs as the worker's role (read, Stage 20 0.9; measured, the trail of 2.3).
- **The transport** takes no timeout, in its own words *"does not support timeout"*. botocore's defaults
  apply: a 60-second connect timeout and its retries, which `AWS_MAX_ATTEMPTS` bounds for every client of
  the task (measured, Stage 20 3.3).
- **Where the client looks for its configuration** (read 2026-12-03): a YAML file at the path in
  `OPENLINEAGE_CONFIG`, an `openlineage.yml` in the working directory or `~/.openlineage/openlineage.yml`;
  a file it finds comes before variables of the form `OPENLINEAGE__TRANSPORT__TYPE`, nested keys joined by
  double underscores. *"If no configuration is found, `ConsoleTransport` is used by default, and events are
  printed to the console."* A run whose log prints events and posts none has lost its configuration.
- **The second form** wraps the transport in OpenLineage's `transform` transport, which hands each event to
  a class of the application before the post:

  ```yaml
  transport:
    type: transform
    transformer_class: app_dbt.lineage.GlueTableNames
    transformer_properties:
      region: us-west-2
      account_id: "<account id>"
    transport:
      type: amazon_datazone_api
      domainId: dzd-d8yrvx1ko7im6o
      region: us-west-2
  ```

  `transformer_class` is a class the client can import, and `transformer_properties` reaches its
  constructor. *"If transformation fails, event emission will be skipped."* (read 2026-12-03). The
  application's class renames each Athena dataset to the namespace `arn:aws:glue:<region>:<account>:table`
  and the name `<database>/<table>`; `--names glue-arn` selects it, and only the simulation ran it (Stage
  20 0.16).

### The variables around the wrapper

| Variable | Here | What it does | Source |
|---|---|---|---|
| `OPENLINEAGE_CONFIG` | the temporary folder's `openlineage.yml` | the configuration file's path | read 2026-12-03 |
| `OPENLINEAGE_NAMESPACE` | `--namespace`, `<application>-<stage>` | the job namespace of the run's events, `dbt` when unset | read, Stage 20 0.9; measured, 2.3 |
| `AWS_DEFAULT_REGION` | `--region` | the Region of the adapter's clients and of the transport's | `run-dbt.sh` |
| `AWS_MAX_ATTEMPTS` | unset; a number when `--attempts` names one | botocore's attempts, for the transport's client among the others | measured, Stage 20 3.3 |
| `DO_NOT_TRACK` | `1` | silences dbt's telemetry | simulated, Stage 20 0.8 |
| `OPENLINEAGE_DISABLED` | unset | *"When `true`, OpenLineage will not emit events"* | read 2026-12-03 |
| `OPENLINEAGE_CLIENT_LOGGING` | unset | the client's logging level, `DEBUG` for one | read 2026-12-03 |
| `OPENLINEAGE_DBT_JOB_NAME`, or `--openlineage-dbt-job-name` | unset | another name for the job of dbt's events | read 2026-12-03 |
| `OPENLINEAGE_CONTEXT` | unset | a parent job for the run, as JSON | read 2026-12-03; unmeasured |

The wrapper is `dbt-ol`, *"a 1:1 drop-in replacement for the standard `dbt` command"* (OpenLineage's dbt
page). The archive holds no console script, so the script starts its `main` with `python3 -c`. By default
the wrapper emits from dbt's artifacts after the command ends; `--consume-structured-logs` emits while the
models run (read 2026-12-03; not run here).

### The checks after a first run

1. **The engine's own log.** The Glue driver's error stream and the dbt task's log each hold one
   *"Successfully posted a LineageEvent: … in Domain: …"* per event, and the task's log ends on *"Emitted
   6 OpenLineage events"*.
2. **The domain's events** since the run's first minute: each `SUCCESS`, under the namespaces of §E (§V).
3. **The poster's trail**: one `PostLineageEvent` per event, as the expected session, with the `datazone`
   endpoint's id.
4. **The graph**, after the source imported the table: the asset's node hangs from the table's node, and
   the portal's *Lineage* tab draws the Glue job, the source table and the model (§N).
5. **`./aws/catalog.py`**: `CT-21` reads the week's events and fails on a `FAILED` one; `CT-22` and
   `CT-23` read each table asset against its node ([`catalog.md`](catalog.md) §V).

### What a failed post does

A failed post never fails the run, in either engine.

- **A Glue job** with no path to the endpoint posted nothing, held the listener about 33 s per attempt and
  ended `SUCCEEDED`; its driver's error stream alone shows it, *"Network is unreachable (SDK Attempt
  Count: 4)"* (measured 2026-10-19, `SUP-097`).
- **The wrapper** logs *"OpenLineage client failed to emit event"* and returns dbt's exit code (Stage 20
  decision 5 (a), kept on 2026-11-21 after the readings below). Each run ended `SUCCESS`, exit code 0, with
  *"Emitted 0 OpenLineage events"* (measured 2026-11-21, Stage 20 3.3):

| The post | How the reading made it | `transform` | Emit phase | The task's log |
|---|---|---|---|---|
| taken | the configuration at rest | 48 s and 54 s | 2.6 s and 2.5 s | about 17,650 bytes |
| refused, `AccessDeniedException`, IAM's | a domain id the role's policy does not name | 67 s | 2.4 s | 211,566 bytes |
| rejected, `ConnectionRefusedError` | `--endpoint http://127.0.0.1:9`, one attempt | 50 s | 2.6 s | 466,887 bytes |
| unanswered, `ConnectTimeoutError` | `--endpoint https://datazone.us-west-2.api.aws:8443`, one attempt | 426 s | 362.4 s, 60 s an event | 441,139 bytes |

Each failed event is printed twice, with the whole event and its compiled SQL, so the log grows 12 to 26
times. Nothing outside the task's log reports a failed post: the task, the run and the chain read
`SUCCESS`. `CT-21` reads what the domain took, never what a client failed to send, so a run whose lineage
matters is checked by the count of its events (§V).

### Turning the capture off

- **A Glue job**: the listener's settings leave the `--conf` value, and the next run's `update_config`
  rewrites the job. A job without them posts nothing (Stage 10 xix).
- **dbt**: the task starts `dbt` instead of the wrapper, or the run exports `OPENLINEAGE_DISABLED=true`
  (read 2026-12-03; not run here). The example has no switch for either: each stage posts.
- **An event already posted** stays. `DeleteLineageEvent` is refused to the infrastructure user from
  Sandbox and from Data Governance, and what it removes is unmeasured (`SUP-401`).

---


## N. The graph the domain builds

The rules that name a node and join it to an asset are [`catalog.md`](catalog.md) §L's. This section holds
what the example's events left in the domain and how the portal draws it.

### The nodes and the forms an event leaves

| Node | Its name | Forms | Edges |
|---|---|---|---|
| A job | `<namespace>.<name>`: a model's `app-dbt-dev.awsdatacatalog.app_dbt.app_dbt.notional_by_desk.build.run`, its tests' `….build.test`, the command's `app-dbt-dev.dbt-run-app_dbt`, a Spark action's `default.app_dbt_<project id>.atomic_replace_table_as_select.app_dbt_trades` | `JobForm`: `BATCH`, `DBT` and `MODEL` on a model's job, `TEST` on its tests'. `QueryForm` on a model's job, the compiled SQL with the model's comment | none |
| A job run | the job's name, `/` and the run's id | `JobForm`, and `JobRunForm`, which names the parent run, the run's start and end and its `COMPLETE` | upstream the datasets the run read, downstream those it wrote |
| A Glue table | the table's ARN (§E) | `DatasetForm`, holding the symlink and the Athena name; `DatasetSchemaForm`, the columns and their descriptions; `ColumnLineageForm`; after a test, `DataQualityResultForm` | upstream the run that wrote it; downstream the runs that read it, its tests' runs and the asset's node |
| An S3 path | the Glue job's input, the project's `shared/app-dbt/inbox`; in the portal a *Table / Amazon S3* with its 5 columns | not read | downstream the Glue job's runs |
| An asset | `amazon.datazone.asset/<asset id>`, written by DataZone as `SYSTEM` | `AssetLineageForm`, `DatasetSchemaForm`, `DatasetForm`, `ColumnLineageForm` | upstream the node of the table the asset's current revision names |

Measured on 2026-11-21 (Stage 20 2.4); the asset node's forms on 2026-11-23 (Stage 20 8.9).

- **The edges** are on the runs. A job's node carries its forms and no edge, and the portal draws a job
  with its latest run.
- **A test** writes on the model's table node. The test's run hangs from the node and leaves
  `DataQualityResultForm`,
  `{"evaluations":[{"types":["not_null"],"details":{"COLUMN_NAME":"desk"},"status":"PASS"}]}`. It leaves
  nothing on the asset.
- **A column's source** is named by the Athena name. The model's `ColumnLineageForm` reads `desk` from
  `trades`' `desk` and `notional` from `price` and `quantity`, each source table as
  `awsathena://athena.us-west-2.amazonaws.com/awsdatacatalog.app_dbt.trades`, which the portal resolves to
  the table's node.
- **Data Governance's trail** holds a `CreateLineageNode` per dataset node and per job node, by
  `datazone.amazonaws.com`, its `additionalEventData` carrying the node's id and `sourceIdentifier`
  (`SUP-347`). The first run left 13, 4 dataset nodes and 9 job nodes, none with an `awsathena://`
  identifier. A job run's node and an asset's node leave none.

### One graph across the engines

```text
the project's shared/app-dbt/inbox, an S3 path
  └─► the Glue job's runs: overwrite_by_expression, atomic_replace_table_as_select
        └─► the table app_dbt.trades ──► the asset trades
              └─► the model's run, ….notional_by_desk.build.run/<run id>
                    └─► the table app_dbt.notional_by_desk ──► the asset notional_by_desk
                          └─► the test's run, ….notional_by_desk.build.test/<run id>
```

The table's node joins the engines. The Spark job wrote `trades`' node under the table's ARN, and dbt's
input, named by its Athena name, resolved to the same ARN through its symlink (measured 2026-11-21,
`SUP-391`). No naming setting and no transformer took part.

### A node's versions

Each event that names a node adds a version to it, at the event's time.

- **A node read at its latest version** shows that event's edges alone. After a `dbt build`, the latest
  version of `notional_by_desk`'s node is the test's and reads no upstream. A graph is read back through
  each node's history, version by version (§V).
- **A later run** adds versions and job runs, and no node. For the second run, Data Governance's trail held
  20 `PostLineageEvent`, the Glue job's 14 and dbt's six, and no `CreateLineageNode`. The swap moved
  the table to a new location, and the node stayed, since the table's ARN names no location (measured
  2026-11-21, Stage 20 2.5).
- **A run by hand** adds a job between the same tables:
  `app-dbt-by-hand.awsdatacatalog.app_dbt.app_dbt.notional_by_desk` and `app-dbt-by-hand.dbt-run-app_dbt`.
  A version's creator is DataZone's reading of the session: the person's profile from a space, the project
  role's from the workflow. Sandbox's trail names the session, `SageMaker` or `AmazonMWAAServerless`; Data
  Governance's records either post as `AWSAccount`, with the poster's address and the endpoint's id, and
  does not tell the two apart (measured 2026-11-21, Stage 20 2.6).
- **Another project's event** joins the node. An event posted as `test-experimentation`'s role, its output
  named by the table's ARN, became a version of `notional_by_desk`'s node, and the portal drew the foreign
  job into the table (measured 2026-11-21, Stage 20 3.4, `SUP-402`). The event stands (`SUP-401`).

### The graph across the accounts

A model that reads another account's table through a subscription hangs from the producer's graph
(measured 2026-11-22, Stage 20 5.2 and 5.3):

```text
Production's shared/app-etl/inbox
  └─► Production's Glue job runs
        └─► the table <Production>:app_etl.trades_notional
              └─► the asset ──► the listing, amazon.datazone.listing/<listing id>
                    └─► the subscription target, the link <Sandbox>:app_dbt.trades_notional
                          └─► the model's run ──► the table <Sandbox>:app_dbt.notional_by_desk_prod
```

- **The link's node** is DataZone's, written by `SYSTEM` when the grant completes, under the link's ARN in
  the consumer's catalog, with `SubscriptionTargetLineageForm`. dbt's symlink names the same ARN, so the
  model's run took the node as its input and added a version to it.
- **The listing's node** carries `ListingLineageForm`. Its upstream is the asset's node, and its downstream
  every subscription target of the listing, in whichever project.
- **A member of a consuming project** sees the whole graph: the producer's job runs and table, the asset,
  the listing, every subscription target and another consuming project's dbt job. The reader of
  2026-11-22 owned both consuming projects, so the reading does not separate the two memberships.
- **The portal** draws the link as a Glue table, named `awsdatacatalog.app_dbt.trades_notional`, where the
  other project's target reads *Subscription target*: the link's latest version is dbt's.

### A target's nodes

Measured on 2026-11-23 and 2026-11-24 (Stage 20 8.9 and its log; `SUP-483`, `SUP-454`, `SUP-489`):

- **A target's job nodes and table nodes** are its own. The jobs differ by namespace,
  `app-dbt-staging.….build.run` and `app-dbt-prod.….build.run`, and the tables by the account in their
  ARN. The one name the accounts' table nodes share is the Athena one, which carries no account.
- **An asset's node** hangs from the node of the table its current revision names, and each revision
  re-points it. A release's catalog import writes Sandbox's table into the target's asset, so the
  target's asset node hung from Sandbox's table node and showed Sandbox's dbt runs upstream.
- **The target's source** writes its own table back at its next run, and the edge moves to the target's
  table node: about 9 h 00 min after the import in Staging and 8 h 17 min in Production, at each source's
  scheduled time. No version of an asset's node keeps the edge it had when written.
- **`./aws/catalog.py`** reads each state: `CT-22` the node each table asset hangs from, `CT-23` the table
  nodes no asset carries, `CT-24` the table each deployment asset names ([`catalog.md`](catalog.md) §V).

### The portal's drawing

The asset's *Lineage* tab, in the project's *Manage → Assets*, at graph depth 5 (measured 2026-11-21,
Stage 20 vii):

- **The tab** drew one graph, left to right: the inbox (*Table / Amazon S3*), the two Spark runs (*Job Run /
  Apache Spark*, `COMPLETE`), `awsdatacatalog.app_dbt.trades` (*Table / AWS Glue*), the model's run (*Job
  Run*, `COMPLETE`), `awsdatacatalog.app_dbt.notional_by_desk`, and an edge labelled *Cataloged* to the
  asset (*Asset / Inventory*).
- **A node** is named by its latest version: both tables read dbt's names, and after the foreign event
  the model's table read `app_dbt/notional_by_desk`.
- **The portal** draws the latest run of each job upstream of a node.
- **Column lineage** is read at the model run's version. The model's node at its latest version, the
  test's, shows no columns. Its *History* lists the versions, and *View Lineage* on the model run's opens
  the graph at that version: the *Schema* tab reads `desk` from 1 column and `notional` from 2, and
  *Highlight* on `price` lights `price` on `trades` and on the inbox, across dbt's step and the Glue
  job's.
- **The node's panel** reads *Source Type* `GlueTableDatasetSourceType`, the table's ARN as *Source
  Identifier*, *Created By* the project's role, and under *Additional Properties* the test's
  `dataQualityAssertions` facet.
- **The asset's *Data quality* tab** stays empty, *Rulesets (0)*, *Rule results (0)*, *Run history (0)*.

---

## F. A failure by its symptom

A run's state says nothing about its lineage: a job or a task whose every post failed ends in success
(§L). Each row's reading is §V's.

### A run that succeeded and left no event

| Symptom | Cause | Where it is read | Record |
|---|---|---|---|
| A Glue job `SUCCEEDED`, and the domain holds no event of it | the job carries no listener settings: `aws glue get-job` reads its `--conf` | the job's `DefaultArguments` | measured 2026-10-25, Stage 10 xix |
| The same, and the driver's error stream holds *"Failed to send lineage event to DataZone"*, caused by *"Unable to execute HTTP request: Network is unreachable (SDK Attempt Count: 4)"* | the job's VPC has no `datazone` interface endpoint; the listener held the job about 33 s per attempt | the log group `datazone-<project id>-dev/error`; the VPC's endpoints | measured 2026-10-19, `SUP-097` |
| The same, the settings present and the endpoint up | a script on DynamicFrames, or the settings written in the script's `SparkSession.builder`, which Glue may ignore | the script | read 2026-12-03, AWS's page and OpenLineage's Glue quickstart; not provoked here |
| A dbt task `SUCCESS` whose log ends on *"Emitted 0 OpenLineage events"*, with *"OpenLineage client failed to emit event"* and each event printed twice | every post failed: `AccessDeniedException` for a domain the role's policy does not name, `ConnectionRefusedError` for an endpoint that rejects, `ConnectTimeoutError` for one that does not answer | the task's log, 12 to 26 times its usual size | measured 2026-11-21, Stage 20 3.3 |
| A dbt task `SUCCESS` that took 426 s where it takes about 50 s | the posts went unanswered, 60 s an event: an endpoint that does not answer, as a VPC with no `datazone` endpoint or an `--endpoint` naming a wrong one gives | the task's duration and its log | measured 2026-11-21, Stage 20 3.3 |
| A dbt task whose log prints each event as JSON, the domain holding none | the client found no configuration and fell back to its console transport: `OPENLINEAGE_CONFIG` unset, or the file unwritten | the task's log | read 2026-12-03, OpenLineage's client page; not provoked here |
| A dbt task whose log holds no OpenLineage line | the task started `dbt` by its own name, or the command is one the wrapper passes through: *"This dbt command produces no lineage; running it without OpenLineage events"* | the task's command | read, Stage 20 0.9; measured for `debug`, 2.6 |
| A workflow whose Python or Bash tasks moved data, no event | a task's own code posts nothing unless it calls the API | the events by job namespace | measured 2026-10-25, Stage 10 xix |

### Events in the domain and no graph, or another graph

| Symptom | Cause | What clears it | Record |
|---|---|---|---|
| Each event `SUCCESS`, and the portal has no *Lineage* to open | no asset describes the tables: the portal draws a graph only from an asset | the source's run (§W) | measured 2026-10-19, Stage 18 7.1; 2026-11-21, Stage 20 2.4 |
| The engine's nodes stand apart from the asset | a dataset's name does not resolve to the asset's `sourceIdentifier`: an event with no Glue symlink, which the wrapper leaves out when neither the profile's `assume_role_arn` nor `sts:GetCallerIdentity` answers; another adapter's names; a `spark.glue.accountId` that is not the catalog's account | the name fixed and the event posted again, AWS's remedy; for dbt, `--names glue-arn`, the application's transformer | read 2026-11-16, the troubleshooting page and Stage 20 0.9; not provoked here |
| A table's node shows no upstream, or the model's node no columns | the node's latest version is the test's event | the model run's version, through the node's *History*, or `--event-timestamp` | measured 2026-11-21, Stage 20 2.4 |
| The portal names a table by a name no engine of the project gave | a node is named by its latest version, and another project's event was the last | none: a posted event stays (`SUP-401`) | measured 2026-11-21, Stage 20 3.4, `SUP-402` |
| A target's asset shows Sandbox's runs upstream | the window from a release's catalog import to the target's next source run | the source's scheduled run, or a member's run of it | measured 2026-11-23 and 2026-11-24, `SUP-483`, `SUP-454` |
| A consumer's link drawn as a Glue table, not as a *Subscription target* | the link's latest version is a dbt run's | nothing to clear | measured 2026-11-22, Stage 20 5.3 |
| An event whose `processingStatus` reads `FAILED` | none read here: every event of the 279 of 2026-11-24 read `SUCCESS`. AWS's limits are RunEvents alone, OpenLineage 1.22.0 or later, under 300 KB an event | `get-lineage-event` on its id; `CT-21` fails on one | read 2026-11-16 and 2026-12-03; unmeasured |

### A run that fails

| Symptom | Cause | What clears it | Record |
|---|---|---|---|
| The Glue task of a project's first run fails with `AccessDenied` on `glue:GetJob` | the operator reads the job by name before it creates it, and the project role lacks `GetAGlueJobNoProjectHolds` | the role's name in `sandbox/workflows/`'s `project_roles`, or the target's `studio/` line, applied by the infrastructure user | [`serverless-workflows.md`](serverless-workflows.md) §G |
| The dbt task fails with exit code 2, 3 or 1 before dbt starts | `run-dbt.sh`'s own: an option, a product database with no location, `glue:GetDatabase` refused or unanswered | §W's table | `run-dbt.sh`; simulated, Stage 20 0.16 |
| The dbt task fails with exit code 1 after dbt's summary | a model or a test failed; the wrapper returns dbt's code and posts `FAIL` events | the model or the data | simulated, Stage 20 0.16 |
| The probe's count of the source table reads `TABLE_NOT_FOUND` | the Glue task has not run yet | the workflow's first run | measured 2026-11-21, Stage 20 2.2 |
| `dbt docs generate` stops on *"Table type cannot be None for table …"* | a subscription's link in the schema reads `TableType` present and empty | none while the link stands; a `build` beside the link runs | measured 2026-11-22, `SUP-453` |
| The pipeline's `build-task-code` stops on *"FATAL: run-dbt.sh at mode 0o100777"* | the runner's checkout left the script at another mode than the one committed | the job's `chmod 0755 code/run-dbt.sh` before `package-task`, in the application's pipeline since `v0.1.1` | measured 2026-11-23, Stage 20's log |
| A boto3 `mwaa-serverless` client in a space fails with `ProxyConnectionError`, *"Tunnel connection failed: 403 Forbidden"* | botocore chooses the proxy against `airflow-serverless.<region>.amazonaws.com`, which the space's `NO_PROXY` did not name | that host in `NO_PROXY`, or an explicit endpoint URL; the CLI's `run` is not affected | measured 2026-11-21, `SUP-395` |
| The portal's *Create database* answers *"Insufficient permissions to create a new database. …"* | unattributed: the profile carried the setting the message asks for | the page opened again on the project; the same act then created the database | measured 2026-11-21, `SUP-390` |

### A refusal beside a run that succeeded

Each of these is expected and changes nothing.

| Reading | Why | Record |
|---|---|---|
| An `UpdateTable` refused `UnsupportedOperationResponse`, *"RenameTable endpoint is not supported for Glue Catalog."*, at a dbt run over a table that exists | Athena renames an Iceberg table by a create and a delete after the refusal | `SUP-400` |
| `GetTable` on the model's table answering `EntityNotFoundException` before its create | a lookup of a table not created yet | measured 2026-11-22, Stage 20 5.2 |
| Glue's own `GetDatabase` reading *"Insufficient Lake Formation permission(s): Required Describe on curated"* and *"… on raw"* | Glue's calls under the client's `GetDatabases`, on databases the project holds no grant on | measured 2026-11-21, Stage 20 2.6 |
| `ListTagsForResource` refused on other projects' workflows, in the CLI's `run` | the CLI lists every workflow in the account and reads each one's tags, as the project role | measured 2026-11-21, Stage 20 2.2 |
| `DeleteLineageEvent` refused, from Sandbox and from Data Governance | the domain's resource share carries no delete, and DataZone refuses the domain's own account | `SUP-401` |

---

## V. The readings

Every command here reads. The identity is the **infrastructure user**, signed in on the `sso-session`
`awsds`, with the permission set `InfrastructureAccess`: the profile `awsds-infra-sandbox-1` in Sandbox
Account 1, `awsds-infra-staging` in Staging, `awsds-infra-prod` in Production, and `awsds-infra-data` in
Data Governance, the domain's account ([`aws/AWS-CLI.md`](../../../aws/AWS-CLI.md)). A project's member
reads the same run and graph in the portal.

```bash
D=dzd-d8yrvx1ko7im6o; P=awsds-infra-sandbox-1
E=<the project's id>; N=app_dbt_app_dbt_dev_app_dbt
```

`E` is the first of the two ids in the project role's name, `datazone_usr_role_<project id>_<Tooling
environment id>`, and `N` the workflow's name, `<application>_<project>_<workflow>` with every character
outside `[A-Za-z0-9_]` turned to `_`.

### A run and its tasks

```bash
W=$(aws mwaa-serverless list-workflows --profile $P --region us-west-2 --query "Workflows[?Name=='$N'].WorkflowArn | [0]" --output text)
R=$(aws mwaa-serverless list-workflow-runs --workflow-arn "$W" --profile $P --region us-west-2 --max-results 1 --no-paginate --query 'WorkflowRuns[0].RunId' --output text)
aws mwaa-serverless get-workflow-run --workflow-arn "$W" --run-id "$R" --profile $P --region us-west-2 --query '[RunDetail.RunState, OverrideParameters]'
aws mwaa-serverless list-task-instances --workflow-arn "$W" --run-id "$R" --profile $P --region us-west-2 --query 'TaskInstances[].[TaskInstanceId, OperatorName, Status, DurationInSeconds]' --output text
aws mwaa-serverless get-task-instance --workflow-arn "$W" --run-id "$R" --task-instance-id <a task instance's id> --profile $P --region us-west-2 --query '[TaskId, Status, DurationInSeconds, LogStream, ErrorMessage]'
aws logs get-log-events --log-group-name "/aws/mwaa-serverless/$D-$E/$N" --log-stream-name '<the LogStream>' --start-from-head --profile $P --region us-west-2 --query 'events[].message' --output json | jq -r '.[]'
```

The dbt task's log is where a post's failure shows, and the count on its line *"Emitted … OpenLineage
events"* is the check of a run whose lineage matters: 6 for the example's `build`. The run's state lags
its tasks by about two and a half minutes.

### The Glue job and the tables

```bash
aws glue get-job --job-name app-dbt-$E --profile $P --region us-west-2 --query 'Job.[GlueVersion, WorkerType, NumberOfWorkers, DefaultArguments."--conf"]'
aws glue get-job-runs --job-name app-dbt-$E --max-results 3 --profile $P --region us-west-2 --query 'JobRuns[].[Id,JobRunState,StartedOn,CompletedOn,ErrorMessage]' --output table
aws logs filter-log-events --log-group-name "datazone-$E-dev/error" --start-time <the run's first minute, in epoch milliseconds> --filter-pattern '?"LineageEvent" ?"lineage event"' --profile $P --region us-west-2 --query 'events[].[logStreamName, message]' --output text
for t in trades notional_by_desk; do aws glue get-table --database-name app_dbt --name $t --profile $P --region us-west-2 --query 'Table.[Name, TableType, Parameters.table_type, IsRegisteredWithLakeFormation, StorageDescriptor.Location, CreatedBy, Description, CreateTime, VersionId]' --output text; done
```

The driver's lines are *"Successfully posted a LineageEvent: …"* and *"Failed to send lineage event to
DataZone"* (§G, §F). The stages' records hold the group's name and those lines; the `get-job` and
`filter-log-events` forms above were not run for them. dbt's statements are the workgroup's:

```bash
WG=<the project's workgroup>
aws athena batch-get-query-execution --query-execution-ids $(aws athena list-query-executions --work-group $WG --max-results 12 --no-paginate --profile $P --region us-west-2 --query 'QueryExecutionIds' --output text) --profile $P --region us-west-2 --query 'QueryExecutions[].[Status.SubmissionDateTime, Status.State, StatementType, Statistics.DataScannedInBytes, Status.StateChangeReason, Query]'
```

### The events

```bash
aws datazone list-lineage-events --domain-identifier $D --timestamp-after <the run's first minute> --profile $P --region us-west-2 --query 'items[].[id, processingStatus, eventTime, eventSummary.openLineageRunEventSummary.eventType, eventSummary.openLineageRunEventSummary.job.namespace, eventSummary.openLineageRunEventSummary.job.name, createdBy]' --output text
aws datazone get-lineage-event --domain-identifier $D --identifier <an event's id> --profile $P --region us-west-2 "$HOME/tmp/event.json"
```

`list-lineage-events` gives each event's `processingStatus`, its job and its creator, the profile of a role
or of a person (§N). `get-lineage-event` writes the event as posted to the file its last argument names:
the place to read a `symlinks` facet. The list is the domain's: it answered the same events to the
sessions of Data Governance, Sandbox, Staging and Production (measured 2026-11-24, Stage 20 xxi).

### The source, the assets and the nodes

```bash
aws datazone list-data-source-runs --domain-identifier $D --data-source-identifier <the source's id> --profile $P --region us-west-2 --query 'items[].[id, type, status, runStatisticsForAssets, lineageSummary.importStatus]'
aws datazone list-data-source-run-activities --domain-identifier $D --identifier <the run's id> --profile $P --region us-west-2 --query 'items[].[technicalName, dataAssetStatus, dataAssetId, technicalDescription, lineageSummary.eventStatus]' --output text
aws datazone search --domain-identifier $D --search-scope ASSET --owning-project-identifier $E --profile $P --region us-west-2 --query 'items[].assetItem.[identifier,name,externalIdentifier]' --output text
aws datazone get-lineage-node --domain-identifier $D --identifier amazon.datazone.asset/<an asset's id> --profile $P --region us-west-2 --query '[id, typeName, sourceIdentifier, upstreamNodes[].id, downstreamNodes[].id]'
aws datazone get-lineage-node --domain-identifier $D --identifier 'app-dbt-dev.awsdatacatalog.app_dbt.app_dbt.notional_by_desk.build.run' --profile $P --region us-west-2 --query '[id, typeName, sourceIdentifier, formsOutput[].formName, upstreamNodes[].id, downstreamNodes[].id]'
aws datazone list-lineage-node-history --domain-identifier $D --identifier <a node's id> --profile $P --region us-west-2 --query 'nodes[].[id,eventTimestamp,createdAt]' --output text
aws datazone get-lineage-node --domain-identifier $D --identifier <a node's id> --event-timestamp <a version's eventTimestamp> --profile $P --region us-west-2 --query '[eventTimestamp, upstreamNodes[].id, downstreamNodes[].id, formsOutput[].formName]'
```

- **A node** answers to three kinds of identifier: an asset's to `amazon.datazone.asset/<asset id>`, a
  job's to `<namespace>.<name>`, and every node to its own id. A table's ARN is refused (`SUP-347`).
- **A graph** is walked from the asset back: the asset's node gives the table's node as its upstream, the
  table's history gives its versions, and each version read by `--event-timestamp` gives the run that
  wrote it or read it. The latest version alone shows one event's edges (§N).

### The trails

```bash
for e in PostLineageEvent StartQueryExecution CreateTable UpdateTable GetDataAccess; do aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=$e --start-time <the run's first minute> --profile $P --region us-west-2 --query 'Events[].CloudTrailEvent' --output json | jq -r '.[] | fromjson | [.eventTime, .eventName, (.userIdentity.arn // "-" | split("/") | last), (.userIdentity.invokedBy // "-"), .sourceIPAddress, (.vpcEndpointId // "-"), (.errorCode // "-")] | @tsv'; done
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=CreateLineageNode --start-time <the run's first minute> --profile awsds-infra-data --region us-west-2 --query 'Events[].CloudTrailEvent' --output json | jq -r '.[] | fromjson | [.eventTime, (.additionalEventData | tostring)] | @tsv'
```

| Question | Where the answer is |
|---|---|
| Who posted, and through which door | the poster's account: `PostLineageEvent` with the session's name, `GlueJobRunnerSession`, `AmazonMWAAServerless` or `SageMaker`, the address and the `datazone` endpoint's id. Data Governance's trail holds the same post as `AWSAccount` |
| Which nodes an event created | Data Governance: `CreateLineageNode`, by `datazone.amazonaws.com`, the node's id and `sourceIdentifier` in `additionalEventData` |
| Which calls were Athena's for the caller | the poster's account: `CreateTable`, `UpdateTable` and `GetDataAccess` with `invokedBy` `athena.amazonaws.com` |
| A read under a subscription's grant | the producer's account: `GetDataAccess` on its table, the principal the consumer's project role |

A trail is read after its delay, and an empty answer in a run's first minutes is no evidence
([`log-debugging.md`](log-debugging.md)).

### The instrument

[`./aws/catalog.py`](../../../aws/catalog.py) reads the domain's account, Sandbox and both targets, and
writes `aws/output/catalog.txt` ([`catalog.md`](catalog.md) §V): `CT-21` the last seven days' events by
`processingStatus` and job namespace, failing on a `FAILED` one; `CT-22` the node each table asset hangs
from; `CT-23` the table nodes no asset carries; `CT-24` the table each deployment asset names. Stage 20's
log holds each run's reading under its date.

---

## C. Cost

The rates are [`PRICING.md`](../../PRICING.md)'s, for `us-west-2`. A run's figure below is the rate times a
duration measured on 2026-11-22 (Stage 20 5.2), not a line read from a bill.

| What bills | Rate | The example |
|---|---|---|
| The worker | 0.088 USD per task-hour, each task for its duration with a one-minute minimum, and no environment fee | `load` 110 s and `transform` 58 s: about 0.004 USD a run |
| The Glue job | 0.308 USD per DPU-hour on Glue 6.0 | 78 s of execution on two `G.1X` workers: about 0.013 USD a run |
| Athena | 5.00 USD per TB scanned | the model's create scanned 193 bytes |
| The domain | 10.00 USD per 100,000 requests and 0.40 USD per GiB-month of metadata, past 4,000 requests and 20 MB a month, free for the organization as a whole; a source's run 1.776 USD per compute unit, 0.2 units a month free | a scheduled source run over a one-table database consumed about 0.0005 units; November's DataZone bill, every stage's acts together, came to 1.82 USD (measured 2026-12-03, Stage 19 6.4) |
| The `datazone` endpoint | 0.010 USD an hour in each VPC that posts, while its session is up | one of Sandbox's eleven always-on endpoints, 0.110 USD/h, and of the eight of Staging and of `VPC-Workloads`, 0.080 USD/h each |
| A space, for the deploy and a run by hand | 0.050 USD an hour on `ml.t3.medium` | |

- **The capture** adds no resource of its own beyond the endpoint: the listener runs inside the Glue job's
  workers and the wrapper inside the dbt task.
- **A post that goes unanswered** bills the worker's time: the unanswered reading held the task 426 s
  instead of about 50 s, and a Glue job with no endpoint held its workers about 33 s per attempt (§L).
- **A session** bills by the hour around the run: the hub's two hosts, the endpoints and the space, about
  0.19 USD an hour in Sandbox as built, and 0.010 to 0.070 USD more per optional endpoint group, `mwaa`
  for a deploy from a space. `make status` reads what is up, and a sitting ends at zero burn.
- **A notebook's Glue Spark session** bills per DPU-hour while it lives, a bill of its own beside the
  space's (`SUP-368`, Lesson 81).

Whether a lineage post bills as one of the domain's requests is unread: the bill read on 2026-12-03 names
the requests by account and day, not by API.

---

## U. What is unmeasured

No record in this estate holds a run of any of these.

| Subject | What is known | What would measure it |
|---|---|---|
| A notebook on a Glue Spark session, a Visual ETL flow, EMR and the query editor on Redshift as lineage sources | AWS's pages give each as automated or configurable (§G; [`catalog.md`](catalog.md) §L) | a run of each in a Sandbox project, and its events by job namespace |
| A Glue job on DynamicFrames, and settings written in the script | read: the first posts nothing, and Glue may ignore the second | a job of each form |
| The Glue job's event read for its environment properties | AWS's `sourceIdentifier` rule reads them; the facet's setting has no entry in OpenLineage 1.55.0's parameters page (§L) | `get-lineage-event` on a Glue job's event |
| A circuit breaker, `spark.openlineage.namespace` and `spark.openlineage.transport.region` on a Glue job | read 2026-12-03 | a job that carries each |
| Glue 6.1's lineage, and whether a 6.1 job's events still reach the domain | read 2026-12-01: each table write goes to the Glue Data Catalog's own graph by default, under `glue:PostLineageEvent`, which no project policy read grants (§G; [`catalog.md`](catalog.md) §L); measured 2026-12-04 in `app-etl-dev`, `implicitDeny` (Stage 20 9.1), the grant in [pull request #451](https://github.com/felipenoris/AWS-DataScience/pull/451) for 9.4 | Stage 20's pass 9: `app-etl`'s job on 6.1, its settings kept and removed, both graphs read |
| `dbt-redshift`'s and `dbt-glue`'s dataset names in the domain | read: only the Athena adapter's events carry the Glue symlink ([`catalog.md`](catalog.md) §L) | a model on each adapter |
| An incremental model, a snapshot and a seed on the service | the seed simulated: no event and no input edge (Stage 20 0.8), where OpenLineage's dbt page gives a pair of events *"for every executed dbt node (model, seed, snapshot, or test)"* (read 2026-12-03) | a `dbt build` holding each |
| A failing test on the service | simulated: exit code 1 and `FAIL` events (Stage 20 0.16) | a test that fails in `dev` |
| The transformer, `--names glue-arn`, and `skip_workgroup_check` on the service | simulated (Stage 20 0.16) | a run with each switch |
| `--consume-structured-logs`, `OPENLINEAGE_DISABLED`, `OPENLINEAGE_CONTEXT`, `OPENLINEAGE_DBT_JOB_NAME` | read 2026-12-03 | a run by hand with each |
| A dbt run past the worker's 3,600 s | the forms are desk readings ([`catalog.md`](catalog.md) §L) | a project large enough, or a task that sleeps |
| What the worker enforces of CPU and memory | two readings, 1 vCPU and 3 GiB against 2 CPUs and 7,952,724 kB (§O); the example's largest run peaked at 316,152 kB | a task that allocates past 3 GiB |
| An event over 300 KB, and an event the domain reads `FAILED` | read: the limit; every event read here was `SUCCESS` | a model whose compiled SQL passes the limit |
| What `DeleteLineageEvent` removes, and who may call it | refused to both identities this estate tried (`SUP-401`) | an identity the root domain unit's owners admit |
| A reader who is a member of the consuming project alone | the reader of 2026-11-22 owned both projects (§N) | the same tab as another member |
| Whether a lineage post bills as a request | unread in the bill (§C) | a day whose only DataZone calls are posts |
| dbt Core 1.12 in an archive | its parser has no wheel, read 2026-12-01 and 2026-12-04 (§D) | the reading of 2026-12-15 |
