# Target architecture, region portability, perimeter and egress

What the environment looks like, and the cross-cutting design pieces that shape every stage: region
portability, the data perimeter and egress. Section numbers are anchors other files cite.

---

## 3. Target architecture (summary)

Layers per `docs/plan/conventions.md` §5.1: `[P]` persistent (free at rest), `[D]` dormant (stopped
between sessions), `[E]` ephemeral (destroyed between sessions).

```
AWS Organization (Management account - console only)                        [P]
│
├── OU Security              <- foundational: Control Tower owns this OU and
│   │                           will not accept an account it did not create
│   ├── Log Archive account  (created by Control Tower, S3 Object Lock)     [P]
│   └── Audit account        (created by Control Tower) <- security guardian [P]
│                               GuardDuty / Security Hub / Macie / Analyzer
│
├── OU Identity              <- its own OU: Control Tower refused the vend
│   │                           into Security (D23). Inherits none of
│   │                           Security's foundational guardrails, so its
│   │                           policy set is attached, not inherited
│   └── Identity account     <- Identity Center delegated administration    [P]
│
├── OU Policy Test           <- no policy set of its own: this is where a
│   │                           candidate SCP/RCP is attached and exercised
│   │                           before it reaches anything real (D29)
│   └── Policy Canary account <- deliberately empty: no VPC, no data, no
│                                Terraform slice, no state bucket. Holds one
│                                thing: an admin principal, because an SCP
│                                tested by a restricted principal measures
│                                the identity policy instead                 [P]
│
├── OU Interactive           <- a narrow set (POLICIES.md): the classic
│   │                           notebook instance, Athena's Spark sessions,
│   │                           Bedrock outside the scoped models and
│   │                           Regions, AgentCore's built-in tools. Every
│   │                           other interactive surface is allowed because
│   │                           nothing denies it; DataScientistAccess, an
│   │                           identity policy, holds infrastructure change
│   │                           off the data scientist (D23)
│   ├── OU Sandboxes         <- groups the one class of account that
│   │   │                       multiplies. No policy set of its own: the
│   │   │                       Interactive set above inherits into it, which
│   │   │                       is what makes a new unit governed on arrival
│   │   └── Sandbox account  <- experimentation: the unit of work is a notebook.
│   │       │                   One per business unit (D35) - the only account
│   │       │                   in this tree that multiplies; N is 1 today, and
│   │       │                   no stage vends a second unit. Everything
│   │       │                   else is structural
│   │       ├── VPC, subnets, IGW, security groups, private DNS zone        [P]
│   │       ├── blueprint target (D26): the experimentation project's
│   │       │     environments are provisioned here by the domain in
│   │       │     Data Governance (SageMaker AI apps VPC-only,
│   │       │     restricted egress). Slice is [P]; running apps are      [P/E]
│   │       ├── derived zone = the SMUS project path (D19):                 [P]
│   │       │     awsds-sandbox-smus-projects/<domain>/<project>/<scope>/,
│   │       │     project CMK (D31's carrier); data CMK = the sandbox lake's
│   │       └── interface VPC endpoints - no NAT, no default route (D38):
│   │             the internet is Production's proxy, over the peering    [E]
│
├── OU Data                  <- one SCP set: no user compute (two named
│   │                           exceptions); data cannot be deleted, only
│   │                           governed (D22, D23, D26, D27)
│   └── Data Governance account <- the ownership axis: owns the state of
│       │                          data and its governance. Nobody signs in
│       ├── S3 raw/curated (Iceberg) - the only copy of governed data       [P]
│       ├── Glue Data Catalog + Lake Formation (LF-Tags, D13 registration)  [P]
│       ├── SageMaker unified domain (DataZone V2) + project profiles,
│       │     blueprints (`Tooling` + the enabled set - docs/SMUS.md), account
│       │     associations, SageMaker Catalog            <- D26            [P]
│       │     A registry, not a runtime: blueprints provision compute
│       │     into the Sandbox accounts and a deployment project each
│       │     into Staging and Production; no project environment in
│       │     this account (6f step 11.12)
│       ├── Glue Crawlers (raw + drop-box) under the maintenance role,
│       │     event-driven; Iceberg optimizers           <- D27            [P] cfg
│       ├── ingestion drop-box prefix (PutObject-only, dated, D18)          [P]
│       └── LF cross-account shares -> Sandbox (read), Staging (read),
│           Production (read + governed write: the producer path)           [P]
│
└── OU Workloads             <- one SCP set for both: no interactive compute,
    │                           no human control plane (D20)
    ├── Staging account      <- deployment target; integration tests land here
    │   ├── VPC (same module, own CIDR; peered to VPC-Networking)           [P]
    │   ├── S3 + Glue Catalog (Iceberg) - its own tables, created by the
    │   │     release's runs; the governed lake read in place, read-only    [P]
    │   ├── SageMaker job execution roles (no Model Registry of its own)    [P]
    │   ├── deploy-staging: a deployment project, spaces off; the CI/CD
    │   │     CLI deploys each release into it (D26)                        [P]
    │   ├── chains/: a state machine and a schedule per chain (D41)        [P]
    │   └── interface VPC endpoints, no NAT (only during a promotion run;
    │         destroyed by the user's make down, Stage 8 decision 27)       [E]
    │
    └── Production account   <- no human runs code here and no space runs
        │                       (D17); also the network platform (D38)
        ├── VPC-SharedServices (10.30/16): GitLab and the build, deploy and
        │     test runners; the awsds.internal apex zone; peering accepter  [P]
        ├── VPC-Networking (10.31/16): the only internet gateway that
        │     serves a host (NETWORK.md §4), the peering accepter for
        │     every spoke, the WireGuard Elastic IP                         [P]
        │     ├── WireGuard EC2 <- the only way into the private network    [D]
        │     └── Squid EC2     <- the single egress, an explicit proxy     [D]
        ├── VPC-Workloads (10.32/16): the production runtime, no IGW route  [P]
        ├── ECR (dev-env images, application images)          <- D14        [P]
        ├── CodeArtifact (package proxy: PyPI, Cargo; no consumer,
        │     Stage 7 decision 6)                             <- D14        [P]
        ├── deploy-production: a deployment project, spaces off; the CI/CD
        │     CLI deploys each release into it (D26)                        [P]
        ├── SageMaker Model Registry + job execution roles    <- D17        [P]
        │     └── training/processing jobs, endpoints (pipeline-submitted)  [E]
        │         reading and writing the lake through the LF share (D22)
        ├── GitLab (EC2, private) + GitLab Pages, TLS on its own nginx
        │     (Stage 7 decision 1)                            <- D14        [D]
        ├── GitLab Runners                                    <- D14        [E]
        ├── interface VPC endpoints per VPC - no NAT anywhere (D38)         [E]
        ├── orchestration: MWAA Serverless, chains above it (D7, D41)       [P]
        └── (Stage 13) public web tier -> private backend                   [E]
```

**The axes (D22, D23, D26).** The OU axis is *lifecycle*: how mature and how protected the compute in an
account is (Interactive → Workloads). The Data OU sits on the other axis, *ownership*: the lake outlives
every application that reads it, so it lives in an account whose policy set is about retention and
governance, not deployment. Environments hold **compute**; the Data Governance account holds **state and
governance**, which since D26 includes the SageMaker unified domain — a registry of projects and data
products, and therefore an ownership-axis resource. The platform accounts sit on neither axis —
Management, Log Archive, Audit, Identity and D29's `Policy Canary`: they serve every account and belong to
no environment. `Policy Canary` is the only platform account that is **disposable** rather than permanent,
and disposability is a cardinality property that cuts across the axes (D35) rather than an axis of its
own. An account off the lifecycle axis is not "a production account": Identity and Data Governance are
nonetheless high blast radius, because sensitive and production are different properties
(`docs/ORGANIZATION.md` classifies each account). Every environment reaches the same single copy of the
data through a Lake Formation cross-account share, `objectives.md`'s "Use AWS Lake Formation to share data
cross-account" taken to its conclusion: the share is the default read path, not an exception.

**Why the tooling sits in Production (D14).** GitLab, its runners, ECR and CodeArtifact are the supply
chain: whoever controls them controls what runs in Production. They must not live in the account where the
`sso-group-data-scientists` group has broad permissions. The human path to GitLab is laptop → WireGuard in
`VPC-Networking` → peering → GitLab in `VPC-SharedServices`.

This refines "only Terraform and CI/CD touch Production": nobody changes Production *infrastructure* by
hand, but humans do *use* a service hosted there (GitLab, over the VPN). The boundary is the control
plane, not the account.

**How a human reaches each account.** The WireGuard host lives in Production's `VPC-Networking`. On the
**monitored** profile it is a **full tunnel** (Stage 4 step 5), so all the laptop's traffic enters it and
leaves the estate only through the proxy's address (D38); the **split-tunnel** profile (6c pass 8, named
in `objectives.md`) leaves the cloud side identical and only the laptop's own internet outside the tunnel.
The tunnel is the only way into the private network, and nothing else is conditioned on it: a person
reaches AWS by identity from any network, with an Identity Center session the institution grants only on a
laptop it monitors ([D39](decisions/D39-access-by-identity.md)). The two paths are not to be confused:

- **VPC-level reach.** The tunnel terminates in `VPC-Networking`, and the peerings extend it to every VPC —
  an address, never a path (Lesson 44). This is the path for private DNS names and anything addressed by a
  private IP.
- **AWS API and portal reach**, which every account has, over public AWS endpoints from whatever network
  the laptop is on: through the proxy on the monitored profile, through its own uplink otherwise. This is
  how **the unified domain is used (D26)**: the Unified Studio portal is a public endpoint even when project
  compute is `VpcOnly`, which governs how the *app containers* reach the network, not how the browser
  reaches the UI.

The second path's control is the identity (D39): since Stage 6g no permission set tests the caller's
network, and the portal never sat behind a network condition (INT-16). The identity premise is modelled,
not enforced, since Identity Center's own directory checks no device (Stage 11 step 3.4).

**Where the humans are (D17, D18).** *Humans run code in the Interactive OU and nowhere else; they read the
deployment targets' data planes; nobody changes a Workloads-OU control plane by hand; and the lake is
written only through governed engines.* Interactive compute exists in Sandbox alone: the unified domain,
registered in Data Governance, provisions it through project blueprints into the Sandbox accounts and into
no others (D17, D26), and the deployment projects of Staging and Production run no space (Stage 19 decision
6 (b)). The domain being elsewhere changes nothing about where code runs: it is a registry, and the project
profile names the target account. The data scientist holds read-only permission sets on Staging and
Production for logs, catalog metadata, job status and Athena (D18); the SageMaker runtime in Staging and
Production is reachable only by a pipeline; and no human signs in to the Data Governance account outside
the infrastructure role (D22).

---

### 4.1 Region portability

The lab runs in `us-west-2` and **stays there** (D1). A move to São Paulo is hypothetical: no stage builds
towards it, and no migration procedure is maintained here. What remains is ordinary Terraform hygiene,
worth doing on its own merits:

| Thing | Rule |
|---|---|
| Region | A single `var.region`, set per environment in `.tfvars`. No `us-west-2` literal in `.tf` files. |
| Availability zones | **Anchor on the AZ ID** — `zone_ids = ["usw2-az1", …]` per environment in `.tfvars`, matched through `data.aws_availability_zones`'s `zone_ids` attribute. Never a literal `us-west-2a`, and **never list position**. |
| AMI IDs | AMI IDs are region-scoped. Resolve through SSM public parameters (e.g. `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64`), never a literal `ami-…`. |
| Bucket names | S3 names are globally unique — build them from variables rather than pasting a region in. |

**The AZ row is a control rather than hygiene.** AWS maps AZ *names* to physical datacenters
independently per account. Stage 1b step 6 measured the mapping across every account that has a profile
and found it **identical** — `us-west-2a` → `usw2-az2`, `b` → `az1`, `c` → `az3`, `d` → `az4`, so the names
are not even in ID order. Index-based placement would work today and is still forbidden: the measurement
speaks only for accounts that exist, D35 multiplies Sandboxes, and each new account is assigned
its own mapping at vend time. **The failure is silent**: two peered subnets land in different datacenters,
nothing errors, and the only symptom is cross-AZ transfer at USD 0.01/GB each way on the peerings. A rule
that holds only while the account set is frozen is not a rule (Lesson 5). Run `./aws/AZs.py` after each vend
(INV-08); with `zone_id` anchoring, a disagreement is information rather than a rebuild.

**Of the services the check of 2026-08-07 covered, `sa-east-1` lacks one: AWS CodeArtifact**, offered in
thirteen Regions, `us-west-2` among them and São Paulo not (`docs/PRICING.md` §9). The check, corrected
2026-08-08, found endpoints there for the rest: Control Tower, IAM Identity Center, SageMaker (Studio with
`ml.t3.medium`, `ml.g5`, `p5.4xl`), MWAA, Macie, GuardDuty, Security Hub, Lake Formation, Glue, Athena,
EFS, ECR, Client VPN, Network Firewall and Graviton `t4g`. D14 puts CodeArtifact in the supply chain,
kept with no consumer (Stage 7 decision 6); a move would replace it with a self-hosted proxy such as
devpi. The remaining difference is price, **measured 2026-08-08: roughly 1.5-2.1x**, service
by service, in `docs/PRICING.md`. The one expensive part of a move would be redeploying the Control Tower
landing zone, whose home Region is fixed at deployment time.

One cross-region rule is permanent: an ACM certificate for CloudFront lives in `us-east-1` regardless of
where the workload runs (relevant only at Stage 13). Control Tower's Region deny control, which carries the
restriction to `us-west-2`, lists `acm` and `route53domains` (Stage 13's domain registration, `us-east-1`
only) among its own `NotAction` entries, so neither is refused outside `us-west-2` (Stage 1c step 7.7).

---

### 4.2 Data perimeter

The four DLP controls in D6 are all *inside* the accounts. None of them answers the question a perimeter
answers: **can a credential from this organization move data to somewhere outside it, or can something
outside it read data from here?** AWS publishes a three-axis framework for this, every part of it free, and
it belongs in the landing zone (Stage 1) rather than in the DLP stage:

| Axis | Question it answers | Control | Built in |
|---|---|---|---|
| Trusted identities | Can a principal from outside the organization touch my resources? | Resource policies and **RCPs** with `aws:PrincipalOrgID` | Stage 1 |
| Trusted resources | Can my principals write to resources outside the organization? | **SCPs** with `aws:ResourceOrgID` | Stage 1 |
| Trusted networks | Can my identities reach my resources from outside my networks? | **VPC endpoint policies** and resource policies with `aws:SourceVpce` / `aws:SourceVpc` | Stage 3 |

**Resource Control Policies (RCPs)** do the most work here and are the most easily missed: applied at the
OU or organization root, they set a maximum permission on the *resource* side regardless of what any
account-level policy says. They cover **a subset of AWS services, and the subset grows** — S3, STS, KMS,
SQS, Secrets Manager, DynamoDB, ECR, CloudWatch Logs, EventBridge and others. **Re-read AWS's list rather
than trusting a list written here**: a copied enumeration goes stale, and the *gap* between that list and
Access Analyzer's coverage is what the subsection below reasons about. An RCP denying S3 access to
principals outside the organization is, for the stated goal of preventing data leakage, worth more than
Macie: it removes the path instead of reporting on it afterwards.

The symmetric SCP (`aws:ResourceOrgID`) stops the most obvious exfiltration route in a data science
environment: a notebook copying a dataset to a personal S3 bucket in someone else's account. The known
gaps: these conditions do not cover every service, presigned URLs are evaluated under the signer's
identity, and any path that leaves through the *application* layer (an HTTPS POST to an allowlisted site)
is egress control's problem (§4.3), not the perimeter's.

**Implementation note:** none of these policies should be written from scratch. The aws-samples
**`data-perimeter-policy-examples`** repository carries reference SCPs, RCPs and endpoint policies with
the service carve-outs (`aws:ViaAWSService`, `aws:PrincipalIsAWSService`) that every one of these
conditions needs. A perimeter without the carve-outs blocks AWS services acting on your behalf, and the
first casualty in this plan would be Athena reading S3 under Lake Formation, the exact access path D13
forces everything through (see Stage 5a).

**The second casualty is AWS's own service-owned S3 buckets**, which no condition key covers.
`aws:ResourceOrgID` is a statement about *your* organization, and the Amazon Linux repositories, the
SageMaker image and JumpStart buckets and the SSM/CloudWatch agent buckets are outside it. A `dnf update`
is your credential fetching an object, so `aws:ViaAWSService` is false and the request is denied. Every
place this plan applies a trusted-resources condition therefore needs a companion allow-list of AWS-owned
bucket ARNs: the S3 gateway endpoint policy (Stage 3 step 9) bites first and hardest, since with no
default route in a spoke (D38) it is the only direct route to those buckets; a request through the proxy
crosses `VPC-Networking`'s gateway endpoint for a `us-west-2` bucket and its internet gateway for any other
(`TM-03`). "Which AWS-owned buckets does this
environment depend on" is a maintained list, not a one-off discovery.

#### Measuring the perimeter — IAM Access Analyzer (Stage 1b step 8.2)

The three axes above are preventive, and **a preventive control that works is silent**. Nothing in that
table emits a signal saying the perimeter holds; a missing carve-out and a missing policy look identical
from outside. IAM Access Analyzer's external-access findings are that signal, and they are free: with the
organization as the zone of trust, it enumerates every supported resource whose resource-based policy grants
to a principal outside it, by logic-based reasoning over all possible requests rather than by matching
patterns. D6 carries its place in the DLP strategy; what belongs here is its relationship to these three
axes.

**The findings are read before an RCP is attached, not after**: they are the inventory of what an
organization-wide `aws:PrincipalOrgID` deny is about to break, AWS's own recommended order.

**The two coverage sets do not coincide**, and the difference is where this perimeter is blind:

| Reachable from outside the organization, and… | Resource types |
|---|---|
| …an RCP can deny it — the analyzer is a *check* on the perimeter | S3 buckets and directory buckets, KMS keys, SQS queues, Secrets Manager secrets, DynamoDB tables and streams, ECR repositories, IAM role trust policies (via `sts`) |
| **…no RCP reaches it — the analyzer is the *only* control** | **Lambda functions and layers, SNS topics, EBS volume snapshots, RDS DB and DB-cluster snapshots, EFS file systems** |

Two entries in the second row are data-bearing *in this design*, which turns an informational finding into
an operational one. **An EBS or RDS snapshot shared with an account outside the organization is a
whole-volume or whole-database copy, and no policy in the axis table can stop it**: the sharing is an
EC2/RDS API call against a resource type the RCP list does not cover. For these, "the perimeter contains
it", the sentence D19 leans on, is not true, and D19 says so.

The snapshot route is closed preventively **beside** the axis table, by an unconditional SCP deny on
`ec2:ModifySnapshotAttribute`, `ec2:ModifyImageAttribute` and the RDS pair (`DenySnapshotAndImageSharing`,
**Stage 1c step 7.5**). **RCPs are limited to a service list; SCPs are not.** So a resource type the
trusted-identities axis cannot reach is often still reachable from the trusted-resources side, and "no RCP
covers it" is a reason to look at the identity half rather than to fall back on detection. EFS is where
that runs out: no RCP, no SCP worth writing, only the analyzer's finding for a control. This design holds
no shared filesystem (D24 withdrawn).

Two structural exemptions are holes in the axis table that no amount of policy authoring closes: **RCPs do
not apply to resources in the management account**, and **not to service-linked roles** — principals
created by services rather than chosen by anyone (Lesson 17). The analyzer sees both.

**Region portability (§4.1) reaches this too, and silently.** An external-access analyzer analyzes only
resources in **its own Region**. One analyzer in `us-west-2` is complete while the environment is
single-region; the day a second Region is added, the perimeter stops being measured there and nothing says
so (Lesson 13). Region count is therefore an input to §4.1's cost of moving, not only to the resource
inventory. Unused-access findings are the exception: they are not Region-scoped.

Access Analyzer's **custom policy checks** (`CheckNoNewAccess`, `CheckAccessNotGranted`,
`CheckNoPublicAccess`) are the mechanism that would make these perimeter rules fail a merge request
instead of relying on review, the natural home being the Terraform pipeline over `terraform-live/`.
**No stage owns it**: it is recorded as an available mechanism and an open gap, not as a control
(Lesson 5).

---

### 4.3 The egress designs (D5, D38)

D5 set two designs for the egress of the SageMaker-managed compute, to be built and compared at Stage 6,
and `objectives.md` still names them: **(A)** a short allow-list of internet sites, **(B)** no internet at
all. [D38](decisions/D38-single-egress-hub.md) withdrew the comparison by construction, built at
[Stage 6c](stages/stage-06c-networking-hub.md): no spoke has a default route, design B's shape, and the
compute reaches the internet only as a client of the explicit proxy in the hub, through a source-scoped
allow-list of its own. "A versus B" reduces to that list's length. This section keeps what the two designs
taught and what D38 took from each.

**Whose internet this is about** (`objectives.md`, clarified 2026-08-25). Both designs constrain the
**SageMaker-managed compute** and nothing else. The **client plane** is the laptop: on the monitored VPN
profile all of its internet crosses the hub's proxy, the institutional **HTTP/HTTPS proxy** (D6's
territory, Stage 11's to police); off the VPN or on the split-tunnel profile it runs through the laptop's
own uplink (D39). Either way that plane serves the SMUS portal's public-internet requirements. Under both
designs the compute reaches the *intranet*, GitLab included, identically. Every compute connection to the
internet crosses the institutional proxy, and the objectives' two filters, the proxy's and SageMaker's
stricter one, are source-scoped lists on that one proxy (D38).

**(A) Limited internet** routed the compute's private subnets to a NAT gateway, and Route 53 Resolver DNS
Firewall permitted a list of names. Building it taught two things D38 carries:

- **DNS Firewall evaluates the whole CNAME chain unless a rule trusts it** (`SUP-077`, measured
  2026-08-23). Every package ecosystem serves its artifacts from a shared CDN (`files.pythonhosted.org`,
  `static.crates.io`, `cloud.r-project.org`, `public.ecr.aws` among them), so a list of *names* had no
  download path short of allowing `*.fastly.net`, `*.cloudfront.net` and other **self-service namespaces**
  anyone can publish into, which ends the control. `vpc-egress`'s input
  `firewall_domain_redirection_action` carries the setting, `INSPECT_REDIRECTION_DOMAIN` by default, and
  every `egress/` slice with a DNS Firewall passes `TRUST_REDIRECTION_DOMAIN`: the firewall inspects the
  queried name, and a target queried on its own is still blocked (read, not measured).
- **Name filtering is bypassed by a raw IP and by asking a different resolver** (`1.1.1.1:53`, DoH on 443),
  and neither bypass is closable at the DNS layer. A spoke with no default route has no path for either
  (D38), and the compute plane refuses a request that names an address (`TM-01`, `docs/NETWORK.md` §5).
  The DNS Firewall stays in each compute VPC with another job: an allow-list of AWS and intranet names
  that closes the VPC resolver as an exfiltration channel.

**(B) No internet** gives the compute subnets no route out: packages through **CodeArtifact** with an
upstream to the public registry (CodeArtifact fetches on AWS's side, not through the VPC), container images
through **ECR pull-through cache**, AWS services through VPC endpoints. D38 kept B's routing and replaced its
artifact path: packages reach a space from the registries on the compute plane's list on the proxy
(`terraform-live/production/networking/hub-anchors.tf`) or baked into the house image, and CodeArtifact is
kept with no consumer (Stage 7 decision 6).

**The user's reservation about (B), recorded as a constraint:** this environment must support **Python,
Julia, Rust and R**, and CodeArtifact does not cover all of them:

| Ecosystem | CodeArtifact | Fallback if not covered |
|---|---|---|
| Python (PyPI) | Supported (`public:pypi`) | — |
| Rust (Cargo) | Supported (`public:crates-io`) | — |
| Julia (Pkg) | **Not supported** | Self-hosted `PkgServer.jl` storage server, or bake into the dev-env image, or allowlist `pkg.julialang.org` |
| R (CRAN) | **Not supported** | Posit Package Manager (commercial), a `miniCRAN` mirror served from S3, or bake into the image |
| OS packages (dnf/apt) | Not applicable | Distro mirror on S3, or bake into the image |

The estate takes two of these answers: the house image bakes Julia, R and Rust in, and the compute plane's
list on the proxy carries PyPI, crates, Julia's and CRAN's names (R's by 6d decision 6).

**The dev-env container image is the dependency delivery mechanism.** It is built by a pipeline (Stage 8)
on a runner whose plane on the proxy is `open` (D38), so Julia, R, Rust and their package sets are
installed at build time and arrive in SageMaker pre-installed. A package path is needed only for *ad-hoc*
installation during exploration.

**A change to the image passes a gate**: the image is released through its own chain with an approval by
the **Dev Env Steward** (Stage 8 step 1). A package from a registry on the compute plane's list installs
in the notebook in seconds; a change the image must carry is a merge request, a build, a scan and a human
approval. That is the right governance for a runtime everyone shares, and its cost was measured
(Stage 8 step 1.7): a one-line change on `default-v0.7.1`, 2026-10-15, took **37 min 38 s** from merge
request to registered version, the steward's gate 11 minutes of it; on `default-v0.7.3`, a rebuild with no
recipe change and no domain write after it (Stage 8 decision 18), the tag to the registered version took
**29 min 3 s**, the gate 8 of them. A new space then pulls the image in about 2 minutes. Whether the gate
can be automated at all is `INT-17`.

#### 4.3a L7 options and the client plane

Design A's bypasses are invisible to a DNS control and visible to one that reads the **connection**. Two
shapes exist:

| | Where it matches | Measured cost (`us-west-2`) | The catch |
|---|---|---|---|
| **AWS Network Firewall**, stateful domain list, not built | **TLS SNI** and **HTTP Host** — never DNS, so the CNAME chain is irrelevant by construction | USD **0.395/h** per endpoint + **0.065/GB** (`docs/PRICING.md`) | ~USD 288/month **always-on** against a USD 50 ceiling (D12), ~USD 3.16 for an 8-hour `[E]` session; and under D38's peerings a transparent firewall in the hub would also need a Transit Gateway ([`institutional-delta.md`](institutional-delta.md), the Egress cost row) |
| **Explicit HTTP `CONNECT` proxy** (Squid), **built**: the hub's proxy ([D38](decisions/D38-single-egress-hub.md), [Stage 6c](stages/stage-06c-networking-hub.md)) | the `CONNECT` line, which is plaintext to the proxy, so it survives **ECH**, which will eventually blind SNI matching | **0.0208/h**, a `t3.small` (`PRICING.md` §8), sized by a cold `dnf`'s memory peak (`SUP-405`, `SUP-406`). **It charges nothing per GB**: a NAT gateway adds 0.045/GB of processing and an EC2 proxy adds none | an EC2 to run and patch; every tool needs `http_proxy`/`https_proxy` (pip, cargo, `Pkg`, R, apt, the container runtime); and the proxy must resolve **outside** the DNS Firewall, which is why `VPC-Networking` carries none |

The objectives name an institutional **HTTP/HTTPS proxy** between the VPN-connected client and the cloud's
single egress, which every compute connection also crosses. Open question 23 settled its shape as the
explicit proxy, closed by D38.

**The SMUS portal requires the public internet** (2026-08-24), and the requirement is the client plane's.
AWS's network-isolation page lists what the portal needs in a *Public internet access* table beside its
required endpoints: client assets, client APIs (`agent.datazone.<region>.api.aws` among them) and the IdC
sign-in endpoints, *"for client operations that do not handle customer data"*. The browser loads them from
whatever network the laptop is on, so no compute design is measured against the portal. What binds the
compute side is DNS: an interface endpoint installs a private zone **authoritative for the whole subtree**
of its service name (Lesson 40, `SUP-078`), and a laptop on the VPN resolves through a VPC resolver. So the
VPC whose resolver the client uses holds no interface endpoint: the client resolves in `VPC-Networking`,
which carries none (D38).

---

## The mental model

A mental model, not a status. Every old habit contradicts some part of it.

- **The environment roles sit on one axis, lifecycle**: Sandbox (experimentation — the unit of work is a
  notebook, and the only account where a human runs code), Staging and Production (deployment targets,
  written only by the pipeline). Promotion runs **Staging → Production**; Sandbox feeds the pipeline
  through **git graduation**, never through a pipeline of its own. There is no Development account: Stage
  6b converted it into Staging (D21 superseded).
- **A role is not one account: `Sandbox` is one account per business unit (D35).** The chain is
  **N Sandboxes → one Staging → one Production**, so the cardinality boundary is the same line as the
  graduation boundary above: experimentation multiplies, the engineering chain after it does not, and the
  promotion chain is untouched by N. N is 1 today. Per-unit isolation ends at that line; past it,
  isolation is Lake Formation's job and not an account boundary's.
- **The accounts fall into groups, not into one sequence** (§3, `docs/ORGANIZATION.md`): the lifecycle
  axis, the ownership axis (Data Governance alone, which every environment reaches through Lake Formation
  shares and nobody signs in to interactively), and the platform accounts on neither. Data Governance and
  Identity are **high blast radius**, a different property from being production.
- **What each OU carries is not uniform (D23).** Read it per OU:
  - **`Security`** (Log Archive, Audit) is **foundational**: its ceiling is Control Tower's guardrails,
    inherited by the accounts being foundational rather than by the folder, and never ours to write.
  - **`Data`** (no *user* compute — D27 carves out catalog maintenance: crawlers and table optimizers under
    the lake's own role, never on Iceberg tables) and **`Workloads`** (Staging + Production — no
    interactive compute, no human control plane) carry the sets this project writes.
  - **`Identity` carries one too, attached rather than inherited**: Control Tower would not vend a
    non-foundational account into the foundational `Security` OU, so Identity inherits none of its
    guardrails and Stage 1c step 7 attached them. This is the account whose administrator can grant access
    to every other one.
  - **`Sandboxes` carries none, by design**: it groups the per-unit Sandbox accounts (D35) and inherits
    `Interactive`. Depth is therefore 2, which any OU enumeration has to be written against (D34).
    **The rule** (D37), which governs any vend into `Sandboxes` as much as Stage 1c: nothing is attached or enabled on
    `Sandboxes` — no SCP, no RCP, no tag policy, no Control Tower control — unless it is a configuration
    that differs from `Interactive`'s. Sameness is expressed by inheriting, never by copying. Stage 1c 7.6
    measured the SCP half (`sagemaker:CreateNotebookInstance` denied in `awsds-infra-sandbox-1` by
    `Interactive`'s document, with nothing on `Sandboxes`), and 7.7 showed the OU can take an enablement of
    its own, so carrying nothing is a choice rather than a limitation. **What it costs is Control Tower's
    own reporting**: an enabled control is per OU and is not inherited as an enablement, only the SCP
    statements it emits are, so `Sandboxes` reads as having zero controls while its accounts are fully
    governed. Read the parent when asking what applies to a Sandbox account. **What it buys is Lesson 14
    in reverse**: a duplicated statement is a second place to forget an amendment, and the
    `ExemptAssumeRoot` omission is the worked example of that failure.
  - **`Interactive`** holds the nested `Sandboxes` alone and is the only OU where a SageMaker AI domain may
    exist (D17). Its set, `awsds-org-scp-ou-interactive.json` (one row per statement in
    [`POLICIES.md`](../../terraform-live/identity/org-policies/POLICIES.md)), denies the classic notebook
    instance (Stage 1c step 7.6), a surface this design uses nowhere since Unified Studio notebooks are
    spaces and apps; Athena's Spark sessions; Bedrock outside the scoped models and Regions; and
    AgentCore's built-in tools. Every other interactive surface is allowed because nothing denies it. None
    of its statements exempts a principal, so each binds the builder as hard as anyone, which separates a
    control from a convention; any broader deny here would have to exempt the identity that *builds* these
    accounts, the shape D30 reverted. What holds infrastructure change off the data scientist is
    `DataScientistAccess`, an **identity** policy, not this OU.
  - **`Policy Test` (D29) carries none on purpose**: it is where a *candidate* SCP/RCP is attached and
    exercised against the disposable `Policy Canary` account before it reaches anything real. It exists as
    an account and not just a folder because an SCP is only evaluated when a principal makes a call, so an
    empty staging OU tests nothing; and the test principal is an **administrator**, because a deny
    exercised by a principal that lacked the permission anyway proves nothing about a ceiling. Never call
    it "Policy Staging": that industry term collides with the `Staging` account.
- **One unified domain, projects as the isolation unit (D26):** the DataZone V2 domain is registered in
  **Data Governance** because a domain is a registry of projects and data products — ownership axis, not
  lifecycle axis. **It holds no compute**: the `experimentation` project profile provisions into the
  Sandboxes, and the domain account holds no project environment (6f step 11.12). Where a person's work runs is
  therefore a property of the project, never of the URL they open. Lakehouse blueprint in its Glue/Athena
  form only, never the Redshift Serverless variant: the warehouse [D40](decisions/D40-redshift-warehouse.md)
  admits is **one namespace per account, written by Terraform**, reached through a *connection to an
  existing compute resource*, and no blueprint provisions one. So the domain remains a registry that runs
  no user compute, and no project can create a warehouse of its own.
  [Stage 21](stages/stage-21-redshift-s3-data-products.md) enabled the `RedshiftServerless` blueprint in
  Sandbox for one sitting, 2026-11-22 and 23, locked at 4 RPU, to measure a product subscribed to a workgroup
  of the consumer's own, and removed it. Staging and Production each hold a deployment project
  ([Stage 19](stages/stage-19-smus-native-data-product.md) decision 6 (b)): no person
  works in it and no space runs in it, and the CI/CD CLI deploys each release into it. What crosses the gate
  is the application's bundle, made by the CI/CD CLI from the tag's files and the `dev` project's catalog
  ([D41](decisions/D41-sagemaker-application.md)): the image, the workflow YAML, the code its tasks read from
  S3 and the catalog's export; the CLI creates the workflows in each deployment project, and
  `<env>/chains/` holds each chain's state machine and schedule.
- **D18** gives the data scientist read-only permission sets on Staging and Production (data plane, no
  compute); **D19** keeps the derived zone designed rather than left over: it is the SMUS project path, per
  project, the service's hand.
- **There are two access paths** (§3): the VPN for the private network, over the peerings, for private
  names and private addresses; and an Identity Center session for the public AWS API endpoints and the
  Unified Studio portal, from any network ([D39](decisions/D39-access-by-identity.md)). INT-16 measured
  that the whole interactive surface, JupyterLab included, works with the tunnel down: `VpcOnly` governs
  the app's egress, never the user's ingress.
- **There is no shared filesystem** (D24, withdrawn with the NFS requirement): the exchange between
  Sandbox and the pipeline is S3 and git. **D25:** Production's job role picks up the ingestion drop-box on
  the producer path.

---

*Plan core: [GENERAL_PLAN.md](../GENERAL_PLAN.md) · Decisions: [docs/plan/decisions/INDEX.md](decisions/INDEX.md) · Stages: [docs/plan/stages/INDEX.md](stages/INDEX.md)*
