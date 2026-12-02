"""The `job` preset against the app-etl workflow's Glue task, whose session it claims to reproduce.

The workflow is read from examples/app-etl/workflows/app-etl.yaml. Its placeholders are filled with the
test's values; its lineage settings are left out, as the preset leaves them out; and the Iceberg warehouse,
one folder per application, is the one setting compared by its shape alone.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import session as S
import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / "app-etl" / "workflows" / "app-etl.yaml"
WAREHOUSE = "spark.sql.catalog.glue_catalog.warehouse"


def is_lineage(key: str) -> bool:
    return key == "spark.extraListeners" or key.startswith(("spark.openlineage.", "spark.glue."))


def render(text: str, values: dict) -> str:
    placeholders = {
        "{proj.id}": values["PROJECT_ID"],
        "{env.SUBNET_AZ1}": values["SUBNET_AZ1"],
        "{env.SUBNET_AZ2}": values["SUBNET_AZ2"],
        "{env.ACCOUNT_ID}": values["ACCOUNT_ID"],
        "{domain.id}": values["DOMAIN_ID"],
        "{proj.connection.default.s3_shared.s3Uri}": S.shared_uri(values) + "/",
    }
    for placeholder, value in placeholders.items():
        text = text.replace(placeholder, value)
    return text


def settings(conf: str) -> dict:
    """Glue's `--conf` value back into its settings: the inverse of session.spark_conf."""
    return dict(pair.split("=", 1) for pair in conf.split(" --conf "))


@pytest.fixture
def task(values) -> dict:
    if not WORKFLOW.is_file():
        pytest.skip(f"{WORKFLOW} is not beside this example")
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    kwargs = workflow["app-etl"]["tasks"]["transform"]["create_job_kwargs"]
    return yaml.safe_load(render(yaml.safe_dump(kwargs), values))


def test_the_job_preset_sizes_the_session_as_the_job(task, values):
    request = S.create_request(values, "job")
    for field in ("GlueVersion", "WorkerType", "NumberOfWorkers", "Connections", "Tags"):
        assert request[field] == task[field], field
    assert request["Command"]["Name"] == task["Command"]["Name"]
    assert request["Command"]["PythonVersion"] == task["Command"]["PythonVersion"]


def test_the_job_preset_passes_the_jobs_arguments(task, values):
    ours = S.create_request(values, "job")["DefaultArguments"]
    theirs = task["DefaultArguments"]
    assert set(ours) == set(theirs)
    for key in ("--custom-logGroup-prefix", "--datalake-formats"):
        assert ours[key] == theirs[key], key


def test_the_job_preset_configures_spark_as_the_job_without_lineage(task, values):
    ours = settings(S.create_request(values, "job")["DefaultArguments"]["--conf"])
    theirs = {
        k: v for k, v in settings(task["DefaultArguments"]["--conf"]).items() if not is_lineage(k)
    }
    assert set(ours) == set(theirs)
    for key in theirs.keys() - {WAREHOUSE}:
        assert ours[key] == theirs[key], key
    assert ours[WAREHOUSE].startswith(S.shared_uri(values) + "/")
    assert ours[WAREHOUSE].endswith("/tables/")
    assert "{" not in " ".join(ours.values())
