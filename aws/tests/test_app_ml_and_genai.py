"""OR-10's registry versions, OR-11's guardrail reading and DT-14's Bedrock exception, read against
the cases the scripts once judged wrong.

OR-10 is orchestration.py's approvals_by_version() and ml_version_line(), OR-11 its
report_hash_reading(), DT-14's half awslib/appgenai.py's other_bedrock_allows(). The script is loaded
from its file; its main() does not run.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

AWS = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"awsds_{name}", AWS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


orch = load("orchestration")
appgenai = orch.appgenai

HOME = ("dzd_abc", "prj123")
DIGEST = "a" * 64
APPROVER = "awsds-deploy-prod"
PROJECT_ROLE = "arn:aws:sts::000000000000:assumed-role/datazone_usr_role_prj123_xyz/SageMaker"
DEPLOY_PROD = "arn:aws:sts::000000000000:assumed-role/awsds-deploy-prod/gitlab-42"
OTHER = "arn:aws:sts::000000000000:assumed-role/awsds-infra/someone"
ARN = "arn:aws:sagemaker:us-west-2:000000000000:model-package/awsds-prod-model-app-ml/1"


def update(caller: str, when: str, status: str = "Approved", error: str = "") -> tuple:
    params = {"modelPackageArn": ARN}
    if status:
        params["modelApprovalStatus"] = status
    ev = {"userIdentity": {"arn": caller}, "eventTime": when, "requestParameters": params}
    if error:
        ev["errorCode"] = error
    return ("UpdateModelPackage", ev)


def version(status: str = "Approved", last: str = DEPLOY_PROD) -> dict:
    url = f"s3://{orch.PROJECT_BUCKETS['prod']}/{orch.shared_prefix(HOME)}{orch.ML_COPIES}{DIGEST}"
    return {
        "ModelPackageVersion": 1,
        "ModelPackageArn": ARN,
        "ModelPackageDescription": f"app-ml sha256:{DIGEST}",
        "CustomerMetadataProperties": {"sha256": DIGEST, "training_job": "app-ml-train-1"},
        "ModelApprovalStatus": status,
        "CreatedBy": {"IamIdentity": {"Arn": PROJECT_ROLE}},
        "LastModifiedBy": {"IamIdentity": {"Arn": last}},
        "InferenceSpecification": {"Containers": [{"ModelDataUrl": f"{url}/model.tar.gz"}]},
    }


def approval_of(*events: tuple) -> tuple | None:
    return orch.approvals_by_version(list(events)).get(ARN.lower())


# ------------------------------------------------------------------- OR-10: who set the status


def test_approvals_keep_a_status_change_and_drop_refusals_and_metadata_updates():
    events = [
        update(DEPLOY_PROD, "2026-11-23T18:30:00Z"),
        update(OTHER, "2026-11-23T19:00:00Z", status=""),
        update(OTHER, "2026-11-23T19:30:00Z", error="AccessDenied"),
        ("CreateModelPackage", {"eventTime": "2026-11-23T20:00:00Z", "requestParameters": {}}),
    ]
    found = orch.approvals_by_version(events)
    assert list(found) == [ARN.lower()]
    caller, when, status = found[ARN.lower()]
    assert (caller, status) == (DEPLOY_PROD, "Approved")
    assert orch.utc_text(when.isoformat()) == "2026-11-23T18:30:00"


@pytest.mark.parametrize("reverse", [False, True])
def test_approvals_take_the_newest_status_change_in_any_order(reverse):
    events = [
        update(DEPLOY_PROD, "2026-11-23T18:30:00Z"),
        update(OTHER, "2026-11-24T09:00:00-03:00", status="Rejected"),
    ]
    caller, _when, status = approval_of(*(reversed(events) if reverse else events))
    assert (caller, status) == (OTHER, "Rejected")


def test_or10_the_approval_is_its_event_when_another_principal_modified_last():
    approval = approval_of(update(DEPLOY_PROD, "2026-11-23T18:30:00Z"))
    verb, _what, detail = orch.ml_version_line(
        "prod", version(last=OTHER), HOME, APPROVER, approval
    )
    assert verb == "ok"
    assert detail.endswith("set Approved by awsds-deploy-prod at 2026-11-23T18:30:00")


def test_or10_an_approval_by_another_principal_fails_when_the_approver_modified_last():
    approval = approval_of(update(OTHER, "2026-11-23T18:30:00Z"))
    verb, _what, detail = orch.ml_version_line("prod", version(), HOME, APPROVER, approval)
    assert verb == "fail"
    assert "Approved by awsds-infra, not awsds-deploy-prod" in detail


def test_or10_without_an_event_another_last_modifier_is_a_note():
    verb, _what, detail = orch.ml_version_line("prod", version(last=OTHER), HOME, APPROVER)
    assert verb == "note"
    assert "last modified by awsds-infra" in detail
    assert "no event in the lookup" in detail


def test_or10_an_event_for_another_status_leaves_the_last_modifier_standing_in():
    approval = approval_of(update(DEPLOY_PROD, "2026-11-23T18:30:00Z"))
    line = orch.ml_version_line("prod", version("Rejected", last=OTHER), HOME, APPROVER, approval)
    assert line[0] == "note"
    assert "who set it Rejected" in line[2]


def test_or10_a_pending_version_names_no_setter():
    verb, _what, detail = orch.ml_version_line(
        "prod", version(orch.PENDING, last=OTHER), HOME, APPROVER
    )
    assert verb == "ok"
    assert detail.endswith("registered by datazone_usr_role_prj123_xyz")


# ------------------------------------------------------- OR-11: the guardrail the report names


def genai_got(reported_id: str) -> dict:
    hashed = "b" * 64
    report = {"guardrail": {"id": reported_id, "version": "3", "sha256": hashed}}
    mine = {"name": appgenai.guardrail_name(HOME[1]), "id": "gr-mine", "status": "READY"}
    return {
        "reports": {appgenai.TRIAGE_REPORT[0]: json.dumps(report)},
        "guardrails": [mine],
        "app_tags": {appgenai.VERSION_TAG: "3", appgenai.HASH_TAG: hashed},
        "report_version": ("READY", hashed),
        "outbox": {},
        "archive": None,
    }


def test_or11_the_applications_guardrail_is_read_by_its_tags():
    reading = orch.report_hash_reading(genai_got("gr-mine"), HOME)
    assert (reading["own"], reading["source"]) == ("", "the guardrail's tags")


def test_or11_another_guardrails_description_never_stands_in_for_the_hash():
    reading = orch.report_hash_reading(genai_got("gr-other"), HOME)
    assert (reading["own"], reading["carried"], reading["source"]) == ("gr-mine", "", "")


# ------------------------------------------------------ DT-14: an allow beside the exception


@pytest.mark.parametrize(
    "pattern, covered",
    [
        ("*", True),
        ("*:*", True),
        ("bedrock:*", True),
        ("Bedrock:*", True),
        ("b*:*", True),
        ("bed*", True),
        ("bedrock:Invoke*", False),
        ("bedrock-agent:*", False),
        ("s3:*", False),
    ],
)
def test_dt14_a_notaction_allow_counts_unless_it_leaves_out_every_bedrock_action(pattern, covered):
    statement = {"Sid": "Wide", "Effect": "Allow", "NotAction": [pattern], "Resource": "*"}
    assert appgenai.other_bedrock_allows([statement]) == (
        [] if covered else [f"Wide: NotAction {pattern}"]
    )
