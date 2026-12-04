# space-glue-job: a workflow's Glue job task, run from a space

This folder creates and runs, from a JupyterLab space, the AWS Glue job that a workflow's
`GlueJobOperator` task creates and runs: the same requests, in the operator's order, through boto3 and
with the space's credentials, the project role's. The job runs a Spark script,
[`glue/notional_by_desk.py`](glue/notional_by_desk.py), that sums each desk's trades. The files are written
to teach the Glue job API and the Spark it runs, so each step says what it does and why.
[`examples/space-glue-interactive/`](../space-glue-interactive/README.md) takes the other path from a
space: a Glue interactive session that runs Spark statements one at a time.

Nothing here has run against AWS. The files were written on 2026-12-02 against the house environment's
lock (`gitlab/awsds/dev-env/dev-env/python/uv.lock`): boto3 and botocore 1.43.92, PyYAML 6.0.3, Python
3.12. The operator is read in the Amazon provider's code at 9.38.0, the version the MWAA Serverless guide
listed on the workers on 2026-11-13 (`SUP-268`), and Glue 6.0's versions in AWS's release notes, read
2026-12-02: Spark 4.1.1 and Python 3.13. The offline tests validate every request against botocore
1.43.92's service models.

## Layout

| Path | What it is |
|---|---|
| `workflows/space-glue-job.yaml` | a workflow with one `GlueJobOperator` task, `notional_by_desk`, written as `examples/app-etl`'s `transform` is, without its Iceberg and lineage settings; each field's comment names the request field it becomes |
| `glue/notional_by_desk.py` | the Spark script the job runs: the trades under `--SOURCE_PATH`, one row per desk with its trade count, quantity and notional, written as one CSV file under `--TARGET_PATH` |
| `job.py` | the operator's requests: the placeholders replaced from the space's values, the CreateJob and StartJobRun requests built from the task, GetJob then CreateJob or UpdateJob, the run started and read until it ends, its log read |
| `demo.py` | the commands of a sitting: `render`, `upload`, `run`, `wait`, `result` and `clean` |
| `samples/trades.csv` | the ten trades of `examples/app-etl/samples/trades.csv` |
| `tests/` | the offline tests: the requests and their order against client doubles, each request validated against botocore's model, the placeholders rendered in this task and in `app-etl`'s, the script's arguments and columns against the task's and the sample's |
| `pyproject.toml`, `uv.lock` | the laptop's test environment, pinned to the house lock's versions: `uv run pytest` |

## The job and the run

Glue keeps two kinds of object for a Spark job, and each of the operator's requests is about one of them:

- A **job** is a stored definition: the script's S3 location (`Command.ScriptLocation`), the IAM role the
  script runs as (`Role`), the Glue version, the type and number of workers, the network connections and
  the default arguments. A job bills nothing by itself. CreateJob creates it, GetJob reads it, UpdateJob
  replaces the whole definition, and DeleteJob deletes it.
- A **run** is one execution of a job. StartJobRun starts it with its own arguments and returns its id
  while Glue still provisions the workers; Glue then starts Spark on them, runs the script on the Spark
  driver, and releases them. A run of the standard execution class bills its `ExecutionTime` times its
  `MaxCapacity`, in DPU-seconds. GetJobRun reads its state: `STARTING`, `RUNNING`, then `SUCCEEDED`, or
  one of the failures, `FAILED`, `TIMEOUT`, `STOPPED`, `ERROR` and `EXPIRED`.

The workflow's task describes both: `create_job_kwargs` and the fields beside it describe the job,
`script_args` the run's arguments. `GlueJobOperator` sends its requests in this order, and `demo.py run`
sends the same:

| Request | When | What `run` prints |
|---|---|---|
| GetJob | always, first | `GetJob space-glue-job-<project id>` |
| CreateJob | GetJob answered `EntityNotFoundException`; any other answer ends the task there | `EntityNotFoundException: CreateJob …` |
| GetTags, then TagResource or UntagResource where the tags differ | the job exists and the task says `update_config: true`; UpdateJob takes no tags, so the tags have their own calls | `GetTags`, and each tag call |
| GetJob, then UpdateJob when a field differs | the same | `<fields> differ: UpdateJob …`, or `every field matches the task` |
| StartJobRun | always; `script_args` become the run's `Arguments` | `StartJobRun …: jr_<run id>` |
| GetJobRun, every 6 seconds | until the run reaches a final state | each state when it changes, with the seconds since the wait began |

`job.py`'s docstring names what the operator does beyond these calls, which is left out. `run` exits 0 on
`SUCCEEDED` alone, as the operator fails the task on any other final state.

The task's fields carry the placeholders of the SageMaker Unified Studio CI/CD CLI, which replaces them
when it deploys a workflow. `job.py` replaces them from the space's values:

| Placeholder | Value |
|---|---|
| `{proj.id}` | `PROJECT_ID` |
| `{proj.iam_role_arn}` | `arn:aws:iam::<ACCOUNT_ID>:role/<PROJECT_ROLE_NAME>`, the project role |
| `{proj.connection.default.s3_shared.s3Uri}` | `s3://<PROJECTS_BUCKET>/<DOMAIN_ID>/<PROJECT_ID>/shared/`, the project's shared prefix |
| `{domain.id}`, `{domain.region}` | `DOMAIN_ID`, `REGION` |
| `{env.NAME}` | the value `NAME` of `space_values.json`, or `--var NAME=VALUE`; in a deployed workflow, a stage variable of the application's manifest |

## Spark on Glue

What the script teaches, in the order it runs. Each point is also a comment or a docstring in
[`glue/notional_by_desk.py`](glue/notional_by_desk.py).

- **The cluster.** Glue provisions the run's workers: two `G.1X`, each 1 DPU (4 vCPUs, 16 GB of memory)
  and one Spark executor. The script runs on the Spark driver, which plans the work; the executors read
  the files and compute. `SparkSession.builder.getOrCreate()` returns the session Glue started.
- **The arguments.** A run's `Arguments` reach the script in `sys.argv`, and
  `getResolvedOptions(sys.argv, ["SOURCE_PATH", "TARGET_PATH"])` returns them without their `--`, failing
  the run when one is missing. The job's `DefaultArguments` reach every run, and a run's own argument
  replaces the default of the same name.
- **A DataFrame is a plan.** `read`, `withColumn`, `groupBy` and `agg` add steps and run nothing. An action
  (`collect`, `count`, `write`) runs the plan: Spark cuts it into stages at each shuffle, and each stage
  into one task per partition.
- **The schema.** The script declares it, `DECIMAL(18,4)` for a price, rather than inferring it: inference
  costs one extra pass over the data and guesses a price as a double, which holds most decimal fractions
  only approximately. `mode FAILFAST` fails the run on a line that does not fit the schema, where the
  default, `PERMISSIVE`, turns the line's fields into nulls.
- **Partitions.** Spark splits the input files into partitions of up to
  `spark.sql.files.maxPartitionBytes`, 128 MB by default, and the job prints how many it read. Ten rows
  are one partition; `upload --rows` writes enough synthetic trades to see more.
- **Narrow and wide transformations.** `withColumn` computes each row where it sits. `groupBy("desk")`
  needs all of a desk's rows in one task, so Spark shuffles them across the network. The plan, which the
  job prints with `explain(mode="formatted")`, shows the shuffle as an `Exchange` between the partial
  aggregate of each partition and the final one.
- **Caching.** The trades feed two actions, the partition count and the write. `cache()` keeps what the
  first one reads in the executors' memory for the second.
- **Writing.** Spark writes a folder: one `part-…` file per partition, named by Spark. `coalesce(1)`
  merges the partitions without a shuffle, so the folder holds one file: right for three rows, a
  bottleneck for many. `mode("overwrite")` empties the folder first, so a second run leaves the same
  result.
- **What a job prints.** The script's stdout and stderr, its prints and a traceback among them, go to the
  stream `<run id>-driver` of `datazone-<project id>-dev/output`, and Spark's and Glue's own logs to the
  same stream name in `/error` (AWS's logging page for Glue 5.0). The groups keep them with no expiry
  (`SUP-054`), so the job prints counts, the schema, the plan and paths, never a value of the data, as
  `examples/app-etl`'s job does. `demo.py result` reads the values from S3 instead.

## The values

The scripts read every account-scoped value from `space_values.json` beside them, untracked
(`.gitignore`): the JSON awsds-workflows' `scripts/space_values.py` prints inside the space, with
`REGION`, `ACCOUNT_ID`, `PROJECT_ROLE_NAME`, `PROJECT_ID`, `DOMAIN_ID`, `PROJECTS_BUCKET`, `PROJECT_KEY_ID`,
`PROJECT_SG`, `SUBNET_AZ1` and `SUBNET_AZ2`. The pre-commit hook refuses an account id in a tracked file,
so the file never reaches git. In the space, from `examples/space-glue-job/` in the clone, the first
command fetches the script and the second writes the file:

```bash
curl -fsSL https://raw.githubusercontent.com/felipenoris/awsds-workflows/main/scripts/space_values.py -o /tmp/space_values.py
```

```bash
/opt/awsds/venv/bin/python /tmp/space_values.py > space_values.json
```

The task reads `SUBNET_AZ1` and `SUBNET_AZ2` as `{env.SUBNET_AZ1}` and `{env.SUBNET_AZ2}`.

## A sitting, step by step

What the sitting needs:

- The Sandbox environment up and a JupyterLab space of the project running. The calls go through the
  `glue` and `logs` interface endpoints, which every apply of `sandbox/egress` creates (the module's
  `core_services`), and the account's S3 gateway endpoint, so the apply names no `GROUPS=`.
- A project whose role is in `sandbox/workflows/`'s `project_roles`, the roles that hold
  `GetAGlueJobNoProjectHolds`: `eighth-experimentation`, `app-etl-dev`, `app-dbt-dev`, `app-ml-dev` and
  `app-genai-dev`, applied 2026-12-04 at 17:39 UTC, when `test-experimentation` left the list (Stage 6f
  step 10.2). From any other project, `run` stops at
  GetJob with `AccessDeniedException`, where a workflow's task in that project stops too (`SUP-267`).

Every command runs in the space's terminal, from `examples/space-glue-job/`, with the house interpreter.
`render` prints the CreateJob and StartJobRun requests with the project's names and the run's log groups,
and calls nothing:

```bash
/opt/awsds/venv/bin/python demo.py render
```

`upload` puts the script where the job's `Command` names it and the sample under the inbox,
`shared/space-glue-job/inbox/trades.csv`. A later `upload --rows 2000000` replaces the sample with that
many synthetic trades:

```bash
/opt/awsds/venv/bin/python demo.py upload
```

`run` sends the operator's requests, waits for the run, prints its reading and the driver's stream of
`/output`. `--log error` prints the driver's stream of `/error`, Spark's own log, and `--no-wait` returns
once the run is started:

```bash
/opt/awsds/venv/bin/python demo.py run
```

The lines `run` prints, with the values a run reads in angle brackets:

```text
GetJob space-glue-job-<project id>
  EntityNotFoundException: CreateJob space-glue-job-<project id>
StartJobRun space-glue-job-<project id>: jr_<run id>
      0 s  STARTING
    <n> s  RUNNING
    <n> s  SUCCEEDED
run jr_<run id>: SUCCEEDED
  ExecutionTime <seconds> s x MaxCapacity 2 DPU = <DPU-seconds> DPU-seconds
datazone-<project id>-dev/output, the run's streams: jr_<run id>-driver, <…>
--- jr_<run id>-driver
reading s3://<bucket>/<domain id>/<project id>/shared/space-glue-job/inbox/
root
 |-- trade_date: date (nullable = true)
<the schema's other columns, then the counts, the plan and the written path>
```

`wait` waits for a run already started, the job's newest without an id, and prints the same reading. A
run goes on in Glue whatever happens to the terminal: Ctrl-C stops the wait, not the run.

```bash
/opt/awsds/venv/bin/python demo.py wait
```

`result` lists the folder the job wrote, reads its part file, and checks its rows against the same sums
computed in plain Python from the inbox's files, with `Decimal` and rounding half up as Spark rounds. It
exits 1 when they differ, naming the desk. The sample's sums, which the tests compute:

```text
desk       trades   quantity         notional
credit          3        120         11953.50
fx              3       1050          2222.00
rates           4        360         35675.00
```

```bash
/opt/awsds/venv/bin/python demo.py result
```

`clean` says what it deletes, and deletes it with `--yes`: the job, by DeleteJob, and every object under
`shared/space-glue-job/`. The runs' streams stay in the log groups, which keep them with no expiry:

```bash
/opt/awsds/venv/bin/python demo.py clean --yes
```

## What the project role needs

| Calls | Granted by | Read in this repository |
|---|---|---|
| GetJob of a name no job holds | `GetAGlueJobNoProjectHolds` in `sandbox/workflows/`, for the roles in `project_roles` and a name ending with the caller's project id | measured 2026-10-16 in Sandbox (`SUP-267`) |
| CreateJob with the project tag and the project role as its `Role`, StartJobRun, GetJobRun | the project role's policies, the create under the blueprint's `GlueCreateAndTagPermissions` | measured by `app-etl`'s first runs: 2026-10-16 in Sandbox (`log-stage-06i-sandbox-orchestration.md`) and 2026-10-19 in Staging (`log-stage-18-staging-deployment-project.md`) |
| GetTags, TagResource, UntagResource, UpdateJob | the operator's update path at 9.38.0, which a second run takes | not measured |
| GetJobRuns, DeleteJob | `wait` without an id, `clean` | not measured as a project role |
| PutObject, ListObjectsV2, GetObject, DeleteObjects under the project's `shared/` | `upload`, `result`, `clean` | not measured by this example |
| DescribeLogStreams, GetLogEvents on `datazone-<project id>-dev/output` and `/error` | `run`, `wait` | not measured |

A refused call prints its operation, its code and its whole message, and the command exits 2.

## The cost

A standard run bills its `ExecutionTime` times its `MaxCapacity` in DPU-seconds, and `MaxCapacity` here
is 2, two `G.1X` workers. Glue 6.0 is 0.308 USD per DPU-hour in `us-west-2` ([`docs/PRICING.md`](../../docs/PRICING.md),
the `AWSGlue` offer of 2026-10-12). `app-etl`'s transform, on the same two workers, read 131 s and 262
DPU-seconds in Staging on 2026-10-19, 0.0224 USD at that price. A run of this job ends by its `Timeout`, 15
minutes, at the latest: 1,800 DPU-seconds, 0.154 USD. The job definition bills nothing; the objects under
`shared/space-glue-job/` and the runs' log streams bill their storage, and the streams never expire.

## Exercises

Each exercise changes one thing and names what to read. A tracked file an exercise edits returns with
`git checkout -- <file>`.

1. **A second run.** `run` again: GetJob finds the job, GetTags finds its tag, every field matches, and no
   UpdateJob is sent. The run's id changes; the job stays.
2. **A changed definition.** `Timeout: 15` to `20` in the YAML, then `run`: it prints
   `Timeout differ: UpdateJob`. An edit to the YAML reaches the job at the next `run`; an edit to the
   script reaches it only after `upload`, since Glue reads the script from S3 at each run.
3. **More data.** `upload --rows 2000000`, then `run`: compare `rows read … in <n> partitions` and the
   run's `ExecutionTime` with the sample's. `result` then checks the sums over the same two million rows
   in plain Python.
4. **More workers.** `NumberOfWorkers: 3`, then `run` over the same data: the third worker adds an
   executor, and each second of the run bills 3 DPUs. Compare `ExecutionTime` and the DPU-seconds.
5. **An inferred schema.** In the script, `.schema(TRADES_SCHEMA)` replaced by
   `.option("inferSchema", True)`, then `upload` and `run`: the schema in the log reads `price: double`.
6. **A bad line.** A line with `abc` as its quantity added to `samples/trades.csv`, then `upload` and
   `run`: `FAILFAST` fails the first action, the run ends `FAILED`, and its `ErrorMessage` and the
   traceback in the driver's stream of `/output` say why.
7. **An asynchronous start.** `run --no-wait` returns with the run's id while Glue provisions the workers,
   and `wait` follows it. A second start while that run goes on is refused with
   `ConcurrentRunsExceededException`: the job allows one run at a time, `MaxConcurrentRuns` 1.

## References

The API this example calls, read 2026-12-02:

- Glue jobs, boto3's client:
  [`create_job`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/create_job.html),
  [`get_job`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job.html),
  [`update_job`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/update_job.html),
  [`delete_job`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/delete_job.html),
  [`get_tags`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_tags.html),
  [`tag_resource`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/tag_resource.html),
  [`untag_resource`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/untag_resource.html);
  the Glue API's [job structures](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-jobs-job.html).
- Glue job runs:
  [`start_job_run`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/start_job_run.html),
  [`get_job_run`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job_run.html),
  [`get_job_runs`](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_job_runs.html);
  the [run structures and states](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-jobs-runs.html).
- S3:
  [`put_object`](https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/put_object.html),
  [`list_objects_v2`](https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/list_objects_v2.html),
  [`get_object`](https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/get_object.html),
  [`delete_objects`](https://docs.aws.amazon.com/boto3/latest/reference/services/s3/client/delete_objects.html).
- CloudWatch Logs:
  [`describe_log_streams`](https://docs.aws.amazon.com/boto3/latest/reference/services/logs/client/describe_log_streams.html),
  [`get_log_events`](https://docs.aws.amazon.com/boto3/latest/reference/services/logs/client/get_log_events.html).

Glue's developer guide:

- [Job parameters](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-glue-arguments.html),
  the arguments Glue reserves.
- [Logging for AWS Glue jobs](https://docs.aws.amazon.com/glue/latest/dg/monitor-continuous-logging.html):
  `--custom-logGroup-prefix`, and the streams `<run id>-driver` and `<run id>-<executor number>`.
- [Accessing parameters with `getResolvedOptions`](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-crawler-pyspark-extensions-get-resolved-options.html).
- [Job properties for Spark jobs](https://docs.aws.amazon.com/glue/latest/dg/add-job.html): the worker types
  and their DPUs, vCPUs, memory and executors.
- [Release notes](https://docs.aws.amazon.com/glue/latest/dg/release-notes.html): Glue 6.0's Spark 4.1.1
  and Python 3.13.
- [Pricing](https://aws.amazon.com/glue/pricing/); the measured price is `docs/PRICING.md`'s.

The operator: the Amazon provider's
[`hooks/glue.py`](https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/hooks/glue.py)
and
[`operators/glue.py`](https://github.com/apache/airflow/blob/providers-amazon/9.38.0/providers/amazon/src/airflow/providers/amazon/aws/operators/glue.py)
at the tag `providers-amazon/9.38.0`.

Spark 4.1.1, the version Glue 6.0 runs:

- [CSV files](https://spark.apache.org/docs/4.1.1/sql-data-sources-csv.html): `header`, `inferSchema`,
  `mode`; [`DataFrameReader.csv`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrameReader.csv.html).
- [`DataFrame.cache`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.cache.html),
  [`DataFrame.explain`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.explain.html),
  [`functions.spark_partition_id`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.functions.spark_partition_id.html).
- [`DataFrame.coalesce`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.coalesce.html),
  [`DataFrame.sortWithinPartitions`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.sortWithinPartitions.html),
  [`DataFrameWriter.mode`](https://spark.apache.org/docs/4.1.1/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrameWriter.mode.html).
- [Performance tuning](https://spark.apache.org/docs/4.1.1/sql-performance-tuning.html): the partition
  size of a file read, the shuffle's partitions, adaptive query execution.
- [The RDD programming guide](https://spark.apache.org/docs/4.1.1/rdd-programming-guide.html): actions,
  transformations, shuffles and persistence, the model under the DataFrame.

In this repository: [`docs/plan/runbooks/sagemaker-application.md`](../../docs/plan/runbooks/sagemaker-application.md)
§G, the Glue jobs of an application; [`docs/plan/runbooks/serverless-workflows.md`](../../docs/plan/runbooks/serverless-workflows.md),
the workflows; [`docs/AWS_SUPPLEMENT.md`](../../docs/AWS_SUPPLEMENT.md) `SUP-267` and `SUP-268`, what the
project role and the operator do on a first run.
