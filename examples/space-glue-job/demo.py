"""space-glue-job's commands: a workflow task's Glue job, uploaded, created, run and read from a space.

Run in a terminal of a JupyterLab space, from examples/space-glue-job/ in a clone of this repository,
with the house interpreter, /opt/awsds/venv/bin/python, in this order:

    render          the CreateJob and StartJobRun requests the task sends; no AWS call
    upload          the Spark script and the trades into the project's shared prefix (PutObject)
    run             GetJob, CreateJob or UpdateJob, StartJobRun, then the run until it ends, and its log
    wait [RUN_ID]   the run until it ends, and its log; the job's newest run without an id
    result          the folder Spark wrote, read and checked against the same sums in plain Python
    clean --yes     the job, and every object under shared/space-glue-job/, deleted

Every call runs with the space's credentials, the project role's. A refused call prints its operation,
its code and its whole message, and the command exits 2.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import random
import sys
from collections.abc import Iterable
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import boto3
import job
from botocore.exceptions import ClientError

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "glue" / "notional_by_desk.py"
SAMPLE = HERE / "samples" / "trades.csv"
EXAMPLE_DIR = "space-glue-job"
TRADES_NAME = "trades.csv"
CENT = Decimal("0.01")
PRICE_STEP = Decimal("0.0001")

# The synthetic trades of `upload --rows`: each desk's instruments, each with the mid price a trade's
# price stays within 1% of.
INSTRUMENTS = {
    "credit": (("IG5Y", "101.10"), ("HY5Y", "95.10")),
    "fx": (("EURUSD", "1.0850"), ("USDBRL", "5.4200")),
    "rates": (("UST2Y", "99.75"), ("UST10Y", "98.40")),
}
FIRST_DAY = date(2026, 10, 1)

Totals = dict[str, tuple[int, int, Decimal]]


def parse_vars(pairs: list[str]) -> dict[str, str]:
    """--var NAME=VALUE, given once per variable."""
    extra = {}
    for pair in pairs:
        name, sep, value = pair.partition("=")
        if not sep or not name:
            raise ValueError(f"--var takes NAME=VALUE, not {pair!r}")
        extra[name] = value
    return extra


def example(args: argparse.Namespace) -> tuple[dict, dict]:
    """The space's values, and this example's task with its placeholders replaced."""
    values = job.load_values(args.values)
    return values, job.load_task(job.variables(values, parse_vars(args.var)))


def client(values: dict, task: dict, service: str):
    """A boto3 client in the task's Region. It finds the space's credentials itself."""
    return boto3.client(service, region_name=task.get("region_name") or values["REGION"])


def cmd_render(args: argparse.Namespace) -> int:
    values = job.load_values(args.values)
    task = job.load_task(job.variables(values, parse_vars(args.var)), args.workflow, args.task)
    request, run = job.job_request(task), job.run_request(task)
    print("CreateJob request (UpdateJob's JobUpdate holds the same fields but Name and Tags):")
    print(json.dumps(request, indent=2))
    print("StartJobRun request:")
    print(json.dumps(run, indent=2))
    groups = job.log_groups(request, run["Arguments"])
    print(f"The run's log groups: {groups['output']} and {groups['error']}")
    if job.ignored(task):
        print(f"Task fields no request carries: {', '.join(job.ignored(task))}")
    return 0


def put(s3, uri: str, body: bytes) -> None:
    bucket, key = job.split_s3_uri(uri)
    s3.put_object(Bucket=bucket, Key=key, Body=body)
    print(f"PutObject {uri} ({len(body)} bytes)")


def synthetic_trades(rows: int, seed: int = 1729) -> bytes:
    """`rows` trades in the samples' columns; the same `rows` and `seed` give the same bytes."""
    rng = random.Random(seed)
    desks = sorted(INSTRUMENTS)
    lines = ["trade_date,desk,instrument,quantity,price"]
    for _ in range(rows):
        desk = rng.choice(desks)
        instrument, mid = rng.choice(INSTRUMENTS[desk])
        price = (Decimal(mid) * (10000 + rng.randint(-100, 100)) / 10000).quantize(PRICE_STEP)
        day = FIRST_DAY + timedelta(days=rng.randrange(28))
        lines.append(f"{day.isoformat()},{desk},{instrument},{rng.randint(1, 500)},{price}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def cmd_upload(args: argparse.Namespace) -> int:
    values, task = example(args)
    s3 = client(values, task, "s3")
    put(s3, job.job_request(task)["Command"]["ScriptLocation"], SCRIPT.read_bytes())
    trades = SAMPLE.read_bytes() if args.rows is None else synthetic_trades(args.rows)
    put(s3, task["script_args"]["--SOURCE_PATH"] + TRADES_NAME, trades)
    return 0


def print_log(logs, group: str, run_id: str) -> None:
    """The driver's stream of the run in `group`, after the names of every stream of the run."""
    try:
        streams = job.run_streams(logs, group, run_id)
        print(f"{group}, the run's streams: {', '.join(streams) or 'none yet'}")
        stream = job.driver_stream(run_id)
        if stream not in streams:
            print(f"no stream {stream} yet: `demo.py wait {run_id}` reads the log again")
            return
        lines = job.log_lines(logs, group, stream)
    except ClientError as err:
        print(job.refusal(err))
        return
    print(f"--- {stream}")
    for line in lines:
        print(line)


def report(args: argparse.Namespace, values: dict, task: dict, glue, run_id: str) -> int:
    """Wait for the run, print its reading and its driver's log; exit 0 on SUCCEEDED alone, as the
    operator fails the task on any other state."""
    try:
        run = job.wait_for_run(glue, task["job_name"], run_id)
    except KeyboardInterrupt:
        print(f"\nthe run goes on in Glue: `demo.py wait {run_id}` waits for it again")
        return 130
    for line in job.summary(run):
        print(line)
    groups = job.log_groups(job.job_request(task), job.run_request(task)["Arguments"])
    print_log(client(values, task, "logs"), groups[args.log], run_id)
    return 0 if run["JobRunState"] == "SUCCEEDED" else 1


def cmd_run(args: argparse.Namespace) -> int:
    values, task = example(args)
    glue = client(values, task, "glue")
    request = job.job_request(task)
    job.put_job(
        glue, request, bool(task.get("update_config")), job.job_arn(values, request["Name"])
    )
    run_id = job.start_run(glue, job.run_request(task))
    if args.no_wait:
        print(f"the run goes on in Glue: `demo.py wait {run_id}` waits for it")
        return 0
    return report(args, values, task, glue, run_id)


def cmd_wait(args: argparse.Namespace) -> int:
    values, task = example(args)
    glue = client(values, task, "glue")
    run_id = args.run_id or job.latest_run_id(glue, task["job_name"])
    return report(args, values, task, glue, run_id)


def list_objects(s3, uri: str) -> list[tuple[str, int]]:
    """Every object under the prefix `uri`, as (key, size), through ListObjectsV2's pages."""
    bucket, prefix = job.split_s3_uri(uri)
    found: list[tuple[str, int]] = []
    request = {"Bucket": bucket, "Prefix": prefix}
    while True:
        page = s3.list_objects_v2(**request)
        found.extend((item["Key"], item["Size"]) for item in page.get("Contents", []))
        if not page.get("IsTruncated"):
            return found
        request["ContinuationToken"] = page["NextContinuationToken"]


def spark_reads(key: str) -> bool:
    """Whether Spark reads the object as data: it skips names starting with "_" or ".", such as
    the `_SUCCESS` marker a write may leave."""
    name = key.rsplit("/", 1)[-1]
    return bool(name) and not name.startswith(("_", "."))


def read_texts(s3, uri: str, keys: Iterable[str]) -> list[str]:
    bucket, _ = job.split_s3_uri(uri)
    return [s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8") for key in keys]


def expected_totals(texts: Iterable[str]) -> Totals:
    """Each desk's trade count, quantity and notional: the job's sums, in plain Python.

    Decimal keeps prices exact as Spark's DECIMAL does, and the notional is rounded to cents half
    up, as Spark's `round` rounds.
    """
    sums: dict[str, list] = {}
    for text in texts:
        for row in csv.DictReader(io.StringIO(text)):
            quantity = int(row["quantity"])
            entry = sums.setdefault(row["desk"], [0, 0, Decimal(0)])
            entry[0] += 1
            entry[1] += quantity
            entry[2] += quantity * Decimal(row["price"])
    return {
        desk: (count, quantity, notional.quantize(CENT, ROUND_HALF_UP))
        for desk, (count, quantity, notional) in sums.items()
    }


def written_totals(texts: Iterable[str]) -> Totals:
    """The rows the job wrote, in the columns `expected_totals` returns."""
    totals: Totals = {}
    for text in texts:
        for row in csv.DictReader(io.StringIO(text)):
            totals[row["desk"]] = (
                int(row["trades"]),
                int(row["quantity"]),
                Decimal(row["notional"]),
            )
    return totals


def cmd_result(args: argparse.Namespace) -> int:
    values, task = example(args)
    s3 = client(values, task, "s3")
    target = task["script_args"]["--TARGET_PATH"]
    written = list_objects(s3, target)
    print(f"{target}:")
    for key, size in written:
        print(f"  {key.rsplit('/', 1)[-1]}  {size} bytes")
    parts = [key for key, _ in written if spark_reads(key)]
    if not parts:
        print("no data file: no run has written the folder yet")
        return 1
    got = written_totals(read_texts(s3, target, parts))
    source = task["script_args"]["--SOURCE_PATH"]
    inbox = [key for key, _ in list_objects(s3, source) if spark_reads(key)]
    expected = expected_totals(read_texts(s3, source, inbox))
    print(f"{'desk':<8} {'trades':>8} {'quantity':>10} {'notional':>16}")
    for desk in sorted(got):
        count, quantity, notional = got[desk]
        print(f"{desk:<8} {count:>8} {quantity:>10} {notional:>16}")
    if got == expected:
        print(f"The job's rows equal the sums of {len(inbox)} inbox file(s) computed here.")
        return 0
    for desk in sorted(got.keys() | expected.keys()):
        if got.get(desk) != expected.get(desk):
            print(
                f"  {desk}: the job wrote {got.get(desk)}, plain Python sums {expected.get(desk)}"
            )
    return 1


def cmd_clean(args: argparse.Namespace) -> int:
    values, task = example(args)
    prefix = job.shared_uri(values) + EXAMPLE_DIR + "/"
    s3 = client(values, task, "s3")
    objects = list_objects(s3, prefix)
    name = task["job_name"]
    if not args.yes:
        print(f"clean deletes the Glue job {name} and {len(objects)} objects under {prefix}.")
        print("Run it again with --yes to delete them.")
        return 1
    client(values, task, "glue").delete_job(JobName=name)
    print(f"DeleteJob {name}")
    bucket, _ = job.split_s3_uri(prefix)
    for start in range(0, len(objects), 1000):
        batch = [{"Key": key} for key, _ in objects[start : start + 1000]]
        response = s3.delete_objects(Bucket=bucket, Delete={"Objects": batch, "Quiet": True})
        for error in response.get("Errors", []):
            print(f"  not deleted: {error['Key']}: {error['Code']}: {error['Message']}")
    print(f"DeleteObjects: {len(objects)} objects under {prefix}")
    groups = job.log_groups(job.job_request(task))
    print(f"The runs' streams stay in {groups['output']} and {groups['error']}, with no expiry.")
    return 0


def positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("a number of rows is 1 or more")
    return number


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--values",
        type=Path,
        default=job.VALUES,
        help="the space's values (default: space_values.json beside this file)",
    )
    common.add_argument(
        "--var",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="the value of {env.NAME}, added to the values or replacing one; repeatable",
    )
    logs = argparse.ArgumentParser(add_help=False)
    logs.add_argument(
        "--log",
        choices=("output", "error"),
        default="output",
        help="the group whose driver stream is printed: the script's output (default) or Spark's",
    )

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)

    render = commands.add_parser(
        "render", parents=[common], help="print the requests the task sends; no AWS call"
    )
    render.add_argument("--workflow", type=Path, default=job.WORKFLOW, help="a workflow file")
    render.add_argument("--task", default=job.TASK, help="a GlueJobOperator task of that workflow")
    render.set_defaults(handler=cmd_render)

    upload = commands.add_parser(
        "upload", parents=[common], help="put the Spark script and the trades under shared/"
    )
    upload.add_argument(
        "--rows", type=positive, help="this many synthetic trades instead of samples/trades.csv"
    )
    upload.set_defaults(handler=cmd_upload)

    run = commands.add_parser(
        "run", parents=[common, logs], help="create or update the job, start a run, wait for it"
    )
    run.add_argument("--no-wait", action="store_true", help="return once the run is started")
    run.set_defaults(handler=cmd_run)

    wait = commands.add_parser(
        "wait", parents=[common, logs], help="wait for a run and print its driver's log"
    )
    wait.add_argument("run_id", nargs="?", help="a run's id (default: the job's newest run)")
    wait.set_defaults(handler=cmd_wait)

    result = commands.add_parser(
        "result", parents=[common], help="read the folder the job wrote and check its sums"
    )
    result.set_defaults(handler=cmd_result)

    clean = commands.add_parser(
        "clean", parents=[common], help="delete the job and the example's objects"
    )
    clean.add_argument("--yes", action="store_true", help="delete; without it, say what goes")
    clean.set_defaults(handler=cmd_clean)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except ClientError as err:
        print(job.refusal(err), file=sys.stderr)
        return 2
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
