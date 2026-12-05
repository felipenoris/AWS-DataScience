"""ML-10's reading of what app-ml-endpoint leaves in a project (Stage 17 step 9.8): sandbox-ml.py's
endpoint_run_lines(), against what a run in progress, a failed run and an unread listing leave. The
script is loaded from its file; its main() does not run.
"""

from __future__ import annotations

import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

AWS = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"awsds_{name}", AWS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sbx = load("sandbox-ml")

NOW = datetime(2026, 12, 5, 18, 0, tzinfo=timezone.utc)
NAME = f"{sbx.APP_ML_ENDPOINT_PREFIX}prj123"
NONE_LEFT = ("ok", f"endpoints, configurations and models {sbx.APP_ML_ENDPOINT_PREFIX}*")


def at(age: timedelta) -> str:
    return (NOW - age).isoformat()


def endpoint(age: timedelta, status: str = "InService") -> dict:
    return {
        "EndpointName": NAME,
        "EndpointStatus": status,
        "CreationTime": at(age),
        "_variants": [("AllTraffic", "ml.m5.large", 1)],
    }


def verdicts(lines: list) -> list:
    return [(verdict, what) for verdict, what, _detail in lines]


def test_nothing_left_is_one_ok():
    assert verdicts(sbx.endpoint_run_lines([], [], [], NOW)) == [NONE_LEFT]


def test_an_unread_listing_is_a_note_and_never_none():
    lines = sbx.endpoint_run_lines(None, [], [], NOW)
    assert [verdict for verdict, _what, _detail in lines] == ["note"]
    assert "list-endpoints did not answer" in lines[0][2]


def test_an_endpoint_older_than_any_run_fails_with_its_price():
    lines = sbx.endpoint_run_lines([endpoint(timedelta(hours=5))], [], [], NOW)
    assert verdicts(lines) == [("fail", f"endpoint {NAME}")]
    assert "0.115 USD/h while InService" in lines[0][2]


def test_an_endpoint_within_the_runs_bound_is_a_note():
    lines = sbx.endpoint_run_lines([endpoint(timedelta(minutes=20))], [], [], NOW)
    assert verdicts(lines) == [("note", f"endpoint {NAME}")]


def test_a_configuration_and_a_model_keep_the_days_grace():
    configuration = {"EndpointConfigName": NAME, "CreationTime": at(timedelta(hours=5))}
    model = {"ModelName": NAME, "CreationTime": at(timedelta(days=2))}
    lines = sbx.endpoint_run_lines([], [configuration], [model], NOW)
    assert verdicts(lines) == [
        ("note", f"endpoint configuration {NAME}"),
        ("fail", f"model {NAME}"),
    ]


def test_other_endpoints_and_the_score_model_are_left_to_their_own_checks():
    member = {
        "EndpointName": "ml-demo-xgboost",
        "EndpointStatus": "InService",
        "CreationTime": at(timedelta(days=3)),
    }
    score = {"ModelName": f"{sbx.APP_ML_MODEL_PREFIX}prj123", "CreationTime": at(timedelta(days=3))}
    assert verdicts(sbx.endpoint_run_lines([member], [], [score], NOW)) == [NONE_LEFT]


def test_an_unread_creation_time_is_a_note():
    left = endpoint(timedelta(hours=9))
    left["CreationTime"] = "-"
    assert verdicts(sbx.endpoint_run_lines([left], [], [], NOW)) == [("note", f"endpoint {NAME}")]
