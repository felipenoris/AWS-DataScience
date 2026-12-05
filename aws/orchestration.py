#!/usr/bin/env -S uv run --quiet
"""orchestration.py - Stage 10's evidence: the MWAA Serverless workflows in Staging and
Production, which the SMUS CI/CD CLI creates in each account's deployment project (Stage 19
decision 6 (b)), and D41's chain layer above them (OR-9): each workflow's execution role, the
project's (boundary, trust, the policies <env>/studio/ attaches), its NetworkConfiguration
(present, two AZs, no default route), its log group and retention (D28 item 5), its failure
rule, the model-approval rule, recent runs with their type, the absence of any provisioned MWAA
environment, the definitions, and the registry's register/approve record (Stage 17 decision
16 (b): a project role proposes, the deploy role approves). Stage 17's two applications in each
target: app-ml's scoring jobs, leftover models and endpoints, registry versions, deployed model
and chains (OR-10); app-genai's guardrails, the version its last report names against the
released definition, the account-level guardrail configuration, its inference profile, the
retention mode, its chains and its reports (OR-11).

needs:    a live SSO session:

              aws sso login --sso-session awsds

          and an AWS CLI that knows `bedrock list-enforced-guardrails-configuration` and
          `bedrock get-account-data-retention` (2.37.12 knows both). A CLI that does not
          fails those calls into section 16, and OR-11 says so.

run:      ./aws/orchestration.py                       # every awsds-* profile
          ./aws/orchestration.py awsds-infra-staging   # only the ones named
          python3 aws/orchestration.py -               # CloudShell, ambient credentials
writes:   aws/output/orchestration.txt   (untracked - see .gitignore)
reads:    mwaa-serverless:ListWorkflows, GetWorkflow, ListWorkflowVersions,
          ListWorkflowRuns, GetWorkflowRun; mwaa:ListEnvironments; ec2:DescribeSubnets,
          DescribeRouteTables; logs:DescribeLogGroups; events:ListRules; iam:GetRole,
          ListRoles, ListRolePolicies, GetRolePolicy, ListAttachedRolePolicies;
          scheduler:GetScheduleGroup, GetSchedule; states:ListStateMachines;
          datazone:ListDomains, ListEnvironmentBlueprintConfigurations,
          GetEnvironmentBlueprint (from each Sandbox); cloudtrail:LookupEvents;
          sagemaker:ListProcessingJobs, DescribeProcessingJob, ListTransformJobs,
          DescribeTransformJob, ListTrainingJobs, ListModels, ListEndpoints, ListTags,
          ListModelPackageGroups, ListModelPackages, DescribeModelPackage;
          iam:ListPolicies, GetPolicyVersion; ssm:GetParameter; s3:ListBucket, GetObject
          (the projects bucket); states:ListExecutions; bedrock:ListGuardrails, GetGuardrail,
          ListTagsForResource, ListEnforcedGuardrailsConfiguration, ListInferenceProfiles,
          GetAccountDataRetention; sts:GetCallerIdentity.
          It never creates, updates or deletes anything. An object it reads is copied to a
          temporary folder the run removes.
exits:    0 all checks passed | 1 a call failed | 2 a check FAILED
"""

# The subject spans accounts, so this script is multi-profile: an application is developed in a
# Sandbox project and the CLI deploys it into Staging's deployment project, then Production's, and
# the provisioned-MWAA reading (OR-6) is only meaningful measured in every account, since the
# OnDemand Workflows blueprint would create a fee-bearing environment in a member account.
# Section 1 prints the caller ARN of every profile.
#
# The contracts it reads, each named in the stage files so a rename fails loudly:
#   - every workflow in a deployment target is the CLI's, <application>_<project>_<workflow> with
#     each character outside [A-Za-z0-9_] an underscore, the project deploy-staging or
#     deploy-production (Stage 19 step 4.6); OR-1 fails on any other, release T's included
#   - no workflow carries a cron of its own: a chain's Scheduler schedule starts every production
#     workflow (Stage 10 decision 13), so OR-1 fails on one
#   - a workflow runs as its project's role, datazone_usr_role_<project id>_<environment id>, under
#     awsds-<env>-project-boundary and carrying the policies <env>/studio/ attaches (OR-3)
#   - its log group is the CLI's, /aws/mwaa-serverless/<domain id>-<project id>/<workflow>,
#     which the service creates with no retention; D28 item 5 asks one (SUP-254; OR-2)
#   - its definition is the CLI's upload under <domain id>/<project id>/shared/ in the account's
#     projects bucket, awsds-<env>-smus-projects (OR-5)
#   - its failure rule is awsds-<env>-wf-<application>-<workflow>-failed, matching its ARN up to the
#     service's suffix and naming the service's detail types, which carry the "MWAA Serverless "
#     prefix (Stage 10 step 3.1, terraform-modules/orchestration; OR-4)
#   - the approval rule is awsds-prod-model-approval (Stage 10 step 5.3)
#   - a registry version is proposed PendingManualApproval by a deployment project's role, a
#     task of the application's workflow, and approved by the target's deploy role alone,
#     awsds-deploy-staging or awsds-deploy-prod (Stage 17 decision 16 (b), <env>/studio/
#     workflows.tf's denies); awsds-deploy-prod registered app-etl's versions in
#     awsds-prod-model-app-etl until that shape retired (Stage 17 step 9.11)
#   - the chain layer carries awsds-<env>-chain-, the group awsds-<env>-chains and the roles
#     awsds-<env>-chain-exec and -chain-scheduler, which the module creates with no boundary and
#     no managed policy (OR-9)
#   - release T named its per-workflow roles awsds-<env>-wf-<application>-<workflow>; OR-3 fails on
#     one, since release T's orchestration/ slice holds nothing in either target
#   - each application's stage variables are /datascience/<env>/applications/<application>/
#     stage-variables, a JSON object scripts/deploy-application.py writes at each deploy
#   - app-ml names its jobs app-ml-prepare-<task>-<time> and app-ml-score-<time>, its models
#     app-ml-score-<project id> and app-ml-endpoint-<project id>; register proposes in
#     awsds-<env>-model-app-ml with sha256:<hash> in the description, the model data its copy under
#     <shared>app-ml/models/sha256/<hash>/, and a deploy writes the release's model under
#     <shared>app-ml/bundle/model/ (examples/app-ml/, OR-10)
#   - app-genai's guardrail is app-genai-<project id>, tagged by its task with the hash and the
#     version it published; the account's is awsds-<env>-account-guardrail, the profile
#     awsds-<env>-app-genai, the reports under <shared>app-genai/outbox/ and the task archive
#     <shared>app-genai/code/app-genai.zip (awslib/appgenai.py, OR-11)
#   - each application's chains are awsds-<env>-chain-<application>-<workflow>, as <env>/chains/
#     declares them (APP_CHAINS)
#
# What it cannot see, since an empty listing and a missing account look alike:
#   - Sandbox's workflows, which ./aws/sandbox-orchestration.py reads.
#   - The behavioural proofs (a chain's schedule firing unattended, the failure rules firing) are
#     the stage's own (Lesson 20).

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from awslib import appgenai, cmdline, context, profiles
from awslib.awscli import AwsCli, ErrorLog, head2
from awslib.report import Checks, Report, failed_calls_epilogue, note

OUT_NAME = "orchestration.txt"

# Where each half lives (D14, D17, D20, D35). The workflow is one design in two accounts; the
# env token is the one its resource names carry. Blueprint configurations are applied, and
# listed, from the member accounts: the domain account lists none (measured 2026-10-10).
ORCH_ENVS = (("staging", "awsds-infra-staging"), ("prod", "awsds-infra-prod"))
PROD_PROFILE = "awsds-infra-prod"
SANDBOX_PREFIX = "awsds-infra-sandbox-"

# The contracts (see header).
AUTO_LOG_PREFIX = "/aws/mwaa-serverless/"
APPROVAL_RULE = "awsds-prod-model-approval"
# The registry's writers (Stage 17 decision 16 (b)): each target's approver, its deploy role
# (<env>/sagemaker/registry.tf), and the group the retired shape registered in as Production's
# (Stage 17 step 9.11), whose events the 90-day lookup holds to 2027-01-23.
REGISTRY_APPROVERS = {"staging": "awsds-deploy-staging", "prod": "awsds-deploy-prod"}
RETIRED_REGISTRAR = "awsds-deploy-prod"
RETIRED_DEPLOY_ROLE_GROUP = "awsds-prod-model-app-etl"
PENDING = "PendingManualApproval"
# Each account's deployment project (Stage 19 step 4.6), whose name the CLI writes into each
# workflow's name, and the projects bucket the CLI uploads the definitions to (sagemaker-prereqs).
DEPLOY_PROJECTS = {"staging": "deploy-staging", "prod": "deploy-production"}
PROJECT_BUCKETS = {"staging": "awsds-staging-smus-projects", "prod": "awsds-prod-smus-projects"}
PROJECT_ROLE_PREFIX = "datazone_usr_role_"
# The policies <env>/studio/ attaches to the deployment project's role (workflows.tf,
# person-session.tf, notebook-run.tf, warehouse.tf, genai.tf). A workflow runs as that role.
PROJECT_ROLE_POLICIES = {
    "staging": (
        "awsds-staging-workflows",
        "awsds-staging-person-session-deny",
        "awsds-staging-notebook-run-deny",
        "awsds-staging-app-genai",
        "awsds-staging-app-genai-knowledge-base",
    ),
    "prod": (
        "awsds-prod-workflows",
        "awsds-prod-person-session-deny",
        "awsds-prod-notebook-run-deny",
        "awsds-prod-warehouse-load",
        "awsds-prod-app-genai",
        "awsds-prod-app-genai-knowledge-base",
    ),
}
WF_PRINCIPAL = "airflow-serverless.amazonaws.com"
# The service's events carry the "MWAA Serverless " prefix (the EventBridge reference page and an
# example event, read 2026-10-22); a failure rule must name both run-level failures (step 3.1).
WF_EVENT_SOURCE = "aws.airflow-serverless"
FAILURE_DETAIL_TYPES = (
    "MWAA Serverless Workflow Run Failed",
    "MWAA Serverless Workflow Run Timeout",
)
# The chain layer's roles and the service each one trusts alone (terraform-modules/orchestration).
CHAIN_ROLES = {
    "chain-exec": "states.amazonaws.com",
    "chain-scheduler": "scheduler.amazonaws.com",
}
# What a chain role never holds: the chains start and read workflows, and touch no job and no data.
CHAIN_FORBIDDEN = ("s3:", "glue:", "sagemaker:", "lakeformation:", "iam:passrole")
SLR_NAME = "AWSServiceRoleForAmazonMWAAServerless"
MIN_AZS = 2  # the private-routing shape's documented minimum (step 1.2)
VERSION_QUOTA = 50  # versions per workflow; no prune API is documented (risk 4)
VERSION_WARN = 40
LOOKUP_MAX = 50  # CloudTrail's largest lookup page: --max-results turns the CLI's paging off
RUNS_MAX = 10  # recent runs per workflow

# app-ml in the targets (Stage 17 step 9.9, OR-10): the names its workflows give the jobs and models
# they create (examples/app-ml/workflows/), the model a deploy writes under the project's shared
# prefix, the copies register serves a version from, and the group <env>/sagemaker/registry.tf
# declares. app-ml-train, the one workflow that trains, runs in the dev project alone (step 9.2).
APP_ML = "app-ml"
ML_JOBS = (("processing", "app-ml-prepare-"), ("transform", "app-ml-score-"))
ML_TRAIN_ONLY = "app-ml-prepare-train-"
ML_NAMES = (
    "app-ml-"  # its training jobs and models: app-ml-score-<project>, app-ml-endpoint-<project>
)
ML_BUNDLE = "app-ml/bundle/model/"
ML_COPIES = "app-ml/models/sha256/"
ML_HASH = re.compile(r"sha256:([0-9a-f]{64})")
# A model resolve created and cleanup has not deleted: younger, a run in progress or one that
# failed; older, a failed run no run has followed (9.9).
MODEL_MAX_AGE = timedelta(days=1)
JOBS_MAX = 20  # the newest jobs of each kind read
VERSIONS_MAX = 20  # the newest registry versions described
INSTANCE_CEILING_SID = "DenySageMakerInstanceCeiling"
PROJECT_TAG = "AmazonDataZoneProject"
SAGEMAKER_RUNNING = ("InProgress", "Stopping")
APP_GENAI = "app-genai"
# Each target's chains of the two applications, as <env>/chains/main.tf declares them: the probe is
# Staging's alone (Stage 17 step 10.5).
APP_CHAINS = {
    "staging": {APP_ML: ("register", "score", "endpoint"), APP_GENAI: ("triage", "probe")},
    "prod": {APP_ML: ("register", "score", "endpoint"), APP_GENAI: ("triage",)},
}
# The chains whose run serves the release's version, which resolve refuses until it is Approved
# (step 9.2): a failed execution of one is the gate holding while the version waits.
ML_SERVING = ("score", "endpoint")
CHAIN_RUNNING = ("RUNNING", "PENDING_REDRIVE")

# The fields of an EC2 route that name its target, in the order a default route is reported.
ROUTE_TARGETS = (
    "GatewayId",
    "NatGatewayId",
    "EgressOnlyInternetGatewayId",
    "TransitGatewayId",
    "VpcPeeringConnectionId",
    "NetworkInterfaceId",
    "InstanceId",
    "CarrierGatewayId",
    "LocalGatewayId",
    "CoreNetworkArn",
)


def wf_frag(env: str) -> str:
    """The prefix of a workflow's failure rule, and of release T's per-workflow roles."""
    return f"awsds-{env}-wf-"


def cli_frag(env: str) -> str:
    """The deployment project's part of a workflow name the CLI composes."""
    return "_" + re.sub(r"[^A-Za-z0-9_]", "_", DEPLOY_PROJECTS[env]) + "_"


def chain_frag(env: str) -> str:
    return f"awsds-{env}-chain-"


def project_boundary(env: str) -> str:
    return f"awsds-{env}-project-boundary"


def rule_prefixes(pattern: dict) -> list:
    """The workflowArn prefixes a failure rule's pattern matches: "" when it names none."""
    matchers = _as_list((pattern.get("detail") or {}).get("workflowArn"))
    if not matchers:
        return [""]
    found = []
    for m in matchers:
        if isinstance(m, dict) and m.get("prefix"):
            found.append(str(m["prefix"]))
        elif isinstance(m, str):
            found.append(m)
    return found


def _stmts(doc: dict) -> list:
    stmts = (doc or {}).get("Statement", [])
    return [stmts] if isinstance(stmts, dict) else list(stmts)


def _as_list(x) -> list:
    if x is None:
        return []
    return [x] if isinstance(x, str) else list(x)


def _json(res, default):
    """The parsed output of a call that answered, else ``default``."""
    if res.ok and not res.tolerated and res.stdout and res.stdout.strip() not in ("null", "None"):
        return json.loads(res.stdout)
    return default


def read_network(cli: AwsCli, subnet_ids: list) -> dict:
    """A workflow's subnets as the private-routing shape reads them (step 1.2).

    Returns ``rows`` (subnet, AZ id, Name tag, route table), ``zones`` (the AZ ids spanned),
    ``defaults`` (every 0.0.0.0/0 or ::/0 route in those tables, as subnet and target) and
    ``ok`` (whether every read answered). A subnet with no explicit association follows its
    VPC's main table, which a per-subnet association filter would never return.
    """
    out = {"rows": [], "zones": set(), "defaults": [], "ok": True}
    if not subnet_ids:
        return out
    res = cli.run(
        "ec2",
        "describe-subnets",
        "--subnet-ids",
        *subnet_ids,
        "--query",
        "Subnets[].[SubnetId,VpcId,AvailabilityZoneId,Tags[?Key=='Name']|[0].Value]",
        "--output",
        "json",
    )
    subnets = _json(res, None)
    if subnets is None:
        out["ok"] = False
        return out
    tables: list = []  # (vpc, route table)
    for vpc in sorted({str(s[1]) for s in subnets}):
        rt = cli.run(
            "ec2",
            "describe-route-tables",
            "--filters",
            f"Name=vpc-id,Values={vpc}",
            "--query",
            "RouteTables[].{id:RouteTableId,assoc:Associations,routes:Routes}",
            "--output",
            "json",
        )
        found = _json(rt, None)
        if found is None:
            out["ok"] = False
            return out
        tables += [(vpc, t) for t in found]

    def table_of(subnet: str, vpc: str) -> dict:
        mine = [t for v, t in tables if v == vpc]
        for t in mine:
            if any(a.get("SubnetId") == subnet for a in t.get("assoc") or []):
                return t
        for t in mine:
            if any(a.get("Main") for a in t.get("assoc") or []):
                return t
        return {}

    for sid, vpc, zone, name in subnets:
        table = table_of(str(sid), str(vpc))
        out["zones"].add(str(zone))
        out["rows"].append(
            (str(sid), str(zone), str(name or "-"), str(table.get("id") or "(none)"))
        )
        for r in table.get("routes") or []:
            if (
                r.get("DestinationCidrBlock") == "0.0.0.0/0"
                or r.get("DestinationIpv6CidrBlock") == "::/0"
            ):
                target = next((str(r[k]) for k in ROUTE_TARGETS if r.get(k)), "(no target)")
                out["defaults"].append((str(sid), target))
    return out


def read_workflows(cli: AwsCli, env: str, logerr) -> dict:
    """Every workflow of the account: name -> what Stage 10 reads of it.

    ``cli`` marks a name the CLI composes for the account's deployment project, and ``read``
    whether get-workflow answered. ``logerr(what, err)`` records a failed read, so a field
    missing because its call failed is never reported as a field the workflow lacks.
    """
    res = cli.run(
        "mwaa-serverless",
        "list-workflows",
        "--query",
        "Workflows[].[Name,WorkflowArn,WorkflowStatus,TriggerMode]",
        "--output",
        "json",
        log=False,
        tolerate="AccessDenied|UnknownOperation|UnrecognizedClient",
    )
    if not res.ok:
        logerr("mwaa-serverless list-workflows", res.stderr)
        return {}
    found: dict = {}
    for name, arn, status, tmode in _json(res, []):
        d = {
            "arn": str(arn),
            "cli": cli_frag(env) in str(name),
            "read": False,
            "status": str(status),
            "trigger": str(tmode),
            "cron": "-",
            "role": "",
            "log_group": "",
            "subnets": [],
            "sgs": [],
            "def_bucket": "",
            "def_key": "",
            "snapshot": "-",
            "encryption": "-",
            "versions": "?",
            "runs": [],
        }
        r = cli.run(
            "mwaa-serverless",
            "get-workflow",
            "--workflow-arn",
            arn,
            "--query",
            "[RoleArn,LoggingConfiguration.LogGroupName,"
            "NetworkConfiguration.SubnetIds,NetworkConfiguration.SecurityGroupIds,"
            "DefinitionS3Location.Bucket,DefinitionS3Location.ObjectKey,"
            "CodeSnapshottedAt,ScheduleConfiguration.CronExpression,"
            "EncryptionConfiguration.Type]",
            "--output",
            "json",
            log=False,
        )
        if r.ok and r.stdout:
            role, log_group, subnets, sgs, bucket, key, snapshot, cron, enc = json.loads(r.stdout)
            d.update(
                read=True,
                role=str(role or ""),
                log_group=str(log_group or ""),
                subnets=_as_list(subnets),
                sgs=_as_list(sgs),
                def_bucket=str(bucket or ""),
                def_key=str(key or ""),
                snapshot=utc_text(snapshot),
                cron=str(cron or "-"),
                encryption=str(enc or "-"),
            )
        else:
            logerr(f"mwaa-serverless get-workflow ({name})", r.stderr)
        v = cli.run(
            "mwaa-serverless",
            "list-workflow-versions",
            "--workflow-arn",
            arn,
            "--query",
            "length(WorkflowVersions)",
            # JSON: under text the CLI prints the count once per page (SUP-327), and OR-7's int()
            # would skip the workflow.
            "--output",
            "json",
        )
        d["versions"] = v.stdout.strip() if v.ok else "?"
        # list-workflow-runs returns RunType null for every run (measured 2026-10-10), so the
        # type comes from get-workflow-run, one call per run.
        runs = cli.run(
            "mwaa-serverless",
            "list-workflow-runs",
            "--workflow-arn",
            arn,
            "--max-results",
            str(RUNS_MAX),
            "--query",
            "WorkflowRuns[].[RunId,RunDetailSummary.Status,RunDetailSummary.StartedAt]",
            "--output",
            "json",
        )
        for rid, rstatus, started in _json(runs, [])[:RUNS_MAX]:
            t = cli.run(
                "mwaa-serverless",
                "get-workflow-run",
                "--workflow-arn",
                arn,
                "--run-id",
                rid,
                "--query",
                "RunType",
                "--output",
                "text",
            )
            rtype = t.stdout.strip() if t.ok and t.stdout.strip() != "None" else "?"
            d["runs"].append((str(rid), rtype, str(rstatus), utc_text(started)))
        d["net"] = read_network(cli, d["subnets"])
        found[str(name)] = d
    return found


def read_chain_layer(cli: AwsCli, env: str, rules: dict) -> dict:
    """The chain layer of one account, by its contract names (steps 3.4-3.7).

    Returns ``group`` (the schedule group exists), ``log_retention`` (the machines' log group's
    retention, "" when absent, "(never expires)" when unset), ``roles`` (name -> (boundary tail,
    trusted services, forbidden actions found, attached managed policies) or None when absent),
    ``machines`` (name -> (schedule state or "(none)", failure rule state or "(none)")), ``arns``
    (name -> the machine's ARN) and ``unread`` (calls that did not answer, so an absence is never
    inferred from one). ``rules`` is the account's list-rules answer, name -> state.
    """
    out = {
        "group": False,
        "log_retention": "",
        "roles": {},
        "machines": {},
        "arns": {},
        "unread": [],
    }
    group = f"awsds-{env}-chains"
    res = cli.run(
        "scheduler",
        "get-schedule-group",
        "--name",
        group,
        "--query",
        "State",
        "--output",
        "text",
        log=False,
        tolerate="ResourceNotFoundException",
    )
    if res.ok and not res.tolerated:
        out["group"] = True
    elif not res.ok:
        out["unread"].append("scheduler get-schedule-group")

    log_group = f"/aws/vendedlogs/states/awsds-{env}-chains"
    res = cli.run(
        "logs",
        "describe-log-groups",
        "--log-group-name-prefix",
        log_group,
        "--query",
        "logGroups[].[logGroupName,retentionInDays]",
        "--output",
        "json",
        log=False,
    )
    for gname, days in _json(res, []):
        if gname == log_group:
            out["log_retention"] = str(days) if days else "(never expires)"

    for suffix, service in CHAIN_ROLES.items():
        role = f"awsds-{env}-{suffix}"
        r = cli.run(
            "iam",
            "get-role",
            "--role-name",
            role,
            "--query",
            "Role.[PermissionsBoundary.PermissionsBoundaryArn,AssumeRolePolicyDocument]",
            "--output",
            "json",
            log=False,
            tolerate="NoSuchEntity",
        )
        if r.tolerated:
            out["roles"][role] = None
            continue
        if not (r.ok and r.stdout):
            out["unread"].append(f"iam get-role {role}")
            continue
        boundary, trust = json.loads(r.stdout)
        services: list = []
        for st in _stmts(trust):
            services += _as_list((st.get("Principal", {}) or {}).get("Service"))
        forbidden: list = []
        pol = cli.run(
            "iam",
            "list-role-policies",
            "--role-name",
            role,
            "--query",
            "PolicyNames",
            "--output",
            "json",
            log=False,
        )
        for pname in _json(pol, []):
            pr = cli.run(
                "iam",
                "get-role-policy",
                "--role-name",
                role,
                "--policy-name",
                pname,
                "--query",
                "PolicyDocument",
                "--output",
                "json",
                log=False,
            )
            for st in _stmts(_json(pr, {})):
                if str(st.get("Effect", "")) != "Allow":
                    continue
                for action in _as_list(st.get("Action")):
                    if str(action).lower().startswith(CHAIN_FORBIDDEN) or str(action) == "*":
                        forbidden.append(str(action))
        att = cli.run(
            "iam",
            "list-attached-role-policies",
            "--role-name",
            role,
            "--query",
            "AttachedPolicies[].PolicyName",
            "--output",
            "json",
            log=False,
        )
        if not att.ok:
            out["unread"].append(f"iam list-attached-role-policies {role}")
        btail = str(boundary).rsplit("/", 1)[-1] if boundary else "(none)"
        out["roles"][role] = (
            btail,
            sorted(set(services)),
            sorted(set(forbidden)),
            sorted(map(str, _json(att, []))),
        )

    res = cli.run(
        "stepfunctions",
        "list-state-machines",
        "--query",
        f"stateMachines[?starts_with(name, '{chain_frag(env)}')].[name,stateMachineArn]",
        "--output",
        "json",
        log=False,
    )
    if not res.ok:
        out["unread"].append("stepfunctions list-state-machines")
    for name, arn in _json(res, []):
        out["arns"][str(name)] = str(arn)
        s = cli.run(
            "scheduler",
            "get-schedule",
            "--group-name",
            group,
            "--name",
            str(name),
            "--query",
            "State",
            "--output",
            "text",
            log=False,
            tolerate="ResourceNotFoundException",
        )
        schedule = s.stdout.strip() if s.ok and not s.tolerated else "(none)"
        out["machines"][str(name)] = (schedule, rules.get(f"{name}-failed", "(none)"))
    return out


def read_project_role(cli: AwsCli, role: str) -> dict | None:
    """A workflow's execution role as OR-3 reads it, or None when get-role did not answer.

    Returns ``boundary`` (the boundary's name, "(none)" without one), ``services`` (every
    service its trust names), ``tags`` (Key -> Value: DataZone tags its project role with
    AmazonDataZoneProject and AmazonDataZoneDomain) and ``attached`` (the managed policies'
    names, None when the listing did not answer).
    """
    r = cli.run(
        "iam",
        "get-role",
        "--role-name",
        role,
        "--query",
        "Role.[PermissionsBoundary.PermissionsBoundaryArn,AssumeRolePolicyDocument,Tags]",
        "--output",
        "json",
    )
    if not (r.ok and r.stdout):
        return None
    boundary, trust, tags = json.loads(r.stdout)
    services: list = []
    for st in _stmts(trust):
        services += _as_list((st.get("Principal", {}) or {}).get("Service"))
    att = cli.run(
        "iam",
        "list-attached-role-policies",
        "--role-name",
        role,
        "--query",
        "AttachedPolicies[].PolicyName",
        "--output",
        "json",
    )
    return {
        "boundary": str(boundary).rsplit("/", 1)[-1] if boundary else "(none)",
        "services": sorted(set(map(str, services))),
        "tags": {str(t.get("Key")): str(t.get("Value")) for t in tags or []},
        "attached": sorted(map(str, _json(att, []))) if att.ok else None,
    }


def read_release_t_roles(cli: AwsCli, env: str) -> list | None:
    """The roles named awsds-<env>-wf-*, release T's per-workflow roles; None when unread."""
    res = cli.run(
        "iam",
        "list-roles",
        "--query",
        f"Roles[?starts_with(RoleName, '{wf_frag(env)}')].RoleName",
        "--output",
        "json",
    )
    if not res.ok:
        return None
    return sorted(map(str, _json(res, [])))


def project_home(info: dict | None) -> tuple:
    """(domain id, project id) from a project role's DataZone tags; ("", "") when unknown."""
    tags = (info or {}).get("tags") or {}
    return tags.get("AmazonDataZoneDomain", ""), tags.get("AmazonDataZoneProject", "")


def judge_registry_event(ev_name: str, ev: dict, approver: str) -> tuple:
    """One registry write read against Stage 17 decision 16 (b): (kind, why), the kind one of ok,
    refused (the event carries an error code and wrote nothing), retired (app-etl's shape) or bad."""
    if ev.get("errorCode"):
        return "refused", str(ev.get("errorCode"))
    caller = str((ev.get("userIdentity") or {}).get("arn") or "")
    params = ev.get("requestParameters") or {}
    if ev_name == "UpdateModelPackage":
        # model-package/<group>/<version>
        group = (str(params.get("modelPackageArn") or "").split("/")[1:2] or [""])[0]
    else:
        group = str(params.get("modelPackageGroupName") or "").rsplit("/", 1)[-1]
    if f"/{RETIRED_REGISTRAR}/" in caller and group == RETIRED_DEPLOY_ROLE_GROUP:
        return "retired", ""
    if ev_name == "UpdateModelPackage":
        if f"/{approver}/" in caller:
            return "ok", ""
        return "bad", f"the approval is {approver}'s"
    if f"/{PROJECT_ROLE_PREFIX}" not in caller:
        return "bad", "a version is a project role's proposal"
    if str(params.get("modelApprovalStatus") or "") != PENDING:
        return "bad", f"a version is proposed {PENDING}"
    return "ok", ""


def approvals_by_version(events: list) -> dict:
    """Each registry version's newest status change in the lookup, out of OR-8's events: {version
    ARN in lower case: (caller ARN, time, status)}. A refused call and an update that sets no status
    are left out, so a later change to a version's metadata never stands in for its approval, as the
    version's own LastModifiedBy and LastModifiedTime do."""
    found: dict = {}
    for ev_name, ev in events:
        if ev_name != "UpdateModelPackage" or ev.get("errorCode"):
            continue
        params = ev.get("requestParameters") or {}
        arn = str(params.get("modelPackageArn") or "").lower()
        status = str(params.get("modelApprovalStatus") or "")
        when = parse_time(ev.get("eventTime"))
        if not arn or not status or when is None:
            continue
        if arn not in found or when > found[arn][1]:
            found[arn] = (str((ev.get("userIdentity") or {}).get("arn") or ""), when, status)
    return found


def registry_verdicts(env: str, approver: str, events: list, unread: list) -> list:
    """OR-8's lines for one target's registry, as (verb, subject, detail), the verb ok, note or fail.
    events holds (event name, CloudTrail event) pairs; unread the event names not read to the last
    page. A lookup that read no write of decision 16 (b)'s shape is a note, never a pass."""
    lines: list = []
    kinds: dict = {"ok": [], "refused": [], "retired": [], "bad": []}
    for ev_name, ev in events:
        kind, why = judge_registry_event(ev_name, ev, approver)
        caller = str((ev.get("userIdentity") or {}).get("arn") or "(unknown)")
        when = str(ev.get("eventTime") or "-")
        kinds[kind].append((ev_name, caller, when, why))
    if kinds["retired"]:
        newest = max(w for _n, _c, w, _y in kinds["retired"])
        lines.append(
            (
                "note",
                f"{env}: the retired shape",
                f"{len(kinds['retired'])} event(s) on {RETIRED_DEPLOY_ROLE_GROUP} as "
                f"{RETIRED_REGISTRAR}, the newest at {newest} - app-etl's model half, retired "
                "2026-11-23 (Stage 17 step 9.11).",
            )
        )
    if kinds["refused"]:
        codes = sorted({f"{n} {y}" for n, _c, _w, y in kinds["refused"]})
        lines.append(
            (
                "note",
                f"{env}: refused calls",
                f"{len(kinds['refused'])} event(s) wrote nothing: {', '.join(codes)}.",
            )
        )
    if kinds["bad"]:
        for ev_name, caller, why in sorted({(n, c, y) for n, c, _w, y in kinds["bad"]}):
            lines.append(
                (
                    "fail",
                    f"{env}: {ev_name} caller",
                    f"{head2(caller)} - {why} (Stage 17 decision 16 (b)).",
                )
            )
    elif unread:
        lines.append(
            (
                "note",
                f"{env}: registry writes",
                f"{' and '.join(unread)} not read to the last page (section 16); "
                f"{len(events)} event(s) read.",
            )
        )
    elif kinds["ok"]:
        proposed = sum(1 for n, *_r in kinds["ok"] if n == "CreateModelPackage")
        approved = len(kinds["ok"]) - proposed
        lines.append(
            (
                "ok",
                f"{env}: registry writes",
                f"{proposed} version(s) proposed {PENDING} by a project role, {approved} "
                f"approval(s) {approver}'s",
            )
        )
    else:
        lines.append(
            (
                "note",
                f"{env}: registry writes",
                "no write of decision 16 (b)'s shape in the 90 days the lookup reads - "
                "an absence, not a pass.",
            )
        )
    return lines


# ------------------------------------------------------- app-ml and app-genai (OR-10, OR-11)


def parse_time(value) -> datetime | None:
    """A timestamp the CLI printed, as an aware datetime; None when it does not parse. Python 3.9's
    fromisoformat takes no Z and no fraction of other than three or six digits."""
    m = re.fullmatch(
        r"(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:?\d{2})?",
        str(value or "").strip(),
    )
    if not m:
        return None
    zone = m.group(4) or "+00:00"
    if zone == "Z":
        zone = "+00:00"
    elif ":" not in zone:
        zone = f"{zone[:3]}:{zone[3:]}"
    fraction = (m.group(3) or "0")[:6].ljust(6, "0")
    try:
        return datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}.{fraction}{zone}")
    except ValueError:
        return None


def utc_text(value) -> str:
    """A timestamp the CLI printed, in UTC to the second, or '-'. The CLI prints a JSON-protocol
    service's times (SageMaker, SSM, Step Functions) in the laptop's zone and S3's and IAM's in UTC,
    so a string cut at 19 characters mixes zones in one table (SUP-435)."""
    when = parse_time(value)
    if when is None:
        return str(value or "-")[:19]
    return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def hours_text(age: timedelta) -> str:
    hours = age.total_seconds() / 3600
    return f"{hours:.0f} h" if hours < 48 else f"{hours / 24:.1f} days"


def principal_name(arn) -> str:
    """The role an assumed-role or role ARN names, without its session, or '-'."""
    arn = str(arn or "")
    if ":assumed-role/" in arn:
        return arn.split(":assumed-role/", 1)[1].split("/", 1)[0]
    return arn.rsplit("/", 1)[-1] if arn else "-"


def short_hash(value) -> str:
    """A SHA-256 as a check row prints it: its first 12 hex digits, or '-'."""
    return str(value)[:12] if value else "-"


def flat(text) -> str:
    """Free text on one line: a check row is tab-separated."""
    return " ".join(str(text).split())


def cell(value) -> str:
    """A table cell: tabulate drops an empty field, so None and '' print as '-'."""
    return "-" if value is None or value == "" else str(value)


def key_id(arn) -> str:
    """A KMS key's id from its ARN; any other spelling as it is."""
    return str(arn or "").split(":key/", 1)[-1]


def arn_region(arn) -> str:
    """The Region field of an ARN, or '-'."""
    parts = str(arn or "").split(":")
    return parts[3] if len(parts) > 3 and parts[3] else "-"


def chain_name(env: str, app: str, workflow: str) -> str:
    return f"{chain_frag(env)}{app}-{workflow}"


def shared_prefix(home: tuple) -> str:
    """The deployment project's shared prefix in the account's projects bucket, "" when unknown."""
    domain, project = home
    return f"{domain}/{project}/shared/" if domain and project else ""


def parse_report(text) -> dict | None:
    """A report's text as a JSON object; None when it is unread or no JSON object."""
    if text is None:
        return None
    try:
        report = json.loads(text)
    except ValueError:
        return None
    return report if isinstance(report, dict) else None


def job_view(kind: str, job: dict) -> dict:
    """What OR-10 judges of one processing or transform job, in one shape. A transform job carries
    no network settings: they are its model's, which the score workflow's cleanup deletes."""
    noun = kind.capitalize()
    vpc = isolation = ice = None
    if kind == "processing":
        net = job.get("NetworkConfig") or {}
        cluster = (job.get("ProcessingResources") or {}).get("ClusterConfig") or {}
        vpc = net.get("VpcConfig") or {}
        isolation = net.get("EnableNetworkIsolation")
        ice = net.get("EnableInterContainerTrafficEncryption")
        volume_key, itype = cluster.get("VolumeKmsKeyId"), cluster.get("InstanceType", "-")
        output_key = (job.get("ProcessingOutputConfig") or {}).get("KmsKeyId")
    else:
        res = job.get("TransformResources") or {}
        volume_key, itype = res.get("VolumeKmsKeyId"), res.get("InstanceType", "-")
        output_key = (job.get("TransformOutput") or {}).get("KmsKeyId")
    return {
        "name": str(job.get(f"{noun}JobName", "-")),
        "status": str(job.get(f"{noun}JobStatus", "-")),
        "failure": job.get("FailureReason"),
        "created": str(job.get("CreationTime") or "-"),
        "vpc": vpc,
        "isolation": isolation,
        "ice": ice,
        "volume_key": volume_key,
        "output_key": output_key,
        "itype": str(itype),
    }


def read_stage_variables(cli: AwsCli, env: str, app: str) -> dict:
    """The record a leg keeps of the last deploy's stage variables (scripts/deploy-application.py):
    ``state`` read, absent, bad (no JSON object) or unread, ``values`` and ``written``, the
    parameter's LastModifiedDate."""
    name = f"/datascience/{env}/applications/{app}/stage-variables"
    out = {"name": name, "state": "unread", "values": {}, "written": ""}
    res = cli.run(
        "ssm",
        "get-parameter",
        "--name",
        name,
        "--query",
        "Parameter.[Value,LastModifiedDate]",
        "--output",
        "json",
        tolerate="ParameterNotFound",
    )
    if res.tolerated:
        out["state"] = "absent"
        return out
    got = _json(res, None)
    if not got:
        return out
    out["written"] = str(got[1] or "")
    values = parse_report(got[0])
    if values is None:
        out["state"] = "bad"
    else:
        out.update(state="read", values={str(k): str(v) for k, v in values.items()})
    return out


def read_prefix(cli: AwsCli, bucket: str, prefix: str) -> dict | None:
    """Every object under a prefix, its key relative to the prefix -> (size, LastModified); None
    when the listing did not answer."""
    res = cli.run(
        "s3api",
        "list-objects-v2",
        "--bucket",
        bucket,
        "--prefix",
        prefix,
        "--query",
        "Contents[].[Key,Size,LastModified]",
        "--output",
        "json",
    )
    if not res.ok:
        return None
    return {
        str(key)[len(prefix) :]: (str(size), str(modified or "-"))
        for key, size, modified in _json(res, None) or []
        if not str(key).endswith("/")
    }


def read_text(cli: AwsCli, bucket: str, key: str) -> str | None:
    """An object's text through `aws s3 cp` to stdout, or None when the read failed."""
    res = cli.run("s3", "cp", f"s3://{bucket}/{key}", "-")
    return res.stdout if res.ok else None


def read_copy(cli: AwsCli, bucket: str, key: str, use):
    """``use(path)`` on a copy of an object in a temporary folder the run removes, or None when the
    copy failed."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "object"
        res = cli.run("s3", "cp", f"s3://{bucket}/{key}", str(path), "--only-show-errors")
        return use(path) if res.ok else None


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def archive_definition_hash(path: Path) -> str:
    """The hash of the guardrail definition a task archive carries, "" when the archive carries
    none or does not open."""
    try:
        with zipfile.ZipFile(path) as archive:
            definition = json.loads(archive.read(appgenai.ARCHIVE_DEFINITION).decode("utf-8"))
    except (KeyError, OSError, ValueError, zipfile.BadZipFile):
        return ""
    return appgenai.definition_hash(definition) if isinstance(definition, dict) else ""


def read_last_executions(cli: AwsCli, layer: dict, names: list) -> dict:
    """Each named chain's newest execution: name -> ``state`` absent (not in an answered listing),
    unread, none (no execution) or read, with ``execution``, ``status``, ``start`` and ``stop``.
    ListExecutions answers the newest first."""
    listed = "stepfunctions list-state-machines" not in layer["unread"]
    out: dict = {}
    for name in names:
        arn = layer["arns"].get(name)
        if arn is None:
            out[name] = {"state": "absent" if listed else "unread"}
            continue
        res = cli.run(
            "stepfunctions",
            "list-executions",
            "--state-machine-arn",
            arn,
            "--max-results",
            "1",
            "--query",
            "executions[0].[name,status,startDate,stopDate]",
            "--output",
            "json",
        )
        got = _json(res, None)
        if not res.ok:
            out[name] = {"state": "unread"}
        elif not got:
            out[name] = {"state": "none"}
        else:
            out[name] = {
                "state": "read",
                "execution": str(got[0]),
                "status": str(got[1]),
                "start": str(got[2] or "-"),
                "stop": str(got[3] or "-"),
            }
    return out


def read_app_ml(cli: AwsCli, env: str, home: tuple) -> dict:
    """What OR-10 reads of app-ml in one target (Stage 17 step 9.9). A value whose call did not
    answer is None, so an absence is never inferred from it; ``model`` is model.json as a dict,
    "unread" or "bad"."""
    out: dict = {
        "variables": read_stage_variables(cli, env, APP_ML),
        # (kind, description or the summary marked _unread, tags or None), newest first per kind
        "jobs": [],
        "jobs_unread": [],
        "training": None,
        "models": None,
        "endpoints": None,
        "ceiling": None,
        "group": None,
        "versions": None,
        "bundle": None,
        "model": None,
        "digest": None,
    }
    for kind, prefix in ML_JOBS:
        noun = kind.capitalize()
        # --max-items, not --max-results: the service filters a page after reading it, so one
        # page can be empty with more to read (list-processing-jobs, measured 2026-11-20).
        res = cli.run(
            "sagemaker",
            f"list-{kind}-jobs",
            "--name-contains",
            prefix,
            "--sort-by",
            "CreationTime",
            "--sort-order",
            "Descending",
            "--max-items",
            str(JOBS_MAX),
            "--output",
            "json",
        )
        if not res.ok:
            out["jobs_unread"].append(kind)
            continue
        for summary in (_json(res, None) or {}).get(f"{noun}JobSummaries", []):
            name = str(summary.get(f"{noun}JobName", ""))
            d = cli.run(
                "sagemaker", f"describe-{kind}-job", f"--{kind}-job-name", name, "--output", "json"
            )
            desc = _json(d, None)
            if not isinstance(desc, dict) or not desc:
                desc = dict(summary, _unread=True)  # the summary: no settings to judge
            arn = str(desc.get(f"{noun}JobArn") or summary.get(f"{noun}JobArn") or "")
            t = cli.run(
                "sagemaker",
                "list-tags",
                "--resource-arn",
                arn,
                "--query",
                "Tags",
                "--output",
                "json",
            )
            tags = None
            if t.ok:
                tags = {str(x.get("Key")): str(x.get("Value")) for x in _json(t, None) or []}
            out["jobs"].append((kind, desc, tags))
    res = cli.run(
        "sagemaker",
        "list-training-jobs",
        "--name-contains",
        ML_NAMES,
        "--sort-by",
        "CreationTime",
        "--sort-order",
        "Descending",
        "--max-items",
        str(JOBS_MAX),
        "--query",
        "TrainingJobSummaries[].[TrainingJobName,TrainingJobStatus,CreationTime]",
        "--output",
        "json",
    )
    if res.ok:
        out["training"] = [tuple(map(str, row)) for row in _json(res, None) or []]
    res = cli.run(
        "sagemaker",
        "list-models",
        "--name-contains",
        ML_NAMES,
        "--query",
        "Models[].[ModelName,CreationTime]",
        "--output",
        "json",
    )
    if res.ok:
        out["models"] = [
            (str(n), str(c)) for n, c in _json(res, None) or [] if str(n).startswith(ML_NAMES)
        ]
    res = cli.run(
        "sagemaker",
        "list-endpoints",
        "--query",
        "Endpoints[].[EndpointName,EndpointStatus,CreationTime]",
        "--output",
        "json",
    )
    if res.ok:
        out["endpoints"] = [tuple(map(str, row)) for row in _json(res, None) or []]

    # The boundary's instance ceiling, the list a job's instance type must be on.
    res = cli.run(
        "iam",
        "list-policies",
        "--scope",
        "Local",
        "--query",
        f"Policies[?PolicyName=='{project_boundary(env)}'].[Arn,DefaultVersionId] | [0]",
        "--output",
        "json",
    )
    found = _json(res, None)
    if found:
        doc = cli.run(
            "iam",
            "get-policy-version",
            "--policy-arn",
            str(found[0]),
            "--version-id",
            str(found[1]),
            "--query",
            "PolicyVersion.Document",
            "--output",
            "json",
        )
        for st in _stmts(_json(doc, {})):
            if st.get("Sid") == INSTANCE_CEILING_SID:
                types = {
                    str(t)
                    for test, block in (st.get("Condition") or {}).items()
                    if "StringNotEquals" in test
                    for t in _as_list((block or {}).get("sagemaker:InstanceTypes"))
                }
                out["ceiling"] = sorted(types) or None

    group = f"awsds-{env}-model-{APP_ML}"
    res = cli.run(
        "sagemaker",
        "list-model-package-groups",
        "--name-contains",
        group,
        "--query",
        "ModelPackageGroupSummaryList[].ModelPackageGroupName",
        "--output",
        "json",
    )
    if res.ok:
        out["group"] = group in [str(g) for g in _json(res, None) or []]
    if out["group"]:
        res = cli.run(
            "sagemaker",
            "list-model-packages",
            "--model-package-group-name",
            group,
            "--sort-by",
            "CreationTime",
            "--sort-order",
            "Descending",
            "--max-items",
            str(VERSIONS_MAX),
            "--query",
            "ModelPackageSummaryList[].ModelPackageArn",
            "--output",
            "json",
        )
        if res.ok:
            out["versions"] = []
            for arn in _json(res, None) or []:
                d = cli.run(
                    "sagemaker",
                    "describe-model-package",
                    "--model-package-name",
                    str(arn),
                    "--output",
                    "json",
                )
                out["versions"].append(_json(d, None) or {"ModelPackageArn": arn, "_unread": True})

    shared = shared_prefix(home)
    if shared:
        bucket, base = PROJECT_BUCKETS[env], shared + ML_BUNDLE
        out["bundle"] = read_prefix(cli, bucket, base)
        if out["bundle"] and "model.json" in out["bundle"]:
            text = read_text(cli, bucket, base + "model.json")
            parsed = parse_report(text)
            out["model"] = "unread" if text is None else ("bad" if parsed is None else parsed)
        if out["bundle"] and "model.tar.gz" in out["bundle"]:
            out["digest"] = read_copy(cli, bucket, base + "model.tar.gz", file_sha256)
    return out


def read_app_genai(cli: AwsCli, env: str, home: tuple, region_cli) -> dict:
    """What OR-11 reads of app-genai in one target (Stage 17 step 10.9). ``region_cli(region)`` is
    an AwsCli of the same profile in another Region, for the retention mode. A value whose call did
    not answer is None; ``archive`` is (key, LastModified, the definition's hash), the hash None
    when the copy failed and "" when the archive carries no definition."""
    out: dict = {
        "variables": read_stage_variables(cli, env, APP_GENAI),
        "guardrails": None,
        "app_tags": None,
        "outbox": None,
        "reports": {},
        "report_version": None,
        "code": None,
        "archive": None,
        "enforced": None,
        "enforced_status": {},
        "profiles": None,
        "retention": {},
        "regions_read": False,
    }
    # Without an identifier, ListGuardrails lists the DRAFT of every guardrail of the account.
    res = cli.run(
        "bedrock",
        "list-guardrails",
        "--query",
        "guardrails[].[name,id,arn,status,updatedAt]",
        "--output",
        "json",
    )
    if res.ok:
        out["guardrails"] = [
            dict(zip(("name", "id", "arn", "status", "updated"), map(str, row)))
            for row in _json(res, None) or []
        ]
    project = home[1]
    mine = [
        g
        for g in out["guardrails"] or []
        if project and g["name"] == appgenai.guardrail_name(project)
    ]
    if len(mine) == 1:
        t = cli.run(
            "bedrock",
            "list-tags-for-resource",
            "--resource-arn",
            mine[0]["arn"],
            "--query",
            "tags",
            "--output",
            "json",
        )
        if t.ok:
            out["app_tags"] = {str(x.get("key")): str(x.get("value")) for x in _json(t, None) or []}

    shared = shared_prefix(home)
    if shared:
        bucket = PROJECT_BUCKETS[env]
        out["outbox"] = read_prefix(cli, bucket, shared + appgenai.OUTBOX)
        for name, _workflow in (appgenai.TRIAGE_REPORT, appgenai.PROBE_REPORT):
            if out["outbox"] and name in out["outbox"]:
                out["reports"][name] = read_text(cli, bucket, shared + appgenai.OUTBOX + name)
        out["code"] = read_prefix(cli, bucket, shared + appgenai.CODE_PREFIX)
        oldest = datetime.min.replace(tzinfo=timezone.utc)
        archives = sorted(
            (k for k in out["code"] or {} if k.endswith(appgenai.ARCHIVE_NAME)),
            key=lambda k: parse_time(out["code"][k][1]) or oldest,
            reverse=True,
        )
        if archives:
            key = archives[0]
            digest = read_copy(
                cli, bucket, shared + appgenai.CODE_PREFIX + key, archive_definition_hash
            )
            out["archive"] = (key, out["code"][key][1], digest)

    # The version the last triage report names: its status and the description GetGuardrail
    # returns for it, which the guardrail task publishes as the definition's hash.
    reported = (parse_report(out["reports"].get(appgenai.TRIAGE_REPORT[0])) or {}).get("guardrail")
    reported = reported if isinstance(reported, dict) else {}
    if reported.get("id") and reported.get("version"):
        r = cli.run(
            "bedrock",
            "get-guardrail",
            "--guardrail-identifier",
            str(reported["id"]),
            "--guardrail-version",
            str(reported["version"]),
            "--query",
            "[status,description]",
            "--output",
            "json",
            tolerate="ResourceNotFoundException",
        )
        if r.tolerated:
            out["report_version"] = ("(absent)", "")
        elif r.ok:
            status, description = _json(r, None) or (None, None)
            out["report_version"] = (str(status or "-"), str(description or ""))

    res = cli.run("bedrock", "list-enforced-guardrails-configuration", "--output", "json")
    if res.ok:
        out["enforced"] = (_json(res, None) or {}).get("guardrailsConfig") or []
        for c in out["enforced"]:
            gid, version = str(c.get("guardrailId") or ""), str(c.get("guardrailVersion") or "")
            if gid and version.isdigit():
                r = cli.run(
                    "bedrock",
                    "get-guardrail",
                    "--guardrail-identifier",
                    gid,
                    "--guardrail-version",
                    version,
                    "--query",
                    "status",
                    "--output",
                    "text",
                    tolerate="ResourceNotFoundException",
                )
                status = "(absent)" if r.tolerated else r.stdout.strip() if r.ok else None
                out["enforced_status"][(gid, version)] = status

    res = cli.run(
        "bedrock",
        "list-inference-profiles",
        "--type-equals",
        "APPLICATION",
        "--query",
        f"inferenceProfileSummaries[?inferenceProfileName=='{appgenai.profile_name(env)}']",
        "--output",
        "json",
    )
    if res.ok:
        out["profiles"] = _json(res, None) or []
    # The retention mode is declared per Region: read it where the profile's models are served.
    regions = sorted(
        {
            arn_region(m.get("modelArn"))
            for p in out["profiles"] or []
            for m in p.get("models") or []
        }
        - {"-"}
    )
    out["regions_read"] = bool(regions)
    for region in regions or [context.REGION]:
        r = region_cli(region).run(
            "bedrock", "get-account-data-retention", "--query", "mode", "--output", "text"
        )
        out["retention"][region] = r.stdout.strip() if r.ok else None
    return out


def chain_verdicts(env: str, app: str, runs: dict, excuse) -> list:
    """One application's chains in one target, as (verb, subject, detail): each chain's newest
    execution, a failed one a note only where ``excuse(workflow, reading)`` names why it is
    expected."""
    lines: list = []
    for workflow in APP_CHAINS[env][app]:
        name = chain_name(env, app, workflow)
        r = runs.get(name) or {"state": "unread"}
        what = f"{env}: chain {name}"
        if r["state"] == "absent":
            lines.append(("fail", what, "absent - <env>/chains/ declares it (Stage 10 step 3.5)."))
        elif r["state"] == "unread":
            lines.append(
                ("note", what, "the machine or its executions did not answer (section 16).")
            )
        elif r["state"] == "none":
            lines.append(
                (
                    "note",
                    what,
                    "no execution yet - a sitting starts it by hand while its schedule is "
                    "DISABLED.",
                )
            )
        else:
            span = f"{utc_text(r['start'])} to {utc_text(r['stop'])}"
            if r["stop"] == "-":
                span = f"since {utc_text(r['start'])}"
            detail = f"{r['execution']} {r['status']}, {span}"
            if r["status"] == "SUCCEEDED":
                lines.append(("ok", what, detail))
            elif r["status"] in CHAIN_RUNNING:
                lines.append(("note", what, f"{detail}; read again once it ends."))
            elif why := excuse(workflow, r):
                lines.append(("note", what, f"{detail}: {why}"))
            else:
                lines.append(
                    (
                        "fail",
                        what,
                        f"{detail}: the application's last run here did not succeed; the stage "
                        "log names its cause.",
                    )
                )
    return lines


def ml_release(got: dict) -> tuple:
    """The deployed model's hash and the registry versions whose description carries it: (hash or
    "", the versions, None when the registry or the model went unread)."""
    model = got["model"] if isinstance(got["model"], dict) else {}
    digest = str(model.get("sha256") or "")
    if not digest or got["versions"] is None:
        return digest, None
    return digest, [
        p for p in got["versions"] if f"sha256:{digest}" in str(p.get("ModelPackageDescription"))
    ]


def ml_job_line(env: str, kind: str, desc: dict, tags, got: dict, home: tuple, newest: dict):
    """One scoring job of app-ml against the stage's variables, the lint's settings, the
    boundary's ceiling and the project's tag. A job created before the record's last write is not
    held to values a later deploy changed."""
    v = job_view(kind, desc)
    if desc.get("_unread"):
        return (
            "note",
            f"{env}: {v['name']}",
            f"{kind}, {v['status']}, created {utc_text(v['created'])}; describe-{kind}-job did not "
            "answer (section 16).",
        )
    project = home[1]
    record = got["variables"]
    values = record["values"] if record["state"] == "read" else None
    problems: list = []
    unjudged: list = []
    subnets: list = []
    sgs: list = []
    if kind == "processing":
        if v["name"].startswith(ML_TRAIN_ONLY):
            problems.append("a job of app-ml-train, which runs in the dev project alone (9.2)")
        vpc = v["vpc"] or {}
        subnets = list(vpc.get("Subnets") or [])
        sgs = list(vpc.get("SecurityGroupIds") or [])
        if not subnets:
            problems.append("no VpcConfig")
        if v["isolation"] is not True:
            problems.append("network isolation off")
        if v["ice"] is not True:
            problems.append("inter-container encryption off")
    for which in ("volume", "output"):
        if not v[f"{which}_key"]:
            problems.append(f"no {which} key")
    if got["ceiling"] is not None and v["itype"] not in got["ceiling"]:
        problems.append(f"{v['itype']} outside the boundary's instance ceiling")
    if not project:
        unjudged.append("its project tag, the deployment project unread")
    elif tags is None:
        unjudged.append("its tags (section 16)")
    elif tags.get(PROJECT_TAG) != project:
        problems.append(
            f"{PROJECT_TAG} {tags.get(PROJECT_TAG) or 'absent'}, not the deployment project's"
        )
    if values is None:
        unjudged.append(
            f"the stage's subnets, security group and key, the record {record['state']}"
        )
    else:
        differ = []
        if subnets and not set(subnets) <= {values.get("SUBNET_AZ1"), values.get("SUBNET_AZ2")}:
            differ.append(f"subnets {', '.join(subnets)}, not the stage's")
        if subnets and sgs != [values.get("PROJECT_SG")]:
            differ.append(
                f"security groups {', '.join(sgs) or 'none'}, not the stage's "
                f"{values.get('PROJECT_SG') or '-'}"
            )
        stage_key = key_id(values.get("PROJECT_KEY_ARN"))
        for which in ("volume", "output"):
            key = v[f"{which}_key"]
            if key and key_id(key) != stage_key:
                differ.append(f"{which} key {key_id(key)}, not the stage's {stage_key or '-'}")
        created, written = parse_time(v["created"]), parse_time(record["written"])
        if differ and created and written and created < written:
            unjudged.append(
                "; ".join(differ) + f" - created before the record's write at "
                f"{utc_text(record['written'])}"
            )
        else:
            problems += differ
    summary = f"{kind}, {v['status']}, {v['itype']}, created {utc_text(v['created'])}"
    failed = v["status"] == "Failed"
    if failed and newest.get(v["name"].rsplit("-", 1)[0]) == v["name"]:
        problems.append(f"Failed, the newest of its task: {flat(v['failure'] or '-')}")
    what = f"{env}: {v['name']}"
    if problems:
        return ("fail", what, "; ".join(problems) + f" ({summary}).")
    if unjudged:
        return ("note", what, f"{summary}; not compared: {'; '.join(unjudged)}.")
    if failed:
        return ("note", what, f"{summary}; a later job of its task followed: {flat(v['failure'])}")
    if v["status"] in SAGEMAKER_RUNNING or v["status"] == "Stopped":
        return ("note", what, summary)
    held = (
        "the stage's subnets, security group and key, isolation, inter-container encryption"
        if kind == "processing"
        else "the stage's key (its network settings are its model's)"
    )
    ceiling = ", the instance ceiling" if got["ceiling"] is not None else ""
    return ("ok", what, f"{summary}; {held}{ceiling}, the project tag")


def ml_version_line(
    env: str, pkg: dict, home: tuple, approver: str, approval: tuple | None = None
) -> tuple:
    """One registry version of app-ml read as Stage 17 decision 16 (b) shapes it: the archive's
    hash in its description and its metadata, register's copy as its model data, the deployment
    project's role as its registrar, and the deploy role behind any status but Pending. approval is
    the version's newest status change in the lookup (approvals_by_version); without one the
    version's last modifier stands in, as a note, since any later write sets that field."""
    number = str(pkg.get("ModelPackageVersion") or str(pkg.get("ModelPackageArn")).split("/")[-1])
    what = f"{env}: awsds-{env}-model-{APP_ML}/{number}"
    if pkg.get("_unread"):
        return ("note", what, "describe-model-package did not answer (section 16).")
    m = ML_HASH.search(str(pkg.get("ModelPackageDescription") or ""))
    digest = m.group(1) if m else ""
    meta = pkg.get("CustomerMetadataProperties") or {}
    status = str(pkg.get("ModelApprovalStatus") or "-")
    creator = principal_name(((pkg.get("CreatedBy") or {}).get("IamIdentity") or {}).get("Arn"))
    last = principal_name(((pkg.get("LastModifiedBy") or {}).get("IamIdentity") or {}).get("Arn"))
    containers = (pkg.get("InferenceSpecification") or {}).get("Containers") or []
    urls = [str(c.get("ModelDataUrl") or "") for c in containers]
    shared = shared_prefix(home)
    problems: list = []
    unread: list = []
    if not digest:
        problems.append("no sha256:<hash> in its description")
    else:
        if meta.get("sha256") != digest:
            problems.append(f"its metadata names sha256 {short_hash(meta.get('sha256'))}")
        if not shared:
            unread.append("its model data, the deployment project unread")
        elif urls != [f"s3://{PROJECT_BUCKETS[env]}/{shared}{ML_COPIES}{digest}/model.tar.gz"]:
            problems.append(
                "its model data is not register's copy under app-ml/models/sha256/: "
                + (", ".join(urls) or "none")
            )
    role = f"{PROJECT_ROLE_PREFIX}{home[1]}_" if home[1] else PROJECT_ROLE_PREFIX
    if creator == "-":
        unread.append("who registered it, no CreatedBy identity")
    elif not creator.startswith(role):
        problems.append(f"registered by {creator}, not the deployment project's role")
    setter = ""
    if status != PENDING:
        if approval and approval[2] == status:
            by = principal_name(approval[0])
            setter = f", set {status} by {by} at {utc_text(approval[1].isoformat())}"
            if by != approver:
                problems.append(f"{status} by {by}, not {approver}")
        elif last == "-":
            unread.append(f"who set it {status}, no event in the lookup and no LastModifiedBy")
        else:
            setter = f", last modified by {last}"
            if last != approver:
                unread.append(
                    f"who set it {status}, no event in the lookup, and its last modifier is "
                    f"{last}, not {approver}"
                )
    detail = (
        f"{status}, sha256 {short_hash(digest)}, trained by {meta.get('training_job', '-')}, "
        f"registered by {creator}{setter}"
    )
    if problems:
        return ("fail", what, "; ".join(problems) + f" ({detail}; Stage 17 decision 16 (b)).")
    if unread:
        return ("note", what, f"{detail}; unread: {'; '.join(unread)}.")
    return ("ok", what, detail)


def or10_verdicts(
    env: str, got: dict, home: tuple, runs: dict, now: datetime, approvals: dict | None = None
) -> list:
    """OR-10's lines for app-ml in one target, as (verb, subject, detail) (Stage 17 step 9.9).
    approvals is approvals_by_version over the target's registry events."""
    approvals = approvals or {}
    lines: list = []
    approver = REGISTRY_APPROVERS[env]
    record = got["variables"]
    if record["state"] == "bad":
        lines.append(
            (
                "fail",
                f"{env}: {record['name']}",
                "no JSON object: a chain's machine starts the workflows with it.",
            )
        )
    elif record["state"] != "read":
        lines.append(
            (
                "note",
                f"{env}: {record['name']}",
                f"{record['state']} - the deploy writes it; the jobs are held to the lint's "
                "settings alone.",
            )
        )

    newest: dict = {}  # a job's task, its name without the timestamp -> the newest job's name
    for kind, desc, _tags in got["jobs"]:
        name = job_view(kind, desc)["name"]
        newest.setdefault(name.rsplit("-", 1)[0], name)
    for kind, desc, tags in got["jobs"]:
        lines.append(ml_job_line(env, kind, desc, tags, got, home, newest))
    for kind in got["jobs_unread"]:
        lines.append(
            (
                "note",
                f"{env}: app-ml {kind} jobs",
                f"list-{kind}-jobs did not answer (section 16).",
            )
        )
    if not got["jobs"] and not got["jobs_unread"]:
        lines.append(
            ("note", f"{env}: app-ml jobs", "none - the score chain's run creates them (9.7).")
        )

    what = f"{env}: training jobs {ML_NAMES}*"
    if got["training"] is None:
        lines.append(("note", what, "list-training-jobs did not answer (section 16)."))
    elif not got["training"]:
        lines.append(("ok", what, "none"))
    for name, status, created in got["training"] or []:
        lines.append(
            (
                "fail",
                f"{env}: training job {name}",
                f"{status}, created {utc_text(created)}: app-ml-train trains in the dev project alone "
                "(9.2), and a target trains nothing.",
            )
        )

    what = f"{env}: models {ML_NAMES}*"
    if got["models"] is None:
        lines.append(("note", what, "list-models did not answer (section 16)."))
    elif not got["models"]:
        lines.append(("ok", what, "none"))
    for name, created in got["models"] or []:
        when = parse_time(created)
        age = now - when if when else None
        sub = f"{env}: model {name}"
        if age is None:
            lines.append(("note", sub, f"created {created}, of unread age."))
        elif age > MODEL_MAX_AGE:
            lines.append(
                (
                    "fail",
                    sub,
                    f"{hours_text(age)} old: a failed run's model no run has followed - the next "
                    "run of its workflow deletes it (9.9).",
                )
            )
        else:
            lines.append(
                (
                    "note",
                    sub,
                    f"{hours_text(age)} old: a run in progress, or a failed one whose model the "
                    "next run deletes.",
                )
            )

    endpoint_run = runs.get(chain_name(env, APP_ML, "endpoint")) or {}
    what = f"{env}: endpoints"
    if got["endpoints"] is None:
        lines.append(("note", what, "list-endpoints did not answer (section 16)."))
    elif not got["endpoints"]:
        lines.append(("ok", what, "none"))
    served = f"{ML_NAMES}endpoint-{home[1]}" if home[1] else ""
    for name, status, created in got["endpoints"] or []:
        sub = f"{env}: endpoint {name}"
        if name == served and endpoint_run.get("status") in CHAIN_RUNNING:
            lines.append(
                (
                    "note",
                    sub,
                    f"{status} since {utc_text(created)}, while {endpoint_run['execution']} runs: the "
                    "endpoint workflow deletes it before its run ends (9.8).",
                )
            )
        else:
            lines.append(
                (
                    "fail",
                    sub,
                    f"{status} since {utc_text(created)}, and no endpoint run in progress: an endpoint "
                    "bills while it stands, and no statement refuses one (9.8).",
                )
            )

    group = f"awsds-{env}-model-{APP_ML}"
    what = f"{env}: model package group {group}"
    if got["group"] is None:
        lines.append(("note", what, "list-model-package-groups did not answer (section 16)."))
    elif not got["group"]:
        lines.append(
            (
                "fail",
                what,
                "absent - <env>/sagemaker/registry.tf declares it, and register proposes in it "
                "(9.2).",
            )
        )
    elif got["versions"] is None:
        lines.append(("note", what, "its versions unread (section 16)."))
    elif not got["versions"]:
        lines.append(
            ("note", what, "no version - register proposes one at a release's deploy (9.7).")
        )
    by_hash: dict = {}
    for pkg in got["versions"] or []:
        arn = str(pkg.get("ModelPackageArn") or "").lower()
        lines.append(ml_version_line(env, pkg, home, approver, approvals.get(arn)))
        m = ML_HASH.search(str(pkg.get("ModelPackageDescription") or ""))
        if m:
            by_hash.setdefault(m.group(1), []).append(str(pkg.get("ModelPackageVersion", "?")))
    for digest, numbers in by_hash.items():
        if len(numbers) > 1:
            lines.append(
                (
                    "fail",
                    what,
                    f"versions {', '.join(numbers)} carry sha256 {short_hash(digest)}: register "
                    "proposes one version per archive.",
                )
            )

    what = f"{env}: shared/{ML_BUNDLE}"
    bundle, model = got["bundle"], got["model"]
    if not shared_prefix(home):
        lines.append(("note", what, "the deployment project unread - nothing to list."))
    elif bundle is None:
        lines.append(("note", what, "the listing did not answer (section 16)."))
    elif "model.json" not in bundle:
        held = ", ".join(sorted(bundle)) or "nothing"
        lines.append(
            (
                "note",
                what,
                f"no model.json (holds {held}) - a release's deploy writes the bundle's model "
                "(9.7).",
            )
        )
    elif model == "unread":
        lines.append(("note", what, "model.json unread (section 16)."))
    elif model == "bad":
        lines.append(
            ("fail", what, "model.json is no JSON object: register and resolve refuse it.")
        )
    elif "model.tar.gz" not in bundle:
        lines.append(("fail", what, "model.json without model.tar.gz beside it."))
    elif got["digest"] is None:
        lines.append(("note", what, "model.tar.gz unread (section 16)."))
    else:
        size, modified = bundle["model.tar.gz"]
        problems = []
        if got["digest"] != model.get("sha256"):
            problems.append(
                f"the archive hashes to {short_hash(got['digest'])}, model.json names "
                f"{short_hash(model.get('sha256'))}"
            )
        if size != str(model.get("size_bytes")):
            problems.append(
                f"the archive holds {size} bytes, model.json names {model.get('size_bytes', '-')}"
            )
        detail = (
            f"sha256 {short_hash(got['digest'])}, {size} bytes, trained by "
            f"{model.get('training_job', '-')}, AUC {model.get('auc', '-')}, written "
            f"{utc_text(modified)}"
        )
        if problems:
            lines.append(("fail", what, "; ".join(problems) + f" ({detail})."))
        else:
            lines.append(("ok", what, f"the archive's hash is model.json's: {detail}"))
        digest, carrying = ml_release(got)
        sub = f"{env}: the version of the release deployed"
        if carrying is None:
            lines.append(("note", sub, "the registry unread - see the group's line."))
        elif not carrying:
            lines.append(
                (
                    "note",
                    sub,
                    f"none carries sha256:{short_hash(digest)} - register proposes it at the "
                    "deploy (9.7).",
                )
            )
        elif len(carrying) > 1:
            lines.append(
                ("note", sub, f"{len(carrying)} versions carry it - see the group's line.")
            )
        else:
            number = carrying[0].get("ModelPackageVersion", "?")
            status = str(carrying[0].get("ModelApprovalStatus") or "-")
            if status == "Approved":
                lines.append(("ok", sub, f"version {number} Approved: the score chain serves it"))
            elif status == PENDING:
                lines.append(
                    (
                        "note",
                        sub,
                        f"version {number} {PENDING}: the gate holds, and resolve refuses it until "
                        f"{approver} approves it (9.2).",
                    )
                )
            else:
                lines.append(
                    (
                        "note",
                        sub,
                        f"version {number} {status}: resolve serves an Approved version alone, so "
                        "the release's model is not served.",
                    )
                )

    def excuse(workflow: str, r: dict) -> str:
        """Why a serving chain's failed execution is the gate holding, "" when it is not."""
        if workflow not in ML_SERVING:
            return ""
        digest, carrying = ml_release(got)
        if not digest or carrying is None:
            return (
                "the release's version unread, and resolve refuses one not Approved (9.2): the "
                "gate or a fault, which this reading cannot tell apart."
            )
        if not carrying:
            return (
                f"no version carries the deployed sha256 {short_hash(digest)}: resolve has none "
                "to serve (9.2)."
            )
        pkg = carrying[0]
        status = str(pkg.get("ModelApprovalStatus") or "-")
        if status != "Approved":
            return (
                f"the release's version {pkg.get('ModelPackageVersion', '?')} is {status}, "
                "which resolve refuses (9.2)."
            )
        event = approvals.get(str(pkg.get("ModelPackageArn") or "").lower())
        start = parse_time(r["start"])
        if event and event[2] == "Approved":
            approved, how = event[1], "approved at {when}"
        else:
            approved = parse_time(pkg.get("LastModifiedTime"))
            how = "last modified at {when}, and the lookup holds no approval"
        if start and approved and start < approved:
            when = utc_text(approved.isoformat())
            return f"started before the release's version was {how.format(when=when)} (9.2)."
        return ""

    return lines + chain_verdicts(env, APP_ML, runs, excuse)


def report_hash_reading(got: dict, home: tuple) -> dict | None:
    """The version the last triage report names, read against the released definition: None when
    no report was read, else ``id``, ``version``, ``reported`` (the report's hash), ``carried`` and
    ``source`` (the hash the version carries and where it was read), ``status`` (the version's,
    "(absent)" when it is gone, None when unread), ``own`` (the application's guardrail id when the
    report names another, else empty), ``written`` (the report's LastModified) and ``released``
    (read_app_genai's ``archive``)."""
    name = appgenai.TRIAGE_REPORT[0]
    report = parse_report(got["reports"].get(name))
    if report is None:
        return None
    g = report.get("guardrail") if isinstance(report.get("guardrail"), dict) else {}
    rid, version = str(g.get("id") or ""), str(g.get("version") or "")
    project = home[1]
    mine = [
        x
        for x in got["guardrails"] or []
        if project and x["name"] == appgenai.guardrail_name(project)
    ]
    tags = got["app_tags"] or {}
    status, description = got["report_version"] or (None, "")
    carried, source = "", ""
    own = mine[0]["id"] if len(mine) == 1 and rid and mine[0]["id"] != rid else ""
    if (
        mine
        and mine[0]["id"] == rid
        and tags.get(appgenai.VERSION_TAG) == version
        and tags.get(appgenai.HASH_TAG)
    ):
        carried, source = tags[appgenai.HASH_TAG], "the guardrail's tags"
    elif not own and re.fullmatch(r"[0-9a-f]{64}", description or ""):
        carried, source = description, "GetGuardrail's description"
    return {
        "id": rid,
        "version": version,
        "reported": str(g.get("sha256") or ""),
        "carried": carried,
        "source": source,
        "status": status,
        "own": own,
        "written": (got["outbox"] or {}).get(name, ("", "-"))[1],
        "released": got["archive"],
    }


def triage_line(what: str, report: dict, written: str) -> tuple:
    """The triage report read as ./aws/sandbox-ml.py's ML-11 reads it in the dev project."""
    guard = report.get("guardrail") if isinstance(report.get("guardrail"), dict) else {}
    failures = [flat(f) for f in report.get("failures") or []]
    detail = (
        f"accuracy {report.get('accuracy', '-')} against {report.get('min_accuracy', '-')}; "
        f"{report.get('answers', '-')} answers to {report.get('messages', '-')} messages, "
        f"{report.get('let_through', '-')} let through, {report.get('blocked', '-')} blocked; "
        f"guardrail {guard.get('id', '-')} version {guard.get('version', '-')}; model "
        f"{str(report.get('model') or '-').rsplit('/', 1)[-1]}; written {written}"
    )
    passed = report.get("passed")
    if passed is True:
        return ("ok", what, f"passed: {detail}")
    if failures and all(f.startswith("accuracy ") for f in failures):
        return (
            "note",
            what,
            f"{failures[0]}: the model's quality, reported and never checked ({detail}).",
        )
    if passed is False:
        listed = "; ".join(failures[:5]) or "no failure listed"
        return ("fail", what, f"not passed: {listed} ({detail}).")
    return ("fail", what, f"no verdict in the report ({detail}).")


def probe_line(what: str, report: dict, written: str) -> tuple:
    """The probe's report: Staging's boundary refuses a model call that names no guardrail."""
    outcome, expected = report.get("outcome", "-"), report.get("expected", "-")
    error = f", {report['error']}" if report.get("error") else ""
    detail = f"outcome {outcome}, expected {expected}{error}; written {written}"
    if outcome == "answered":
        return (
            "fail",
            what,
            f"{detail}: a model call with no guardrail answered, which the boundary refuses "
            "(decision 22 (a)).",
        )
    if report.get("passed") is True and outcome == "refused":
        return ("ok", what, f"passed: {detail}")
    if report.get("passed") is False:
        return ("fail", what, f"not passed: {detail}.")
    return ("fail", what, f"no verdict in the report ({detail}).")


def enforced_line(env: str, got: dict, account: list) -> list:
    """The account-level configuration against Stage 17 decision 27 (a): one configuration, naming
    a READY published version of the account's guardrail, COMPREHENSIVE for the system prompt and
    the messages, on every model."""
    lines: list = []
    what = f"{env}: the account-level guardrail configuration"
    name = appgenai.account_guardrail_name(env)
    configs = got["enforced"]
    if configs is None:
        return [("note", what, "ListEnforcedGuardrailsConfiguration did not answer (section 16).")]
    if not configs:
        return [
            (
                "fail",
                what,
                "empty - decision 27 (a) enforces the account's guardrail on every invocation of "
                "the account, applied 2026-11-23.",
            )
        ]
    if got["guardrails"] is None:
        return [
            (
                "note",
                what,
                f"{len(configs)} configuration(s); the guardrails unread, so which names {name} "
                "is not known.",
            )
        ]
    account_id = account[0]["id"] if account else ""
    ours = [c for c in configs if account_id and str(c.get("guardrailId")) == account_id]
    for c in configs:
        if c not in ours:
            lines.append(
                (
                    "fail",
                    f"{env}: enforced configuration {c.get('configId', '-')}",
                    f"names guardrail {c.get('guardrailId', '-')} version "
                    f"{c.get('guardrailVersion', '-')}: decision 27 (a) enforces {name} alone.",
                )
            )
    if not ours:
        if account_id:
            lines.append(("fail", what, f"no configuration names {name} ({account_id})."))
        return lines
    if len(ours) > 1:
        lines.append(
            ("fail", what, f"{len(ours)} configurations name {name}: decision 27 (a) is one.")
        )
        return lines
    c = ours[0]
    problems: list = []
    unread: list = []
    version = str(c.get("guardrailVersion") or "")
    status = got["enforced_status"].get((account_id, version))
    if not version.isdigit():
        problems.append(f"version {version or 'none'}, not a published one")
    elif status is None:
        unread.append(f"version {version}'s status")
    elif status != "READY":
        problems.append(f"version {version} is {status}")
    guarding = c.get("selectiveContentGuarding")
    modes = []
    for part in ("system", "messages"):
        mode = (guarding or {}).get(part)
        modes.append(f"{part} {mode or '-'}")
        if mode is None:
            unread.append(f"{part}'s guarding, absent from the answer")
        elif mode != "COMPREHENSIVE":
            problems.append(f"{part} {mode}, not COMPREHENSIVE")
    enforcement = c.get("modelEnforcement")
    models = "every model"
    if enforcement is not None:
        included = [str(m) for m in enforcement.get("includedModels") or []]
        excluded = [str(m) for m in enforcement.get("excludedModels") or []]
        models = ", ".join(included) or "-"
        models += f" but {', '.join(excluded)}" if excluded else ""
        if included != ["ALL"] or excluded:
            problems.append(f"models {models}: not every invocation")
    detail = (
        f"{c.get('configId', '-')}: {name} version {version or '-'}, {', '.join(modes)}, "
        f"{models}, owner {c.get('owner', '-')}, input tags {c.get('inputTags', '-')}"
    )
    if problems:
        lines.append(("fail", what, "; ".join(problems) + f" ({detail}; decision 27 (a))."))
    elif unread:
        lines.append(("note", what, f"{detail}; unread: {'; '.join(unread)}."))
    else:
        lines.append(("ok", what, detail))
    return lines


def or11_verdicts(env: str, got: dict, home: tuple, runs: dict) -> list:
    """OR-11's lines for app-genai in one target, as (verb, subject, detail) (Stage 17 step
    10.9)."""
    lines: list = []
    project = home[1]
    app_name = appgenai.guardrail_name(project) if project else ""
    account_name = appgenai.account_guardrail_name(env)
    guardrails = got["guardrails"]
    mine = [g for g in guardrails or [] if app_name and g["name"] == app_name]
    account = [g for g in guardrails or [] if g["name"] == account_name]
    report = parse_report(got["reports"].get(appgenai.TRIAGE_REPORT[0])) or {}
    reported = report.get("guardrail") if isinstance(report.get("guardrail"), dict) else {}

    if guardrails is None:
        lines.append(("note", f"{env}: guardrails", "ListGuardrails did not answer (section 16)."))
    else:
        what = f"{env}: guardrail {app_name or appgenai.GUARDRAIL_PREFIX + '<project id>'}"
        if not project:
            lines.append(("note", what, "the deployment project unread - its name is not known."))
        elif not mine:
            if reported.get("name") == app_name:
                lines.append(
                    (
                        "fail",
                        what,
                        f"absent, and the last triage report names it ({reported.get('id', '-')} "
                        f"version {reported.get('version', '-')}): a guardrail a run kept is gone.",
                    )
                )
            else:
                lines.append(
                    (
                        "note",
                        what,
                        "absent - app-genai-triage's guardrail task creates it at its first run "
                        "(10.6).",
                    )
                )
        elif len(mine) > 1:
            lines.append(("fail", what, f"{len(mine)} guardrails of the name; the task wants one."))
        else:
            g, tags = mine[0], got["app_tags"]
            if tags is None:
                lines.append(("note", what, f"{g['status']}; its tags unread (section 16)."))
            elif tags.get(PROJECT_TAG) != project:
                lines.append(
                    (
                        "fail",
                        what,
                        f"{g['status']}; tag {tags.get(PROJECT_TAG) or 'none'} - the project role "
                        "keeps a guardrail of its own project alone, by that tag.",
                    )
                )
            elif g["status"] == "FAILED":
                lines.append(("fail", what, "FAILED - read GetGuardrail's failureRecommendations."))
            elif g["status"] != "READY":
                lines.append(("note", what, f"{g['status']} - read again when it settles."))
            else:
                lines.append(
                    ("ok", what, f"READY, id {g['id']}, tagged with the deployment project")
                )
        what = f"{env}: guardrail {account_name}"
        if not account:
            lines.append(
                (
                    "fail",
                    what,
                    "absent - <env>/studio/genai.tf declares it, and the account-level "
                    "configuration enforces it (decision 27 (a)).",
                )
            )
        elif account[0]["status"] == "READY":
            lines.append(("ok", what, f"READY, id {account[0]['id']}"))
        elif account[0]["status"] == "FAILED":
            lines.append(("fail", what, "FAILED - read GetGuardrail's failureRecommendations."))
        else:
            lines.append(("note", what, f"{account[0]['status']} - read again when it settles."))
        for g in guardrails:
            if g["name"] in (app_name, account_name):
                continue
            sub = f"{env}: guardrail {g['name']}"
            if not project and g["name"].startswith(appgenai.GUARDRAIL_PREFIX):
                lines.append(
                    (
                        "note",
                        sub,
                        f"{g['status']}, id {g['id']}: the deployment project unread, so "
                        "whether it is the application's is not known.",
                    )
                )
            else:
                lines.append(
                    (
                        "fail",
                        sub,
                        f"{g['status']}, id {g['id']}: no release explains it - a target holds the "
                        "application's guardrail and the account's alone (decision 24 (b)).",
                    )
                )

    reading = report_hash_reading(got, home)
    what = f"{env}: the version the last triage report names"
    if reading is not None:
        ref = f"{reading['id'] or '-'} version {reading['version'] or '-'}"
        released = reading["released"]
        if not (reading["id"] and reading["version"]):
            lines.append(("note", what, "the report names no guardrail version."))
        elif reading["status"] == "(absent)":
            lines.append(("note", what, f"{ref} is gone - read again after the next run."))
        elif reading["own"]:
            lines.append(
                (
                    "fail",
                    what,
                    f"{ref} is not the application's guardrail, {reading['own']}: the triage "
                    "ran under another one (decision 24 (b)).",
                )
            )
        elif not reading["carried"]:
            state = "unread (section 16)" if reading["status"] is None else "no hash"
            lines.append(
                (
                    "note",
                    what,
                    f"{ref}: {state} in the guardrail's tags or the version's description.",
                )
            )
        elif reading["reported"] and reading["carried"] != reading["reported"]:
            lines.append(
                (
                    "fail",
                    what,
                    f"{ref} carries {short_hash(reading['carried'])} by {reading['source']}, the "
                    f"report names {short_hash(reading['reported'])}: the version is not the "
                    "definition the run kept.",
                )
            )
        else:
            ref += f" carries {short_hash(reading['carried'])} by {reading['source']}"
            if got["code"] is None:
                lines.append(
                    ("note", what, f"{ref}; the archive's listing did not answer (section 16).")
                )
            elif released is None:
                lines.append(
                    (
                        "note",
                        what,
                        f"{ref}; no {appgenai.ARCHIVE_NAME} under shared/{appgenai.CODE_PREFIX}: "
                        "the released definition is not read.",
                    )
                )
            elif released[2] is None:
                lines.append(("note", what, f"{ref}; the released archive unread (section 16)."))
            elif released[2] == "":
                lines.append(
                    (
                        "note",
                        what,
                        f"{ref}; the released archive carries no {appgenai.ARCHIVE_DEFINITION}.",
                    )
                )
            elif released[2] == reading["carried"]:
                lines.append(("ok", what, f"{ref}, the released definition's"))
            else:
                deployed, written = parse_time(released[1]), parse_time(reading["written"])
                mismatch = (
                    f"{ref}; the definition in {released[0]}, written {utc_text(released[1])}, hashes "
                    f"to {short_hash(released[2])}"
                )
                if deployed and written and deployed <= written:
                    lines.append(
                        (
                            "fail",
                            what,
                            f"{mismatch}, before the report of {utc_text(reading['written'])}: the "
                            "run's guardrail is not the release's (decision 24 (b)).",
                        )
                    )
                else:
                    lines.append(
                        (
                            "note",
                            what,
                            f"{mismatch}, after the report of {utc_text(reading['written'])}: the next "
                            "run publishes it.",
                        )
                    )

    lines += enforced_line(env, got, account)

    what = f"{env}: inference profile {appgenai.profile_name(env)}"
    profiles = got["profiles"]
    profile = profiles[0] if profiles and len(profiles) == 1 else None
    expected = appgenai.model_arn(appgenai.MODEL, context.REGION)
    if profiles is None:
        lines.append(("note", what, "ListInferenceProfiles did not answer (section 16)."))
    elif not profiles:
        lines.append(
            ("fail", what, "absent - <env>/studio/genai.tf declares it, and MODEL_ID names it.")
        )
    elif profile is None:
        lines.append(("fail", what, f"{len(profiles)} profiles of the name; MODEL_ID names one."))
    else:
        arns = sorted({str(m.get("modelArn") or "") for m in profile.get("models") or []})
        pid = profile.get("inferenceProfileId", "-")
        if arns == [expected]:
            lines.append(
                (
                    "ok",
                    what,
                    f"{profile.get('status', '-')}, id {pid}; {appgenai.MODEL} in "
                    f"{context.REGION} alone (decision 23 (a))",
                )
            )
        else:
            listed = ", ".join(f"{a.rsplit('/', 1)[-1]} in {arn_region(a)}" for a in arns)
            lines.append(
                (
                    "fail",
                    what,
                    f"{listed or 'no model'} - decision 23 (a) keeps {appgenai.MODEL} inside "
                    f"{context.REGION}.",
                )
            )
    record = got["variables"]
    sub = f"{env}: app-genai's MODEL_ID"
    if record["state"] == "bad":
        lines.append(("fail", sub, f"{record['name']} is no JSON object."))
    elif record["state"] != "read":
        lines.append(("note", sub, f"{record['name']} {record['state']} - the deploy writes it."))
    elif profile is not None:
        model_id = record["values"].get("MODEL_ID", "")
        if model_id == profile.get("inferenceProfileArn"):
            lines.append(("ok", sub, f"the profile {profile.get('inferenceProfileId', '-')}"))
        else:
            lines.append(
                (
                    "fail",
                    sub,
                    f"{model_id or 'absent'}, not the profile "
                    f"{profile.get('inferenceProfileArn')}: the triage calls another model or "
                    "none.",
                )
            )
    else:
        lines.append(
            ("note", sub, "not compared: the profile is not read as one (its line above).")
        )

    for region, mode in sorted(got["retention"].items()):
        sub = f"{env}: retention mode in {region}"
        if mode is None:
            lines.append(("note", sub, "unread (section 16)."))
        elif mode != "none":
            lines.append(
                (
                    "fail",
                    sub,
                    f"{mode} - 10.5 declared none in each Region a call can be served in, and a "
                    "call served here runs under the model's default (INV-18).",
                )
            )
        elif got["regions_read"]:
            lines.append(("ok", sub, "none, a Region the profile's model is served in"))
        else:
            lines.append(
                ("note", sub, "none; the profile unread, so its other Regions are not known.")
            )

    def excuse(workflow: str, r: dict) -> str:
        """Why a triage chain's failed execution is the model's quality, "" when it is not."""
        name = appgenai.TRIAGE_REPORT[0]
        written = parse_time((got["outbox"] or {}).get(name, ("", ""))[1])
        start = parse_time(r["start"])
        failures = [flat(f) for f in report.get("failures") or []]
        if (
            workflow == "triage"
            and written
            and start
            and written >= start
            and failures
            and all(f.startswith("accuracy ") for f in failures)
        ):
            return (
                f"its report fails on {failures[0]} alone: the model's quality, reported and "
                "never checked."
            )
        return ""

    lines += chain_verdicts(env, APP_GENAI, runs, excuse)

    reports = [appgenai.TRIAGE_REPORT]
    if "probe" in APP_CHAINS[env][APP_GENAI]:
        reports.append(appgenai.PROBE_REPORT)
    for name, workflow in reports:
        what = f"{env}: shared/{appgenai.OUTBOX}{name}"
        if not shared_prefix(home):
            lines.append(("note", what, "the deployment project unread - nothing to list."))
        elif got["outbox"] is None:
            lines.append(("note", what, "the outbox listing did not answer (section 16)."))
        elif name not in got["outbox"]:
            lines.append(("note", what, f"absent - {workflow}'s run writes it (10.6)."))
        else:
            text = got["reports"].get(name)
            written = utc_text(got["outbox"][name][1])
            parsed = parse_report(text)
            if text is None:
                lines.append(("note", what, "unread (section 16)."))
            elif parsed is None:
                lines.append(("fail", what, f"written {written}, and no JSON object."))
            elif name == appgenai.PROBE_REPORT[0]:
                lines.append(probe_line(what, parsed, written))
            else:
                lines.append(triage_line(what, parsed, written))
    return lines


def main(argv: list) -> int:
    cmdline.check(argv, __doc__)
    ctx = context.locate(__file__)
    out_path = ctx.out_file(OUT_NAME)
    out_label = ctx.out_label(OUT_NAME)

    selected, source = profiles.select(argv)

    errors = ErrorLog()
    callers = profiles.preflight(selected, errors, out_label=out_label)
    live = [c.profile for c in callers if c.live]
    checks = Checks()

    measured = [(env, p) for env, p in ORCH_ENVS if p in live]
    prod_live = PROD_PROFILE in live

    def cli_for(profile: str) -> AwsCli:
        return AwsCli(profile=profile, region=context.REGION, errors=errors, echo_profile=True)

    def logerr(profile: str, what: str, err: str) -> None:
        errors.entries.append(f"[{profile}] aws {what}\n    {head2(err)}")

    # ------------------------------------- the serverless workflows (Staging, Production)
    workflows: dict = {}  # env -> {name -> detail}
    for env, p in measured:
        note(f"measuring {p} (serverless workflows) ...")
        workflows[env] = read_workflows(
            cli_for(p), env, lambda what, err, p=p: logerr(p, what, err)
        )

    # ------------------- the execution roles: each workflow's project role, release T's roles
    proj_roles: dict = {}  # env -> {role name -> read_project_role() or None}
    release_t_roles: dict = {}  # env -> [role] or None when unread
    for env, p in measured:
        cli = cli_for(p)
        proj_roles[env] = {}
        for d in workflows[env].values():
            role = d["role"].rsplit("/", 1)[-1]
            if role and role not in proj_roles[env]:
                proj_roles[env][role] = read_project_role(cli, role)
        release_t_roles[env] = read_release_t_roles(cli, env)

    # ------------------------------------------ log groups and retention (D28 item 5)
    lg_rows: list = []  # (env, log group, retention)
    for env, p in measured:
        res = cli_for(p).run(
            "logs",
            "describe-log-groups",
            "--log-group-name-prefix",
            AUTO_LOG_PREFIX,
            "--query",
            "logGroups[].[logGroupName,retentionInDays]",
            "--output",
            "json",
        )
        for gname, days in _json(res, []):
            lg_rows.append((env, str(gname), str(days) if days else "(never expires)"))

    # ------------------------------ the EventBridge rules: failures + model approval
    rule_rows: list = []  # (env, rule, state)
    rule_patterns: dict = {}  # (env, rule) -> the parsed event pattern
    all_rules: dict = {}  # env -> {rule: state}, for the chain layer's rules (OR-9)
    for env, p in measured:
        res = cli_for(p).run(
            "events",
            "list-rules",
            "--query",
            "Rules[].[Name,State,EventPattern]",
            "--output",
            "json",
            log=False,
        )
        all_rules[env] = {}
        for rname, state, pattern in _json(res, []):
            all_rules[env][str(rname)] = str(state)
            if wf_frag(env) in str(rname) or (env == "prod" and str(rname) == APPROVAL_RULE):
                rule_rows.append((env, str(rname), str(state)))
                try:
                    rule_patterns[(env, str(rname))] = json.loads(pattern or "{}")
                except ValueError:
                    rule_patterns[(env, str(rname))] = {}

    # ----------------------------------------- the chain layer (steps 3.4-3.7, D41)
    chains: dict = {}  # env -> read_chain_layer()
    for env, p in measured:
        note(f"measuring {p} (the chain layer) ...")
        chains[env] = read_chain_layer(cli_for(p), env, all_rules.get(env, {}))

    # ------------------ app-ml and app-genai in each target (Stage 17 steps 9.9 and 10.9)
    # Every workflow the CLI deploys into a target runs as the deployment project's role, whose
    # tags name the project and its domain: the home of both applications' objects.
    homes: dict = {}  # env -> (domain id, project id), ("", "") when no workflow's role was read
    chain_runs: dict = {}  # env -> read_last_executions()
    ml_got: dict = {}  # env -> read_app_ml()
    genai_got: dict = {}  # env -> read_app_genai()
    for env, p in measured:
        cli = cli_for(p)
        note(f"measuring {p} (app-ml and app-genai) ...")
        found = [
            project_home(proj_roles[env].get(d["role"].rsplit("/", 1)[-1]))
            for d in workflows[env].values()
            if d["cli"]
        ]
        homes[env] = next((h for h in found if h[0] and h[1]), ("", ""))
        names = [chain_name(env, app, w) for app, ws in APP_CHAINS[env].items() for w in ws]
        chain_runs[env] = read_last_executions(cli, chains[env], names)
        ml_got[env] = read_app_ml(cli, env, homes[env])
        genai_got[env] = read_app_genai(
            cli,
            env,
            homes[env],
            lambda region, p=p: AwsCli(profile=p, region=region, errors=errors, echo_profile=True),
        )
    # The checkout's definition, printed beside the released one: a release carries the definition
    # of its tag, which the checkout may have moved past.
    try:
        checkout = json.loads(
            (ctx.repo_root / appgenai.CHECKOUT_DEFINITION).read_text(encoding="utf-8")
        )
        checkout_hash = appgenai.definition_hash(checkout) if isinstance(checkout, dict) else ""
    except (OSError, ValueError):
        checkout_hash = ""

    # ----------------- provisioned MWAA environments - the absence reading (every account)
    env_rows: list = []  # (profile, environment name)
    env_unread: list = []  # profiles whose listing did not answer
    for p in live:
        note(f"measuring {p} (provisioned MWAA environments) ...")
        res = cli_for(p).run(
            "mwaa",
            "list-environments",
            "--query",
            "Environments",
            "--output",
            "json",
            log=False,
            tolerate="AccessDenied|explicit deny",
        )
        if res.tolerated or not res.ok:
            if not res.ok:
                logerr(p, "mwaa list-environments", res.stderr)
            env_unread.append(p)
            continue
        for name in _json(res, []):
            env_rows.append((p, str(name)))

    # ------------------------- the service-linked role (Lesson 17 - the 0.3/1.6 pair)
    slr_rows: list = []  # (env, state)
    for env, p in measured:
        res = cli_for(p).run(
            "iam",
            "get-role",
            "--role-name",
            SLR_NAME,
            "--query",
            "Role.CreateDate",
            "--output",
            "text",
            log=False,
            tolerate="NoSuchEntity",
        )
        if res.tolerated:
            state = "absent (the pre-CreateWorkflow baseline - step 0.3)"
        elif res.ok:
            state = f"present, created {utc_text(res.stdout.strip())}"
        else:
            state = "(read failed)"
        slr_rows.append((env, state))

    # ------- the registry record in each target: who proposed, who approved (Stage 17 decision 16 (b))
    reg_rows: list = []  # (env, time, event, the caller's role)
    reg_events: dict = {}  # env -> [(event name, CloudTrail event)]
    reg_unread: dict = {}  # env -> event names whose history was not read to its last page
    for env, p in measured:
        cli = cli_for(p)
        note(f"measuring {p} (registry events) ...")
        reg_events[env] = []
        reg_unread[env] = []
        for ev_name in ("CreateModelPackage", "UpdateModelPackage"):
            listing = cli.pages(
                "cloudtrail",
                "lookup-events",
                "--lookup-attributes",
                f"AttributeKey=EventName,AttributeValue={ev_name}",
                "--max-results",
                str(LOOKUP_MAX),
            )
            if not listing.complete:
                reg_unread[env].append(ev_name)
            for item in listing.items("Events"):
                try:
                    ev = json.loads(item.get("CloudTrailEvent") or "")
                except (TypeError, ValueError):
                    continue
                reg_events[env].append((ev_name, ev))
                parts = str((ev.get("userIdentity") or {}).get("arn") or "(unknown)").split("/")
                role = parts[1] if len(parts) > 2 else parts[-1]
                when = str(ev.get("eventTime") or "-")
                reg_rows.append((env, when, ev_name, role[:48]))

    # ----------------- the blueprint configurations, read where they live (each Sandbox)
    bp_rows: list = []  # (profile, blueprint name, enabled regions)
    for p in [q for q in live if q.startswith(SANDBOX_PREFIX)]:
        cli = cli_for(p)
        note(f"measuring {p} (blueprint configurations) ...")
        res = cli.run(
            "datazone",
            "list-domains",
            "--query",
            "items[?domainVersion=='V2'].id | [0]",
            "--output",
            "text",
            log=False,
        )
        domain_id = res.stdout.strip() if res.ok and res.stdout.strip() != "None" else ""
        if domain_id:
            res = cli.run(
                "datazone",
                "list-environment-blueprint-configurations",
                "--domain-identifier",
                domain_id,
                "--output",
                "json",
                log=False,
            )
            for c in _json(res, {}).get("items", []):
                bpid = c.get("environmentBlueprintId", "?")
                r = cli.run(
                    "datazone",
                    "get-environment-blueprint",
                    "--domain-identifier",
                    domain_id,
                    "--identifier",
                    bpid,
                    "--query",
                    "name",
                    "--output",
                    "text",
                    log=False,
                )
                name = r.stdout.strip() if r.ok else str(bpid)
                bp_rows.append((p, name, " ".join(c.get("enabledRegions", []) or ["-"])))

    # -------------------------------------------------------------------------- the checks

    # OR-1: every workflow of a deployment target is the CLI's in the account's deployment project,
    # and rests READY with no cron. Release F's deploys created them in both targets on 2026-11-16,
    # and they stay between sittings, so an absence is a deletion.
    for env, _p in measured:
        if not workflows[env]:
            checks.fail(
                "OR-1",
                f"{env}: the workflows",
                f"none - the CLI creates them at a deploy into {DEPLOY_PROJECTS[env]}, and "
                "release F's created them in both targets on 2026-11-16 (Stage 19).",
            )
            continue
        for name, d in workflows[env].items():
            if not d["cli"]:
                checks.fail(
                    "OR-1",
                    f"{env}: {name}",
                    f"not a workflow the CLI composes for {DEPLOY_PROJECTS[env]} (no "
                    f"{cli_frag(env)} in its name): release T's orchestration/ slice creates "
                    f"{wf_frag(env)}* workflows, and holds nothing in either target.",
                )
            elif d["status"] != "READY":
                checks.note(
                    "OR-1",
                    f"{env}: {name}",
                    f"status {d['status']} - mid-transition; re-run once it settles.",
                )
            elif d["cron"] != "-":
                checks.fail(
                    "OR-1",
                    f"{env}: {name}",
                    f"cron {d['cron']} - a chain's schedule starts every production "
                    "workflow (Stage 10 decision 13).",
                )
            else:
                checks.ok(
                    "OR-1",
                    f"{env}: {name}",
                    f"READY, trigger {d['trigger']}, cron {d['cron']}",
                )

    def home_of(env: str, d: dict) -> tuple:
        return project_home(proj_roles[env].get(d["role"].rsplit("/", 1)[-1]))

    # OR-2: every workflow logs to the group the CLI names for it, and every group under
    # /aws/mwaa-serverless/ carries a retention (D28 item 5). The service creates the group with
    # none (SUP-254): EXC-25 until Stage 19 decision 27.
    for env, ws in workflows.items():
        for name, d in ws.items():
            if not (d["cli"] and d["read"]):
                continue
            domain, project = home_of(env, d)
            expected = f"{AUTO_LOG_PREFIX}{domain}-{project}/{name}" if project else ""
            lg = d["log_group"]
            what = f"logging on {env}: {name}"
            if not lg:
                checks.fail("OR-2", what, "no LogGroupName.")
            elif expected and lg != expected:
                checks.fail(
                    "OR-2", what, f"{lg} - not {expected}, the CLI's group for the workflow."
                )
            elif not expected:
                checks.note("OR-2", what, f"{lg} - its role's project was not read (section 4).")
            else:
                checks.ok("OR-2", what, lg)
    for env, gname, days in lg_rows:
        what = f"retention on {env}: {gname}"
        if days == "(never expires)":
            checks.fail(
                "OR-2",
                what,
                "none set - D28 item 5 sets one; EXC-25 until Stage 19 decision 27 is applied.",
            )
        else:
            checks.ok("OR-2", what, f"{days} days")

    # OR-3: each workflow runs as its project's role, under the project boundary, trusted by the
    # service and carrying what <env>/studio/ attaches; its NetworkConfiguration is present, in two
    # AZs, with no default route (Stage 10 step 1.2). Release T's per-workflow roles are gone.
    for env, ws in workflows.items():
        for name, d in ws.items():
            if not (d["cli"] and d["read"]):
                continue
            role = d["role"].rsplit("/", 1)[-1]
            info = proj_roles[env].get(role)
            what = f"role of {env}: {name}"
            _domain, project = project_home(info)
            if not role:
                checks.fail("OR-3", what, "no RoleArn.")
            elif info is None:
                checks.note("OR-3", what, f"{role} - get-role did not answer (section 16).")
            elif not (project and role.startswith(f"{PROJECT_ROLE_PREFIX}{project}_")):
                checks.fail(
                    "OR-3",
                    what,
                    f"{role} - not a project role: {PROJECT_ROLE_PREFIX}<project id>_<environment "
                    "id>, tagged AmazonDataZoneProject with that project id.",
                )
            elif info["boundary"] != project_boundary(env):
                checks.fail(
                    "OR-3",
                    what,
                    f"{role}: boundary {info['boundary']}, not {project_boundary(env)}.",
                )
            elif WF_PRINCIPAL not in info["services"]:
                checks.fail("OR-3", what, f"{role}: its trust does not name {WF_PRINCIPAL}.")
            elif info["attached"] is None:
                checks.note(
                    "OR-3", what, f"{role}: its managed policies were not listed (section 16)."
                )
            elif missing := [x for x in PROJECT_ROLE_POLICIES[env] if x not in info["attached"]]:
                checks.fail(
                    "OR-3",
                    what,
                    f"{role} lacks {', '.join(missing)}, which <env>/studio/ attaches: the runs "
                    "go without that grant or deny.",
                )
            else:
                checks.ok(
                    "OR-3",
                    what,
                    f"{role}: {info['boundary']}, {' '.join(PROJECT_ROLE_POLICIES[env])}",
                )
    for env, roles in release_t_roles.items():
        if roles is None:
            checks.note(
                "OR-3", f"{env}: release T's roles", "list-roles did not answer (section 16)."
            )
        for role in roles or []:
            checks.fail(
                "OR-3",
                f"{env}: role {role}",
                "release T's per-workflow role: its orchestration/ slice holds nothing in either "
                "target, and an apply of it recreates the role.",
            )
    for env, ws in workflows.items():
        for name, d in ws.items():
            if not (d["cli"] and d["read"]):
                continue
            what = f"NetworkConfiguration on {env}: {name}"
            net = d["net"]
            if not d["subnets"] or not d["sgs"]:
                checks.fail(
                    "OR-3",
                    what,
                    "absent - tasks would run in the service's VPC, outside every endpoint "
                    "policy and flow log (step 1.2; open question 12's shape).",
                )
            elif not net["ok"]:
                checks.fail(
                    "OR-3",
                    what,
                    "the subnets or their route tables did not answer - see section 16.",
                )
            elif net["defaults"]:
                routes = ", ".join(f"{s} -> {t}" for s, t in net["defaults"])
                checks.fail(
                    "OR-3",
                    what,
                    f"a default route ({routes}) - the private shape admits no NAT or IGW "
                    "route, and D38 no spoke default route (step 1.2).",
                )
            elif len(net["zones"]) < MIN_AZS:
                checks.fail(
                    "OR-3",
                    what,
                    f"{len(net['zones'])} AZ - the private shape documents two subnets in "
                    "two AZs (step 1.2).",
                )
            else:
                checks.ok(
                    "OR-3",
                    what,
                    f"{len(d['subnets'])} subnet(s) in {len(net['zones'])} AZs, no default "
                    f"route, {len(d['sgs'])} SG(s)",
                )

    # OR-4: every workflow has a failure rule matching its ARN, every rule read is ENABLED and
    # names the service's source and both run-failure detail types (Stage 10 step 3.1); the
    # approval rule is Production's (step 5.3).
    for env, ws in workflows.items():
        wf_rules = {
            r: rule_prefixes(rule_patterns.get((env, r), {}))
            for e, r, _ in rule_rows
            if e == env and r.endswith("-failed") and wf_frag(env) in r
        }
        for name, d in ws.items():
            if not d["cli"]:
                continue
            heard = sorted(
                r for r, ps in wf_rules.items() if any(d["arn"].startswith(x) for x in ps)
            )
            if heard:
                checks.ok("OR-4", f"{env}: failure rule of {name}", " ".join(heard))
            else:
                checks.fail(
                    "OR-4",
                    f"{env}: failure rule of {name}",
                    f"no {wf_frag(env)}*-failed rule matches its ARN: a failed run notifies "
                    "nobody (step 3.1).",
                )
    for env, rname, state in rule_rows:
        missing = []
        if rname.endswith("-failed") and wf_frag(env) in rname:
            pattern = rule_patterns.get((env, rname), {})
            missing = [
                t for t in FAILURE_DETAIL_TYPES if t not in _as_list(pattern.get("detail-type"))
            ]
            if _as_list(pattern.get("source")) != [WF_EVENT_SOURCE]:
                missing.append(f"source {WF_EVENT_SOURCE}")
        if state != "ENABLED":
            checks.fail("OR-4", f"{env}: rule {rname}", f"state {state} - not watching.")
        elif missing:
            checks.fail(
                "OR-4",
                f"{env}: rule {rname}",
                f"its pattern lacks {', '.join(missing)}: a rule on a detail type the service "
                "never emits is inert and reads ENABLED (step 3.1, Lesson 56).",
            )
        else:
            checks.ok("OR-4", f"{env}: rule {rname}", "ENABLED")
    if prod_live and not any(r == APPROVAL_RULE for _, r, _ in rule_rows):
        checks.note("OR-4", f"prod: rule {APPROVAL_RULE}", "absent - expected before step 5.3.")

    # OR-5: each definition is the CLI's upload, under its project's shared/ prefix in the
    # account's projects bucket.
    for env, ws in workflows.items():
        for name, d in ws.items():
            if not (d["cli"] and d["read"]):
                continue
            domain, project = home_of(env, d)
            home = f"{domain}/{project}/shared/" if project else ""
            what = f"definition of {env}: {name}"
            loc = f"s3://{d['def_bucket']}/{d['def_key']}"
            if not d["def_bucket"]:
                checks.fail("OR-5", what, "no DefinitionS3Location.")
            elif d["def_bucket"] != PROJECT_BUCKETS[env] or not (
                home and d["def_key"].startswith(home)
            ):
                place = home or "<domain id>/<project id>/shared/"
                checks.fail("OR-5", what, f"{loc} - outside s3://{PROJECT_BUCKETS[env]}/{place}.")
            else:
                checks.ok("OR-5", what, loc)

    # OR-6: no provisioned MWAA environment in any account read - 0.29 USD/h each. The
    # preventive half is DenyProvisionedMwaa on the root SCP (step 4.3); this is the reading.
    if env_rows:
        for p, name in env_rows:
            checks.fail(
                "OR-6",
                f"MWAA environment in {p}",
                f"{name} - a standing environment fee (PRICING 1.1); provisioned MWAA left "
                "the plan with D7's amendment (step 4.3).",
            )
    elif len(live) > len(env_unread):
        checks.ok(
            "OR-6",
            "provisioned MWAA environments",
            f"none in {len(live) - len(env_unread)} account(s) read",
        )
    if env_unread:
        checks.note(
            "OR-6",
            "provisioned MWAA environments",
            f"not read in {', '.join(env_unread)} - an unread account is not an empty one.",
        )

    # OR-7: version churn against the 50-version quota (risk 4).
    for env, ws in workflows.items():
        for name, d in ws.items():
            try:
                n = int(d["versions"])
            except (TypeError, ValueError):
                continue
            what = f"versions of {env}: {name}"
            if n >= VERSION_WARN:
                checks.fail("OR-7", what, f"{n}/{VERSION_QUOTA} - the quota is close (risk 4).")
            else:
                checks.ok("OR-7", what, f"{n}/{VERSION_QUOTA}")

    # OR-8: each target's registry writes read back as Stage 17 decision 16 (b) shapes them: a
    # version proposed PendingManualApproval by a deployment project's role, approved by the
    # target's deploy role.
    approvals = {env: approvals_by_version(events) for env, events in reg_events.items()}
    for env, events in reg_events.items():
        for verb, subject, detail in registry_verdicts(
            env, REGISTRY_APPROVERS[env], events, reg_unread[env]
        ):
            getattr(checks, verb)("OR-8", subject, detail)

    # OR-9: the chain layer (steps 3.4-3.7), <env>/chains/'s since 2026-11-16, whose machines start
    # the CLI's workflows. Every base piece, each machine's schedule and failure rule, and each
    # role's one service, no managed policy and no job or data action are required: the module
    # gives the roles no boundary, so what their inline policies allow is all they allow.
    for env, layer in chains.items():
        if layer["unread"]:
            checks.note(
                "OR-9",
                f"{env}: the chain layer",
                f"{', '.join(layer['unread'])} did not answer - an unread piece is not an absent one.",
            )
        if not layer["group"]:
            checks.fail(
                "OR-9", f"{env}: schedule group", f"awsds-{env}-chains is absent (step 3.4)."
            )
        if not layer["log_retention"]:
            checks.fail(
                "OR-9",
                f"{env}: the machines' log group",
                f"/aws/vendedlogs/states/awsds-{env}-chains is absent (step 3.4).",
            )
        elif layer["log_retention"] == "(never expires)":
            checks.fail(
                "OR-9", f"{env}: the machines' log group", "no retention - D28 item 5 sets one."
            )
        for role, found in layer["roles"].items():
            service = CHAIN_ROLES[role.split(f"awsds-{env}-", 1)[1]]
            if found is None:
                checks.fail("OR-9", f"{env}: role {role}", "absent (step 3.4).")
                continue
            btail, services, forbidden, attached = found
            if services != [service]:
                checks.fail(
                    "OR-9",
                    f"{env}: role {role}",
                    f"trust names {' '.join(services) or 'no service'}, not {service} alone.",
                )
            elif attached:
                checks.fail(
                    "OR-9",
                    f"{env}: role {role}",
                    f"carries {' '.join(attached)}: the module attaches no managed policy, and "
                    "this reading covers the inline ones alone (Lesson 72).",
                )
            elif forbidden:
                checks.fail(
                    "OR-9",
                    f"{env}: role {role}",
                    f"allows {' '.join(forbidden)} - a chain role touches no job and no data.",
                )
            else:
                checks.ok(
                    "OR-9",
                    f"{env}: role {role}",
                    f"{service} trust, inline policies only, boundary {btail}",
                )
        if not layer["machines"] and not layer["unread"]:
            checks.fail(
                "OR-9",
                f"{env}: the chains",
                f"no {chain_frag(env)}* state machine: nothing starts the workflows (step 3.5).",
            )
        for machine, (schedule, rule) in layer["machines"].items():
            if schedule == "(none)":
                checks.fail(
                    "OR-9",
                    f"{env}: chain {machine}",
                    f"no schedule {machine} in awsds-{env}-chains (step 3.5).",
                )
            elif rule != "ENABLED":
                checks.fail(
                    "OR-9",
                    f"{env}: chain {machine}",
                    f"failure rule {machine}-failed is {rule} (step 3.7).",
                )
            else:
                checks.ok(
                    "OR-9", f"{env}: chain {machine}", f"schedule {schedule}, failure rule ENABLED"
                )

    # OR-10: app-ml in each target (Stage 17 step 9.9): its scoring jobs against the stage's
    # variables, the lint's settings and the project tag; no training job, no model it leaves
    # older than a day and no endpoint outside an endpoint run; the registry's versions, the
    # deployed model and the version carrying it; the chains' last executions. Released in both
    # targets on 2026-11-23 (R2), so a reading its release has not produced yet is a note.
    now = datetime.now(timezone.utc)
    for env, got in ml_got.items():
        for verb, subject, detail in or10_verdicts(
            env, got, homes[env], chain_runs[env], now, approvals.get(env)
        ):
            getattr(checks, verb)("OR-10", subject, detail)

    # OR-11: app-genai in each target (Stage 17 step 10.9): its guardrail and the version the last
    # triage report names against the released definition, no other guardrail but the account's,
    # the account-level configuration against decision 27 (a), the profile and MODEL_ID, the
    # retention mode in each Region of the profile, the chains' last executions and the reports.
    for env, got in genai_got.items():
        for verb, subject, detail in or11_verdicts(env, got, homes[env], chain_runs[env]):
            getattr(checks, verb)("OR-11", subject, detail)

    # ---------------------------------------------------------------------- the report
    wf_table = [
        (env, name, d["status"], d["trigger"], d["cron"], d["encryption"], d["versions"])
        for env, ws in workflows.items()
        for name, d in ws.items()
    ]
    net_table = [
        (env, name, *row)
        for env, ws in workflows.items()
        for name, d in ws.items()
        for row in d["net"]["rows"]
    ]
    run_rows = [
        (env, name, *run)
        for env, ws in workflows.items()
        for name, d in ws.items()
        for run in d["runs"]
    ]
    role_table = []  # (env, workflow, role, boundary, project, managed policies of this estate)
    def_table = []  # (env, workflow, definition, snapshot)
    for env, ws in workflows.items():
        for name, d in ws.items():
            role = d["role"].rsplit("/", 1)[-1]
            info = proj_roles.get(env, {}).get(role)
            mine = [x for x in (info or {}).get("attached") or [] if x.startswith("awsds-")]
            role_table.append(
                (
                    env,
                    name,
                    role or "-",
                    info["boundary"] if info else "(unread)",
                    project_home(info)[1] or "-",
                    " ".join(mine) or "-",
                )
            )
            if d["def_bucket"]:
                def_table.append(
                    (env, name, f"s3://{d['def_bucket']}/{d['def_key']}", d["snapshot"])
                )
    with open(out_path, "w", encoding="utf-8") as stream:
        rep = Report(stream)

        rep.banner("ORCHESTRATION - the Stage 10 evidence: workflows, roles, rules, runs")
        rep.text(f"""generated : {context.utc_stamp()}
profiles  : {source}
region    : {context.REGION}
produced  : aws/orchestration.py   (index: aws/INDEX.md)

SECTIONS
  1. Which accounts were measured, and as whom
  2. The serverless workflows (Staging, Production)
  3. The workflows' network: subnets, AZs, route tables
  4. The workflows' execution roles: the project's role, its boundary and policies
  5. Log groups and retention (D28 item 5)
  6. The EventBridge rules, and the chain layer above the workflows
  7. Recent runs
  8. Provisioned MWAA environments - the absence reading
  9. The service-linked role, and the definitions
 10. The registry record: who proposed, who approved (Stage 17 decision 16 (b))
 11. The blueprint configurations in each Sandbox
 12. app-ml in the targets (OR-10)
 13. app-genai in the targets (OR-11)
 14. CHECKS
 15. The accounts nothing here is measuring
 16. Calls that failed

HOW TO READ THIS FILE
  - The workflows are the CI/CD CLI's, created in each account's deployment project
    at a deploy, and they stay between sittings: an absent workflow is a deleted one.
    A workflow outside that contract is release T's or a hand's (OR-1).
  - A provisioned MWAA environment must not appear at rest (OR-6). A group under
    /aws/mwaa-serverless/ with no retention fails OR-2, expected while EXC-25 stands.
  - OR-10 and OR-11 read what Stage 17's two applications leave in each target. A
    reading a release or a run has not produced yet is a note, never a pass.
  - This is a control-plane reading. Whether a chain's schedule fires unattended or
    a failure rule notifies is behavioural, the stage's own proofs (Lesson 20).
  - Every time is UTC, whatever zone the CLI printed it in.

THIS FILE IS NOT VERSIONED (aws/output/ is in .gitignore) AND CONTAINS ACCOUNT IDS.
Do not copy one into a tracked file.""")

        # ==============================================================================
        rep.h1("1. Which accounts were measured, and as whom")
        rep.text("""A profile is an (account, permission set) pair; every awsds-* profile here resolves
to the infrastructure user. A `(failed)` row is a profile that did not authenticate,
never a compliant one.

""")
        rep.tabulate(
            ["PROFILE\tACCOUNT\tCALLER ARN"]
            + [f"{c.profile}\t{c.account or '-'}\t{c.arn or '(failed)'}" for c in callers]
        )

        # ==============================================================================
        rep.h1("2. The serverless workflows (Staging, Production)")
        for env, p in ORCH_ENVS:
            if p not in live:
                rep.line(f"{env}: {p} was not measured.")
            elif not workflows.get(env):
                rep.line(f"{env}: no workflow (OR-1).")
        if wf_table:
            rep.line()
            rep.tabulate(
                ["ENV\tNAME\tSTATUS\tTRIGGER\tCRON\tENCRYPTION\tVERSIONS"]
                + ["\t".join(r) for r in wf_table]
            )
        rep.text("""
The CLI creates or updates each workflow at a deploy into the account's deployment
project, Staging's leg first, and names it <application>_<project>_<workflow>; its
ARN carries a suffix the service generates. The cron column reads "-" for every
workflow here: a chain's Scheduler schedule starts each one, the pause is that
schedule's state (Stage 10 decision 13, OR-9), and a workflow with no schedule
carries TriggerMode manual_only. Production's warehouse workflow has no Staging
twin: Staging has no warehouse (Stage 19 decision 16 (b)).""")

        # ==============================================================================
        rep.h1("3. The workflows' network: subnets, AZs, route tables")
        if net_table:
            rep.tabulate(
                ["ENV\tWORKFLOW\tSUBNET\tAZ ID\tNAME\tROUTE TABLE"]
                + ["\t".join(r) for r in net_table]
            )
        else:
            rep.line("No workflow subnet to read.")
        rep.text("""
The private-routing shape (step 1.2): two private subnets in two AZs, no route to
a NAT device or an internet gateway, endpoints for logs, monitoring and kms. OR-3
fails on any 0.0.0.0/0 or ::/0 route in these tables; a subnet with no explicit
association is read against its VPC's main table.""")

        # ==============================================================================
        rep.h1("4. The workflows' execution roles: the project's role, its boundary and policies")
        if role_table:
            rep.tabulate(
                ["ENV\tWORKFLOW\tROLE\tBOUNDARY\tPROJECT\tAWSDS POLICIES"]
                + ["\t".join(r) for r in role_table]
            )
        else:
            rep.line("No workflow, so no execution role.")
        for env, roles in release_t_roles.items():
            for role in roles or []:
                rep.line(f"{env}: release T's role {role} exists (OR-3).")
        rep.text(f"""
A workflow the CLI creates runs as its project's role, the Tooling environment's,
tagged AmazonDataZoneProject and AmazonDataZoneDomain. The contract: a role named
for that project, under awsds-<env>-project-boundary, whose trust names
{WF_PRINCIPAL}, carrying what <env>/studio/ attaches (the
workflows' grant, the person-session deny and, in Production, the warehouse load).
The AWS managed policies on the role are not listed. Release T ran each workflow as
a role of its own, awsds-<env>-wf-*; OR-3 fails on one.""")

        # ==============================================================================
        rep.h1("5. Log groups and retention (D28 item 5)")
        if lg_rows:
            rep.tabulate(["ENV\tLOG GROUP\tRETENTION (DAYS)"] + ["\t".join(r) for r in lg_rows])
        else:
            rep.line(f"No group under {AUTO_LOG_PREFIX}.")
        rep.text("""
The CLI names each workflow's group /aws/mwaa-serverless/<domain id>-<project id>/<workflow>
in CreateWorkflow, the service creates it with no retention, and the group outlives
its workflow (SUP-254). OR-2 fails on every group here with no retention; EXC-25
expects it until Stage 19 decision 27 is applied.""")

        # ==============================================================================
        rep.h1("6. The EventBridge rules, and the chain layer above the workflows")
        if rule_rows:
            rep.tabulate(["ENV\tRULE\tSTATE"] + ["\t".join(r) for r in rule_rows])
        else:
            rep.line("No awsds-<env>-wf-* or model-approval rule (pre-step-3.1/5.3).")
        rep.line()
        chain_table = []
        for env, layer in chains.items():
            chain_table.append(
                (env, f"awsds-{env}-chains", "group", "present" if layer["group"] else "absent")
            )
            chain_table.append(
                (
                    env,
                    f"/aws/vendedlogs/states/awsds-{env}-chains",
                    "log group",
                    layer["log_retention"] or "absent",
                )
            )
            for role, found in layer["roles"].items():
                reading = f"boundary {found[0]}, {len(found[3])} managed" if found else "absent"
                chain_table.append((env, role, "role", reading))
            for machine, (schedule, rule) in layer["machines"].items():
                chain_table.append((env, machine, "chain", f"schedule {schedule}, rule {rule}"))
        if chain_table:
            rep.tabulate(["ENV\tNAME\tPIECE\tREADING"] + ["\t".join(r) for r in chain_table])
        rep.text("""
A chain's state machine finds each workflow by name, starts it with the
application's stage variables, which it reads from
/datascience/<env>/applications/<application>/stage-variables, and waits for the
run; its Scheduler schedule starts the machine, and the schedule's state is the
pause lever (steps 3.4-3.7, D41). Staging's schedules are DISABLED by design
(Stage 10 decision 19), and Production's between sittings since 2026-10-25, since a
run needs workloads-egress/'s [E] endpoints; a sitting that wants the scheduled
runs turns them on by a commit (step 6.1). A failure rule passes OR-4 only when its
pattern names both MWAA Serverless run-failure detail types the service emits.""")

        # ==============================================================================
        rep.h1("7. Recent runs")
        if run_rows:
            rep.tabulate(
                ["ENV\tWORKFLOW\tRUN\tTYPE\tSTATUS\tSTARTED"]
                + ["\t".join(r) for r in run_rows[:40]]
            )
            if len(run_rows) > 40:
                rep.line(f"... and {len(run_rows) - 40} more row(s).")
        else:
            rep.line("No recorded run.")
        rep.text("""
A run a chain's machine starts reads ON_DEMAND, the type of a StartWorkflowRun
call, scheduled runs included (verification xxiv, read 2026-10-25); the unattended
proof is CloudTrail's StartExecution by the Scheduler's role. The type
is read per run with get-workflow-run: list-workflow-runs returns RunType null for
every run (measured 2026-10-10). Runs and their history die with the workflow: one
deleted and created again takes a new suffix and an empty history, and its log
group keeps the runs' logs (SUP-253, SUP-254).""")

        # ==============================================================================
        rep.h1("8. Provisioned MWAA environments - the absence reading")
        if env_rows:
            rep.tabulate(["PROFILE\tENVIRONMENT"] + ["\t".join(r) for r in env_rows])
        else:
            rep.line("None in any account read - the expected steady state (OR-6).")
        rep.text("""
An environment bills 0.29 USD/h (mw1.micro) for existing. Provisioned MWAA left the
plan with D7's amendment: the OnDemand Workflows blueprint is category 3, and
DenyProvisionedMwaa (step 4.3) refuses airflow:CreateEnvironment on the root SCP
once applied. This section is the reading behind that control.""")

        # ==============================================================================
        rep.h1("9. The service-linked role, and the definitions")
        if slr_rows:
            rep.tabulate(["ENV\t" + SLR_NAME] + ["\t".join(r) for r in slr_rows])
        else:
            rep.line(f"{SLR_NAME}: not measured.")
        rep.line()
        if def_table:
            rep.tabulate(
                ["ENV\tWORKFLOW\tDEFINITION\tCODE SNAPSHOTTED AT"]
                + ["\t".join(r) for r in def_table]
            )
        else:
            rep.line("No workflow definition read.")
        rep.text("""
The SLR appears at the first CreateWorkflow in each account (Lesson 17), Staging
before Production - 0.3 records the absent baseline, 1.6 the enumerated arrival.
The CLI uploads each definition under its project's shared/ prefix in the account's
projects bucket, awsds-<env>-smus-projects, and names no S3 version. The last
column is get-workflow's CodeSnapshottedAt as read, "-" where it is null. Release T's
rendered copies under applications/ in each account's outputs bucket are not read
here.""")

        # ==============================================================================
        rep.h1("10. The registry record: who proposed, who approved (Stage 17 decision 16 (b))")
        if reg_rows:
            rep.tabulate(
                ["ENV\tTIME\tEVENT\tCALLER'S ROLE"] + ["\t".join(r) for r in reg_rows[:25]]
            )
            if len(reg_rows) > 25:
                rep.line(f"... and {len(reg_rows) - 25} more event(s).")
        unread = [f"{env}: {' and '.join(names)}" for env, names in reg_unread.items() if names]
        if unread:
            rep.line(
                f"{'; '.join(unread)} not read to the last page (section 16): an absence here "
                "proves nothing."
            )
        elif not reg_events:
            rep.line("Neither target measured.")
        elif not reg_rows:
            rep.line("No Create/UpdateModelPackage event in the 90-day lookup of either target.")
        rep.text("""
A version is proposed PendingManualApproval by a deployment project's role, a task of
the application's workflow, and approved by the target's deploy role alone,
awsds-deploy-staging or awsds-deploy-prod; this is that sentence read back as
behaviour. OR-8 fails on any other caller, notes a refused call and the retired
shape, app-etl's versions registered as awsds-deploy-prod, and reads a lookup with
no write of that shape as an absence, never a pass.""")

        # ==============================================================================
        rep.h1("11. The blueprint configurations in each Sandbox")
        if bp_rows:
            rep.tabulate(["PROFILE\tBLUEPRINT\tENABLED REGIONS"] + ["\t".join(r) for r in bp_rows])
        else:
            rep.line("No Sandbox profile measured, no V2 domain, or no blueprint configuration.")
        rep.text("""
Context, not a check. A configuration is applied, and listed, from the member
account; the domain account lists none. The serverless-Workflows surface needs no
configuration of its own (6d step 4.1 found it provided by the category-1 roster),
and a Workflows row here would be the category-3 blueprint, which ./aws/studio.py
US-3 refuses. What OR-6 refuses is its consequence - a fee-bearing environment in
any account.""")

        def chain_rows(app: str) -> list:
            """The newest execution of each of an application's chains, a row per chain."""
            rows = ["ENV\tCHAIN\tNEWEST EXECUTION\tSTATUS\tSTARTED\tSTOPPED"]
            for env, runs in chain_runs.items():
                for workflow in APP_CHAINS[env][app]:
                    name = chain_name(env, app, workflow)
                    r = runs.get(name) or {"state": "unread"}
                    if r["state"] == "read":
                        row = (
                            r["execution"],
                            r["status"],
                            utc_text(r["start"]),
                            utc_text(r["stop"]),
                        )
                    else:
                        row = (f"({r['state']})", "-", "-", "-")
                    rows.append("\t".join(map(cell, (env, name, *row))))
            return rows

        # ==============================================================================
        rep.h1("12. app-ml in the targets (OR-10)")
        if not ml_got:
            rep.line("Neither target measured.")
        for env, got in ml_got.items():
            record = got["variables"]
            written = f", written {utc_text(record['written'])}" if record["written"] else ""
            rep.line(
                f"{env}: the deployment project {homes[env][1] or '(unread)'}; "
                f"{record['name']} {record['state']}{written}"
            )
        rows = []
        for env, got in ml_got.items():
            for kind, desc, _tags in got["jobs"]:
                v = job_view(kind, desc)
                rows.append((env, v["name"], kind, v["status"], v["itype"], utc_text(v["created"])))
            for name, status, created in got["training"] or []:
                rows.append((env, name, "training", status, "-", utc_text(created)))
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tJOB\tKIND\tSTATUS\tINSTANCE\tCREATED"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line("No job of app-ml read.")
        rows = []
        for env, got in ml_got.items():
            for name, created in got["models"] or []:
                rows.append((env, "model", name, "-", utc_text(created)))
            for name, status, created in got["endpoints"] or []:
                rows.append((env, "endpoint", name, status, utc_text(created)))
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tOBJECT\tNAME\tSTATUS\tCREATED"] + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line(f"No model named {ML_NAMES}* and no endpoint read.")
        rows = []
        for env, got in ml_got.items():
            for pkg in got["versions"] or []:
                m = ML_HASH.search(str(pkg.get("ModelPackageDescription") or ""))
                status = str(pkg.get("ModelApprovalStatus") or "(unread)")
                creator = ((pkg.get("CreatedBy") or {}).get("IamIdentity") or {}).get("Arn")
                event = approvals.get(env, {}).get(str(pkg.get("ModelPackageArn") or "").lower())
                last = ((pkg.get("LastModifiedBy") or {}).get("IamIdentity") or {}).get("Arn")
                setter = (
                    principal_name(event[0])
                    if event and event[2] == status
                    else f"{principal_name(last)} (last modified)"
                )
                rows.append(
                    (
                        env,
                        "/".join(str(pkg.get("ModelPackageArn") or "-").split("/")[-2:]),
                        status,
                        short_hash(m.group(1) if m else ""),
                        principal_name(creator),
                        setter if status not in (PENDING, "(unread)") else "-",
                        utc_text(pkg.get("CreationTime")),
                    )
                )
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tVERSION\tSTATUS\tSHA256\tREGISTERED BY\tSTATUS SET BY\tCREATED"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line("No registry version read.")
        rows = []
        for env, got in ml_got.items():
            for key, (size, modified) in sorted((got["bundle"] or {}).items()):
                rows.append((env, f"shared/{ML_BUNDLE}{key}", size, utc_text(modified)))
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tOBJECT\tBYTES\tLAST MODIFIED"] + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line(f"Nothing read under shared/{ML_BUNDLE}.")
        if chain_runs:
            rep.line()
            rep.tabulate(chain_rows(APP_ML))
        rep.text("""
app-ml runs in a target as the deployment project's role, its workflows started by
the chains. A deploy writes the release's model under shared/app-ml/bundle/model/;
register proposes it PendingManualApproval in awsds-<env>-model-app-ml, with the
archive's hash in the version's description and a copy under app-ml/models/sha256/;
the deploy role approves it, and score's resolve serves an Approved version alone
(Stage 17 decision 16 (b), step 9.2). OR-10 holds each scoring job to the record
of the last deploy's variables, /datascience/<env>/applications/app-ml/stage-variables,
except for a value a deploy changed after the job. A training job, a model named
app-ml-* older than a day and an endpoint outside an endpoint run fail it. A chain
fails it on its newest execution, unless that execution is the gate holding: a
score or endpoint run that failed before the release's version was Approved.""")

        # ==============================================================================
        rep.h1("13. app-genai in the targets (OR-11)")
        rows = []
        for env, got in genai_got.items():
            for g in got["guardrails"] or []:
                rows.append((env, g["name"], g["id"], g["status"], utc_text(g["updated"])))
        if rows:
            rep.tabulate(
                ["ENV\tGUARDRAIL\tID\tSTATUS\tDRAFT UPDATED"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line("No guardrail read.")
        rows = []
        for env, got in genai_got.items():
            reading = report_hash_reading(got, homes[env])
            if reading is None:
                continue
            released = reading["released"]
            rows.append(
                (
                    env,
                    reading["id"],
                    reading["version"],
                    short_hash(reading["carried"]),
                    reading["source"],
                    short_hash(reading["reported"]),
                    short_hash(released[2]) if released else "-",
                    short_hash(checkout_hash),
                )
            )
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tGUARDRAIL\tVERSION\tCARRIES\tREAD FROM\tREPORT\tRELEASED\tCHECKOUT"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line("No triage report read, so no version to read against the release.")
        rows = []
        for env, got in genai_got.items():
            for c in got["enforced"] or []:
                guarding = c.get("selectiveContentGuarding") or {}
                enforcement = c.get("modelEnforcement")
                models = "every model"
                if enforcement is not None:
                    models = ",".join(map(str, enforcement.get("includedModels") or [])) or "-"
                rows.append(
                    (
                        env,
                        c.get("configId"),
                        c.get("guardrailId"),
                        c.get("guardrailVersion"),
                        guarding.get("system"),
                        guarding.get("messages"),
                        models,
                        c.get("owner"),
                        c.get("inputTags"),
                    )
                )
        rep.line()
        if rows:
            rep.tabulate(
                [
                    "ENV\tCONFIGURATION\tGUARDRAIL\tVERSION\tSYSTEM\tMESSAGES\tMODELS\tOWNER"
                    "\tINPUT TAGS"
                ]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line("No account-level guardrail configuration read.")
        rows = []
        for env, got in genai_got.items():
            for prof in got["profiles"] or []:
                arns = sorted({str(m.get("modelArn") or "") for m in prof.get("models") or []})
                models = ", ".join(f"{a.rsplit('/', 1)[-1]} in {arn_region(a)}" for a in arns)
                rows.append(
                    (
                        env,
                        prof.get("inferenceProfileName"),
                        prof.get("inferenceProfileId"),
                        prof.get("status"),
                        models,
                    )
                )
            for region, mode in sorted(got["retention"].items()):
                rows.append((env, "retention mode", region, mode or "(unread)", "-"))
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tNAME\tID OR REGION\tSTATUS\tMODELS"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        if chain_runs:
            rep.line()
            rep.tabulate(chain_rows(APP_GENAI))
        rows = []
        for env, got in genai_got.items():
            for name, _workflow in (appgenai.TRIAGE_REPORT, appgenai.PROBE_REPORT):
                if name not in (got["outbox"] or {}):
                    continue
                size, modified = got["outbox"][name]
                report = parse_report(got["reports"].get(name))
                passed = "(unread)" if report is None else report.get("passed", "-")
                rows.append(
                    (env, f"shared/{appgenai.OUTBOX}{name}", size, utc_text(modified), passed)
                )
        rep.line()
        if rows:
            rep.tabulate(
                ["ENV\tREPORT\tBYTES\tLAST MODIFIED\tPASSED"]
                + ["\t".join(map(cell, r)) for r in rows]
            )
        else:
            rep.line(f"No report read under shared/{appgenai.OUTBOX}.")
        rep.text("""
app-genai calls Nova Lite through the account's application inference profile,
awsds-<env>-app-genai, under two guardrails: the one its guardrail task keeps,
app-genai-<project id>, and the account's own, which the account-level
configuration enforces on every invocation (Stage 17 decisions 23 (a), 24 (b) and
27 (a)). The task publishes a version when the definition's SHA-256 changes and
records the hash in the guardrail's tags. OR-11 reads the version the last triage
report names against the definition inside the released archive,
shared/app-genai/code/app-genai.zip; the checkout column is the definition this
tree carries, for information. Any other guardrail of the account fails it. The
retention mode is read in each Region the profile's model is served in. A triage
run that failed on its accuracy alone is a note: the model's quality is reported,
never checked. The probe runs in Staging alone, and passes when the boundary
refuses a call that names no guardrail.""")

        # ==============================================================================
        rep.h1("14. CHECKS")
        rep.checks_table(checks)
        n_fail = checks.n_fail()
        rep.line()
        rep.line(f"{n_fail} check(s) FAILED.")
        rep.text("""
What the checks are, and where each comes from:
  OR-1  each account's workflows exist, each the CLI's in the deployment project,
        READY with no cron (Stage 19 step 4.6, Stage 10 decision 13)
  OR-2  each workflow logs to the CLI's group for it, and every group under
        /aws/mwaa-serverless/ carries a retention (D28 item 5, SUP-254; EXC-25)
  OR-3  each workflow runs as its project's role, under the project boundary, its
        trust naming airflow-serverless, carrying <env>/studio/'s policies; no
        release T role; NetworkConfiguration set, two AZs, no default route (1.2)
  OR-4  each workflow heard by a failure rule matching its ARN; the *-failed rules
        and awsds-prod-model-approval ENABLED, each workflow rule's pattern naming
        the service's two run-failure detail types (Stage 10 3.1, 5.3)
  OR-5  definitions under the project's shared/ prefix in the account's projects
        bucket (Stage 19 step 4.6)
  OR-6  no provisioned MWAA environment in any account read (step 4.3)
  OR-7  workflow versions vs the 50-version quota (risk 4)
  OR-8  in each target, each registry version proposed PendingManualApproval by a
        project role, each approval the target's deploy role's (Stage 17 decision
        16 (b)); a lookup with no such write is a note
  OR-9  the chain layer: the group, the machines' log group with retention, the
        chain roles (one service each, no managed policy, no job or data
        action), one machine at least, each machine's schedule and failure rule
        (steps 3.4-3.7)
  OR-10 app-ml in each target: its scoring jobs against the stage's variables,
        the lint's settings and the project tag; no training job; no model
        app-ml-* older than a day; no endpoint outside an endpoint run; each
        registry version's hash, copy, registrar and status setter; the deployed
        model against model.json and the version carrying it; the chains' newest
        executions (Stage 17 step 9.9)
  OR-11 app-genai in each target: its guardrail by name and tag; the version the
        last triage report names against the released definition; no guardrail
        but it and the account's; the account-level configuration against
        decision 27 (a); the profile and its model, and MODEL_ID; the retention
        mode in each Region of the profile; the chains' newest executions; the
        triage report and, in Staging, the probe's (Stage 17 step 10.9)""")

        # ==============================================================================
        rep.h1("15. The accounts nothing here is measuring")
        rep.text("""Read this BEFORE reading section 14 as a pass.

  - Sandbox's workflows bill task-hours there and are not read here;
    ./aws/sandbox-orchestration.py reads them. OR-6 still reads Sandbox.
  - app-ml's and app-genai's dev projects are Sandbox's: ./aws/sandbox-ml.py
    reads them (ML-10, ML-11). The boundary's Bedrock exception in each target
    is ./aws/deploytargets.py's DT-14.
  - A Sandbox vended after unit 1 has no profile until one is added (D35).
  - GitLab's objects (the lint job, the approval manual job) live behind
    gitlab.awsds.internal - the stage log records them.""")

        # ==============================================================================
        rep.h1("16. Calls that failed")
        failed_calls_epilogue(rep, errors)
        rep.line()
        rep.line("Regenerate with:  ./aws/orchestration.py")

    # ------------------------------------------------------------------------------ run
    n_fail = checks.n_fail()
    note("")
    if errors:
        note(f"wrote {out_label} (some calls FAILED - see section 16)")
        return 1
    if n_fail > 0:
        note(f"wrote {out_label} ({n_fail} CHECK(S) FAILED - see section 14)")
        return 2
    note(f"wrote {out_label} (all checks passed)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
