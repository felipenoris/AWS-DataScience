# AGENTS.md — the repository read as a knowledge base on AWS

This file is for an AI agent that reads this repository to learn how an AWS service behaves: an agent
working in another project, or answering a question in a chat. The repository builds a Data Science
estate on AWS and writes down what each service did when it was called: the call, the answer verbatim,
the date, and the file that holds the reading. This file says how those records are organised, how to
find one, and what each proves.

An agent asked to change this repository, or to run anything against AWS, follows
[`CLAUDE.md`](CLAUDE.md), the project's working rules. This file replaces none of them.

## Rules for a reader

- **Reading is the whole job.** No answer needs a call to AWS, a Terraform command or a write to a
  file. The scripts under [`aws/`](aws/INDEX.md) and the `make` targets run on the owner's sessions;
  a reader takes their code as a record of which calls answer which question.
- **`secrets/`, `aws/output/` and `terraform-reference/` are outside the knowledge base.** They are
  untracked and exist only in the owner's checkout. The first two hold account ids and personal data,
  and the third holds an alternative implementation of the project that no record here describes. A
  reader opens none of them.
- **A large file is never read whole.** The supplement, the larger logs and several runbooks are
  hundreds of kilobytes each. [Finding a record](#finding-a-record) has the commands that reach one
  part of a file.
- **An answer names its record**, with the date of the reading and the record's own word for its
  evidence: [Answering from the records](#answering-from-the-records).

## The estate the readings come from

Every reading was taken in this estate, and its shape bounds what a reading proves anywhere else.

| The estate | Described in |
|---|---|
| One AWS Organization under Control Tower, in `us-west-2`: `Sandbox`, `Staging`, `Production`, `Data Governance`, `Identity`, `Policy Canary` and Control Tower's own accounts | [`docs/ORGANIZATION.md`](docs/ORGANIZATION.md) |
| People sign in through IAM Identity Center. No IAM user and no access key exists, and machines use instance profiles | `docs/ORGANIZATION.md`; principle 2 of [`docs/GENERAL_PLAN.md`](docs/GENERAL_PLAN.md) |
| No private subnet has a default route and no NAT gateway exists. The one internet gateway that serves a host is the hub VPC's, which holds the WireGuard host and an explicit proxy. Interface endpoints are raised per session, so a service is reached through an endpoint or through the proxy, and a DNS Firewall filters the names the compute VPCs resolve | [`docs/NETWORK.md`](docs/NETWORK.md) |
| Organization policies (SCPs and an RCP), permissions boundaries and endpoint policies refuse calls that AWS alone would allow | [`POLICIES.md`](terraform-live/identity/org-policies/POLICIES.md), one row per statement |
| Interactive compute exists only in `Sandbox`. `Staging` and `Production` are deployment targets that only pipelines write | [`README.md`](README.md), "Account segregation" |
| Metered resources are destroyed between working sessions, which the records call sittings. The Terraform code says what a sitting raises, never what is running | The `[P]`, `[D]` and `[E]` layers in [`docs/GLOSSARY.md`](docs/GLOSSARY.md) |
| The readings are dated from August 2026 on, each on the tool versions its record names | [`docs/plan/upstream-releases.md`](docs/plan/upstream-releases.md), what the services and tools released since |

## The records, and what each proves

A fact has one home and is cited by its id everywhere else.

| Record | Where it lives | What it holds | What it proves |
|---|---|---|---|
| `SUP-nnn` | [`docs/AWS_SUPPLEMENT.md`](docs/AWS_SUPPLEMENT.md), by service | A behaviour of AWS, of Terraform or of a tool that the vendor's documentation does not state: the call, the identifiers and the error text verbatim, the date, and `Where:` the reading lives | Platform behaviour as of the entry's last date. A later reading is appended to its entry and the title follows it ([Rules for an entry](docs/AWS_SUPPLEMENT.md#rules-for-an-entry)) |
| Runbook | [`docs/plan/runbooks/`](docs/plan/runbooks/), one per subject | A subject end to end: the pieces, the procedure as it ran, a refusal by its wording, the instruments, what is unmeasured | The procedure that worked here. A runbook with a "How a fact is marked" row separates *Measured*, *Read* and *Unmeasured* |
| Model | [`docs/SMUS.md`](docs/SMUS.md), [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md), `docs/NETWORK.md`, `docs/ORGANIZATION.md`, [`architecture.md`](docs/plan/architecture.md) | How a subsystem is put together | The design as built. `docs/NETWORK.md` tags each section `[as code]` or `[measured]`, with its date |
| Terraform | [`terraform-live/`](terraform-live/README.md), [`terraform-modules/`](terraform-modules/README.md) | Configuration that was applied, each comment stating the constraint its block obeys | A working configuration of every resource type it declares |
| Instrument | [`aws/`](aws/INDEX.md) | Read-only scripts, each check under an id such as `CT-21` | Which API calls answer a question about a service's state |
| Example | [`examples/`](examples/) | Applications and exercises that ran in the estate | Code a service accepted |
| Stage and its log | [`docs/plan/stages/`](docs/plan/stages/INDEX.md), [`docs/log/`](docs/log/INDEX.md) | The plan of one build with its `Status` row, and the chronology of what ran with the raw readings | The log is the evidence behind every other record. An entry is never rewritten, so a later entry supersedes an earlier one |
| `Dn` | [`docs/plan/decisions/`](docs/plan/decisions/INDEX.md) | A choice, the alternatives it rejected and its revision trigger | Why the estate is built this way, never what AWS does |
| `Ln` | [`lessons.md`](docs/plan/lessons.md) | A habit that a mistake taught | Method |
| `INV-nn`, `EXC-nn` | [`docs/AWS_STATE.md`](docs/AWS_STATE.md) | What a snapshot of the estate is expected to show, the known exceptions, and the registers of applied grants | The estate's state, never a service's behaviour |
| `TM-nn` | [`threat-model.md`](docs/plan/threat-model.md) | A data-leakage channel, the control on it and the residual accepted | Which channels a service opens |
| `INT-nn` | [`integrations.md`](docs/plan/integrations.md) | A cross-account wiring that had to be proven, with its fallback | How one account reaches another |
| `OQ n` | [`open-questions.md`](docs/plan/open-questions.md) | A question only a measurement answers, and where it was answered | What is not known yet |
| Vendor pages | [`docs/REFERENCES.md`](docs/REFERENCES.md) | Every URL read for the project, with what was taken from it | What the vendor documented on the date it was read |
| Prices | [`docs/PRICING.md`](docs/PRICING.md), [`cost-model.md`](docs/plan/cost-model.md) | Per-unit rates read from the AWS Price List, and the bill read against them | A dated rate |

## Finding a record

[`scripts/kb.py`](scripts/kb.py) resolves the ids and searches the entries. It reads files only, and
runs as `./scripts/kb.py` where `uv` is installed or as `python3 scripts/kb.py` on Python 3.9 or
later.

```bash
./scripts/kb.py --find 'GetDataAccess' --body --short   # entries naming an API action, a resource type, a condition key or an error text
./scripts/kb.py SUP-129 TM-26 D40 L47 'OQ 24'           # an entry by its id, whole
./scripts/kb.py --list SUP --section 'lake formation'   # the titles of one section of the supplement
./scripts/kb.py --find 'kms' --body --section 'glue'    # a search inside one section
./scripts/kb.py --cites SUP-129                         # every line that cites an id: the runbooks and logs that use the behaviour
./scripts/kb.py S6h                                     # a stage's status, prerequisites and proofs, and its log
./scripts/kb.py CT-21                                   # an instrument's check, by the comment that defines it
git grep -i -c 'GetDataAccess' -- '*.md' | sort -t: -k2 -nr | head   # the files that hold a term, most hits first
grep -n -E '^#{2,3} ' docs/plan/runbooks/redshift.md    # a file's outline, with the line of each part
```

- **From an error text, an API action, a Terraform resource type or a condition key**: `--find` with
  `--body`. Entries keep identifiers and error text verbatim, so a distinctive fragment of the message
  is the key.
- **From a service**: its row under [Services](#services), then `--list SUP --section` for the titles
  of its section, and the row's runbook for the procedure.
- **From an id met in a file**: `./scripts/kb.py <id>`. An entry's `Where:` names the log that holds
  the reading, and `--cites` the files that rely on it.
- **When no entry matches**: the term may sit in a runbook or a log and never have become an entry.
  `git grep -c` shows which files hold it; a file's outline gives the line to read from, and a log's
  `## ` headings carry each entry's date and subject ([Reading a log](docs/log/INDEX.md#reading-a-log)).
- **With file tools and no shell**: the same keys work as search patterns. `^- .SUP-` lists the
  supplement's entries, `^#{2,3} ` a file's outline, and a verbatim fragment of an error finds its
  entry.

## Services

One row per service the estate exercises. The first link column is the service's section of the
supplement; the others are the files that explain the service, the code that configures it and the
instruments that read it. `Dn` and `Stage n` are ids `kb.py` resolves.

### Identity, organization and audit

| Service | In the supplement | Explained and operated in | Configured by | Read with |
|---|---|---|---|---|
| **IAM and STS**: policies, permissions boundaries, condition keys, the policy simulator, Access Analyzer | [IAM and STS](docs/AWS_SUPPLEMENT.md#iam-and-sts) | `docs/ORGANIZATION.md`, the role families and the permission sets; [`conventions.md`](docs/plan/conventions.md), the IAM rules; [`AWS-CLI.md`](aws/AWS-CLI.md#the-policy-simulator) | Modules [`iam-role`](terraform-modules/iam-role/), [`deploy-role`](terraform-modules/deploy-role/), [`sagemaker-denies`](terraform-modules/sagemaker-denies/) | [`list-identities.py`](aws/list-identities.py), [`audit-iam-analyser.sh`](aws/cloudshell/audit-iam-analyser.sh) |
| **IAM Identity Center** | [IAM Identity Center](docs/AWS_SUPPLEMENT.md#iam-identity-center) | `docs/ORGANIZATION.md`; signing in, [`AWS-CLI.md`](aws/AWS-CLI.md#signing-in); D10, D32, D33 | [`identity/sso/`](terraform-live/identity/sso/README.md) | `list-identities.py` |
| **Organizations and Control Tower**: SCPs, the RCP, tag and declarative policies, Account Factory | [Organizations and Control Tower](docs/AWS_SUPPLEMENT.md#organizations-and-control-tower) | `POLICIES.md`; [`scp-battery.md`](docs/plan/runbooks/scp-battery.md), a policy measured before it is attached; [`break-glass.md`](docs/plan/runbooks/break-glass.md); [`README.md`](README.md#how-ous-and-accounts-are-created); D2, D23, D29, D33, D34, D37 | [`identity/org-policies/`](terraform-live/identity/org-policies/README.md). The Organization itself was built by hand: the logs of Stages 1a to 1d | [`org-policies.py`](aws/org-policies.py), [`org-policy-baseline.py`](aws/org-policy-baseline.py), [`org-delegation.py`](aws/org-delegation.py), [`org-trusted-access-services.py`](aws/org-trusted-access-services.py), [`rename-check.py`](aws/rename-check.py), [`management-landing-zone-drift.sh`](aws/cloudshell/management-landing-zone-drift.sh), [`probes/`](aws/probes/README.md) |
| **Security Hub and Config** | [Security Hub and Config](docs/AWS_SUPPLEMENT.md#security-hub-and-config) | [`security-hub.md`](docs/plan/runbooks/security-hub.md) | By hand, in the runbook | [`datalake.py`](aws/datalake.py), check `DL-11`; the commands of the runbook's §V |
| **CloudTrail** | [CloudTrail](docs/AWS_SUPPLEMENT.md#cloudtrail) | [`log-debugging.md`](docs/plan/runbooks/log-debugging.md), which log answers which question | Control Tower's organization trail | [`observability.py`](aws/observability.py) |
| **CloudWatch and Service Quotas** | [CloudWatch and Service Quotas](docs/AWS_SUPPLEMENT.md#cloudwatch-and-service-quotas) | `log-debugging.md`; Stage 12 | [`production/observability/`](terraform-live/production/observability/), [`sandbox/observability/`](terraform-live/sandbox/observability/) | `observability.py`, [`management-quotas.sh`](aws/cloudshell/management-quotas.sh) |
| **KMS** | No section of its own: an entry sits under the service that uses the key, and `--find 'kms' --body` lists them | [`kms-rotation.md`](docs/plan/runbooks/kms-rotation.md); [`GOVERNANCE.md`](docs/GOVERNANCE.md#encryption--one-data-cmk-per-account) | Module [`kms-key`](terraform-modules/kms-key/) | The commands of `kms-rotation.md` §V |

### Network and hosts

| Service | In the supplement | Explained and operated in | Configured by | Read with |
|---|---|---|---|---|
| **VPC, Route 53 and its Resolver**: peering, interface and gateway endpoints, private zones, DNS Firewall | [VPC and Route 53 Resolver](docs/AWS_SUPPLEMENT.md#vpc-and-route-53-resolver) | `docs/NETWORK.md`; D9, D38; Stages 3 and 6c | Modules [`vpc`](terraform-modules/vpc/), [`vpc-egress`](terraform-modules/vpc-egress/) | [`networking.py`](aws/networking.py), [`egress.py`](aws/egress.py), [`dns-allowlist.py`](aws/dns-allowlist.py), [`AZs.py`](aws/AZs.py) |
| **EC2**: hosts, Elastic IPs, a first boot, the declarative settings | [EC2](docs/AWS_SUPPLEMENT.md#ec2) | [`vpn.md`](docs/plan/runbooks/vpn.md) and [`gitlab.md`](docs/plan/runbooks/gitlab.md), the hosts | Module [`wireguard`](terraform-modules/wireguard/); [`production/proxy/`](terraform-live/production/proxy/), [`production/tooling/`](terraform-live/production/tooling/), [`production/runners/`](terraform-live/production/runners/) | [`declarative-ec2.py`](aws/declarative-ec2.py), [`eip-transfer.py`](aws/eip-transfer.py) |
| **Systems Manager**: Session Manager, Run Command, State Manager, Parameter Store | [Systems Manager](docs/AWS_SUPPLEMENT.md#systems-manager) | `vpn.md`, Part K | The hosts above | [`vpn.py`](aws/vpn.py), [`proxy.py`](aws/proxy.py) |
| **Clients and the egress proxy**: WireGuard, Squid, macOS, a proxy under an SDK, an editor or R | [Clients and the egress proxy](docs/AWS_SUPPLEMENT.md#clients-and-the-egress-proxy) | `vpn.md`; [`client-vpn-proxy-configuration.md`](docs/plan/runbooks/client-vpn-proxy-configuration.md); [`sg-proxy.md`](docs/plan/runbooks/sg-proxy.md), a SageMaker space behind the proxy; D4 | [`production/vpn/`](terraform-live/production/vpn/), `production/proxy/` | `vpn.py`, `proxy.py` |

### Storage, lake and warehouse

| Service | In the supplement | Explained and operated in | Configured by | Read with |
|---|---|---|---|---|
| **S3**: buckets, Block Public Access, Access Grants, S3 Vectors | [S3](docs/AWS_SUPPLEMENT.md#s3) | [`GOVERNANCE.md`](docs/GOVERNANCE.md#persistence--the-buckets); [`sandbox-lake.md`](docs/plan/runbooks/sandbox-lake.md) and [`s3-read-write/`](s3-read-write/README.md), Access Grants; [`SMUS.md`](docs/SMUS.md#s3--the-projects-own-storage-and-where-the-lake-is-not), a project's storage; Stage 16 | Module [`s3-bucket`](terraform-modules/s3-bucket/); [`sandbox/lake/`](terraform-live/sandbox/lake/README.md) | [`s3-persistence.py`](aws/s3-persistence.py), [`sandboxlake.py`](aws/sandboxlake.py), [`account-bpa.py`](aws/account-bpa.py), [`tf-backends.py`](aws/tf-backends.py) |
| **Glue**: the Data Catalog, crawlers, jobs, interactive sessions, federated catalogs | [Glue](docs/AWS_SUPPLEMENT.md#glue) | [`GOVERNANCE.md`](docs/GOVERNANCE.md#catalogs--the-glue-data-catalog-lake-formation-and-the-sagemaker-catalog); [`glue-dbt-lineage.md`](docs/plan/runbooks/glue-dbt-lineage.md), a Spark job; D27 | [`data-governance/data/`](terraform-live/data-governance/data/README.md); examples [`space-glue-job`](examples/space-glue-job/README.md), [`space-glue-interactive`](examples/space-glue-interactive/README.md) | [`datalake.py`](aws/datalake.py) |
| **Lake Formation**: registrations, LF-Tags, grants, cross-account shares | [Lake Formation](docs/AWS_SUPPLEMENT.md#lake-formation) | `docs/GOVERNANCE.md`, the model; the grant register of `docs/AWS_STATE.md`; Stage 5a; D13, D19, D22 | Producer `data-governance/data/`; consumer module [`consumer-data`](terraform-modules/consumer-data/README.md), called by [`production/data/`](terraform-live/production/data/README.md) and [`staging/data/`](terraform-live/staging/data/README.md) | `datalake.py`, [`deploytargets.py`](aws/deploytargets.py) |
| **Athena**: workgroups, Iceberg tables, Spark | [Athena](docs/AWS_SUPPLEMENT.md#athena) | `glue-dbt-lineage.md`, dbt on Athena; `redshift.md` §E, a warehouse table read from Athena | `production/data/`, `staging/data/`; example [`app-dbt`](examples/app-dbt/README.md) | `datalake.py`, `deploytargets.py` |
| **Redshift Serverless** | [Redshift Serverless](docs/AWS_SUPPLEMENT.md#redshift-serverless): [Namespace, workgroup and limits](docs/AWS_SUPPLEMENT.md#namespace-workgroup-and-limits), [SQL, users and privileges](docs/AWS_SUPPLEMENT.md#sql-users-and-privileges), [The Data API](docs/AWS_SUPPLEMENT.md#the-data-api), [Datashares through Lake Formation](docs/AWS_SUPPLEMENT.md#datashares-through-lake-formation), [Billing, metrics and the audit export](docs/AWS_SUPPLEMENT.md#billing-metrics-and-the-audit-export) | [`redshift.md`](docs/plan/runbooks/redshift.md), the whole subject; the Redshift grant register of `docs/AWS_STATE.md`; D40; Stages 5b, 6h and 21 | [`sandbox/warehouse/`](terraform-live/sandbox/warehouse/README.md), [`production/warehouse/`](terraform-live/production/warehouse/README.md), and the `warehouse-compute/` slice beside each | [`warehouse.py`](aws/warehouse.py) |

### SageMaker Unified Studio and what runs in it

| Service | In the supplement | Explained and operated in | Configured by | Read with |
|---|---|---|---|---|
| **DataZone and SageMaker Unified Studio**: the domain, blueprints, profiles, projects, the portal | [DataZone and SageMaker Unified Studio](docs/AWS_SUPPLEMENT.md#datazone-and-sagemaker-unified-studio): [Domain, account association, blueprints and profiles](docs/AWS_SUPPLEMENT.md#domain-account-association-blueprints-and-profiles), [Environments and projects](docs/AWS_SUPPLEMENT.md#environments-and-projects), [The managed policies of a project role](docs/AWS_SUPPLEMENT.md#the-managed-policies-of-a-project-role), [The portal](docs/AWS_SUPPLEMENT.md#the-portal) | `docs/SMUS.md`, the object model; D26; Stages 6a, 6d and 18 | [`data-governance/governance/`](terraform-live/data-governance/governance/); module [`sagemaker-prereqs`](terraform-modules/sagemaker-prereqs/), called by [`sandbox/sagemaker/`](terraform-live/sandbox/sagemaker/) | [`studio.py`](aws/studio.py) |
| **The SageMaker Catalog**: assets, data products, subscriptions, lineage | [Catalog, data sources and subscriptions](docs/AWS_SUPPLEMENT.md#catalog-data-sources-and-subscriptions) | [`catalog.md`](docs/plan/runbooks/catalog.md); `glue-dbt-lineage.md`, OpenLineage; D42 to D44; Stages 6f, 19, 20 and 21 | Examples [`app-etl`](examples/app-etl/README.md), `app-dbt` | [`catalog.py`](aws/catalog.py) |
| **A project's connections**: S3, Redshift | [Connections](docs/AWS_SUPPLEMENT.md#connections) | [`SMUS.md`](docs/SMUS.md#connections--how-a-project-reaches-something-terraform-owns); `redshift.md` §P; `sandbox-lake.md` | `sandbox/warehouse/`, `sandbox/lake/` | `warehouse.py`, `sandboxlake.py` |
| **SageMaker AI spaces, apps and custom images**: JupyterLab, the Code Editor, the remote IDE | [SageMaker AI spaces and images](docs/AWS_SUPPLEMENT.md#sagemaker-ai-spaces-and-images): [Custom images and their versions](docs/AWS_SUPPLEMENT.md#custom-images-and-their-versions), [Spaces and apps](docs/AWS_SUPPLEMENT.md#spaces-and-apps), [The Code Editor and the remote IDE](docs/AWS_SUPPLEMENT.md#the-code-editor-and-the-remote-ide) | [`dev-env.md`](docs/plan/runbooks/dev-env.md); [`remote-ide.md`](docs/plan/runbooks/remote-ide.md); `sg-proxy.md`; [`SMUS.md`](docs/SMUS.md#sagemaker-configuration) | [`sandbox/dev-env/`](terraform-live/sandbox/dev-env/); the image's recipe, [`gitlab/awsds/dev-env/`](gitlab/awsds/dev-env/README.md) | [`devenv.py`](aws/devenv.py), [`remote-ide.py`](aws/remote-ide.py) |
| **SageMaker AI jobs and models**: processing, training, pipelines, the registry, endpoints, MLflow | [SageMaker AI jobs and models](docs/AWS_SUPPLEMENT.md#sagemaker-ai-jobs-and-models) | [`sagemaker-ai-ml.md`](docs/plan/runbooks/sagemaker-ai-ml.md); [`SMUS-GRAPH-TOOLS.md`](docs/SMUS-GRAPH-TOOLS.md), Visual ETL, ML pipelines, workflows and MLflow compared; Stage 17 | [`sandbox/ml/`](terraform-live/sandbox/ml/); examples [`sandbox-ml`](examples/sandbox-ml/README.md), [`app-ml`](examples/app-ml/README.md) | [`sandbox-ml.py`](aws/sandbox-ml.py) |
| **MWAA**: Serverless workflows, their workers and operators | [MWAA](docs/AWS_SUPPLEMENT.md#mwaa): [MWAA Serverless: workflows and the API](docs/AWS_SUPPLEMENT.md#mwaa-serverless-workflows-and-the-api), [MWAA Serverless: workers, tasks and operators](docs/AWS_SUPPLEMENT.md#mwaa-serverless-workers-tasks-and-operators), [Provisioned MWAA](docs/AWS_SUPPLEMENT.md#provisioned-mwaa) | [`serverless-workflows.md`](docs/plan/runbooks/serverless-workflows.md); D7, D28; Stages 6i and 10 | [`sandbox/workflows/`](terraform-live/sandbox/workflows/); example [`sandbox-orchestration`](examples/sandbox-orchestration/README.md) | [`orchestration.py`](aws/orchestration.py), [`sandbox-orchestration.py`](aws/sandbox-orchestration.py) |
| **EventBridge, EventBridge Scheduler and Step Functions** | [EventBridge](docs/AWS_SUPPLEMENT.md#eventbridge) | [`sagemaker-application.md`](docs/plan/runbooks/sagemaker-application.md) §X; D41 | Module [`orchestration`](terraform-modules/orchestration/), called by [`production/chains/`](terraform-live/production/chains/) | `orchestration.py` |
| **The SMUS CI/CD CLI**, and a SageMaker application promoted across accounts | [The SMUS CI/CD CLI](docs/AWS_SUPPLEMENT.md#the-smus-cicd-cli) | `sagemaker-application.md`; [`promotion.md`](docs/plan/runbooks/promotion.md); [`SMUS.md`](docs/SMUS.md#the-cicd-tool-deploys-between-projects); D41; Stages 8 to 10, 18 and 19 | Examples `app-etl`, `app-dbt`, `app-ml`, [`app-genai`](examples/app-genai/README.md); [`deploy-application.py`](scripts/deploy-application.py) | [`cicd.py`](aws/cicd.py), `deploytargets.py` |
| **Bedrock**: inference profiles, retention modes, guardrails, knowledge bases, AgentCore | [Bedrock](docs/AWS_SUPPLEMENT.md#bedrock); inside a project, [The Bedrock IDE](docs/AWS_SUPPLEMENT.md#the-bedrock-ide) | [`claude-code-sagemaker.md`](docs/plan/runbooks/claude-code-sagemaker.md), a model called from a space; [`bedrock-generative-ai.md`](docs/plan/runbooks/bedrock-generative-ai.md), the Bedrock IDE; `sagemaker-ai-ml.md` §G; Stage 6e | [`sandbox/bedrock/`](terraform-live/sandbox/bedrock/), [`sandbox/model-access/`](terraform-live/sandbox/model-access/); example `app-genai` | [`bedrock.py`](aws/bedrock.py), [`bedrock-scope.py`](aws/bedrock-scope.py), [`bedrock-usage.py`](aws/bedrock-usage.py) |

### Supply chain and tooling

| Service | In the supplement | Explained and operated in | Configured by | Read with |
|---|---|---|---|---|
| **ECR and CodeArtifact** | [ECR](docs/AWS_SUPPLEMENT.md#ecr) | `gitlab.md` §M; D14; Stage 7 | [`production/registry/`](terraform-live/production/registry/); module [`ecr-repo`](terraform-modules/ecr-repo/) | [`supplychain.py`](aws/supplychain.py) |
| **GitLab on EC2**, its runners, the internal CA and the pipelines' gates | — | `gitlab.md`; [`ci-gates/`](ci-gates/README.md); [`gitlab/`](gitlab/README.md), the copies of the image projects, [`deploy-image`](gitlab/awsds/deploy-image/README.md) among them; D8, D36 | `production/tooling/`, `production/runners/`, [`production/pki/`](terraform-live/production/pki/) | `supplychain.py`, `cicd.py` |
| **Terraform**, the `aws` and `awscc` providers, checkov | [Terraform](docs/AWS_SUPPLEMENT.md#terraform): [Terraform core and its command line](docs/AWS_SUPPLEMENT.md#terraform-core-and-its-command-line), [The `aws` provider](docs/AWS_SUPPLEMENT.md#the-aws-provider), [The `awscc` provider and Cloud Control](docs/AWS_SUPPLEMENT.md#the-awscc-provider-and-cloud-control), [The gates around a plan](docs/AWS_SUPPLEMENT.md#the-gates-around-a-plan) | [`terraform-changes.md`](docs/plan/runbooks/terraform-changes.md); `conventions.md`; the two tree READMEs above; D3, D11 | Every slice | `tf-backends.py`, [`import-ids.py`](aws/import-ids.py) |
| **The AWS CLI** | [The AWS CLI](docs/AWS_SUPPLEMENT.md#the-aws-cli) | `aws/AWS-CLI.md`; `aws/INDEX.md`, which read answers which question; [`login.py`](aws/login.py), the sign-in | — | — |

## Subjects that cross services

| Subject | Where |
|---|---|
| A refused call, and which control refused it | A runbook's section on refusals by their wording: `redshift.md` [§F](docs/plan/runbooks/redshift.md#f-a-failure-by-its-wording), `sagemaker-ai-ml.md` [§F](docs/plan/runbooks/sagemaker-ai-ml.md#f-a-refusal-by-its-wording), `bedrock-generative-ai.md` [§F](docs/plan/runbooks/bedrock-generative-ai.md#f-a-refusal-by-its-wording), `glue-dbt-lineage.md` [§F](docs/plan/runbooks/glue-dbt-lineage.md#f-a-failure-by-its-symptom), `dev-env.md` [§F](docs/plan/runbooks/dev-env.md#f-failures-and-what-each-one-is), `remote-ide.md` [§F](docs/plan/runbooks/remote-ide.md#f-failures-and-what-each-one-is). For an organization policy, [How to read every outcome](docs/plan/runbooks/scp-battery.md#how-to-read-every-outcome) |
| Cross-account access: shares, RAM, role chains, resource policies | `integrations.md`; `docs/GOVERNANCE.md`; the Lake Formation and DataZone sections of the supplement |
| A VPC with no route to the internet: endpoints, private DNS, a proxy, `NO_PROXY` | `docs/NETWORK.md`; `sg-proxy.md`; D5, D38 |
| Data-leakage channels and the control on each | `threat-model.md`; the data perimeter in `architecture.md`; D6 |
| What a service bills, idle and per use | `docs/PRICING.md`; `cost-model.md`; §C of `redshift.md` and of `glue-dbt-lineage.md` |
| Which log answers a question | `log-debugging.md` |
| What a subject's records leave unmeasured | The closing section of its runbook: `redshift.md` [§Z](docs/plan/runbooks/redshift.md#z-what-is-unmeasured), `sagemaker-ai-ml.md` [§U](docs/plan/runbooks/sagemaker-ai-ml.md#u-what-is-unmeasured), `bedrock-generative-ai.md` [§U](docs/plan/runbooks/bedrock-generative-ai.md#u-what-is-unmeasured), `glue-dbt-lineage.md` [§U](docs/plan/runbooks/glue-dbt-lineage.md#u-what-is-unmeasured), `kms-rotation.md` [§U](docs/plan/runbooks/kms-rotation.md#u-what-is-unmeasured); `open-questions.md` |
| An acronym, a name AWS changed, the notation | `docs/GLOSSARY.md` |
| What a large institution would do where this lab compromised | [`institutional-delta.md`](docs/plan/institutional-delta.md) |
| Databricks on AWS, read from its documentation for a comparison with SageMaker Unified Studio and never run here | [`docs/DATABRICKS.md`](docs/DATABRICKS.md) |

## What the estate does not run

A service with no row under [Services](#services) was never exercised here, and the repository's
silence about it proves nothing. The absences below are decisions, and a reading about one of them is
a reading of the decision or of the refusal:

- **NAT gateways, a Transit Gateway, Resolver endpoints and IPv6 in a VPC**:
  [What is deliberately not there](docs/NETWORK.md#12-what-is-deliberately-not-there).
- **Provisioned MWAA, classic SageMaker notebook instances and Athena Spark sessions**: denied by
  organization policy, each statement a row of `POLICIES.md`.
- **GuardDuty, Macie and a public web tier**: planned by Stages 15, 11 and 13.
  `./scripts/kb.py S15 S11 S13` prints whether each has run, and [`guardduty.py`](aws/guardduty.py)
  and [`dlp.py`](aws/dlp.py) are the instruments written for the first two.
- **IAM users, access keys and OIDC federation for the pipelines**: principle 2 of
  `docs/GENERAL_PLAN.md`.
- **A shared filesystem, AWS Client VPN and RStudio**: D24, the alternative D4 documents, and the
  Posit licence `docs/PRICING.md` records.

## Answering from the records

1. **Cite the record and its date**: the id or the file, as in "`SUP-105`, measured 2026-08-19".
   Error text and identifiers are quoted verbatim. No tracked file carries an account id or an e-mail
   address, and an answer carries none.
2. **Keep the record's word for its evidence.** *Measured* is a call that was made and answered in
   this estate. *Read* is a vendor page, a trail, a service model or released code, and nothing here
   ran it. *Unmeasured* is a gap the record names.
3. **Separate the platform from the estate.** A refusal recorded here may come from one of the
   estate's own controls: an SCP, the RCP, a permissions boundary, an endpoint policy, a DNS Firewall
   rule, the proxy's allow-list. The record names the control, and the answer does too: an estate
   policy is never presented as AWS's default.
4. **Keep the bounds.** A reading holds for one Region, one organization and its date. Where an answer
   depends on current behaviour, give the date and say that AWS may have changed since;
   `upstream-releases.md` lists what was released after the plan read each service.
5. **Treat silence as silence.** A behaviour with no record was not measured here, whatever the
   neighbouring records suggest.
6. **When two records disagree, the later dated reading stands**, and the answer names both. A
   supplement entry is brought to its latest reading; a log entry is never rewritten.
7. **A lab compromise is not a pattern.** The estate is one operator under a small budget;
   `institutional-delta.md` records what an institution would do instead.

## Pointing another project's agent at this file

A project whose agent should consult this knowledge base carries a paragraph such as this one in its
own memory file, with the path of its clone:

```markdown
## AWS behaviour: the AWS-DataScience knowledge base

Before designing around a behaviour of an AWS service, and when an AWS error names no clear cause,
read `<clone of AWS-DataScience>/AGENTS.md` and follow it. It indexes, by service, what AWS was
measured to do in a real estate. The clone is read-only: run nothing in it beyond `scripts/kb.py`,
`grep` and file reads, and cite what you use by its id and its date.
```

## Files about the project, not about AWS

[`CLAUDE.md`](CLAUDE.md) holds the working rules, a routing map by task and the state of each stage.
[`README.md`](README.md) argues the account split and describes the repository's layout.
`docs/GENERAL_PLAN.md` holds the principles and the route through the stages, and
[`objectives.md`](docs/plan/objectives.md) the requirements they serve.
[`history.md`](docs/plan/history.md), [`waiting-on-the-user.md`](docs/plan/waiting-on-the-user.md),
[`docs/SESSIONS.md`](docs/SESSIONS.md) and [`schedule/`](schedule/README.md) record how the project
is run.

## Upkeep

This file states no fact about a service: a fact goes to the file that owns its kind, by the write map
in `docs/GENERAL_PLAN.md`, and this file gains a link. A row changes when a service gains or loses a
file that holds its knowledge, and when the supplement gains a section.
[`check-agents-index.py`](scripts/check-agents-index.py), in `make check`, is the mechanical half:
every link and anchor resolves, every section of the supplement and every Markdown file of the
knowledge base is reached, and the file stays under its size budget. Whether a row sends a reader to
the right file is the reading.
