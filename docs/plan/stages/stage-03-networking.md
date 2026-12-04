# Stage 3 — Networking

| | |
|---|---|
| **Status** | **Done 2026-08-16**, the three passes, the probes and the teardown in one day ([log](../../log/log-stage-03-networking.md)). **Superseded in part 2026-09-05 by [6c](stage-06c-networking-hub.md) and [D38](../decisions/D38-single-egress-hub.md)**: the one-VPC-per-account topology became five VPCs, three of them in Production; the NAT gateways and `egress_mode` left `vpc-egress` (6c step 5.1); the `*.internal` zones gave way to the `awsds.internal` family; and the two peerings became five. The network as built is [`docs/NETWORK.md`](../../NETWORK.md). What still holds: the `vpc` and `vpc-egress` modules, the address allocation in `scripts/tfhygiene/backend.py` (decision 1), the tier cut (1.4), subnets anchored on `zone_ids` (1.5), the gateway endpoints as the only `[P]` endpoint ids a policy may name (step 3, INT-05), the peering pattern with its accepter-side apply (pass 2), step 6.5's rule that a peering shares an address and never a path (Lesson 44), the AWS-owned-bucket allow-list (9.3), and no Account Factory VPC in any account (step 0). Closed after the stage: verification (ii) by Stage 10 step 0.5, and (iii)'s package downloads by Stage 4 verification (i). The `Staging` clauses of the Deliverables are moot: `Staging` was never vended, 6b renamed `Development` instead |
| **Prerequisites** | Stage 2, and 1b step 6, which settled that subnets anchor on `zone_ids` (1.5). `Staging` was unvended (the account quota), so nothing here applied in it |
| **Consumes** | [D5](../decisions/D05-sagemaker-egress.md), [D9](../decisions/D09-az-count.md), [D14](../decisions/D14-supply-chain-account.md), [D15](../decisions/D15-tls-internal.md), [D18](../decisions/D18-data-scientist-access.md), [D20](../decisions/D20-staging-account.md), [D21](../decisions/D21-development-account.md), [D22](../decisions/D22-data-governance-account.md), [D35](../decisions/D35-sandbox-cardinality.md); for step 8's endpoint lists, [D7](../decisions/D07-orchestration.md) and [D13](../decisions/D13-lake-formation-enforcement.md) |
| **Proves** | [INT-09](../integrations.md) (Development ↔ Production peering), exercised by the probes on 2026-08-16; 6c re-homed it to `Sandbox ↔ VPC-SharedServices`. Supplies what [INT-05](../integrations.md) depends on: the `[P]` gateway endpoint ids of step 3 |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`, IAM rules).*

---

**Objective:** the private networks everything else sits in, and the perimeter's trusted-networks axis
(`docs/plan/architecture.md` §4.2) built with them.

## Why every VPC at once

N + 3 VPCs (one per Sandbox business unit, D35, N = 1; Development; Staging; Production) came from one
module in one sitting: the VPC layer is free at rest, so deferring bought nothing, and applying one module
to every account is what proves it. Production could not wait, since
[Stage 7](stage-07-gitlab-runners-ecr.md) puts GitLab there (D14).

Data Governance gets no VPC (D22): its data plane is serverless, consumers bring their own endpoints, and
an account whose SCP denies compute has nothing to put in a subnet.

## Passes

The step numbers are identifiers cited from other files, not an order. The steps ran in three passes,
because two of them need both of their accounts:

| Pass | Steps | Slice · layer |
|---|---|---|
| 1 | 0 (by hand, in Management), 1-3, 4.1-4.3, 5 | `foundation/` `[P]`, per account, crossing no boundary |
| 2 | 4.4-4.5, 6 | `foundation/` `[P]`, cross-account: pass 1 done on both sides |
| 3 | 7-10 | `egress/` `[E]`, the first `make up` |

Pass 2 applies `production/foundation/` a second time. Its accepters and authorizations are a `for_each`
over a map of peers, so the second apply is additive (verification iv); `scripts/tfhygiene/layers.py`
records the pass as the cross-account exception to its rank order.

## The topology

The target this stage drew is superseded; [`docs/NETWORK.md`](../../NETWORK.md) is the network as built.

- *View 1, what crosses an account boundary*: two peerings into Production, Sandbox's for the VPN path to
  GitLab and Development's for INT-09, were the only VPC-level paths between accounts. 6c replaced it.
- *View 2, inside one VPC*: one `terraform-modules/vpc/` module produces every VPC, and only the CIDR and
  the endpoint lists differ. Three tiers in two AZs (1.4), the S3 and DynamoDB gateway endpoints `[P]` on
  every tier's route table (step 3), interface endpoints `[E]` in a single AZ (8.5), a flow log `[P]`
  (step 5). The gateway endpoint carries in-region S3 under either egress design, which makes the 9.3
  allow-list load-bearing.
- *View 3, who resolves what*: a name is answered by the resolver of the VPC the query enters, so the
  laptop's private namespace is whatever that VPC resolves: the zones this project owns and associates
  (step 4) and the endpoints created in that VPC (4.6). At this stage it was the Sandbox VPC; since 6c it
  is VPC-Networking (`docs/NETWORK.md`, "DNS — who resolves what").

---

## Steps

### 0. The Account Factory VPCs

Every vended account carried an Account Factory VPC, measured 2026-08-15: `172.31.0.0/16`, three private
subnets, no IGW, a 90-day flow log, and an S3 gateway endpoint on the default full-access policy
(Lesson 17), the shape step 9 forbids. Data Governance had one too, against D22. `./aws/networking.py`
(`NT-1`) and `./aws/egress.py` (`EG-1`) flag one. Decision 6 removed all of them and turned creation off.

- **0.1** The re-measure before the removal, 2026-08-16: one Account Factory VPC per vended account, zero
  ENIs in each.
- **0.2** The supported removal is deleting the stack instances from the StackSet
  `AWSControlTowerBP-VPC-ACCOUNT-FACTORY-V1` on Management, `RetainStacks` off: CloudFormation deletes the
  VPC, subnets, endpoint and flow log it created, in every account at once. The Control Tower documentation
  names this path rather than a per-account hand-deletion. The user ran it on 2026-08-16 as
  `AWS Control Tower Admin` / `AWSAdministratorAccess`; nothing survived (verification vi).
- **0.3** Account Factory creates no VPC since 2026-08-16, set by the user in the same sitting: in the
  Network configuration, *Internet-accessible subnet* off, *Maximum number of private subnets* 0, and every
  checkbox under *Regions for VPC creation* cleared; the CIDR field's default is cleared if the form rejects
  it (*"the CIDR is not valid"*). It governs every vend. No account has been vended
  since, so the setting is unproven until the next vend reads the new account's VPCs.
- **0.4** The re-read the same day found no VPC in any measured account.

### `foundation/` — layer `[P]`, free at rest, never destroyed

#### 1. The VPC and the address plan

Every value chosen here is `[P]`, changed only by rebuilding a VPC somebody is working in.

- **1.1** `terraform-modules/vpc/`, applied by every account that has a VPC and never by Data Governance
  (D22), tagged `vpc-v0.1.0` on 2026-08-16. The CIDR and the `zone_ids` arrive from the generated
  `terraform.auto.tfvars` (1.3).
- **1.1a** `s3-bucket`, `iam-role` and `kms-key`: Stage 2 step 7, moved here on 2026-08-16 because a
  module written before its caller is a guessed interface, and this stage is the first caller. Their
  requirements: Bucket Keys on and public access blocked unconditionally, a permissions boundary as a
  required argument, rotation and a deletion window. Modules are consumed by git tag, never by branch
  (`conventions.md` §6): `…/AWS-DataScience.git//terraform-modules/<name>?ref=<name>-vX.Y.Z`, the first
  callers pinning GitHub over SSH. `terraform init` fetches over the user's own git credentials, so a
  failure there is auth, not Terraform. The tag order is
  [`terraform-changes.md`](../runbooks/terraform-changes.md)'s, and the log is its worked example.
  `foundation/` consumes `iam-role` (the flow-log delivery role) and `vpc`; `kms-key` and `s3-bucket`
  waited for Stage 5a. A CMK on the flow-log group was declined on 2026-08-16: about USD 1 per key-month
  per account for a debugging log.
- **1.2** The address plan (decision 1). Ranges do not overlap even between accounts that never peer: an
  overlap costs a VPC rebuild to revisit, and address space is free.

  | Range | Holder at this stage | Since |
  |---|---|---|
  | `10.16.0.0/13` | the Sandbox supernet, room for 8 business units | |
  | `10.20.0.0/16` | Sandbox unit 1 | |
  | `10.30.0.0/16` | Production | VPC-SharedServices; 6c added `10.31` and `10.32` in Production |
  | `10.40.0.0/16` | Staging | released and unallocated, since `Staging` was never vended |
  | `10.50.0.0/16` | Development | Staging's, after 6b's rename |
  | `10.90.0.0/24` | WireGuard peers (Stage 4 step 4) | outside every VPC range (6.5) |

  The table is `VPC_CIDRS` in `scripts/tfhygiene/backend.py`, and `docs/NETWORK.md` "The address plan"
  reads it.
- **1.3** The allocation lives in `scripts/tfhygiene/backend.py` and reaches each network slice through
  the generated `terraform.auto.tfvars`, which `./scripts/gen-tfvars.py` writes. There is no new file: that
  module already builds a slice's generated files (Stage 2 step 2.6), and a second table would be a second
  vocabulary. Entries are authored, never computed: the rule is the lowest free `/16` in the supernet, so
  unit 2 is `10.16.0.0/16`, and a CIDR computed at vend time is a `[P]` value that can move on a rebuild.
  `./scripts/gen-tfvars.py`, `./scripts/check-network-doc.py` and `./aws/networking.py` read the table,
  which is why it is tracked Python. The `sandbox`
  row is an allocation, not a final name (open question 10), and the duplicate-`/16` check is born with
  N=2. Since 6c the table is keyed by account and slice.
- **1.4** Three subnet tiers in two AZs (D9): public, private, and an isolated tier with no route out,
  created empty on purpose, since adding a tier later re-cuts every VPC's address plan and subnets are
  free.
- **1.5** Subnets anchor on `zone_ids` (`usw2-az1`, …) from the generated tfvars, matched through
  `data.aws_availability_zones`, never by list position. A vended account gets its own name→id mapping,
  and a wrong anchor fails silently: peering traffic crosses AZs at USD 0.01/GB each way with no error
  anywhere. `./aws/AZs.py` reads the mapping after every vend (INV-08); `docs/plan/architecture.md` §4.1
  holds the reasoning, and verification (v) the measurement.
- **1.6** Each `foundation/` slice is registered in `scripts/tfhygiene/layers.py`, layer `[P]`, in the
  commit that creates it, or `./scripts/slices.py check` (in `make check`) fails on a slice with no row.

#### 2. Gateways, route tables, NACLs, security groups

All free and `[P]`, inside the `vpc` module; deciding the NACLs here keeps them from being a field nobody
decided (Lesson 16).

- **2.1** One internet gateway per VPC, the public tier's `0.0.0.0/0` pointing at it.
- **2.2** A route table per tier. The private tier's default route existed only under design A, inserted
  by `egress/` (steps 7, 10); no private tier has one since 6c. The isolated tier never gets one, which is
  what makes it isolated.
- **2.3** NACLs stay at the default allow and the control lives in security groups: a stateless deny is the
  fastest way to break a path nobody can then debug.
- **2.4** Baseline security groups reference each other by id, not CIDR: an endpoint SG admitting TCP/443
  from the VPC CIDR (step 8; an endpoint whose SG does not admit 443 is no path at all), and one per tier
  for later workloads.

#### 3. S3 and DynamoDB gateway endpoints

Gateway endpoints are route entries, not ENIs: free, `[P]`, surviving every `make down`, and the only
endpoint ids any policy may name (Lesson 3, INT-05).

- **3.1** Both are associated with the route tables of all three tiers: the private and isolated tiers
  reach S3 only through them, and the public tier used them for the WireGuard host's package fetches
  rather than the IGW path.
- **3.2** Each `foundation/` exports its gateway endpoint id. Stage 5a step 1 conditions the Data
  Governance bucket policies on them (INT-05), read through `terraform_remote_state`, never pasted.
- **3.3** Nothing anchors on an interface-endpoint id: those are `[E]`, new on every `make up`, and since
  D22 they live in another account than the policy that would name them. `aws:SourceVpc` is the anchor
  where a service has no gateway endpoint.
- **3.4** Their policy is step 9.

#### 4. Private DNS

The zones came in pass 1 and the cross-account association handshake in pass 2. 6c step 2.6 retired the
zones on 2026-09-07 for the `awsds.internal` family (`terraform-live/production/foundation/zones.tf`); the
handshake is unchanged.

- **4.1** Both VPC DNS attributes are on in the `vpc` module, `enable_dns_support` and
  `enable_dns_hostnames`: `aws_vpc` defaults the second to false, and endpoint private DNS needs both.
- **4.2** Three zones, not one per account: `sandbox.internal` (one per business unit), `prod.internal`,
  and `pages.internal`, built here rather than in Stage 7 because its associations were cheaper made
  alongside the others. Development and Staging got none: nothing in either was addressed by a private
  name.
- **4.3** These were the only zones this project owns before Stage 13 (D15): no registered domain, no
  public zone, no split-horizon.
- **4.4** A cross-account association is the two-sided handshake Terraform splits as the API does:
  `aws_route53_vpc_association_authorization` in the zone owner, `aws_route53_zone_association` in the VPC
  owner behind a provider alias. Four were made: `prod.internal` and `pages.internal`, each with Sandbox (the
  VPN path to GitLab, Pages from the laptop) and with Development (INT-09, Studio). `sandbox.internal` is
  associated with its own VPC at creation.
- **4.5** The authorization resources stay in state. An authorization persists until deleted; deleting it
  is recommended, does not affect the association, and a re-association after a VPC rebuild needs a fresh
  one (verification vii). Kept in Terraform, a rebuild re-runs the handshake by itself. An authorization
  that `./aws/networking.py` lists with no matching association is a handshake whose second half has not
  run.
- **4.6** An interface endpoint's private DNS is served by an AWS-managed zone, invisible in the account,
  which cannot be associated with another VPC: an endpoint answers inside its own VPC only. An AWS-service
  name the laptop must resolve privately needs its endpoint in the VPC the laptop resolves through, or an
  ALIAS record in a zone of ours.

#### 5. VPC Flow Logs

- **5.1** One flow log per VPC, to CloudWatch Logs, retention 30 days (decision 3), in `foundation/`.
  Ingestion, about USD 0.50/GB, bills only while traffic flows, so it is free at rest. The delivery role is
  `iam-role`'s first caller (1.1a), and the log group keeps default encryption. Under design B the flow log
  is how a dropped packet is seen at all: it is for debugging, not detection.
- **5.2** Detection needs nothing here: GuardDuty (Stage 15) reads flow logs without anything being
  enabled.

#### 6. The VPC peerings into Production

GitLab had to be reachable at the VPC level from the VPN (Stage 4) and from Studio in Development
(INT-09), and nothing else needed a VPC-level path. The requester sits in each Interactive account and the
accepter in `production/foundation/` behind a provider alias. 6c re-cut the peerings; `docs/NETWORK.md`
holds them.

- **6.1** Sandbox ↔ Production: requester in `sandbox/foundation/`, accepter in `production/foundation/`.
- **6.2** Development ↔ Production (D21, INT-09), the same shape. Production accepted these two peerings
  and nothing else.
- **6.3** Routes are per subnet, never per VPC, on the route tables of the subnets that originate the
  traffic:

  | Route table | Destination | Why |
  |---|---|---|
  | Sandbox public | the Production subnet holding GitLab | the tunnel's route: the WireGuard instance SNATs the laptop from the public subnet, and without this route the tunnel comes up while GitLab stays unreachable |
  | Sandbox private | same | Studio apps |
  | Development private | same | Studio apps cloning from GitLab (INT-09) |
  | Production private (GitLab's) | the Sandbox and Development subnet CIDRs | the return path |

- **6.4** Security-group rules name the peer's security group (cross-account references work across a
  same-region peering) or the peer subnet CIDR, never `0.0.0.0/0` and never the whole peer VPC.
- **6.5** `10.90.0.0/24` is in no route table. A peering does no edge-to-edge routing and forwards only
  packets whose source and destination sit inside the two VPCs' CIDRs, which is why the NAT on the
  WireGuard instance is not optional (Stage 4 step 1): a peering shares an address, never a path
  (Lesson 44). `./aws/networking.py` `NT-4` fails on a route touching the range; since 6c step 3.6 it
  excepts VPC-Networking's public tier, which sends the range to the WireGuard host.
- **6.6** No peering to Staging (D20): the data scientists' read access (D18) is data plane, over public
  AWS endpoints.

### `egress/` — layer `[E]`, destroyed at the end of every session

Pass 3 applied on 2026-08-16 through `make up ENV=<account>`, one `vpc-egress` module
(`vpc-egress-v0.1.0`) per account reading `foundation/`'s `[P]` facts through `terraform_remote_state`.
Routes into a `[P]` route table are owned by the `[E]` slice, so the two lifecycles do not touch: every
`foundation/` re-plan read `No changes`. Each `egress/` slice is registered in
`scripts/tfhygiene/layers.py` in the commit that creates it, layer `[E]`, with `usd_per_hour` copied from
the measured `docs/PRICING.md` row (Lesson 6).

#### 7. NAT Gateway — design A only

- **7.1**–**7.3** One NAT per account in one public subnet, conditional on `egress_mode` (step 10), at
  about USD 0.050/h plus 0.045/GB processed. 6c step 5.1 removed it from the code on 2026-09-06 (D38: zero
  NAT gateways).

#### 8. Interface VPC endpoints — a list per account role

One list applied everywhere was wrong in both directions: endpoints an account cannot use, and missing
ones its data plane needs (without `athena` or `glue` no query executes under design B, D13). Every entry
costs about USD 0.010/h for the whole session.

- **8.1** The list is a module variable with a documented default per account role.
- **8.2** The common core at this stage, in every account: `sts`, `logs`, `kms`, `ecr.api`, `ecr.dkr`,
  `athena`, `glue`, `lakeformation`. `lakeformation` stayed (verification ii) and `ecr.api`/`ecr.dkr` have
  left; today's core is `terraform-modules/vpc-egress`'s `core_services`.
- **8.3** The additions per account role, at this stage:

  | Account | Adds | Notes |
  |---|---|---|
  | Sandbox | `sagemaker.api`, `sagemaker.runtime`, `sagemaker.studio` | `sagemaker.studio` is required for JupyterLab and Code Editor apps in a VPC-only domain. `elasticfilesystem` sat here until 2026-08-17, when the NFS requirement was withdrawn with D24 |
  | Development | the same as Sandbox | |
  | Staging | `sagemaker.api`, `sagemaker.runtime` | no domain, so no `sagemaker.studio`; minus `lakeformation`, since Staging was not on the Data Governance share (D20, D22) |
  | Production | `sagemaker.api`, `sagemaker.runtime`, and under D7(B) `states` and `scheduler` | holds the LF read and governed-write share (D22), so `lakeformation` is load-bearing |

- **8.4** Under D5(B) the Interactive accounts add `codeartifact.api` and `codeartifact.repositories`, the
  package path with no NAT, resolving the domain Stage 7 step 5.a creates.
- **8.5** Each endpoint has private DNS on (it needs 4.1), the endpoint SG of 2.4, and a single AZ (D9): two
  AZs double the largest hourly line, and a resource in the other AZ still resolves and reaches it.
- **8.6** Nothing is conditioned on these ids (Lesson 3, INT-05); step 3's gateway endpoint or
  `aws:SourceVpc` is the anchor.
- **8.7** Candidates were left uncreated, each with its trigger. `datazone` was answered no for design A
  on 2026-08-25 (issue #39): the apps reached the domain through the NAT, and the endpoint's private zone
  shadowed a portal name the client needs (`SUP-078`). `sandbox/egress` carries it today: the tunnel
  resolves in VPC-Networking, which holds no interface endpoint, so the zone no longer reaches the client
  plane. The others were `ssm`, `ssmmessages`, `ec2messages` and `secretsmanager` for the GitLab host,
  and `monitoring` for the CloudWatch agent.

#### 9. Endpoint policies — the trusted-networks axis

Without a policy the S3 gateway endpoint is a private, unlogged, unmetered path to any bucket on the
internet, the failure the DLP objective is about. A wrong allow-list fails as a package manager that hangs,
not as an `AccessDenied` anyone reads.

- **9.1** Every interface and gateway endpoint is restricted to the organization (`aws:PrincipalOrgID` /
  `aws:ResourceOrgID`), the third axis of `docs/plan/architecture.md` §4.2.
- **9.2** The shapes come from the `data-perimeter-policy-examples` repository: its service carve-outs
  (`aws:ViaAWSService`, `aws:PrincipalIsAWSService`) are the part everyone forgets.
- **9.3** The S3 gateway policy carries an AWS-owned-bucket allow-list (decision 5), because
  `aws:ResourceOrgID` denies AWS's own service-owned buckets: a second, enumerated `Allow` scoped to
  `s3:GetObject`, plus `s3:ListBucket` where the client needs it. A NAT does not bypass it: the gateway's
  prefix-list route is more specific than `0.0.0.0/0`, so in-region S3 is judged by this policy under
  either design (`SUP-074`), and the list is load-bearing from [Stage 4](stage-04-vpn.md), whose
  WireGuard host installs from `dnf` in its user data.

  | Family | Shape | Who needs it |
  |---|---|---|
  | AL2023 repositories | `al2023-repos-<region>-*` (deployed with a suffix: `al2023-repos-<region>-de612dc2`) | every EC2 instance; a wrong entry is a host that boots and never finishes its user data |
  | CloudWatch agent | `amazoncloudwatch-agent-<region>` | Stage 4 step 7, the handshake log behind the health alarm. The agent also installs from the AL2023 repositories; the entry stays as the documented download path |
  | SSM agent and Session Manager | `amazon-ssm-<region>` (agent updates) and `aws-ssm-<region>` (SSM document modules), the documentation's minimum for endpoint operation | Stage 7: the only way into the GitLab host, which has no port 22 (Stage 4 step 3) |
  | ECR layer storage | `prod-<region>-starport-layer-bucket`, `s3:GetObject` | every `docker pull`: `ecr.api`/`ecr.dkr` authorise the pull and the layers come from S3, so a missing entry fails after a successful login, pointing at S3 rather than ECR |
  | SageMaker regional buckets | JumpStart, sample files | Stage 6 |

  AL2023 serves its mirror list from the same regional repository bucket (the S3 dualstack hostname of
  `al2023-repos-<region>-de612dc2`), so the package path works through this list with no NAT; only a repo
  file referencing `cdn.amazonlinux.com` needs the internet. The bucket names came from documentation
  (Lesson 23); verification (iii) measured the AL2023 metadata path alone (`dnf makecache`, 200 / 403), and
  Stage 4 verification (i) the package downloads.
- **9.4** `aws:ViaAWSService` does not rescue these: a `dnf` process on an instance is the instance's own
  credential fetching an object, not an AWS service calling on its behalf.
- **9.5** The list is a module variable with a documented default (`s3_endpoint_allowed_bucket_names`),
  never inline: it is the statement most likely to be trimmed in a tidy-up, and for in-region S3 there is
  no second route.

#### 10. Keep the egress path parameterised

- **10.1**–**10.3** Decision 4 made the private tier's default route an input, so that Stage 6 could
  compare D5's designs without reshaping `foundation/`: `egress_mode = "A" | "B"`, per account, selecting
  NAT or nothing, default `A`. D5 governed the Interactive accounts; Staging and Production kept a NAT for
  the minutes a promotion or a build ran. 6c step 5.1 removed the switch with the NAT (D38).

---

## Deliverables

Each proof was written so its output differs between working and broken (Lesson 13). `./aws/networking.py`
and `./aws/egress.py` ([`aws/INDEX.md`](../../../aws/INDEX.md)) carry the mechanical half. The reachability
proofs ran on 2026-08-16 as three `[E]` slices rather than a script, because the expensive failure for a
probe is an instance nobody turned off: `sandbox/probes` (perimeter and peering), `production/probes` (the
target) and `development/probes` (INT-09). No IAM principal was created: the endpoint-policy statements
under test carry no principal condition, so anonymous requests are judged by exactly the statement
measured.

- **The module in every VPC-bearing account**, the Sandbox range read from the allocation table.
- **Private DNS across the account boundary**: a temporary `probe.prod.internal` resolved from a Sandbox
  host and from a Development host.
- **The peerings reach in the intended direction only**: from Sandbox and from Development, the permitted
  address answered HTTP 200, while the same host's second interface in an unrouted tier and the permitted
  address on an unadmitted port stayed silent. INT-09 was exercised for the first time.
- **The perimeter**: from a tier with no route out (`curl` exit 28), `dnf makecache` succeeded; the
  allow-listed repository bucket answered 200 and an equally public Amazon Linux 2 bucket the policy does
  not name 403 `AccessDenied`. The denial alone passes with a list too narrow, and the `dnf` success alone
  with one too wide. A nonexistent bucket cannot measure a policy, since S3 answers `NoSuchBucket` first
  (`SUP-001`).
- **Flow logs**: ACCEPT for the connection made, REJECT for the one dropped at the ENI, and no record
  naming the unrouted address, an absence that means something because the REJECT proves the instrument
  records.
- **The lifecycle and the `[P]` anchor**: `make down` then `make up` restored `egress/` with every
  `foundation/` id byte-identical, each gateway endpoint id included (validation 1).

The probes set `user_data_replace_on_change`, since a changed `user_data` otherwise applies in place and
runs only at first boot (`SUP-308`).

## Validation

1. The `foundation/` ids survive a `make down`/`make up` cycle. **Answered 2026-08-16**: `terraform output
   -json` of each `foundation/`, captured before the destroy and `diff`ed after the rebuild, was identical
   in all three, `plan -detailed-exitcode` returned 0, and 39 of 39 `[E]` ids were new. `aws/output/` is
   regenerated in place, so a before/after diff of a script's report needs the "before" copied aside.
2. No route table carries a non-local destination inside `10.40.0.0/16`; a VPC's own `local` route is the
   one legitimate appearance. Mechanised as `./aws/networking.py` `NT-3`, which read 0 FAILED after the
   cycle.
3. The probes and the temporary DNS record were destroyed, and the teardown of 2026-08-16 left
   USD 0.0000/h on `./aws/egress.py`'s burn meter.

## Decisions due while executing

Decisions 1 and 3 to 6 were settled with the user on 2026-08-16, before the stage; the log records the
sitting.

1. **The Sandbox supernet and the allocation table** (1.2, 1.3). `10.16.0.0/13` with unit 1 at
   `10.20.0.0/16`, allocated in `scripts/tfhygiene/backend.py` under 1.3's rules.
2. **Whether subnets anchor on `zone_ids` or on list position** (1.5). Not a decision here: 1b step 6
   settled it as `zone_ids`.
3. **The flow-log destination and retention** (5.1). CloudWatch Logs, 30 days: S3 halves the delivery
   price and costs Logs Insights, the wrong trade for a debugging log, and 30 days answers "what happened
   last week".
4. **Which `egress_mode` is the default** (10.1). `A`, per account, leaving D5's comparison to Stage 6;
   6c removed the switch (D38).
5. **The AWS-owned bucket allow-list** (9.3). Five families as the variable's documented default, ECR
   layer storage among them; load-bearing from Stage 4 (`SUP-074`).
6. **The Account Factory VPCs** (step 0). Remove all of them (0.2) and turn creation off (0.3), both from
   Management. Executed 2026-08-16.

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Does the `sagemaker.studio` endpoint use the non-standard `aws.sagemaker.<region>.studio` service name rather than the `com.amazonaws.*` form? **Yes**: the service catalog lists it in that form (`./aws/egress.py` §7, 2026-08-15), and the applied Sandbox and Development endpoints were `available` under it on 2026-08-16. 8.4's two CodeArtifact services exist in `us-west-2` | 8.3 |
| ii | Is `lakeformation` called from the VPC in this project's flows, or only service-side? **From the VPC**: Stage 9 2.4's proof job, a Glue job inside Production's `VPC-Workloads`, vended its Lake Formation credentials through `production/workloads-egress/`'s endpoint (`GetDataAccess` carrying `vpcEndpointId`), read by [Stage 10](stage-10-orchestration-promotion.md) step 0.5 on 2026-10-23; a Glue job on a Sandbox project's VPC connection is the same engine, and 6d decision 11 kept Sandbox's endpoint on 2026-10-24 | 8.2 |
| iii | Does the `dnf` path work through the gateway endpoint with no NAT route, is the 9.3 allow-list complete, and do the AMI's repo files use the default S3 mirrorlist rather than `cdn.amazonlinux.com`? **Yes, 2026-08-16**: `dnf makecache` succeeded from a tier with no default route, and the policy denied an equally public bucket it does not name (200 / 403). The package downloads were measured by Stage 4 verification (i) on 2026-08-17: the WireGuard host's user data installed through the gateway endpoint alone in 35 seconds | 9.3 |
| iv | Does a second `apply` of `production/foundation/` add the accepters and authorizations without touching what pass 1 created? **Yes, 2026-08-16**: `32 added, 0 changed, 0 destroyed`, and a re-plan of all three slices read `No changes` | pass 2 |
| v | Do the AZ mappings differ between accounts, so that peering traffic crosses AZs? **No.** The name→zone mappings are identical in every profiled account (open question 3, 2026-08-12; Sandbox and Production re-read 2026-10-17: `a` → `usw2-az2`, `b` → `az1`, `c` → `az3`, `d` → `az4`), and every VPC pins `usw2-az1`/`usw2-az2`, so a same-AZ path exists at both ends of both peerings. Placement, read 2026-10-17: GitLab, the WireGuard host and the proxy sit in `usw2-az1`, and both Sandbox SageMaker domains span `usw2-az1` and `usw2-az2`, so a space placed in `usw2-az2` reaches GitLab across AZs | 1.5 |
| vi | Does deleting the stack instances from `AWSControlTowerBP-VPC-ACCOUNT-FACTORY-V1` (`RetainStacks` off) remove everything the vend created? **Yes, 2026-08-16**: every stack read `DELETE_COMPLETE` from its own account, `Policy Canary` included, no VPC remained, and the flow-log log group went too (the stack owns it, no `DeletionPolicy: Retain`) | 0.2 |
| vii | Does the Route 53 association authorization persist after the association completes? **Answered by the documentation, 2026-08-16**: it persists until deleted; deleting it is recommended, does not affect the association, and a re-association needs a fresh one. `list-vpc-association-authorizations` on both zones showed exactly the four rows Terraform held | 4.5 |

## Risks

- Everything in `foundation/` is `[P]`: a CIDR or subnet layout is changed by rebuilding the VPC, in an
  account somebody is working in.
- The step 9 failure mode is silent: a wrong endpoint policy shows as a package manager hanging, not as an
  `AccessDenied` anyone reads.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
