"""A workflow's Glue job task, run by hand: the requests GlueJobOperator sends, in its order, through boto3.

A task of the operator GlueJobOperator does two things with AWS Glue. The Amazon provider's code at
9.38.0 is the reference, the version the MWAA Serverless guide listed on the workers on 2026-11-13
(docs/AWS_SUPPLEMENT.md, SUP-268).

1. It makes the job exist as the task describes it. A job is a stored definition: the script's S3
   location, the IAM role the script runs as, the Glue version, the workers, the network connections
   and the default arguments. A job bills nothing while no run of it is going.
   - GetJob reads the job. An EntityNotFoundException means no job holds the name, and CreateJob
     creates it; any other error ends the task.
   - A job that exists is left as it is unless the task says `update_config: true`. The operator then
     reconciles the job's tags, since UpdateJob takes none (GetTags, then TagResource or UntagResource
     where they differ), reads the job again and calls UpdateJob when a field differs. UpdateJob
     replaces the whole definition: a field it is not sent returns to Glue's default.
2. It runs the job. StartJobRun starts a run with the task's `script_args` as the run's Arguments and
   returns the run's id at once; GetJobRun is then read every 6 seconds until the run ends. A run is
   one execution: Glue provisions the workers, starts Spark on them, runs the script, releases the
   workers, and bills the run's seconds times its DPUs.

The task's fields carry the CI/CD CLI's placeholders, `{proj.id}` and the like, which the CLI replaces
when it deploys a workflow. `variables` gives each its value from the space's values, so the requests
are the ones the deployed task sends from the same project, as the same role.

What the operator does beyond these calls is left out: it can add OpenLineage arguments and a
retry-tracking argument to the run (`openlineage_inject_parent_job_info`,
`openlineage_inject_transport_info`, `durable`), upload a local script (`s3_bucket`), and resolve a role
name into an ARN (`iam_role_name`). Its polling ends on SUCCEEDED, STOPPED, FAILED and TIMEOUT and goes
on through ERROR and EXPIRED; `wait_for_run` ends on every state a run does not leave.

Every function that calls AWS takes its boto3 client as an argument, so the tests pass a double.
"""

from __future__ import annotations

import json
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml
from botocore.exceptions import ClientError

HERE = Path(__file__).resolve().parent
VALUES = HERE / "space_values.json"
WORKFLOW = HERE / "workflows" / "space-glue-job.yaml"
TASK = "notional_by_desk"

GLUE_JOB_OPERATOR = "airflow.providers.amazon.aws.operators.glue.GlueJobOperator"

# GlueJobOperator's values for a parameter the task leaves out (provider 9.38.0).
DEFAULT_DESCRIPTION = "AWS Glue Job with Airflow"
DEFAULT_DPUS = 10
POLL_SECONDS = 6

# The states a run never leaves (the Glue API's JobRunState). SUCCEEDED is the one success.
FINAL_STATES = ("SUCCEEDED", "STOPPED", "FAILED", "TIMEOUT", "ERROR", "EXPIRED")

# The task fields this module reads. The others are Airflow's (`retries`, `dependencies`) or operator
# parameters it does not reproduce; `ignored` names them.
READ_FIELDS = frozenset(
    {
        "operator",
        "job_name",
        "job_desc",
        "script_location",
        "iam_role_arn",
        "region_name",
        "update_config",
        "script_args",
        "create_job_kwargs",
        "run_job_kwargs",
        "concurrent_run_limit",
        "retry_limit",
        "num_of_dpus",
    }
)

# A CI/CD CLI placeholder: {proj.<name>}, {domain.<name>} or {env.<NAME>}.
PLACEHOLDER = re.compile(r"\{((?:proj|domain|env)\.[A-Za-z0-9_.]+)\}")

Out = Callable[[str], None]


def load_values(path: Path = VALUES) -> dict[str, str]:
    """The space's values, the JSON awsds-workflows' scripts/space_values.py prints in the space."""
    if not path.is_file():
        sys.exit(f"{path} is missing: README.md, 'The values', says how to write it.")
    return json.loads(path.read_text(encoding="utf-8"))


def shared_uri(values: dict[str, str]) -> str:
    """The project's shared prefix in its S3 bucket, `{proj.connection.default.s3_shared.s3Uri}`."""
    return f"s3://{values['PROJECTS_BUCKET']}/{values['DOMAIN_ID']}/{values['PROJECT_ID']}/shared/"


def role_arn(values: dict[str, str]) -> str:
    """The project role, `{proj.iam_role_arn}`: the space's code and the job's script both run as it."""
    return f"arn:aws:iam::{values['ACCOUNT_ID']}:role/{values['PROJECT_ROLE_NAME']}"


def variables(values: dict[str, str], extra: dict[str, str] | None = None) -> dict[str, str]:
    """Each placeholder's value, as the CI/CD CLI gives it in the project the values were read in.

    `{env.NAME}` is a stage variable of an application's manifest. Here every key of the values is
    one, and `extra` (demo.py's --var NAME=VALUE) adds or replaces one.
    """
    found = {
        "proj.id": values["PROJECT_ID"],
        "proj.iam_role_arn": role_arn(values),
        "proj.connection.default.s3_shared.s3Uri": shared_uri(values),
        "domain.id": values["DOMAIN_ID"],
        "domain.region": values["REGION"],
    }
    found.update({f"env.{name}": str(value) for name, value in values.items()})
    found.update({f"env.{name}": value for name, value in (extra or {}).items()})
    return found


def placeholders(value: Any) -> set[str]:
    """The names of the placeholders in `value`'s strings, its keys and nested values included."""
    if isinstance(value, str):
        return {match.group(1) for match in PLACEHOLDER.finditer(value)}
    if isinstance(value, dict):
        return set().union(set(), *(placeholders(k) | placeholders(v) for k, v in value.items()))
    if isinstance(value, list):
        return set().union(set(), *(placeholders(item) for item in value))
    return set()


def render(value: Any, found: dict[str, str]) -> Any:
    """`value` with every placeholder in its strings replaced; a name `found` lacks stops it first."""
    missing = sorted(placeholders(value) - found.keys())
    if missing:
        names = ", ".join(f"{{{name}}}" for name in missing)
        raise ValueError(f"no value for {names}: an {{env.NAME}} takes --var NAME=VALUE")
    if isinstance(value, str):
        return PLACEHOLDER.sub(lambda match: found[match.group(1)], value)
    if isinstance(value, dict):
        return {render(k, found): render(v, found) for k, v in value.items()}
    if isinstance(value, list):
        return [render(item, found) for item in value]
    return value


def load_task(found: dict[str, str], workflow: Path = WORKFLOW, task: str = TASK) -> dict[str, Any]:
    """The task's fields, placeholders replaced.

    A workflow file maps each workflow's name to its definition, and a definition's `tasks` maps each
    task's name to its fields: the operator, then the operator's parameters. The CI/CD CLI replaces
    the placeholders of the whole file when it deploys it; here the task's alone are replaced, so a
    task needs the values of its own placeholders and no other task's.
    """
    document = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    for definition in document.values():
        fields = (definition.get("tasks") or {}).get(task)
        if fields is not None:
            break
    else:
        raise ValueError(f"{workflow} holds no task {task}")
    if fields.get("operator") != GLUE_JOB_OPERATOR:
        raise ValueError(f"the task {task} runs {fields.get('operator')}, not GlueJobOperator")
    return render(fields, found)


def job_request(task: dict[str, Any]) -> dict[str, Any]:
    """The CreateJob request the operator builds from the task (the hook's `create_glue_job_config`).

    Its own fields first, then `create_job_kwargs` as they are, so a field written there wins.
    """
    if "iam_role_arn" not in task:
        raise ValueError(
            "the task names no iam_role_arn: this module does not resolve iam_role_name"
        )
    kwargs = dict(task.get("create_job_kwargs") or {})
    command = kwargs.pop(
        "Command", {"Name": "glueetl", "ScriptLocation": task.get("script_location")}
    )
    request = {
        "Name": task["job_name"],
        "Description": task.get("job_desc", DEFAULT_DESCRIPTION),
        "Role": task["iam_role_arn"],
        "ExecutionProperty": {"MaxConcurrentRuns": task.get("concurrent_run_limit") or 1},
        "Command": command,
        "MaxRetries": task.get("retry_limit", 0),
        **kwargs,
    }
    # The run's capacity: a worker type with a number of workers, or else a number of DPUs.
    by_workers = ("WorkerType" in kwargs, "NumberOfWorkers" in kwargs)
    dpus = task.get("num_of_dpus")
    if by_workers == (True, True):
        if dpus is not None:
            raise ValueError(
                "num_of_dpus and WorkerType both size the job: the operator refuses both"
            )
    elif by_workers == (False, False):
        request["MaxCapacity"] = DEFAULT_DPUS if dpus is None else dpus
    else:
        raise ValueError(
            "WorkerType and NumberOfWorkers come together: the operator refuses one alone"
        )
    return request


def run_request(task: dict[str, Any]) -> dict[str, Any]:
    """The StartJobRun request: the job's name, the task's `script_args` as the run's Arguments, and
    the fields of `run_job_kwargs` as they are.

    A run's Arguments replace the job's DefaultArguments of the same name and leave the others:
    app-etl's runs pass their own and still log under the job's --custom-logGroup-prefix.
    """
    return {
        "JobName": task["job_name"],
        "Arguments": dict(task.get("script_args") or {}),
        **(task.get("run_job_kwargs") or {}),
    }


def ignored(task: dict[str, Any]) -> list[str]:
    """The task's fields this module does not read."""
    return sorted(set(task) - READ_FIELDS)


def job_arn(values: dict[str, str], name: str) -> str:
    """The job's ARN. Glue reads and writes tags by resource ARN, never by job name."""
    return f"arn:aws:glue:{values['REGION']}:{values['ACCOUNT_ID']}:job/{name}"


def put_job(glue, request: dict[str, Any], update_config: bool, arn: str, out: Out = print) -> str:
    """Make the job exist as `request` describes it, in the operator's order.

    Returns what was done: "created", "updated", "tagged" (the tags alone changed), "unchanged", or
    "kept" (the job exists and update_config is false).
    """
    name = request["Name"]
    out(f"GetJob {name}")
    try:
        glue.get_job(JobName=name)
    except ClientError as err:
        if err.response["Error"]["Code"] != "EntityNotFoundException":
            raise
        out(f"  EntityNotFoundException: CreateJob {name}")
        glue.create_job(**request)
        return "created"
    if not update_config:
        out("  the job exists and update_config is false: it is left as it is")
        return "kept"
    tagged = "Tags" in request and reconcile_tags(glue, arn, request["Tags"], out)
    update = {key: value for key, value in request.items() if key not in ("Name", "Tags")}
    current = glue.get_job(JobName=name)["Job"]
    differ = sorted(key for key, value in update.items() if current.get(key) != value)
    if not differ:
        out("  the job exists and every field matches the task")
        return "tagged" if tagged else "unchanged"
    out(f"  {', '.join(differ)} differ: UpdateJob {name}")
    glue.update_job(JobName=name, JobUpdate=update)
    return "updated"


def reconcile_tags(glue, arn: str, wanted: dict[str, str], out: Out = print) -> bool:
    """Bring the job's tags to `wanted`, as the operator does before UpdateJob; say whether any changed.

    GetTags reads the tags, TagResource adds or changes those that differ, UntagResource removes
    those `wanted` lacks.
    """
    out("  GetTags")
    current = glue.get_tags(ResourceArn=arn).get("Tags", {})
    to_add = {key: value for key, value in wanted.items() if current.get(key) != value}
    to_remove = sorted(key for key in current if key not in wanted)
    if to_add:
        out(f"  TagResource {', '.join(sorted(to_add))}")
        glue.tag_resource(ResourceArn=arn, TagsToAdd=to_add)
    if to_remove:
        out(f"  UntagResource {', '.join(to_remove)}")
        glue.untag_resource(ResourceArn=arn, TagsToRemove=to_remove)
    return bool(to_add or to_remove)


def start_run(glue, request: dict[str, Any], out: Out = print) -> str:
    """Start a run and return its id. StartJobRun answers while Glue still provisions the workers.

    A job allows one run at a time unless its ExecutionProperty raises MaxConcurrentRuns, so a second
    start while a run is going is refused with ConcurrentRunsExceededException.
    """
    run_id = glue.start_job_run(**request)["JobRunId"]
    out(f"StartJobRun {request['JobName']}: {run_id}")
    return run_id


def latest_run_id(glue, name: str) -> str:
    """The id of the job's newest run: GetJobRuns returns the runs newest first."""
    runs = glue.get_job_runs(JobName=name, MaxResults=1).get("JobRuns", [])
    if not runs:
        raise ValueError(f"the job {name} has no run")
    return runs[0]["Id"]


def wait_for_run(
    glue,
    name: str,
    run_id: str,
    poll: float = POLL_SECONDS,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    out: Out = print,
) -> dict[str, Any]:
    """Read the run with GetJobRun every `poll` seconds until it reaches a final state.

    Prints each state when it changes, with the seconds since the wait began, and returns the run's
    last reading. A run goes through STARTING (Glue provisions the workers and starts Spark), RUNNING
    (the script runs) and, on success, SUCCEEDED.
    """
    began = clock()
    last = None
    while True:
        run = glue.get_job_run(JobName=name, RunId=run_id, PredecessorsIncluded=True)["JobRun"]
        state = run["JobRunState"]
        if state != last:
            out(f"  {clock() - began:5.0f} s  {state}")
            last = state
        if state in FINAL_STATES:
            return run
        sleep(poll)


def summary(run: dict[str, Any]) -> list[str]:
    """The run's reading: its state, its error, and the seconds and DPUs it billed.

    A run of the standard execution class bills ExecutionTime times MaxCapacity, in DPU-seconds;
    MaxCapacity is NumberOfWorkers times the worker type's DPUs, 2 for two G.1X workers.
    """
    lines = [f"run {run['Id']}: {run['JobRunState']}"]
    if run.get("ErrorMessage"):
        lines.append(f"  ErrorMessage: {run['ErrorMessage']}")
    seconds, capacity = run.get("ExecutionTime"), run.get("MaxCapacity")
    if seconds and capacity:
        lines.append(
            f"  ExecutionTime {seconds} s x MaxCapacity {capacity:g} DPU"
            f" = {seconds * capacity:g} DPU-seconds"
        )
    if run.get("DPUSeconds") is not None:
        lines.append(f"  DPUSeconds {run['DPUSeconds']:g}, as Glue reports them")
    return lines


def log_groups(request: dict[str, Any], arguments: dict[str, str] | None = None) -> dict[str, str]:
    """The run's log groups, `<prefix>/output` and `<prefix>/error`.

    The prefix is the run's or the job's --custom-logGroup-prefix, or else Glue's /aws-glue/jobs.
    `/output` holds what the script writes to stdout and stderr, its prints and a traceback among
    them; `/error` holds Spark's and Glue's own logs.
    """
    merged = {**(request.get("DefaultArguments") or {}), **(arguments or {})}
    prefix = merged.get("--custom-logGroup-prefix", "/aws-glue/jobs")
    return {"output": f"{prefix}/output", "error": f"{prefix}/error"}


def driver_stream(run_id: str) -> str:
    """The driver's stream in each group; each executor writes `<run id>-<executor number>`."""
    return f"{run_id}-driver"


def run_streams(logs, group: str, run_id: str) -> list[str]:
    """The names of the run's streams in `group`: every stream named after the run's id."""
    response = logs.describe_log_streams(logGroupName=group, logStreamNamePrefix=run_id, limit=50)
    return [stream["logStreamName"] for stream in response.get("logStreams", [])]


def log_lines(logs, group: str, stream: str) -> list[str]:
    """Every message of a stream, oldest first.

    GetLogEvents returns a page and a token for the next one; at the end of the stream it returns the
    token it was sent.
    """
    lines: list[str] = []
    token = None
    while True:
        request = {"logGroupName": group, "logStreamName": stream, "startFromHead": True}
        if token:
            request["nextToken"] = token
        page = logs.get_log_events(**request)
        lines.extend(event["message"].rstrip("\n") for event in page.get("events", []))
        if page.get("nextForwardToken") in (None, token):
            return lines
        token = page["nextForwardToken"]


def refusal(err: ClientError) -> str:
    """A refused call as this repository records one: the operation, the code and the whole message."""
    error = err.response.get("Error", {})
    return f"{err.operation_name}: {error.get('Code', '-')}: {error.get('Message', '-')}"


def split_s3_uri(uri: str) -> tuple[str, str]:
    """s3://bucket/key -> (bucket, key)."""
    bucket, _, key = uri.removeprefix("s3://").partition("/")
    return bucket, key
