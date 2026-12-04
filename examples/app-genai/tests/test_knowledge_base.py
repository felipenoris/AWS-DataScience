"""The `knowledge_base` task over a Stubber on the bedrock-agent client: the create with the store,
the model and the project's tag, the data source over the documents' prefix, the finds that write
nothing, and the refusals of a knowledge base or a data source made otherwise."""

from __future__ import annotations

import json

import pytest
from botocore.stub import Stubber

from app_genai_tasks import knowledge_base
from conftest import ACCOUNT, BUCKET, NOW, SHARED, client, operations

PROJECT = "p1"
NAME = "app-genai-p1"
KBID = "KB12345678"
DSID = "DS12345678"
KB_ARN = f"arn:aws:bedrock:us-west-2:{ACCOUNT}:knowledge-base/{KBID}"
ROLE = f"arn:aws:iam::{ACCOUNT}:role/awsds-staging-app-genai-kb"
VECTOR_BUCKET = (
    f"arn:aws:s3vectors:us-west-2:{ACCOUNT}:bucket/datascience-staging-app-genai-vectors"
)
INDEX = f"{VECTOR_BUCKET}/index/app-genai-docs"
MODEL = "arn:aws:bedrock:us-west-2::foundation-model/amazon.titan-embed-text-v2:0"
DOCS = f"{SHARED}app-genai/docs/"
PREFIX = "domain/project/shared/app-genai/docs/"
WRITES = {"CreateKnowledgeBase", "CreateDataSource"}


def summary(name: str = NAME, kbid: str = KBID, status: str = "ACTIVE") -> dict:
    return {"knowledgeBaseId": kbid, "name": name, "status": status, "updatedAt": NOW}


def got(status: str = "ACTIVE", role: str = ROLE, storage: dict | None = None) -> dict:
    return {
        "knowledgeBase": {
            "knowledgeBaseId": KBID,
            "name": NAME,
            "knowledgeBaseArn": KB_ARN,
            "roleArn": role,
            "knowledgeBaseConfiguration": {
                "type": "VECTOR",
                "vectorKnowledgeBaseConfiguration": {
                    "embeddingModelArn": MODEL,
                    "embeddingModelConfiguration": {
                        "bedrockEmbeddingModelConfiguration": {
                            "dimensions": 1024,
                            "embeddingDataType": "FLOAT32",
                        }
                    },
                },
            },
            "storageConfiguration": storage
            or {"type": "S3_VECTORS", "s3VectorsConfiguration": {"indexArn": INDEX}},
            "status": status,
            "createdAt": NOW,
            "updatedAt": NOW,
        }
    }


def source(prefix: str = PREFIX, status: str = "AVAILABLE") -> dict:
    return {
        "dataSource": {
            "knowledgeBaseId": KBID,
            "dataSourceId": DSID,
            "name": "docs",
            "status": status,
            "dataSourceConfiguration": {
                "type": "S3",
                "s3Configuration": {
                    "bucketArn": f"arn:aws:s3:::{BUCKET}",
                    "inclusionPrefixes": [prefix],
                },
            },
            "createdAt": NOW,
            "updatedAt": NOW,
        }
    }


def stubbed():
    agent = client("bedrock-agent")
    return agent, Stubber(agent), operations(agent)


def test_no_knowledge_base_of_the_name_is_created_with_its_data_source():
    agent, stub, calls = stubbed()
    stub.add_response(
        "list_knowledge_bases",
        {"knowledgeBaseSummaries": [summary("app-genai-p2", "KB00000002")]},
        {},
    )
    stub.add_response(
        "create_knowledge_base",
        got("CREATING"),
        {
            "name": NAME,
            "description": knowledge_base.DESCRIPTION,
            "roleArn": ROLE,
            "knowledgeBaseConfiguration": {
                "type": "VECTOR",
                "vectorKnowledgeBaseConfiguration": {
                    "embeddingModelArn": MODEL,
                    "embeddingModelConfiguration": {
                        "bedrockEmbeddingModelConfiguration": {
                            "dimensions": 1024,
                            "embeddingDataType": "FLOAT32",
                        }
                    },
                },
            },
            "storageConfiguration": {
                "type": "S3_VECTORS",
                "s3VectorsConfiguration": {"indexArn": INDEX},
            },
            "tags": {"AmazonDataZoneProject": PROJECT},
        },
    )
    stub.add_response("get_knowledge_base", got("CREATING"), {"knowledgeBaseId": KBID})
    stub.add_response("get_knowledge_base", got("ACTIVE"), {"knowledgeBaseId": KBID})
    stub.add_response("list_data_sources", {"dataSourceSummaries": []}, {"knowledgeBaseId": KBID})
    stub.add_response(
        "create_data_source",
        source(),
        {
            "knowledgeBaseId": KBID,
            "name": "docs",
            "dataSourceConfiguration": {
                "type": "S3",
                "s3Configuration": {
                    "bucketArn": f"arn:aws:s3:::{BUCKET}",
                    "inclusionPrefixes": [PREFIX],
                },
            },
            "vectorIngestionConfiguration": {
                "chunkingConfiguration": {
                    "chunkingStrategy": "FIXED_SIZE",
                    "fixedSizeChunkingConfiguration": {"maxTokens": 300, "overlapPercentage": 20},
                }
            },
            "dataDeletionPolicy": "DELETE",
        },
    )
    stub.add_response("get_data_source", source(), {"knowledgeBaseId": KBID, "dataSourceId": DSID})
    sleeps = []
    with stub:
        kept = knowledge_base.keep_knowledge_base(
            agent, PROJECT, ROLE, INDEX, DOCS, sleep=sleeps.append
        )
    stub.assert_no_pending_responses()
    assert [call for call in calls if call in WRITES] == ["CreateKnowledgeBase", "CreateDataSource"]
    assert kept == {
        "name": NAME,
        "id": KBID,
        "arn": KB_ARN,
        "change": "created",
        "role": ROLE,
        "index": INDEX,
        "embeddings_model": MODEL,
        "data_source": {"name": "docs", "id": DSID, "change": "created"},
        "docs": DOCS,
    }
    assert sleeps == [knowledge_base.POLL_SECONDS]


def test_a_knowledge_base_found_as_described_sends_no_write():
    agent, stub, calls = stubbed()
    stub.add_response("list_knowledge_bases", {"knowledgeBaseSummaries": [summary()]}, {})
    stub.add_response("get_knowledge_base", got(), {"knowledgeBaseId": KBID})
    stub.add_response(
        "list_data_sources",
        {
            "dataSourceSummaries": [
                {
                    "knowledgeBaseId": KBID,
                    "dataSourceId": DSID,
                    "name": "docs",
                    "status": "AVAILABLE",
                    "updatedAt": NOW,
                }
            ]
        },
        {"knowledgeBaseId": KBID},
    )
    stub.add_response("get_data_source", source(), {"knowledgeBaseId": KBID, "dataSourceId": DSID})
    with stub:
        kept = knowledge_base.keep_knowledge_base(agent, PROJECT, ROLE, INDEX, DOCS)
    stub.assert_no_pending_responses()
    assert not WRITES & set(calls)
    assert (kept["change"], kept["data_source"]["change"]) == ("unchanged", "unchanged")


def test_a_store_named_by_its_bucket_and_index_name_matches_the_index_arn():
    storage = {
        "type": "S3_VECTORS",
        "s3VectorsConfiguration": {"vectorBucketArn": VECTOR_BUCKET, "indexName": "app-genai-docs"},
    }
    wanted = knowledge_base.store(ROLE, INDEX, DOCS)
    got_ = got(storage=storage)["knowledgeBase"]
    assert knowledge_base.knowledge_base_differences(got_, wanted) == []


def test_a_knowledge_base_made_otherwise_fails_naming_each_field():
    agent, stub, calls = stubbed()
    other = {
        "type": "S3_VECTORS",
        "s3VectorsConfiguration": {"indexArn": f"{VECTOR_BUCKET}/index/x1y"},
    }
    stub.add_response("list_knowledge_bases", {"knowledgeBaseSummaries": [summary()]}, {})
    stub.add_response(
        "get_knowledge_base",
        got(role=f"arn:aws:iam::{ACCOUNT}:role/another", storage=other),
        {"knowledgeBaseId": KBID},
    )
    with stub, pytest.raises(RuntimeError, match="differs in roleArn, indexArn: the task updates"):
        knowledge_base.keep_knowledge_base(agent, PROJECT, ROLE, INDEX, DOCS)
    assert not WRITES & set(calls)


def test_a_data_source_over_another_prefix_fails():
    agent, stub, _ = stubbed()
    stub.add_response("list_knowledge_bases", {"knowledgeBaseSummaries": [summary()]}, {})
    stub.add_response("get_knowledge_base", got(), {"knowledgeBaseId": KBID})
    stub.add_response(
        "list_data_sources",
        {
            "dataSourceSummaries": [
                {
                    "knowledgeBaseId": KBID,
                    "dataSourceId": DSID,
                    "name": "docs",
                    "status": "AVAILABLE",
                    "updatedAt": NOW,
                }
            ]
        },
        {"knowledgeBaseId": KBID},
    )
    stub.add_response(
        "get_data_source",
        source(prefix="domain/project/shared/elsewhere/"),
        {"knowledgeBaseId": KBID, "dataSourceId": DSID},
    )
    with stub, pytest.raises(RuntimeError, match="differs in inclusionPrefixes"):
        knowledge_base.keep_knowledge_base(agent, PROJECT, ROLE, INDEX, DOCS)


def test_two_knowledge_bases_of_the_name_fail():
    agent, stub, _ = stubbed()
    stub.add_response(
        "list_knowledge_bases",
        {"knowledgeBaseSummaries": [summary(kbid="KB00000001"), summary(kbid="KB00000002")]},
        {},
    )
    with stub, pytest.raises(RuntimeError, match="2 knowledge bases named app-genai-p1"):
        knowledge_base.find_knowledge_base(agent, NAME)


def test_the_name_is_found_across_pages():
    agent, stub, _ = stubbed()
    stub.add_response(
        "list_knowledge_bases",
        {"knowledgeBaseSummaries": [summary("other", "KB00000009")], "nextToken": "t2"},
        {},
    )
    stub.add_response(
        "list_knowledge_bases", {"knowledgeBaseSummaries": [summary()]}, {"nextToken": "t2"}
    )
    with stub:
        assert knowledge_base.find_knowledge_base(agent, NAME)["knowledgeBaseId"] == KBID


def test_a_failed_knowledge_base_fails_with_its_reasons():
    agent, stub, _ = stubbed()
    failed = got("FAILED")
    failed["knowledgeBase"]["failureReasons"] = ["the index's dimension differs"]
    stub.add_response("get_knowledge_base", failed, {"knowledgeBaseId": KBID})
    with stub, pytest.raises(RuntimeError, match="FAILED: the index's dimension differs"):
        knowledge_base.wait_active(agent, KBID, sleep=lambda _: None)


def test_a_knowledge_base_that_never_reads_active_fails_at_the_bound():
    agent, stub, _ = stubbed()
    for _ in range(3):
        stub.add_response("get_knowledge_base", got("CREATING"), {"knowledgeBaseId": KBID})
    with stub, pytest.raises(RuntimeError, match="still CREATING after 10 s"):
        knowledge_base.wait_active(agent, KBID, timeout=10, sleep=lambda _: None)


@pytest.mark.parametrize(
    ("role", "index", "named"),
    [
        ("", INDEX, "KB_ROLE_ARN"),
        ("arn:aws:iam::123:role/x", INDEX, "KB_ROLE_ARN"),
        (ROLE, "", "VECTOR_INDEX_ARN"),
        (ROLE, VECTOR_BUCKET, "VECTOR_INDEX_ARN"),
        (ROLE, "unused-by-dev", "VECTOR_INDEX_ARN"),
    ],
)
def test_an_empty_or_malformed_variable_fails_by_its_name(role, index, named):
    with pytest.raises(RuntimeError, match=named):
        knowledge_base.store(role, index, DOCS)


def test_the_model_and_the_bucket_follow_the_index_and_the_documents():
    wanted = knowledge_base.store(ROLE, INDEX, DOCS)
    assert wanted["embeddings_model"] == MODEL
    assert (wanted["bucket"], wanted["prefix"]) == (f"arn:aws:s3:::{BUCKET}", PREFIX)


def test_documents_that_are_no_folder_are_refused():
    with pytest.raises(ValueError, match="no folder"):
        knowledge_base.store(ROLE, INDEX, f"{SHARED}app-genai/docs")


# "app-genai-" is eight of the hundred groups the pattern admits.
@pytest.mark.parametrize("project", ["", "  ", "a/b", "a--b", "x" * 93])
def test_no_name_from_a_project_id_outside_the_alphabet_or_the_length(project):
    with pytest.raises(ValueError, match="no knowledge base name"):
        knowledge_base.knowledge_base_name(project)


def test_the_task_returns_json_text_and_logs_the_outcome(boto3_clients, capsys):
    agent, stub, _ = stubbed()
    boto3_clients["bedrock-agent"] = agent
    stub.add_response("list_knowledge_bases", {"knowledgeBaseSummaries": [summary()]}, {})
    stub.add_response("get_knowledge_base", got(), {"knowledgeBaseId": KBID})
    stub.add_response(
        "list_data_sources",
        {
            "dataSourceSummaries": [
                {
                    "knowledgeBaseId": KBID,
                    "dataSourceId": DSID,
                    "name": "docs",
                    "status": "AVAILABLE",
                    "updatedAt": NOW,
                }
            ]
        },
        {"knowledgeBaseId": KBID},
    )
    stub.add_response("get_data_source", source(), {"knowledgeBaseId": KBID, "dataSourceId": DSID})
    with stub:
        text = knowledge_base.ensure_knowledge_base(
            project=PROJECT, role=ROLE, index=INDEX, docs=DOCS, region="us-west-2"
        )
    assert json.loads(text)["id"] == KBID
    out = capsys.readouterr().out
    assert f"knowledge base {NAME} ({KBID}): unchanged" in out
    assert f"data source docs ({DSID}): unchanged" in out
