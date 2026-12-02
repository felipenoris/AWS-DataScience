"""The Spark job: each desk's trade count, quantity and notional, from the trades under --SOURCE_PATH.

Glue runs this file on the Spark driver of a run (the job's `Command.Name` is `glueetl`), with the
run's arguments in `sys.argv`. The driver plans the work; the executors, on the run's workers, read
the files and compute. A DataFrame is a plan, not data: `read`, `withColumn` and `groupBy` add steps
to it, and nothing runs until an action (`collect`, `count`, `write`) asks for a result. Spark then
cuts the plan into stages at each shuffle, and each stage into one task per partition of its data.

The steps, as the functions below take them:

1. `read_trades`: the CSV files under --SOURCE_PATH, read with an explicit schema.
2. `notional_by_desk`: each trade's notional, quantity times price, then one row per desk.
3. `write_csv`: the result as one CSV file with a header, in the folder --TARGET_PATH.
4. `main`: reads the arguments, runs the steps, reads the result back and counts it.

What the job prints goes to the run's log group, `<prefix>/output`, in the stream `<run id>-driver`,
kept with no expiry. It prints counts, the schema, the plan and paths, never a value of the data, as
examples/app-etl's job does: a log is a copy of the data that nothing governs.

Glue 6.0 runs it (Spark 4.1.1, Python 3.13). The tests read it without running it: pyspark and awsglue
exist on Glue's workers, not in the space.
"""

from __future__ import annotations

import sys

from awsglue.utils import getResolvedOptions
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

# The run's arguments the script reads. StartJobRun's Arguments carry them as "--SOURCE_PATH" and
# "--TARGET_PATH" (the task's script_args), and getResolvedOptions fails the run when one is missing.
ARGUMENTS = ["SOURCE_PATH", "TARGET_PATH"]

# The schema, written out rather than inferred. Inference reads the files once more and guesses: a
# price would become a double, a binary floating-point number that cannot hold 0.1 exactly. A
# DECIMAL(18,4) holds 18 digits, 4 of them after the point, exactly, as money needs.
TRADES_SCHEMA = (
    "trade_date DATE, desk STRING, instrument STRING, quantity BIGINT, price DECIMAL(18,4)"
)


def read_trades(spark: SparkSession, path: str) -> DataFrame:
    """Every CSV file under `path`, the first line of each a header.

    FAILFAST fails the run on a line that does not fit the schema; the default, PERMISSIVE, turns
    the line's fields into nulls and carries on. Nothing is read here: this returns a plan.
    """
    return (
        spark.read.schema(TRADES_SCHEMA).option("header", True).option("mode", "FAILFAST").csv(path)
    )


def notional_by_desk(trades: DataFrame) -> DataFrame:
    """One row per desk: its trade count, total quantity and total notional rounded to cents.

    `withColumn` is a narrow transformation: each output row comes from one input row, so every
    partition is computed where it sits and no data moves. `groupBy` is a wide one: a desk's rows may
    sit in any partition, so Spark shuffles them, sending each row to the task that owns its desk. A
    shuffle is the costly step of most jobs, and the plan shows it as an `Exchange`. `agg` sums each
    partition before the shuffle and the partial sums after it, so one row per desk and partition
    crosses the network, not every trade.
    """
    return (
        trades.withColumn("notional", F.col("quantity") * F.col("price"))
        .groupBy("desk")
        .agg(
            F.count(F.lit(1)).alias("trades"),
            F.sum("quantity").alias("quantity"),
            F.round(F.sum("notional"), 2).alias("notional"),
        )
    )


def write_csv(result: DataFrame, path: str) -> None:
    """The result as one CSV file with a header in the folder `path`, which the write empties first.

    Spark writes one file per partition into the folder and names each itself
    (`part-00000-<uuid>-c000.csv`). `coalesce(1)` merges the partitions into one without a shuffle,
    so the folder holds one file: right for a few rows, a bottleneck for many, since one task then
    writes everything. With one partition, `sortWithinPartitions` orders the file by desk without the
    shuffle a global `orderBy` adds. `mode("overwrite")` replaces what an earlier run wrote, so a
    second run leaves the same folder.
    """
    (
        result.coalesce(1)
        .sortWithinPartitions("desk")
        .write.mode("overwrite")
        .option("header", True)
        .csv(path)
    )


def main(argv: list[str]) -> None:
    arguments = getResolvedOptions(argv, ARGUMENTS)
    # Glue has started Spark before the script runs: getOrCreate returns that session.
    spark = SparkSession.builder.getOrCreate()

    # The trades feed two actions, the partition count below and the write, and Spark reads the files
    # once per action. cache() keeps what the first action reads in the executors' memory for the
    # second.
    print(f"reading {arguments['SOURCE_PATH']}")
    trades = read_trades(spark, arguments["SOURCE_PATH"]).cache()
    trades.printSchema()

    # An action: one row per partition, holding the partition's number and its row count.
    # spark_partition_id() is evaluated where the rows sit, before the groupBy's shuffle.
    partitions = trades.groupBy(F.spark_partition_id().alias("partition")).count().collect()
    rows = sum(row["count"] for row in partitions)
    print(f"rows read: {rows}, in {len(partitions)} partitions")

    result = notional_by_desk(trades)
    # The physical plan: the scan of the cached trades, the partial aggregate, the Exchange (the
    # shuffle) and the final aggregate. Printing it runs nothing.
    result.explain(mode="formatted")

    write_csv(result, arguments["TARGET_PATH"])
    written = spark.read.option("header", True).csv(arguments["TARGET_PATH"]).count()
    print(f"rows written: {written}, to {arguments['TARGET_PATH']}")


if __name__ == "__main__":
    main(sys.argv)
