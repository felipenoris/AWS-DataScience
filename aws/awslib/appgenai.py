"""app-genai in a deployment target: the names <env>/studio/genai.tf gives the account's Bedrock
objects and those the application gives its own, the project boundary's Bedrock exception (Stage
17 decision 22 (a), TM-36), and the hash the application's guardrail task publishes a version under.

./aws/deploytargets.py DT-14 judges the boundary's statements with exception_verdicts(), and
./aws/orchestration.py OR-11 reads the account's objects by the names below. The statements are
terraform-modules/sagemaker-prereqs/boundary.tf's, written where the caller sets
var.bedrock_exception: both targets set it, with its knowledge base half since
sagemaker-prereqs-v0.18.0 (Stage 17 step 10.7, both studio/ slices applied 2026-12-04). The ARNs a
service mints, the profile's and the account guardrail's, are the caller's reading; where one is
missing, its statement is matched by the ARN's shape and the set's verdict is a note.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re

# Decision 23 (a)'s model and decision 25's embeddings model, each served in the target's Region.
MODEL = "amazon.nova-lite-v1:0"
EMBEDDINGS_MODEL = "amazon.titan-embed-text-v2:0"

CEILING_SID = "CeilingIsEverythingTheIdentityPolicyGrants"
MODEL_CALL_SID = "AllowTheApplicationsModelUnderAPublishedGuardrail"
DENY_SID = "DenyWritingTheAccountsGuardrail"

# The exception's statements, by the set of calls each admits; the knowledge base set is step
# 10.7's. The ceiling's NotAction is read apart.
SETS = (
    ("the model call under a published guardrail", (MODEL_CALL_SID,)),
    (
        "the guardrail calls",
        (
            "AllowApplyingTheAccountsGuardrails",
            "AllowListingAndCreatingAGuardrail",
            "AllowKeepingAGuardrailOfTheAccount",
        ),
    ),
    ("the deny over the account's guardrail", (DENY_SID,)),
    (
        "the knowledge base calls",
        (
            "AllowCreatingAndListingAKnowledgeBase",
            "AllowKeepingAKnowledgeBaseOfTheAccount",
            "AllowTheKnowledgeBasesEmbeddingsModel",
        ),
    ),
)
EXCEPTION_SIDS = tuple(sid for _name, sids in SETS for sid in sids)

# The application's names in a deployment project (examples/app-genai/): the guardrail its guardrail
# task keeps, app-genai-<project id>, and the two tags the task writes after a publish; under the
# project's shared prefix, the reports each workflow writes and the task archive the deploy writes,
# with the definition inside it.
GUARDRAIL_PREFIX = "app-genai-"
HASH_TAG = "awsds:definition-sha256"
VERSION_TAG = "awsds:definition-version"
OUTBOX = "app-genai/outbox/"
TRIAGE_REPORT = ("triage-report.json", "app-genai-triage")
PROBE_REPORT = ("probe-report.json", "app-genai-probe")
CODE_PREFIX = "app-genai/code/"
ARCHIVE_NAME = "app-genai.zip"
ARCHIVE_DEFINITION = "guardrail/definition.json"
CHECKOUT_DEFINITION = "examples/app-genai/guardrail/definition.json"


def guardrail_name(project: str) -> str:
    """The application's guardrail in a project, by the project's id."""
    return f"{GUARDRAIL_PREFIX}{project}"


def profile_name(env: str) -> str:
    """The application inference profile app-genai's MODEL_ID names."""
    return f"awsds-{env}-app-genai"


def account_guardrail_name(env: str) -> str:
    """The guardrail the account-level configuration enforces (decision 27 (a))."""
    return f"awsds-{env}-account-guardrail"


def kb_role_name(env: str) -> str:
    """The knowledge base's service role, the one principal the embeddings statement admits."""
    return f"awsds-{env}-app-genai-kb"


def model_arn(model: str, region: str) -> str:
    """A foundation model's ARN, which carries no account."""
    return f"arn:aws:bedrock:{region}::foundation-model/{model}"


def definition_hash(definition: dict) -> str:
    """The SHA-256 the guardrail task publishes a version under: the definition's JSON with sorted
    keys and no spaces, as UTF-8 (examples/app-genai/code/app_genai_tasks/guardrail.py)."""
    text = json.dumps(definition, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _as_list(value) -> list:
    if value is None:
        return []
    return [value] if isinstance(value, str) else list(value)


def _conditions(statement: dict) -> dict:
    """A statement's Condition with each value as a sorted list."""
    return {
        op: {key: sorted(_as_list(values)) for key, values in (block or {}).items()}
        for op, block in (statement.get("Condition") or {}).items()
    }


def _expected(region: str, account: str, env: str, profile_arn, guardrail_arn) -> dict:
    """Sid -> (effect, actions, resources, conditions), as boundary.tf writes the exception. A
    resource whose ARN the caller did not read is a regular expression of its shape."""
    guardrails = f"arn:aws:bedrock:{region}:{account}:guardrail/*"
    knowledge_bases = f"arn:aws:bedrock:{region}:{account}:knowledge-base/*"
    kb_role = f"arn:aws:iam::{account}:role/{kb_role_name(env)}"
    own = f"arn:aws:bedrock:{re.escape(region)}:{re.escape(account)}:"
    profile = profile_arn or re.compile(own + r"application-inference-profile/[a-z0-9]+")
    guardrail = guardrail_arn or re.compile(own + r"guardrail/[a-z0-9]+")
    versions = (
        f"{guardrail_arn}:*" if guardrail_arn else re.compile(own + r"guardrail/[a-z0-9]+:\*")
    )
    return {
        MODEL_CALL_SID: (
            "Allow",
            ("bedrock:InvokeModel",),
            (profile, model_arn(MODEL, region)),
            {"ArnLike": {"bedrock:GuardrailIdentifier": [f"{guardrails}:*"]}},
        ),
        "AllowApplyingTheAccountsGuardrails": (
            "Allow",
            ("bedrock:ApplyGuardrail",),
            (guardrails,),
            {},
        ),
        "AllowListingAndCreatingAGuardrail": (
            "Allow",
            ("bedrock:CreateGuardrail", "bedrock:ListGuardrails"),
            ("*",),
            {},
        ),
        "AllowKeepingAGuardrailOfTheAccount": (
            "Allow",
            (
                "bedrock:CreateGuardrailVersion",
                "bedrock:GetGuardrail",
                "bedrock:ListTagsForResource",
                "bedrock:TagResource",
                "bedrock:UpdateGuardrail",
            ),
            (guardrails, f"{guardrails}:*"),
            {},
        ),
        DENY_SID: (
            "Deny",
            ("bedrock:CreateGuardrailVersion", "bedrock:TagResource", "bedrock:UpdateGuardrail"),
            (guardrail, versions),
            {},
        ),
        "AllowCreatingAndListingAKnowledgeBase": (
            "Allow",
            (
                "bedrock:AssociateThirdPartyKnowledgeBase",
                "bedrock:CreateKnowledgeBase",
                "bedrock:ListKnowledgeBases",
            ),
            ("*",),
            {},
        ),
        "AllowKeepingAKnowledgeBaseOfTheAccount": (
            "Allow",
            (
                "bedrock:CreateDataSource",
                "bedrock:GetDataSource",
                "bedrock:GetIngestionJob",
                "bedrock:GetKnowledgeBase",
                "bedrock:ListDataSources",
                "bedrock:Retrieve",
                "bedrock:StartIngestionJob",
                "bedrock:TagResource",
            ),
            (knowledge_bases,),
            {},
        ),
        "AllowTheKnowledgeBasesEmbeddingsModel": (
            "Allow",
            ("bedrock:InvokeModel",),
            (model_arn(EMBEDDINGS_MODEL, region),),
            {"ArnEquals": {"aws:PrincipalArn": [kb_role]}},
        ),
    }


def _resource_problems(actual: list, expected: tuple) -> list:
    """What keeps a statement's resources from being exactly the expected ones. An expected entry
    that is a pattern matches one ARN of its shape."""
    left = list(actual)
    problems = []
    for want in expected:
        if isinstance(want, str):
            hit = want if want in left else None
        else:
            hit = next((arn for arn in left if want.fullmatch(arn)), None)
        if hit is None:
            shown = want if isinstance(want, str) else f"an ARN like {want.pattern}"
            problems.append(f"lacks the resource {shown}")
        else:
            left.remove(hit)
    return problems + [f"names the resource {extra} besides" for extra in left]


def statement_problems(statement: dict | None, expected: tuple) -> list:
    """What keeps one statement from being boundary.tf's; empty when it is."""
    if statement is None:
        return ["absent"]
    effect, actions, resources, conditions = expected
    problems = []
    if statement.get("Effect") != effect:
        problems.append(f"Effect {statement.get('Effect')}, not {effect}")
    for element in ("NotAction", "NotResource"):
        if element in statement:
            problems.append(f"carries {element}")
    # IAM matches an action's name in any case.
    got = {a.lower(): a for a in _as_list(statement.get("Action"))}
    want = {a.lower(): a for a in actions}
    if got.keys() - want.keys():
        problems.append(
            f"names {', '.join(got[a] for a in sorted(got.keys() - want.keys()))} besides"
        )
    if want.keys() - got.keys():
        problems.append(f"lacks {', '.join(want[a] for a in sorted(want.keys() - got.keys()))}")
    problems += _resource_problems(_as_list(statement.get("Resource")), resources)
    if _conditions(statement) != conditions:
        problems.append(
            f"condition {json.dumps(_conditions(statement), sort_keys=True)}, not "
            f"{json.dumps(conditions, sort_keys=True)}"
        )
    return problems


def _may_match_bedrock(pattern: str) -> bool:
    """Whether an Action pattern can name a bedrock: action. A pattern with no colon is judged by
    its text before the first wildcard."""
    p = pattern.lower()
    if ":" in p:
        return fnmatch.fnmatchcase("bedrock", p.split(":", 1)[0])
    prefix = re.split(r"[*?\[]", p, maxsplit=1)[0]
    return "bedrock:".startswith(prefix) or prefix.startswith("bedrock:")


def _covers_all_bedrock(pattern: str) -> bool:
    """Whether a NotAction pattern leaves out every bedrock: action: *, a prefix of bedrock:*
    ending in *, or a service half matching bedrock with * as the action half (*:*, bedrock:*)."""
    p = pattern.lower()
    if p == "*":
        return True
    if ":" in p:
        service, action = p.split(":", 1)
        return action == "*" and fnmatch.fnmatchcase("bedrock", service)
    return p.endswith("*") and "bedrock:".startswith(p[:-1])


def other_bedrock_allows(statements: list) -> list:
    """Every Allow statement outside the ceiling and the exception that can allow a bedrock:
    action, as `Sid: what it names`."""
    found = []
    for st in statements:
        sid = st.get("Sid") or "(no Sid)"
        if st.get("Effect") != "Allow" or sid in (CEILING_SID, *EXCEPTION_SIDS):
            continue
        if "NotAction" in st:
            patterns = _as_list(st["NotAction"])
            if not any(_covers_all_bedrock(p) for p in patterns):
                found.append(f"{sid}: NotAction {', '.join(patterns)}")
        else:
            hits = [a for a in _as_list(st.get("Action")) if _may_match_bedrock(a)]
            if hits:
                found.append(f"{sid}: {', '.join(hits)}")
    return found


def _ceiling_line(ceiling: dict | None, present: list) -> tuple:
    """The ceiling's line: bedrock:* outside its allow, as (verb, subject, detail)."""
    if ceiling is None:
        return (
            "fail",
            "the ceiling",
            f"no {CEILING_SID}: the boundary's allow is gone or renamed.",
        )
    not_actions = _as_list(ceiling.get("NotAction"))
    if ceiling.get("Effect") == "Allow" and "bedrock:*" in {a.lower() for a in not_actions}:
        return ("ok", "the ceiling", f"NotAction {', '.join(not_actions)}")
    if not_actions:
        held = f"NotAction {', '.join(not_actions)} leaves bedrock:* inside the ceiling"
    else:
        actions = ", ".join(_as_list(ceiling.get("Action"))) or "none"
        held = f"Action {actions}: bedrock:* is inside the ceiling"
    beside = "beside the exception's statements" if present else "and no statement of the exception"
    return (
        "fail",
        "the ceiling",
        f"{held}, {beside}: AWS's policies on a project role then reach every Bedrock call they "
        "grant (TM-30), the exception applied on 2026-11-23 undone (TM-36).",
    )


def exception_verdicts(
    statements: list,
    region: str,
    account: str,
    env: str,
    profile_arn: str | None,
    guardrail_arn: str | None,
) -> list:
    """DT-14's lines for one target's boundary, as (verb, subject, detail), the verb ok, note or
    fail: the ceiling leaves bedrock:* out, each set of the exception's statements is boundary.tf's
    with its resources and conditions, and no other statement allows a Bedrock action. An ARN passed
    as None was not read, and a set that matches only by that ARN's shape is a note. A boundary with
    bedrock:* inside its ceiling and no statement of the exception is one line."""
    by_sid = {st.get("Sid", ""): st for st in statements}
    present = [sid for sid in EXCEPTION_SIDS if sid in by_sid]
    ceiling = _ceiling_line(by_sid.get(CEILING_SID), present)
    lines = [ceiling]
    if ceiling[0] == "fail" and not present:
        return lines
    expected = _expected(region, account, env, profile_arn, guardrail_arn)
    shape_only = {
        MODEL_CALL_SID: [] if profile_arn else [f"{profile_name(env)}'s ARN"],
        DENY_SID: [] if guardrail_arn else [f"{account_guardrail_name(env)}'s ARN"],
    }
    for name, sids in SETS:
        problems = [
            f"{sid} {problem}"
            for sid in sids
            for problem in statement_problems(by_sid.get(sid), expected[sid])
        ]
        unread = [what for sid in sids for what in shape_only.get(sid, [])]
        if problems:
            lines.append(("fail", name, "; ".join(problems) + " (boundary.tf, TM-36)."))
        elif unread:
            lines.append(
                (
                    "note",
                    name,
                    f"{', '.join(sids)} as boundary.tf writes them, matched by the shape of "
                    f"{' and '.join(unread)}, which went unread.",
                )
            )
        else:
            lines.append(("ok", name, ", ".join(sids)))
    others = other_bedrock_allows(statements)
    if others:
        lines.append(
            (
                "fail",
                "no other Bedrock allow",
                f"{'; '.join(others)} - a Bedrock call beyond the exception's statements (TM-36).",
            )
        )
    else:
        lines.append(("ok", "no other Bedrock allow", "none beside the ceiling and the exception"))
    return lines
