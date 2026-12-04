"""The `triage` task of app-genai-triage: each message of the sample sent to the model under the
application's guardrail, with the passages of the knowledge base its query retrieves.

For each message, as the project role:

1. ApplyGuardrail, through the `bedrock-runtime` endpoint, assesses the message as an input with the
   version of the application's guardrail the `guardrail` task returned. The query is the message as
   the guardrail leaves it for a model: masked where it masks, and none where it blocks, so a value
   the guardrail masks reaches no model, the embeddings model included.
2. Retrieve, through the `bedrock-agent-runtime` endpoint, asks the knowledge base the `sync` task
   returned for the PASSAGES passages nearest the query. Bedrock computes the query's vector as the
   knowledge base's service role.
3. Converse, through `bedrock-runtime`: the archive's `prompts/triage.md` as the system prompt; the
   passages, where there are any, as a text block; and the message as a `guardContent` block, the
   one the guardrail assesses (once a request holds one, the guardrail evaluates only the
   `guardContent` blocks, so neither the instructions nor the store's own passages are assessed);
   `temperature` 0, a bound on the output tokens, and `guardrailConfig` naming the version, with the
   trace on. The model is MODEL_ID, the application inference profile of the stage. The task never
   calls RetrieveAndGenerate.

The task writes `answers.jsonl` under a folder of the run, one line per message: the answer, the
stop reason, the token counts, the latency, what each guardrail did, from the trace without the
values a policy matched and without the model's output, which the trace returns unmasked, and the
retrieval: what the guardrail did to the query and the documents of the passages with their
scores, never a passage's text. It returns the totals as JSON text, the XCom `check` reads, and
prints counts alone: the workflow's log group never holds a message, a passage or an answer.
"""

from __future__ import annotations

import json
import time
from xml.sax.saxutils import quoteattr

from .common import actions, assessments, blocked, bundled, decode, read_jsonl, write_text

PROMPT = "prompts/triage.md"
MAX_TOKENS = 200
TEMPERATURE = 0
PASSAGES = 3


def query(runtime, text: str, guardrail: dict) -> tuple[str | None, list]:
    """The text Retrieve is asked with, and what the application's guardrail did to the message:
    the message where the guardrail let it through unchanged, the masked text where it masked,
    None where it blocked."""
    response = runtime.apply_guardrail(
        guardrailIdentifier=guardrail["arn"],
        guardrailVersion=str(guardrail["version"]),
        source="INPUT",
        content=[{"text": {"text": text}}],
    )
    acted = [
        triple for assessment in response.get("assessments") or [] for triple in actions(assessment)
    ]
    if any(action == "BLOCKED" for _, _, action in acted):
        return None, acted
    if response.get("action") == "GUARDRAIL_INTERVENED":
        masked = "".join(output.get("text", "") for output in response.get("outputs") or [])
        if not masked.strip():
            raise RuntimeError("the guardrail intervened and returned no text")
        return masked, acted
    return text, acted


def retrieve(agent_runtime, knowledge_base_id: str, text: str) -> list[dict]:
    """The knowledge base's PASSAGES passages nearest `text`: each one's document, by the name of
    its object, its score and its text."""
    response = agent_runtime.retrieve(
        knowledgeBaseId=knowledge_base_id,
        retrievalQuery={"text": text},
        retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": PASSAGES}},
    )
    passages = []
    for result in response.get("retrievalResults") or []:
        uri = ((result.get("location") or {}).get("s3Location") or {}).get("uri") or ""
        passages.append(
            {
                "document": uri.rsplit("/", 1)[-1],
                "score": round(float(result.get("score") or 0.0), 4),
                "text": (result.get("content") or {}).get("text") or "",
            }
        )
    return passages


def reference(passages: list[dict]) -> str:
    """The passages as the text block that precedes the message."""
    lines = ["<passages>"]
    for passage in passages:
        lines.append(f"<passage document={quoteattr(passage['document'])}>")
        lines.append(passage["text"].strip())
        lines.append("</passage>")
    lines.append("</passages>")
    return "\n".join(lines)


def converse_request(
    model: str, instructions: str, text: str, guardrail: dict, passages: list[dict] | None = None
) -> dict:
    """The Converse request for one message and its passages."""
    content = [{"text": reference(passages)}] if passages else []
    content.append({"guardContent": {"text": {"text": text}}})
    return {
        "modelId": model,
        "system": [{"text": instructions}],
        "messages": [{"role": "user", "content": content}],
        "inferenceConfig": {"maxTokens": MAX_TOKENS, "temperature": TEMPERATURE},
        "guardrailConfig": {
            "guardrailIdentifier": guardrail["arn"],
            "guardrailVersion": str(guardrail["version"]),
            "trace": "enabled",
        },
    }


def answer_record(message_id: str, response: dict, retrieval: dict) -> dict:
    """One line of `answers.jsonl`."""
    content = (response.get("output") or {}).get("message", {}).get("content") or []
    usage = response.get("usage") or {}
    guardrails = assessments((response.get("trace") or {}).get("guardrail") or {})
    return {
        "id": message_id,
        "answer": "".join(block.get("text", "") for block in content),
        "stop_reason": response.get("stopReason", ""),
        "input_tokens": int(usage.get("inputTokens", 0)),
        "output_tokens": int(usage.get("outputTokens", 0)),
        "latency_ms": int((response.get("metrics") or {}).get("latencyMs", 0)),
        "guardrails": guardrails,
        "blocked": blocked(guardrails),
        "retrieval": retrieval,
    }


def triage(
    runtime,
    agent_runtime,
    messages: list[dict],
    model: str,
    instructions: str,
    guardrail: dict,
    knowledge_base: dict,
) -> list:
    """Every message assessed, its passages retrieved and the message sent, in the sample's order;
    a request the service refuses fails the task with the message's id and the error, never the
    message's text."""
    from botocore.exceptions import ClientError

    records = []
    for number, message in enumerate(messages, start=1):
        message_id, text = str(message.get("id") or ""), message.get("text")
        if not message_id or not isinstance(text, str) or not text.strip():
            raise ValueError(f"message {number} of the sample has no id or no text")
        try:
            asked, acted = query(runtime, text, guardrail)
        except ClientError as exc:
            raise RuntimeError(f"ApplyGuardrail refused message {message_id}: {exc}") from exc
        passages = []
        if asked is not None:
            try:
                passages = retrieve(agent_runtime, knowledge_base["id"], asked)
            except ClientError as exc:
                raise RuntimeError(f"Retrieve refused message {message_id}: {exc}") from exc
        retrieval = {
            "query": "blocked" if asked is None else ("masked" if asked != text else "unchanged"),
            "actions": acted,
            "documents": [[passage["document"], passage["score"]] for passage in passages],
        }
        request = converse_request(model, instructions, text, guardrail, passages)
        try:
            response = runtime.converse(**request)
        except ClientError as exc:
            raise RuntimeError(f"Converse refused message {message_id}: {exc}") from exc
        records.append(answer_record(message_id, response, retrieval))
    return records


def triage_messages(
    guardrail: str,
    model: str,
    sample: str,
    work: str,
    knowledge_base: str,
    region: str = "",
    **context,
) -> str:
    """The task: the sample triaged, the answers written under `work`, the totals returned."""
    import boto3
    from botocore.config import Config

    kept = decode(guardrail, "the guardrail task's XCom")
    missing = [key for key in ("id", "arn", "version") if not kept.get(key)]
    if missing:
        raise RuntimeError(f"the guardrail task's XCom names no {', '.join(missing)}")
    store = decode(knowledge_base, "the sync task's XCom")
    if not store.get("id"):
        raise RuntimeError("the sync task's XCom names no knowledge base id")
    if not str(model).strip():
        raise RuntimeError("no model: the stage variable MODEL_ID is empty")
    retries = Config(retries={"mode": "standard", "max_attempts": 6})
    s3 = boto3.client("s3")
    runtime = boto3.client("bedrock-runtime", region_name=region or None, config=retries)
    agent_runtime = boto3.client(
        "bedrock-agent-runtime", region_name=region or None, config=retries
    )
    messages = read_jsonl(s3, sample)
    if not messages:
        raise RuntimeError(f"no message in {sample}")
    instructions = bundled(PROMPT).read_text(encoding="utf-8")
    records = triage(runtime, agent_runtime, messages, model, instructions, kept, store)

    run = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    answers = f"{work.rstrip('/')}/{run}/answers.jsonl"
    text = "".join(json.dumps(record, sort_keys=True) + "\n" for record in records)
    write_text(s3, answers, text, "application/x-ndjson")
    totals = {
        "answers": answers,
        "model": model,
        "guardrail": {key: kept.get(key) for key in ("id", "arn", "name", "version", "sha256")},
        "knowledge_base": {key: store.get(key) for key in ("id", "arn", "name")},
        "messages": len(records),
        "blocked": sum(1 for record in records if record["blocked"]),
        "with_passages": sum(1 for record in records if record["retrieval"]["documents"]),
        "input_tokens": sum(record["input_tokens"] for record in records),
        "output_tokens": sum(record["output_tokens"] for record in records),
    }
    print(
        f"{totals['messages']} message(s) sent under guardrail {kept['id']} version "
        f"{kept['version']}, {totals['blocked']} blocked; {totals['with_passages']} with passages "
        f"of knowledge base {store['id']}; {totals['input_tokens']} input and "
        f"{totals['output_tokens']} output token(s); the answers in {answers}"
    )
    return json.dumps(totals, indent=2, sort_keys=True) + "\n"
