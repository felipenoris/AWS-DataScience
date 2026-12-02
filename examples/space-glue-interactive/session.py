"""A Spark session on AWS Glue, opened, fed and stopped from a SageMaker Unified Studio space with boto3's
Glue client, without a Jupyter magic.

The space is a client, and Spark does not run in it. A Glue interactive session is a Spark application
that Glue runs on its own workers: a driver, the Python interpreter that receives your code and plans
Spark's work, and executors, which process the data's partitions in parallel. The space sends code to the
driver as text and receives back, as text, what that code printed:

    the space (this file)                              the session (Glue workers)
    create_session(Id, Role, Command, ...)      --->   Glue starts the driver and the executors
    get_session(Id), every few seconds          <---   PROVISIONING, then READY
    run_statement(SessionId, Code="...")        --->   the driver runs the code
    get_statement(SessionId, Id), every second  <---   WAITING, RUNNING, then AVAILABLE with the output
    stop_session(Id)                            --->   Glue releases the workers; the bill stops

A statement behaves like a notebook cell sent to a remote Python interpreter: a variable one statement
defines is there for the next, and a statement that raises leaves the session and its variables intact.
What the code prints comes back as text (`Statement.Output.Data.TextPlain`). A small table therefore
travels as JSON the session prints, and a large one through S3.

The session runs as the project role, the identity behind the space's own credentials, so Spark reads and
writes what the project can. The project's Glue network connections put its workers in the project's
subnets. The `%%pyspark project.spark.fineGrained` magic of a notebook opens the same kind of session
(`SUP-368` in docs/AWS_SUPPLEMENT.md reads one); this file makes the calls in plain Python, so they work from
a terminal or from any kernel.

README.md links each call to its documentation; demo.py is a first walk through Spark with this file.
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

HERE = Path(__file__).resolve().parent
VALUES_FILE = HERE / "space_values.json"

# The values this file reads from space_values.json, which carries a few more.
NEEDED = (
    "REGION",
    "ACCOUNT_ID",
    "PROJECT_ROLE_NAME",
    "PROJECT_ID",
    "DOMAIN_ID",
    "PROJECTS_BUCKET",
    "SUBNET_AZ1",
    "SUBNET_AZ2",
)

# The tag SageMaker Unified Studio puts on what a project owns; the workflow's Glue job carries it as well.
PROJECT_TAG = "AmazonDataZoneProject"

# This example's folder under the project's shared/ prefix: the demo's Parquet files and Iceberg's warehouse.
EXAMPLE_DIR = "space-glue-interactive"

# Every session's first statement. No documentation page read says a Glue session defines `spark` by
# itself. getOrCreate returns the SparkSession the driver already holds, or builds one from the settings
# the session was created with.
SPARK_BOOTSTRAP = "from pyspark.sql import SparkSession\nspark = SparkSession.builder.getOrCreate()"


def load_values(path: Path = VALUES_FILE) -> dict:
    """The space's values: the JSON awsds-workflows' `scripts/space_values.py` prints inside the space."""
    if not path.is_file():
        raise SystemExit(f"{path} is missing: README.md, 'The values', says how to write it.")
    values = json.loads(path.read_text(encoding="utf-8"))
    missing = [name for name in NEEDED if not values.get(name)]
    if missing:
        raise SystemExit(
            f"{path} lacks {', '.join(missing)}: write it again (README.md, 'The values')."
        )
    return values


def client(values: dict):
    """boto3's low-level Glue client in the project's Region, signed with the space's credentials."""
    return boto3.client("glue", region_name=values["REGION"])


def refusal(error: ClientError) -> str:
    """A refused call's code and message, whole: the message names the policy or the limit that refused."""
    detail = error.response.get("Error", {})
    return f"{detail.get('Code', 'Error')}: {detail.get('Message', error)}"


def role_arn(values: dict) -> str:
    """The project role's ARN, which the session runs as: the same identity as the space."""
    return f"arn:aws:iam::{values['ACCOUNT_ID']}:role/{values['PROJECT_ROLE_NAME']}"


def network_connections(values: dict) -> list[str]:
    """The project's Glue network connections, one per private subnet, named as the workflow's job names them.

    A connection places the workers in the project's subnet with the project's security group, so Spark
    reaches S3 and the AWS APIs through the VPC's endpoints. A session created without one runs outside
    the VPC, and no organization policy requires one (`TM-30` in docs/plan/threat-model.md says so of a
    Glue job), so every request here carries both.
    """
    return [
        f"datazone-glue-network-connection-{values[subnet]}-{values['PROJECT_ID']}-dev"
        for subnet in ("SUBNET_AZ1", "SUBNET_AZ2")
    ]


def shared_uri(values: dict, *parts: str) -> str:
    """An S3 URI under the project's shared/ prefix, which the project role reads and writes."""
    root = f"s3://{values['PROJECTS_BUCKET']}/{values['DOMAIN_ID']}/{values['PROJECT_ID']}/shared"
    return "/".join([root, *parts])


def spark_conf(settings: dict) -> str:
    """Spark settings as Glue's single `--conf` argument.

    Glue takes Spark settings through one argument named `--conf`, and several settings share its value,
    joined by ` --conf `: {"a": "1", "b": "2"} becomes "a=1 --conf b=2". The settings apply when the
    driver starts, so a setting Spark reads only at start, such as `spark.sql.extensions`, is given here
    rather than in a statement.
    """
    return " --conf ".join(f"{key}={value}" for key, value in settings.items())


def iceberg_catalog(warehouse: str) -> dict:
    """The Spark settings of an Iceberg catalog named `glue_catalog`, backed by the Glue Data Catalog.

    With them, `spark.table("glue_catalog.<database>.<table>")` reads an Iceberg table, and a table Spark
    creates in that catalog writes its files under `warehouse`. They are the app-etl workflow's settings
    without its lineage listener, whose events nobody here can delete (`SUP-401`).
    """
    return {
        "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
        "spark.sql.catalog.glue_catalog": "org.apache.iceberg.spark.SparkCatalog",
        "spark.sql.catalog.glue_catalog.catalog-impl": "org.apache.iceberg.aws.glue.GlueCatalog",
        "spark.sql.catalog.glue_catalog.io-impl": "org.apache.iceberg.aws.s3.S3FileIO",
        "spark.sql.catalog.glue_catalog.warehouse": warehouse,
    }


PRESETS = ("job", "fine-grained")


def preset(name: str, values: dict) -> dict:
    """The part of a CreateSession request that sizes the session and configures its Spark.

    `job` is the app-etl workflow's Glue task (examples/app-etl/workflows/app-etl.yaml, task `transform`):
    Glue 6.0, two G.1X workers and the Iceberg catalog, so code tried here runs unchanged in that job.
    tests/test_presets.py fails when the workflow and this preset differ.

    `fine-grained` is the session the portal's `project.spark.fineGrained` connection opened on 2026-11-14
    (`SUP-368`): Glue 5.0, up to ten G.1X workers under auto scaling, and Lake Formation's fine-grained
    access control, under which Glue applies the column, row and cell permissions of the tables Spark reads.

    A G.1X worker is 1 DPU, the unit Glue bills per second. Every preset sets `IdleTimeout` and `Timeout`,
    in minutes: left out, both default to 2880, two days of billing for a session nobody stopped.
    """
    if name == "job":
        return {
            "GlueVersion": "6.0",
            "WorkerType": "G.1X",
            "NumberOfWorkers": 2,
            "IdleTimeout": 15,
            "Timeout": 120,
            "DefaultArguments": {
                "--custom-logGroup-prefix": f"datazone-{values['PROJECT_ID']}-dev",
                # Glue adds the Iceberg libraries to the session; the settings name the catalog.
                "--datalake-formats": "iceberg",
                "--conf": spark_conf(iceberg_catalog(shared_uri(values, EXAMPLE_DIR, "tables/"))),
            },
        }
    if name == "fine-grained":
        return {
            "GlueVersion": "5.0",
            "WorkerType": "G.1X",
            "NumberOfWorkers": 10,
            "IdleTimeout": 60,
            "Timeout": 120,
            "DefaultArguments": {
                # NumberOfWorkers becomes a ceiling: Glue adds and removes executors with the load.
                "--enable-auto-scaling": "true",
                "--enable-lakeformation-fine-grained-access": "true",
            },
        }
    raise ValueError(f"no preset {name!r}: {', '.join(PRESETS)}")


def create_request(values: dict, preset_name: str = "job", **overrides) -> dict:
    """The whole CreateSession request: identity, network and tag, then the preset, then `overrides`.

    `Command` names the session's engine: `glueetl` is Spark, `gluestreaming` Spark Streaming. The `Id`
    begins with the project's id, the form the notebook magic gives its sessions (`<project id>-<uuid>`,
    `SUP-368`), so sessions.py finds the project's sessions by that prefix. An override replaces a
    top-level field whole: `IdleTimeout=30`, or a `DefaultArguments` dict.
    """
    request = {
        "Id": f"{values['PROJECT_ID']}-{uuid.uuid4()}",
        "Role": role_arn(values),
        "Command": {"Name": "glueetl", "PythonVersion": "3"},
        "Connections": {"Connections": network_connections(values)},
        "Tags": {PROJECT_TAG: values["PROJECT_ID"]},
        **preset(preset_name, values),
    }
    request.update(overrides)
    return request


def rows_code(dataframe: str, limit: int) -> str:
    """The statement GlueSession.rows sends: the DataFrame's first rows printed as one line of JSON."""
    return (
        "import json\n"
        f"print(json.dumps([row.asDict() for row in {dataframe}.limit({limit}).collect()], default=str))"
    )


class StatementError(Exception):
    """A statement whose code raised on the driver.

    Carries the Python exception's name, its message and its traceback as the session reported them. The
    session and its variables are still there: fix the code and run the next statement.
    """

    def __init__(self, output: dict):
        self.name = output.get("ErrorName", "")
        self.value = output.get("ErrorValue", "")
        self.traceback = output.get("Traceback", [])
        super().__init__(f"{self.name}: {self.value}")


class GlueSession:
    """One Glue interactive session, addressed by its id.

    In a `with` block the session stops when the block ends, an exception included:

        values = load_values()
        with open_session(values) as session:
            print(session.run("print(spark.range(10).count())"))
    """

    poll_session = 10  # seconds between two get_session calls while the session starts
    poll_statement = 1  # seconds between two get_statement calls while a statement runs
    start_deadline = 900  # seconds a session may stay PROVISIONING before this file gives up on it

    def __init__(self, glue, session_id: str):
        self.glue = glue
        self.id = session_id

    @classmethod
    def start(cls, glue, request: dict) -> GlueSession:
        """Create the session `request` describes, wait until it is READY and define `spark` in it.

        create_session answers at once, with the session PROVISIONING while Glue starts the workers; a
        statement is accepted only once it is READY. A session that fails to start, or a start interrupted
        with Ctrl-C, is stopped here rather than left to its idle timeout.
        """
        glue.create_session(**request)
        session = cls(glue, request["Id"])
        try:
            session.wait_until_ready()
            session.run(SPARK_BOOTSTRAP)
        except BaseException:
            session.stop()
            raise
        return session

    @classmethod
    def attach(cls, glue, session_id: str) -> GlueSession:
        """A session already READY, started by another process or by a notebook magic, taken up by its id."""
        session = cls(glue, session_id)
        status = session.describe()["Status"]
        if status != "READY":
            raise SystemExit(f"{session_id} is {status}: only a READY session takes statements.")
        return session

    def describe(self) -> dict:
        """The session as Glue reports it: Status, GlueVersion, NumberOfWorkers, ExecutionTime, DPUSeconds."""
        return self.glue.get_session(Id=self.id)["Session"]

    def wait_until_ready(self) -> None:
        """Poll get_session until the session leaves PROVISIONING.

        READY returns. FAILED, TIMEOUT, STOPPING and STOPPED raise with Glue's `ErrorMessage`, which names
        the cause when there is one: a refused role, a connection that does not exist, a quota.
        """
        started = time.monotonic()
        while True:
            session = self.describe()
            status = session["Status"]
            if status == "READY":
                return
            if status != "PROVISIONING":
                message = session.get("ErrorMessage") or "no ErrorMessage"
                raise RuntimeError(f"session {self.id} is {status}: {message}")
            if time.monotonic() - started > self.start_deadline:
                raise TimeoutError(
                    f"session {self.id} still PROVISIONING after {self.start_deadline} s"
                )
            time.sleep(self.poll_session)

    def run(self, code: str) -> str:
        """Run `code` on the driver and return what it printed.

        run_statement hands the code over and answers at once with the statement's number. get_statement
        then reports the statement WAITING until the driver takes it, RUNNING, and finally AVAILABLE with
        its output. The output's `Status` is ERROR when the code raised, and this method raises
        StatementError. Ctrl-C while the statement runs cancels it with cancel_statement; the session keeps
        running. A session runs one statement at a time (RunStatement's errors include
        SessionBusyException), and one statement carries at most 68000 bytes of code.
        """
        statement_id = self.glue.run_statement(SessionId=self.id, Code=code)["Id"]
        try:
            while True:
                statement = self.glue.get_statement(SessionId=self.id, Id=statement_id)["Statement"]
                if statement["State"] not in ("WAITING", "RUNNING"):
                    break
                time.sleep(self.poll_statement)
        except KeyboardInterrupt:
            self.glue.cancel_statement(SessionId=self.id, Id=statement_id)
            raise
        output = statement.get("Output") or {}
        if output.get("Status") == "ERROR" or statement["State"] == "ERROR":
            raise StatementError(output)
        if statement["State"] != "AVAILABLE":
            raise RuntimeError(f"statement {statement_id} of {self.id} ended {statement['State']}")
        return (output.get("Data") or {}).get("TextPlain", "")

    def rows(self, dataframe: str, limit: int = 1000) -> list[dict]:
        """The first `limit` rows of a DataFrame the session holds, as a list of dicts in the space.

        `dataframe` is the name of a variable in the session. The session prints the rows as one line of
        JSON and the space parses that line: the way a table crosses from the driver to the space.
        collect() gathers the rows into the driver's memory first, so this suits a small result; a large
        one is written to S3 by the executors and read from there.
        """
        return json.loads(self.run(rows_code(dataframe, limit)).strip().splitlines()[-1])

    def stop(self) -> None:
        """Stop the session: Glue releases the workers and the bill stops.

        StopSession's errors include IllegalSessionStateException, the answer for a session that is no
        longer running; it is ignored here, so stop() can be called on any session.
        """
        try:
            self.glue.stop_session(Id=self.id)
        except ClientError as error:
            if error.response.get("Error", {}).get("Code") != "IllegalSessionStateException":
                raise

    def __enter__(self) -> GlueSession:
        return self

    def __exit__(self, *exc_info) -> None:
        self.stop()


def open_session(values: dict, preset_name: str = "job", **overrides) -> GlueSession:
    """Start a session from a preset in one call, the shortest way in from a notebook."""
    return GlueSession.start(client(values), create_request(values, preset_name, **overrides))
