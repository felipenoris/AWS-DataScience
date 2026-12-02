# AWS-DataScience

Blueprint for using AWS as a Data Science infrastructure provider.

- `CLAUDE.md` — the working rules, the routing map and the current position. Size-budgeted (75 KB for the
  file and 12 KB for its Current position, enforced by `scripts/check-plan-refs.py`), so narrative that
  grows lives in `docs/plan/`.
- `docs/` — the documentation tree, and the only place documentation lives: the plan core, `docs/plan/`,
  `docs/log/`, and the reference files named below. Everything outside it is code, configuration, or the
  working rules themselves.
- `docs/GENERAL_PLAN.md` — the **plan core**: guiding principles, the route through the stages by
  subject, the decisions that carry the design, and the **write** map that says where new content goes.
  It carries no status. Read this first. The
  **read** map — which file answers which question — is kept only in `CLAUDE.md`, "What to read, and when".
- `docs/plan/` — the plan itself, split so that a task reads only what it needs:
  - `docs/plan/objectives.md` — what the project must achieve, in the user's own words. The specification
    every stage is measured against, copied nowhere.
  - `docs/plan/stages/` — one file per stage, each declaring the decisions it **consumes**; its header's
    `Status` row is where the stage's status is written. `INDEX.md` lists the stages in dependency order,
    with one word of state each.
  - `docs/plan/decisions/` — one file per decision, `D1` onwards, plus a one-line-per-decision `INDEX.md`. All
    are settled; `D30` was settled as a *revert* and keeps its file, so the record shows what was tried.
  - `docs/plan/runbooks/` — a procedure followed in full and in order, rather than remembered:
    `break-glass.md`, when the Management account root may be used, what to do with it, and what watches
    its use; `scp-battery.md`, the probe battery run whenever a policy is attached or amended, with the two
    distinguishable outcomes of each probe, so a deny is *measured* rather than assumed;
    `terraform-changes.md`, the two-commit tag order for a Terraform change made by hand, and which commits
    are blocked; `vpn.md`, the VPN surface in three parts — the system (components, topology, host
    start/stop), the client (what a device may reach, and the failure modes WireGuard is silent about by
    design), and the keys, where loss is recovery from the `[P]` secret and never rotation;
    `client-vpn-proxy-configuration.md`, the one a device's owner follows (the session up and down, the
    `.conf` with its four checks, the proxy on macOS and Linux); `sg-proxy.md`, the proxy inside a SageMaker
    space; `log-debugging.md`, how the estate's logs are read when a call has to be attributed;
    `security-hub.md`, pausing and restoring the standard that bills; and one runbook per recurring
    subject, each routed by `CLAUDE.md`'s read map: `gitlab.md`, `sandbox-lake.md`, `dev-env.md`,
    `remote-ide.md`, `redshift-connection.md`, `serverless-workflows.md`, `sagemaker-application.md`,
    `sagemaker-ai-ml.md`, `catalog.md`, `claude-code-sagemaker.md` and `promotion.md`. `buildbox.md` records a retired
    host.
  - `docs/plan/architecture.md`, `docs/plan/conventions.md`, `docs/plan/integrations.md` (the `INT-nn` rows),
    `docs/plan/cost-model.md`, `docs/plan/open-questions.md`, `docs/plan/lessons.md`,
    `docs/plan/institutional-delta.md`, `docs/plan/threat-model.md` (the data-leakage channels and the
    `TM-nn` ledger of accepted residuals), `docs/plan/history.md`.
- `docs/GLOSSARY.md` — every acronym the plan uses, plus its notation and the IAM condition keys it quotes.
- `docs/ORGANIZATION.md` — the account map (one section per account, and the axis each sits on), the two
  families of IAM role, and the entitlement plane above them: the SSO users, the seven permission sets,
  the five groups, and the assignment triples binding them to accounts.
- `docs/NETWORK.md` — the network topology as built: the address plan, every element that holds an internal
  address, the route tables, both egress paths, the VPN, DNS and its firewall, the security groups — and the
  two questions it answers with diagrams: how a SageMaker app sees the internet, and what can reach one.
- `docs/PRICING.md` — per-unit AWS rates for `sa-east-1` and `us-west-2`, read from the AWS Price List bulk
  API. The cost figures in `docs/plan/cost-model.md` are order-of-magnitude estimates; these are measured.
  The cost model says what is consumed, `docs/PRICING.md` says what a unit of it costs.
- `docs/AWS_SUPPLEMENT.md` — supplementary AWS documentation: what the services, Terraform and its providers
  do that their documentation does not state, one `SUP-nnn` entry per behaviour, by service, each with the
  measurement that showed it and the log that holds it. `./scripts/check-aws-supplement.py` checks its ids
  and its index in `CLAUDE.md`.
- `docs/log/` — record of every step performed manually through the console, one file per stage, mirroring
  `docs/plan/stages/` (`docs/log/log-stage-NN-*.md` ↔ `docs/plan/stages/stage-NN-*.md` — the same slug, with
  a `log-` prefix, so the two files never share a name). `docs/log/INDEX.md` says in one line what each file
  holds, and a log's dated headings are its outline, so finding a step never means reading a log whole.
- `terraform-live/` — the deployed tree: one folder per controlled account, sliced into independently
  applied units, each slice carrying a `[P]`/`[D]`/`[E]` layer. `terraform-live/README.md` explains how it
  is organised and what is in it today; the authoritative slice-by-slice layout is
  `docs/plan/conventions.md` §6, so the two cannot drift. What lives here today, read with `make slices`
  on 2026-11-17: forty-eight slices, thirty-six `[P]`, three `[D]` and nine `[E]`, in five account
  folders. Every account has its `bootstrap/`; `identity/` holds `sso/`, the seven permission sets and
  their assignments, and `org-policies/`, the ten organization policy documents (SCP, RCP, tag,
  declarative EC2) with `POLICIES.md` indexing every statement and its reason. The network is the
  `foundation/` VPCs, Production's hub (`networking/`, `workloads/`) and its two `[D]` hosts, `vpn/` and
  `proxy/`, with the interface endpoints in the `[E]` `egress/` slices of Sandbox, Staging and Production
  and Production's `workloads-egress/`. The governed lake is
  `data-governance/data/`, its consumer half the three `data/` slices of Sandbox, Staging and Production
  on one module (`consumer-data`), and its catalog `data-governance/governance/` (the domain, the
  profiles and both grant layers) and `publishing/`. SageMaker Unified Studio is `sandbox/sagemaker/`
  and, since Stage 19, each target's `studio/` and `chains/`; the supply chain is Production's
  `registry/`, `pki/`, `tooling/` (GitLab, `[D]`) and `[E]` `runners/`; the warehouses are Sandbox's and
  Production's `warehouse/` and `[E]` `warehouse-compute/`. The list with each slice's layer and contents
  is `make slices`.
- `terraform-modules/` — the reusable modules, consumed **by git tag, never by branch**. `terraform-live/`
  composes; it does not define. The first six arrived with Stages 3-4: `vpc`, `vpc-egress`, `s3-bucket`,
  `kms-key`, `iam-role`, `wireguard`; `consumer-data` is Stage 5a's. `wireguard` has called `iam-role` by
  tag since Stage 4, and `consumer-data` is the first module a *slice pair* applies twice. The current
  roster is `terraform-modules/README.md`'s.
- `gitlab/` — copies of the GitLab projects whose source of truth is the private GitLab (Stage 8
  decision 16). `awsds/dev-env` is the build code for the two container images the estate runs on:
  `base/`, the common ancestor every application image and the notebook image descend from (D17), and
  `dev-env/`, the SageMaker Unified Studio custom image (BYOI) carrying the Julia, R and Rust that
  CodeArtifact cannot deliver; `awsds/deploy-image` is the image the deploy runner's jobs run in. Not
  infrastructure code — `terraform-live/production/registry/` owns the ECR repositories, these own what
  goes in them. `scripts/gitlab-mirror.py` writes each copy from its project's last commit, and
  `scripts/check-gitlab-mirror.py` reads the recipe's `NO_PROXY` literal and Bedrock settings against
  the estate; `gitlab/README.md` is the procedure.
- `s3-read-write/` — an independent Python library (`uv`, boto3 the only runtime dependency): a data
  scientist's laptop, from any network, reading, writing and listing the S3 storage of its SMUS project by
  **vending the project role** through S3 Access Grants — the surface SMUS itself provisions (merged
  2026-08-24). Its README carries the mechanism, the two prerequisites administered outside the library
  (the vending policy, the per-project grant) and the accepted grain; the applied state is
  `docs/AWS_STATE.md`'s vending row.
- `examples/` — workloads that exercise the platform and are not part of it. `sandbox-orchestration/` is
  [Stage 6i](docs/plan/stages/stage-06i-sandbox-orchestration.md)'s: the Python projects that MWAA Serverless
  workflows run in a Sandbox project, one with no dependency and one whose dependencies the house image
  lacks, the operator files of the worker variants, the processing job's
  configuration, and each workflow's definition after each pass. Every account-scoped value is a
  placeholder, which [`awsds-workflows`](https://github.com/felipenoris/awsds-workflows) `render` fills on
  screen from read-only calls ([`serverless-workflows.md`](docs/plan/runbooks/serverless-workflows.md) §T).
  `app-etl/` is [Stage 8](docs/plan/stages/stage-08-cicd-pipelines.md) step 2.2's: the application
  template's first content, pushed to GitLab's `awsds/app-etl`, which holds it since. `sandbox-ml/` is
  [Stage 17](docs/plan/stages/stage-17-sandbox-machine-learning.md)'s: the files its exercise runs from a
  space, the data, the training job, the registry, the serving, the pipeline and the knowledge base's
  documents. `space-glue-job/` and `space-glue-interactive/` drive AWS Glue from a Sandbox space through
  boto3, on the house interpreter and the project role: the first creates and runs a workflow's Glue job
  task by hand, the second opens an interactive session and runs statements in it.
- `ci-gates/` — the security gates every GitLab pipeline includes (Stage 8 step 5, decision 10):
  Secret Detection, `pip-audit`, `checkov` and the ECR scan gate, with the baselines of accepted findings
  beside them. Reviewed here, pushed to the GitLab project `awsds/ci-gates`, included at a commit.
- `.pre-commit-config.yaml` and `.tflint.hcl` — the repository's Terraform gates (Stage 2 step 6):
  `terraform fmt`, `terraform validate`, `tflint` and `checkov` as a *required* check, since a policy gate
  that can be skipped is a policy suggestion.
- `.github/workflows/offline-gates.yml` — the CI (Stage 8 step 6.2): on every pull request, every
  pre-commit hook over every file and `make check`, on a GitHub-hosted runner with the pinned tool
  versions, no AWS credential and no `terraform plan`.
- `aws/AWS-CLI.md` — the `aws` recipes run by hand, and which identity runs each of them.
- `aws/` — read-only scripts that photograph what is actually deployed, one text snapshot per script under
  the untracked `aws/output/`. `aws/INDEX.md` says which script writes which file and which section of it
  answers which question. Nothing here creates or changes a resource, with one fenced exception:
  `aws/probes/`, the SCP battery, which has to *attempt* the calls a policy forbids, because that is the
  only way to measure a preventive control. It creates nothing, attaches nothing, and is run deliberately
  rather than to gather information.
- `docs/AWS_STATE.md` — the reconciliation layer between the plan, `docs/log/` and the snapshots: what a
  snapshot is *expected* to show (`INV-nn`), which differences are already accounted for (`EXC-nn`), and
  what a later stage will change. It carries no identifiers and no reasoning; those live in the snapshot
  and in `docs/plan/decisions/`.
- `docs/REFERENCES.md` — external references used along the way.
- `scripts/` — repository hygiene, not infrastructure. `check-plan-refs.py` validates the plan's internal
  links and stable-ID references, and `gen-backend-hcl.py` / `gen-tfvars.py` write each slice's untracked
  `backend.hcl` and `terraform.auto.tfvars`: a `backend` block interpolates nothing and a `.tf` file may not
  carry a **Region** literal, so those values live in two generated files, neither a `.tf` and neither ever
  committed, both written from one table so they cannot disagree. Four more are the checks over the
  Terraform tree — no Region literal or index-selected AZ in a `.tf`, no
  `aws_s3_account_public_access_block` in any slice, no wildcard-account ARN in an identity-plane policy,
  no OU left out of the authored attachment map, and — `check-bootstrap-parity.py` — no drift between the
  five `bootstrap/` slices, which are one slice copied five times because a module would have to be consumed
  by a git tag that does not exist yet. `slices.py` is the sixth and is also a *target*: it owns D11's
  layer table and the `up`/`down`/`status` machinery behind the `Makefile`, and as a check it fails when a
  slice on disk declares no layer — the direction that costs money, since `make down` skips in silence what
  it has never heard of. `check-index.py` is the seventh, and the only one whose two sides are a policy
  document and the index that explains it: it fails when a statement in `policies/` has no row in
  `POLICIES.md`, or a row no statement. It lived in `terraform-live/identity/org-policies/` until
  2026-08-16; a gate suite split across two folders is one nobody can enumerate by looking.
  `check-tfvars-shape.py` is the eighth (Stage 4): the WireGuard peers roster is the one *tracked* tfvars,
  and a WireGuard private key is bare base64 that no scanner can tell from the public halves the roster
  commits on purpose, so the gate checks **structure** instead of content — only allowlisted tfvars may be
  tracked, the roster assigns nothing but public halves, and a `host-key.auto.tfvars` fails by name.
  `check-identifiers.py` is the ninth, and it fails on a different kind of mistake: a real AWS account id
  or a personal e-mail address reaching git, which is undone by rewriting history rather than by an edit.
  `check-gitlab-ci.py` reads every tracked `*.gitlab-ci.yml` with its includes: a job named after a
  GitLab CI global keyword fails, and so does a `needs:` or `dependencies:` entry naming no job of its
  pipeline, mistakes GitLab otherwise reports only when it creates the pipeline, behind the VPN.
  `check-sg-descriptions.py` reads every security group and rule description in the Terraform trees: a
  character outside the set EC2 accepts fails it, a mistake `validate` catches only on inline rules and
  EC2 otherwise reports at apply, after the resources ahead of it exist. `check-bedrock-descriptions.py`
  holds every Bedrock inference profile and guardrail description to the rule its create takes, the
  profile's pattern among them, which the `aws` provider's plan admits and Bedrock refuses at apply
  (`SUP-477`). `check-gitlab-pins.py` reads the
  two GitLab release pins, `production/tooling/`'s `gitlab_ce_version` and `production/runners/`'s
  `gitlab_runner_version`, and fails when their major.minor differ: GitLab keeps a runner's major.minor
  with the server's. `check-copies.py` compares the files one slice keeps as a copy of another's, the deploy
  role's grants in Staging's and Production's `foundation/` among them, and fails when one has diverged.
  `deploy-application.py` and `model-chain.py` are the promotion's tools: the first runs the CI/CD CLI's
  deploy into a deployment target's project from the release's bundle (Stage 19 step 4.9), the second
  registers, approves and serves `app-etl`'s model (Stage 10 steps 5.2 and 5.4) and approves another
  application's version by the release's model hash (Stage 17 pass 9); each has an offline self-check in
  `make check`.
- `schedule/` — the schedule of what is left in the plan, an A4 report in Portuguese for the user. Its
  content is data inside `build.py`; `make schedule` renders `schedule/out/schedule.pdf`.
- `Makefile` — how those checks are run: `make check` offline, `make check-ou` with an SSO session. The same
  scripts sit behind the `pre-commit` hooks, so the commit gate and the target cannot disagree. `make`
  itself is a convenience, not a dependency — every target is a direct call to scripts that also run
  standalone — and `make clean` returns a clone to its just-cloned state: it removes `aws/output/`,
  `.venv/` and the caches, by name, and never touches `secrets/`. The third caller is the CI,
  [`.github/workflows/offline-gates.yml`](.github/workflows/offline-gates.yml) (Stage 8 step 6.2), which runs
  every hook and `make check` on each pull request with no AWS credential. It also carries **D11's lifecycle** since Stage 2
  step 8: `make slices` prints which slice is `[P]`, `[D]` or `[E]`; `make up ENV=<account-folder>` applies
  the ephemeral ones and starts the dormant ones; `make down ENV=…` reverses it; `make status` says what is
  up, the Studio apps included, and what it burns: per hour while up, and per unit of use. Stage 3 exercised the machinery twice: the three `egress/` `[E]` slices
  built, measured and torn down to USD 0.0000/h, with `foundation/` re-planning byte-identical and every
  `[E]` id new on the second `up`. The `[D]` rows — since 6c the two hub hosts, `production/vpn/` and
  `production/proxy/`, and since Stage 7 GitLab's `production/tooling/` — are stopped rather than
  destroyed, by **`make hub-down`** and **`make gitlab-down`**, and a spoke's `make up` refuses while
  either hub host is stopped. The refusals stand: a `[P]` slice, a missing `ENV`, `production/pki/`
  (D36) and `bootstrap/`, which holds its own state.
- `pyproject.toml`, `.python-version`, `uv.lock` — every script in this repository but two is Python 3,
  run through uv. The scripts keep their paths and carry the shebang `#!/usr/bin/env -S uv run --quiet`,
  so `./scripts/<name>.py` and `./aws/<name>.py` resolve the pinned interpreter and the three shared
  packages with no activation step: `aws/awslib` (the snapshot scripts' common plumbing),
  `scripts/repohygiene` (project-file checks) and `scripts/tfhygiene` (Terraform-tree checks), the last two
  independent of AWS and of each other. Runtime dependencies: none, standard library only, which is what
  keeps the CloudShell fallback (`python3 aws/<name>.py -`) working where uv does not exist. The two
  scripts that exist *only* for CloudShell — `aws/cloudshell/management-quotas.sh` and
  `aws/cloudshell/audit-iam-analyser.sh`, the readings of the accounts no profile reaches — stay shell:
  standalone single files, needing no environment, writing `aws/output/cloudshell/`. `ruff` (dev-only)
  lints and formats the tree through `pre-commit`, PyYAML (dev-only) parses the GitLab CI files for
  `check-gitlab-ci.py`, and pytest (dev-only) runs `aws/tests/`, which holds every `aws/` script to
  answering `--help` before any call. A fresh clone needs no setup step: the first script
  invocation bootstraps everything — `uv run` fetches the pinned interpreter if it is absent, creates
  `.venv/` and installs the packages — so `uv sync` only does the same thing ahead of time.

---

## Connecting through the tunnel

A WireGuard tunnel into the VPN home account (D4, Stage 4). It is the only way into the private
network, and nothing else is conditioned on it ([D39](docs/plan/decisions/D39-access-by-identity.md)).

1. **The private network, by construction.** GitLab, Pages and the private hosted zones have no
   public address at all. A laptop without the tunnel does not fail to reach them — for that laptop they
   do not exist.
2. **The AWS APIs, the console and the Unified Studio portal, by identity, from any network.** No
   permission set tests the caller's network: read back on 2026-09-17 on the nine provisioned persona
   roles (Stage 6g step 1.3), and `./aws/vpn.py` `VP-7` fails if a network-origin condition returns.
   An Identity Center session is the whole gate. The portal was never behind a network condition:
   INT-16 measured on 2026-08-22 that its interactive surface, JupyterLab included, works with the
   tunnel down, because `VpcOnly` governs the app's traffic and never the user's ingress. The governed
   lake keeps a network deny of its own: it admits a consumer's gateway endpoint, a Data Governance
   principal or a service acting for its caller, and the laptop's one direct path, the data scientist's
   drop-box write, by principal. **The S3 console is a URL tool for the Production data scientist**
   (read 2026-10-23, Stage 9 8.2): the bucket list and a bucket's root and settings pages refuse, and
   the one page that works is the object listing under a prefix the persona is named for, reached by
   its URL; everything else is the CLI.
3. **The data-leakage circuit, by premise.** `docs/plan/objectives.md` grants an identity only on a
   laptop the institution monitors, carrying Microsoft 365 DLP, so what leaves through SageMaker, the
   console or the APIs lands on a managed device. The lab models that premise and does not enforce it,
   because Identity Center's own directory checks no device. Stage 11's threat model carries the
   residual, and [`docs/plan/institutional-delta.md`](docs/plan/institutional-delta.md) what an
   institution enforces at its identity provider instead.

The client has two profiles. On the **monitored** profile a connected laptop's whole internet crosses the
institutional proxy and is logged; on the **split-tunnel** profile only the private ranges enter the
tunnel.

The procedure is
[`docs/plan/runbooks/client-vpn-proxy-configuration.md`](docs/plan/runbooks/client-vpn-proxy-configuration.md)
§3-§4: the values a config needs, the four checks that prove four *different* claims, and the proxy on
the laptop; the failure modes WireGuard is silent about by design stay in
[`docs/plan/runbooks/vpn.md`](docs/plan/runbooks/vpn.md) §C4. Two properties of the architecture, rather
than steps, belong here:

**Enrolment** is a reviewable diff, and revocation is a one-line deletion. D4 declined Identity Center
integration and accepted exactly this price: a device enters by having its **public** half written into
[`terraform-live/production/vpn/peers.auto.tfvars`](terraform-live/production/vpn/peers.auto.tfvars), the one
*tracked* tfvars in the repository. The private half is generated on the device and never leaves it. A
WireGuard private key is bare base64 that no secret scanner can distinguish from a public one, so the
file is held to **structure** by `./scripts/check-tfvars-shape.py` rather than to content.

An **instance rebuild** changes nothing in any client config. Every config pins two things about the
server: its **endpoint address** and its **public key**. The SSM-resolved AMI moves with each Amazon
Linux release and the user data carries `user_data_replace_on_change`, so the host is replaced on a
schedule nobody sets — and both pinned values survive it, because neither lives in the instance: the
address is a `[P]` Elastic IP held in `production/networking/` — allocated in `sandbox/foundation/` until
6c pass 4 transferred it between accounts, which is what kept every client's `Endpoint =` line unchanged —
and the key is a `[P]` Secrets Manager secret the host fetches at first boot. A key generated on the host
instead would have broken every client config at the first AMI drift, silently (Lesson 4). The same
property is what makes `make down` safe: it *stops* the host, it does not destroy it, and it cannot reach
`[P]` at all.

---

## Account segregation

The environment is split across AWS accounts under a single AWS Organization. The cheaper alternative —
one account, with environments separated by tags, bucket prefixes and IAM policies — is simpler to build and
simpler to operate, so the split has to earn itself. The reasons below are specific to a data science
environment rather than generic "dev and prod should be separate" advice. The sections that follow record
which parts of the layout come from AWS's own reference architectures, which are this project's own
compromises, and the distinctions the layout is built on.

### 1. The account is the only hard boundary AWS offers

Everything else in this section follows from it:

- **SCPs and RCPs attach to an OU or to an account.** There is no such thing as a Service Control Policy that
  applies to "resources tagged `Environment=production`". If a preventive control is going to be structural,
  the thing it applies to has to be an account.
- **Service quotas are per account and per region.**
- **IAM inside a single account is a soft boundary.** It is one `terraform apply` from being widened, and it
  is under permanent pressure from ordinary work — "just add `s3:*` to my role so I can finish this" is a
  reasonable request that is very hard to refuse forever.
- **Billing, Budgets and Cost Anomaly Detection** are naturally per account, so cost attribution and cost
  containment come for free with the split and have to be reconstructed with tags without it.

### 2. A notebook is unreviewed code holding a production-grade credential

This argument has no equivalent in a conventional application environment.

The SageMaker execution role runs code a person wrote seconds ago: unreviewed, untested, and quite possibly
pasted from a search result. Whatever that role can reach is reachable by that code. The same applies to every
package the notebook installs — a typosquatted PyPI name is enough, and it executes with the same credential.

Whose credential it is decides the argument. The code runs as the *execution role* — the role SageMaker
assumes — and not as the role the person signed in with. So restricting what a data scientist may
*click* does not restrict what their notebook may *reach*, and a control written against the wrong one of the
two constrains nothing. `docs/ORGANIZATION.md`, "The families of IAM role", carries the distinction and what
actually happens when a job runs.

In a conventional environment, code reaches production through review, CI and a deploy. In a data science
environment the point is that people can run something immediately, without any of that. Both properties
cannot hold in the same account: either the credential is trusted, or arbitrary code can assume it.

The boundary is **unreviewed compute versus the production data plane**, not "development code versus
production code", and an account boundary is the only thing that holds it.

### 3. The Sandbox is the higher-risk account, not the lower-risk one

The instinct is that the sandbox is the toy and production is what deserves protection. In a data science
environment it is the other way around:

- the **Sandbox** is where real data (read from Production) meets unreviewed code, interactively, with a
  browser session attached to it;
- **Production** runs only artifacts that passed a gate: a container image built by a runner, a model version
  approved in the registry, Terraform reviewed in a merge request.

The consequence shapes several stages of the plan: the data perimeter, the egress controls and the
fine-grained access model are built for the Sandbox first, not retrofitted to it later. Treating the Sandbox
as "the place where controls are relaxed because it is only a lab" inverts the threat model.

### 4. Blast radius of cost and quota

Not a security argument.

A runaway training job, a GPU instance left running overnight and a Spark job scanning the entire lake are all
*normal accidents* of exploratory work rather than misconduct. In a shared account they consume the same
SageMaker instance quotas, the same NAT throughput and the same budget as the production workload. With
separate accounts, an experiment can only exhaust the experimenter's own environment.

### 5. The split is what makes "Production is only changed by Terraform" enforceable

With a single account, "nobody changes production by hand" is a convention enforced by IAM policies that the
same people can influence. With separate accounts, the human permission sets assigned to Production simply do
not contain the control plane, and an SCP on the `Workloads` OU denies what is left. The same sentence stops
being a promise and becomes a control.

### 6. Where the boundary actually runs

Two refinements:

- **The boundary is the control plane, not the account.** Humans do use services hosted in Production —
  GitLab over the VPN, and read access to production data — but nobody changes Production *infrastructure*
  by hand.
- **Interactive compute lives only in the Interactive OU.** Since D26 the interactive surface is
  **SageMaker Unified Studio**: one DataZone V2 domain, *registered* in the Data Governance account
  because a domain is a registry of projects and data products rather than a runtime, and whose project
  blueprints *provision interactive compute* into Sandbox (`experimentation` profile) and nowhere else,
  enforced by a Service Control Policy on the `Workloads` OU. *(There was a second target, `Development` with an
  `engineering` profile; both went on 2026-09-06 — the profile destroyed at Stage 6b step 1.1, the account
  converted into `Staging`, which the same SCP now covers.)* Where the domain is registered and where code
  runs are two different questions, and only the second is an account-boundary question. SageMaker's
  *runtime* APIs — training and processing jobs, Model Registry, endpoints — do exist in Staging and
  Production, because that is where models are tested, retrained and served; the difference is that only a
  pipeline submits to them. Since 2026-11-11 each target is associated with the domain and holds one
  deployment project, where no person works and no space runs: the `Workloads` SCP still denies the
  interactive surface and denies `datazone:*` to every person, and `<env>/studio/`'s person-session deny
  refuses a person's session the writes there (Stage 19 decisions 6 (b) and 13 (b); D17 as amended
  2026-11-17). What crosses is a fixed artifact set (D28: the container image, the workflow definitions,
  the code their tasks read, the catalog's export), carried by the repository and its bundle and deployed
  by the CI/CD CLI from the pipeline, each chain's state machine and schedule in `<env>/chains/`.

### 7. What crosses the boundary

Artifacts cross in one direction only, through the pipeline, and they pass through Staging on the way:

- container images (ECR),
- model versions (SageMaker Model Registry),
- workflow definitions and application code (a Git tag),
- the bundle the CI/CD CLI makes from the tag and deploys into each target's deployment project (D41).

The chain is **Sandbox → Staging → Production**. Staging receives the built artifact and runs the
integration tests against the governed lake, read in place and read-only; only then does the
**Deployment Manager**'s approval release the same artifact to Production. A failure in Staging stops the
chain, and Production is never touched. Staging keeps the release between promotions: the CLI-made
workflows and the chains are `[P]`, and the user's `make down` destroys `staging/egress/` alone (Stage 8
decision 27).
Sandbox sits *before* the chain, not at its head: experimentation
graduates into an **engineering repository** through git — a rewrite and a review, not an automated lift —
and only what lands in such a repository can be promoted.

**There is no Development account, and there never will be one.** The chain used to read
`Development → Staging → Production` with a fourth account at its head, where the unit of work was a
pipeline rather than a notebook; on 2026-09-06 that account was renamed to `Staging` and lost its
interactive surface ([Stage 6b](docs/plan/stages/stage-06b-development-becomes-staging.md), applied), so
humans run code in **Sandbox only** (D17 sharpened, D21 superseded by its own larger branch). What is
developed past the boundary is a **pipeline definition**, written in git and executed by the pipeline into
Staging, so the account was paying for an environment nobody stood in. The account cap refused the Staging
vend, which forced the question; the answer was to convert the Development account instead of adding a
fifth.

The same 2026-09-05 re-scope made the network a hub: three VPCs in Production — `VPC-Networking` (the
estate's only internet gateway, an explicit Squid proxy and the VPN endpoint), `VPC-SharedServices`
(GitLab, Pages, runners) and `VPC-Workloads` (the production runtime) — with five peerings, **zero NAT
gateways** and no default route in any spoke ([D38](docs/plan/decisions/D38-single-egress-hub.md),
[Stage 6c](docs/plan/stages/stage-06c-networking-hub.md)). A laptop on the monitored profile is a
private-network client whose whole internet crosses that proxy, and either profile resolves through
`VPC-Networking`, which holds none of the compute plane's endpoints, so the portal opens over the
tunnel with no browser grant (6c step 6.2).

Data crosses in the other direction: the governed lake lives in the Data Governance account, and its catalog
is shared read-only to Sandbox through Lake Formation, so that all interactive work happens
against real data without making a copy of it. Production's job role holds the same share plus the *governed
write* — production ETL is the lake's producer. Staging holds the share read-only since 2026-10-22: it
reads the lake in place and keeps no copy (Stage 9 decision 3, D20 as amended, `TM-25`).

The two directions have two different approvers. The Deployment Manager approves what *moves along the
chain*; the **Governance Manager** approves who may *read the data* — subscriptions in the SageMaker
Catalog, LF-Tags, the classification scheme. Neither can do the other's job. With a single approver, one
person could write a job that reads restricted data, approve its release into Production, and approve that
job's access to the dataset: three acts, one signature. The split is what makes the two arrows above
independent of each other.

Anything that crosses outside this list — a shared S3 bucket used to hand files between accounts, for
instance — is a promotion path that bypasses the approval gate, and is therefore not built.

### 8. What the split costs

The split is not free, and the plan accepts the cost:

- one AWS Config recorder per governed account — every account except Management, so this cost grows with
  the account count and with each `make up`/`make down` cycle of an account's endpoints
  (`docs/plan/cost-model.md`);
- a duplicated network layer per account — interface VPC endpoints are the largest hourly line item in this
  project, and they exist on every side of the boundary;
- cross-account integrations that each have to be *proven* rather than assumed: Studio pulling a custom image
  from another account's ECR, CodeArtifact and KMS resource policies, Lake Formation sharing through AWS RAM,
  the model registry, and S3 bucket policies whose VPC endpoint conditions must admit a peer account's
  endpoint.

For a personal lab under a USD 50/month ceiling this is a real expense. It is also the part most worth
learning: any institution running this architecture pays exactly the same cost.

---

## What the AWS references recommend

The account layout above is not invented here. AWS publishes several multi-account reference architectures
for SageMaker, and they agree on more than they differ on. This section summarises what each one says, then
records what this project takes from them and where it knowingly departs.

### 1. `aws-samples/amazon-sagemaker-secure-mlops`

<https://github.com/aws-samples/amazon-sagemaker-secure-mlops>

A deployable sample rather than a diagram, and the closest of the three to what this project is building: a
secure, VPC-only SageMaker environment with no internet access by default. Its core is a **three-account
group**:

- **Development** — hosts the SageMaker Studio domain used by data scientists and ML engineers, along with
  the S3 buckets, code repositories and CI/CD pipelines. Models are built, trained, validated and registered
  here.
- **Staging** — a *deployment target*. It receives validated and approved models from development and runs
  automated unit and integration tests against them. **Data scientists have read-only access.**
- **Production** — the final destination for tested models; online and batch inference.

**Only the development account runs SageMaker Studio.** Staging and Production function exclusively as
deployment targets, with no Studio domain of their own. The sample also notes one Studio domain per region
per account, and a dedicated data-science team account. Shared-services and data-governance account groups
are offered as optional additions for larger setups.

### 2. MLOps foundation roadmap for enterprises with Amazon SageMaker

<https://aws.amazon.com/blogs/machine-learning/mlops-foundation-roadmap-for-enterprises-with-amazon-sagemaker/>

A maturity roadmap rather than a fixed topology: the account set grows in phases as an organization's MLOps
practice matures, which makes it the most useful of the three for understanding *why* each account exists.
The accounts it names:

- **Data lake** — ingested data and the ETL pipelines that produce it. Separate from where people work.
- **Experimentation** — where data scientists research and collaborate in Studio notebooks.
- **Development** — the first production-grade stage, holding the ML pipelines; Studio moves here once the
  Studio UI is being used for MLOps rather than for exploration.
- **Tooling (or automation)** — code repositories, CI/CD pipelines, **the SageMaker Model Registry** and
  Amazon ECR.
- **Pre-production** and **Production** — introduced in the later, "reliable" phase.

The claim this project acts on: the Model Registry and the container registry live in the **tooling**
account — on the automation side of the boundary, not in the account where data scientists have broad
permissions. Whoever controls the registry controls what reaches production, so it must not be modifiable
by the people the approval gate is meant to gate.

### 3. MLOps Workload Orchestrator — architecture overview

<https://docs.aws.amazon.com/solutions/latest/mlops-workload-orchestrator/architecture-overview.html>

An AWS Solution shipped as CloudFormation, offering a single-account template and a multi-account one. Its
contribution to this project is mechanical rather than conceptual: the multi-account deployment is organized
by **AWS Organizations organizational unit IDs and account numbers** for development, staging and production.

Environments are expected to be expressed as **OUs**, not as tags or naming conventions, because Service
Control Policies and Resource Control Policies attach to an OU and to nothing else. That is the mechanical
reason this project has a `Workloads` OU rather than an `Environment=production` tag.

### What this project takes, and where it departs

| The references recommend | This project | Verdict |
|---|---|---|
| Studio only in the development / data-science accounts | The interactive surface only in the **Interactive OU** — since D26, one SageMaker unified domain (DataZone V2) registered in **Data Governance**, whose project blueprints provision interactive compute into Sandbox and nowhere else since Development left at 6b (D17, D21, D26) — enforced by two SCPs (Stage 1c step 7): the `Workloads` OU denies `sagemaker:CreateDomain`, `CreateUserProfile`, `CreatePresignedDomainUrl` and `datazone:*` to every person, so a deployment target hosts no SageMaker AI domain and its deployment project, associated since 2026-11-11, runs no space (Stage 19 decisions 6 (b) and 13 (b)); and the organization root denies `datazone:CreateDomain` everywhere except the `Data` OU, so "one domain, and it lives in Data Governance" is a control rather than a convention | **Adopted**, and made preventive rather than conventional |
| A staging / pre-production deployment target between development and production | The **Staging** account (D20) | **Adopted.** It was missing until 2026-08-08; the plan had tried to stand in for it with a Glue namespace inside Production, which shared an account and a blast radius with the thing it was meant to de-risk |
| Data scientists get read-only access in staging | `DataScientistStagingAccess` — read, no write of any kind (D18) | **Adopted verbatim.** A staging environment a person can write to stops being evidence of what the pipeline does |
| Environments expressed as Organizations OUs | OUs named for their policy sets (D23): `Workloads` holds Staging and Production, `Interactive` holds only a nested `Sandboxes` for the per-unit Sandbox accounts since 2026-09-06 — no account sits directly in it, `Data` holds Data Governance, `Security` holds Log Archive and Audit, and `Identity` holds the identity plane | **Adopted.** One SCP set per policy set, written once and inherited. Two of the OUs came from execution rather than design: `Identity`, because a foundational `Security` OU would not take the account, and `Sandboxes`, which groups a cardinality class and carries no policy of its own |
| Model Registry and ECR in a Tooling / shared-services account | Both in the **Production** account (D14) | **Departure**, the main one remaining. No separate tooling account, on cost. The consequence: there is no boundary between what builds and what runs, so a compromise of GitLab is a compromise of Production |
| A separate data lake / data management account | The **Data Governance** account (D22): the lake, its catalog, Lake Formation and the classification scheme, reached from every environment through cross-account shares | **Adopted** on 2026-08-08. It had been a departure; the section below on Data Governance vs. Production records why it stopped being one |
| Experimentation and development as distinct accounts | **Sandbox** (experimentation — the unit of work is a notebook) and, until 2026-09-06, **Development** (the unit of work is a pipeline) | **Adopted 2026-08-08, reversed 2026-09-06** — the one recommendation this project took and later gave back. The boundary was real; what did not survive was the claim that it needs an AWS **account**. What is developed past the boundary is a *pipeline definition*, developed in git and executed into Staging, so the account stood empty. The distinction is kept and now runs between **Sandbox and a repository**; the section below records what it buys either way |
| Staging holds data representative of production | Staging **reads the governed lake in place, read-only, and holds no copy** (D20 as amended 2026-10-22) | **Followed, with no copy.** Staging is a deployment target where data scientists have read access and unattended tests run, so a copy would make the less-defended of the two accounts the cheapest route to production data. The read in place is `TM-25`'s accepted residual, scoped by `classification` with `restricted` excluded or filtered, and audited by Stage 11's data events |

### What the shape rests on

Three motivations underlie all of the above:

- **Studio is an IDE, not a runtime.** What runs in production is a container, a training job or an
  endpoint — never a notebook. A deployment target therefore has no reason to host a Studio domain, and one
  strong reason not to: a domain is an interactive entry point for unreviewed code into an account whose
  entire value is that only reviewed artifacts run there.
- **A promotion crosses an account boundary**, and the errors it produces are permission errors as often
  as logic errors. Only a real second account exercises that crossing. Anything inside the target account —
  a namespace, a prefix, a tag — is evaluated against the target's own IAM and will pass for the wrong
  reason.
- **Read-only in staging keeps staging honest.** The moment a person can adjust staging by hand to make a
  test pass, the test stops being evidence about the pipeline and becomes evidence about the person.

---

## Distinctions the layout is built on

Three questions came up while adopting the reference architectures, and their answers explain most of the
account map. Each looks like a nuance and is a load-bearing design decision.

### Development vs. Experimentation

The difference is the **unit of work** rather than code maturity, and everything else follows from it.

| | Experimentation (Sandbox) | Engineering (a repository, since 2026-09-06 — an account before that) |
|---|---|---|
| Unit of work | The notebook | The pipeline — a repository with tests, a SageMaker Pipeline |
| Expectation | Nothing survives | "Run it again on Tuesday and get the same answer" |
| Versioning | None, or informal | Git, CI, tagged artifacts |
| Cost profile | Spasmodic, human-driven (the GPU left on overnight) | Automated and predictable |
| Feeds into | The engineering repository, by graduation | Staging, by promotion |

In AWS's MLOps roadmap this is a *phase*, not just an account: an organization starts with experimentation
only, and the development account appears when the MLOps practice matures enough to have pipelines worth
engineering. In a large organization it is also a **people boundary** — data scientists on one side,
ML engineers on the other, so that neither inherits the other's mess.

This project has one user, so the people boundary is empty here. The boundary itself was kept and its
second account given up on 2026-09-06: it buys three things that do not depend on headcount, and none of
them needed an AWS account to hold them. The promotion chain gets an honest origin — what enters CI is
already repository-shaped, so the pipeline never has to pretend a notebook is an artifact. The graduation
step stays **visible**: moving work out of Sandbox is a deliberate git commit and a rewrite, and *the
rewrite is the quality gate*. And cost attribution separates exploration from engineering, which the tags
do. There is deliberately no automated path that lifts a notebook out of Sandbox.

The second account was buying a place to stand, and nobody stood there: the pipeline definition is edited
in git and executed by the pipeline into Staging. Paying for an interactive environment to hold a
repository is what the account cap exposed.

### OU vs. Account

Segregating "by OU" versus "by account" is a false choice — they are different layers of the same tree, and
you always have both. The useful formulation:

> **The account is the isolation boundary. The OU is the policy boundary.**

Accounts isolate: blast radius, service quotas, billing, credentials. OUs do exactly one thing accounts
cannot: they let a policy be written once and *inherited*, instead of remembered. SCPs and RCPs attach to
an OU or an account, never to a tag — and a guardrail attached account-by-account is a guardrail that
silently does not exist on the account someone forgot. Control Tower's controls and AWS's own multi-account
tooling (the MLOps Workload Orchestrator among them) operate on OUs for the same reason.

The corollary: **an OU earns its existence when two or more accounts need the same policy set.** An OU
holding one account forever is a folder with one file. So this project's OUs are named for their policy
rather than for an environment, with one exception at the bottom of the table, valued for the disposable
account it contains rather than for the policy it carries:

| OU | Accounts | The policy set it carries |
|---|---|---|
| Security | Log Archive, Audit | Control Tower guardrails. **Foundational** — Control Tower owns it, and it will not accept an account it did not create there |
| Identity | Identity | No user compute — `DenyUserCompute`, the same statement as `Data`'s and none of its neighbours (1c step 7.6): there is nothing to run in the identity plane, so a compromise of it cannot be turned into compute inside it. Split out of `Security` on 2026-08-09 because the vend into a foundational OU was refused (D23), so whatever guardrails `Security` carried by being foundational are attached here explicitly |
| Interactive | **No account directly, since 2026-09-06** — only the nested `Sandboxes` OU. It held `Development` until Stage 6b moved that account to `Workloads`, so its permissive half is now measured through inheritance | Interactive compute **allowed**, minus one statement: no *classic* SageMaker notebook instance (1c step 7.6, 2026-08-13). The lightest set in the tree; why it is not heavier is below the table. What keeps the data scientist from changing infrastructure is `DataScientistAccess`, an *identity* policy, not this OU |
| Interactive → Sandboxes | Sandbox, one per business unit (D35) | **None of its own, by rule** (D37): nothing is attached or enabled here unless it *differs* from `Interactive`, so what reaches a Sandbox is the organization-root set plus that one deny, inherited. It is a container for a *cardinality class*, not a policy boundary |
| Data | Data Governance | No *user* compute (the DataZone control plane and the catalog-maintenance role are carved out by name); deletion denied |
| Workloads | Staging, Production — and `Staging` is the account that used to sit in `Interactive` | No interactive compute; no human control plane |
| Policy Test | Policy Canary | **None of this project's** — this is the OU a *candidate* policy is attached to and exercised against, before it reaches anything real (D29). It does carry the Control Tower controls every governed OU has (the `us-west-2` ceiling and the two root-user controls, 1c step 7.7), so a candidate is measured against the same floor as everything else |

A per-environment OU tree (one OU per environment, one account each) was
considered and rejected — every OU would hold exactly one account, so the tree would add names without
adding inheritance. The revision triggers are recorded in the plan (D23): a second production-like account
nests `Workloads` into `NonProd`/`Prod`; a second data domain does the same for `Data`.

Two OUs in the table came from execution rather than from this argument, and they are why the test needs a
third clause. `Identity` exists because Control Tower refused to vend the account into `Security`, a
*foundational* OU it owns, so that account's policy set has to be attached rather than inherited — which is
what makes it a real OU rather than a folder. `Sandboxes` exists to group the one class of account that
multiplies (D35), and it carries **no policy set of its own**: whatever `Interactive` carries inherits down
into it. So the full test is *an OU earns its existence when two or more accounts need the same policy set,
**or** when it exists to contain a class of account* — a disposable one (`Policy Test`) or a multiplied one
(`Sandboxes`). The nesting also means the organization's OU depth is 2, a fact any code enumerating OUs has
to be written against (D34).

`Interactive` carries no SCP denying human infrastructure changes, and no SCP in this design does: what
keeps a data scientist from creating a VPC is the `DataScientistAccess` permission set and its permissions
boundary — an **identity** policy. The distinction matters, because an SCP survives a mistake in a
permission set and a permission set does not survive a mistake in itself. The literal SCP is not written
because it would have to exempt the identity that *builds* all the infrastructure in these accounts, and a
standing exemption for the builder is the shape D30 proposed and had reverted. So `Interactive` is the OU
where the organization-root ceiling is very nearly the whole ceiling — interactive compute is allowed
because nothing denies it — **plus one statement, adopted 2026-08-13**: no *classic* SageMaker notebook
instance. That candidate needs no exemption at all: Unified Studio's notebooks and VS Code editors are
**spaces and apps**, a different API surface, so the deny removes an ungoverned way in — one that bypasses
the domain, the VPC-only app configuration and the `dev-env` image gate in a single call — without costing
a feature the environment is for.

`Policy Test` holds one account and is not that mistake: it is the one OU here whose value is not
inheritance. A Service Control Policy is a permission ceiling that AWS evaluates only when a principal
makes a call, so a candidate policy attached to an empty OU proves nothing beyond "the JSON parsed" — the
OU is worth having *because* there is a disposable account inside it to make the call. `Data` holds one
account and would still be an OU if it held three; `Policy Test` would stop making sense the day its
account became something worth keeping. The plan's own test ("two or more accounts needing the same policy
set") is the wrong one to apply here.

### Data Governance vs. Production

The Data Governance account is not "more production than production". The two sit on **different axes**:

- **Environment** (dev / staging / prod) is the *lifecycle* axis — how mature and how protected this
  instance of the **compute** is: the ETL job, the model, the endpoint.
- **Data ownership** is the other axis — who produces a dataset, answers for its quality, and sets its
  access policy. The lake is **state**, and it outlives every application that reads it.

Four things go wrong when the lake lives inside an environment account:

1. **Lifecycle mismatch.** Applications are deployed, rolled back, rebuilt; a lake is none of those. Tying
   the data's life to a deployable environment means the data is in the way every time the environment
   changes.
2. **Producer/consumer collapse.** If the team that runs the model shares an account with the data it
   reads, account-level access exists by default and Lake Formation grants become decoration. In a
   dedicated account, the cross-account share is the *only* path, so every access is an explicit grant —
   the same argument as the plan's D13, one level up.
3. **Many-to-many.** One environment holds many data domains; one domain serves many environments. Any
   layout that nests data inside an environment forces a copy per environment — which is how organizations
   end up with fourteen copies of the customer table.
4. **Different protection profile.** A data account wants Object Lock, long retention and deletion denied;
   an application account wants to be rebuildable. One policy set cannot want both, which is why Data
   Governance has its own OU.

The split also simplifies enforcement: the environment accounts do not even *contain* the lake buckets, so
"the execution role has no direct S3 access to governed data" stops being a carefully maintained exclusion
and becomes a fact of the topology. Production remains special in one way: its job execution role holds the
share's **governed write** — production ETL is the lake's producer, and that is the only path by which
governed data is ever written.

---

## The accounts

All under one AWS Organization governed by Control Tower.

**The account map is in [`docs/ORGANIZATION.md`](docs/ORGANIZATION.md)**: an index table of account → OU → axis →
purpose → the policy set that OU carries, then one section per account saying what it holds and what it
deliberately does not — and, after them, the two families of IAM role, the seven permission sets, the
five SSO groups and the assignment triples binding them to accounts.

It is not summarised here: a second account list drifts, in the direction of whichever file was edited
last. What this file adds is the *argument* for that map — §1-§8 above are why the boundary runs where it
does, and the sections below are how an account comes into existence.

The full rationale for each placement — why the tooling sits in Production rather than in a separate Shared
Services account (D14), why Identity is its own account (D10), what the Staging account is and is not
(D20), where experimentation ends and development begins (D21), why the lake has its own account (D22), and
how the OUs were chosen (D23) — is recorded one file per decision in `docs/plan/decisions/`
(index: `docs/plan/decisions/INDEX.md`).

---

## How OUs and accounts are created

`docs/ORGANIZATION.md` says *which* accounts exist. This section says *how one comes into existence* — a
process that is deliberately not uniform: most accounts are created by hand from the console, and exactly
one class of account is destined for a Terraform-driven flow. The reasoning behind the asymmetry is recorded
in D32, D33, D34 and D35.

### 1. The Organization is deliberately outside Terraform

The first principle of the plan keeps the Management account out of Terraform entirely. Nothing in this
repository will ever declare `aws_organizations_account` or `aws_organizations_organizational_unit`, and the
landing zone itself — Control Tower, its guardrails, its baseline — is enabled through the console and
recorded in `docs/log/log-stage-01a-landing-zone.md`.

This is not a temporary shortcut awaiting codification. **Creating an OU or an account from the console
cannot make any Terraform state inconsistent**, because a state file only tracks what a configuration
declares, and no configuration declares these. There is no drift to reconcile, now or after Terraform starts
holding state for everything else.

### 2. Two classes of account, and the boundary between them

Read the account map with the question *"how many of these will exist in five years?"* and it splits in two
(D35):

| Class | Accounts | Cardinality | How it is created |
|---|---|---|---|
| **Structural** | Management, Log Archive, Audit, Identity, Policy Canary, Data Governance, **Staging**, Production | **one, always** | manually, from the console, by the owner named in §3 |
| **Multiplied** | **Sandbox** | **one per business unit** | automated, in Terraform — Stage 14 |

The boundary is **the graduation boundary of D21**: in Sandbox the unit of work is a notebook and the
account is for experimentation; past it the unit of work is a pipeline and the promotion chain begins.
Experimentation is naturally per-business-unit — each unit explores its own data, with its own people, on
its own schedule — while engineering is institutional: one discipline, one set of repositories, one chain.
So the chain reads **N Sandboxes → one Staging → one Production**, and the multiplication sits entirely
*upstream* of the approval gate, which is the cheapest place for it to be. N is 1 today. *(It read
`→ one Development → one Staging →` until 2026-09-06; removing that account moved where the boundary is
drawn — it now falls between a Sandbox and a repository — not whether it exists.)*

Two consequences, both easy to assume wrongly:

- **The promotion chain is untouched by N.** One set of engineering repositories means one set of
  pipelines, one deploy role pair, one approval gate, however many business units exist.
- **Per-unit isolation ends at the graduation boundary.** A unit's experimentation is private to it; its
  engineering is not. Past that line, whatever isolation is required is carried by Lake Formation grants,
  LF-Tags and per-pipeline execution roles — never by an account boundary that is deliberately not there.

### 3. Who creates accounts

Accounts are vended through **Control Tower's Account Factory**, from the AWS access portal, as the
`AWS Control Tower Admin` user — **never from the root user**, which gets a Service Catalog portfolio error
by design (D33). That user is Control Tower's own creation rather than this project's, and **its reach is
wider than its name suggests**. `docs/ORGANIZATION.md` ("`AWS Control Tower Admin`") carries the group
matrix, what it reaches in each account, and what permanently limits it.

This was originally sized as a bootstrap credential with an end date. **D34 withdrew that retirement**, on a
premise change rather than a change of mechanism: a sandbox for a new line of work, a second data domain, a
per-workload staging account are ordinary requests, and each of them is an account. A capability that is
exercised indefinitely gets a permanent owner instead of an end date — creating OUs, vending accounts,
enrolling accounts and landing-zone updates, console only.

The alternative was a narrower identity (`AWSServiceCatalogEndUserAccess`, vending only). It was rejected
because **creating an OU is part of the stated job** and the Control Tower console is documented as reachable
only by members of `AWSControlTowerAdmins`; splitting the work across two identities to avoid a permission
one of them holds anyway buys nothing. The choice does buy that **the infrastructure user gains no
*standing* reach into the Management account**, which keeps D32's shape intact. *Standing* is the precise
word: that user administers the `Identity` account, and an Identity Center delegated administrator can edit
`AWSControlTowerAdmins` membership. The assignment is absent; the path is watched rather than closed
(`docs/ORGANIZATION.md`, "The limit of the separation of duties").

Keeping that identity standing is paid for as three permanent controls rather than as a window that closes:
MFA on the user, S3 Object Lock in *compliance* mode on the log archive, and the alarm on Control Tower
group membership. Why none of the three is optional, and why compliance mode specifically, is in
`docs/ORGANIZATION.md`.

There is **no separation of duties**. The identity that creates accounts also administers the account
holding the audit trail, and nobody approves a vend. One human, one lab — recorded in
`docs/plan/institutional-delta.md` rather than argued away.

### 4. What is filled into the vending form

Account Factory asks for an account name, an e-mail address, the destination OU, and **`SSOUserEmail`**. That
last field looks like a contact field and is not: it grants administrative access to the account through
Identity Center. So it always takes the **infrastructure user**, identically on every account (D32) — never
the account's own e-mail address, and never another persona. The result is one administrator, one MFA device,
across every vended account.

The Identity Center directory is **not empty** at this point: Control Tower populated it with its own groups
and permission sets, and those groups are **pre-wired permission ceilings** — each already carries its
assignments, so adding one person to one of them is an organization-wide grant made by a single membership
edit. No project persona ever joins one. Which groups they are, what each already grants, and the one that
is no longer empty are in `docs/ORGANIZATION.md` ("The groups and permission sets that arrived with it").

### 5. The gate before the account exists

An account request is answered in this order (D34):

1. **Which axis is it on, and which OU's policy set does it need?** The axes are lifecycle (dev / staging /
   prod), data ownership, and platform. If an existing placement fits — and "another sandbox" almost always
   means the nested `Sandboxes` OU — the account joins it and inherits SCP, RCP, tag policy and the region
   control for free. `Sandboxes` carries no set of its own by rule (D37) and `Interactive` above it carries
   a single deny, so what a new Sandbox inherits is the **organization-root** set plus that one statement
   and `Interactive`'s Control Tower controls. That ceiling is why placing the account correctly is enough.
2. **If no policy set fits, the request is an OU decision, not an account decision** (D23: an OU earns its
   existence when two or more accounts need the same policy set). It then goes through the `Policy Canary`
   battery (D29) before being attached anywhere real.
3. **The post-vend baseline is code that already exists**, which is why account N+1 is cheap: the state
   bucket slice, the identity assignments, OU membership for the policy set, `foundation/` if the account
   needs a VPC, an SSO profile, and the mandatory tags. For an *interactive* account, name what it pulls in:
   Stage 3 (VPC, private hosted zone associations), Stage 4 (peering and VPN reach) and Stage 6 (domain
   association and a project profile). Naming that list makes the real cost of "just one more sandbox"
   visible at the moment somebody asks for it.
4. **Quota headroom is a standing item, not a one-off pre-flight.** Keep slack for a failed provisioning that
   has to be retried; a closed account holds its slot for 90 days, and its e-mail address can never become
   another account's primary address unless it is changed before the close (D34).

### 6. Why manual creation is safe, and the failure it introduces

The safety argument is §1: nothing declares the Organization, so nothing can drift. The failure mode that
replaces drift is **silent**. Drift is code and reality disagreeing, and `terraform plan` reports it; this is
reality holding something the code never mentioned, and `terraform plan` reports *"No changes"*. A
console-vended account is **invisible** rather than **drifted**, and three things are where that matters:

- **SCP/RCP attachments**, which attach to OUs. An OU created from the console carries no policy set until
  code attaches one.
- **Permission set assignments.** A vended account arrives holding only the direct Account Factory assignment
  and nothing from the group model.
- **Enumerated ARN and account-ID conditions**, which this project's conventions require to be lists rather
  than wildcards. A new account is silently outside every one of them.

The mechanism that answers this:

> **The floor is discovered, the grants are enumerated.**

In [`terraform-live/identity/org-policies/`](terraform-live/identity/org-policies/README.md) — the tree is
explained in [`terraform-live/README.md`](terraform-live/README.md), and every statement in it, of all four
policy types, is indexed with its reason in
[`POLICIES.md`](terraform-live/identity/org-policies/POLICIES.md) — anything that must cover *everything*
(the organization-root SCP/RCP set, the tag policy, the declarative policy) is attached to the **root**, so
an OU or account created yesterday from the console inherits it with nobody having to remember. The
**per-OU** documents cannot be discovered, since each OU has a *different* document, so they are an authored
map, and what `for_each` over the Organizations data sources buys there is the **check** that fails when a
new OU appears in no map (Stage 2 step 9.3). Permission set assignments stay **explicit**, because a new
account silently acquiring `DataScientistAccess` is the failure the design exists to prevent.

Two properties already work in this flow's favour: SCPs attach to the **OU**, so a new Sandbox inherits its
whole policy set simply by being placed correctly (D23), and Lake Formation cross-account **v3** can grant
to an OU or to a list, so there is no mechanical ceiling on the number of consumer accounts.

### 7. Where automation goes

Automation goes where the multiplication is. Vending is not a choice between "keep doing it by hand" and
"adopt a whole product": there are three rungs, and naming only the outer two lets the status quo win by
forfeit (D34).

| Rung | What it is | What it costs |
|---|---|---|
| 1. **Today** | Account Factory from the console, by the owner in §3 | nothing; the request has no diff and no review |
| 2. **The middle** | `aws_servicecatalog_provisioned_product` against the **Account Factory product**, with `AccountEmail`, `AccountName`, `ManagedOrganizationalUnit` and the SSO fields as provisioning parameters | one Terraform slice; a principal **in Management** whose rights reach past Service Catalog, which reopens the ownership question; and `prevent_destroy`, because terminating that resource **unenrolls the account** without closing it, leaving it running outside every OU policy set |
| 3. **AFT** (Account Factory for Terraform) | the full product: its own management account, pipelines, per-account customization repositories | a dedicated account slot plus metered services |

**Rung 2 is what Stage 14 uses**, for the Sandbox class only. The account is still created *by Account
Factory*, so Control Tower enrolment, guardrails and baseline are untouched; what changes is who fills in
the form. The goal of that stage is that adding a business unit is a merge request whose single input is
the unit's name.

The structural accounts stay on rung 1 indefinitely: automating a form that is filled in nine times, once
each, would be code written to be run once per account and read every time it is changed.

**When this is revisited.** Account creation becoming frequent enough that the post-vend baseline is run from
memory rather than read, or a second human joining — at which point the ladder is walked from rung 1, not
jumped to rung 3, with the cost of whichever rung is chosen *measured* into `docs/PRICING.md` first. For the
Sandbox class specifically, the trigger is a business unit needing its **own chain** — its own Staging, or
its own set of engineering repositories with a deploy role pair behind them — which would move an account
off the structural side of the table and break the "the chain is untouched by N" property the whole split
rests on.
