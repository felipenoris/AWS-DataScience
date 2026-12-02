"""The Spark script, read without running it: pyspark and awsglue exist on Glue's workers alone.

What can be checked here is the contract between the files: the arguments the task passes and the
script reads, the columns the sample holds and the schema declares, the columns the job writes and
demo.py's result reads.
"""

from __future__ import annotations

import ast
import csv
import io
from pathlib import Path

import demo
import job
from fakes import VALUES

SCRIPT = demo.SCRIPT
TREE = ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT))


def constant(name: str):
    """The literal value of a module-level assignment of the script."""
    for node in TREE.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise AssertionError(f"{SCRIPT.name} assigns no {name}")


def test_the_script_compiles() -> None:
    compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec")


def test_the_script_reads_the_arguments_the_task_passes() -> None:
    task = job.load_task(job.variables(VALUES))
    passed = {name.removeprefix("--") for name in task["script_args"]}
    assert set(constant("ARGUMENTS")) == passed


def test_the_schema_declares_the_samples_columns_in_order() -> None:
    declared = [column.split()[0] for column in constant("TRADES_SCHEMA").split(", ")]
    header = next(csv.reader(io.StringIO(demo.SAMPLE.read_text(encoding="utf-8"))))
    assert declared == header


def test_the_job_writes_the_columns_result_reads() -> None:
    function = next(
        node
        for node in TREE.body
        if isinstance(node, ast.FunctionDef) and node.name == "notional_by_desk"
    )
    aliases = {
        node.args[0].value
        for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "alias"
    }
    # The aggregates, beside the groupBy's key, desk: written_totals reads these four columns.
    assert aliases == {"trades", "quantity", "notional"}


def test_the_sample_is_app_etls() -> None:
    app_etl = Path(__file__).resolve().parents[2] / "app-etl" / "samples" / "trades.csv"
    assert demo.SAMPLE.read_bytes() == app_etl.read_bytes()
