# Stage 6i — Sandbox orchestration: a MWAA Serverless workflow inside a SageMaker project

| | |
|---|---|
| **Status** | **Done 2026-10-12** ([log](../../log/log-stage-06i-sandbox-orchestration.md)). Four workflows ran in the Sandbox project and are kept (decision 5): `demo-devenv-job`, a sensor, a SageMaker processing job in the house image and a delete; `demo-devenv-deps`, the same with a project whose dependencies travel in the code input (xvi); `demo-python-operator` and `demo-bash-operator`, the exercise on the MWAA worker from a `Code` archive. The estate keeps the `[P]` grant slice `sandbox/workflows/` (decision 6) and the S3 gateway endpoint's admission of the service's code bucket, `vpc-v0.4.0` (decision 7); the trail `sandbox/endpoint-audit/` that measured the refusal was destroyed 2026-10-12 (6.5). The validations read green on 2026-10-11 at 23:56Z with the session up. The procedure is now [`serverless-workflows.md`](../runbooks/serverless-workflows.md), whose tool `awsds-workflows` (§T) replaced the `render.py`, `package-uv.sh` and `package-uv-job.py` the steps name. Left unmeasured: verification xiv's second half |
| **Prerequisites** | **[6d](stage-06d-unified-studio-remainder.md)**: step 4's workflow surface (no blueprint change; its workers land on Sandbox's private tier) and step 2's house image, pulled cross-account by digest (INT-01). **[6c](stage-06c-networking-hub.md)**: the private tier with no default route. **A raised session** (`make hub-up`, then `make up ENV=sandbox`): every interface endpoint is `[E]`, in `sandbox/egress`, and the worker called through `sagemaker.api`, `logs` and `sts`; only the gateway endpoints are `[P]`, and the job's image is pulled outside the VPC (`SUP-241`). **An AWS CLI that knows the workflow's `Code` field** (0.2) |
| **Consumes** | [D7](../decisions/D07-orchestration.md), [D9](../decisions/D09-az-count.md), [D11](../decisions/D11-lab-lifecycle.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D14](../decisions/D14-supply-chain-account.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), [D38](../decisions/D38-single-egress-hub.md) |
| **Proves** | — (no `INT-nn` row: the workflow, the job and the data are in Sandbox, and the image's cross-account pull is INT-01's). It answered [Stage 10](stage-10-orchestration-promotion.md)'s verifications (i) and (xv) and the Sandbox halves of its steps 0.2 and 0.4, moved here, and ran the multi-task workflow [6d](stage-06d-unified-studio-remainder.md) step 4.2 owed |

*Read with [`docs/SMUS.md`](../../SMUS.md) §"The workflow surface", [`docs/GOVERNANCE.md`](../../GOVERNANCE.md)
(the project's `shared/` scope) and [`docs/plan/conventions.md`](../conventions.md). The documentation rows
are the 2026-10-10 entries in [`docs/REFERENCES.md`](../../REFERENCES.md), under Stage 10's documentation pass.
The reference files are [`examples/sandbox-orchestration/`](../../../examples/sandbox-orchestration/README.md).*

---

**Objective:** a workflow that lives in the project and whose code runs in the dev-env image, from the file's
arrival to the source's removal, with every identity, key and path inside the project, and beside it the two
ways a task runs code on the MWAA worker itself.

**The definitions are not promotable, by design.** They name the project's subnets, security group, key,
role and tag, which D28's lint refuses for a deployment target. Stage 10 authored `app-etl` separately and
consumed what this stage measured.

## The workflow, task by task

The main workflow, `demo-devenv-job`, has three tasks in sequence:

| Task | Operator | Runs on | As | Touches |
|---|---|---|---|---|
| `wait_for_file` | `S3KeySensor` | the MWAA worker, Sandbox's private tier | the project role, session `AmazonMWAAServerless` | lists `…/devenv/inbox/` through the S3 gateway endpoint |
| `run_project` | `SageMakerProcessingOperator` | the MWAA worker, which starts a processing job on `ml.t3.medium` (the house image, network-isolated) and waits for it | the project role, as the caller and as the job's `RoleArn` | SageMaker downloads `code/` and `inbox/`, then uploads the result to `outbox/` |
| `remove_source` | `S3DeleteObjectsOperator` | the MWAA worker | the project role | deletes under `…/devenv/inbox/` |

Every task carries `retries: 0`: a task with no `retries` key is retried once (`SUP-266`).

### Why the workflow removes the source, and the code does not

The job runs with network isolation: an isolated container makes no outbound call, S3 included, and
receives no AWS credentials. When the stage ran, the D13 boundary refused every SageMaker job without it
(`DenySageMakerJobsWithoutNetworkIsolation`); since Stage 20 decision 13 no statement of
[sagemaker-denies](../../../terraform-modules/sagemaker-denies/main.tf) asks for it, and the exercise's
definitions still set it. SageMaker moves the files outside the container, with the project role, through
the job's subnet. The container paths must begin with `/opt/ml/processing/`; the rest of each name is ours:

| In S3, under the project's `shared/` | In the job's container | Moved by |
|---|---|---|
| `awsds-demo-job/` | `/opt/ml/processing/code` | SageMaker, before the command starts |
| `orchestration-demo/devenv/inbox/` | `/opt/ml/processing/inbox` | SageMaker, before the command starts |
| `orchestration-demo/devenv/outbox/<run>/` | `/opt/ml/processing/outbox` | SageMaker, after the command exits |
| the source under `inbox/` | — | `remove_source`, on the worker |

The container's paths are the job's own disk, encrypted with the project key and deleted with the job. The
restriction to `shared/` holds by construction: the code knows no bucket, because the definition names every
S3 URI. The order is the safe one: SageMaker uploads the outputs when the job ends, so a delete inside the
container would precede the upload it depends on.

### Where each piece lives

| Piece | What it is | Inside the project? |
|---|---|---|
| Identity | the project role, `datazone_usr_role_<project>_<environment>`, for the workflow and the job; it may pass itself to SageMaker | yes |
| Definitions | the portal stores each at `dzd-<domain>/<project>/dev/workflows/<name>.yaml` in the projects bucket (6d step 4.3), and the operator files at `dev/operatorFiles/<file>` (vii) | yes |
| Key | the project CMK `alias/awsds-sandbox-project`, the role's `KmsKeyId` tag: the bucket's SSE, the workflow's encryption, the job's volume and outputs | yes. It exists once per account, shared by the account's projects |
| Storage | `shared/orchestration-demo/` in `awsds-sandbox-smus-projects`, versioned, SSE-KMS, TLS-only | yes |
| Network | the two private subnets and the security group `datazone-<project>-dev` the portal puts on the project's workflows (self-referencing inbound, all IPv4 outbound) | the security group is the project's; the subnets are Sandbox's |
| Image | `awsds-prod-ecr-dev-env` at `default-v0.5.0`, by digest, in Production's ECR (D14) | no; the spaces pull it the same way |
| Endpoints | the `[E]` interface endpoints of `sandbox/egress` | no; they exist while a session is up |

The permission half, read on 2026-10-10 from the project role's managed policies
(`SageMakerStudioProjectRoleMachineLearningPolicy` v44, `SageMakerStudioProjectUserRolePolicy` v75) and from
this repository's boundary and key policy:

- **`SageMakerCreatePermissions`** allows `sagemaker:CreateProcessingJob` when the job carries
  `AmazonDataZoneProject=<project>`, so the definition sets that tag.
- **`AllowPassRoleOnProjectRoles`** lets the role pass itself to `sagemaker`, `airflow-serverless`, `glue`,
  `emr-serverless` and `scheduler` among others, and not to `ecs-tasks`.
- **`SageMakerECRPermissions`** allows the pull from any repository, so Production's repository policy is the
  half that decides (INT-01).
- **Nothing allows describing a job before it exists, or creating the tagged job.** The operator describes
  the name it proposes first, the blueprint scopes that read to a job tagged with the caller's project, and a
  create with tags is also authorized as `sagemaker:AddTags`, which excludes every `AmazonDataZone*` key
  (`SUP-267`, `SUP-268`). Decision 6's slice is the grant for both.
- **`SageMakerKmsPermissions`** allows `kms:CreateGrant` on the project key through SageMaker, which
  `VolumeKmsKeyId` needs. The boundary's one KMS deny names the lake's data key, never the project key.
- **The boundary's four job denies**, when the stage ran, required `VpcConfig`, `EnableNetworkIsolation:
  true`, `EnableInterContainerTrafficEncryption: true` (set even for one instance, since the deny is
  `BoolIfExists`) and `VolumeKmsKeyId`; the isolation deny is gone since Stage 20 decision 13. The
  instance ceiling admits seven CPU types, `ml.t3.medium` the smallest.

### Where project isolation does not hold

The job's container output goes to **`/aws/sagemaker/ProcessingJobs`**, an account-level log group the first
job created with no retention and no CMK (`EXC-10`'s shape, decision 3), and `AllowSageMakerLogAccess` lets
every project role in the account read `/aws/sagemaker/*` with no project condition. The exercise's code
therefore prints counts and paths, never data. The workflow's own logs are per project
(`/aws/mwaa-serverless/<domain>-<project>/<workflow>`).

### The worker-side variants

`demo-python-operator` and `demo-bash-operator` run the same exercise on the MWAA worker, each with its own
`inbox/` and `outbox/` under `orchestration-demo/`. The vendor's pages (read 2026-10-10) describe the worker,
and steps 4 and 5 measured it:

- **The worker** is 1 vCPU and 3 GiB, Python **3.12**, x86_64, with Airflow 3.0.6, the Amazon provider 9.32.0
  and boto3 1.43.1 pre-installed; a pre-installed package wins over a bundled copy of it in a Python task
  (`SUP-274`).
- **The code** travels in the workflow's `Code` object: the portal's *Settings → Storage → Python/Bash Operator
  Files* stores the uploads, one `.zip` as it is (vii), and the definition references them. The worker extracts it to
  `/usr/local/airflow/dags`, which is also a Bash task's working directory.
- **The credentials** are the project role's, and the network is the private tier with no proxy and no
  internet, so a worker task can do the whole job itself through the S3 gateway endpoint.
- **The interpreters differ.** The house environment, `/opt/awsds/venv`, is Python **3.13** up to
  `default-v0.6.0`, so a dependency installed there does not import on the worker; from `default-v0.7.0` it is
  the worker's 3.12 (Stage 8 decision 13), and the platform tag still decides. A worker package's
  dependencies are built for `cp312` and `manylinux2014_x86_64`, the vendor's recipe.

**A worker task that moves data is a Sandbox-only shape.** In Stage 10 the execution role holds no data
permission (its step 1.3), so these variants measure the operators; they are not a pattern Stage 10 adopts.

## What this stage took from Stage 10

Stage 10 keeps a pointer at each address:

| Stage 10 address | What moved | Here |
|---|---|---|
| step 0.2, its CLI half | the CLI that knows `--code` and the `Code` field | 0.2 |
| step 0.4 and verification (i) | the reading of the serverless Workflows surface, every field recorded; 6d step 4.1 had answered that nothing enables it | 2.1, 3.1, verification i |
| step 2.1, the operator clause, and verification (xv) | `PythonOperator` and `BashOperator` measured on Sandbox's private shape | steps 4 and 5, verifications viii-x |

## What this stage builds, and in which accounts

| Where | What | Layer |
|---|---|---|
| this repository, `examples/sandbox-orchestration/` (decision 1) | the Python projects (`awsds-demo-job`, and `awsds-demo-deps`, whose dependencies the house image lacks), the operator files, each pass's importable definition, and under `definitions/` the definition the portal held after each pass; placeholders for every account-scoped value | — |
| the project's `shared/orchestration-demo/` | the uploaded copies, and an `inbox/` and `outbox/` per variant | data, not a resource |
| the project's Workflows, in the portal | `demo-devenv-job`, `demo-devenv-deps`, `demo-python-operator`, `demo-bash-operator` | portal objects, free at rest |
| SageMaker | one processing job per run of `demo-devenv-job` or `demo-devenv-deps` | `[E]`, nothing at rest |
| `aws/sandbox-orchestration.py` | `SO-1`..`SO-8`, read-only | — |
| `sandbox/workflows/` (rank 56) | the workflows grant: `DescribeProcessingJob` on a processing job no project tag marks, `AddTags` of the caller's project tag, one attachment per project role (decision 6) | `[P]` |
| `sandbox/endpoint-audit/` (rank 57) | the trail of S3 `VpceAccessDenied` network activity events and its bucket (decision 7): applied 2026-10-11, destroyed 2026-10-12 and removed from the tree, recoverable from `c0baddd` | `[P]`, an instrument |

**Contracts this stage fixes:** the project's code at `shared/awsds-demo-job/`, and `awsds-demo-deps`'s
packaged folder at `shared/jobs/awsds-demo-deps-0.1.0/`; the prefix `shared/orchestration-demo/<variant>/`
with `inbox/` and `outbox/`, where `<variant>` is `devenv`, `devenv-deps`, `python` or `bash`; the workflow
names; the job-name prefix `demo-devenv-`; the task ids `caller_identity` and `run_command`, which tell
`demo-bash-operator`'s probe from its exercise, and `reach_pypi`, the negative in both; and the Python
packages `awsds_demo_job` and `awsds_demo_deps`. `./aws/sandbox-orchestration.py` reads each one, so a rename
fails in a check.

```mermaid
flowchart LR
    subgraph PRJ["Sandbox project · one role, one key, shared/"]
        IN["shared/…/devenv/inbox/"]
        CODE["shared/awsds-demo-job/"]
        OUT["shared/…/devenv/outbox/"]
        subgraph WF["demo-devenv-job · MWAA worker, private tier"]
            S["wait_for_file<br/>S3KeySensor"] --> P["run_project<br/>SageMakerProcessingOperator"] --> D["remove_source<br/>S3DeleteObjectsOperator"]
        end
        JOB["processing job · ml.t3.medium<br/>house image · no network, no credentials"]
    end
    ECR["Production ECR<br/>awsds-prod-ecr-dev-env @digest"]
    S -.->|"poll"| IN
    P ==>|"CreateProcessingJob · sagemaker.api endpoint"| JOB
    ECR -->|"pull · project role"| JOB
    IN -->|"SageMaker downloads"| JOB
    CODE -->|"SageMaker downloads"| JOB
    JOB -->|"SageMaker uploads"| OUT
    D -.->|"delete"| IN
```

---

## Steps

Pass *N* is step *N*'s section; pass 3b is steps 3.5-3.8, and pass 6 the close. Pass 2's probe preceded
pass 3 because a job whose container cannot write its output fails the same way as a project with a bug.

### 0. Preflight

- **0.1** The identifiers were read with the API, not from a file (Lesson 38), on 2026-10-10: project
  `avhvbqn37ty7m8`, domain `dzd-d8yrvx1ko7im6o`, security group `datazone-avhvbqn37ty7m8-dev` and subnets
  `awsds-sandbox-private-usw2-az1` and `-usw2-az2` from the existing workflows' `NetworkConfiguration`, and
  the house image's digest from `./aws/devenv.py`.
- **0.2** The user upgraded the AWS CLI to 2.37.12 on 2026-10-10 (moved from Stage 10 0.2): 2.36.18 knew
  neither `create-workflow --code` nor the `Code` and `CodeSnapshottedAt` fields `get-workflow` returns, so
  no instrument could read where the portal stores the operator files.
- **0.3** `./aws/sandbox-orchestration.py`, read-only on `awsds-infra-sandbox-1`, first run 2026-10-10 as the
  before: `SO-1` the workflows, `READY` and created by the project role; `SO-2` their role, network and key;
  `SO-3` where the definition and the `Code` object live, with every version's definition saved under
  `aws/output/`; `SO-4` the runs and task instances; `SO-5` each `demo-devenv-` job against the boundary's
  settings and the registered image; `SO-6` the log groups; `SO-7` the `shared/orchestration-demo/`
  prefixes; `SO-8` CloudTrail's `CreateProcessingJob`, its caller, session and `vpcEndpointId`.
- **0.4** The files under `examples/sandbox-orchestration/` (decision 1), written 2026-10-10 and described in
  its README: `awsds-demo-job` (standard library only: per CSV, a JSON of the row count, the column names and
  the input's sha256, with a directory mode for the job and an S3 mode for the worker), each pass's
  importable definition, the operator files and a sample CSV. `render.py` filled the placeholders from live
  values, so no real value reached a tracked file.

### 1. The files in the project

- **1.1** The user copied `examples/sandbox-orchestration/awsds-demo-job/` whole to `~/shared/awsds-demo-job/`
  from a clone in a space (2026-10-10); the job reads it as its code input, `tests/` travelling along unrun. A
  drop is a copy of the sample into a variant's `inbox/`, made only when a workflow is about to run.
- **1.2** `SO-7` read the six objects back with the repository's byte counts, under the project key
  (2026-10-10).

### 2. A probe job

The first version of `demo-devenv-job` ran a probe in place of the project's command: the container's user,
the paths, the tag on create and the pull by a job belong to the platform, and a one-minute job answers them.

- **2.1** The user created `demo-devenv-job` in the portal's visual editor, which offers
  `SageMakerProcessingOperator` (verification i). A save with no operator file is refused, `Code not found in
  specified S3 location` (`SUP-252`): the editor sends `dev/operatorFiles/<workflow>.zip` on every create, so
  a `.py` in *Settings → Storage*, or an import into a new, empty workflow, which saved with `code: null`,
  gets through. The portal writes the definition before the create and deletes it after a refusal, and it
  injects seven `DataZone*` environment variables into every workflow (2026-10-10).
- **2.2** The processing form has no field for `NetworkConfig`, either KMS key or the tags, and demands
  `ContainerArguments` (`SUP-255`), so the whole workflow is imported as YAML (*Actions → Import definition
  file*) and the saved definition read back before the first run. The task's `config`,
  `devenv-job/demo-devenv-job.probe.yaml`, names every field the boundary and the project require
  (`serverless-workflows.md` §J), with `MaxRuntimeInSeconds` 1800 under the worker's 3600 s task cap. The job
  name takes the run's UTC time from `macros.time.strftime(..., macros.time.gmtime())`, since the service
  renders templates at run creation in a short, strict context (`SUP-269`).
- **2.3** The user dropped the sample into `devenv/inbox/` and ran the workflow from the portal. The first four
  runs (2026-10-10) met decision 6's two refusals and two template failures; the fifth (2026-10-11) created
  the job.
- **2.4** The probe's readings answered ii (the job's stream in `/aws/sagemaker/ProcessingJobs`), iii, iv
  (Production's CloudTrail, `BatchGetImage`), v (`SO-5`) and vi (`SO-8`); the definition was read back and
  committed (decision 1).
- **2.5** The container's user cannot write the output mount (verification ii, `SUP-240`): job
  `demo-devenv-20261011T024724` ended `AlgorithmError: , exit code: 1`. The image's `sudo` works inside a
  job, so every job's command opens with `sudo -n chown "$(id -u)" /opt/ml/processing/outbox` (`-n` fails at
  once where sudo would ask for a password), measured the same day on job `demo-devenv-20261011T033717`. An
  image tag for jobs was the larger alternative, a Stage 8 build.

### 3. The project's command, end to end

- **3.1** The user imported `devenv-job/demo-devenv-job.project.yaml` over the probe (closing Stage 10's 0.4
  and verification i with 2.1 and 2.2's fields). The command is 2.5's `chown`, then `exec` of decision 2's
  interpreter, `/opt/awsds/venv/bin/python -m awsds_demo_job --input /opt/ml/processing/inbox --output
  /opt/ml/processing/outbox`, with `PYTHONPATH` at `/opt/ml/processing/code/src`. The interpreter is named by
  absolute path because a `ContainerEntrypoint` replaces the image's entry point, so the distribution's
  `_entrypoint.sh` and its `PATH` do not apply.
- **3.2** The user dropped the sample and ran the workflow (2026-10-11).
- **3.3** Run `f9L7CKQzmUQWQTR`, 2026-10-11: three tasks `SUCCESS` (7 s, 758 s, 7 s), job
  `demo-devenv-20261011T041223` `Completed` in 485 s on `python 3.13.15 at /opt/awsds/venv/bin/python`, and
  `outbox/20261011T041223/sample.result.json` byte for byte the local run's result, the `inbox/` empty. Each
  import deleted and recreated the workflow, restarting its version count (`SUP-253`).
- **3.4** A run with an empty `inbox/` ended `SUCCESS` after the sensor's 600 s timeout, `soft_fail`
  skipping the downstream tasks (verification xi, `SUP-275`).

Steps 3.5-3.8 ran, at the user's request (2026-10-11), the case the runbook's J1 is for: a uv project whose
dependencies the house image partly lacks, packaged by `package-uv-job.py` and run by a fourth workflow,
`demo-devenv-deps`.

- **3.5** `awsds-demo-deps` turns each CSV into `awsds-demo-job`'s summary and a Parquet table. It depends on
  `petl` (pure Python) and `msgspec` (an extension module), both absent from the house environment, and on
  `pyarrow`, which the house environment holds, pinned by J1 step 3 to the image's 24.0.0; its command
  prints each dependency's version, folder and extension module. The folder is 176 files: the project,
  msgspec 0.22.0 with `_core.cpython-313-x86_64-linux-gnu.so`, and petl 1.7.29; the local summary is
  `awsds-demo-job`'s result, sha256 `1b2bc4d7…a248191`. `demo-devenv-deps` is `demo-devenv-job` with the code
  input at that folder, `PYTHONPATH` at its root, and the sensor on `inbox/?*`.
- **3.6** The user built the folder in a space by J1 step 2 and copied it to
  `~/shared/jobs/awsds-demo-deps-0.1.0/` (2026-10-11), once `fcc760b` let the script run there: the
  repository's `.python-version` had chosen its interpreter, which the image's `UV_PYTHON_DOWNLOADS=never`
  refused (Lesson 65). The copy reached S3 as the 176 files plus a zero-byte marker per folder (`SUP-222`).
- **3.7** `devenv-job/demo-devenv-deps.yaml` was imported into a new, empty workflow, *Settings → Storage*'s
  pre-filled operator-files location emptied before the save, and run from the portal (2026-10-11).
- **3.8** Run `aB2zorz48GP67hx`, 2026-10-11: three tasks `SUCCESS` (5 s, 791 s, 6 s), job
  `demo-devenv-deps-20261011T230601` `Completed` in 450 s with its imports as verification xvi reads them, the
  summary pass 3's result byte for byte and the Parquet table the laptop's, both under the project key. The
  run measured the lag of a job's `Completed` and of a run's state (`SUP-237`, `SUP-273`).

### 4. `demo-python-operator`

Stage 10's verification (xv), moved here: whether vendored dependencies run with no internet path, and whose
identity a worker task's calls carry.

- **4.1** `operators/build.sh` built `python-operator.zip` on 2026-10-11, holding `demo_tasks.py`,
  `awsds_demo_job/`, petl 1.7.28 (`py3-none-any`) and PyYAML 6.0.1 (`cp312`, `manylinux2014_x86_64`, with its
  compiled `_yaml`), vendored with `--platform manylinux2014_x86_64 --python-version 3.12
  --only-binary=:all:`. The callable `demo_tasks.run` prints the caller's ARN and the
  vendored package's version and `__file__`, and for each object under `python/inbox/` writes the result to
  `python/outbox/<run>/`, deleting the source only after the write returns. The definition is
  `operators/python/demo-python-operator.yaml`, `python_callable: demo_tasks.run`; its sensor watches
  `python/inbox/?*`, because a space's `mkdir` leaves a folder marker that `*` matches.
- **4.2** The user created the workflow in the portal with the archive uploaded as one `.zip` in *Settings →
  Storage*, and the rendered definition imported. The form split `python_callable` into *File* `demo_tasks`
  and *Function* `run`, the *File* naming a module inside the archive. The first run, `hmcXpEy18zOKCPR`
  (2026-10-11), failed in the worker's environment preparation, before any task (decision 7).
- **4.2a** The trail `sandbox/endpoint-audit/` measured the refusal (decision 7 (a)), applied 2026-10-11 and
  destroyed at 6.5. Its S3 network activity events with `errorCode` `VpceAccessDenied` are the only record
  this account can hold of a gateway endpoint's refusal (`SUP-047`, verification xv). A positive control,
  `demo-bash-operator`'s `endpoint_refusal` listing `sentinel-cogs` from the worker (5.0), and a second
  failing run of `demo-python-operator` all read `VpceAccessDenied` through Sandbox's S3 gateway endpoint.
  The planned CloudTrail Lake event data store was refused (`SUP-046`), creating nothing; the empty state
  object stays in `awsds-sandbox-tfstate` under `sandbox/endpoint-audit/`. The trail was the first CloudTrail
  resource this project created in a member account, the revision trigger `POLICIES.md` names for its
  CloudTrail absence; no statement followed, and `POLICIES.md` records the trigger met, the trail being an
  instrument in Sandbox destroyed when the decision closed.
- **4.3** Run `N05WyTNjUcdxbw0`, after decision 7's apply, 2026-10-11: `SUCCESS` in 96 s, answering vii's
  first half, viii and x; the result is byte for byte the processing job's, under the project key, the
  source deleted. The run was started from the CLI as the infrastructure user, the portal's session having
  ended (`SUP-016`).

### 5. `demo-bash-operator`, and the PyPI negative

- **5.0** The control for decision 7's premise: `operators/bash/demo-bash-operator.probe.yaml`, the first
  version of `demo-bash-operator`, Bash tasks with inline commands and no `Code` object, on the worker and the
  network the failed Python run had. Run `b7FgLsjotHxaCde`, 2026-10-11, saved with `Code` null once the
  pre-filled field was emptied, prepared its worker for every task, so the `Code` object is decision 7's
  variable. `caller_identity` read `/opt/mwaa-serverless-venv/bin/python3` 3.12.14 with boto3 1.43.1 and
  answered x; `reach_pypi` answered ix. `endpoint_refusal` listed `sentinel-cogs`, a public bucket in the
  region, with virtual-hosted and path-style addressing: the project role's
  `DataLakeCrossAccountS3Permissions` and the boundary allow `s3:ListBucket` on another account's bucket,
  so only the endpoint policy can refuse, and it did, a bare `AccessDenied` in about 35 ms (`SUP-094`).
  `SO-3` fails a probe that carries a `Code` object, and `SO-4` passes when `reach_pypi` is `FAILED` and every
  other task `SUCCESS`.
- **5.1** The operator files: `awsds_demo_job/` at the archive's root and `reach_pypi.sh`, which reaches PyPI
  with Python's `urllib` and with `pip download`, each with a 10-second timeout; Python rather than `curl`,
  because the worker's image is not ours.
- **5.2** The exercise, imported over the probe: the sensor on `bash/inbox/`; `run_command`, `python3 -m
  awsds_demo_job.s3 --bucket <bucket> --inbox <prefix>/bash/inbox/ --outbox <prefix>/bash/outbox/` on the
  worker's 3.12; and `reach_pypi`, whose command is the script's name, the form the portal documents for an
  uploaded script, placed after `run_command` so its failure cannot hide the exercise.
- **5.3** Run `xn9EZ2kgVIMcI7h`, 2026-10-11. The import did not replace the saved probe (`ConflictException`,
  `SUP-252`), which was deleted first with the user's approval. `run_command` `SUCCESS` in 9 s, its
  `PYTHONPATH` already carrying `/usr/local/airflow/dags`; `reach_pypi` `FAILED` in 13 s, the operator having
  rendered `reach_pypi.sh` into a temporary file and run it with `bash` (`SUP-271`). The result is byte for
  byte the other two variants', under the project key; every `SO-` check passes, and the trail recorded no
  refusal.

### 6. Close

- **6.1** The records went to `docs/SMUS.md` §"The workflow surface", `AWS_STATE.md` (decision 3),
  `PRICING.md` (the run costs), `lessons.md` (Lesson 65) and Stage 10, whose decision 7 took the processing
  input's missing version pin (2026-10-11 and 2026-10-12).
- **6.2** The log, [`log-stage-06i-sandbox-orchestration.md`](../../log/log-stage-06i-sandbox-orchestration.md).
- **6.3** Decision 5, taken 2026-10-12: keep.
- **6.4** The user lowered the session on 2026-10-12 (`make down ENV=sandbox`, then `make hub-down`).
- **6.5** The trail `sandbox/endpoint-audit/` was destroyed on 2026-10-12 after a last reading: its bucket
  held 4.2a's three events alone, so no S3 endpoint refusal followed `vpc-v0.4.0`'s apply through pass 4's
  re-run, pass 5 and pass 3b. The slice left `layers.py`, `conventions.md` §6 and `terraform-live/README.md`;
  its code is recoverable from `c0baddd`.

## Decisions due while executing

1. **Where the reference copy of the files lives** (0.4). **Taken 2026-10-10 (the user): this repository,
   `examples/sandbox-orchestration/`, with the two directions split**, as templates with a placeholder for
   every account-scoped value: the files are code a person reviews, and a procedure that depends on a file
   only its author holds runs for its author alone (Lesson 61). The code is written here and uploaded to
   the project. The definition's source is the portal, which generates and versions it: before a pass the
   repository holds the importable definition, and after it the definition the portal holds, read back
   (`get-workflow`'s `WorkflowDefinition`, the YAML *View code* shows) and committed with the same
   placeholders. The pre-commit check on account ids keeps the real values out of the repository copy.
2. **Which interpreter the job runs** (3.1). **Taken 2026-10-10 (the user): the house environment,
   `/opt/awsds/venv/bin/python`** (Python 3.13 up to `default-v0.6.0` and 3.12 from `default-v0.7.0`, the
   *Python (awsds dev-env)* kernel), the one this repository curates, rather than the distribution's
   `/opt/conda/bin/python` (3.12, its default `python3` kernel). Either is named by absolute path. The worker
   variants run on the worker's own 3.12 regardless, so their packages are built for `cp312`.
3. **The log groups the exercise creates as a side effect**: `/aws/sagemaker/ProcessingJobs` and one
   `/aws/mwaa-serverless/<domain>-<project>/<workflow>` per workflow, all without retention (`SUP-254`).
   **Taken 2026-10-12 (the user): recorded under `EXC-10`**, whose open decision is the same one, a group the
   service chooses that no slice declares, rather than a retention set by hand or an adoption into
   `sandbox/sagemaker/`. Read the same day: `ProcessingJobs` has no retention and no CMK; the six
   `/aws/mwaa-serverless/` groups, two of them for 6d's deleted workflows, have no retention and the
   project key.
4. **The inbox contract** (2.2). **Taken 2026-10-12 (the user): any file under the variant's `inbox/`,
   consumed as a prefix, one drop at a time.** A file that lands between the job's download and
   `remove_source` is deleted unprocessed, recoverable as a noncurrent version because the bucket is
   versioned. The general case, many files with unknown names, was handed to Stage 10 with the measured
   limit: a templated list arrives as a string, because `render_template_as_native_obj` is ignored.
5. **Keep or delete at close** (6.3). **Taken 2026-10-12 (the user): keep** the four workflows, the code
   under `shared/` and the results under each `outbox/`: they bill nothing at rest, they are the reference
   Stage 10's authoring started from, and the quota is 100 per account. No `inbox/` held a file: `python/`
   and `bash/` keep a folder marker their `?*` sensors do not match.
6. **The operator's existence check** (2.4). `SageMakerProcessingOperator.execute()` describes the name it
   proposes before creating the job, counts only a `ValidationException` as absent, and has no parameter to
   turn it off (Amazon provider 9.32.0, `SUP-268`); the project role may describe only a job tagged with its
   project, so the first run failed before any job existed (`SUP-267`). **Taken 2026-10-10 (the user): a
   grant in Terraform**, the `[P]` slice `sandbox/workflows/`: `DescribeProcessingJob` on `processing-job/*`
   when `aws:ResourceTag/AmazonDataZoneProject` is absent, so a name not yet taken passes and a job of
   another project, which SMUS refuses to create untagged, stays out of reach. The next run met the create's
   own refusal, `sagemaker:AddTags` on the `AmazonDataZoneProject` tag, so the policy gained a second
   statement the same day: that tag alone, with the caller's value, on a job that carries no project tag or
   the caller's (policy `v2`). The grant keeps the operator Stage 10 promotes; the alternative, a
   `PythonOperator` creating the job and a `SageMakerProcessingSensor` waiting for it, needed no Terraform
   but was a Sandbox shape the promoted workflow would not share. The slice's later statements are
   `serverless-workflows.md` §G.
7. **How a workflow with a `Code` object reaches its code inside the perimeter** (4.2). The first
   `demo-python-operator` run (`hmcXpEy18zOKCPR`, 2026-10-11) failed in the worker's environment preparation,
   before any task, having never downloaded the archive. The options were (a) measure the refused request,
   then name the bucket in the S3 gateway endpoint's allow-list; (b) the worker variants outside the VPC,
   which moves the workers outside every control this estate places on them; (c) no `Code` object, each
   task fetching the project's code from the project's storage. **Taken 2026-10-11 as (a)**, the applies
   authorized by the user. The trail (4.2a) read a `GetObject` by the service principal `airflow-serverless.amazonaws.com`
   of the snapshot at
   `mwaa-serverless-code-files-<AWS-owned account>-<region>-prod/<account>/<workflow>/<version>/<key>`,
   refused with `VpceAccessDenied` by the gateway endpoint (`SUP-270`). `vpc-v0.4.0` adds the family
   `mwaa-serverless-code-files-*-<region>-prod` to the `vpc` module's `default_aws_buckets`,
   `sandbox/foundation` applied it, and the re-run ended `SUCCESS`. The name belongs in the module's default
   rather than in Sandbox's `s3_endpoint_allowed_bucket_names`, which replaces the whole list, because
   workflows in Staging and Production fetch their code the same way. The list was written on 2026-08-16
   (Stage 3 pass 1), the day before AWS gave the two operators a `Code` object, so the dependency was new
   rather than missed; neither guide page names the bucket, and the list's names come from documentation or
   measurement (Lesson 23). **Closed 2026-10-12**: the trail recorded no refusal after the apply, and it was
   destroyed (6.5).

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Which fields does the portal's editor offer for a serverless workflow, and is `SageMakerProcessingOperator` among its tasks (moved from Stage 10 0.4)? **Answered 2026-10-11: yes, as a form** with no field for `NetworkConfig`, either KMS key or the tags (2.2, `SUP-255`). *Actions → Import definition file* carries them, and the saved definition kept every field, adding only `is_paused_upon_creation: false` | 2.1, 3.1 |
| ii | Can the house image's user write to the output mount the job creates? **Answered 2026-10-11: no.** The container runs as `sagemaker-user` (uid 1000, gid 100) and the platform creates the three mounts as root, mode 755 (`SUP-240`); 2.5's `sudo chown` is the way through | 2.4 |
| iii | Does `CreateProcessingJob` carrying `AmazonDataZoneProject` succeed, while `sagemaker:AddTags` excludes `AmazonDataZone*` keys? **Answered 2026-10-10: no.** The create is also authorized as `AddTags` and refused (run `FVyFira1LY3BuGi`), and decision 6's second statement is the grant | 2.4 |
| iv | Does a job pull the house image cross-account by digest, and as which principal and session? **Answered 2026-10-11: yes**, as the project role with session name `SageMaker`, outside the VPC: Production's CloudTrail holds three `BatchGetImage` by digest from Sandbox, two at the create and the pull at the job's start, none through a VPC endpoint (`SUP-241`) | 2.4 |
| v | Does the boundary admit a job carrying its four settings, with no other deny naming it? **Answered 2026-10-11: yes.** `CreateProcessingJob` with the four settings and the project tag succeeded | 2.4 |
| vi | Which door does the worker's `CreateProcessingJob` take? **Answered 2026-10-11:** Sandbox's `sagemaker.api` interface endpoint, from the worker's address in `awsds-sandbox-private-usw2-az2`, as the project role with session name `AmazonMWAAServerless`; no network interface holds the address after the run | 2.4 |
| vii | Where does the portal store the operator files, and does `CodeSnapshottedAt` move with each edit? **Answered 2026-10-11.** The portal stores one uploaded `.zip` as it is at `dev/operatorFiles/<file>` and pins its S3 version; the service copies it to `mwaa-serverless-code-files-<AWS-owned account>-<region>-prod/<account>/<workflow>/<version>/<key>`, the copy the worker fetches (`SUP-270`). A description-only save of `demo-bash-operator`, the code pinned to the same S3 version, made a new workflow version and moved `CodeSnapshottedAt`, and the portal uploads the file again at every save, a refused one included (`SUP-256`) | 4.3, 5.3 |
| viii | Does a vendored dependency import with no internet path, and which copy wins against the pre-installed set (from Stage 10 (xv))? **Answered 2026-10-11: yes, and the pre-installed copy wins.** `petl` 1.7.28 imported from `/usr/local/airflow/dags/petl/`; the archive's PyYAML 6.0.1 lost to the worker's 6.0.2 in `/opt/mwaa-serverless-venv` (`SUP-274`) | 4.3 |
| ix | Does a reach for PyPI fail visibly, in seconds, and with which wording (from Stage 10 (xv))? **Answered 2026-10-11: yes, in about 2 s per reach, at name resolution**, as `[Errno 16] Device or resource busy` in urllib and pip: the Sandbox DNS Firewall answered `NXDOMAIN` with `BLOCK` for `pypi.org` (`/awsds/sandbox/dns-firewall`, `SUP-272`), and no packet left for PyPI | 5.0, 5.3 |
| x | Whose identity do the worker task's AWS calls carry (from Stage 10 (xv))? **Answered 2026-10-11: the project role, session `AmazonMWAAServerless`**, through Sandbox's `sts` interface endpoint from the worker's private address | 5.0, 4.3 |
| xi | Does `soft_fail` end an empty-inbox run `SUCCESS`, and what did the wait bill? **Answered 2026-10-11: yes**, after 611 s of one task, about 0.015 USD. The API reads the skipped sensor's `Status` as `NONE` and creates no instance for the downstream tasks (`SUP-275`) | 3.4 |
| xii | What did each run cost, read from the run and job durations? **Read 2026-10-11: about 0.029 USD per processing run**, with or without dependencies, 15 task-minutes and 450-485 s of `ml.t3.medium`, the processing task holding its worker for the whole job; a worker variant's run 0.0029 to 0.0044 ([`PRICING.md`](../../PRICING.md)) | 3.3, 3.8, 6.1 |
| xiii | Do the outputs land encrypted with the project key? **Answered 2026-10-11: yes**, the probe's object and the project's result both `aws:kms` with the project key and the bucket key on, written by the project role in the job's session through S3. The direct `CreateGrant` refused at each create does not reach them (`SUP-242`) | 3.3 |
| xiv | Does decision 6's grant let the existence check through, and does it leave another project's jobs out of reach? **First half answered 2026-10-11: yes.** The first `DescribeProcessingJob` got `ValidationException` ("Could not find requested job"), not `AccessDenied`, and the create followed. The second half needs a second project's jobs, and is a reading of the condition until measured | 2.4 |
| xv | Which bucket does a worker with a `Code` object read its code from, and do network activity events record a gateway endpoint's refusal? **Answered 2026-10-11: `mwaa-serverless-code-files-<AWS-owned account>-<region>-prod`, read by `airflow-serverless.amazonaws.com` itself; and yes**, with `errorCode` `VpceAccessDenied`, under the trail's `CloudTrail-NetworkActivity/` prefix, a path-style request naming its bucket as a virtual-hosted one does (`SUP-047`, `SUP-270`) | 4.2a |
| xvi | Does a processing job import a vendored pure-Python package and a vendored extension module from its code input, while the house environment serves what it holds? **Answered 2026-10-11: yes.** `petl` 1.7.29 and `msgspec` 0.22.0 loaded from `/opt/ml/processing/code`, msgspec's `_core.cpython-313-x86_64-linux-gnu.so` included, and `pyarrow` 24.0.0 from `/opt/awsds/venv`; the outputs are byte for byte the laptop's (`SUP-238`). The input is a prefix the job reads at each run, with no version to pin | 3.8 |

## Risks

- **Every job's first write depends on the image's passwordless `sudo`** (2.5): an image that drops it breaks
  every job.
- **A pre-installed package wins silently on the worker** (`SUP-274`): the worker imports its boto3 1.43.1
  whatever the archive bundles, so code written against the house image's newer boto3 can fail only there.
- **A package built in the house environment may not import on the worker**: 3.13 against 3.12 up to
  `default-v0.6.0`, and the platform tag after; 4.1's build flags are the guard.
- **A peer's endpoint groups.** A bare `make up ENV=sandbox` removes the optional groups a peer session raised,
  so the session is raised with the union of the groups in use, after telling the peers.
- **A run outside a session fails partway.** The S3 gateway endpoint is `[P]`, so the sensor can succeed, and
  the first call that needs an `[E]` endpoint fails: `sagemaker.api` in `run_project`, `logs` for the task
  logs.
- **Decision 6's grant reaches a job that carries no project tag**, a job a principal outside SMUS created
  untagged included, whose configuration any listed project role can then describe.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
