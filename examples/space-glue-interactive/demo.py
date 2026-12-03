"""A first walk through Spark on a Glue interactive session, run from a space's terminal.

    /opt/awsds/venv/bin/python demo.py                          # the job preset: Glue 6.0, two G.1X workers
    /opt/awsds/venv/bin/python demo.py --keep                   # leave the session running for shell.py
    /opt/awsds/venv/bin/python demo.py --table DATABASE.TABLE   # also read a table of the catalog

Each step prints what it teaches, the code it sends and what the session printed back. The code runs on
the session's driver, not in this process: this script holds the session's id and the text that returns.
A step whose code raises prints the error, and the walk goes on. The session stops at the end, after
Ctrl-C and after a refused call, unless --keep is given.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import textwrap

import boto3
from botocore.exceptions import ClientError
from session import (
    EXAMPLE_DIR,
    PRESETS,
    GlueSession,
    StatementError,
    client,
    create_request,
    load_values,
    refusal,
    rows_code,
    shared_uri,
)

WIDTH = 100

# The statements, in the order the walk sends them. Each is plain Python for the driver, where `spark`,
# the SparkSession, is defined by the session's first statement (session.py, SPARK_BOOTSTRAP).

VERSIONS = """\
import sys
print("Spark", spark.version)
print("Python", sys.version.split()[0])
print("defaultParallelism", spark.sparkContext.defaultParallelism)"""

STATE = """\
n = 1_000_000
print("n =", n)"""

PLAN = """\
trades = spark.range(n).selectExpr(
    "id AS trade_id",
    "element_at(array('rates', 'credit', 'fx', 'equities'), CAST(id % 4 AS INT) + 1) AS desk",
    "round(rand(42) * 1000000, 2) AS notional",
)
trades.printSchema()
trades.explain()"""

ACTION = """\
import time
from pyspark.sql import functions as F

started = time.time()
print(trades.count(), "rows counted in", round(time.time() - started, 1), "s")
trades.groupBy(F.spark_partition_id().alias("partition")).count().orderBy("partition").show()"""

SHUFFLE = """\
from pyspark.sql import functions as F

by_desk = (
    trades.groupBy("desk")
    .agg(
        F.count("*").alias("trades"),
        F.round(F.sum("notional"), 2).alias("notional"),
        F.round(F.avg("notional"), 2).alias("avg_notional"),
    )
    .orderBy("desk")
)
by_desk.explain()
by_desk.show()"""

SQL = """\
trades.createOrReplaceTempView("trades")
spark.sql(
    "SELECT desk, COUNT(*) AS trades, ROUND(SUM(notional), 2) AS notional "
    "FROM trades WHERE notional > 500000 GROUP BY desk ORDER BY desk"
).show()"""

ERROR = 'spark.table("no_such_database.no_such_table")'

STILL_HERE = 'print("n is still", n, "and trades still has", trades.count(), "rows")'


def write_and_read(uri: str) -> str:
    return f"""\
trades_uri = "{uri}"
trades.write.mode("overwrite").partitionBy("desk").parquet(trades_uri)
back = spark.read.parquet(trades_uri)
print("rows read back:", back.count())
back.groupBy("desk").count().orderBy("desk").show()"""


def read_table(name: str) -> str:
    return f"""\
table = spark.table("{name}")
table.printSchema()
print("rows:", table.count())"""


def heading(title: str) -> None:
    print(f"\n=== {title}\n")


def explain(text: str) -> None:
    print(textwrap.fill(" ".join(text.split()), WIDTH), end="\n\n")


def lesson(session: GlueSession, title: str, text: str, code: str) -> None:
    """One step: what it teaches, the code sent, and what the session printed or the error it raised."""
    heading(title)
    explain(text)
    print(textwrap.indent(code, "  > "), end="\n\n")
    try:
        output = session.run(code)
    except StatementError as error:
        first_lines = "\n".join(error.value.splitlines()[:3])
        print(textwrap.indent(f"{error.name}: {first_lines}", "  ! "))
        return
    print(
        textwrap.indent(output.rstrip("\n"), "  | ") if output.strip() else "  | (nothing printed)"
    )


def list_written_files(values: dict, uri: str) -> None:
    """What the executors wrote, read from the space with boto3 and pyarrow, the house image's libraries."""
    import pyarrow.parquet as pq

    s3 = boto3.client("s3", region_name=values["REGION"])
    bucket, _, prefix = uri.removeprefix("s3://").partition("/")
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix)
    try:
        files = [
            o for page in pages for o in page.get("Contents", []) if o["Key"].endswith(".parquet")
        ]
    except ClientError as error:
        print(f"  ! {refusal(error)}")
        return
    folders: dict[str, list] = {}
    for obj in files:
        folders.setdefault(obj["Key"][len(prefix) :].split("/")[0], []).append(obj)
    for folder, objects in sorted(folders.items()):
        size = sum(o["Size"] for o in objects) / 2**20
        print(f"  | {folder}: {len(objects)} Parquet files, {size:.1f} MiB")
    if files:
        body = s3.get_object(Bucket=bucket, Key=files[0]["Key"])["Body"].read()
        print(f"\n  The first file, {files[0]['Key'].rsplit('/', 1)[-1]}, read in the space:\n")
        frame = pq.read_table(io.BytesIO(body)).to_pandas()
        print(textwrap.indent(frame.head().to_string(), "  | "))


def walk(session: GlueSession, values: dict, table: str | None) -> None:
    lesson(
        session,
        "The session's Spark and Python",
        """The session answers which Spark and Python it runs, and so which version of the PySpark
        documentation applies. defaultParallelism is the number of tasks Spark runs at once across the
        executors' cores.""",
        VERSIONS,
    )
    lesson(
        session,
        "Variables live on the driver between statements",
        """Every statement runs in the same Python interpreter on the driver, as the cells of one notebook
        share a kernel: n, defined here, is read by the steps that follow.""",
        STATE,
    )
    lesson(
        session,
        "A DataFrame is a plan",
        """spark.range and selectExpr are transformations: each returns a new DataFrame at once and
        describes a computation without running it. selectExpr takes Spark SQL expressions. printSchema
        shows the columns the plan yields, and explain the physical plan Spark chose. No row has been
        computed yet.""",
        PLAN,
    )
    lesson(
        session,
        "An action runs the plan",
        """count is an action: Spark turns the plan into a job, splits the rows into partitions and runs one
        task per partition on the executors. This is the first step that makes the workers compute. The
        table that follows counts the rows of each partition: spark_partition_id names the partition a row
        is in.""",
        ACTION,
    )
    lesson(
        session,
        "Grouping moves rows between executors",
        """groupBy needs every row of a desk in one place, so Spark shuffles the rows between the executors:
        the Exchange in the plan. agg computes the aggregates, and show is the action that runs the job and
        prints the first rows.""",
        SHUFFLE,
    )
    lesson(
        session,
        "The same engine answers SQL",
        """A DataFrame registered as a temporary view is a table to spark.sql, and the SQL compiles to the
        same kind of plan as DataFrame code. The view lives in this session only.""",
        SQL,
    )

    heading("A small result comes back as text")
    explain(
        """Text is what crosses from the session to the space. The session prints the rows as one line of
        JSON, and the space parses that line into a pandas DataFrame, which lives in the space's memory. collect gathers
        the rows into the driver first, so this way suits a small result."""
    )
    print(textwrap.indent(rows_code("by_desk", 1000), "  > "), end="\n\n")
    try:
        import pandas as pd

        print(textwrap.indent(pd.DataFrame(session.rows("by_desk")).to_string(), "  | "))
    except StatementError as error:
        print(f"  ! {error}")

    uri = shared_uri(values, EXAMPLE_DIR, "trades/")
    lesson(
        session,
        "A large result goes through S3",
        """The executors write Parquet in parallel, at least one file per partition, under the project's
        shared/ prefix. partitionBy makes one folder per desk, named desk=<value>, and mode("overwrite")
        replaces what an earlier run wrote. Reading the folder back, Spark finds the desk column in the
        folder names: a Parquet file of one folder holds the other columns only, as the space's own read
        below shows.""",
        write_and_read(uri),
    )
    list_written_files(values, uri)

    lesson(
        session,
        "An error leaves the session running",
        """A statement that raises comes back as an error carrying the exception's name, its message and
        its traceback. Here Spark cannot find the table, before any job runs.""",
        ERROR,
    )
    lesson(
        session,
        "The variables survived the error",
        """The session and its variables survive a failed statement: the next one still reads n and
        trades.""",
        STILL_HERE,
    )

    if table:
        lesson(
            session,
            "A table of the catalog",
            """spark.table reads a table the Glue Data Catalog describes, and Lake Formation decides what
            the project role may read of it: a governed table needs the fine-grained preset. The step
            prints the schema and the row count, never a row.""",
            read_table(table),
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--preset", choices=PRESETS, default="job", help="session.py, preset()")
    parser.add_argument("--table", metavar="DATABASE.TABLE", help="also read this table")
    parser.add_argument(
        "--keep", action="store_true", help="leave the session running, for shell.py --session-id"
    )
    args = parser.parse_args()

    values = load_values()
    glue = client(values)
    request = create_request(values, args.preset)

    heading("The request")
    explain(
        """create_session receives this request. Role is the identity Spark runs as, Connections put the
        workers in the project's subnets, and the preset gives the Glue version, the workers, the timeouts
        in minutes and the arguments Glue passes to Spark."""
    )
    print(textwrap.indent(json.dumps(request, indent=2), "  "))
    print(f"\nStarting {request['Id']}: PROVISIONING until Glue has started the workers.")
    try:
        session = GlueSession.start(glue, request)
    except ClientError as error:
        print(refusal(error), file=sys.stderr)
        return 1
    print("READY")

    try:
        walk(session, values, args.table)
    except ClientError as error:
        print(refusal(error), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\ninterrupted", file=sys.stderr)
        return 130
    finally:
        if args.keep:
            heading("The session keeps running")
            print(f"  shell.py --session-id {session.id}    takes it up")
            print(f"  sessions.py stop {session.id}         stops it")
        else:
            session.stop()
            state = session.describe()
            heading("The session stopped")
            print(f"  Status {state['Status']}, ExecutionTime {state.get('ExecutionTime')} s,")
            print(
                f"  DPUSeconds {state.get('DPUSeconds')}, filled in after the stop: sessions.py reads it"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
