"""The CI/CD CLI's placeholders, replaced from the space's values, in this example's task and in
examples/app-etl's, the workflow the example's task is modelled on."""

from __future__ import annotations

from pathlib import Path

import job
import pytest
from fakes import SHARED, VALUES

APP_ETL = Path(__file__).resolve().parents[2] / "app-etl" / "workflows" / "app-etl.yaml"


def test_the_variables_are_the_clis_names() -> None:
    found = job.variables(VALUES)
    assert found["proj.id"] == "p1"
    assert found["proj.iam_role_arn"] == "arn:aws:iam::000000000000:role/datazone_usr_role_p1_e1"
    assert found["proj.connection.default.s3_shared.s3Uri"] == SHARED
    assert found["domain.id"] == "dzd_d1"
    assert found["domain.region"] == "us-west-2"
    assert found["env.SUBNET_AZ1"] == "subnet-a"


def test_a_var_adds_or_replaces_a_stage_variable() -> None:
    found = job.variables(VALUES, {"SUBNET_AZ1": "subnet-z", "PRODUCT_DATABASE": "app_etl"})
    assert found["env.SUBNET_AZ1"] == "subnet-z"
    assert found["env.PRODUCT_DATABASE"] == "app_etl"


def test_render_replaces_every_string_keys_and_lists_included() -> None:
    found = job.variables(VALUES)
    value = {"{proj.id}-key": ["{domain.region}", {"deep": "x-{proj.id}-y"}], "n": 2}
    assert job.render(value, found) == {"p1-key": ["us-west-2", {"deep": "x-p1-y"}], "n": 2}


def test_render_names_every_missing_value_before_replacing_any() -> None:
    with pytest.raises(ValueError, match=r"\{env\.A\}, \{env\.B\}"):
        job.render({"a": "{env.B}", "b": ["{env.A}"]}, job.variables(VALUES))


def test_braces_that_are_no_placeholder_stay() -> None:
    text = '{"transform":{"x":120}} {other.name} {proj}'
    assert job.render(text, job.variables(VALUES)) == text


def test_the_example_task_needs_the_space_values_alone() -> None:
    task = job.load_task(job.variables(VALUES))
    assert task["job_name"] == "space-glue-job-p1"
    assert job.placeholders(task) == set()
    assert task["script_args"]["--SOURCE_PATH"] == f"{SHARED}space-glue-job/inbox/"


def test_app_etl_transform_renders_with_its_stage_variable() -> None:
    task = job.load_task(
        job.variables(VALUES, {"PRODUCT_DATABASE": "app_etl"}), APP_ETL, "transform"
    )
    assert task["job_name"] == "app-etl-p1"
    assert task["script_args"]["--TABLE_DATABASE"] == "app_etl"
    assert job.placeholders(task) == set()


def test_another_tasks_placeholders_are_not_needed() -> None:
    # app-etl's process task names {env.JOB_IMAGE_URI}, which the transform task does not.
    job.load_task(job.variables(VALUES, {"PRODUCT_DATABASE": "app_etl"}), APP_ETL, "transform")


def test_a_task_of_another_operator_is_refused() -> None:
    with pytest.raises(ValueError, match="not GlueJobOperator"):
        job.load_task(job.variables(VALUES), APP_ETL, "process")


def test_an_absent_task_is_refused() -> None:
    with pytest.raises(ValueError, match="holds no task nothing"):
        job.load_task(job.variables(VALUES), job.WORKFLOW, "nothing")
