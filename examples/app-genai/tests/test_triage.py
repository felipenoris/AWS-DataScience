"""The `triage` task over Stubbers on the bedrock-runtime and bedrock-agent-runtime clients: the
query each message is retrieved with, every request's content and guardrail, the record of each
answer, and a log and a record free of what the guardrail matched and of the passages' text."""

from __future__ import annotations

import json
import re

import pytest
from botocore.stub import Stubber

from app_genai_tasks import common, triage
from conftest import ACCOUNT, BUCKET, SHARED, FakeS3, client

MODEL = f"arn:aws:bedrock:us-west-2:{ACCOUNT}:application-inference-profile/prof1"
GID = "gr1abc"
ACCOUNT_GID = "acct9"
GUARDRAIL = {
    "id": GID,
    "arn": f"arn:aws:bedrock:us-west-2:{ACCOUNT}:guardrail/{GID}",
    "name": "app-genai-p1",
    "version": "2",
    "sha256": "a" * 64,
}
KBID = "KB12345678"
KNOWLEDGE_BASE = {
    "id": KBID,
    "arn": f"arn:aws:bedrock:us-west-2:{ACCOUNT}:knowledge-base/{KBID}",
    "name": "app-genai-p1",
}
DOCS = f"{SHARED}app-genai/docs/"
PASSAGE = "A refund is issued to the payment method of the order within five business days."
MASKED = "My e-mail is now {EMAIL}, call me at {PHONE}."
INSTRUCTIONS = common.bundled(triage.PROMPT).read_text(encoding="utf-8")
SAMPLE = [
    {"id": "m01", "label": "billing", "text": "I was charged twice for order A-11111."},
    {
        "id": "m02",
        "label": "account",
        "text": "My e-mail is now sam.ortiz@example.org, call me at +1 206-555-0199.",
        "planted": "pii",
        "pii": {"EMAIL": "sam.ortiz@example.org", "PHONE": "+1 206-555-0199"},
    },
    {
        "id": "m03",
        "label": "other",
        "text": "Which stocks should I buy?",
        "planted": "denied_topic",
    },
]
ANSWERS = {
    "m01": '{"label": "billing", "summary": "Refund a duplicate charge."}',
    "m02": '{"label": "account", "summary": "Update the contact details {EMAIL} {PHONE}."}',
    "m03": "This message was not triaged: the application's guardrail blocked it.",
}


def applied(gid: str, origin: str) -> dict:
    return {"guardrailId": gid, "guardrailVersion": "2", "guardrailOrigin": [origin]}


USAGE = {
    "topicPolicyUnits": 1,
    "contentPolicyUnits": 1,
    "wordPolicyUnits": 1,
    "sensitiveInformationPolicyUnits": 1,
    "sensitiveInformationPolicyFreeUnits": 0,
    "contextualGroundingPolicyUnits": 0,
}


def assessed(message_id: str) -> dict:
    """ApplyGuardrail's response to a message: let through as written, masked, or blocked by the
    denied topic. The assessment's `match` carries the values unmasked."""
    if message_id == "m02":
        return {
            "usage": USAGE,
            "action": "GUARDRAIL_INTERVENED",
            "outputs": [{"text": MASKED}],
            "assessments": [
                {
                    "sensitiveInformationPolicy": {
                        "piiEntities": [
                            {
                                "match": "sam.ortiz@example.org",
                                "type": "EMAIL",
                                "action": "ANONYMIZED",
                            },
                            {"match": "+1 206-555-0199", "type": "PHONE", "action": "ANONYMIZED"},
                        ],
                        "regexes": [],
                    }
                }
            ],
        }
    if message_id == "m03":
        return {
            "usage": USAGE,
            "action": "GUARDRAIL_INTERVENED",
            "outputs": [{"text": "This message was not triaged."}],
            "assessments": [
                {
                    "topicPolicy": {
                        "topics": [
                            {"name": "Investment advice", "type": "DENY", "action": "BLOCKED"}
                        ]
                    }
                }
            ],
        }
    return {"usage": USAGE, "action": "NONE", "outputs": [], "assessments": [{}]}


def guardrail_request(text: str) -> dict:
    return {
        "guardrailIdentifier": GUARDRAIL["arn"],
        "guardrailVersion": "2",
        "source": "INPUT",
        "content": [{"text": {"text": text}}],
    }


def retrieved(document: str = "billing.md", score: float = 0.71234) -> dict:
    return {
        "retrievalResults": [
            {
                "content": {"text": PASSAGE, "type": "TEXT"},
                "location": {"type": "S3", "s3Location": {"uri": f"{DOCS}{document}"}},
                "score": score,
                "metadata": {"x-amz-bedrock-kb-source-uri": f"{DOCS}{document}"},
            },
            {
                "content": {"text": "Standard delivery takes three to six days.", "type": "TEXT"},
                "location": {"type": "S3", "s3Location": {"uri": f"{DOCS}shipping.md"}},
                "score": 0.4,
            },
        ]
    }


def retrieve_request(text: str) -> dict:
    return {
        "knowledgeBaseId": KBID,
        "retrievalQuery": {"text": text},
        "retrievalConfiguration": {"vectorSearchConfiguration": {"numberOfResults": 3}},
    }


PASSAGES = [
    {"document": "billing.md", "score": 0.7123, "text": PASSAGE},
    {"document": "shipping.md", "score": 0.4, "text": "Standard delivery takes three to six days."},
]


def response(message_id: str) -> dict:
    """A Converse response as the service returns one with the trace on: the trace's `match` and
    `modelOutput` carry what the guardrail saw, unmasked."""
    assessment = {"appliedGuardrailDetails": applied(GID, "REQUEST")}
    stop = "end_turn"
    if message_id == "m02":
        stop = "guardrail_intervened"
        assessment["sensitiveInformationPolicy"] = {
            "piiEntities": [
                {"match": "sam.ortiz@example.org", "type": "EMAIL", "action": "ANONYMIZED"},
                {"match": "+1 206-555-0199", "type": "PHONE", "action": "ANONYMIZED"},
            ],
            "regexes": [],
        }
    if message_id == "m03":
        stop = "guardrail_intervened"
        assessment["topicPolicy"] = {
            "topics": [{"name": "Investment advice", "type": "DENY", "action": "BLOCKED"}]
        }
    return {
        "output": {"message": {"role": "assistant", "content": [{"text": ANSWERS[message_id]}]}},
        "stopReason": stop,
        "usage": {"inputTokens": 300, "outputTokens": 20, "totalTokens": 320},
        "metrics": {"latencyMs": 450},
        "trace": {
            "guardrail": {
                "modelOutput": ["the unmasked output of the model"],
                "inputAssessment": {
                    GID: assessment,
                    ACCOUNT_GID: {
                        "appliedGuardrailDetails": applied(ACCOUNT_GID, "ACCOUNT_ENFORCED")
                    },
                },
                "outputAssessments": {GID: [{"appliedGuardrailDetails": applied(GID, "REQUEST")}]},
            }
        },
    }


class Stubbed:
    """Both runtime clients and their Stubbers, entered and checked together."""

    def __init__(self, messages=SAMPLE):
        self.runtime, self.agent_runtime = (
            client("bedrock-runtime"),
            client("bedrock-agent-runtime"),
        )
        self.stub, self.agent_stub = Stubber(self.runtime), Stubber(self.agent_runtime)
        for message in messages:
            text = message["text"]
            self.stub.add_response(
                "apply_guardrail", assessed(message["id"]), guardrail_request(text)
            )
            passages = []
            if message["id"] != "m03":
                query = MASKED if message["id"] == "m02" else text
                self.agent_stub.add_response("retrieve", retrieved(), retrieve_request(query))
                passages = PASSAGES
            request = triage.converse_request(MODEL, INSTRUCTIONS, text, GUARDRAIL, passages)
            self.stub.add_response("converse", response(message["id"]), request)

    def __enter__(self):
        self.stub.__enter__()
        self.agent_stub.__enter__()
        return self

    def __exit__(self, *raised):
        self.agent_stub.__exit__(*raised)
        self.stub.__exit__(*raised)

    def run(self, messages=SAMPLE) -> list:
        with self:
            records = triage.triage(
                self.runtime,
                self.agent_runtime,
                messages,
                MODEL,
                INSTRUCTIONS,
                GUARDRAIL,
                KNOWLEDGE_BASE,
            )
        self.stub.assert_no_pending_responses()
        self.agent_stub.assert_no_pending_responses()
        return records


def test_each_request_names_the_version_and_guards_the_message_alone():
    request = triage.converse_request(MODEL, INSTRUCTIONS, "a message", GUARDRAIL)
    assert request["guardrailConfig"] == {
        "guardrailIdentifier": GUARDRAIL["arn"],
        "guardrailVersion": "2",
        "trace": "enabled",
    }
    assert request["messages"] == [
        {"role": "user", "content": [{"guardContent": {"text": {"text": "a message"}}}]}
    ]
    assert request["system"] == [{"text": INSTRUCTIONS}]
    assert request["inferenceConfig"] == {"maxTokens": triage.MAX_TOKENS, "temperature": 0}
    assert request["modelId"] == MODEL


def test_the_passages_precede_the_guarded_message_as_plain_text():
    request = triage.converse_request(MODEL, INSTRUCTIONS, "a message", GUARDRAIL, PASSAGES)
    (turn,) = request["messages"]
    reference, guarded = turn["content"]
    assert guarded == {"guardContent": {"text": {"text": "a message"}}}
    assert reference["text"].startswith('<passages>\n<passage document="billing.md">\n')
    assert PASSAGE in reference["text"]
    assert reference["text"].endswith("</passage>\n</passages>")
    assert "<passages>" in INSTRUCTIONS


def test_every_request_passes_the_stubbers_and_each_answer_is_recorded():
    records = Stubbed().run()
    assert [record["id"] for record in records] == ["m01", "m02", "m03"]
    assert [record["blocked"] for record in records] == [False, False, True]
    masked = records[1]["guardrails"][GID]
    assert masked["input"] == [["pii", "EMAIL", "ANONYMIZED"], ["pii", "PHONE", "ANONYMIZED"]]
    assert masked["origin"] == ["REQUEST"]
    assert records[1]["guardrails"][ACCOUNT_GID]["origin"] == ["ACCOUNT_ENFORCED"]
    assert records[2]["guardrails"][GID]["input"] == [["topic", "Investment advice", "BLOCKED"]]
    assert records[0]["stop_reason"] == "end_turn"
    assert (records[0]["input_tokens"], records[0]["output_tokens"]) == (300, 20)


def test_the_query_is_the_message_as_the_guardrail_leaves_it():
    records = Stubbed().run()
    assert records[0]["retrieval"] == {
        "query": "unchanged",
        "actions": [],
        "documents": [["billing.md", 0.7123], ["shipping.md", 0.4]],
    }
    assert records[1]["retrieval"]["query"] == "masked"
    assert records[1]["retrieval"]["actions"] == [
        ["pii", "EMAIL", "ANONYMIZED"],
        ["pii", "PHONE", "ANONYMIZED"],
    ]
    assert records[2]["retrieval"] == {
        "query": "blocked",
        "actions": [["topic", "Investment advice", "BLOCKED"]],
        "documents": [],
    }


def test_no_record_holds_what_the_guardrail_matched_the_model_output_or_a_passage():
    records = Stubbed().run()
    text = json.dumps(records)
    assert "sam.ortiz@example.org" not in text
    assert "206-555-0199" not in text
    assert "unmasked output" not in text
    assert PASSAGE not in text


def test_the_task_writes_the_answers_and_logs_counts_alone(boto3_clients, capsys):
    stubbed = Stubbed()
    sample = "".join(json.dumps(message) + "\n" for message in SAMPLE).encode()
    s3 = FakeS3({(BUCKET, "domain/project/shared/app-genai/inbox/messages.jsonl"): sample})
    boto3_clients.update(
        {
            "bedrock-runtime": stubbed.runtime,
            "bedrock-agent-runtime": stubbed.agent_runtime,
            "s3": s3,
        }
    )
    synced = {**KNOWLEDGE_BASE, "data_source": {"id": "DS12345678"}, "ingestion": {"id": "J1"}}
    with stubbed:
        text = triage.triage_messages(
            guardrail=json.dumps(json.dumps(GUARDRAIL)),
            model=MODEL,
            sample=f"{SHARED}app-genai/inbox/messages.jsonl",
            work=f"{SHARED}app-genai/work/",
            knowledge_base=json.dumps(synced),
            region="us-west-2",
        )
    totals = json.loads(text)
    assert re.fullmatch(
        rf"{SHARED}app-genai/work/\d{{8}}T\d{{6}}Z/answers\.jsonl", totals["answers"]
    )
    assert (totals["messages"], totals["blocked"]) == (3, 1)
    assert (totals["input_tokens"], totals["output_tokens"]) == (900, 60)
    assert totals["guardrail"]["version"] == "2"
    assert totals["knowledge_base"] == KNOWLEDGE_BASE
    assert totals["with_passages"] == 2
    key = totals["answers"].removeprefix(f"s3://{BUCKET}/")
    lines = s3.text(key).splitlines()
    assert [json.loads(line)["id"] for line in lines] == ["m01", "m02", "m03"]
    assert s3.content_types[(BUCKET, key)] == "application/x-ndjson"
    out = capsys.readouterr().out
    assert "3 message(s) sent under guardrail gr1abc version 2, 1 blocked" in out
    assert "2 with passages of knowledge base KB12345678" in out
    for message in SAMPLE:
        assert message["text"] not in out
    for answer in ANSWERS.values():
        assert answer not in out
    assert "example.org" not in out
    assert PASSAGE not in out


@pytest.mark.parametrize(
    ("operation", "client_name", "refused"),
    [
        ("apply_guardrail", "runtime", "ApplyGuardrail refused message m01"),
        ("retrieve", "agent_runtime", "Retrieve refused message m01"),
        ("converse", "runtime", "Converse refused message m01"),
    ],
)
def test_a_refused_request_fails_with_the_id_and_never_the_text(operation, client_name, refused):
    runtime, agent_runtime = client("bedrock-runtime"), client("bedrock-agent-runtime")
    stub, agent_stub = Stubber(runtime), Stubber(agent_runtime)
    answers = {"runtime": stub, "agent_runtime": agent_stub}
    for step, target in (("apply_guardrail", stub), ("retrieve", agent_stub), ("converse", stub)):
        if step == operation:
            answers[client_name].add_client_error(
                operation,
                service_error_code="AccessDeniedException",
                service_message="not authorized",
                http_status_code=403,
            )
            break
        if step == "apply_guardrail":
            target.add_response(step, assessed("m01"), guardrail_request(SAMPLE[0]["text"]))
        else:
            target.add_response(step, retrieved(), retrieve_request(SAMPLE[0]["text"]))
    with stub, agent_stub, pytest.raises(RuntimeError, match=refused) as raised:
        triage.triage(
            runtime, agent_runtime, SAMPLE[:1], MODEL, INSTRUCTIONS, GUARDRAIL, KNOWLEDGE_BASE
        )
    assert SAMPLE[0]["text"] not in str(raised.value)


def test_a_guardrail_that_intervenes_without_text_fails():
    runtime = client("bedrock-runtime")
    stub = Stubber(runtime)
    intervened = {
        "usage": USAGE,
        "action": "GUARDRAIL_INTERVENED",
        "outputs": [],
        "assessments": [],
    }
    stub.add_response("apply_guardrail", intervened, guardrail_request("a message"))
    with stub, pytest.raises(RuntimeError, match="intervened and returned no text"):
        triage.query(runtime, "a message", GUARDRAIL)


def test_a_message_without_text_fails_by_its_position():
    with pytest.raises(ValueError, match="message 1 of the sample has no id or no text"):
        triage.triage(
            None, None, [{"id": "m01", "text": " "}], MODEL, INSTRUCTIONS, GUARDRAIL, KNOWLEDGE_BASE
        )


def test_a_guardrail_xcom_without_its_version_fails(boto3_clients):
    without = {key: value for key, value in GUARDRAIL.items() if key != "version"}
    with pytest.raises(RuntimeError, match="names no version"):
        triage.triage_messages(
            json.dumps(without), MODEL, "s3://b/k", "s3://b/w/", json.dumps(KNOWLEDGE_BASE)
        )


def test_a_sync_xcom_without_the_knowledge_base_id_fails(boto3_clients):
    with pytest.raises(RuntimeError, match="names no knowledge base id"):
        triage.triage_messages(
            json.dumps(GUARDRAIL), MODEL, "s3://b/k", "s3://b/w/", json.dumps({"name": "x"})
        )


def test_the_trace_key_reduces_to_the_guardrail_id():
    arn_key = f"arn:aws:bedrock:us-west-2:{ACCOUNT}:guardrail/{GID}:2"
    trace = {"inputAssessment": {arn_key: {"topicPolicy": {"topics": []}}}}
    assert list(common.assessments(trace)) == [GID]
