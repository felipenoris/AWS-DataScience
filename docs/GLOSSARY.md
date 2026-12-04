# Glossary

Every acronym used in `docs/GENERAL_PLAN.md`, plus the notation the plan relies on and the IAM condition keys it
quotes without expanding. Grouped by area rather than alphabetically.

Where an expansion is historical and no longer used by AWS, it is marked as such — several AWS service names
are now officially just the acronym.

---

## Notation used by this project

| Symbol | Meaning |
|---|---|
| `[P]` | **Persistent** layer. Resources created once and never destroyed, because they cost nothing (or nearly nothing) at rest, or are too slow to rebuild. See `docs/plan/conventions.md` §5.1. |
| `[D]` | **Dormant** layer. Resources kept but powered off between sessions — stateful services where rebuilding is riskier than paying the idle cost. `make down` stops them; `make up` starts them. |
| `[E]` | **Ephemeral** layer. Resources destroyed at the end of every session: everything metered by the hour and rebuildable in minutes. |
| `Dnn` | Numbered key decisions. **One file each** in `docs/plan/decisions/`, with a one-line summary per decision in `docs/plan/decisions/INDEX.md`, the roster's owner. Referenced by ID from the stages that consume them. |
| **Sandbox / Staging / Production** | The three environment *roles*, each one AWS account — **except `Sandbox`, which is one account per business unit (D35)**, so the chain reads N Sandboxes → one Staging → one Production. N is 1 today. `Development` became `Staging` at [Stage 6b](plan/stages/stage-06b-development-becomes-staging.md) (2026-09-06). Sandbox is experimentation **and** where pipelines are engineered — the unit of work is a notebook, then a repository; Staging and Production are *deployment targets* that only a pipeline writes to. A pipeline definition leaves Sandbox as a repository, never as an account. See `README.md`, "Distinctions the layout is built on". |
| **Data Governance** | The account that owns the *state* of data: the governed lake, its catalog, Lake Formation and the classification scheme. No compute, no interactive sign-in; every environment reaches it through Lake Formation cross-account shares. |
| `INT-nn` | Numbered cross-account integrations that must be proven, each with a fallback: `docs/plan/integrations.md`. |
| `TM-nn` | Numbered entries of the data-leakage threat model's ledger: a residual with its state (controlled, accepted, open or pending), its evidence and its revision trigger. `docs/plan/threat-model.md`. |
| `SUP-nnn` | Numbered entries of the AWS supplement: a behaviour of an AWS service, of Terraform or of a tool run against the estate that its documentation does not state, with the measurement that showed it. `docs/AWS_SUPPLEMENT.md`. |
| `§` | A section of the plan as it was when it lived in one file. The numbers are kept **inside** the `docs/plan/` files as historical anchors (e.g. `docs/plan/architecture.md` §4.2 is the data perimeter), but the address of anything is its file plus its stable ID — `D26`, `INT-11`, `Stage 1c step 7`. |

---

## AWS Organizations, governance and identity

| Acronym | Expansion | What it means here |
|---|---|---|
| **OU** | Organizational Unit | A folder of AWS accounts inside an Organization. Policies attach to an OU or to an account — never to a tag. The account is the isolation boundary; the OU is the *policy* boundary (D23), and each OU here is named for the policy set it carries: `Security` (Log Archive + Audit — **foundational**, owned by Control Tower), `Identity` (the Identity account, in an OU of its own because Control Tower would not vend into a foundational OU), `Interactive` (the nested `Sandboxes` — interactive compute allowed), `Data` (Data Governance — no *user* compute; two named carve-outs, the DataZone control plane and the catalog-maintenance role, D26/D27), `Workloads` (Staging + Production — no interactive compute, no human control plane); and two that carry **no** policy set of their own — `Policy Test`, where a *candidate* SCP or RCP is attached and exercised against the disposable `Policy Canary` account before it reaches anything real (D29), and `Sandboxes`, which groups the per-business-unit `Sandbox` accounts (D35) and inherits `Interactive`'s set. **Nesting depth is therefore 2**, which matters to any code that enumerates OUs (D34). The industry calls `Policy Test` a *Policy Staging OU*, which sits confusingly next to the `Staging` **account** in the `Workloads` OU; this project uses `Policy Test` / `Policy Canary` so that the word `Staging` names exactly one thing. |
| **Policy Canary** | — | The disposable account (D29), alone in the `Policy Test` OU, deliberately empty: no VPC, no data, no Terraform slice, no state bucket. An SCP is a permission *ceiling* evaluated only when a principal makes a call, so an empty policy-staging OU tests nothing and the account inside it is what turns the OU into a test. It holds one thing, an administrator principal, since a deny exercised by a principal that lacked the permission anyway proves nothing about a ceiling. |
| **SCP** | Service Control Policy | A maximum-permission ceiling attached to an OU or account, evaluated on the **identity** side. It cannot grant anything; it only removes. Applies to *every* principal in the account including administrators — but **never to the Management account**, which is what makes the D16 break-glass path work. Used here to deny leaving the organization, deny creating IAM users, restrict regions, deny sharing snapshots and AMIs, and deny writes to S3 and ECR outside the organization, among others (`terraform-live/identity/org-policies/POLICIES.md` indexes every statement). *(Not CloudTrail: measured 2026-08-13, the trail is organization-level and lives in the Management account, which no SCP reaches — Stage 1c step 7.5.)* |
| **`awsds-scp-recovery`** | — | **Never built**: D30's role per governed account, exempt from every `Deny` this project writes, adopted and reverted on 2026-08-08. The recovery path is the Management account root (D16), a bad policy is caught before attachment by the `Policy Canary` battery (D29), and the rules it left still apply: an enumerated list in every ARN condition (`docs/plan/conventions.md`) and a condition repeated across policies generated rather than typed (D30). |
| **RCP** | Resource Control Policy | The mirror image of an SCP, evaluated on the **resource** side. Sets a maximum permission on resources (S3, STS, KMS, SQS, Secrets Manager) regardless of what any account-level policy allows. The piece that stops principals outside the organization touching your data. |
| **IAM** | Identity and Access Management | AWS's permission system: users, roles, policies. This project uses no IAM Users — humans get temporary credentials by assuming roles through SSO. |
| **SSO** | Single Sign-On | One login for many accounts. Here it means AWS IAM Identity Center (the service formerly called AWS SSO). |
| **Permission set** | — | An IAM Identity Center object, and **a factory for IAM roles rather than an alternative to one**: assigning it to a group on an account makes Identity Center provision a real role *in that account*, named `AWSReservedSSO_<Set>_<generated suffix>`, carrying the set's policies and its permissions boundary, and trusting the Identity Center SAML provider — never the person, who appears in its trust policy nowhere. Three consequences the plan leans on: one set assigned on N accounts is **N roles with N ARNs**, so grants are scoped by resource ARN and condition and never by "this account will not have that resource"; the **assumed-role ARN is the evidence** that a sign-in resolved the intended set, and the account ID is not; and the suffix is generated per account, so the ARN is never hard-coded — a bucket or key policy naming a human principal matches `AWSReservedSSO_<Set>_*`. The generated role is never edited by hand and never declared as `aws_iam_role`; Identity Center reconciles it back. **Reaches humans only** (see *execution role*). The seven are inventoried in `docs/ORGANIZATION.md` ("Permission Sets") and specified in Stage 1b step 3. |
| **Execution role** | — | The role an **AWS service** assumes to run code on a person's behalf: the SageMaker training or processing role, the Glue job role, a Lambda's role. **It has no permission set and cannot have one** — a permission set materialises only through an Identity Center *assignment*, whose principal must be a user or a group, and the role it generates trusts a SAML provider that no service principal can use. So an execution role is a plain `aws_iam_role` written in its own account's slice (`sandbox/sagemaker/`, `production/sagemaker/`), never in `identity/sso/`. Most of the DLP argument rests on this seam: notebook code runs as the execution role, *not* as the human's `AWSReservedSSO_*` role, so D13's constraint — the roles running notebooks hold no S3 on Lake Formation-registered prefixes — is a claim about this family, and the same sentence about a permission set would be notation. `iam:PassRole` is the bridge between the two families and the reason it is never granted unqualified. D26 handed authorship of the project execution roles to a blueprint (Lesson 11); the blueprint configuration has the service impose `awsds-<env>-project-boundary` on them (`INT-15`). |
| **IdP** | Identity Provider | The system that authenticates a person (Entra ID, Okta, or Identity Center itself). |
| **SAML** | Security Assertion Markup Language | The XML-based protocol that lets an external IdP authenticate a user into an application. Used to log into GitLab with Identity Center credentials. |
| **SCIM** | System for Cross-domain Identity Management | The protocol that *provisions and deprovisions* users and groups from an IdP, as opposed to merely authenticating them. Named in `docs/plan/institutional-delta.md` as what an institution adds on top of SAML. |
| **OIDC** | OpenID Connect | An identity layer over OAuth 2.0. In CI/CD it lets a pipeline job prove who it is to AWS with a short-lived token instead of a stored access key. Blocked in this project's GitLab because validating the token requires AWS to reach the issuer over the public internet (D8, D14). |
| **JWKS** | JSON Web Key Set | The public keys an OIDC issuer publishes so a verifier can validate its tokens. AWS fetches this over the public internet, which is why a VPN-only GitLab cannot use OIDC federation. |
| **MFA** | Multi-Factor Authentication | A second proof of identity beyond the password. Mandatory on every user here, and on the break-glass path (D16). |
| **AFT** | Account Factory for Terraform | AWS's tooling for provisioning Control Tower accounts from code. Not used: this handful of accounts, created once by hand, does not repay the setup (`docs/plan/institutional-delta.md`). |
| **SRA** | (AWS) Security Reference Architecture | AWS's published reference for how to lay out security services across a multi-account organization. |

## Networking

| Acronym | Expansion | What it means here |
|---|---|---|
| **VPC** | Virtual Private Cloud | A private, isolated network inside an AWS account. The estate's VPCs do not overlap, so they can be peered; `docs/NETWORK.md` lists them. |
| **Egress design A / B** | — | The two egress designs D5 compared for the SageMaker compute: (A) NAT plus an allow-list, (B) no internet. D38 withdrew the comparison on 2026-09-05: every spoke has design B's shape, no default route, and reaches the internet only by addressing the proxy (`docs/plan/architecture.md` §4.3). |
| **Monitored profile** / **split-tunnel profile** | — | The two client `.conf` shapes of `objectives.md`'s VPN bullet. **Monitored**: `AllowedIPs = 0.0.0.0/0, ::/0` — the laptop's whole traffic enters the tunnel, the host refuses anything bound for the internet, and the proxy is the only way out, logged; the institution's profile. **Split-tunnel**: `AllowedIPs` lists the private ranges — the tunnel carries the private address space, the laptop's internet leaves through its own uplink, unmonitored; the lab's profile for building the plan. Same device, same key, one line apart; the cloud cannot tell them apart, and no AWS call needs the proxy under either, since no permission set tests the caller's network (D39). A profile is **not** the proxy plane's `mode = open` (`vpn.md` §C5a), which is why neither is called *open*. `runbooks/vpn.md` §C7. |
| **AZ** | Availability Zone | A physically separate datacenter within a region. AZ *names* (`us-west-2a`) are per-account labels and can point at different physical AZs in different accounts; the AZ *ID* (`usw2-az1`) is the stable identifier. The distinction has a bill attached, so **this project anchors subnets on the ID** (`docs/plan/architecture.md` §4.1). The current mapping: `./aws/AZs.py`. |
| **CIDR** | Classless Inter-Domain Routing | The `10.20.0.0/16` notation for an address range. |
| **IGW** | Internet Gateway | The VPC component that allows traffic to and from the public internet. |
| **NAT** | Network Address Translation | Rewriting source addresses so many private hosts share one public address. A **NAT Gateway** lets private subnets reach the internet without being reachable from it, and bills by the hour; the estate has none since Stage 6c (D38). |
| **NACL** | Network Access Control List | A stateless packet filter at the subnet level, below security groups. |
| **SG** | Security Group | A stateful firewall attached to a resource. Can reference *another security group* as its source, which is how this project avoids hardcoding addresses. |
| **EIP** | Elastic IP | A public IPv4 address you own rather than one assigned at boot. Billed hourly whether attached or not. Kept in the `[P]` layer so the VPN endpoint address survives a rebuild. |
| **IP / IPv4** | Internet Protocol (version 4) | — |
| **TCP / UDP** | Transmission Control Protocol / User Datagram Protocol | WireGuard uses UDP/51820; NFS uses TCP/2049. |
| **DNS** | Domain Name System | Name-to-address resolution. **Split-horizon DNS** — the same name resolving to a public address from outside and a private one from inside — was D15's original mechanism and is not used: internal endpoints are named in private hosted zones only, and public DNS waits on Stage 13. |
| **TLS** | Transport Layer Security | The encryption under HTTPS. |
| **HTTP / HTTPS** | HyperText Transfer Protocol (Secure) | — |
| **SSH** | Secure Shell | Remote shell access. Deliberately not exposed here: shell access goes through SSM Session Manager instead of port 22. |
| **ALB** | Application Load Balancer | An HTTP-aware load balancer. Cannot be stopped — only created or destroyed. The estate as built has none (`docs/PRICING.md`). |
| **LCU** | Load Balancer Capacity Unit | The usage-based half of an ALB's bill, on top of its hourly charge. |
| **WAN** | Wide Area Network | In "Cloud WAN", AWS's managed multi-region network fabric (`docs/plan/institutional-delta.md`). |
| **IPAM** | IP Address Manager | AWS's service for allocating CIDR ranges across an organization so they do not collide (`docs/plan/institutional-delta.md`). |
| **VPN** | Virtual Private Network | The encrypted tunnel that is the only human entry point to the private network. WireGuard here (D4). |

## Storage, data and analytics

| Acronym | Expansion | What it means here |
|---|---|---|
| **S3** | Simple Storage Service | Object storage. The source of truth for all data in this project. |
| **EBS** | Elastic Block Store | Network-attached block storage for EC2 instances. Billed even while the instance is stopped — the idle cost of the `[D]` layer. |
| **EFS** | Elastic File System | Managed NFS. Left the design with the NFS requirement (withdrawn 2026-08-17, D24 with it); survives as a no-RCP resource type (`docs/plan/architecture.md` §4.2) and as the home filesystem a Studio domain retains. |
| **FSx** | (Amazon FSx) | A family of managed file systems. FSx for Lustre is named in `docs/plan/institutional-delta.md` as what an institution uses for training throughput. |
| **NFS / NFSv4** | Network File System (version 4) | The protocol for mounting a remote filesystem as if it were local. |
| **IA** | Infrequent Access | A cheaper storage class for data that is rarely read. S3 and EFS both have one. |
| **POSIX** | Portable Operating System Interface | The Unix filesystem semantics — including numeric **UID**/**GID** (user/group identifiers), which have no connection to SSO identities. The gap that made D24's shared filesystem unauditable, before the NFS requirement was withdrawn (2026-08-17). |
| **CMK** | Customer Managed Key | A KMS key you create and control, rather than an AWS-managed one. ~USD 1/month each. |
| **SSE** | Server-Side Encryption | Encryption applied by the storage service. `SSE-KMS` means encrypted with a KMS key. |
| **KMS** | Key Management Service | AWS's key store. Charges per key **and per request** — which is why S3 Bucket Keys matter (`docs/plan/cost-model.md`). |
| **ETL** | Extract, Transform, Load | The classic data pipeline shape. The sample application is `app-etl` (`docs/plan/conventions.md`, "Application repository layout"). |
| **LF** | Lake Formation | AWS's permission layer over the Glue Data Catalog. **LF-Tags** are the labels its grants are expressed against, allowing "grant on everything tagged `restricted`" instead of table-by-table. |
| **DLP** | Data Loss Prevention | Preventing sensitive data from leaving. In this project it is four problems, each with its own control, rather than one product (D6). |
| **EMR** | (originally Elastic MapReduce) | AWS's managed Hadoop/Spark service. Now officially just "Amazon EMR". Relevant here only as one of the Lake Formation-aware engines. |
| **RDS** | Relational Database Service | Managed relational databases. Only appears in the Stage 13 experiment. |
| **OPTIMIZE / VACUUM** | — | Iceberg table maintenance operations: `OPTIMIZE` compacts small files, `VACUUM` expires old snapshots. Jargon rather than acronyms, and it decides whether a table degrades quietly. |

## Compute and containers

| Acronym | Expansion | What it means here |
|---|---|---|
| **EC2** | Elastic Compute Cloud | Virtual machines. Used for WireGuard, the proxy, GitLab and the CI runners. |
| **Buildbox** | — | **Retired**: the `[E]` instance that built the first `dev-env` images by hand from Stage 6a step 5.0, `sandbox/buildbox/` and from 6c step 5.8 `production/buildbox/`, replaced by the build runner (`production/runners/`) at Stage 7 step 6.5. |
| **ECS** | Elastic Container Service | AWS's container orchestrator. |
| **ECR** | Elastic Container Registry | AWS's private Docker registry. **Pull-through cache** makes it mirror a public registry on demand. |
| **AMI** | Amazon Machine Image | The disk image an EC2 instance boots from. Region-scoped, which is why the plan resolves them through SSM parameters rather than pasting IDs. |
| **ARM** | (the instruction set architecture) | The CPU family AWS Graviton implements. `t4g` instances are ARM and roughly 20% cheaper than their x86 equivalents for the same memory. |
| **GPU** | Graphics Processing Unit | The expensive kind of instance. `sagemaker:InstanceTypes` conditions exist to stop one being started by accident. |
| **IMDSv2** | Instance Metadata Service version 2 | The session-authenticated version of the endpoint an EC2 instance uses to fetch its own credentials. Enforcing it org-wide closes a well-known credential-theft path. |
| **BYOI** | Bring Your Own Image | Running a custom container image in SageMaker Studio instead of an AWS-provided one. |
| **CE** | Community Edition | The free, self-hostable edition of GitLab. Some features named in the plan (SAML group sync) are Premium-only. |
| **LFS** | Large File Storage | The Git extension for versioning large binaries outside the repository proper. |

## CI/CD, MLOps and operations

| Acronym | Expansion | What it means here |
|---|---|---|
| **CI / CD** | Continuous Integration / Continuous Delivery | Automated build-and-test, and automated deployment. This project builds three kinds of pipeline (Stage 8). |
| **MLOps** | Machine Learning Operations | The practice of getting models from a notebook into production reliably. AWS's multi-account MLOps references are what D17's and D20's account placement follow; the three used are linked and summarised in `README.md`. |
| **Deployment target** | — | An account the application reaches only through the pipeline — Staging and Production here. The load-bearing term in the AWS references: a deployment target has no IDE, no interactive compute, and no human with control-plane permissions. Here the infrastructure user applies each target's slices from the laptop, the pipeline applying none since 2026-11-17 (Stage 19 item 31), and the CI/CD CLI deploys the application into each target's deployment project. |
| **Promotion** | — | Moving a versioned artifact from one environment to the next through the pipeline, with a gate in between. In this project the chain is Sandbox → Staging → Production (no `Development` account since 2026-09-06), and the four artifacts that travel are listed in D17. |
| **Graduation** | — | The step *before* promotion: notebook logic from Sandbox is rewritten into a repository, reviewed and committed (D21). It is git rather than a pipeline: the rewrite is the quality gate, and there is deliberately no automated path that lifts a notebook out of Sandbox. |
| **Producer path** | — | The Lake Formation governed-write grant held by Production's job execution role (D22): production ETL writing curated tables into the Data Governance lake, cross-account, through LF-aware engines. The only way governed data is ever written. |
| **Ingestion drop-box** | — | A dated S3 prefix in the Data Governance account that the Interactive-OU roles may `PutObject` into and nothing else — no read, no list, no delete: a letterbox, not a shared folder (D18). The pickup runs in Production on the producer path (D25), which stops it becoming the general-purpose exchange bucket between accounts that the plan refuses to build. |
| **MWAA** | Managed Workflows for Apache Airflow | AWS's hosted Airflow, named in `CLAUDE.md`. The classic form charges an **environment fee per hour of existence** whether or not a DAG runs (~USD 212/month for `mw1.micro`, ~USD 358/month for `mw1.small` in `us-west-2`); **MWAA Serverless** (November 2025) charges per task-hour instead — YAML workflow definitions, one IAM role per workflow, no Airflow UI. D7 makes MWAA Serverless the only orchestrator, and `DenyProvisionedMwaa` at the organization root denies the classic form. The CI/CD CLI creates each workflow in a target's deployment project, outside Terraform's state, since release F (2026-11-16); the Terraform path, `awscc_mwaaserverless_workflow` (D28), is retired (`INT-14`). The native EventBridge Scheduler + Step Functions stack (alternative **B**) is built as the chain layer above the workflows, never as their replacement (D41). |
| **Unified Studio** | SageMaker Unified Studio | The AWS-consolidated development portal: one **DataZone V2 domain** with projects, blueprints and SageMaker Catalog on top of Glue + Lake Formation. Adopted by D26 — one domain registered in **Data Governance** (a registry, not a runtime), project blueprints provisioning compute into Sandbox; Staging and Production, associated since 2026-11-11, each hold a deployment project with no space (Stage 19 decision 6 (b)). In Terraform **written directly, not through the `aws-ia` module** (Stage 6 verification (ii); the reasoning is `docs/plan/conventions.md` §6): domain + IAM through `aws`, project profiles through `awscc`, and blueprint configurations through `awscc` **in the member account**. An `aws_datazone_domain` without `domain_version = "V2"` is plain DataZone, **not** Unified Studio — the default is V1. |
| **Blueprint** | Environment blueprint (DataZone) | The template a Unified Studio project profile composes to provision real resources into an associated account. Which blueprints this plan enables, and in which of the user's three categories, is Stage 6 decisions 4-5, listed in [`docs/SMUS.md`](SMUS.md). Note the names: the Glue/Athena surface is `LakeHouseDatabase` (API `DataLake`), while `LakehouseCatalog` is Redshift-Managed-Storage-backed and is not enabled. The cost of Unified Studio is what blueprints provision, not the domain. |
| **Session group** | — | DataZone's `IAM_ROLE_SESSION_GROUP` group profile: the principal every session of one IAM role belongs to, the role's ARN resolving as a group to it and as a user to one session's profile. DataZone creates it at the role's first read of a project, `GetProject`, and not at a list call (`SUP-159`), so a membership or a grant naming it by profile id follows that read (Stage 18 2.7 and 4.3; `lessons.md`, "An IAM role in a DataZone domain is two principals"). Sandbox's `InfrastructureAccess` belongs to the model governance project this way (Stage 17 decision 13). |
| **Deployment Manager** | — | The SSO persona that approves promotion of an artifact along Staging → Production, and the time-boxed elevated role `awsds-prod-debug` used to debug a failed production job. Acts in GitLab, in a group named `deployment-managers` **there**; the directory group is `sso-group-deployment-managers`; holds `DeploymentManagerAccess` — diagnosis, not reading (D31) — on Sandbox, Staging and Production, and is **absent from Data Governance**. Cannot grant access to data. |
| **Governance Manager** | — | The SSO persona that approves data subscriptions and every other access to data, and owns the classification scheme and LF-Tag assignments. Domain owner of the Unified Studio domain; group `sso-group-governance-managers`; present **only** in Data Governance. Sees the catalog, not the rows — an approver who can already read everything is not exercising a control. |
| **CodeConnections** | AWS CodeConnections | The service that attaches an external git repository (GitHub, GitLab, self-managed GitLab via a **host**) to AWS services — the path by which a Unified Studio project uses the self-hosted GitLab (`INT-13`, the one integration with no convenience-preserving fallback). |
| **DR** | Disaster Recovery | Restoring after something is destroyed, as opposed to routine operation. |
| **RTO / RPO** | Recovery Time / Recovery Point Objective | How long recovery may take, and how much data may be lost. Stage 12 requires stating both as numbers rather than assuming them. |
| **FinOps** | Financial Operations | Treating cloud cost as an engineering concern with owners and feedback loops. |
| **SigV4** | Signature Version 4 | AWS's request-signing algorithm. Relevant because signing a presigned URL is a purely **local** SigV4 operation — it makes no API call and therefore appears nowhere in CloudTrail (Stage 11). |
| **PyPI** | Python Package Index | The public Python package repository. |
| **CRAN** | Comprehensive R Archive Network | The public R package repository. Not supported by CodeArtifact, which is one of the constraints shaping egress design B (`docs/plan/architecture.md` §4.3). |
| **UI** | User Interface | — |
| **OS** | Operating System | — |
| **HR** | Human Resources | Only in `docs/plan/institutional-delta.md`, describing group membership driven by an HR system. |

## AWS services referred to by acronym

| Acronym | Expansion |
|---|---|
| **ACM** | AWS Certificate Manager — issues and renews TLS certificates. Cannot *issue* for a private-only domain, which is what D15 turns on; it can **import** one issued elsewhere, free. Imported certificates are **not** renewed automatically. |
| **CA** | Certificate Authority. Two of them here: the project's own **internal CA** (D15 phase 1 — free, its root distributed to the laptop, the `dev-env` image and the runners), and **AWS Private CA**, the ~USD 400/month managed alternative D15 rules out. |
| **CT** | Certificate Transparency — the public append-only logs every publicly trusted certificate is published to. D15 does *not* issue public certificates for internal names, because doing so would publish the internal name inventory. |
| **RAM** | AWS **Resource Access Manager** — the service that shares resources across accounts, never random-access memory. Lake Formation cross-account sharing runs on it. |
| **RPU** | **Redshift Processing Unit** — the unit Redshift Serverless measures and bills capacity in. One RPU is 16 GB of memory. The `base_capacity` floor is **4** (then units of 8 from 8 upward, so nothing sits between 4 and 8), and it bills **per second of query time with a 60-second minimum**, nothing at rest: 0.36 USD/RPU-hour in `us-west-2`, so 4 RPUs is 1.44 USD for every hour a query runs ([D40](plan/decisions/D40-redshift-warehouse.md), `docs/PRICING.md` §5). Not to be confused with a **DPU** (Glue's unit, billed per DPU-hour for the duration of a job). |
| **RMS** | **Redshift Managed Storage** — where a Redshift Serverless namespace keeps its data, billed per GB-month separately from compute (0.024 USD/GB-month in `us-west-2`). It is the reason a namespace is `[P]`: the compute stops billing when queries stop, the storage does not, and it holds state a teardown would destroy. |
| **SNS** | Simple Notification Service — the fan-out for alerts. |
| **SQS** | Simple Queue Service — appears only in the list of services RCPs can constrain. |
| **SSM** | AWS Systems Manager — used here for Session Manager (shell access without SSH) and for public parameters (AMI lookup). |
| **STS** | Security Token Service — issues the temporary credentials behind every `AssumeRole`. |
| **WAF** | Web Application Firewall — only in the Stage 13 public web tier. |

## IAM condition keys and policy elements quoted in the plan

Not acronyms, but the densest jargon in the plan, and they carry most of its meaning.

| Key | What it tests |
|---|---|
| `aws:PrincipalOrgID` | Is the caller part of *my* organization? The trusted-identities axis of the data perimeter (`docs/plan/architecture.md` §4.2). |
| `aws:ResourceOrgID` | Is the resource being touched part of *my* organization? The trusted-resources axis — this is what stops a notebook copying data to a personal S3 bucket. |
| `aws:SourceVpc` / `aws:SourceVpce` | Did the request arrive through my VPC, or through a specific VPC endpoint? The trusted-networks axis. A request from a laptop, even over the VPN, may carry a *different* account's endpoint ID (`INT-05`, `INT-06`). |
| `aws:SourceIp` | The caller's public source address. No permission set and no lake bucket policy tests it (D39, `INV-19`); `./aws/vpn.py` `VP-7` and `./aws/datalake.py` `DL-2` fail if one does. |
| `aws:ViaAWSService` | Is an AWS service making this call on the user's behalf, rather than the user directly? Without this carve-out, a perimeter that looks correct blocks Athena reading S3 under Lake Formation — the exact path D13 forces all tabular reads through. |
| `aws:PrincipalIsAWSService` | The same idea from the resource side: the caller is a service principal, not a person. |
| `aws:RequestTag` / `aws:TagKeys` | The tags being applied by *this* request. The forcing function for mandatory tags: tag *policies* only constrain tagging operations, and cannot require a resource to be created with tags at all. |
| `iam:PassRole` / `iam:PassedToService` | Handing a role to a service so it can act under it. Unqualified `PassRole` plus a job-creating API is a privilege-escalation path: it lets a user run code under any role they may pass. Always scoped by service and by resource ARN here. |
| `IAMAllowedPrincipals` | A Lake Formation backwards-compatibility setting that makes the catalog fall back to plain IAM. If it is left in place, Lake Formation grants restrict nothing — which is why every stage that creates a catalog verifies the grant rather than trusting it. **Two properties, measured 2026-08-18**: it is a `Create*DefaultPermissions` **default**, so it acts when an object is *created* and clearing it later never reaches what already exists; and it **cannot be written empty in Terraform** — the blocks are Computed and `= []` is refused — so the clearing is applied, then read back (Lesson 27, Recipe D). |
| **Data lake administrator** | A Lake Formation principal named in an account's `DataLakeSettings`. Two things depend on it that are easy to attribute elsewhere: **a resource shared into an account is invisible there until the account has one** (its RAM holds the share, its catalog is empty — the two look identical to "the share failed"), and **only an administrator can pass a cross-account grant on** to a local principal, which is why every cross-account grant here carries the grantable option. In this project the administrator is `InfrastructureAccess`, joined in Sandbox, Staging and Production by the SMUS provisioning and manage-access roles, which a `Tooling` environment seats with `PutDataLakeSettings`, a replace of the whole settings (6d 6.1 (xiv), read 2026-09-18; Stage 18 3.3, 2026-10-19); the [Governance Manager] holds specific grants instead (Stage 5a decision 5). |
| **Resource link** | A Lake Formation object that makes a database shared *from another account* addressable locally: a **local Glue database** whose target is the owner's. Two properties, both measured at Stage 5a pass 4. **It needs its own permission**: `DESCRIBE` on the link is what makes it visible, and a principal holding every permission on the *target* while holding nothing on the link sees **no database at all**, so a re-grant is always a pair. **It is a catalog object created locally**, and it is the first thing a consumer account creates: if that account's `Create*DefaultPermissions` still name `IAMAllowedPrincipals` when the link is created, the link is born deferring to plain IAM and clearing them later does not reach it ([Lesson 27](plan/lessons.md)). |
| **Permissions boundary** | A policy that caps what a role can ever be granted, independently of the policies attached to it. Required on every role a non-administrator can create or influence. |
| **Hybrid access mode** | A Lake Formation mode allowing a location to be governed by both Lake Formation and plain IAM at once. The documented exception path for D13, never the default. |
| **ARN** | Amazon Resource Name — the globally unique identifier of any AWS resource, e.g. `arn:aws:s3:::bucket/key`. |

## Units

| Symbol | Meaning |
|---|---|
| **USD** | United States dollar. All costs in the plan are USD, in `us-west-2`. Prices are measured, never estimated (`docs/PRICING.md`, Lesson 6); the projection is `docs/plan/cost-model.md`. |
| **GB** | Gigabyte. |
| **USD/h**, **USD/month** | The two figures the cost model always separates: the hourly burn while the lab is up, and the floor paid even when it is shut down (`docs/plan/cost-model.md`). |
| **Passive burn**, **active burn** | The two totals `make status` prints: USD per hour billed while a resource is up, used or not, and the rates billed only by use, each in its unit (USD per warehouse query-hour, per GB an interface endpoint processes). A rate's unit decides its class, in `UNIT_CLASS` of `scripts/tfhygiene/layers.py`. |
