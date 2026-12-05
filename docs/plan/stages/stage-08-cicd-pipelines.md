# Stage 8 — CI/CD pipelines

| | |
|---|---|
| **Status** | **Done 2026-11-23**, closed on the user's direction ([`promotion.md`](../runbooks/promotion.md) §N.6 item 12; [the log](../../log/log-stage-08-cicd-pipelines.md)); opened 2026-10-12. The stage left: the deploy credential layer (`terraform-modules/deploy-role/`: `awsds-deploy-staging`, `awsds-deploy-prod`, `awsds-deploy-devenv-sandbox` and `awsds-deploy-sandbox-test`, each trusting the deploy runner's role alone; a misuse rule and `awsds-<env>-alerts` in Staging and Production); the deploy and test runners beside the build runner in `production/runners/`; the shared gates of `awsds/ci-gates` (`ci-gates/`); the dev-env release chain of `awsds/dev-env`, which ends at an image version with no domain write (decisions 7 and 18); the `app-etl` template (`examples/app-etl/`), whose tag pipeline ends in a GitLab release and a bundle in `awsds-prod-releases` (decision 20), then promotes through `staging-gate`, Staging's leg and `production-gate` (decision 28, 3.5); and this repository's offline gates on GitHub (step 6). Its last releases were R2's on 2026-11-23: `app-etl` `v0.7.0`, `app-dbt` `v0.1.1`, `app-ml` and `app-genai` `v0.1.0`, each through both targets. Later stages changed the promotion's form: [Stage 19](stage-19-smus-native-data-product.md) decision 19 (c) (2026-11-11) retired the `test` deploy, so the `bundle` job reads Sandbox's `dev` project and writes nothing there; release F (2026-11-16) made the CI/CD CLI the deployer of each leg (Stage 19 step 4.9); Stage 19 item 31 (2026-11-17, PR #308) retired release T's Terraform path: the application and orchestration slices, `awsds-<env>-app-boundary`, the orchestration policies and the `release.tf` records. The pipeline raises and destroys no shared slice (decision 27). Left owed, in [`promotion.md`](../runbooks/promotion.md) §N.5 since 2026-11-23: vii's third half (*A blueprint reconciliation*), xx's writing identity (*S3 data events*, Stage 11), xxiii's 50th version (*A workflow's 50th version*), xxvii's plan half (*An Amazon Linux release while the runners are up*, also in [`waiting-on-the-user.md`](../waiting-on-the-user.md)) and its retry (*No step provokes them yet*), and 4.6's transformed message (*A misuse rule firing*). Moot on the user's word of 2026-11-23: xxviii's `aws:RequestedRegion` trust clause (decision 29 (b)) and 2.5's trigger for a job role per application |
| **Prerequisites** | Stage 7 — the build runner, the registries with immutable tags, the protected-tag shapes (3.5), the recorded edition answer (3.3) that fixes both gates' CE form, and the mirror answer (7.1). **6d step 2** — the registration mechanism and the image the first pipeline release replaced: `default-v0.6.0`, version 6, registered at Stage 7 step 2.6. **6b** — `Staging` and its tree `terraform-live/staging/`. **6c** — every runner job is an explicit-proxy client, with no NAT |
| **Consumes** | [D5](../decisions/D05-sagemaker-egress.md), [D8](../decisions/D08-gitlab-hosting.md), [D14](../decisions/D14-supply-chain-account.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), [D35](../decisions/D35-sandbox-cardinality.md), [D38](../decisions/D38-single-egress-hub.md), [D41](../decisions/D41-sagemaker-application.md) (the application and its bundle, 2.5) |
| **Proves** | [INT-07](../integrations.md) (Staging pulling the application image), [INT-08](../integrations.md) (the two promotion deploy roles, distinguishable in CloudTrail), [INT-18](../integrations.md) (the dev-env deploy role reaching from Production into Sandbox, as far as the image version), [INT-25](../integrations.md) (the CI/CD CLI's `test` deploy reaching from Production into Sandbox's `test` project, decision 19; since [Stage 19](stage-19-smus-native-data-product.md) decision 19 (c), 2026-11-11, the `bundle` job's read of the `dev` project, with no write in Sandbox). **Exercises INT-17's automated half**: INT-17 was answered at 6d (the slice plus a hand attach to the domain's `DefaultUserSettings`), and this stage adds the pipeline making the image version, not the domain writes |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

**Forward constraint from D35:** step 1's registration writes into every unit's Sandbox, N = 1 today, an
image version in each and no domain write: every project has a SageMaker AI domain of its own (6d), and
each attaches the image once with no version number (decision 18). The targets, the per-target roles and
the trust-policy ARNs are enumerated from the authored map in `scripts/tfhygiene/backend.py`, so a vend adds
one map entry (Lesson 14). The promotion chain is untouched by N (D21, D35): one tag, one Staging leg, one
gate. `CI-6`'s image-parity check prints `note` ("N = 1, parity trivially true") until
a second unit exists (D35).

---

**Objective:** the three pipeline types the objectives name — dev-env, application build, deployment —
plus the promotion gate, on the Stage 7 supply chain. The **promotion boundary** is D17's four artifacts:
the container image (ECR), the model version (Model Registry, from Stage 9), the workflow/application code
(a git tag), and the Terraform that instantiates them.

## What this stage built, and in which accounts

| Where | What | Layer |
|---|---|---|
| `production/foundation/` | the deploy runner's role, instance profile and token container (4.3's anchors, `deploy-anchors.tf`), the role's read of `awsds-prod-releases` (decision 20), `awsds-deploy-prod` (INT-08), the misuse rule and `awsds-prod-alerts` (decision 5), the test runner's token container (decision 11), and `apply-application.tf` (4.1) | `[P]` |
| `staging/foundation/` | `awsds-deploy-staging` (INT-08, `deploy-role.tf`), the same rule and `awsds-staging-alerts`, and `apply-application.tf`, byte for byte Production's (`./scripts/check-copies.py`) | `[P]` |
| `sandbox/foundation/` | `awsds-deploy-devenv-sandbox` (INT-18), one per unit, on `deploy-role-v0.4.0` | `[P]` |
| `sandbox/workflows/` | `awsds-deploy-sandbox-test`, the identity of the pipeline's `bundle` job (decision 19, INT-25): trusted by the deploy runner's role alone, DataZone reads of the `dev` project and its catalog, every role change and every `PassRole` denied by its ceiling `awsds-sandbox-deploy-test-boundary` | `[P]` |
| `terraform-modules/deploy-role/` | one deploy role: its trust, its ceiling (named by the caller since `v0.5.0`, so two roles share an account), its state access and its misuse rule | — |
| `production/registry/` | the app-repository pull grant `APP_REGISTRY_CONSUMERS`, an authored entry beside `REGISTRY_CONSUMERS`: Sandbox at 2.4, Staging at 3.0 (INT-07); `awsds-prod-ecr-deploy`, the deploy jobs' image (3.1, 4.3); and `awsds-prod-releases` (decision 20) | `[P]` |
| `production/runners/` | the deploy runner (protected, project-locked, its role assuming only the deploy roles); the test runner (unprotected, no AWS identity reachable from its jobs, decision 11); the build runner's write to `awsds-prod-releases` | `[E]` |
| `<env>/app/app-etl/` | the application slices: Sandbox's applied by hand (2.4) until decision 21 retired it on 2026-10-16; Staging's and Production's applied by the pipeline's legs from `v0.3.3` (2026-10-24) to `v0.4.7` (2026-11-15), release T's path, removed at Stage 19 item 31. CI never applied an application into Sandbox | `[E]`, retired |
| GitLab, by hand | the `.gitlab-ci.yml`s, repository roles, protected release tags, the deploy and test runners' registrations, CI variables, and `awsds/ci-gates` (decision 10), written here under `ci-gates/` | — |
| GitHub | the offline-gates workflow (step 6) | — |
| `scripts/` | `layers.py`: refusals 8 and 10 (refusal 7 retired with the slices it held); `slices.py`: `-input=false` on every apply and destroy (Lesson 47), `--only` and `--profile` behind `make`'s `ONLY=` and `PROFILE=` (4.4); `backend.py`: `DEPLOY_ROLES`, `DEPLOY_ROLES_BY_SLICE` (decision 19), the dev-env target map, the app-consumer entry; `check-gitlab-ci.py` (6.4); `check-egress.py` (decision 27); `aws/cicd.py`: `CI-1` to `CI-9` | — |

## Passes

| Pass | Steps | What | Run |
|---|---|---|---|
| **0** | — | the recorded answers: the edition (Stage 7 3.3, both gates' shape), the registration mechanism (6d step 2, `dev-env.md` §B), the mirror policy (Stage 7 7.1); the current image's scan findings | read 2026-10-12 |
| **1** | 4 | the deploy credential layer: roles, the deploy runner, the misuse alarm | 2026-10-12 and 13 |
| **2** | 2, 5 | the application build pipeline, with the gates written once | 2026-10-13 and 14 (PR #125) |
| **3** | 1 | the dev-env chain, ending in the INT-18 image version | written 2026-10-14 (PR #131), run 2026-10-15 |
| **4** | 3 | the promotion chain, after Stage 9's platforms and with Stage 10's passes 1 and 2 (decision 23) | first promotion `v0.3.3` on 2026-10-24; last, R2 on 2026-11-23 |
| **5** | 6 | the infrastructure repository's own pipeline | 2026-10-12 to 2026-10-15 |

**Pass 0, read 2026-10-12.** CE v19.4.2 shows neither protected environments nor deployment approvals
(Stage 7 3.3, its verification iv), so both gates take the protected-tag shape (verification i). The
registration mechanism ran end to end at Stage 7 step 2.6: `default-v0.6.0` became Sandbox's version 6 in
`dev-env.md` §B's order. No mirror stands (Stage 7 decision 4), and this repository stays on GitHub. The
scans, read with `DescribeImageScanFindings`: `base` and `dev-env` at `default-v0.5.0` and `default-v0.6.0`
all read CRITICAL 0, HIGH 130, MEDIUM 88, LOW 4, UNDEFINED 45, against CRITICAL 30, HIGH 430 and MEDIUM 514
for 6a's `default-v0.1.0`, each scan complete between 1 min 42 s and 7 min 22 s after its push.
`DescribeImages` carries no scan field for any image in either repository, as its reference warns for
AWS-native basic scanning, so a reader of that call sees images that were never scanned. The distribution's
own digest has no scan: the cache repositories are created with scan on push off.

---

## Steps

### 1. The dev-env pipeline — the runtime release chain (D17, INT-17, INT-18)

The images every notebook and Studio app runs on, `base` and `dev-env`, go from a data-scientist-writable
repository to a steward-gated image version in every Interactive account. D17's "promote only the code" holds
only through a common ancestor: application images are `FROM base` by digest, never `FROM dev-env` and never
a base of their own, since two images built independently from one package list diverge at the first
rebuild. The repository stays writable by the data scientist; the control is who may release, the
`dev-env-stewards` gate. The chain ends at a new image version, so which runtime is approved is a queryable
fact; which one a space runs is read per space, a space keeping the version it was created with (Lesson 63).
The compute plane serves PyPI, Julia, crates and CRAN since 6d, so this chain carries what the image itself
holds: the conda-built R stack, the toolchains under `/opt`, the proxy literal, the assistant's pins.

- **1.0** `awsds/dev-env`'s roles, set 2026-10-12 at Stage 7 step 3.6: `data-scientists` Developer,
  `dev-env-stewards` Maintainer, the tag pattern `*-v*` protected with creation Maintainers-only, which in CE
  is the gate's whole authorization (Stage 7 3.3). The pattern is `*-v*`, not `v*`: a release is tagged
  `default-v<semver>` ([`docs/SMUS.md`](../../SMUS.md) §*Custom images*), which `v*` does not match, so a `v*`
  protection would open the gate to every Developer while reading as protected, and an unprotected tag is
  created successfully. The protection is therefore verified by a Developer's attempt to tag, never by reading
  the pattern back: on 2026-10-14 the data-scientist persona could not create `default-v0.0.0`. The recipe
  moved to GitLab first (decisions 6 and 16; the seed `f44f19e3`, merge request !1 at `69ad278e`), since a
  protected tag on a repository that does not hold the recipe gates nothing.
- **1.1** The chain, `awsds/dev-env`'s `.gitlab-ci.yml` (copy: `gitlab/awsds/dev-env/`), written 2026-10-14
  and first run 2026-10-15. Every push runs the `ci-gates` gates and `recipe-checks` on the test runner. A tag
  `<flavour>-v<semver>` runs `build-images` on the build runner with BuildKit rootless: `base` and `dev-env`
  pushed as `<tag>-<short sha>`, `dev-env` `FROM` the base by digest (`ARG BASE_REF`, since the recipe
  defaults it to `awsds/base:local` and the provenance records that name); then the smoke (1.2), `scan-base`
  and `scan-dev-env` (1.4), the manual `release-gate` (1.5), and `register` and `retire` on the deploy runner
  (1.6). The suffix `-<short-sha>` keeps two builds of one release tag from colliding where a tag is spent on
  first landing, and marks a pipeline build apart from the six hand builds and Stage 7's web-triggered
  `default-v0.6.0` (ledger: [`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md)
  §*The releases*); the flavour stays in front, so the registry's lifecycle rule can split per flavour with a
  plain `tagPrefixList`. The recipe's requirements: the SMUS BYOI specification and the activity-monitor
  extension; the CA root from the one source (INT-19), built with `CA_ROOTS_EXPECTED=1`; the uv project built
  `--frozen` with `UV_NO_CACHE`; the model pins in `managed-settings.json`, which must match `sandbox/bedrock/`'s
  grant and 6e's SCP; and the proxy `ENV` with the `NO_PROXY` literal. The literal must equal `sandbox/egress`'s **`no_proxy_all_groups`**: the runner cannot read Sandbox's state, so the literal is
  committed in the recipe, `./scripts/check-gitlab-mirror.py --plan` (`GM-1` to `GM-8`) and `./aws/devenv.py`
  `DE-3` check it before the tag and `DE-5` the registered bytes after, and an endpoint change is itself a
  release trigger (`dev-env.md` §E). The literals released: 70 names (`aafa08da98a61f5c`) to version 9; 72
  (`6faf2e4761622508`, `vpc-egress-v0.18.0`'s `mlflow` group) in `default-v0.9.1-746ef084`, version 10,
  pipeline #96 on 2026-10-25, after `default-v0.9.0` was spent at `pip-audit` on an aged lock; 73
  (`61f1e1646df12c14`, `vpc-egress-v0.19.0`'s `mwaa` group adding `airflow-serverless.us-west-2.api.aws`) in
  `default-v0.10.0-c8bac16e`, version 11, pipeline #109 on 2026-10-26 (!12), carrying decision 22's hook. The
  first tag, `default-v0.7.0`, failed its gate on an apostrophe inside `${BASE_DIGEST:-...}`, so
  `scripts/check-gitlab-ci.py` runs `bash -n` on every script item; the register path's two first-run defects
  were `SUP-318` and `SUP-306`; `default-v0.7.1` at `c268de48` then became version 7 (`build-images` 956 s,
  `register` 58 s).
- **1.2** The smoke: `dev-env` starts, every runtime resolves the pinned versions the manifest asked for (the
  image writes them to `/opt/awsds-runtimes.txt`), the key libraries import, and a client that does not trust
  the root fails; the job exports the manifests of both Pythons, R, Julia, the runtimes, the proxy list's
  digest and the imports. The image's environment is read from `.Config.Env` or `/opt/awsds-proxy.txt`, never
  from `docker run … printenv`: the Docker client's `proxies` block injects the host's `noProxy` into every
  container, outranking the image's own `ENV`.
- **1.3** Both images pushed to Production's ECR under the immutable tag; nothing consumes the digest until
  1.6, so selectability is what the release gate controls.
- **1.4** The scan gate waits for the push's own basic scan under a bound of its own, 900 s (5.4): `aws ecr
  wait image-scan-complete` gives up after 60 checks at 5 s, and `default-v0.6.0`'s `dev-env` scan completed
  7 min 22 s after its push. It reads `DescribeImageScanFindings` and never triggers a scan, basic scanning
  allowing one per image per 24 h (verification iv). It covers OS packages only and `pip-audit` (5.2) covers
  Python: the two compose to OS + Python and no further, so Julia, R and the baked Rust toolchain are looked at
  by nothing, a residual accepted with a named control, the Dev Env Steward's review of a version-pinned
  manifest ([`institutional-delta.md`](../institutional-delta.md), *"Vulnerability scanning of what the
  notebook image actually contains"*). Enhanced scanning does not close it: Inspector's ECR language list has
  no Julia and no R (Stage 7 decision 2). The gate informs and stops nothing since decision 1's amendment
  (2026-10-14). Since 2026-11-15 basic scanning fails every image this estate pushes (`SUP-437`), so its OS
  half reports nothing and `pip-audit` is the scan left; Stage 11 decision 9 holds the remedy, enhanced
  scanning.
- **1.5** The release gate is a blocking manual job, `when: manual` under `rules:`, so `allow_failure`
  defaults false and the pipeline stops; its artifacts hold the package manifests, the scan report and the
  smoke output. A byte diff is no evidence: a rebuild of an unchanged recipe moved the image by −11.8 MB, so
  the review reads what the manifests changed. In Premium it would be a deployment approval assigned to
  `dev-env-stewards`; in CE the manual job is the pause and 1.0's protected tag the authorization.
- **1.6** The version is a release artifact since decisions 7 and 18 (2026-10-15). `register` runs
  `release/versions.py register` as each target's `awsds-deploy-devenv-<unit>` (4.2), the targets found by
  the deploy runner's profile names (D35): `create-image-version` from the pushed digest, the release's semver
  as an alias, read back against that digest. `retire` deletes every version past the newest 10 that no space
  and no domain names, and lists the ones a space still names. No domain write follows: each domain attaches
  the image once with no version number, so the portal offers every version, newest first, and a new space
  pins the one it is created on; an existing space keeps its version until the steward moves it
  (`dev-env.md` §B), and a deleted version would strand it (`EXC-09`). Version 7 was the last release applied
  through `sandbox/dev-env/` with the tag as `-var`; version 8 (`default-v0.7.3`) the first under decision 18,
  created in 21 s, 29 min 3 s from the tag.
- **1.7** The release loop, measured 2026-10-15 on `default-v0.7.1`, a one-line change: merge request to
  registered version 37 min 38 s, about 24 min of it the pipeline's machine time and 11 min the steward's
  gate, the re-attach 11 min later. Written into [`architecture.md`](../architecture.md) §4.3 as the cost of
  a runtime change, which packages the compute plane serves do not pay.

### 2. Application build pipeline — the `app-etl` template (conventions §6, D21)

The second pipeline type, test, lint, docs and image, on the application repository, which follows
conventions §6's `app-etl` template and carries no Terraform (decision 12). It exercises the runner, the
registry and the step 5 gates before any deploy credential exists. The chain starts at the tag (D21).

- **2.1** `awsds/app-etl`'s roles, set 2026-10-14: `data-scientists` Developer, `deployment-managers`
  Maintainer, `v*` protected with creation Maintainers-only, the CE anchor of 3.5's gate. `v*` is right here:
  the flavour exists because `base` and `dev-env` branch by runtime, and an application does not, so
  application images are `v<semver>-<short-sha>`; an application that gains a runtime variant gets the
  flavour, and this pattern moves with it.
- **2.2** [`examples/app-etl/`](../../../examples/app-etl/README.md), written 2026-10-13 and in
  `awsds/app-etl` since 2026-10-14: a uv project on CPython 3.12 that turns every CSV in a directory into a
  Parquet table and a JSON summary. On every branch push `uv sync`, `ruff`, `pytest` and step 5's gates run
  on the test runner (decision 11); on `main`, Pages; on the tag, BuildKit `v0.34.0-rootless` by digest builds
  `smoke`, then pushes `app` as `v<semver>-<short sha>` to `awsds-prod-ecr-app-etl` and hands the digest to
  the scan gate as a dotenv report. The image is `FROM awsds-prod-ecr-base@sha256:94359041…1975`
  (`default-v0.6.0`'s base), never `FROM dev-env`, and the pin moves only at its developer's hand (decision
  26). The image is also the job image (Stage 10 decision 7, D41 item 7), which asks three things of it: the
  lock's dependencies in an interpreter the image names (`uv sync --locked --no-install-project`; `base`
  carries no `/opt/awsds/venv` and sets `UV_PYTHON_DOWNLOADS=never`); the output mount made the job's, since
  the platform creates the processing mounts root-owned (`SUP-240`), so the command opens with `sudo -n chown
  "$(id -u)" /opt/ml/processing/outbox`, which needs the passwordless sudo the SageMaker Distribution writes
  into `/etc/sudoers` (`ALL ALL=(ALL) NOPASSWD: ALL`, its v4.5 template, decision 8); and a smoke that writes
  to that mount with networking off (`RUN --network=none`), `src/` mounted read-only at
  `/opt/ml/processing/code`. The data-quality job class hangs here when it arrives (Stage 5a step 3.8): its
  rules run beside the ETL in the pipeline, because the governed account cannot run them (`DenyUserCompute`).
- **2.3** Run 2026-10-14: GitLab refused pipeline #12 at creation, a job named `image` being a global
  keyword, so the job is `build-image` (6.4); #13 and #14 ran green on the test runner, Pages serving at the
  project's unique domain `https://app-etl-ffa1fa.awsds-pages.internal`; #15 pushed `v0.1.0-d7e093a9`
  (3,796,518,899 bytes) in 217 s, and its scan gate failed on 593 `linux-libc-dev` findings past the
  baseline, which decision 1's amendment made a report.
- **2.4** `sandbox/app/app-etl/` (`[E]`, rank 58, decision 12), the by-hand engineering apply, written
  2026-10-13 and run once on 2026-10-14: the job `app-etl-20261014T175359` on `ml.t3.medium` read `Completed`,
  its two outputs under `alias/awsds-sandbox-data` (the first apply stopped on a security-group description
  carrying an apostrophe, `SUP-064`). Its `[P]` halves: `production/registry/`'s `APP_REGISTRY_CONSUMERS`,
  apart from `REGISTRY_CONSUMERS` (Lesson 51), which still grants Sandbox the pull, its projects pulling the
  application image; and `sandbox/data/`'s `awsds-sandbox-outputs` with the key statement
  `AllowApplicationJobRolesViaS3`, the root under the S3 `kms:ViaService` pin and an `aws:PrincipalArn` match on
  `awsds-<env>-app-*-job`, because a key policy naming an `[E]` role keeps a unique id the next session's role
  does not carry. Decision 21 retired the slice and both Sandbox halves on 2026-10-16 (the bucket emptied by
  hand, `force_destroy` being false; `sandbox/data/` `0 added, 1 changed, 6 destroyed`; the code left in PR
  #145). What stays in `layers.py` is refusal 8: a pipeline profile applies no slice in an Interactive
  account, so a deploy role's profile meets refusal 8 on every Sandbox `[E]` slice and refusal 1 on every
  `[P]` one (read 2026-10-18 with `DRY=1` and the policy simulator). The slice's rank 58 entry and refusal 7,
  which kept `make up` off every application and orchestration slice, left with them at Stage 19 item 31.
  Since Stage 19 decision 19 (c) the supply chain's one write path into Sandbox is the dev-env release's API
  calls (1.6, INT-18).
- **2.5** `app-etl` as a SageMaker application (D41, 2026-10-15), written 2026-10-16 and first run on `v0.2.0`
  and `v0.2.1` (2026-10-19). `manifest.yaml` and `workflows/app-etl.yaml` carry D41's four tasks in one
  workflow: `transform`, a Glue job whose Spark script writes one CSV (Spark names the file it writes, so the
  script copies the one part file to `trades.csv` and deletes the rest); `process`, a processing job on the
  application image with `src/` as its `code` input and the project key as its `VolumeKmsKeyId`, which
  Sandbox's D13 boundary requires of every job ([6i](stage-06i-sandbox-orchestration.md)); `summarize`, a
  Python task on the worker, its report the task's XCom; `write_result`, an `S3CreateObjectOperator`. Every
  path is under the project's `shared/app-etl/`, and every run overwrites the same keys. The tag's jobs after
  `build-image`:
  - `build-task-code` builds the Python task's code package from `code/` (5.6, class 2b) with Python's
    `zipfile`, into the folder the manifest includes, since `bundle` builds nothing; the manifest names the
    zip, since `bundle` reads an `include` as a file or a folder, never a glob (`SUP-283`);
  - `bundle` runs `aws-smus-cicd-cli bundle --targets dev` as `awsds-deploy-sandbox-test` on the deploy runner
    (decision 19, since Stage 19 decision 19 (c)) and fails on the CLI's *"Failed to get project
    connections"*, since `bundle` exits 0 for a project its caller cannot read (`SUP-352`); the bundle is the
    artifact step 3 promotes, packed with the variables unresolved;
  - `store-bundle`, on the build runner with the runner's own role, copies the zip to
    `s3://awsds-prod-releases/<application>/<tag>/`; `release`, on GitLab's `cli` image `v1.120.0` by digest,
    creates the tag's GitLab release, its notes naming the object, the image digest and the bundle's SHA256
    (decision 20). The same SHA256 reaches each leg as a job artifact, and a leg checks a downloaded bundle
    against it, never against the release's notes or anything kept beside the file (verification xxii).

  The digest `build-image` reports reaches the run as a stage variable: the manifest reads it as `${VAR}` and
  the workflow names it `{env.VAR}`, which `workflow.run` fills as the run's `OverrideParameters` (D41 item 1);
  a run whose definition names a parameter it does not carry fails at the render (`SUP-282`), so every
  `{env.VAR}` a workflow names is a stage variable of each stage, which the lint's `manifest` rule checks. The
  deploy image carries the CLI in `/opt/smus-cli`, pinned by hash, since `v0.2.0` (verification xxv), and no
  `glab`: the deploy runner runs no image outside `awsds-prod-ecr-deploy*` (`--docker-allowed-images`). A
  deploy spends one of a workflow's 50 versions (`SUP-266`, verification xxiii) and deletes nothing the bundle
  lacks (`SUP-348`, verification xxvi). The image is built on the tag alone, so a change of the lock first
  runs in Staging's leg. Up to `v0.4.6` the job `test-deploy` also deployed and ran the release in Sandbox's
  `test` project (`deploy --targets test --skip-validation --no-events`, the run followed with `trailLogs`
  in place of the bootstrap action `wait`, whose crash on CLI 1.0.9 no log records, and the run of the
  workflow the CLI's *"Workflow triggered"* line names, MR !9), after emptying the project's prefix and
  checking Sandbox's endpoints (verification xxiv). The job role in Staging and Production, taken by the user
  2026-10-22, was Stage 9's `awsds-<env>-job-exec`: the role that writes governed data stays out of the
  pipeline's hands, its grants name a role that outlives a session, and the name was wired already. Since
  release F every template workflow runs as its deployment project's role, and the trigger for a role per
  application, a second application in a target, is moot (the user's word, 2026-11-23): R2's four applications
  share that role in each target.
- **2.5a** The Terraform of decisions 19 and 20, applied 2026-10-16 from 17:28 to 17:40 UTC, each a Recipe A
  plan read before its apply: `production/foundation/` (the runner role's `releases` policy, the assume list,
  the output `deploy_role_arns_by_name`; planned with `-var-file=<project folder>/secrets/alerts.auto.tfvars`),
  `production/registry/` (the bucket, 6 added), `sandbox/workflows/` on `deploy-role-v0.5.0` (5 added, no misuse
  rule, decision 5) and `production/runners/`. The deploy image `v0.2.0` with the CLI was built at 20:54 UTC
  (pipeline #43; the first run failed because the project's `.dockerignore` readmits listed files alone), its
  digest pinned in `deploy_image_digest`, and `production/runners/` applied again at 21:07 UTC: all three
  runners replaced, the AMI parameter having moved (decision 25), the test runner's failed first boot among
  them (`SUP-066`, 4.3). The role's DataZone membership is verification xix.

### 3. Promotion pipeline — tag → Staging → Production (D20, D21, INT-07, INT-08)

The chain from a release tag on an application repository to a running artifact in Production, through an
integration-tested Staging leg, with a human gate before the leg (decision 28) and one after it (3.5). D20
puts a real account between the tag and Production: a stand-in sharing Production's account could catch a
schema error and never a permission error (Lesson 2). Sandbox work enters only through git (D21). The chain
runs on the deploy runner under two roles, `awsds-deploy-staging` for the Staging leg and `awsds-deploy-prod`
for 3.6, so CloudTrail tells which one ran (INT-08); a failure in the Staging leg stops the chain before
Production. Since release F (2026-11-16) each leg deploys the bundle into the account's deployment project
with the CI/CD CLI, through `scripts/deploy-application.py` (Stage 19 step 4.9), and runs no Terraform.
Release T's form, a Terraform apply of the application and orchestration slices from the bundle, ran from
`v0.3.3` (2026-10-24) to `v0.4.7` (2026-11-15) and was retired at Stage 19 item 31.

- **3.0** INT-07's enabling half: `APP_REGISTRY_CONSUMERS` gains Staging (`app-*` repositories only), applied
  2026-10-19 by the user in Stage 18's window (its 4.4). A SageMaker job's image is pulled by the job's own
  role through the service, session `SageMaker` (`SUP-241`), never through Staging's `ecr.*` endpoints, so the
  repository policy admits the Staging account and the pulling role holds `ecr:BatchGetImage`,
  `GetDownloadUrlForLayer` and `GetAuthorizationToken`. Release T also carried the application ceiling
  `awsds-<env>-app-boundary`, applied 2026-10-22 in each `foundation/` and deleted at Stage 19 item 31: `[P]`
  and the infrastructure user's, since the deploy role's `DenyChangingTheCeilings` refused it
  `iam:DeletePolicy` and `iam:CreatePolicyVersion` on `awsds-<env>-*-boundary`; an allow-list of what Stage
  10's execution and chain roles did, so no role the pipeline created reached a lake bucket, Lake Formation,
  another key or another role. The deploy roles' own ceiling is `Allow *` minus denies, because the
  infrastructure user writes their identity policies.
- **3.1** `staging-check`, the leg's first job since decision 27 (2026-10-24): `scripts/check-egress.py
  staging egress` as `awsds-deploy-staging` reads the slice's state, each endpoint it holds `available`
  (`DescribeVpcEndpoints`) and its DNS Firewall association `COMPLETE` (`GetFirewallRuleGroupAssociation`),
  and fails while the slice is down with `make up ENV=staging ONLY=egress` and the identity that runs it, the
  infrastructure user with `InfrastructureAccess` in Staging, who raises it before the tag
  ([`promotion.md`](../runbooks/promotion.md) §T). The leg's shared prelude does three more things: it checks
  the proxy itself, one request through `proxy.awsds.internal:3128` to an AWS name outside its `NO_PROXY`,
  since `make up`'s hub check reads the hub through the laptop's profile and is waived on the runner (6c step
  7.2), and the runner reaches `ec2`, `iam` and every service SharedServices has no endpoint for only through
  the proxy (verification xv); it runs in the deploy image, `awsds-prod-ecr-deploy`, built from this
  repository's toolchain with `make`, `uv` and Python 3.14, since the targets are `uv run` scripts pinned to
  the repository's Python (Lesson 65) and `hashicorp/terraform` carries none of them; and it clones the mirror
  `awsds/infrastructure` with the job token and prints its commit (decision 2). Before decision 27 the job
  raised the slice itself (`make up ENV=staging ONLY=egress PROFILE=awsds-deploy-staging AUTO=1`).
  `staging/probes/` was retired 2026-10-18 with no state, Staging peering with `VPC-Networking` alone since 6c
  step 3.1, so `staging/egress/` is the account's only `[E]` slice. Since release F no leg runs Terraform: a
  leg reads its role's `state_read_keys` as JSON (`scripts/tfhygiene/states.py`). `staging-gate` opens the leg
  (decision 28).
- **3.2** `staging-deploy`: the bundle downloaded from `awsds-prod-releases` with the deploy runner's own
  role (decision 20) and checked with `sha256sum -c` against the SHA256 the tag pipeline passed before any file
  of it is read, then deployed into Staging's deployment project by the CI/CD CLI as `awsds-deploy-staging`
  (`scripts/deploy-application.py`), every account value read at run time. Stage 18's `stage-18-deploy` was
  the leg's template (`resource_group`, `timeout: 45m`). The image is pulled at the run by the job's role
  through the service, so INT-07 is proven by 3.3's run (verification v), not by the deploy. Release T's form
  applied `staging/app/app-etl/` and `staging/orchestration/` from a plan Stage 10 2.3's `lint-plan` had read,
  after `scripts/release-application.py --lint` wrote the release's tree under
  `awsds-staging-outputs/applications/app-etl/<tag>/` with `MANIFEST.sha256`.
- **3.3** `staging-test`: the tests are API calls from the runner or jobs inside Staging, since no network
  path leads from `VPC-SharedServices` into Staging (D38) and Staging's proxy plane refuses everything. Since
  Stage 19 decision 19 (c) this is the release's first run anywhere. The job starts the chain's state machine
  and follows it to a terminal state (Stage 10 decision 19, Staging's schedule `DISABLED`), then reads the
  run's report and the product table as the deploy role. A principal that is not a project member starts a
  workflow by IAM plus `kms:GenerateDataKey` and `Decrypt` on the workflow's key (`SUP-258`), and a table's
  existence is read by a principal holding `DESCRIBE` on it, never by `glue get-table` without a grant.
  Staging has no mirror of the lake (Stage 9 decision 3): the leg reads the governed lake in place,
  read-only, through the share. **The snapshot**, option A, taken by the user 2026-10-26: the Glue job reads
  the governed table at one snapshot, the one `--SOURCE_SNAPSHOT` names or else the table's current one
  (`VERSION AS OF <id>`), and records it beside its CSV, which the processing job's summary and the run's
  report carry as `source`; written in the template (PR #269), first run on `v0.4.7`'s legs on 2026-11-15.
  Option B, a pin carried from Staging to Production by id (Stage 9 step 4's reproducible test), waits until
  it is a requirement. Stage 9 3.4's approval half is a manual job of this pipeline on the deploy runner.
- **3.4** Staging's teardown, retired by decision 27 (2026-10-24): the pipeline destroys nothing in Staging,
  as in Production, and the user's `make down ENV=staging` takes the account down after the leg. When it ran
  (`make down ENV=staging PROFILE=awsds-deploy-staging AUTO=1` in `after_script`), step 8.6's Studio apps
  hook, `down-studio-apps.py`, stopped it at the mirror's `0236a99d`, signing in with a profile the runner
  lacks; since `c60ad8d6` a deploy profile's `down` skips the hook, refusal 8 confining a deploy profile to
  the Workloads accounts, where `DenyInteractiveSageMakerSurface` refuses `CreateDomain` and `CreateApp`
  (verification xii). With `--profile` naming a deploy role, `slices.py`'s `prepare()` passes `--pipeline` to
  `gen-tfvars.py` (decision 14). The first user down after a pipeline apply, 2026-10-25, met Lake Formation's
  refusal of the application table's delete, the deploy role having created it (`SUP-103`).
- **3.5** `production-gate`: a blocking manual job (`when: manual` under `rules:`), `resource_group:
  production` serialising deployments, whose `needs:` names the Staging leg's jobs and `production-check`,
  never `needs: []`: a manual job carrying `needs: []` starts past a failed earlier stage, as Stage 18's
  `stage-18-deploy` did on 2026-10-21. Its evidence is the Staging leg's results in the jobs' artifacts (3.9).
  In Premium it would be a deployment approval assigned to `deployment-managers` on a protected environment;
  in CE the authorization is 2.1's protected tag, who can start a release, and the manual job is the pause
  where the evidence is read ([`institutional-delta.md`](../institutional-delta.md)). Stage 18 measured the
  protection's edges ([`gitlab.md`](../runbooks/gitlab.md) §K): a pipeline is protected or not from its
  creation, a branch named under Protected tags stays unprotected, and a stuck job holding a `resource_group`
  is cancelled before another job can take it.
- **3.6** `production-deploy` as `awsds-deploy-prod`: `scripts/check-egress.py production workloads-egress`
  first (decision 27), failing while the slice is down with the user's `make up ENV=production
  ONLY=workloads-egress`; then the same bundle, checked against its SHA256, deployed by the CI/CD CLI into
  Production's deployment project; the same image by digest, nothing rebuilt. The pipeline never runs `make
  up` or `make down ENV=production`, which act on every `[E]` slice of the account: `production/warehouse-compute/`
  refuses this role by SCP (4.1), and without `ONLY=` a `make up` applies `production/runners/` without
  `BUILD=1` and destroys the build runner.
- **3.7** Release T recorded each promoted release in the application slices' `release.tf` (the tag, the image
  digest, the bundle's SHA256 and the S3 `VersionId`s Stage 10 1.1 pinned), so the approved version did not
  live only inside an `[E]` resource's state (Lesson 4): `v0.3.3` in PR #254, `v0.4.2` in PR #255, `v0.4.6`
  in PR #261 and `v0.4.7` on 2026-11-15. The records left at Stage 19 item 31; since release F each deploy
  records its stage variables in SSM `/datascience/<env>/applications/<app>/stage-variables` (Stage 19
  decision 23 (a)).
- **3.8** The by-hand path, proven once, the rule of conventions §6: a rebuild that only works from CI is the
  same bug as one that only works by hand. Run 2026-10-23 as `awsds-infra-staging`, before the pipeline's leg:
  Staging's `egress/` raised by the user, `v0.2.1` written with the promoted lint, `staging/app/app-etl/` and
  `staging/orchestration/` applied, the chain `SUCCEEDED` at its third execution after the worker's XCom
  encryption needed `kms:GenerateDataKey` in the data key's statement and in the execution role's (`SUP-276`,
  `orchestration-v0.2.0`), then `make down ENV=staging`; `awscc`'s workflow applied under
  `InfrastructureAccess` in 7 s. Stage 10 decision 12's deny on writes to `applications/*` exempts
  `InfrastructureAccess`, and the outputs bucket's principal branch and the data key's `AllowTheReleaseRoles*`
  statements admit it beside the deploy role, so the laptop can write a release's tree. The parity is
  verification xi.
- **3.9** `DeploymentManagerAccess`'s read of a promotion's evidence, `identity/sso/`'s owed row (Lesson 34):
  no S3 grant, taken by the user 2026-10-22. The deployment manager reads the evidence where 3.5 puts it, in
  the manual jobs' artifacts, which GitLab serves itself (`proxy_download`, `production/tooling/gitlab.rb.tftpl`)
  to the project's members, `deployment-managers` among them, and the release's notes name the bundle's
  object, the image digest and the SHA256. A grant would read nothing: a release's S3 objects are under
  customer-managed keys, and the set's own `DenyDecryptOutsideTheWorkflowService` refuses `kms:Decrypt`
  outside the workflow service's encryption context (Stage 10 decision 11); carving
  `alias/awsds-prod-registry` out of it would open every object under that key to the approver, CodeArtifact's
  included. Revision trigger: evidence a promotion needs that GitLab does not serve.

### 4. The deploy credential layer — roles, the deploy runner, the alarm (principle 2, INT-08, INT-18)

The deploy roles, the dedicated deploy runner whose instance profile is the only path to them, and the
misuse alarm above both. No static keys, and no GitLab OIDC: to validate a job's ID token STS fetches the
issuer's discovery document and JWKS over the public internet, and a VPN-only GitLab (D8, D14) serves
neither, so the instance profile is the machine credential (principle 2); OIDC remains the target design if a
minimal public issuer surface ever exists (Stage 13, `institutional-delta.md`). The build runner holds no
deploy permissions (Stage 7 step 6.1), so a second, protected runner keeps an ordinary CI job off the deploy
credential. D14's consequence, softened by D20: the deploy runner and its Production target share an
account, so a compromise has to survive the Staging leg, which crosses an account boundary, and the gates;
inside the account the scoped roles and 4.6's alarm compensate. Pipelines run under the deploy runner's
instance profile and these roles, never an SSO profile or a stored key.

- **4.1** `terraform-modules/deploy-role/` builds each deploy role: a trust admitting exactly the deploy
  runner's role ARN, `sts:AssumeRole` only (an enumerated principal, never a wildcard account); the ceiling
  `awsds-<env>-deploy-boundary`, `Allow *` with the denies under it (no change to a deploy identity or a
  ceiling), which each role carries itself; its state access; and the misuse rule (4.6). Callers:
  `production/foundation/deploy-anchors.tf` (`awsds-deploy-prod`, the runner's anchors, `awsds-prod-alerts`),
  `staging/foundation/deploy-role.tf` (`awsds-deploy-staging`, `awsds-staging-alerts`),
  `sandbox/foundation/deploy-role.tf` (4.2) and `sandbox/workflows/deploy-role.tf` (decision 19);
  `DEPLOY_ROLES` and `DEPLOY_ROLES_BY_SLICE` in `backend.py` generate the names and the accounts. Applied
  2026-10-12, Production first, since IAM refuses a trust policy naming a role that does not exist. Since
  release F the promotion roles apply no slice and write no state (`state_prefixes = []`): a leg reads the
  role's `state_read_keys` (`scripts/tfhygiene/states.py`). Their grants are `apply-application.tf`, one
  inline document copied byte for byte into both `foundation/`s and held there by `./scripts/check-copies.py`,
  now the egress read of decision 27, and `deploy-project.tf`, the CLI form's managed policy (Stage 19 step
  4.8). Release T's grants, applied 2026-10-22 and deleted at Stage 19 item 31: the application halves, which
  Stages 9 and 10 specified, and the orchestration grant, Stage 10 1.5's enumeration, attached as two
  customer-managed policies (`awsds-<env>-deploy-orchestration-resources` and `-access`,
  `apply-orchestration.tf`), since it measured 7,836 characters in Staging, where IAM caps a role's inline
  policies at 10,240 together and a managed policy at 6,144, white space not counted. The application half
  let a deploy role create a role and write its policies only with `awsds-<env>-app-boundary` attached (an
  `iam:PermissionsBoundary` condition); IAM evaluates that key for six actions alone, so
  `UpdateAssumeRolePolicy`, `DeleteRole` and `TagRole` were scoped by role name, the only bar between the
  pipeline and the trust of `awsds-prod-job-exec`, which carries no ceiling; on 2026-10-24 the legs' calls, replayed
  through the policy simulator, added the provider's `states:ValidateStateMachineDefinition` while it plans
  (`SUP-320`) and Staging's `iam:CreateServiceLinkedRole` (`SUP-260`). Two later stages amended the grant and
  are named at both ends (Lesson 34): Stage 9 step 9.4's Redshift Data API grant and Stage 10 step 1.5's
  enumeration; Stage 10's INT-14 `awscc` applies were the ceiling's real test. What no grant can add: the root
  SCP's `DenyRedshiftCostGuardTamperingExceptInfrastructure` exempts only `InfrastructureAccess`, so
  `awsds-deploy-prod` can neither update nor destroy `production/warehouse-compute/`. Stage 18's three inline
  documents on `awsds-deploy-staging` (2026-10-20 to 2026-10-22) left its `IAM` user profile and
  `IAM_ROLE_SESSION_GROUP` profile in the domain, where no delete API reaches them. Each topic's subscriber
  comes from an untracked `alerts.auto.tfvars` the user writes, and a check block says on every plan when it
  is missing.
- **4.2** `awsds-deploy-devenv-<unit>` (INT-18), one per `DEPLOY_ROLES` row in each unit's `foundation/`:
  `awsds-deploy-devenv-sandbox` for unit 1 (`awsds-deploy-devenv-dev` died with the second Interactive
  account, 6b). Narrowed by decision 18 on 2026-10-15 (`deploy-role-v0.4.0`, `state_prefixes` empty): it
  applies no slice and holds no state; it finds the image by name, creates, reads and deletes its versions,
  reads their aliases, and reads every space and domain for the version each names; its ceiling denies every
  role change and every domain and space write. `CreateImageVersion` has no dependent action in the service
  authorization reference (read 2026-10-15). A general deploy role is never reused here: this is the one flow
  where the supply chain writes into the accounts where people work.
- **4.3** The deploy runner, `awsds-prod-runner-deploy` (a Name tag `./aws/cicd.py` reads), `[E]` in
  `production/runners/`, registered Protected (it runs only jobs on protected refs) and locked to
  `awsds/dev-env` and the application projects, tag `awsds-deploy` with no untagged jobs. Its role is `[P]`
  while the instance is `[E]`: a trust policy that names a role stores the role's unique id, so a role
  re-created under the same name would be trusted by no deploy role; the role, its instance profile and its
  token container are anchors in `production/foundation/`. The role assumes exactly the roles
  `deploy_role_arns_by_name` names (the three of `DEPLOY_ROLES` and `awsds-deploy-sandbox-test`), pulls the
  deploy image from `awsds-prod-ecr-deploy`, and reads its token, the CA root parameter, `awsds-prod-releases`
  (decision 20) and the registry's state (decision 14), nothing else. Job containers reach the instance
  profile because the declarative policy defaults the IMDSv2 hop limit to 2 org-wide (verification ii). First
  applied 2026-10-13 (deploy image `v0.1.0`, `sha256:1b1a5830…a53a`; runner #3, first boot 3 min 31 s).
  Hardened 2026-10-16 (PR #147): each runner template retries the CA root's read, the wait doubling from 2 s
  to 32 s for five minutes, since an instance created in the same apply as its role can meet `NoCredentials`
  on its first call (`SUP-066`). Read offline on a stand-in `aws` with the sleeps simulated: no failure reads
  once, three failures read at the fourth try after 14 s, and a failure that never ends stops at the
  fourteenth try, 318 s in. The build and test instances `depends_on` their role's module, since the
  instance profile names the role alone. The user data stays under EC2's 16 KB: it grew from 7,354 to 8,390
  bytes (build), 7,347 to 8,379 (test) and 9,717 to 10,717 (deploy). The `gitlab-runner` release and the AMI
  follow decisions 24 and 25.
- **4.4** `make up` and `make down` take `ONLY=` and `PROFILE=`, passed to `slices.py --only` and
  `--profile`; every command of the run, the `[D]` hook's included, runs as the profile named, and a deploy
  role's profile meets refusal 8 in an Interactive account and refusal 10 in a deployment target. The
  runner's `~/.aws/config` declares each `awsds-deploy-*` profile as `role_arn` + `credential_source =
  Ec2InstanceMetadata`, rendered from the same map, so nothing is ever exported into a shell (Lesson 25); with
  a deploy role's profile, `prepare()` passes `--pipeline` to `gen-tfvars.py`, which reads the registry's state
  through the runner's own profile (decision 14). On the runner `make`'s hub check is waived, since it reads
  Production through the laptop's profile; 3.1's own proxy check replaces it.
- **4.5** The runner's registration: the user created runner #3 on 2026-10-13 (UI, authentication token
  `glrt-…`, Stage 7's flow), marked it Protected, locked it to the projects, and stored the token in
  `awsds-prod-runner-deploy-token`, the Secrets Manager secret the user data reads at boot, never a git-ignored
  file (a worktree has none) and never a user-data literal.
- **4.6** The misuse alarm, D14's compensation, in Staging and Production: an EventBridge rule on the
  CloudTrail `AssumeRole` of the account's deploy role by any caller but the deploy runner's role, to
  `awsds-<env>-alerts` (decision 5). Rule names `awsds-staging-deploy-misuse` and `awsds-prod-deploy-misuse`,
  a contract with `./aws/cicd.py` `CI-7`. EventBridge classes `AssumeRole` as a read-only management event,
  which a rule in the default `ENABLED` state never matches, so the rule takes `state =
  "ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS"`, and `CI-7` fails a plain `ENABLED`. Since
  `deploy-role-v0.2.0` the pattern matches `userIdentity.principalId` with `anything-but` prefix `<runner role
  unique id>:`, because a deploy role's own account records a cross-account caller with no ARN (`SUP-048`);
  `CI-7` fails a pattern that exempts the runner by anything else. The rule catches a successful misuse only:
  a refused `AssumeRole` records no `roleArn` (`SUP-044`) and is recorded in the caller's account alone, read
  from the trail by `errorCode`. Since `deploy-role-v0.3.0` the target carries an input transformer, one line
  each for the rule, the time, the role, the caller's principal id, type and account, the session name, the
  source address and the event id, and no credential (the raw record carries the new session's access key id
  and session token, `SUP-049`); no field the caller writes freely goes in, since EventBridge does not escape
  an extracted value. The transformed message is unread until a rule fires
  ([`promotion.md`](../runbooks/promotion.md) §N.5, *A misuse rule firing*). An `AssumeRole` through the
  global STS endpoint is logged outside the rules' Region (`SUP-051`); decision 29 closed that path. The
  builder is out of scope by construction (Lesson 18): `awsds-infra-*` applies directly, and CloudTrail is
  what records it.

### 5. Security gates — written once, included by every pipeline (Lesson 12)

The gates are one file every pipeline includes from the GitLab project `awsds/ci-gates` (decision 10), each
finding class with a named tool and a named blocking rule, the tier of every tool checked (Lesson 12): a gate
that only warns is documentation. GitLab Dependency Scanning is Ultimate, so the dependency gate is
`pip-audit` (PyPA) in an ordinary job; Secret Detection is Free; the ECR gate (1.4) covers OS packages only
and informs since decision 1's amendment. Written 2026-10-13 under [`ci-gates/`](../../../ci-gates/README.md)
and in GitLab as `gates-v0.1.0` (`9ae8f1b4…`) since 2026-10-14; the project is private, the persona groups
read it as Reporter, and `main` and `gates-v*` are Maintainers-only.

- **5.1** `checkov` 3.3.11 over the Terraform directories a pipeline names, blocking on its failures.
- **5.2** `pip-audit` 2.10.1 over the runtime set each uv lock pins: `uv export --locked` in one step and the
  hashed export audited in the next, never a pipe, since a pipe hands back `pip-audit`'s exit code and a failed
  export would audit nothing and pass (Lesson 46). It blocks on a vulnerability with a fixed version
  (decision 1), fails when it audits fewer packages than the export pins, and reads a per-project accepted
  list (decision 15). It reaches OSV through the proxy on the build plane, which is `open`
  ([6c](stage-06c-networking-hub.md), [D38](../decisions/D38-single-egress-hub.md)): any public name answers,
  so `osv.dev` needs no list entry and an unlisted host is not a 403 there.
- **5.3** GitLab's Secret Detection template (`Jobs/Secret-Detection.gitlab-ci.yml`, Free) with its analyzer
  by digest (`7.39.0`) on every branch, and a gate job that fails on any finding the template's job reports
  and never fails on; the Ultimate dashboards are not pretended.
- **5.4** `.gates-ecr-scan`, 1.4's gate shared by both image pipelines: it waits for the push's own basic
  scan under a 900 s bound and lists each CRITICAL or HIGH finding absent from the lineage's baseline, chosen
  by the repository the image was pushed to; since `gates-v0.2.0` it may fail without stopping the pipeline,
  and since 2026-11-15 it fails on every image (`SUP-437`). `baselines.gitlab-ci.yml` seeds the SageMaker
  Distribution lineage from `default-v0.6.0` (HIGH 130, 121 of them `linux-libc-dev`) and the deploy lineage
  from `v0.1.0` (the two curl CRITICALs, HIGH 8). Tested offline with a stand-in `aws` serving the real scans:
  both seeds pass, and a missing baseline entry, a refused call, a `FAILED` scan and an unknown repository fail.
- **5.5** The blocking rule is decision 1, written into the gate file and the log, never left to each
  pipeline's author; amended 2026-10-14: the ECR scan informs.
- **5.6** The D28 workflow lint, with the rules [6d](stage-06d-unified-studio-remainder.md) step 4 and
  [6i](stage-06i-sandbox-orchestration.md) supply: the `lint` command of `awsds-workflows` (decision 9),
  written 2026-10-16. Every application pins it by commit, `4401f91` (`awsds-workflows` pull request #29)
  since R2; verification xiv read the rules at earlier pins, `3c1708e`, `ff25eae` and `d856982c`. Its `test` job runs `lint .`
  in the authoring mode with `--image-repository "$IMAGE_REPO"` and one `--instance-type` per name of
  `LINT_INSTANCE_TYPES`, the seven of the ceiling `terraform-modules/sagemaker-denies` holds
  (`allowed_instance_types`), which the `Workloads` SCP and Sandbox's project boundary carry; both options
  since 2026-10-18, in GitLab since MR !2. It refuses a workflow definition that (verification xiv):
  - **(a) carries a project-scoped reference**, one that would resolve to nothing in Staging or Production. In
    either mode: `datazone_usr_role_*`, a `dzd-` domain id, `DataZone*` and `ProjectS3Path` variables,
    `domain_id`/`project_id`, `smus-projects`, `alias/awsds-<env>-project` and `dev/operatorFiles/`. In the
    promoted mode alone: `AmazonDataZoneProject`, a `datazone-<project>-dev` prefix, a
    `datazone-glue-network-connection-` name, and a CI/CD CLI variable (`{proj.*}`, `{domain.*}`, `{env.*}`) or
    a placeholder left unresolved. The domain and project the portal injects at save time are invisible in the
    YAML, so the rule reads the rendered file, never the portal;
  - **(b) hard-codes a `start_date`**, which is rewritten at deploy time rather than promoted, or sets a
    `schedule` or `schedule_interval`, since a state machine starts every promoted workflow (Stage 10 decision
    13);
  - **(c) uses an operator outside MWAA Serverless's supported list** (the Amazon-provider operators plus
    `PythonOperator` and `BashOperator`, added by AWS 2026-08-17), names `SageMakerNotebookOperator` (6d
    decision due 14 (b)) or `SageMakerUnifiedStudioNotebookOperator` (the rule `operador`, `awsds-workflows`
    `4401f91`, merged 2026-11-21, `TM-34`), or exceeds a service cap: 3600 s per task, 50 KB per definition,
    `retries` above 3 or left implicit (the service defaults it to 1, `SUP-266`), `retry_delay` above 300 s;
  - **(d) references a definition or code object without a pinned S3 `VersionId`**: no rule, since the
    `VersionId` is a field of the `CreateWorkflow` call's `DefinitionS3Location`, not of the YAML the lint
    reads;
  - **(e) names a container by anything but an ECR URI and digest**, or names `awsds-prod-ecr-dev-env` at all:
    a job runs the application image, never the notebook one. A placeholder passes in the authoring mode, as
    `app-etl`'s `{env.JOB_IMAGE_URI}` does, so the first half bites on a rendered copy; the second half is
    carried only under `--image-repository`;
  - **(f) submits a SageMaker job without the five settings** Stage 9 step 3.5 enforces (`VpcConfig`, network
    isolation, inter-container encryption, a volume key, an instance type inside the ceiling), or whose
    `MaxRuntimeInSeconds` plus about 13 minutes of provisioning, pull and teardown exceeds the 3600 s task cap
    while the operator waits; a refusal at run time names the policy and never the statement, so CI is the
    only place that can say which one is missing. The lint reads a `SageMakerProcessingOperator` and carries
    `VpcConfig`, network isolation, inter-container encryption and the runtime cap, 2820 s; the instance type
    only under `--instance-type` (`ml.m5.2xlarge` and `ml.g5.xlarge` refused, `ml.t3.medium` accepted); the
    volume key only in the promoted mode;
  - **(g) templates what the service does not render**: `dag_run`, or a method called on a macro's result; a
    template sees `macros`, `ti`, `task_instance`, `params`, `ds`, `ds_nodash`, `ts` and `ts_nodash` only;
  - **(h) gives a processing job a code input outside the application's own prefix**: the code input of a
    `SageMakerProcessingOperator` (`InputName` `code`, or mounted at `/opt/ml/processing/code`) must lie under
    the folders the manifest copies to the shared connection, or under each `--prefix` for one rendered file,
    and nothing is checked when it has none. A `ProcessingInput` takes no version, so the prefix is the pin (D28
    class 2d; release T's was `applications/<app>/<tag>/src/`, kept from change by Stage 10 decision 12). The
    comparison with the release's manifest has no rule.

  The invocation each clause needs, and the owner of what the template's line leaves off (Lesson 71):

  | Clause | Switched on by | In the template's line | Owner of the gap |
  |---|---|---|---|
  | (a)'s authoring patterns, (b), (c), (g), (h)'s prefix, `glue`, `manifest` | `lint <folder>` | yes | — |
  | (e)'s repository | `--image-repository` | yes, `awsds-prod-ecr-app-etl` | — |
  | (f)'s instance type | `--instance-type`, once per type | yes, the ceiling's seven | — |
  | (f) for a training task, `SageMakerTrainingOperator` | `treino` in `lint <folder>`; its `TrainingImage` under `imagem`, AWS's repository admitted by `--algorithm-repository` | yes, since `d856982c` | — (Stage 10 step 5.1) |
  | (a)'s promoted patterns, (e) on a rendered copy, (f)'s volume key, the Glue task's creation keys (Stage 10 rule (6)) | `lint <file> --promoted --prefix` | no: the mode reads one rendered file | release T's legs, through `release-application.py --lint`, until Stage 19 item 31 |
  | (2c)'s slice side, an application slice's `aws_glue_job` | `lint-plan <plan.json> --prefix` | no: it reads a saved plan | release T's legs, through `scripts/lint-plan.py`, until Stage 19 item 31 |
  | (f) for any other operator | no rule | — | the first workflow that uses one |
  | (d)'s `VersionId` | no rule: a field of the call | — | Stage 10 step 2.4 (release T) |
  | (h)'s objects against the release's manifest | no rule | — | Stage 10 step 2.4 (release T) |

  The same lint reads `manifest.yaml` and refuses a `content` that takes anything from outside the tag: a
  `content.storage` item that names a connection, a `content.git` item, `content.notebooks` enabled, or a
  `content.quicksight` dashboard exported from the service, with any of which `bundle` packs what a project, a
  remote repository or an account holds instead of the tag's files (D21; the CLI's 1.0.9 code, read
  2026-10-15). Its rule `manifest` admits a catalog item that publishes nothing (`skipPublish`) and asks for no
  access, since `awsds-workflows` `196acee` (2026-11-12, Stage 19). It also refuses an `{env.NAME}` that a workflow uses and a
  stage's `environment_variables` does not declare, a `workflowName` that no copied YAML exposes, a workflow
  `code` that is not a `.py`, `.sh` or `.zip` under a storage `include`, and, since `ff25eae`, an `include`
  with a glob.

  **Artifact class (2b)**, the operator code package, is D28's since 2026-10-13, beside (2c), a Glue job's
  script, whose definition-side rule is the lint's `glue`: the script of a `GlueJobOperator` and each file
  its `--extra-py-files`, `--extra-jars` and `--extra-files` name lie under the code input's prefixes, and the
  copied folders' scripts pass rule (a)'s patterns. (2b) is the workflow's `Code` object: one `.py`, one `.sh`
  or a `.zip` of at most 250 MB, every dependency vendored at the archive root for Linux x86_64 and Python
  3.12, versioned by the service together with the definition. The job builds and checks it: no package the
  worker already carries (its pre-installed copy wins anyway), no `__pycache__`, no secret (the service copies
  the archive outside the account), and every `python_callable` naming a module at the archive's root,
  imported with networking off against the worker's pre-installed packages on x86_64 CPython 3.12, on an
  `amd64` runner. A Bash task's script is rendered as a Jinja template with the code folder on its
  `PYTHONPATH`, so the job renders each `.sh` the same way before it runs it. The tool is `awsds-workflows`
  ([`serverless-workflows.md`](../runbooks/serverless-workflows.md) §T), which CI installs by URL at a commit
  the application records, never by name, so two builds of one tag cannot differ; its archives have run on
  workers since `v0.2.0`'s job 202 (2026-10-19). A processing task's code input is class (2d): a
  `ProcessingInput` names a prefix read at each run, with no version to pin ([Stage
  6i](stage-06i-sandbox-orchestration.md) verification xvi), so rule (h) covers it, and Stage 10 decision 7
  keeps the code out of the image.
- **5.7** What the SMUS CI/CD CLI is: `aws-smus-cicd-cli` deploys only into existing SMUS projects. D41
  (2026-10-15) made it the deployer of the Sandbox projects and the bundle's maker: `deploy` puts an
  application from its repository into the `dev` project (the content synced into the project's S3, the
  workflow born by the bootstrap action `workflow.create` with the project role, `manual_only`, six tags),
  `run` and `workflow.run` test it there, and `bundle` produces the artifact the pipeline promotes. The lab's
  first deploy into `dev` (2026-10-15) needed `--skip-validation` (`SUP-280`) and `--no-events`. Stage 8 kept
  it out of the deployment targets, which held no project, since associating one meant carving `datazone:*`
  out of the `Workloads` SCP; [Stage 19](stage-19-smus-native-data-product.md) decision 6 (b) (2026-10-31)
  gave each target a deployment project and made the CLI every leg's deployer from release F, with
  `DenyDataZoneEntirely` revised by its decision 13.

### 6. The infrastructure repository's own pipeline (conventions §6, Stage 7 step 7)

CI for this repository, which lives on GitHub while GitLab hosts the application repositories, and the
mirror that lets the deploy jobs read it. Conventions §6 sends the wildcard-ARN check into this pipeline. The
offline gates need no AWS credentials: `plan` and `apply` stay by hand under
[`terraform-changes.md`](../runbooks/terraform-changes.md) (decision 3).

- **6.1** The mirror `awsds/infrastructure` (decision 2), set up 2026-10-15 by the user
  ([`gitlab.md`](../runbooks/gitlab.md) §M): private, `main` protected for Maintainers, the job token's
  allowlist admitting the projects whose jobs clone it, and `main` pushed through a second remote, `gitlab`,
  never a second push URL on `origin`, which would send every session's push there too. Pull mirroring is
  Premium, and a VPN-only GitLab is reachable by neither GitHub nor its Actions runners, so the CE path is a
  dual-push from the laptop (the manual-path shape of INT-13), refreshed in the same sitting as any change the
  pipelines consume; each deploy job prints the mirror's commit, so a stale mirror shows in the evidence.
- **6.2** [`offline-gates.yml`](../../../.github/workflows/offline-gates.yml), written 2026-10-12, on every
  pull request and by hand: `pre-commit run --all-files` (`fmt`, `validate -backend=false`, `tflint`,
  `checkov`, `ruff` and the repository's own hooks) and `make check`, with no AWS credentials and no `plan`.
  What a hosted runner lacks is set up in the workflow: the tool versions `CLAUDE.md` pins (a pin is a claim
  about the machine, Lesson 65), `TF_PLUGIN_CACHE_DIR`, and `git config --global
  url."https://github.com/".insteadOf "git@github.com:"`, since every module source is an SSH URL and the
  repository is public. Every action is pinned by commit. Every folder is initialised one at a time before the
  hooks run, because the plugin cache is not safe for concurrent writes, and an init that rewrites a committed
  lock file fails the job. The validate hook runs three folders at a time: its default, one per CPU less one,
  failed five module folders with "Failed to load plugin schemas" on the 11-core laptop. `validate` is not a
  plan, and the gate says so in its own output (Lesson 54).
- **6.3** Proven 2026-10-12: PR #123's run `38314108044` passed in 7 min 50 s, and a deliberate `terraform
  fmt` violation failed run `38328376553` at `terraform_fmt`.
- **6.4** [`check-gitlab-ci.py`](../../../scripts/check-gitlab-ci.py), in `make check` and pre-commit since
  2026-10-14, after GitLab refused `awsds/app-etl`'s pipeline #12 for a job named `image`: it fails a job
  named after a global keyword and a `needs:`, `dependencies:` or `rules:needs` entry naming no job of its
  pipeline, and runs `bash -n` on every script item (1.1). `awsds/ci-gates` is read from `ci-gates/` at the
  same commit, not at the include's `ref`; a template, remote or component include is listed as not read.
  GitLab v19.4.2's source reserves eight of the ten keywords: a top-level `default` or `workflow` holding
  `script`, `run`, `trigger` or `needs` becomes a job and the keyword is lost, and the check refuses it all the
  same.

---

## Decisions due while executing

Each was decided during the stage and written into the log with its recommendation (Lesson 16).

1. **The blocking rule for the scanners** (1.4, 5.2, 5.5). Every image inherits the SageMaker
   Distribution's findings, identical in `base` and `dev-env` (pass 0), so a severity-only rule blocks
   everything or nothing. Taken by the user 2026-10-12: block on a CRITICAL or HIGH finding absent from a
   baseline committed beside the gate, the findings of the release the steward last approved, starting from
   `default-v0.6.0`'s, which holds no CRITICAL, so every CRITICAL blocks until it is written into the
   baseline by name; `pip-audit` blocks on a known vulnerability with a fixed version. **Amended by the user 2026-10-14**: the ECR scan informs and blocks no deployment, the operator reading its findings in the job's
   log, after the first application release met 593 `linux-libc-dev` findings past the baseline from two days
   of the vulnerability source on an unchanged package set; `pip-audit`, Secret Detection and `checkov` still
   block. The deploy image's two CRITICALs, Debian 13's curl with no fixed package, were accepted by name as
   its baseline on 2026-10-13. **The zlib pair, taken 2026-10-26** by the user as the Dev Env Steward:
   `CVE-2026-85091` on `zlib` and `zlib1g` 1.3.dfsg-3.1ubuntu2.2, new in `default-v0.9.1`'s scans, entered the
   SageMaker Distribution lineage's baseline by name, dated and attributed, in
   `ci-gates/baselines.gitlab-ci.yml`, released as `gates-v0.6.0` (`d0b895c8`). Since 2026-11-15 the scan
   reports nothing (`SUP-437`, 1.4).
2. **The infrastructure-repository mirror for the deploy jobs** (6.1). Taken by the user 2026-10-12: a
   dual-push from the laptop, no standing mirror machinery, the printed commit as the staleness instrument. A
   copy rather than a clone of GitHub from the job (the build plane is `open` and the repository public)
   keeps what runs with a deploy role a GitLab act: a Maintainer of `awsds/infrastructure` pushes it, and a job
   token reads it only from a project on its allowlist, so a merge on GitHub reaches no deploy job until it is
   pushed (Lesson 67); the modules still come from GitHub, pinned by tag. **Kept by the user 2026-10-22** as the promotion jobs' reader, after decision 18 had removed its first reader: the job token's allowlist admits
   the application projects, `awsds/deployment-managers` joins the project, and the `awsds/dev-env` entry and
   the stewards' Reporter seat leave ([`gitlab.md`](../runbooks/gitlab.md) §M).
3. **The infrastructure pipeline's credentials** (6.2). None, taken by the user 2026-10-12: offline gates
   only. GitHub OIDC would work, since the RCP excludes `sts:AssumeRoleWithWebIdentity` from
   `EnforceOrgIdentitiesOnRoleAssumption` (`CT.STS.PV.1`, `POLICIES.md`), and is declined while `plan` and
   `apply` are deliberate by-hand acts; `institutional-delta.md` records OIDC as the institutional answer.
4. **Deploy runner size** (4.3). `t3a.small` (0.0188 USD/h), taken by the user 2026-10-12: a `t4g.small`
   (0.0168/h) needs an `arm64` deploy image, and the build runner is `amd64` with rootless BuildKit and no
   emulator, so a `RUN` step in an `arm64` stage has nothing to execute it.
5. **The alarm target** (4.6; Stage 9 6.2 and Stage 10 3.1 and 5.3 consume it). One topic per deployment
   target, `awsds-<env>-alerts`, created here and subscribed to the operator's address, taken by the user
   2026-10-12; Stage 12 adopts it. On 2026-10-12 no member account had a topic, and forwarding to
   Management's bus would put a cross-account rule in the path of every alarm and the break-glass topic
   `awsds-org-break-glass-alerts` in the path of routine ones. Sandbox's `awsds-sandbox-alerts` is Stage 12's
   (`sandbox/observability/`, 2026-10-18), and `sandbox/warehouse/alarms.tf` names it; no misuse rule watches a
   Sandbox deploy role (4.6).
6. **Where the image recipe lives** (1.0). In GitLab's `awsds/dev-env`, taken by the user 2026-10-12: the
   protected tag is the steward's control only on the repository that holds what it builds, and the brief
   names GitLab as the source-code control ([`objectives.md`](../objectives.md)). Widened by decision 16.
7. **Whether the dev-env hand half can shrink** (1.6). Taken 2026-10-12 as neither lever, then re-read
   2026-10-15 on a probe image: `UpdateDomain` on `CustomImages` was accepted with apps running (`SUP-215`); an
   entry with no `ImageVersionNumber` makes the portal offer every version of the image, newest first, and
   `CreateSpace` pins the chosen number into the new space; `VendorGuidance ARCHIVED` hides nothing, and an
   archived version still starts; a deleted version leaves the picker and strands the spaces that name it; a
   space's alias resolves at each start, and the portal then banners the space as an outdated SageMaker
   Distribution. Taken by the user 2026-10-15: **attach once with no version number, and retire by deletion**: one domain write per domain on both app types, after which a release is the pipeline's
   `create-image-version` behind the steward's `release-gate`.
8. **Who owns a processing job's output mount** (2.2). The image keeps passwordless `sudo` and the job's
   command opens with 6i's `chown`, taken by the user 2026-10-12; running jobs as root would widen every job's
   container to root for a mount's sake.
9. **Where the D28 workflow lint lives** (5.6). A `lint` command in `awsds-workflows`, taken by the user
   2026-10-12, so one pin covers rendering, packaging and the lint; `app-etl`'s CI installs the tool by URL at
   a pinned commit.
10. **Where the shared gates live** (5.1-5.5). A GitLab project of their own, `awsds/ci-gates`, included with
    `include:project` pinned by commit, taken by the user 2026-10-13: the rules and the baseline side by side,
    edited by its maintainers alone, so no gated team edits the gate that stops it and no copies diverge
    (Lessons 14, 33), and no pipeline's creation depends on GitHub and the proxy, as `include:remote` would.
    The files are written and reviewed here under `ci-gates/` and pushed there.
11. **Which runner serves an unprotected branch** (2.2, 2.3, step 5). A third runner,
    `awsds-prod-runner-test`, `[E]`, unprotected, tag `awsds-test` with no untagged jobs, its metadata hop
    limit 1 so a job container obtains no AWS identity, taken by the user 2026-10-13. Protecting every branch
    would hand any Developer the build runner's push role (Lesson 67), and a second registration on the build
    host would run every Developer's code on the kernel and daemon of the jobs that hold that role. Built
    2026-10-14 as runner #4, its first boot reading `no token from a container: the jobs hold no AWS identity`;
    `CI-9` passes.
12. **Where the application's Terraform lives** (2.4, 3.2, 3.7). In `terraform-live/<env>/app/<app>/`,
    taken by the user 2026-10-13: a module sourced from a VPN-only GitLab is unreachable to the offline gates
    and needs a GitLab token and the tunnel for every `init`; the application repository carries the code, the
    image, the workflow and the Glue scripts, and no Terraform. No account holds such a slice since Stage 19
    item 31.
13. **The house environment's Python** (1.1, 5.2). Every Python environment on 3.12, the distribution's
    minor, taken by the user 2026-10-14: the shared pip-audit gate runs CPython 3.12 with downloads off, and
    `uv export --locked` could not export the 3.13 house lock (exit 2, `No interpreter found for Python
    >=3.13`). The recipe carries `requires-python = ">=3.12,<3.13"`; the re-lock kept all 453 packages at
    their versions; the first image carrying it is `default-v0.7.0`. This repository's tooling stays on 3.14.
14. **How a pipeline job reads `production/registry/`'s state** (1.6; 3.2). The deploy runner's own role reads
    that one object (`s3:GetObject` on its key, and `kms:Decrypt` on Production's state key until Stage 12
    step 11.3.3 removed `DecryptTheRegistryState` on 2026-12-04, the state under `aws/s3`) through a profile
    carrying the instance's credentials, which `gen-tfvars.py --pipeline` emits, taken by the user 2026-10-14;
    the profile's form is `SUP-306`'s. Rejected: the read as `awsds-deploy-prod`, which puts Production's
    deploy role into every Sandbox and Staging leg's CloudTrail (INT-08), and a cross-account grant on
    Production's state bucket and key per target.
15. **The pip-audit findings the house environment cannot shed** (5.2). An accepted list per GitLab project
    in `baselines.gitlab-ci.yml`, `<id>|<package>`, chosen by `CI_PROJECT_PATH` so a gated pipeline cannot
    edit its own list, each entry accepted by name in a commit carrying the steward's acceptance; and the gate
    fails when it audits fewer packages than the export pins, since it audited 0 of 452 on the laptop and
    passed. Taken by the user 2026-10-14 (`gates-v0.3.0`), with the 8 the lock cannot shed accepted by the user
    as the Dev Env Steward: `CVE-2026-104851|fsspec`, `PYSEC-2026-3447|setuptools` and six of `sqlparse`,
    held by `autogluon-multimodal` 1.6.1, `autogluon-core` 1.6.1 and `amazon-sagemaker-sql-magic` 0.1.3.
    **Amended by the user 2026-10-15** (`gates-v0.4.0`): an entry matches a finding by its id or any of its aliases, since pip-audit reports one id per alias group and OSV's records decide which: fsspec's
    accepted id came back as `PYSEC-2026-4217` and blocked `default-v0.7.2`.
16. **Where the image recipes live, and the copy this repository keeps** (1.0, decision 6). Taken by the user
    2026-10-14, wider than recommended: everything under `images/` moves to the private GitLab, its source of
    truth, the house image's recipe to `awsds/dev-env` and the deploy image's to `awsds/deploy-image`. This
    repository keeps a tracked copy of each project's last commit under `gitlab/`, written by
    `scripts/gitlab-mirror.py`, and `scripts/check-gitlab-mirror.py` reads the copy's `NO_PROXY` literal and
    Bedrock pins against the estate. An edit under `gitlab/` is a proposal until GitLab holds it and the copy
    reads equal.
17. **The register job's guards** (1.6). Taken by the user 2026-10-14: no guard, the steward's discipline in
    `dev-env.md` §B's order being the control ([issue #129](https://github.com/felipenoris/AWS-DataScience/issues/129)).
    Overtaken 2026-10-15 by decision 18: no release destroys a version; `register` compares `ContainerImage`
    with the pushed digest, and `retire` keeps every version a space or a domain names.
18. **Where an image version lives** (1.6, decision 7). `sandbox/dev-env/` held one
    `aws_sagemaker_image_version`, force-new on `base_image`, so each release destroyed the version the domain
    and every space created on it named. Taken by the user 2026-10-15: **the version is a release artifact**,
    like an ECR image or a Model Registry version: the slice keeps the image, the two app image configurations
    and the image role, applied by hand; `register` creates the version with `create-image-version` and a
    semver alias, and `retire` removes versions past the newest 10. The versions left Terraform's state, their
    record being `ListImageVersions` and the GitLab tags, and the dev-env deploy role lost its state access and
    every IAM write (`deploy-role-v0.4.0`, the slice's `removed` block, PR #134). Rejected: a `for_each` over
    the last 10 tags, which needs the whole list on every apply; the slice moved to GitLab whole, which keeps
    four couplings to this repository and hands the image role's policy to the stewards' merge requests
    (Lesson 11).
19. **Which identity runs the CI/CD CLI in the pipeline** (2.5). `awsds-deploy-sandbox-test`, taken by the
    user 2026-10-15: a Sandbox deploy role trusted by the deploy runner's role alone, the exception D21 records
    and INT-25 wires; refusal 8 cannot hold it, since the CLI applies no slice, so the role's policy is the
    whole control. Rejected: the tagger running `deploy --targets test` from the laptop, which keeps CI out of
    Sandbox at the cost of a person in every release and runs the laptop's build rather than the bundle's
    bytes. Beyond IAM the role needed a project membership (verification xix), a ceiling of its own
    (`awsds-sandbox-deploy-test-boundary`, the module's `boundary_name` since `deploy-role-v0.5.0`, since the
    module named one ceiling per account), and a second Sandbox row: `DEPLOY_ROLES_BY_SLICE` in `backend.py`,
    keyed by account and slice, read by refusal 8, rendered as `other_roles` of `production/foundation/`'s
    `deploy_targets` and from there into the runner's assume list and AWS config through the output
    `deploy_role_arns_by_name`, listed by `./aws/cicd.py`. Written 2026-10-16 from the lab's 158 CloudTrail
    events (PR #145) and applied the same day (2.5a). **Amended 2026-11-11 by [Stage
    19](stage-19-smus-native-data-product.md) decision 19 (c)**: the `test` stage is retired and the role is
    the identity of the `bundle` job; it keeps the DataZone reads and gains the catalog export's `Search`,
    `SearchTypes`, `GetAsset` and `GetDataProduct`; the workflow calls, the `PassRole`, the log-group, S3 and
    project-key statements left, and its ceiling denies every role change and every `PassRole`; its membership
    moved from the `test` project to the `dev` project, a portal act.
20. **Where a release's bundle is stored** (2.5, 3.2, 3.6; Stage 10 step 2.4). `awsds-prod-releases` in
    `production/registry/`, taken by the user 2026-10-15 at 23:21 UTC: the `s3-bucket` module (versioned,
    public access blocked, TLS only) under `alias/awsds-prod-registry`, its policy denying `s3:DeleteBucket`,
    `DeleteObject`, `DeleteObjectVersion`, `PutBucketVersioning` and `PutLifecycleConfiguration` to every
    principal but the account's `InfrastructureAccess` role (`DenyDeletesExceptInfrastructure`). The build
    runner's role writes `<application>/<tag>/<application>.zip` (`PutObject`, `AbortMultipartUpload`, the
    key's `GenerateDataKey` and `Decrypt` through S3); the deploy runner's role reads it (`ListBucket`,
    `GetObject`, `Decrypt` under `kms:ResourceAliases`, since `foundation/` reads no state of `registry/`)
    before it assumes the account's deploy role; no Sandbox role reaches it. Rejected: the application
    project's generic package registry, which the user first took at 22:54 UTC, since it needs the packages
    feature Stage 7 step 1.3 leaves off and by default any Developer of the project can delete a package, a
    minimum role for delete existing only behind a feature flag off by default since GitLab 17.10; and the
    CodeArtifact domain `awsds-prod-packages`. S3 records an object's read or deletion only as a data event,
    and no trail records data events before Stage 11, so CloudTrail cannot say who downloaded a bundle. A
    record kept beside the file is no evidence of what a leg runs: each leg checks the bundle against the
    SHA256 the pipeline computed (verification xxii). The `If-None-Match` deny, taken by the user 2026-10-22: **not written**. An overwrite already fails closed, versioning keeping the first object for 90
    days and a leg's SHA256 check refusing other bytes, and the deny would fail a retried `store-bundle` on its
    own identical object. Revision trigger: a writer other than the build runner's role, or a leg that reads a
    bundle without the SHA256 check.
21. **Whether `sandbox/app/app-etl/` retires** (2.4, 2.5; D41 item 7). Retired with `awsds-sandbox-outputs`
    and `AllowApplicationJobRolesViaS3`, taken by the user 2026-10-16 (14:55 UTC) and done that day (2.4):
    once the image is built from the lock with no project (D41 item 7), its `processing_job_request` has no
    code to run; no person can write a code input under Sandbox's data key, on which the infrastructure user
    holds no cryptographic action (D31); and the `dev` project is D41's engineering loop.
    `APP_REGISTRY_CONSUMERS` keeps Sandbox, whose projects pull the application image (Stage 10 verification
    xxiii).
22. **Which identity runs `deploy --targets dev`** (2.5; Stage 10 step 2.1; D41 item 3). The CLI pinned in the
    house image, run from a space as the project role, inside the D13 boundary, taken by the user 2026-10-16
    (14:57 UTC): the project role already creates the project's workflows from the portal, is their execution
    role (D41 item 4) and holds the project's storage and key, so no person gains a grant; the rejected
    alternative gave `DataScientistAccess` a write path into a project's workflows from outside any space. The
    CLI entered `awsds/dev-env`'s recipe in !7 (`7c59998`) with `mcp` held to `>=1.30.0,<2` past `pip-audit`
    (CVE-2026-59951; `strands-agents` 1.55.1 to 1.61.1 require `mcp<2.2`), the hold to leave when
    `strands-agents` accepts `mcp` 2.2; `default-v0.8.0` registered it as version 9 (pipeline #46). Measured
    2026-10-26 (Stage 10 2.1): from a space the project role created `app-etl`'s workflows in the `dev`
    project and the run `SUCCEEDED`, the CLI reading the role as a member and its boto3 finding the role's
    credentials with no configuration, after three findings answered in
    [`sagemaker-application.md`](../runbooks/sagemaker-application.md) §D: the distribution's own CLI 1.0.8
    comes first on the space's `PATH` (`SUP-227`); DataZone refuses `ListDomains` to a project's role, which
    CLI 1.0.9 calls on every deploy with bootstrap actions (`SUP-162`); and the MWAA Serverless API answers on
    `.api.aws` alone, so `vpc-egress-v0.19.0`'s `mwaa` group adds its endpoint. The remedies, taken by the user
    the same day: [issue 413](https://github.com/aws/CICD-for-SageMakerUnifiedStudio/issues/413) upstream;
    `examples/app-etl/scripts/dev-cli.sh` with `tests/test_dev_cli.py`, which answers the domain lookup and
    calls the house CLI by its path, kept until a CLI release takes the id; and the base environment's
    activation hook `zz-awsds-bin.sh` in `/opt/conda/etc/conda/activate.d/`, prepending `/opt/awsds/bin`, which
    holds the house CLI's entry point alone, since the activation puts `/opt/conda/bin` first whatever the
    image's `ENV PATH` says (`SUP-228`), and the whole house `bin` ahead of conda would make `jupyter` the house
    environment's. Built 2026-10-26 as `default-v0.10.0`, version 11, the smoke reading the house CLI 1.0.9 by
    its name after `micromamba activate base`.
23. **When pass 4 runs** (step 3; Stage 9; Stage 10 passes 1-2). Step 2.5, then Stage 9, then pass 4 together
    with Stage 10's passes 1 and 2, taken by the user 2026-10-16 (14:58 UTC): in D41's form the promotion
    writes into `awsds-<env>-outputs`, declares a Glue job that needs Stage 9's job role and creates the
    workflow in Stage 10's slice, so an earlier pass 4 would promote an `app-etl` without its workflow, or one
    whose Staging leg has nowhere to write. Until then the chain was exercised with an application that touched
    no data; the first promotion carried the application D41 shapes.
24. **Which `gitlab-runner` release the runners install** (4.3; decision 11; Stage 7 step 6). Pinned,
    `gitlab_runner_version` in `production/runners/variables.tf`, `19.4.1`, the newest 19.4 when taken by the
    user 2026-10-16 (22:21 UTC), against GitLab CE v19.4.2: GitLab keeps a runner's major.minor in sync with
    the server's, and the unpinned boots had installed 19.4.1 on 2026-10-13 and 19.5.0 on 2026-10-16 from the
    same line, a release nobody reviewed running on the host whose role reaches the deploy roles (Lesson 67).
    Each boot installs `gitlab-runner-<release>` with `gitlab-runner-helper-images` at the same release and
    prints both with `rpm -q`; a release the repository lacks stops the boot at dnf. Stage 7 decision 10 puts
    the server's release in `production/tooling/variables.tf` (`gitlab_ce_version`), each variable's
    description names the other, and `scripts/check-gitlab-pins.py` fails `make check` while their
    major.minor differ.
25. **When a runner takes a new Amazon Linux image** (4.3; decision 11; Stage 7 step 6). Each runner read its
    `ami` from `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` at every plan, so an
    Amazon Linux release (8 in the 30 days to 2026-10-16, each image deprecated 90 days after its creation)
    replaced all three at the slice's next plan, the forcing value printed as `(sensitive value)`. Taken by the user 2026-10-16 (22:21 UTC): **(b)**, `lifecycle { ignore_changes = [ami] }`, the runners reading the
    parameter's `insecure_value`: a host keeps its image, a release replaces no running runner, and each `make
    gitlab-up` takes the newest, so an `[E]` host ages at most one session; a plan that creates or replaces a
    runner prints the id, the first plan after the change still marking it once from the prior state.
    Rejected: (a) a pin by image name through `data "aws_ami"`, which stops resolving 90 days after the
    image's creation unless `include_deprecated` is set, kept as the fallback for a release that breaks
    the boot (a pin by the parameter's version does not exist, `SUP-072`); (c) accept and document, so a
    change to one runner replaces all three. `production/tooling/` holds its `[D]` host with `ignore_changes =
    [ami, user_data]`.
26. **When an application's base pin moves** (2.2, D17). Taken by the user 2026-10-22, against the
    recommendation of a move at each application release: no rule. An application stays on its base until its
    developer moves the pin explicitly, and the developer works in a space whose version is equivalent to that
    base, built from the same SageMaker Distribution digest and base recipe, which the `dev-env` README's
    release rows show. Read 2026-10-22 in ECR: the bases of `default-v0.6.0` and `default-v0.8.0` hold 30
    layers, the first 25 identical (the SageMaker Distribution `4.5.2-cpu` by digest) and the last five
    different by rebuild alone. `retire` reads no application's pin, so a parked application keeps an
    equivalent version only while one is among the newest 10 or a space or a domain names it.
27. **Who raises and destroys the shared slices a promotion needs** (3.1, 3.4, 3.6; D11, decision 2). Taken
    by the user 2026-10-24, amended 2026-10-25: every shared slice, in Sandbox, Staging and Production, is the
    user's `make up` / `make down`; the pipeline touches only what is the application's own. Each up/down
    cycle of Staging's `egress/` records about 200 AWS Config items, about 0.60 USD
    ([`PRICING.md`](../../PRICING.md) §3), paid by every pipeline run that raised it, and `make down
    ENV=staging` destroys every `[E]` slice of the account, what the user or another application raised
    included. The form: `staging-check` reads Staging's `egress/` (`scripts/check-egress.py`: the slice's
    state, `DescribeVpcEndpoints`, the DNS Firewall association's status) and fails with the command and the
    identity that raise it; `production-deploy` reads `workloads-egress/` the same way before it reads the
    bundle; no teardown job (the amendment: the first form still destroyed the application slice). Both deploy
    roles hold `DescribeTheEgressEndpoints`, `ReadTheDnsFirewallAssociation` and the egress slice's state as a
    read key (`apply-application.tf`, applied 2026-10-25 at 02:35 and 02:36 UTC); the new legs first ran on
    `v0.4.4` (pipeline #85). `layers.py` refusal 10 refuses a deploy profile every slice of a deployment
    target. A failed execution's log survives until the user's `make down`.
28. **A gate before Staging** (3.1; 3.5). `staging-gate`, taken by the user 2026-10-25 at the user's request: a
    blocking manual job in the stage `staging-gate` between `release` and `staging`, `needs: [release,
    store-bundle, bundle]` (never `needs: []`, which would let it start past a failed job), `when: manual`,
    `allow_failure: false`, `resource_group: staging`; `staging-check` needs it, so no release writes into
    Staging or runs its jobs there before someone starts it. In CE the approver is whoever may run the
    protected tag's pipeline (2.1). The chain's two human acts are its two gates, into Staging and into
    Production.
29. **The global STS endpoint past 4.6's rules** (4.6; verification xxviii). Measured 2026-10-26: an
    `AssumeRole` of a deploy role through `sts.amazonaws.com` is recorded in `us-east-1` alone, in the role's
    account and the caller's (`SUP-051`), and 4.6's rules live in `us-west-2`; the Region ceiling refuses
    `events:ListRules` in `us-east-1`, so a rule there needs a carve-out. Taken by the user 2026-10-27 as **(b)**: `DenyDeployRoleAssumptionOutsideTheRegion` in `awsds-org-scp-baseline` refuses `sts:AssumeRole` on
    `awsds-deploy-*` when `aws:RequestedRegion` is not `us-west-2`, preventive and free, leaving every
    organization principal the regional path the rules see (the runner's profile pins `sts_regional_endpoints
    = regional`); applied 2026-10-27 at 02:58 UTC, with its `POLICIES.md` row. Rejected: (a) accepting the
    residual, dated; (c) a detective rule in `us-east-1` under a carve-out, a second policy change. The SCP
    battery cannot measure the statement on a role that does not exist, whose refusal hides the deny
    (`SUP-010`). Read 2026-10-30 on `awsds-deploy-prod`, which trusts the runner alone: the global call
    refused with STS's plain text, the matched deny named only by the refusal's authorization details
    (`SUP-011`); the battery's `root` phase carries a row on that role since, reading `DENY-SCP` when a refusal
    carries an id. The trust's own `aws:RequestedRegion` pin is moot (verification xxviii).

## Verifications to answer while executing

| # | Question and answer | Step |
|---|---|---|
| i | Which gate shape did Stage 7 3.3's edition answer fix, and are both gates (1.5, 3.5) written in it? **The protected-tag shape, read 2026-10-12** (CE v19.4.2 has neither protected environments nor deployment approvals): 1.5's `release-gate` on the protected tag `*-v*` since 2026-10-14; 3.5's `production-gate` in the pipeline of a `v*` tag only Maintainers create, first clicked on `v0.3.3`'s pipeline #71 (2026-10-24); decision 28's `staging-gate` the same shape, first run on `v0.4.4` (2026-10-25) | pass 0 |
| ii | Does a job container on the deploy runner obtain instance-profile credentials, the declarative hop-limit-2 default reaching a real launch? **Yes, 2026-10-13**: `awsds/app-etl`'s job #15 printed the instance role through the metadata service and each deploy role assumed through its profile | 4.3 |
| iii | Does a job on a non-protected ref fail to schedule onto the protected runner? **Yes, 2026-10-13**: job #16, on the unprotected branch `deploy-runner-probe`, sat `pending` with no runner for 314 s, runner #3 `online` | 4.5 |
| iv | Does the scan gate read the push's scan, and is a re-scan inside 24 h refused rather than absorbed? **Yes to both.** On 2026-10-14 `scan-gate` waited for `v0.1.0-d7e093a9`'s scan (complete 5 min 44 s after the push), read 723 CRITICAL and HIGH findings and failed on the 593 past the baseline. On 2026-10-25 a `start-image-scan` on `v0.4.5`'s image, 14 h after its push, was refused *"LimitExceededException … The scan quota per image has been exceeded. Wait and try again."*, the scan's completion time unchanged | 1.4 |
| v | Does Staging pull the application image from Production's ECR (INT-07), and as which principal? **Yes, 2026-10-24**, during pipeline #71's Staging run: Production's trail holds three `BatchGetImage` calls on `awsds-prod-ecr-app-etl` from Staging, each `AWSAccount` with `awsds-staging-job-exec`'s principal id and the session `SageMaker`, the last invoked by `ecr.amazonaws.com`: the job's own role through the service (`SUP-241`), as Stage 18 4.3 and 4.4 read for a project role | 3.2 |
| vi | Do CloudTrail's `AssumeRole` events name the two roles distinguishably across a promotion (INT-08)? **Yes, 2026-10-24**, after pipeline #71: `CI-8` read 97 deploy-role assumptions, every caller the deploy runner, the three deliberate ones of 2026-10-13 excused | 3.6 |
| vii | Does `register` land the version from the pipeline with `ContainerImage` the pushed digest, and does the version-less attachment survive the next blueprint reconciliation (INT-17's open half)? **The first two yes, 2026-10-15**: pipeline #28 created version 7 and, under decision 18, pipeline #38 version 8 as `awsds-deploy-devenv-sandbox` (CloudTrail's `CreateImageVersion`), `ContainerImage` the pushed digest, alias `0.7.3`, with no domain write. The third half stayed open: through 2026-10-26 Sandbox's trail held no reconciliation since the environment stack's `UpdateStack` of 2026-10-11, which issued no `UpdateDomain`. Moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5, *A blueprint reconciliation*. **The third half yes, 2026-12-04**: the owner's *Update project* reconciled the three `Tooling` domains on 2026-11-22 and 2026-11-24, each `UpdateDomain` by `datazone.amazonaws.com` carrying no `CustomImages`, and the version-less attachment stands on both app types (`SUP-168`) | 1.6 |
| viii | Is the registered digest identical across all N targets, and does every existing space start on the new version? **`note` at N = 1, 2026-10-15** (`CI-6`). Under decision 18 no sweep follows a release: an existing space keeps its version until the steward moves it | 1.6 |
| ix | Does a deliberately broken version stop at 3.3 with Production untouched? **Yes, 2026-10-25**, on `v0.4.5`'s pipeline #87: a `GOVERNED_COLUMNS` naming a column `curated.trades` lacks passed the earlier jobs, `staging-test` failed at the Glue job's *"lake.curated.trades lacks book"*, and `staging-model` and every Production job were skipped ([`promotion.md`](../runbooks/promotion.md) §V) | 3.3 |
| x | Does 5.2 stop a known-vulnerable dependency, and does a failed export fail the job rather than pass it? **Yes to both**: offline on 2026-10-13 a pinned `requests==2.19.0` blocked and a project with no lock failed at the export; on 2026-10-14 the house lock failed on 73 findings with a fixed version (`awsds/dev-env` pipeline #2); and an audit of 0 of 452 packages fails since `gates-v0.3.0` | 5.2 |
| xi | Does the by-hand path produce the same result as the pipeline's (3.8)? **Yes, 2026-10-24**: pipeline #68's leg created the 21 orchestration resources the by-hand apply of 2026-10-23 created, and #71's chain `SUCCEEDED` in 15 min, as 3.8's third execution did; the one difference was the workflow's tag-on-create, a grant the by-hand identity held | 3.8 |
| xii | Is the Staging burn zero after a failed promotion, does 3.4's `after_script` hold? **Yes at the mirror's `c714c47d`, 2026-10-24**: on pipeline #77 (job 413), after `staging-test` failed, the destroys read *"31 destroyed"*, *"2 destroyed"* and *"16 destroyed"* as `awsds-deploy-staging` and `./aws/egress.py` read 0.000 USD/h; at `0236a99d` step 8.6's Studio apps hook had stopped the teardown on #68 and #71. Decision 27 removed the control and its object: the burn after a failed promotion is the user's `make down ENV=staging` | 3.4 |
| xiii | Does every gate job carry the proxy variables, and does a job with them removed fail rather than hang? **Yes, 2026-10-14**, pipeline #13: `gate-without-proxy` failed in 45 s, exit 2, on uv's *"Request failed after 3 retries in 44.5s"* | 5.2 |
| xiv | Does the workflow lint reject each of its rule violations? **Yes for every rule it carries**: 40 deliberate violations at `3c1708e` (2026-10-18), each exit 1 under its rule; at `ff25eae` (2026-10-24) the new rules (rule (6)'s five keys under `glue`, an `include` glob under `manifest`, `lint-plan` on fabricated plans); at `d856982c` (2026-10-25) 61 in all, `treino`'s seven refusals among them, every control passing. No rule carries (d)'s `VersionId` or (h)'s comparison with the release's manifest, and the ceilings of (e) and (f) bite only under `--image-repository` and `--instance-type`, which the template's line passes | 5.6 |
| xv | With the proxy stopped, does 3.1's own check fail the job in seconds? **Yes on `v0.4.8`, 2026-11-15**: `staging-check` of #120 failed in 25 s on *"FATAL: no answer through the proxy"*, exit 1, and passed 70 s after the proxy started (*"the proxy answers (404)"*). Through `v0.4.6` the check read `sts.us-west-2.amazonaws.com`, which the runner reaches through VPC-SharedServices' endpoint, so a stopped proxy passed it; it reads the SageMaker API since 2026-10-28 | 3.1 |
| xvi | Does a successful `AssumeRole` of a deploy role by a caller other than the deploy runner fire 4.6's rule, and is a refused one found by its `errorCode`? **Yes to both, 2026-10-13**: the infrastructure user's assumptions, after a 15 s trust widening, fired `awsds-prod-deploy-misuse` (same account) and `awsds-staging-deploy-misuse` (from Production), one alerts message each; a refused one is recorded in the caller's account only, `requestParameters` null and the role named in `errorMessage` (`SUP-048`) | 4.6 |
| xvii | Does the first pipeline-built `dev-env` keep `./aws/devenv.py` green, `DE-3` on the recipe before the tag and `DE-5` on the registered bytes after? **Yes, 2026-10-15**, on versions 7 and 8: `GM-4` and `DE-3` read 70 names and `aafa08da98a61f5c` on both sides, and `DE-5` the same on the registered bytes | 1.1, 1.6 |
| xviii | Does the application image write to a processing output mount as uid 1000, with networking off? **Yes, 2026-10-14**: pipeline #15's smoke printed `uid 1000, output owned 0:0 755` and wrote the Parquet after `sudo -n chown`; the Sandbox job ran the same command under network isolation | 2.2 |
| xix | Which calls do `bundle` and `deploy --targets test` make as `awsds-deploy-sandbox-test`, which does AWS's sample policy leave out, and does DataZone answer the role with no membership? **Answered 2026-10-19 and 2026-10-22.** As a non-member the role was refused `ListConnections` and every storage item failed before `workflow.create` (`SUP-157`); its first DataZone calls created its `IAM_ROLE_SESSION_GROUP` profile (`SUP-159`), which the user's `create-project-membership` added by `groupIdentifier` as `PROJECT_CONTRIBUTOR`, and the next job created and ran the workflow; Stage 18 4.3 read the same for `awsds-deploy-staging`. The twelve job sessions of 2026-10-19, read by their access keys (`SUP-050`), made 1,335 management events of 25 actions: nine of `airflow-serverless`, twelve of `datazone`, `cloudformation:DescribeStacks`, `ec2:DescribeVpcEndpoints`, `logs:FilterLogEvents` and `sts:GetCallerIdentity`. Refused: `datazone:GetGroupProfile` 56 times by the domain's resource policy; `DescribeStacks` and other projects' `ListTagsForResource` by the role's own policy, the jobs carrying on; `ListConnections` before the membership; `UpdateWorkflow` once before `DescribeTheLogGroupsOnUpdate` (`SUP-257`). AWS's sample policy for the CLI covers 7 of the 25 actions and grants `glue:*`, `athena:*`, `lakeformation:*`, `quicksight:*` and `logs:*` on `*`, none of which the role needs | 2.5 |
| xx | Does 2.5's third step write the bundle as `awsds-prod-runner` and create the tag's release on GitLab's `cli` image? **The release half yes, 2026-10-24**: `store-bundle` wrote `app-etl/v0.2.1/app-etl.zip` (6,988 bytes) after `sha256sum -c` on 2026-10-19; `release` first failed on the notes' backticks (MR !4), then glab refused GitLab's API on the lab's CA (*"x509: certificate signed by unknown authority"*), so the job sets `SSL_CERT_DIR` to the CA root the runner mounts, and `v0.3.3`'s release names the bundle's object, its SHA256 and the image digest. The writing identity needs S3 data events (Stage 11): moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5, *S3 data events* | 2.5, decision 20 |
| xxi | Is a `DeleteObject` on `awsds-prod-releases` refused to a principal whose own policy allows it, while `InfrastructureAccess` deletes, and is a Sandbox role refused a read? **Yes.** The policy simulator on 2026-10-18, given the Region and the organization as context (`SUP-008`): Production's `AWSPowerUserAccess` `explicitDeny` on both deletes under `DenyDeletesExceptInfrastructure`, `InfrastructureAccess` `allowed`, Sandbox's roles `implicitDeny` on the read. On 2026-10-25 the user wrote and deleted `xxi-probe/probe.txt` as `InfrastructureAccess` with no refusal. The `If-None-Match` half has no subject (decision 20) | decision 20 |
| xxii | Does the downloaded bundle's SHA256 equal the one the pipeline passed, and does a job handed another file under the same key stop before it renders? **Yes.** Stage 18's job 246 (2026-10-21) checked `v0.2.1`'s bundle `OK` against `7fb374d1…`; on 2026-10-24 `staging-deploy` and `production-deploy` checked `v0.3.3`'s against `24aea329…02e9`; offline the same day a substituted bundle was refused *"SHA256 differs from the value the tag pipeline passed"* before any state was read | 2.5, 3.2, 3.6, 3.7 |
| xxiii | Does a second `deploy` of the same workflow spend one of its 50 versions, and what does a deploy past the 50th do? **Spends one, 2026-10-16** in the lab (`SUP-266`), the workflow updated and its runs kept; on 2026-10-26 `app-etl` stood at 12 versions in `test`. The 50th moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5, *A workflow's 50th version* | 2.5; Stage 10 2.1 |
| xxiv | With `sandbox/egress` down, does 2.5's endpoint check fail the `test` job in seconds? **Yes, 2026-10-25**, pipeline #102: `test-deploy` failed 10 s after its start, before any write, *"FATAL: no sagemaker.api endpoint: is Sandbox's egress up (make up ENV=sandbox ONLY=egress)?"*. The `test` deploy left with Stage 19 decision 19 (c) | 2.5 |
| xxv | Does `aws-smus-cicd-cli` 1.0.9 install and run on the deploy image's Python 3.14 with `UV_PYTHON_DOWNLOADS=never`? **Yes, 2026-10-16**: on CPython 3.14.6 every one of its 25 distributions resolved as a wheel, and `--version` and `bundle` ran offline | 2.5 |
| xxvi | After a release that removes a file the previous one carried, does the next run read only what its bundle carries? **No, 2026-11-23**: a deploy deletes nothing its bundle lacks. In the `dev` stage's project the dropped files stayed under `shared/` (`SUP-348`), and in both deployment projects `app-etl` `v0.7.0`, which drops `app-etl-train`, left that workflow `READY` and both of its files (`SUP-484`); Stage 17 9.11's hand acts deleted both on 2026-11-23 | 2.5 |
| xxvii | Does each runner's first boot on the hardened templates read the CA root and install the pinned `gitlab-runner`, and does the slice's first plan after the next Amazon Linux release read `No changes`? **The boot half yes, 2026-10-16** (the 22:26 UTC rebuild): each runner read the CA root at its first try, installed `gitlab-runner-19.4.1-1` with its helper images and registered; only an apply that creates a role and its host together reaches the retry. The plan half needs a release that lands while the runners are up (on 2026-11-15 runners created on the current image planned `No changes`). Moved 2026-11-23 to [`promotion.md`](../runbooks/promotion.md) §N.5: the plan half to *An Amazon Linux release while the runners are up*, the retry to *No step provokes them yet* | 4.3, decisions 24 and 25 |
| xxviii | Does an `AssumeRole` of a deploy role through the global STS endpoint reach 4.6's rule? **No, 2026-10-26**: pipeline #110's `sts-global-probe`, run as the runner through each endpoint, found each global call's records in `us-east-1` alone, in the role's account and the caller's, and each regional call's in `us-west-2`, with no rule datapoint (`SUP-051`): decision 29. The passive half, 2026-10-22: no deploy-role assumption logged in `us-east-1` since 2026-10-12. **The second reading, 2026-11-15**, pipeline #118: each global call refused by an explicit deny naming `p-1fp032g8`, its record in `us-east-1` in the caller's account alone, each regional call answered. The trust clause is moot, the user's word of 2026-11-23: decision 29 (b) put the refusal in the root baseline | 4.6 |

## Risks

- **The supply chain shares Production's blast radius** (D14, accepted): no account boundary between the
  runner and its Production target. Compensations built here: the narrow deploy roles, the evidence 3.5 reads,
  the 4.6 alarms and the Staging leg's account boundary; `institutional-delta.md` records the build/deploy
  account split.
- **In CE the gate constrains who can push the tag, not who approves the release** (Lesson 12): the
  hand-maintained pairing of roles and memberships is the standing duty.
- **The registration path writes from the supply chain into the accounts where people work** (INT-18): its
  control is its narrow role, the domain writes stay with the steward, and no misuse rule watches it
  (decision 5).
- **A deleted version strands the spaces that name it** (`EXC-09`, Lesson 63): no release deletes a version a
  space names, so only a hand deletion strands a space; a space left on an old version keeps that version's
  image until the steward moves it (`dev-env.md` §E).
- **A blueprint reconciliation may undo the attachment** (INT-17's open half): verification vii's reading,
  owed in [`promotion.md`](../runbooks/promotion.md) §N.5; the fallback chain is INT-17's row.
- **The OS scan reports nothing since 2026-11-15** (`SUP-437`): `pip-audit` is the scan left until Stage 11
  decision 9's remedy.
- **A stale infrastructure mirror deploys yesterday's code**: each leg prints the commit it cloned, and `main`
  is pushed and read at `origin/main`'s commit before each tag ([`gitlab.md`](../runbooks/gitlab.md) §M step 5).
- **A stopped proxy reads as a hang on the pipeline path**: the hub check is waived on the runner, so 3.1's
  own check turns a blackhole into a named failure.
- **A promotion's sitting leaves Staging burning** until the user's `make down ENV=staging` (decision 27);
  `./aws/egress.py` §6 at session end is the instrument.
- **Nothing prevents an infrastructure-profile bypass of the whole chain** (Lesson 18): the record is
  CloudTrail, and the rule that production changes arrive by pipeline is a convention this lab accepts.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
