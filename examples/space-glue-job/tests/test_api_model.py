"""Every request the scripts send, validated against the service models of the house's botocore.

botocore validates a request against its service model before it signs it, in the space; the doubles
skip that step, so this file runs it on every call they recorded. A wrong type (`PythonVersion: 3`
unquoted in the YAML gives an int), a missing required field or a field the operation lacks (Tags in
UpdateJob's JobUpdate) fails here as ParamValidationError, as it would in the space.
"""

from __future__ import annotations

import re
from pathlib import Path

import boto3
import botocore
import botocore.session
import demo
import job
import pytest
import yaml
from botocore import xform_name
from botocore.validate import validate_parameters
from fakes import INBOX, SPARK_OUTPUT, TARGET, FakeClient, bucket_with, client_error, wire

ROOT = Path(__file__).resolve().parents[3]
HOUSE_LOCK = ROOT / "gitlab" / "awsds" / "dev-env" / "dev-env" / "python" / "uv.lock"
MODELS = botocore.session.get_session()

# Every operation the scripts call, by boto3's method name.
CALLED = {
    "glue": {
        "get_job",
        "create_job",
        "get_tags",
        "tag_resource",
        "untag_resource",
        "update_job",
        "start_job_run",
        "get_job_run",
        "get_job_runs",
        "delete_job",
    },
    "logs": {"describe_log_streams", "get_log_events"},
    "s3": {"put_object", "list_objects_v2", "get_object", "delete_objects"},
}


def validate(client: FakeClient) -> set[str]:
    """Validate each recorded call; return the methods validated."""
    model = MODELS.get_service_model(client.service)
    operations = {xform_name(name): name for name in model.operation_names}
    for method, kwargs in client.calls:
        validate_parameters(kwargs, model.operation_model(operations[method]).input_shape)
    return set(client.methods())


def house_version(package: str) -> str:
    text = HOUSE_LOCK.read_text(encoding="utf-8")
    return re.search(rf'\nname = "{package}"\nversion = "([^"]+)"', text).group(1)


def test_the_models_are_the_house_locks() -> None:
    assert boto3.__version__ == house_version("boto3")
    assert botocore.__version__ == house_version("botocore")
    assert yaml.__version__ == house_version("pyyaml")


def test_every_request_fits_its_model(monkeypatch: pytest.MonkeyPatch, values_file: Path) -> None:
    validated: dict[str, set[str]] = {"glue": set(), "logs": set(), "s3": set()}
    quiet = {"out": lambda line: None}
    task = job.load_task(job.variables(job.load_values(values_file)))
    request = job.job_request(task)
    arn = "arn:aws:glue:us-west-2:000000000000:job/space-glue-job-p1"

    created = FakeClient("glue", get_job=client_error("EntityNotFoundException", "GetJob"))
    job.put_job(created, request, True, arn, **quiet)
    current = {key: value for key, value in request.items() if key != "Tags"}
    updated = FakeClient(
        "glue",
        get_job={"Job": {**current, "Timeout": 50}},
        get_tags={"Tags": {"AmazonDataZoneProject": "old", "extra": "x"}},
        start_job_run={"JobRunId": "jr_1"},
        get_job_run={"JobRun": {"Id": "jr_1", "JobRunState": "SUCCEEDED"}},
        get_job_runs={"JobRuns": [{"Id": "jr_1"}]},
    )
    job.put_job(updated, request, True, arn, **quiet)
    run_id = job.start_run(updated, job.run_request(task), **quiet)
    job.wait_for_run(updated, request["Name"], run_id, sleep=lambda s: None, **quiet)
    job.latest_run_id(updated, request["Name"])
    logs = FakeClient(
        "logs",
        describe_log_streams={"logStreams": [{"logStreamName": "jr_1-driver"}]},
        get_log_events=[{"events": [], "nextForwardToken": "f/1"}] * 2,
    )
    job.run_streams(logs, "datazone-p1-dev/output", run_id)
    job.log_lines(logs, "datazone-p1-dev/output", job.driver_stream(run_id))
    for client in (created, updated, logs):
        validated[client.service] |= validate(client)

    s3 = bucket_with(
        {
            TARGET + "part-00000-0f-c000.csv": SPARK_OUTPUT,
            INBOX + "trades.csv": demo.SAMPLE.read_text(encoding="utf-8"),
        }
    )
    cleaner = FakeClient("glue")
    wire(monkeypatch, s3=s3, glue=cleaner)
    for command in (["upload"], ["result"], ["clean", "--yes"]):
        demo.main([*command, "--values", str(values_file)])
    validated["s3"] |= validate(s3)
    validated["glue"] |= validate(cleaner)

    assert validated == CALLED


def test_update_job_takes_no_tags() -> None:
    # The reason the operator reconciles the tags with their own calls before UpdateJob.
    job_update = MODELS.get_service_model("glue").shape_for("JobUpdate")
    assert "Tags" not in job_update.members
