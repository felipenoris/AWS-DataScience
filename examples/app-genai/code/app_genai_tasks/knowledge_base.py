"""The `knowledge_base` task of app-genai-triage: the application's knowledge base over the
documents the bundle carries in `docs/`, and its data source, found by their names or created (the
infrastructure repository's Stage 17 step 10.7).

The knowledge base is `app-genai-<project id>`, found by its name in ListKnowledgeBases. Where
there is none, the task creates it with the project's tag and waits for ACTIVE: a vector knowledge
base whose service role is KB_ROLE_ARN and whose store is the S3 Vectors index VECTOR_INDEX_ARN,
both kept by the infrastructure repository's Terraform, and whose embeddings model is Titan Text
Embeddings V2 at the index's 1,024 float32 dimensions, in the index's Region. Its data source is
`docs`, the stage's `app-genai/docs/` under the project's shared prefix, cut into chunks of
MAX_TOKENS tokens that overlap by OVERLAP_PERCENTAGE %, and created where the knowledge base has
none of the name.

A knowledge base or a data source found with another role, store, model or location fails the task,
naming each field: the task updates neither, since a knowledge base's store cannot change and the
project role holds no update or delete. Someone deletes it by hand, and the next run creates it.

The task runs as the project role through the `bedrock-agent` endpoint. It returns the knowledge
base, its data source and the documents' URI as JSON text, the XCom `sync` reads.
"""

from __future__ import annotations

import json
import re
import time

from .common import split_uri

NAME_PREFIX = "app-genai-"
NAME_PATTERN = re.compile(r"([0-9a-zA-Z][_-]?){1,100}")
DATA_SOURCE = "docs"
PROJECT_TAG = "AmazonDataZoneProject"
DESCRIPTION = (
    "The knowledge base of the application app-genai over the support policies its bundle carries "
    "in docs/. A workflow task keeps it."
)
# The model and the vectors the index was created for (the infrastructure repository's genai.tf):
# Titan Text Embeddings V2, 1,024 float32 dimensions. The boundary admits this model's invoke to
# the knowledge base's service role alone.
EMBEDDINGS_MODEL = "amazon.titan-embed-text-v2:0"
DIMENSIONS = 1024
DATA_TYPE = "FLOAT32"
MAX_TOKENS = 300
OVERLAP_PERCENTAGE = 20
ROLE_ARN = re.compile(r"arn:(aws[a-z-]*):iam::(\d{12}):role/[\w+=,.@/-]+")
INDEX_ARN = re.compile(
    r"arn:(aws[a-z-]*):s3vectors:([a-z0-9-]+):(\d{12}):"
    r"bucket/([a-z0-9-]{3,63})/index/([a-z0-9.-]{3,63})"
)
# The statuses a knowledge base passes through before ACTIVE.
PENDING = ("CREATING", "UPDATING")
READY_TIMEOUT = 300
POLL_SECONDS = 5


def knowledge_base_name(project: str) -> str:
    """`app-genai-<project id>`, within the alphabet and the length of a knowledge base's name."""
    project = str(project).strip()
    name = NAME_PREFIX + project
    if not project or not NAME_PATTERN.fullmatch(name):
        raise ValueError(f"no knowledge base name from the project id {project!r}")
    return name


def store(role: str, index: str, docs: str) -> dict:
    """What the knowledge base and its data source are made of, from the stage's variables and the
    documents' URI: the role, the index, the embeddings model in the index's Region, the documents'
    bucket and prefix. An empty or malformed value fails, naming its variable."""
    role, index = str(role).strip(), str(index).strip()
    if not ROLE_ARN.fullmatch(role):
        raise RuntimeError(f"KB_ROLE_ARN is no IAM role ARN: {role!r}")
    matched = INDEX_ARN.fullmatch(index)
    if not matched:
        raise RuntimeError(f"VECTOR_INDEX_ARN is no S3 Vectors index ARN: {index!r}")
    partition, region = matched.group(1), matched.group(2)
    bucket, prefix = split_uri(str(docs).strip())
    if not prefix.endswith("/"):
        raise ValueError(f"the documents' URI is no folder: {docs}")
    return {
        "role": role,
        "index": index,
        "embeddings_model": (
            f"arn:{partition}:bedrock:{region}::foundation-model/{EMBEDDINGS_MODEL}"
        ),
        "bucket": f"arn:{partition}:s3:::{bucket}",
        "prefix": prefix,
    }


def find_knowledge_base(agent, name: str) -> dict | None:
    """The summary of the account's knowledge base named `name`, None where there is none; two of
    the name fail."""
    found = []
    for page in agent.get_paginator("list_knowledge_bases").paginate():
        found.extend(
            item for item in page.get("knowledgeBaseSummaries", []) if item["name"] == name
        )
    if len(found) > 1:
        raise RuntimeError(
            f"{len(found)} knowledge bases named {name} in the account, one expected"
        )
    return found[0] if found else None


def find_data_source(agent, knowledge_base_id: str, name: str) -> dict | None:
    """The summary of the knowledge base's data source named `name`, None where there is none."""
    found = []
    for page in agent.get_paginator("list_data_sources").paginate(
        knowledgeBaseId=knowledge_base_id
    ):
        found.extend(item for item in page.get("dataSourceSummaries", []) if item["name"] == name)
    if len(found) > 1:
        raise RuntimeError(
            f"{len(found)} data sources named {name} in knowledge base {knowledge_base_id}"
        )
    return found[0] if found else None


def wait_active(
    agent, knowledge_base_id: str, timeout: int = READY_TIMEOUT, sleep=time.sleep
) -> dict:
    """GetKnowledgeBase until it reads ACTIVE; FAILED, any other status and `timeout` seconds
    fail."""
    waited = 0
    while True:
        got = agent.get_knowledge_base(knowledgeBaseId=knowledge_base_id)["knowledgeBase"]
        status = got["status"]
        if status == "ACTIVE":
            return got
        if status not in PENDING:
            reasons = "; ".join(got.get("failureReasons") or []) or "no reason given"
            raise RuntimeError(f"knowledge base {knowledge_base_id} is {status}: {reasons}")
        if waited >= timeout:
            raise RuntimeError(
                f"knowledge base {knowledge_base_id} still {status} after {timeout} s"
            )
        sleep(POLL_SECONDS)
        waited += POLL_SECONDS


def stored_index(storage: dict) -> str:
    """The index a knowledge base's store names: its ARN, or its bucket's ARN and its name."""
    vectors = storage.get("s3VectorsConfiguration") or {}
    if vectors.get("indexArn"):
        return vectors["indexArn"]
    if vectors.get("vectorBucketArn") and vectors.get("indexName"):
        return f"{vectors['vectorBucketArn']}/index/{vectors['indexName']}"
    return ""


def knowledge_base_differences(got: dict, wanted: dict) -> list[str]:
    """The fields in which a knowledge base GetKnowledgeBase returned differs from `wanted`."""
    vector = (got.get("knowledgeBaseConfiguration") or {}).get(
        "vectorKnowledgeBaseConfiguration"
    ) or {}
    embedding = (vector.get("embeddingModelConfiguration") or {}).get(
        "bedrockEmbeddingModelConfiguration"
    ) or {}
    storage = got.get("storageConfiguration") or {}
    found = {
        "roleArn": got.get("roleArn"),
        "embeddingModelArn": vector.get("embeddingModelArn"),
        "dimensions": embedding.get("dimensions"),
        "storageConfiguration.type": storage.get("type"),
        "indexArn": stored_index(storage),
    }
    expected = {
        "roleArn": wanted["role"],
        "embeddingModelArn": wanted["embeddings_model"],
        "dimensions": DIMENSIONS,
        "storageConfiguration.type": "S3_VECTORS",
        "indexArn": wanted["index"],
    }
    return [field for field, value in expected.items() if found[field] != value]


def data_source_differences(got: dict, wanted: dict) -> list[str]:
    """The fields in which a data source GetDataSource returned differs from `wanted`."""
    configuration = got.get("dataSourceConfiguration") or {}
    s3 = configuration.get("s3Configuration") or {}
    found = {
        "type": configuration.get("type"),
        "bucketArn": s3.get("bucketArn"),
        "inclusionPrefixes": list(s3.get("inclusionPrefixes") or []),
    }
    expected = {
        "type": "S3",
        "bucketArn": wanted["bucket"],
        "inclusionPrefixes": [wanted["prefix"]],
    }
    return [field for field, value in expected.items() if found[field] != value]


def create_knowledge_base(agent, name: str, project: str, wanted: dict) -> str:
    """CreateKnowledgeBase with the store, the model and the project's tag; the new id."""
    created = agent.create_knowledge_base(
        name=name,
        description=DESCRIPTION,
        roleArn=wanted["role"],
        knowledgeBaseConfiguration={
            "type": "VECTOR",
            "vectorKnowledgeBaseConfiguration": {
                "embeddingModelArn": wanted["embeddings_model"],
                "embeddingModelConfiguration": {
                    "bedrockEmbeddingModelConfiguration": {
                        "dimensions": DIMENSIONS,
                        "embeddingDataType": DATA_TYPE,
                    }
                },
            },
        },
        storageConfiguration={
            "type": "S3_VECTORS",
            "s3VectorsConfiguration": {"indexArn": wanted["index"]},
        },
        tags={PROJECT_TAG: str(project).strip()},
    )
    return created["knowledgeBase"]["knowledgeBaseId"]


def create_data_source(agent, knowledge_base_id: str, wanted: dict) -> str:
    """CreateDataSource over the documents' prefix, fixed-size chunks; the new id. Deleting the
    data source deletes its vectors."""
    created = agent.create_data_source(
        knowledgeBaseId=knowledge_base_id,
        name=DATA_SOURCE,
        dataSourceConfiguration={
            "type": "S3",
            "s3Configuration": {
                "bucketArn": wanted["bucket"],
                "inclusionPrefixes": [wanted["prefix"]],
            },
        },
        vectorIngestionConfiguration={
            "chunkingConfiguration": {
                "chunkingStrategy": "FIXED_SIZE",
                "fixedSizeChunkingConfiguration": {
                    "maxTokens": MAX_TOKENS,
                    "overlapPercentage": OVERLAP_PERCENTAGE,
                },
            }
        },
        dataDeletionPolicy="DELETE",
    )
    return created["dataSource"]["dataSourceId"]


def keep_knowledge_base(
    agent,
    project: str,
    role: str,
    index: str,
    docs: str,
    timeout: int = READY_TIMEOUT,
    sleep=time.sleep,
) -> dict:
    """The application's knowledge base and its data source, found as `wanted` describes them or
    created."""
    wanted = store(role, index, docs)
    name = knowledge_base_name(project)
    found = find_knowledge_base(agent, name)
    if found is None:
        knowledge_base_id = create_knowledge_base(agent, name, project, wanted)
        change = "created"
    else:
        knowledge_base_id = found["knowledgeBaseId"]
        change = "unchanged"
    got = wait_active(agent, knowledge_base_id, timeout=timeout, sleep=sleep)
    differences = knowledge_base_differences(got, wanted)
    if differences:
        raise RuntimeError(
            f"knowledge base {name} ({knowledge_base_id}) differs in {', '.join(differences)}: "
            "the task updates no knowledge base; delete it, and the next run creates it"
        )

    source = find_data_source(agent, knowledge_base_id, DATA_SOURCE)
    if source is None:
        data_source_id = create_data_source(agent, knowledge_base_id, wanted)
        source_change = "created"
    else:
        data_source_id = source["dataSourceId"]
        source_change = "unchanged"
    got_source = agent.get_data_source(
        knowledgeBaseId=knowledge_base_id, dataSourceId=data_source_id
    )["dataSource"]
    if got_source["status"] != "AVAILABLE":
        raise RuntimeError(
            f"data source {DATA_SOURCE} ({data_source_id}) is {got_source['status']}"
        )
    differences = data_source_differences(got_source, wanted)
    if differences:
        raise RuntimeError(
            f"data source {DATA_SOURCE} ({data_source_id}) of knowledge base {name} differs in "
            f"{', '.join(differences)}: the task updates no data source; delete it, and the next "
            "run creates it"
        )
    return {
        "name": name,
        "id": knowledge_base_id,
        "arn": got["knowledgeBaseArn"],
        "change": change,
        "role": wanted["role"],
        "index": wanted["index"],
        "embeddings_model": wanted["embeddings_model"],
        "data_source": {"name": DATA_SOURCE, "id": data_source_id, "change": source_change},
        "docs": docs,
    }


def ensure_knowledge_base(
    project: str, role: str, index: str, docs: str, region: str = "", **context
) -> str:
    """The task: the knowledge base and its data source kept, their ids returned as JSON text."""
    import boto3

    agent = boto3.client("bedrock-agent", region_name=region or None)
    kept = keep_knowledge_base(agent, project, role, index, docs)
    print(
        f"knowledge base {kept['name']} ({kept['id']}): {kept['change']}; data source "
        f"{kept['data_source']['name']} ({kept['data_source']['id']}): "
        f"{kept['data_source']['change']}; index {kept['index']}"
    )
    return json.dumps(kept, indent=2, sort_keys=True) + "\n"
