#!/usr/bin/env -S uv run --quiet
# deploy-application.py - Stage 19 step 4.9: a release's bundle deployed into a target's deployment
# project by the SMUS CI/CD CLI, the deploy job of each promotion leg.
#
#   run:      ./scripts/deploy-application.py <account> --manifest <manifest.yaml> --bundle <app>.zip
#                 --sha256 <hex> --tag vX.Y.Z [--image-uri <uri>] [--log <file>] [--dotenv <file>]
#             ./scripts/deploy-application.py <account> --check     # the project, its values and the
#                                                                   # caller's membership; no deploy
#             ./scripts/deploy-application.py <account> --catalog-follow-up --manifest ... --bundle ...
#                 --sha256 <hex> --tag vX.Y.Z [--image-uri <uri>] [--log <file>]
#                                                                   # the project's source run, then
#                                                                   # the same deploy again
#             ./scripts/deploy-application.py --self-check          # each application's manifest
#                                                                   # under examples/ against this
#                                                                   # script, offline: what `make
#                                                                   # check` runs
#   reads:    DOMAIN_ID and DOMAIN_REGION from the environment, the names the template's pipeline
#             defines; the bundle, already downloaded by the runner's own role (Stage 8 decision 20);
#             the deployment project and its Tooling environment, from DataZone; where the target
#             stage reads the name, sagemaker/'s state for TRAINING_IMAGE_URI and studio/'s for
#             <PREFIX>_MODEL_ID, <PREFIX>_KB_ROLE_ARN and <PREFIX>_VECTOR_INDEX_ARN. Nothing with
#             --self-check.
#   writes:   what the CLI's `deploy` writes: the bundle's files under the project's shared prefix,
#             the bundle's catalog into the project, the stage's workflows, and the run its bootstrap
#             starts; then the SSM parameter /datascience/<env>/applications/<app>/stage-variables, the
#             stage's variables as the deploy filled them. With --dotenv, the project's id, its shared
#             prefix and whether the catalog waits for a second import, for the leg's later jobs. With
#             --catalog-follow-up, a run of the project's source over the product database first.
#   exit:     0 deployed and read back | 1 a check failed | 2 usage
#
# Run as the account's deploy role, an owner of the project (by hand, its infrastructure profile).
# The order is the step's: the bundle's SHA256 against the value the tag pipeline passed down,
# before a file of it is read; the project's values and the caller's membership, before anything is
# written; the bundle extracted beside the tag's manifest, since the CLI 1.0.9 copies a storage item
# from the manifest's folder and reads the catalog from the archive (SUP-286); every `${VAR}` of the
# manifest exported, the target stage's from the project, the release and the account's slices, and
# the other stages' as a placeholder, since the CLI refuses a manifest with one unset whatever the
# target (SUP-282).
#
# An application declares what the release and the account fill by the names its target stage reads,
# and each is filled only where the stage reads it: ${JOB_IMAGE_URI}, the release's image, from
# --image-uri, which such a stage requires; ${TRAINING_IMAGE_URI}, the account's training image, from
# sagemaker/'s output training_image_uri; and from studio/'s outputs, each named after the application,
# its name with `_` for `-` (STUDIO_OUTPUTS): ${<PREFIX>_MODEL_ID}, the application's inference profile,
# <app>_inference_profile_arn, and ${<PREFIX>_KB_ROLE_ARN} and ${<PREFIX>_VECTOR_INDEX_ARN}, its
# knowledge base's service role and index (Stage 17 step 10.7). A state is read only for a name the
# stage reads, since the deploy role reads only the states its state_read_keys list.
#
# The CLI's exit status is not the whole verdict, so the log is read too: the workflows' network
# named from the Tooling environment (without the line they run in the service's own, SUP-285); the
# catalog import's `Failed:` count at zero, since the import fails only when every item fails
# (SUP-357); and each workflow the stage's bootstrap creates found by its name.
#
# A target's first import is the one exception (Stage 19 decision 25). The import creates no asset in
# a second project of the domain: DataZone refuses the creation as a conflict, which the CLI counts as
# an update (SUP-369), and the target's asset comes only from its own source, once a run has written
# the table. The deploy admits that import alone: an asset of the bundle's catalog named in a
# conflict, and every failed item a data product refused as "not from same project", which only a
# bundle whose export carries a data product has (release F's; decision 26 leaves it out). It records
# the stage's variables and writes <PREFIX>_CATALOG_PENDING=true, and the leg's catalog job runs
# --catalog-follow-up after the run: the project's source started and followed, the bundle's assets
# found in the project, then the same deploy, which admits nothing. A data product's conflict names
# no asset of the bundle's and is no first import.
#
# The stage's variables are recorded last. The CLI writes each `{env.VAR}` of a workflow into the
# deployed definition as a parameter and fills it on a run it starts; a chain's machine fills it from
# this record (terraform-modules/orchestration), so the record is what the last deploy ran with.

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from collections.abc import Callable
from pathlib import Path

import yaml
from tfhygiene import backend
from tfhygiene.projects import (
    DEPLOYMENT_PROJECT,
    STAGE,
    STAGE_PREFIX,
    ProjectError,
    aws_json,
    is_member,
    project_values,
    stage_variables_parameter,
    workflow_name,
)
from tfhygiene.states import StateError, state_outputs

REPO = Path(__file__).resolve().parents[1]
# The applications --self-check reads, each a folder of examples/ holding its manifest; the hook
# deploy-application-check names the same folders.
APPLICATIONS = ("app-etl", "app-ml", "app-genai", "app-dbt")
CLI = "aws-smus-cicd-cli"
CATALOG_EXPORT = "catalog/catalog_export.json"
# The manifest variable --image-uri fills.
IMAGE_VARIABLE = "JOB_IMAGE_URI"
# The manifest variables studio/'s outputs fill, <PREFIX>_<name>, each from the output
# <app>_<suffix>, the application's name with `_` for `-`.
STUDIO_OUTPUTS = {
    "MODEL_ID": "inference_profile_arn",
    "KB_ROLE_ARN": "knowledge_base_role_arn",
    "VECTOR_INDEX_ARN": "vector_index_arn",
}

# The CLI's own pattern for a manifest variable (helpers/utils.py, 1.0.9): ${NAME} or ${NAME:default}.
MANIFEST_VARIABLE = re.compile(r"\$\{([^${}:]+)(?::([^${}]*))?\}")
WORKFLOW_VARIABLE = re.compile(r"\{env\.([A-Za-z0-9_]+)\}")

# The log lines the verdict reads.
NETWORK_LINE = "Tooling VPC config"
IMPORT_HEADER = "Catalog import completed"
IMPORT_FAILED = re.compile(r"^\s*Failed:\s*(\d+)\s*$", re.MULTILINE)
# A target's first import (SUP-369): the CLI's line for each item it failed, its line for each
# resource whose creation DataZone refused as a conflict (an asset or a data product, told apart by
# the bundle's asset names), and DataZone's answer to a data product over the source's asset.
FAILED_ITEM = re.compile(r"Failed to import (\w+) (.+?): (.+)$", re.MULTILINE)
ASSET_CONFLICT = re.compile(
    r"Resource (\S+) already exists \(ConflictException\), treating as update"
)
NOT_SAME_PROJECT = "Resource asset provided is not from same project"

# The bound on the project's source run and on its assets appearing in the project's search.
SOURCE_RUN_BOUND = 900
ASSETS_BOUND = 300
POLL = 15

PLACEHOLDER = "unused-by-this-stage"


class DeployError(Exception):
    pass


def sha256_hex(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def unpack(bundle: Path, into: Path) -> list:
    """The bundle's files, refusing a member that would land outside `into`."""
    names = []
    with zipfile.ZipFile(bundle) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            target = (into / info.filename).resolve()
            if into.resolve() not in target.parents:
                raise DeployError(f"{info.filename}: outside the bundle's tree")
            names.append(info.filename)
        z.extractall(into)
    return sorted(names)


def variables_in(node) -> set:
    """Every ${NAME} a manifest subtree names, a name with a default included."""
    if isinstance(node, dict):
        return set().union(*[variables_in(v) for v in node.values()]) if node else set()
    if isinstance(node, list):
        return set().union(*[variables_in(v) for v in node]) if node else set()
    if isinstance(node, str):
        return {m.group(1) for m in MANIFEST_VARIABLE.finditer(node)}
    return set()


def manifest_reads(manifest: Path, account: str) -> set:
    """Every ${NAME} the account's stage of the manifest file reads; none for a stage the file
    lacks, which the deploy refuses."""
    stages = (yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}).get("stages") or {}
    return variables_in(stages.get(STAGE[account]) or {})


def substitute(value: str, env: dict) -> str:
    """A manifest value as the CLI resolves it: each ${NAME} from `env`, or its default."""

    def resolve(match: re.Match) -> str:
        name, default = match.group(1), match.group(2)
        if env.get(name):
            return env[name]
        if default is not None:
            return default
        raise DeployError(f"${{{name}}}: unset, and the manifest gives it no default")

    return MANIFEST_VARIABLE.sub(resolve, value)


def stage_exports(account: str, project: dict) -> dict:
    """The `${VAR}` names this script fills for the account's stage, from the project itself."""
    prefix = STAGE_PREFIX[account]
    return {
        f"{prefix}_SUBNET_AZ1": project["subnets"][0],
        f"{prefix}_SUBNET_AZ2": project["subnets"][1],
        f"{prefix}_PROJECT_SG": project["security_group"],
        f"{prefix}_PROJECT_KEY_ARN": project["key_arn"],
        f"{prefix}_ACCOUNT_ID": project["account_id"],
    }


def slice_output(account: str, slice_name: str, name: str, outputs: Callable) -> str:
    """One output of the account's slice, which must be set."""
    value = outputs(account, slice_name).get(name)
    if not value:
        raise DeployError(f"{account}/{slice_name} outputs no {name}")
    return value


def release_exports(
    account: str, app: str, reads: set, image_uri: str | None, outputs: Callable = state_outputs
) -> dict:
    """The names of `reads`, the stage's, that the release or a slice of the account fills, each
    only where the stage reads it: JOB_IMAGE_URI from --image-uri, TRAINING_IMAGE_URI from
    sagemaker/'s output, and each name of STUDIO_OUTPUTS from studio/'s output for the application.
    `outputs` reads a slice's outputs: its state, or --self-check's stand-in."""
    exports = {}
    if IMAGE_VARIABLE in reads:
        if not image_uri:
            raise DeployError(f"the stage reads ${{{IMAGE_VARIABLE}}}, which --image-uri fills")
        exports[IMAGE_VARIABLE] = image_uri
    if "TRAINING_IMAGE_URI" in reads:
        exports["TRAINING_IMAGE_URI"] = slice_output(
            account, "sagemaker", "training_image_uri", outputs
        )
    for name, suffix in STUDIO_OUTPUTS.items():
        variable = f"{STAGE_PREFIX[account]}_{name}"
        if variable in reads:
            output = f"{app.replace('-', '_')}_{suffix}"
            exports[variable] = slice_output(account, "studio", output, outputs)
    return exports


def deploy_environment(manifest: dict, stage: str, exports: dict, base: dict) -> dict:
    """The environment the CLI runs in: `base`, the stage's exports over it, and a placeholder for
    every name another stage alone reads. A name the target stage reads and nothing fills fails."""
    env = dict(base)
    env.update(exports)
    stages = manifest.get("stages") or {}
    if stage not in stages:
        raise DeployError(f"the manifest has no stage {stage}: {', '.join(stages)}")
    needed = variables_in(stages[stage])
    unset = sorted(name for name in needed if not env.get(name))
    if unset:
        raise DeployError(
            f"the stage {stage} reads {', '.join(unset)}, which neither the environment nor the "
            "project fills"
        )
    for name in sorted(variables_in(manifest) - needed):
        if not env.get(name):
            env[name] = PLACEHOLDER
    return env


def stage_variables(manifest: dict, stage: str, env: dict) -> dict:
    """The stage's environment_variables as the deploy filled them, every value a string."""
    declared = (manifest["stages"][stage].get("environment_variables")) or {}
    return {name: substitute(str(value), env) for name, value in declared.items()}


def created_workflows(manifest: dict, stage: str) -> list:
    """The workflows the stage's bootstrap creates, by the manifest's name; an action that names
    none creates every workflow of content.workflows."""
    actions = ((manifest["stages"][stage].get("bootstrap")) or {}).get("actions") or []
    every = [w["workflowName"] for w in (manifest.get("content") or {}).get("workflows") or []]
    names = []
    for action in actions:
        if action.get("type") != "workflow.create":
            continue
        for name in [action["workflowName"]] if action.get("workflowName") else every:
            if name not in names:
                names.append(name)
    return names


def read_log(log: str, assets: list | None, admit: bool) -> tuple:
    """What the deploy's log says beyond the exit status: the problems, none when it reads clean,
    and whether the catalog waits for a second import. `assets` is the bundle's catalog's asset
    names, None when it carries no catalog. With `admit`, a target's first import (SUP-369) is no
    problem: an asset of the bundle's named in a conflict on its creation, and every failed item a
    data product refused as not from the project. Without it, that conflict is a problem: the
    import revised no asset of that name."""
    problems, pending = [], False
    if NETWORK_LINE not in log:
        problems.append(
            f'no "{NETWORK_LINE}" line: the workflows carry no network from the Tooling environment'
        )
    if assets is not None:
        if IMPORT_HEADER not in log:
            problems.append("the bundle carries a catalog and the log reports no import of it")
        else:
            counts = IMPORT_FAILED.findall(log[log.index(IMPORT_HEADER) :])
            if not counts:
                problems.append("the catalog import's summary carries no Failed: count")
            else:
                failed_count = int(counts[0])
                failed = FAILED_ITEM.findall(log)
                conflicted = sorted(set(ASSET_CONFLICT.findall(log)) & set(assets))
                first_import = (
                    admit
                    and bool(conflicted)
                    and len(failed) == failed_count
                    and all(k == "dataProducts" and NOT_SAME_PROJECT in w for k, _, w in failed)
                )
                if first_import:
                    pending = True
                elif failed_count != 0:
                    problems.append(f"the catalog import failed {failed_count} item(s)")
                elif conflicted:
                    problems.append(
                        f"the catalog import revised no asset {', '.join(conflicted)}: DataZone "
                        "refused its creation as a conflict, and the project holds none of that name"
                    )
    return problems, pending


def export_assets(export: dict) -> list:
    """The asset names of a bundle's catalog export."""
    return sorted(a["name"] for a in export.get("assets", []) if a.get("name"))


def list_workflows(region: str) -> dict:
    """Every workflow of the account, name to (ARN, status)."""
    found, token = {}, None
    while True:
        args = ["mwaa-serverless", "list-workflows", "--region", region, "--max-results", "100"]
        if token:
            args += ["--next-token", token]
        page = aws_json(*args)
        for w in page.get("Workflows", []):
            found[w.get("Name")] = (w["WorkflowArn"], w.get("WorkflowStatus"))
        token = page.get("NextToken")
        if not token:
            return found


def record_stage_variables(env_token: str, app: str, region: str, variables: dict) -> str:
    """The stage's variables written to their parameter and read back."""
    name = stage_variables_parameter(env_token, app)
    value = json.dumps(variables, sort_keys=True)
    aws_json(
        "ssm",
        "put-parameter",
        "--name",
        name,
        "--type",
        "String",
        "--overwrite",
        "--value",
        value,
        "--region",
        region,
    )
    back = aws_json("ssm", "get-parameter", "--name", name, "--region", region)
    if json.loads(back["Parameter"]["Value"]) != variables:
        raise DeployError(f"{name} reads back differently from what was written")
    return name


def product_source(domain: str, region: str, project_id: str, database: str) -> str:
    """The project's Glue source over the product database, the one CT-14 expects."""
    page = aws_json(
        "datazone",
        "list-data-sources",
        "--domain-identifier",
        domain,
        "--project-identifier",
        project_id,
        "--max-results",
        "50",
        "--region",
        region,
    )
    found = []
    for item in page.get("items", []):
        if item.get("type") != "GLUE":
            continue
        detail = aws_json(
            "datazone",
            "get-data-source",
            "--domain-identifier",
            domain,
            "--identifier",
            item["dataSourceId"],
            "--region",
            region,
        )
        glue = (detail.get("configuration") or {}).get("glueRunConfiguration") or {}
        filters = glue.get("relationalFilterConfigurations") or []
        if any(f.get("databaseName") == database for f in filters):
            found.append(item["dataSourceId"])
    if len(found) != 1:
        raise DeployError(
            f"the project holds {len(found)} Glue source(s) over {database}, where one is expected"
        )
    return found[0]


def run_source(domain: str, region: str, source: str) -> None:
    """The source started and followed to its end, within SOURCE_RUN_BOUND."""
    run = aws_json(
        "datazone",
        "start-data-source-run",
        "--domain-identifier",
        domain,
        "--data-source-identifier",
        source,
        "--region",
        region,
    )["id"]
    print(f"== the project's source {source} started: run {run}", flush=True)
    deadline = time.monotonic() + SOURCE_RUN_BOUND
    while True:
        state = aws_json(
            "datazone",
            "get-data-source-run",
            "--domain-identifier",
            domain,
            "--identifier",
            run,
            "--region",
            region,
        )
        status = state.get("status")
        if status == "SUCCESS":
            counts = json.dumps(state.get("runStatisticsForAssets") or {}, sort_keys=True)
            print(f"   {status}: {counts}", flush=True)
            return
        if status in ("FAILED", "PARTIALLY_SUCCEEDED"):
            detail = (state.get("errorMessage") or {}).get("errorDetail", "-")
            raise DeployError(f"the source's run {run} ended {status}: {detail}")
        if time.monotonic() > deadline:
            raise DeployError(f"the source's run {run} is {status} after {SOURCE_RUN_BOUND} s")
        time.sleep(POLL)


def project_assets(domain: str, region: str, project_id: str) -> set:
    """The names of the assets the project owns, as the catalog's search answers."""
    names, token = set(), None
    while True:
        args = [
            "datazone",
            "search",
            "--domain-identifier",
            domain,
            "--search-scope",
            "ASSET",
            "--owning-project-identifier",
            project_id,
            "--region",
            region,
        ]
        if token:
            args += ["--next-token", token]
        page = aws_json(*args)
        names |= {(i.get("assetItem") or {}).get("name") for i in page.get("items", [])}
        token = page.get("nextToken")
        if not token:
            return names


def wait_for_assets(domain: str, region: str, project_id: str, assets: list) -> None:
    """Each asset of the bundle found in the project, within ASSETS_BOUND: the search answers from
    an index a source's run reaches after its end."""
    deadline = time.monotonic() + ASSETS_BOUND
    while True:
        missing = sorted(set(assets) - project_assets(domain, region, project_id))
        if not missing:
            print(f"== the project holds {', '.join(sorted(assets))}", flush=True)
            return
        if time.monotonic() > deadline:
            raise DeployError(
                f"the project holds no asset named {', '.join(missing)} after its source's run: "
                "the product table is written by the leg's first run, which comes first"
            )
        time.sleep(POLL)


def follow_up(args: argparse.Namespace) -> int:
    """A target's second import (Stage 19 decision 25): the project's source over the product
    database run, the bundle's assets found in the project, then the same deploy, admitting
    nothing."""
    if sha256_hex(args.bundle) != args.sha256:
        raise DeployError(f"{args.bundle}: its SHA256 is not the one the release recorded")
    domain, region = domain_from_environment()
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    stage = STAGE[args.account]
    project = project_values(args.account, domain, region)
    if not is_member(domain, region, project["project_id"]):
        raise membership_error(args.account, project)
    declared = manifest["stages"][stage].get("environment_variables") or {}
    if "PRODUCT_DATABASE" not in declared:
        raise DeployError(f"the manifest's stage {stage} names no PRODUCT_DATABASE")
    database = substitute(str(declared["PRODUCT_DATABASE"]), {})
    with zipfile.ZipFile(args.bundle) as z:
        if CATALOG_EXPORT not in z.namelist():
            raise DeployError("the bundle carries no catalog: there is no second import to make")
        export = json.loads(z.read(CATALOG_EXPORT))
    assets = export_assets(export)
    print(f"== the second import of {args.tag} into {project['project_name']}: {', '.join(assets)}")
    run_source(domain, region, product_source(domain, region, project["project_id"], database))
    wait_for_assets(domain, region, project["project_id"], assets)
    return deploy(args, admit=False)


def domain_from_environment() -> tuple:
    domain, region = os.environ.get("DOMAIN_ID"), os.environ.get("DOMAIN_REGION")
    if not domain or not region:
        raise DeployError(
            "DOMAIN_ID and DOMAIN_REGION are read from the environment, and one is unset"
        )
    if region != backend.REGION:
        raise DeployError(f"DOMAIN_REGION is {region}; this estate deploys in {backend.REGION}")
    return domain, region


def describe(account: str, project: dict, member: bool) -> None:
    print(f"== the deployment project of {account}")
    print(
        f"   {project['project_name']} ({project['project_id']}), role {project['role_arn'].rsplit('/', 1)[-1]}"
    )
    print(f"   subnets {', '.join(project['subnets'])}, security group {project['security_group']}")
    print(f"   key {project['key_arn'].rsplit('/', 1)[-1]}, shared prefix {project['shared_uri']}")
    print(f"   the caller is {'a member' if member else 'NOT a member'} of the project")


def membership_error(account: str, project: dict) -> DeployError:
    return DeployError(
        f"the caller is no member of {project['project_name']}: DataZone refuses it the project's "
        "connections, where the CLI's deploy stops. Its group profile exists since this call; an "
        "owner of the project adds it as PROJECT_OWNER by group id (datazone "
        "create-project-membership, as the account's infrastructure profile), the id read from the "
        "domain's account (search-group-profiles, the profile whose rolePrincipalArn is the role)"
    )


def check(account: str) -> int:
    domain, region = domain_from_environment()
    project = project_values(account, domain, region)
    member = is_member(domain, region, project["project_id"])
    describe(account, project, member)
    if not member:
        raise membership_error(account, project)
    return 0


def deploy(args: argparse.Namespace, admit: bool) -> int:
    if sha256_hex(args.bundle) != args.sha256:
        raise DeployError(f"{args.bundle}: its SHA256 is not the one the release recorded")
    domain, region = domain_from_environment()
    manifest_text = args.manifest.read_text(encoding="utf-8")
    manifest = yaml.safe_load(manifest_text)
    app = manifest["applicationName"]
    stage = STAGE[args.account]
    env_token = backend.ENV_TOKENS[args.account]

    project = project_values(args.account, domain, region)
    member = is_member(domain, region, project["project_id"])
    describe(args.account, project, member)
    if not member:
        raise membership_error(args.account, project)
    if manifest["stages"].get(stage, {}).get("project", {}).get("name") != project["project_name"]:
        raise DeployError(
            f"the manifest's stage {stage} names another project than {project['project_name']}"
        )

    reads = variables_in(manifest["stages"][stage])
    exports = stage_exports(args.account, project)
    exports.update(release_exports(args.account, app, reads, args.image_uri))
    env = deploy_environment(manifest, stage, exports, dict(os.environ))
    variables = stage_variables(manifest, stage, env)
    expected = [
        workflow_name(app, project["project_name"], w) for w in created_workflows(manifest, stage)
    ]

    cli = shutil.which(CLI)
    if not cli:
        raise DeployError(f"{CLI} is not on PATH: the deploy image carries it")
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp)
        names = unpack(args.bundle, tree)
        (tree / "manifest.yaml").write_text(manifest_text, encoding="utf-8")
        assets = None
        if CATALOG_EXPORT in names:
            assets = export_assets(json.loads((tree / CATALOG_EXPORT).read_text(encoding="utf-8")))
        catalog = "no catalog export" if assets is None else "a catalog export"
        print(f"== the bundle of {args.tag}: {len(names)} file(s), {catalog}")
        command = [
            cli,
            "deploy",
            "--manifest",
            "manifest.yaml",
            "--targets",
            stage,
            "--bundle-archive-path",
            str(args.bundle.resolve()),
            "--skip-validation",
            "--no-events",
        ]
        print(f"== {' '.join(command[1:])}", flush=True)
        # The CLI's output goes to the job's log as it comes: Production's deploy follows a run.
        lines = []
        with subprocess.Popen(
            command,
            cwd=tree,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ) as process:
            for line in process.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                lines.append(line)
        status = process.returncode
    log = "".join(lines)
    if args.log:
        args.log.write_text(log, encoding="utf-8")
    if status != 0:
        raise DeployError(f"the CLI's deploy exited {status}")
    problems, pending = read_log(log, assets, admit)

    deployed = list_workflows(region)
    for name in expected:
        if name not in deployed:
            problems.append(f"no workflow named {name} after the deploy")
        elif deployed[name][1] not in (None, "READY"):
            problems.append(f"the workflow {name} is {deployed[name][1]}")
    if problems:
        raise DeployError("; ".join(problems))
    print(f"== the workflows: {', '.join(expected)}")
    if pending:
        print(
            "== the catalog's first import in this project (SUP-369): the import created no "
            "asset, which the project's own source creates, and the leg's catalog job imports "
            "the catalog again after the run"
        )

    parameter = record_stage_variables(env_token, app, region, variables)
    print(f"== the stage's variables recorded in {parameter}: {', '.join(sorted(variables))}")
    if args.dotenv:
        prefix = STAGE_PREFIX[args.account]
        args.dotenv.write_text(
            f"{prefix}_PROJECT_ID={project['project_id']}\n{prefix}_SHARED_URI={project['shared_uri']}\n"
            f"{prefix}_CATALOG_PENDING={'true' if pending else 'false'}\n",
            encoding="utf-8",
        )
    return 0


def stand_in_outputs(account: str, slice_name: str) -> dict:
    """--self-check's outputs of the slices release_exports reads: studio/'s under the names its
    outputs.tf gives app-genai's inference profile, knowledge base role and vector index."""
    return {
        "sagemaker": {"training_image_uri": "x"},
        "studio": {
            "app_genai_inference_profile_arn": "arn:aws:bedrock:region:account:"
            "application-inference-profile/stand-in",
            "app_genai_knowledge_base_role_arn": "arn:aws:iam::account:role/stand-in",
            "app_genai_vector_index_arn": "arn:aws:s3vectors:region:account:"
            "bucket/stand-in/index/stand-in",
        },
    }.get(slice_name, {})


def check_application(app_dir: Path) -> int:
    """An application's manifest against this script, with a stand-in project and stand-in slice
    outputs: every name a target stage reads is one this script or the pipeline fills, and every
    `{env.VAR}` of a workflow is a variable of every stage; 1 on a problem."""
    manifest = yaml.safe_load((app_dir / "manifest.yaml").read_text(encoding="utf-8"))
    app = manifest["applicationName"]
    project = {
        "account_id": "account",
        "subnets": ["subnet-stand-in-1", "subnet-stand-in-2"],
        "security_group": "sg-stand-in",
        "key_arn": "arn:aws:kms:region:account:key/stand-in",
    }
    pipeline = {"DOMAIN_ID": "dzd-standin", "DOMAIN_REGION": backend.REGION}
    image = "registry.example/app@sha256:" + "0" * 64
    workflow_variables = set()
    for path in sorted((app_dir / "workflows").glob("*.yaml")):
        workflow_variables |= set(WORKFLOW_VARIABLE.findall(path.read_text(encoding="utf-8")))
    print(f"== {app_dir.relative_to(REPO)} ==")
    fail = 0
    for account, stage in STAGE.items():
        reads = variables_in((manifest.get("stages") or {}).get(stage) or {})
        try:
            exports = stage_exports(account, project)
            exports.update(release_exports(account, app, reads, image, stand_in_outputs))
            env = deploy_environment(manifest, stage, exports, pipeline)
            variables = stage_variables(manifest, stage, env)
        except DeployError as e:
            print(f"  FAIL  {stage}: {e}")
            fail = 1
            continue
        problems = []
        if manifest["stages"][stage]["project"]["name"] != DEPLOYMENT_PROJECT[account]:
            problems.append(f"its project is not {DEPLOYMENT_PROJECT[account]}")
        missing = sorted(workflow_variables - set(variables))
        if missing:
            problems.append(f"no stage variable for {', '.join(missing)}")
        placeholders = sorted(k for k, v in variables.items() if v == PLACEHOLDER)
        if placeholders:
            problems.append(f"{', '.join(placeholders)} left to a placeholder")
        if len(json.dumps(variables).encode()) > 4096:
            problems.append("its variables exceed a standard SSM parameter's 4,096 bytes")
        created = created_workflows(manifest, stage)
        if not created:
            problems.append("its bootstrap creates no workflow")
        for problem in problems:
            print(f"  FAIL  {stage}: {problem}")
        if problems:
            fail = 1
        else:
            names = ", ".join(workflow_name(app, DEPLOYMENT_PROJECT[account], w) for w in created)
            print(f"  ok    {stage}: {len(variables)} variable(s); {names}")
    return fail


def check_samples() -> int:
    """The log's readings and a workflow's composed name, on sample text; 1 on a problem."""
    print("== the deploy's log and a workflow's name, on samples ==")
    fail = 0
    conflict = "INFO - Resource t already exists (ConflictException), treating as update\n"
    product = "INFO - Resource t-p already exists (ConflictException), treating as update\n"
    refused = (
        "ERROR - Failed to import dataProducts t-p: An error occurred (ValidationException) when "
        f"calling the CreateDataProduct operation: {NOT_SAME_PROJECT}\n"
    )
    other = "ERROR - Failed to import assets t: An error occurred (AccessDeniedException)\n"
    first = f"{NETWORK_LINE}\n{conflict}{refused}{IMPORT_HEADER}:\n   Failed: 1\n"
    whole = f"{NETWORK_LINE}\n{conflict}{IMPORT_HEADER}:\n   Failed: 0\n"
    renamed = f"{NETWORK_LINE}\n{product}{IMPORT_HEADER}:\n   Failed: 0\n"
    # (label, log, the bundle's asset names or None, admit, problems expected, pending expected)
    samples = [
        (
            "a clean log",
            f"x {NETWORK_LINE} y\n{IMPORT_HEADER}:\n   Created: 1\n   Failed: 0\n",
            ["t"],
            True,
            0,
            False,
        ),
        (
            "a failed import",
            f"{NETWORK_LINE}\n{IMPORT_HEADER}:\n   Failed: 2\n",
            ["t"],
            True,
            1,
            False,
        ),
        ("no import of a catalog the bundle carries", f"{NETWORK_LINE}\n", ["t"], True, 1, False),
        ("no network line", f"{IMPORT_HEADER}:\n   Failed: 0\n", ["t"], True, 1, False),
        ("no catalog in the bundle", f"{NETWORK_LINE}\n", None, True, 0, False),
        ("a first import, admitted", first, ["t"], True, 0, True),
        ("a first import at the second deploy", first, ["t"], False, 1, False),
        (
            "a first import without the asset's conflict",
            f"{NETWORK_LINE}\n{refused}{IMPORT_HEADER}:\n   Failed: 1\n",
            ["t"],
            True,
            1,
            False,
        ),
        (
            "a first import beside another failure",
            f"{NETWORK_LINE}\n{conflict}{refused}{other}{IMPORT_HEADER}:\n   Failed: 2\n",
            ["t"],
            True,
            1,
            False,
        ),
        (
            "a failed count above the failed lines",
            f"{NETWORK_LINE}\n{conflict}{refused}{IMPORT_HEADER}:\n   Failed: 2\n",
            ["t"],
            True,
            1,
            False,
        ),
        ("a first import of a bundle with no data product, admitted", whole, ["t"], True, 0, True),
        ("the asset's conflict at the second deploy", whole, ["t"], False, 1, False),
        ("a data product's conflict at the second deploy", renamed, ["t"], False, 0, False),
        ("a data product's conflict, admitted", renamed, ["t"], True, 0, False),
    ]
    for label, log, assets, admit, expected, expected_pending in samples:
        problems, pending = read_log(log, assets, admit)
        if len(problems) != expected or pending != expected_pending:
            print(
                f"  FAIL  the log's reading of {label}: {len(problems)} problem(s) and pending "
                f"{pending}, {expected} and {expected_pending} expected"
            )
            fail = 1
    if (
        workflow_name("app-etl", "deploy-staging", "app-etl-warehouse")
        != "app_etl_deploy_staging_app_etl_warehouse"
    ):
        print("  FAIL  the workflow's composed name")
        fail = 1
    if fail == 0:
        print(f"  ok    {len(samples)} log(s) read as expected, and the composed name")
    return fail


def self_check() -> int:
    """Each application of APPLICATIONS against this script (check_application), every application
    of examples/ named there, and the samples (check_samples)."""
    fail = 0
    unlisted = sorted(
        p.parent.name
        for p in (REPO / "examples").glob("app-*/manifest.yaml")
        if p.parent.name not in APPLICATIONS
    )
    if unlisted:
        print(f"  FAIL  examples/ holds {', '.join(unlisted)}, which APPLICATIONS does not name")
        fail = 1
    for app in APPLICATIONS:
        fail |= check_application(REPO / "examples" / app)
    fail |= check_samples()
    print()
    print("OK" if fail == 0 else "FAILED")
    return fail


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Deploy a release's bundle into a target's project.")
    ap.add_argument("account", nargs="?", choices=sorted(DEPLOYMENT_PROJECT))
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--sha256")
    ap.add_argument("--tag")
    ap.add_argument("--image-uri")
    ap.add_argument("--log", type=Path)
    ap.add_argument("--dotenv", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--catalog-follow-up", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args(argv)

    if args.self_check:
        return self_check()
    if not args.account:
        ap.error("<account> is required without --self-check")
    try:
        if args.check:
            return check(args.account)
        if not (args.manifest and args.bundle and args.sha256 and args.tag):
            ap.error("--manifest, --bundle, --sha256 and --tag are required to deploy")
        if not re.fullmatch(r"v\d+\.\d+\.\d+", args.tag):
            ap.error("--tag is the release tag, vMAJOR.MINOR.PATCH")
        if not re.fullmatch(r"[0-9a-f]{64}", args.sha256):
            ap.error("--sha256 is 64 lowercase hex characters")
        if not args.image_uri and IMAGE_VARIABLE in manifest_reads(args.manifest, args.account):
            ap.error(
                f"--image-uri is required: the manifest's stage {STAGE[args.account]} reads "
                f"${{{IMAGE_VARIABLE}}}"
            )
        if args.catalog_follow_up:
            return follow_up(args)
        return deploy(args, admit=True)
    except (
        OSError,
        DeployError,
        ProjectError,
        StateError,
        zipfile.BadZipFile,
        yaml.YAMLError,
    ) as e:
        print(f"deploy-application: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
