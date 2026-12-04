"""The `sync` task over a Stubber on the bedrock-agent client: one ingestion job started and read
to its end, the documents counted under the prefix, and each verdict that fails the run."""

from __future__ import annotations

import json

import pytest
from botocore.stub import Stubber

from app_genai_tasks import sync
from conftest import BUCKET, NOW, SHARED, client

KBID = "KB12345678"
DSID = "DS12345678"
JOB = "JB12345678"
DOCS = f"{SHARED}app-genai/docs/"
PREFIX = "domain/project/shared/app-genai/docs/"
KEPT = {
    "name": "app-genai-p1",
    "id": KBID,
    "arn": f"arn:aws:bedrock:us-west-2:000000000000:knowledge-base/{KBID}",
    "data_source": {"name": "docs", "id": DSID, "change": "unchanged"},
    "docs": DOCS,
}
STATISTICS = {
    "numberOfDocumentsScanned": 4,
    "numberOfMetadataDocumentsScanned": 0,
    "numberOfNewDocumentsIndexed": 4,
    "numberOfModifiedDocumentsIndexed": 0,
    "numberOfMetadataDocumentsModified": 0,
    "numberOfDocumentsDeleted": 0,
    "numberOfDocumentsFailed": 0,
}
WHERE = {"knowledgeBaseId": KBID, "dataSourceId": DSID, "ingestionJobId": JOB}


def job(status: str, statistics: dict | None = None, reasons=()) -> dict:
    found = {
        "knowledgeBaseId": KBID,
        "dataSourceId": DSID,
        "ingestionJobId": JOB,
        "status": status,
        "startedAt": NOW,
        "updatedAt": NOW,
    }
    if statistics is not None:
        found["statistics"] = statistics
    if reasons:
        found["failureReasons"] = list(reasons)
    return {"ingestionJob": found}


class ListedS3:
    """list_objects_v2's paginator over a list of keys, one page."""

    def __init__(self, keys):
        self.keys = list(keys)
        self.asked: list[dict] = []

    def get_paginator(self, name: str):
        assert name == "list_objects_v2"
        return self

    def paginate(self, **request):
        self.asked.append(request)
        yield {"Contents": [{"Key": key} for key in self.keys]}


DOCUMENTS = [
    PREFIX,
    f"{PREFIX}account.md",
    f"{PREFIX}billing.md",
    f"{PREFIX}billing.md.metadata.json",
    f"{PREFIX}shipping.md",
    f"{PREFIX}technical.md",
]


def stubbed(*responses):
    agent = client("bedrock-agent")
    stub = Stubber(agent)
    stub.add_response(
        "start_ingestion_job",
        job("STARTING"),
        {
            "knowledgeBaseId": KBID,
            "dataSourceId": DSID,
            "description": "app-genai-triage's sync task",
        },
    )
    for response in responses:
        stub.add_response("get_ingestion_job", response, WHERE)
    return agent, stub


def test_folder_markers_and_metadata_files_are_no_documents():
    s3 = ListedS3(DOCUMENTS)
    assert sync.documents(s3, DOCS) == [
        f"{PREFIX}account.md",
        f"{PREFIX}billing.md",
        f"{PREFIX}shipping.md",
        f"{PREFIX}technical.md",
    ]
    assert s3.asked == [{"Bucket": BUCKET, "Prefix": PREFIX}]


def test_the_task_runs_one_job_to_its_end_and_returns_its_reading(
    boto3_clients, capsys, monkeypatch
):
    agent, stub = stubbed(job("IN_PROGRESS"), job("COMPLETE", STATISTICS))
    boto3_clients.update({"bedrock-agent": agent, "s3": ListedS3(DOCUMENTS)})
    sleeps = []
    monkeypatch.setattr(sync.time, "sleep", sleeps.append)
    with stub:
        text = sync.sync_knowledge_base(knowledge_base=json.dumps(json.dumps(KEPT)))
    stub.assert_no_pending_responses()
    synced = json.loads(text)
    assert synced["id"] == KBID
    assert synced["ingestion"] == {
        "id": JOB,
        "status": "COMPLETE",
        "statistics": STATISTICS,
        "documents": 4,
        "seconds": sync.POLL_SECONDS,
    }
    assert sleeps == [sync.POLL_SECONDS]
    out = capsys.readouterr().out
    assert f"ingestion job {JOB} on knowledge base app-genai-p1 ({KBID}): COMPLETE" in out
    assert "4 document(s) under the prefix" in out


@pytest.mark.parametrize(
    ("ended", "listed", "failure"),
    [
        (
            job("FAILED", STATISTICS, ["the role cannot read the bucket"]),
            4,
            "the ingestion job is FAILED: the role cannot read the bucket",
        ),
        (job("COMPLETE", {**STATISTICS, "numberOfDocumentsFailed": 1}), 4, "1 document(s) failed"),
        (job("COMPLETE", STATISTICS), 5, "4 document(s) scanned, 5 under the prefix"),
        (job("STOPPED", STATISTICS), 4, "the ingestion job is STOPPED: no reason given"),
        (
            job("COMPLETE", {**STATISTICS, "numberOfDocumentsScanned": 0}),
            0,
            "no document under the prefix",
        ),
    ],
)
def test_each_verdict_fails_the_run(ended, listed, failure):
    assert failure in sync.verdict(ended["ingestionJob"], listed)


def test_a_complete_job_over_every_document_passes():
    assert sync.verdict(job("COMPLETE", STATISTICS)["ingestionJob"], 4) == []


def test_a_job_that_never_ends_fails_at_the_bound():
    agent, stub = stubbed(*[job("IN_PROGRESS")] * 3)
    with stub:
        job_id = sync.start(agent, KBID, DSID)
        with pytest.raises(RuntimeError, match="still IN_PROGRESS after 20 s"):
            sync.wait_ended(agent, KBID, DSID, job_id, timeout=20, sleep=lambda _: None)


def test_a_job_already_running_fails_by_name():
    agent = client("bedrock-agent")
    stub = Stubber(agent)
    stub.add_client_error(
        "start_ingestion_job",
        service_error_code="ConflictException",
        service_message="an ingestion job is in progress",
        http_status_code=409,
    )
    with stub, pytest.raises(RuntimeError, match="already runs on data source DS12345678"):
        sync.start(agent, KBID, DSID)


def test_a_failed_job_fails_the_task_after_logging_its_reading(boto3_clients, capsys, monkeypatch):
    failed = job("COMPLETE", {**STATISTICS, "numberOfDocumentsFailed": 2})
    agent, stub = stubbed(failed)
    boto3_clients.update({"bedrock-agent": agent, "s3": ListedS3(DOCUMENTS)})
    monkeypatch.setattr(sync.time, "sleep", lambda _: None)
    with stub, pytest.raises(RuntimeError, match="1 failure"):
        sync.sync_knowledge_base(knowledge_base=json.dumps(KEPT))
    assert "numberOfDocumentsFailed 2" in capsys.readouterr().out


def test_an_xcom_without_the_data_source_fails():
    without = {key: value for key, value in KEPT.items() if key != "data_source"}
    with pytest.raises(RuntimeError, match="names no data source"):
        sync.sync_knowledge_base(knowledge_base=json.dumps(without))
