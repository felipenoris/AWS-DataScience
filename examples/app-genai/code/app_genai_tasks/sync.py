"""The `sync` task of app-genai-triage: the documents under `docs/` read into the knowledge base's
index by one ingestion job.

The task starts the job with StartIngestionJob on the data source the `knowledge_base` task returned
and reads it with GetIngestionJob every POLL_SECONDS until it ends, within SYNC_TIMEOUT: a task's
`execution_timeout` is at most 3,600 s, and the margin is the rest of the task's. Bedrock reads the
documents, cuts them into chunks and has the embeddings model compute their vectors as the knowledge
base's service role, never as the project role. A job processes the documents added, changed or
removed since the previous one.

The task fails unless the job reads COMPLETE, no document failed, and the documents it scanned are
as many as the objects under the data source's prefix, folder markers and `.metadata.json` files
left out: a file of a type the knowledge base skips fails the run instead of leaving a gap.

The task runs as the project role through the `bedrock-agent` endpoint and lists the prefix through
S3. It returns the knowledge base with the job's reading as JSON text, the XCom `triage` reads.
"""

from __future__ import annotations

import json
import time

from .common import decode, error_code, split_uri

POLL_SECONDS = 10
SYNC_TIMEOUT = 3300
PENDING = ("STARTING", "IN_PROGRESS", "STOPPING")
METADATA_SUFFIX = ".metadata.json"


def documents(s3, docs: str) -> list[str]:
    """The keys of the documents under the data source's prefix, folder markers and metadata files
    left out."""
    bucket, prefix = split_uri(docs)
    keys = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        keys.extend(
            item["Key"]
            for item in page.get("Contents", [])
            if not item["Key"].endswith("/") and not item["Key"].endswith(METADATA_SUFFIX)
        )
    return sorted(keys)


def start(agent, knowledge_base_id: str, data_source_id: str) -> str:
    """StartIngestionJob; a job already running on the data source fails the task by name."""
    from botocore.exceptions import ClientError

    try:
        started = agent.start_ingestion_job(
            knowledgeBaseId=knowledge_base_id,
            dataSourceId=data_source_id,
            description="app-genai-triage's sync task",
        )
    except ClientError as exc:
        if error_code(exc) == "ConflictException":
            raise RuntimeError(
                f"an ingestion job already runs on data source {data_source_id} of knowledge base "
                f"{knowledge_base_id}: run the workflow again once it ends"
            ) from exc
        raise
    return started["ingestionJob"]["ingestionJobId"]


def wait_ended(
    agent,
    knowledge_base_id: str,
    data_source_id: str,
    job_id: str,
    timeout: int = SYNC_TIMEOUT,
    sleep=None,
) -> tuple[dict, int]:
    """GetIngestionJob until the job leaves the pending statuses; `timeout` seconds fail. The job
    and the seconds waited."""
    sleep = sleep or time.sleep
    waited = 0
    while True:
        job = agent.get_ingestion_job(
            knowledgeBaseId=knowledge_base_id,
            dataSourceId=data_source_id,
            ingestionJobId=job_id,
        )["ingestionJob"]
        if job["status"] not in PENDING:
            return job, waited
        if waited >= timeout:
            raise RuntimeError(f"ingestion job {job_id} still {job['status']} after {timeout} s")
        sleep(POLL_SECONDS)
        waited += POLL_SECONDS


def verdict(job: dict, listed: int) -> list[str]:
    """What fails the run: a job that did not complete, a document that failed, a count of scanned
    documents other than the documents listed."""
    failures = []
    statistics = job.get("statistics") or {}
    if job["status"] != "COMPLETE":
        reasons = "; ".join(job.get("failureReasons") or []) or "no reason given"
        failures.append(f"the ingestion job is {job['status']}: {reasons}")
    if int(statistics.get("numberOfDocumentsFailed", 0)):
        failures.append(f"{statistics['numberOfDocumentsFailed']} document(s) failed")
    scanned = int(statistics.get("numberOfDocumentsScanned", 0))
    if job["status"] == "COMPLETE" and scanned != listed:
        failures.append(f"{scanned} document(s) scanned, {listed} under the prefix")
    if not listed:
        failures.append("no document under the prefix")
    return failures


def sync_knowledge_base(knowledge_base: str, region: str = "", **context) -> str:
    """The task: one ingestion job run to its end, the knowledge base and the job's reading
    returned."""
    import boto3

    kept = decode(knowledge_base, "the knowledge_base task's XCom")
    source = kept.get("data_source") or {}
    missing = [key for key in ("id", "docs") if not kept.get(key)]
    if not source.get("id"):
        missing.append("data source")
    if missing:
        raise RuntimeError(f"the knowledge_base task's XCom names no {', '.join(missing)}")
    agent = boto3.client("bedrock-agent", region_name=region or None)
    s3 = boto3.client("s3")
    listed = documents(s3, kept["docs"])
    job_id = start(agent, kept["id"], source["id"])
    job, waited = wait_ended(agent, kept["id"], source["id"], job_id)
    statistics = {key: int(value) for key, value in (job.get("statistics") or {}).items()}
    failures = verdict(job, len(listed))
    print(
        f"ingestion job {job_id} on knowledge base {kept['name']} ({kept['id']}): {job['status']} "
        f"after {waited} s; {len(listed)} document(s) under the prefix; "
        + ", ".join(f"{key} {value}" for key, value in sorted(statistics.items()))
    )
    if failures:
        raise RuntimeError(f"{len(failures)} failure(s): {'; '.join(failures)}")
    synced = {
        **kept,
        "ingestion": {
            "id": job_id,
            "status": job["status"],
            "statistics": statistics,
            "documents": len(listed),
            "seconds": waited,
        },
    }
    return json.dumps(synced, indent=2, sort_keys=True) + "\n"
