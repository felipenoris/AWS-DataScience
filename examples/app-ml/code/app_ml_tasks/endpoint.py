"""app-ml-endpoint's Python tasks (Stage 17 step 9.8): `clear` before the endpoint, `invoke` while
it is InService, `delete` after it, and `check` last.

The workflow creates a real-time endpoint over the stage's model, sends it the batch set the last
app-ml-score run wrote, and deletes it inside one run. The endpoint, its configuration and its model
share the workflow's constant name, `app-ml-endpoint-<project>`, since no value of a Python task's
XCom enters an operator's request (SUP-277).

`clear` deletes the three where a failed run left them, found by listing, since a describe of a free
name is refused (SUP-267): the operator then meets no endpoint of its name and never takes its
UpdateEndpoint path, which drops the tags (SUP-372). It reads the batch set and its labels first, so
a project no scoring run has written fails before an endpoint bills.

`invoke` sends each line of the batch set with InvokeEndpoint, as text/csv, and writes one
prediction per line. A failure of its own deletes the three before the task fails: the service
ignores `trigger_rule`, so `delete` never runs after a failed task, and an endpoint left up bills
0.115 USD per hour until the next run's `clear`.

`delete` deletes the three, the endpoint first, and waits until the list no longer names it. `check`
reads the predictions against the holdout's labels, as app-ml-score's `check` reads the transform's,
writes the report and fails under MIN_AUC or where the run left anything.
"""

from __future__ import annotations

import json
import statistics
import time

from .common import auc_by_rank, decode_xcom, read_bytes, threshold, write_bytes, write_json
from .scoring import predictions_of

# What each resource is listed by: the List call, the response's key and the item's name field.
LISTED = {
    "endpoint": ("list_endpoints", "Endpoints", "EndpointName"),
    "endpoint_config": ("list_endpoint_configs", "EndpointConfigs", "EndpointConfigName"),
    "model": ("list_models", "Models", "ModelName"),
}
# The endpoint's states that end without an act: a delete waits them out.
PENDING = ("Creating", "Updating", "SystemUpdating", "RollingBack", "Deleting")
POLL_SECONDS = 15
SETTLE_TIMEOUT = 1200
CONTENT_TYPE = "text/csv"


def find(sagemaker, kind: str, name: str) -> dict | None:
    """The item of exactly that name a List call returns, or None."""
    operation, key, field = LISTED[kind]
    for page in sagemaker.get_paginator(operation).paginate(NameContains=name):
        for item in page.get(key, []):
            if item[field] == name:
                return item
    return None


def settled(sagemaker, name: str, *, timeout: int = SETTLE_TIMEOUT, sleep=None) -> str | None:
    """The endpoint's status once it is in none of PENDING; None once no list names it."""
    sleep = sleep or time.sleep
    waited = 0
    while True:
        found = find(sagemaker, "endpoint", name)
        status = found["EndpointStatus"] if found else None
        if status not in PENDING:
            return status
        if waited >= timeout:
            raise RuntimeError(f"{name} is still {status} after {waited} s")
        sleep(POLL_SECONDS)
        waited += POLL_SECONDS


def remove(sagemaker, name: str, *, timeout: int = SETTLE_TIMEOUT, sleep=None) -> dict:
    """The endpoint, the configuration and the model of that name deleted where a list finds them,
    the endpoint first and waited for until it is gone; for each, `deleted` or `absent`."""
    removed = {}
    status = settled(sagemaker, name, timeout=timeout, sleep=sleep)
    if status is None:
        removed["endpoint"] = "absent"
    else:
        sagemaker.delete_endpoint(EndpointName=name)
        after = settled(sagemaker, name, timeout=timeout, sleep=sleep)
        if after is not None:
            raise RuntimeError(f"{name} reads {after} after its delete")
        removed["endpoint"] = "deleted"
        print(f"deleted the endpoint {name}, which was {status}")
    for kind, operation, field in (
        ("endpoint_config", "delete_endpoint_config", "EndpointConfigName"),
        ("model", "delete_model", "ModelName"),
    ):
        if find(sagemaker, kind, name) is None:
            removed[kind] = "absent"
        else:
            getattr(sagemaker, operation)(**{field: name})
            removed[kind] = "deleted"
            print(f"deleted the {kind.replace('_', ' ')} {name}")
    return removed


def lines_of(s3, uri: str) -> list[str]:
    """The non-empty lines of a text object."""
    return [line.strip() for line in read_bytes(s3, uri).decode().splitlines() if line.strip()]


def clear_leftovers(sagemaker, s3, *, name: str, batch: str, labels: str) -> dict:
    """The batch set and its labels counted, then what a failed run left deleted; both."""
    rows, expected = lines_of(s3, batch), lines_of(s3, labels)
    if not rows:
        raise RuntimeError(f"{batch} holds no line: app-ml-score writes the batch set first")
    if len(rows) != len(expected):
        raise RuntimeError(f"{len(rows)} batch line(s) and {len(expected)} label(s)")
    removed = remove(sagemaker, name)
    print(f"{name}: {len(rows)} batch line(s); left by an earlier run: {removed}")
    return {"name": name, "rows": len(rows), "removed": removed}


def endpoint_of(created: str | dict, name: str) -> dict:
    """The create task's endpoint, InService and of the workflow's name."""
    endpoint = decode_xcom(created, "create").get("Endpoint") or {}
    if endpoint.get("EndpointName") != name:
        raise RuntimeError(
            f"the create task's XCom names {endpoint.get('EndpointName')}, not {name}"
        )
    if endpoint.get("EndpointStatus") != "InService":
        raise RuntimeError(f"{name} is {endpoint.get('EndpointStatus')}, not InService")
    return endpoint


def invoke_lines(runtime, name: str, rows: list[str], clock=time.perf_counter) -> tuple:
    """One InvokeEndpoint per line; (one probability per line, each call's milliseconds)."""
    scores, latencies = [], []
    for number, row in enumerate(rows, start=1):
        started = clock()
        response = runtime.invoke_endpoint(
            EndpointName=name, ContentType=CONTENT_TYPE, Accept=CONTENT_TYPE, Body=row.encode()
        )
        latencies.append((clock() - started) * 1000)
        values = predictions_of(response["Body"].read().decode())
        if len(values) != 1:
            raise RuntimeError(f"line {number}: {len(values)} prediction(s), one expected")
        scores.append(values[0])
    return scores, latencies


def invoke_endpoint(
    sagemaker, runtime, s3, *, created: str, name: str, batch: str, predictions: str
) -> dict:
    """The batch set sent line by line and the predictions written; what was sent. A failure of its
    own deletes the endpoint, the configuration and the model before it is raised."""
    try:
        endpoint = endpoint_of(created, name)
        rows = lines_of(s3, batch)
        scores, latencies = invoke_lines(runtime, name, rows)
        body = "".join(f"{score}\n" for score in scores).encode()
        write_bytes(s3, predictions, body, content_type=CONTENT_TYPE)
    except Exception as failure:
        print(f"{name}: {failure}; deleting the endpoint, its configuration and its model")
        try:
            print(f"deleted: {remove(sagemaker, name)}")
        except Exception as cleanup:
            print(f"the delete failed too, and the next run's clear retries it: {cleanup}")
        raise
    result = {
        "endpoint": name,
        "endpoint_arn": endpoint.get("EndpointArn"),
        "rows": len(rows),
        "predictions": predictions,
        "latency_ms": {
            "median": round(statistics.median(latencies), 1),
            "max": round(max(latencies), 1),
        },
    }
    print(
        f"{name}: {len(rows)} InvokeEndpoint call(s), median {result['latency_ms']['median']} ms, "
        f"max {result['latency_ms']['max']} ms; predictions in {predictions}"
    )
    return result


def check_endpoint_run(
    s3, *, invoked: str, removed: str, resolved: str, labels: str, report: str, min_auc: str
) -> dict:
    """The endpoint's predictions against the labels, the report written; the report."""
    floor = threshold(min_auc)
    sent = decode_xcom(invoked, "invoke")
    deleted = decode_xcom(removed, "delete").get("removed") or {}
    served = decode_xcom(resolved, "resolve")
    if not sent.get("predictions"):
        raise RuntimeError("the invoke task's XCom names no predictions")
    scores = predictions_of(read_bytes(s3, sent["predictions"]).decode())
    expected = [int(value) for value in lines_of(s3, labels)]
    if not sent.get("rows") == len(scores) == len(expected):
        raise RuntimeError(
            f"{len(scores)} prediction(s) for {sent.get('rows')} line(s) sent "
            f"and {len(expected)} label(s)"
        )
    auc = round(auc_by_rank(scores, expected), 6)
    left = sorted(
        kind for kind in ("endpoint", "endpoint_config", "model") if deleted.get(kind) != "deleted"
    )
    result = {
        "endpoint": sent.get("endpoint"),
        "sha256": served.get("sha256"),
        "source": served.get("source"),
        "version": served.get("version"),
        "training_job": served.get("training_job"),
        "rows": sent.get("rows"),
        "predictions": len(scores),
        "latency_ms": sent.get("latency_ms"),
        "auc": auc,
        "min_auc": floor,
        "deleted": deleted,
    }
    write_json(s3, report, result)
    print(f"{result['endpoint']}: {len(scores)} prediction(s), AUC {auc}, MIN_AUC {floor}")
    failures = []
    if left:
        failures.append(f"the delete task did not delete: {', '.join(left)}")
    if auc < floor:
        failures.append(f"AUC {auc} is under MIN_AUC {floor}")
    if failures:
        raise RuntimeError(f"{result['endpoint']}: {'; '.join(failures)}")
    return result


def clear(name: str, batch: str, labels: str, **context) -> str:
    """The task: `clear_leftovers` with the worker's clients; its reading as JSON text."""
    import boto3

    cleared = clear_leftovers(
        boto3.client("sagemaker"), boto3.client("s3"), name=name, batch=batch, labels=labels
    )
    return json.dumps(cleared, sort_keys=True) + "\n"


def invoke(created: str, name: str, batch: str, predictions: str, **context) -> str:
    """The task: `invoke_endpoint` with the worker's clients; what it sent as JSON text."""
    import boto3

    sent = invoke_endpoint(
        boto3.client("sagemaker"),
        boto3.client("sagemaker-runtime"),
        boto3.client("s3"),
        created=created,
        name=name,
        batch=batch,
        predictions=predictions,
    )
    return json.dumps(sent, sort_keys=True) + "\n"


def delete(name: str, **context) -> str:
    """The task: the three deleted, each one required, since the run created them."""
    import boto3

    removed = remove(boto3.client("sagemaker"), name)
    absent = sorted(kind for kind, state in removed.items() if state != "deleted")
    if absent:
        raise RuntimeError(f"{name}: the run created them, and no list names {', '.join(absent)}")
    return json.dumps({"name": name, "removed": removed}, sort_keys=True) + "\n"


def check_endpoint(
    invoked: str, removed: str, resolved: str, labels: str, report: str, min_auc: str, **context
) -> str:
    """The task: `check_endpoint_run` with the worker's client; the report as JSON text."""
    import boto3

    result = check_endpoint_run(
        boto3.client("s3"),
        invoked=invoked,
        removed=removed,
        resolved=resolved,
        labels=labels,
        report=report,
        min_auc=min_auc,
    )
    return json.dumps(result, sort_keys=True) + "\n"
