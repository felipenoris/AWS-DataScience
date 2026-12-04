# A Spark session on AWS Glue, driven from a space with boto3

These files open a Glue interactive session from a terminal or a notebook of a SageMaker Unified Studio
space in the Sandbox project. They send Spark code to it as plain Python, read back what the code
printed and stop the session, with boto3's Glue client and no Jupyter magic. They are meant for learning
Spark: `demo.py` walks through the DataFrame API, the SQL engine and the ways a result travels, and
`shell.py` is a prompt where each statement typed runs on the session. The sibling example,
`examples/space-glue-job/`, creates and runs a workflow's Glue job by hand.

Nothing here has run against AWS. The files were written on 2026-12-02 in a session that made no AWS
call, against the house environment's lock: `boto3` and `botocore` 1.43.92, `pandas` 2.3.3, `pyarrow`
24.0.0, Python 3.12. The tests validate every request the scripts build against botocore 1.43.92's Glue
model, the one the space's client sends with. What a first run measures is under "What is not measured".

## How a Glue interactive session works

A Glue interactive session is a Spark application that Glue runs on workers of its own, billed while
the session lives. The space does not run Spark: it is a client that sends code as text and receives
text back.

```text
the space (boto3)                              the session (Glue workers)
create_session(Id, Role, Command, ...)  --->   Glue starts a driver and executors
get_session(Id)                         <---   PROVISIONING, then READY
run_statement(SessionId, Code)          --->   the driver runs the code
get_statement(SessionId, Id)            <---   WAITING, RUNNING, then AVAILABLE with the output
stop_session(Id)                        --->   Glue releases the workers; the bill stops
```

**The driver and the executors.** The driver is the Python interpreter that receives each statement,
keeps its variables and plans Spark's work as jobs made of tasks. The executors run the tasks in parallel,
one task per partition of the data. A DataFrame is a plan the driver holds; its rows exist on the
executors only while an action runs.

**A statement** is Python sent as text, like a notebook cell sent to a remote kernel. A variable one
statement defines is there for the next, and a statement that raises leaves the session and its variables
intact. What the code prints comes back, in `Statement.Output.Data.TextPlain`; whether a last bare
expression's value does too is not measured, so a statement prints what it wants returned. A session runs
one statement at a time: `RunStatement`'s errors include `SessionBusyException`.

**The states.** `Session.Status` is `PROVISIONING` while Glue starts the workers, `READY` once the
session takes statements, then `STOPPING` and `STOPPED`; `FAILED` carries an `ErrorMessage` with the
cause, and `TIMEOUT` ends a session that reached a timeout. `Statement.State` goes from `WAITING` to
`RUNNING` to `AVAILABLE`, or to `CANCELLING` and `CANCELLED`. An `AVAILABLE` statement whose code raised
has `Output.Status` `ERROR`, with `ErrorName`, `ErrorValue` and `Traceback`.

**The identity and the network.** The session runs as the project role, the identity behind the space's
own credentials, so Spark reads and writes what the project can. The request names the project's two
Glue network connections, `datazone-glue-network-connection-<subnet id>-<project id>-dev`
([`SUP-359`](../../docs/AWS_SUPPLEMENT.md)), which put the workers in the project's subnets: a session
without one runs outside the VPC, and no organization policy requires one
([`TM-30`](../../docs/plan/threat-model.md) says so of a Glue job). The session's `Id` begins with the
project's id, the form the notebook magic gives its sessions, and it carries the project tag
`AmazonDataZoneProject`, as the workflow's Glue job does.

**A result travels as text or through S3.** A small table comes back as one line of JSON the session
prints and the space parses (`GlueSession.rows`). A large one is written by the executors as Parquet
under the project's `shared/` prefix, where the space reads it with boto3 and pyarrow.

**The cost.** A session is billed by the DPU-second for as long as it lives, idle time included, and a
G.1X worker is 1 DPU. [`PRICING.md`](../../docs/PRICING.md) §5 holds the `us-west-2` rates: 0.308 USD
per DPU-hour from Glue 6.0, 0.44 before. Left out of the request, `IdleTimeout` and `Timeout` both
default to 2880 minutes, so every preset sets both. `make status` does not see a session (Lesson 81 in
[`lessons.md`](../../docs/plan/lessons.md)): a script killed before its `finally`, or a notebook kernel
that died, leaves the session billing until its idle timeout, and `sessions.py` lists and stops it.
`DPUSeconds` reads 0.0 when a session stops and is filled in later, below `ExecutionTime` times the
workers under auto scaling, and it is what the bill charges ([`SUP-368`](../../docs/AWS_SUPPLEMENT.md)).

## The API, call by call

Each call is boto3's low-level Glue client, `boto3.client("glue")`. The shapes were read from botocore
1.43.92's Glue model, `botocore/data/glue/2017-03-31/service-2.json.gz`, the client the house image runs;
the pages are boto3 1.44.17's, read 2026-12-02.

| Call | What it does here | Documentation |
|---|---|---|
| `create_session` | Creates the session the request describes: `Id`, `Role`, `Command`, `Connections`, `Tags`, `GlueVersion`, `WorkerType`, `NumberOfWorkers`, `IdleTimeout`, `Timeout` and `DefaultArguments`. It answers at once, the session `PROVISIONING` | [create_session](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/create_session.html) |
| `get_session` | The session's `Status`, its `ErrorMessage`, its size and its consumption, `ExecutionTime` and `DPUSeconds` | [get_session](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_session.html) |
| `run_statement` | Hands the driver up to 68000 bytes of code and answers the statement's `Id`, an integer | [run_statement](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/run_statement.html) |
| `get_statement` | The statement's `State`, and its `Output`: `Data.TextPlain`, or `ErrorName`, `ErrorValue` and `Traceback` | [get_statement](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/get_statement.html) |
| `cancel_statement` | Cancels the statement running; the session keeps its variables | [cancel_statement](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/cancel_statement.html) |
| `stop_session` | Releases the workers, which ends the bill | [stop_session](https://docs.aws.amazon.com/boto3/latest/reference/services/glue/client/stop_session.html) |
| `list_sessions` | Every session the caller may list, one page per call, `NextToken` asking for the next; `sessions.py` keeps those whose id begins with the project's | read from botocore's model |

The Glue developer guide's reference for the same operations, with the length limits of each field:
[Interactive sessions API](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-api-interactive-sessions.html).
Its overview, with the two kinds of session, Livy statements (these files' kind) and Spark Connect:
[Building AWS Glue jobs with interactive sessions](https://docs.aws.amazon.com/glue/latest/dg/interactive-sessions-overview.html).
The arguments `DefaultArguments` carries are Glue's job parameters, `--conf`, `--datalake-formats`,
`--enable-auto-scaling` and `--enable-lakeformation-fine-grained-access` among them:
[Using job parameters in AWS Glue jobs](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-glue-arguments.html).
That page does not list `--custom-logGroup-prefix`, which the workflow's job passes and the `job` preset
copies.

## The presets

A preset is the part of the request that sizes the session and configures its Spark (`session.py`,
`preset()`).

| Preset | Glue | Workers | Idle timeout, timeout | Arguments | Cost per hour it lives |
|---|---|---|---|---|---|
| `job` | 6.0 | 2 G.1X | 15 and 120 minutes | the Iceberg catalog `glue_catalog`, the job's log prefix | 0.616 USD |
| `fine-grained` | 5.0 | up to 10 G.1X, under auto scaling | 60 and 120 minutes | auto scaling, Lake Formation's fine-grained access control | up to 4.40 USD |

`job` reproduces the app-etl workflow's Glue task ([`app-etl.yaml`](../app-etl/workflows/app-etl.yaml),
task `transform`) without its lineage listener, so code tried in the session runs unchanged in that job;
`tests/test_presets.py` fails when the two differ. `fine-grained` reproduces the session the portal's
`project.spark.fineGrained` connection opened on 2026-11-14, which averaged 2.8 DPU and billed 0.3971
USD for 19 minutes of run (`SUP-368`). Under it, Glue applies the column, row and cell permissions Lake
Formation grants on the tables Spark reads, which a governed table needs.

A field of the request can be overridden whole:
`open_session(values, "job", NumberOfWorkers=4, IdleTimeout=30)`.

## The values

The scripts read `space_values.json` beside them, untracked (`.gitignore`): the JSON awsds-workflows'
`scripts/space_values.py` prints inside the space, with `REGION`, `ACCOUNT_ID`, `PROJECT_ROLE_NAME`,
`PROJECT_ID`, `DOMAIN_ID`, `PROJECTS_BUCKET`, `SUBNET_AZ1` and `SUBNET_AZ2` among its keys. The commit
gate refuses an account id in a tracked file, so the file never reaches git. In the space, from this
folder in the clone:

```bash
curl -fsSL https://raw.githubusercontent.com/felipenoris/awsds-workflows/main/scripts/space_values.py -o /tmp/space_values.py
```

```bash
/opt/awsds/venv/bin/python /tmp/space_values.py > space_values.json
```

## Running it

The Sandbox estate is up (`make up ENV=sandbox` on the laptop: Glue's interface endpoint is in the core
list every apply creates, so no `GROUPS=` is needed), and a space on the house image runs in a Sandbox
project with a clone of this repository. From this folder, in the space's terminal:

```bash
/opt/awsds/venv/bin/python demo.py
```

```bash
/opt/awsds/venv/bin/python shell.py
```

```bash
/opt/awsds/venv/bin/python sessions.py
```

`demo.py --keep` leaves its session running for `shell.py --session-id <id>`, and `demo.py --table
<database>.<table>` adds a read of a catalog table; a governed one needs `--preset fine-grained`. In a
notebook, the same library:

```python
import sys

sys.path.insert(0, "<the clone>/examples/space-glue-interactive")
from session import load_values, open_session

values = load_values()
with open_session(values) as session:  # the job preset; the session stops when the block ends
    print(session.run("print(spark.range(1_000_000).count())"))
```

## What the demo teaches

`demo.py` prints each step's explanation, the code it sends and what came back:

1. **The session's Spark and Python**: the versions the session runs, and so the PySpark documentation
   that applies; `defaultParallelism`, the tasks Spark runs at once.
2. **Variables live on the driver**: a variable defined in one statement is read by the next.
3. **A DataFrame is a plan**: transformations (`range`, `selectExpr`) return at once and compute
   nothing; `printSchema` and `explain` show what the plan will produce and how.
4. **An action runs the plan**: `count` starts a job of one task per partition; `spark_partition_id`
   shows how the rows are spread.
5. **Grouping moves rows between executors**: `groupBy` and `agg` shuffle the rows, the `Exchange` in
   the plan; `show` runs it.
6. **The same engine answers SQL**: a temporary view and `spark.sql` compile to the same kind of plan.
7. **A small result comes back as text**: `collect` on the driver, one line of JSON, a pandas DataFrame
   in the space.
8. **A large result goes through S3**: Parquet written in parallel, one folder per `partitionBy` value,
   read back by Spark and by the space.
9. **An error leaves the session running**: an `AnalysisException` for a missing table, raised before
   any job, then a statement that still reads the variables.
10. **A table of the catalog**, with `--table`: Lake Formation decides what the project role reads.

Questions to take to `shell.py` once the demo has run with `--keep`:

- Where does a filter sit in the plan, before or after the `Exchange` of the shuffle?
  `trades.filter("desk = 'fx'").groupBy("desk").count().explain()`
- How many partitions does a shuffle produce?
  `print(spark.conf.get("spark.sql.shuffle.partitions"), by_desk.rdd.getNumPartitions())`
- What does `cache` change on a second action? Time `trades.count()` before and after `trades.cache()`.
- What does `repartition(8)` do to the rows per partition?
  `trades.repartition(8).groupBy(F.spark_partition_id()).count().show()`

## What is not measured

No call here has run, and these are what a first run reads:

- Whether the project role creates a session from a space with this request. The only sessions read
  here are the notebook magic's (`SUP-368`, `SUP-519`); whether its policies require the project tag, the
  id's prefix or the connections on a session, and what they refuse, is unknown.
- Whether a session without `--spark-logs-s3-uri` and `--spark-event-logs-path` starts: neither preset
  sets them. A notebook's session carries both, composed from its space's `ProjectS3Path`, and fails at
  start when the project role cannot write there, as from a space of a `SageMakerAIDomain` blueprint
  domain (`SUP-519`, 2026-12-04); the session `fine-grained` reproduces carried both under its project's
  `dev/glue/`.
- How long a session stays `PROVISIONING`, and whether an idle timeout ends it `TIMEOUT` or `STOPPED`.
- Whether `--custom-logGroup-prefix` moves a session's logs, and where a session's logs go.
- Whether a statement's last bare expression comes back as its value; the scripts print what they want.
- Whether `list_sessions` is granted to the project role.
- Which of the demo's steps run under `fine-grained`: they were written for `job`.

## Layout

| File | What it is |
|---|---|
| `session.py` | The library: the values, the presets, the request, `GlueSession` (start, run, rows, stop) |
| `demo.py` | The walk through Spark, one statement per step |
| `shell.py` | A Spark prompt in the terminal, one statement per entry |
| `sessions.py` | The project's sessions, listed with their consumption, and their stop |
| `tests/` | The offline tests, a Glue client double checked against botocore's model |
| `pyproject.toml`, `uv.lock`, `.python-version` | The tests' environment, at the house lock's versions |
| `.gitignore` | Keeps `space_values.json` out of git |

## The tests

On a laptop, from this folder, `uv run pytest` runs them offline. The Glue client double validates each
request against botocore 1.43.92's model and answers from a script: the tests read the order of the
calls, the stop after a failed start, a statement's error and its cancellation, the `job` preset against
`examples/app-etl/workflows/app-etl.yaml`, every statement the demo sends parsed as Python, and the
prompt's reading of a block.
