# NETWORK.md — the network topology, as built

| | |
|---|---|
| **What this is** | One picture of every network this project builds: five VPCs and their address plan, every element that holds an internal address, the route tables, **the estate's single internet egress** and the explicit proxy that is it, the VPN, the DNS layer with its association matrix, and the security groups — and the two questions the picture answers: **how a SageMaker app sees the internet**, and **what can reach a SageMaker app** |
| **What it is not** | A procedure. Connecting a device and the session's up/down order: [`plan/runbooks/client-vpn-proxy-configuration.md`](plan/runbooks/client-vpn-proxy-configuration.md); the VPN host itself, building an image, applying a slice: [`plan/runbooks/vpn.md`](plan/runbooks/vpn.md), [`../gitlab/awsds/dev-env/README.md`](../gitlab/awsds/dev-env/README.md), [`plan/runbooks/terraform-changes.md`](plan/runbooks/terraform-changes.md). The design argument is [`plan/architecture.md`](plan/architecture.md); the build steps are [`plan/stages/stage-03-networking.md`](plan/stages/stage-03-networking.md) and [`plan/stages/stage-04-vpn.md`](plan/stages/stage-04-vpn.md). Whether a reading is *expected* is [`AWS_STATE.md`](AWS_STATE.md)'s invariants and exceptions, and the slice tree is [`plan/conventions.md`](plan/conventions.md)'s |
| **Kept true, and how** | **Reviewed in the same sitting as any change to a network-bearing slice or module** — the rule is `CLAUDE.md`'s upkeep table, and §2.1 below is the list this file must keep naming. **`./scripts/check-network-doc.py` decides the mechanical half**: every allocated CIDR, every per-tier subnet **recomputed from the `vpc` module's own arithmetic**, and every slice that declares a network object or calls a network module has to appear here. Whether a sentence is still *true* is the reading, which no check makes; the **measured** date in the row below is what a reader compares against `aws/output/` |
| **Where each fact comes from** | Two kinds, marked throughout. **As code** — read from [`../terraform-modules/vpc/`](../terraform-modules/vpc/main.tf), [`../terraform-modules/vpc-egress/`](../terraform-modules/vpc-egress/endpoints.tf), [`../terraform-modules/wireguard/`](../terraform-modules/wireguard/main.tf), [`../terraform-modules/sagemaker-prereqs/`](../terraform-modules/sagemaker-prereqs/blueprints.tf) and the `foundation/`, `egress/`, `vpn/`, `tooling/`, `runners/`, `probes/` and `sagemaker/` slices under [`../terraform-live/`](../terraform-live/README.md); the address allocation from [`../scripts/tfhygiene/backend.py`](../scripts/tfhygiene/backend.py). **Measured** — read back from the accounts on **2026-09-07** with `./aws/networking.py`, `./aws/proxy.py`, `./aws/vpn.py`, `./aws/dns-allowlist.py` and direct read-only `describe-*` calls, as the infrastructure user. A measured value that is `[E]` or `[D]` describes **that session**, never the design — §13 says which |
| **Written** | 2026-08-23, Claude, at the user's request; rewritten 2026-09-07 at [6c](plan/stages/stage-06c-networking-hub.md) step 6.7 from the readings. Stable ids (`D38`, `INT-22`, `NT-12`, `Lesson 44`) are the references; section numbers in other files are not |

---

## 0. Rules for reading this picture

1. **Every fact is marked `[as code]` or `[measured]`.** A `[measured]` value that describes an `[E]`
   or `[D]` object describes **that session**, never the design: endpoint ids, instance ids and
   private addresses are new on every rebuild, and §13 says which session this one was.
2. **Reach is an intersection.** A route, a security group, a proxy allow-list and an endpoint policy
   are four independent gates, in four different slices, and traffic needs all four (Lesson 28). No
   single file answers *"can X reach Y"*, this one included.
3. **What is absent is often the control.** There are five peerings and there could be ten; there is
   no default route in any spoke; `prod.awsds.internal` is not associated with Sandbox. Each absence
   is deliberate and named where it matters.
4. **A network fact is re-measured, never re-imagined.** This file is written from readings taken in
   one sitting, with the instruments named in §14.

---

## 1. The address plan  `[as code]`

The one table is [`scripts/tfhygiene/backend.py`](../scripts/tfhygiene/backend.py)'s `VPC_CIDRS`, keyed
by **(account, slice)** since Stage 6c: Production holds three VPCs, so a per-account key cannot express
the plan.

| VPC | CIDR | Account | What it holds |
|---|---|---|---|
| Sandbox 1 | `10.20.0.0/16` | Sandbox | SMUS project apps, the probes |
| **VPC-SharedServices** | `10.30.0.0/16` | Production | GitLab, Pages, the build runner — *the VPC Stage 3 built, re-labelled at 6c step 1.1* |
| **VPC-Networking** | `10.31.0.0/16` | Production | **the only internet gateway that serves a host**; the WireGuard host; the Squid proxy |
| **VPC-Workloads** | `10.32.0.0/16` | Production | the production SageMaker runtime, MWAA Serverless workers; Stage 9's proof job ran in it on 2026-10-23 |
| Staging | `10.50.0.0/16` | Staging | the runtime target — **the CIDR is inherited, not re-cut**: a VPC CIDR is immutable, and the `[P]` gateway-endpoint ids the lake names survive with it |
| WireGuard peers | `10.90.0.0/24` + `fd90::/64` | — | in **no** route table except VPC-Networking's public tier (`NT-4` asserts both halves) |

`10.40.0.0/16` is released and stays unallocated. `10.60.0.0/16` is reserved for the `shared` platform
account D38's trigger names. Data Governance holds no VPC (D22): `10.70.0.0/16`, its lake-publishing
pilot's from 2026-10-26, was destroyed with the pilot on 2026-12-02 (Stage 6f step 11.12) and belongs
to nobody. `10.16.0.0/13` remains the Sandbox supernet, and the rule for the next
unit is *the lowest free `/16`* in it.

**The tiers, recomputed by the `vpc` module from each VPC's `/16`** `[measured, and they match]` —
every VPC has the same six subnets, two AZs × three tiers, anchored on AZ `zone_id`:

| tier | what makes it that tier |
|---|---|
| **private** | the peering routes and the gateway endpoints — **no default route, in any VPC** |
| **isolated** | the gateway endpoints and **nothing else, ever** |
| **public** | a default route to an internet gateway — and only in VPC-Networking does anything sit in it |

Written out — **az1 · az2** in each column. `check-network-doc.py` compares this table against the
module's arithmetic:

| VPC | private | isolated | public |
|---|---|---|---|
| **Sandbox** | `10.20.0.0/18` · `10.20.64.0/18` | `10.20.128.0/20` · `10.20.144.0/20` | `10.20.160.0/24` · `10.20.161.0/24` |
| **VPC-SharedServices** | `10.30.0.0/18` · `10.30.64.0/18` | `10.30.128.0/20` · `10.30.144.0/20` | `10.30.160.0/24` · `10.30.161.0/24` |
| **VPC-Networking** | `10.31.0.0/18` · `10.31.64.0/18` | `10.31.128.0/20` · `10.31.144.0/20` | `10.31.160.0/24` · `10.31.161.0/24` |
| **VPC-Workloads** | `10.32.0.0/18` · `10.32.64.0/18` | `10.32.128.0/20` · `10.32.144.0/20` | `10.32.160.0/24` · `10.32.161.0/24` |
| **Staging** | `10.50.0.0/18` · `10.50.64.0/18` | `10.50.128.0/20` · `10.50.144.0/20` | `10.50.160.0/24` · `10.50.161.0/24` |

---

## 2. Every element that holds an internal address  `[measured 2026-09-07]`

| Element | Where | Address | Layer · slice |
|---|---|---|---|
| **WireGuard host** `awsds-prod-vpn`, `t3.nano`: D4's default, which governs again since 2026-11-22 (#356, Stage 12 decision due 4) after `t3.medium` from 2026-11-21 | VPC-Networking · public · az1 | `10.31.160.195`, read 2026-11-22 (moves with every replacement) + the `[P]` Elastic IP **`52.89.212.1`**; `wg0` at `10.90.0.1/24` **and `fd90::1/64`** | `[D]` `production/vpn/` |
| **Squid proxy** `awsds-prod-proxy`, `t3.small`, the slice's default since 2026-11-21 | VPC-Networking · public · az1 | `10.31.160.128`, read 2026-11-22 (moves) + the instance's own public address, new at every start (6g decision 1): `35.90.250.102` 2026-09-17, `52.10.244.25` 2026-09-18, one instance across both | `[D]` `production/proxy/` |
| `vpn.awsds.internal` · `proxy.awsds.internal` | the apex zone | the two **private** addresses above | `[D]`, in each host's own slice |
| **Gateway endpoints** S3 + DynamoDB | all five VPCs — no ENI | none: their **ids** are the INT-05 anchors, the only endpoint ids a policy may name | `[P]` each `foundation/`·`networking/`·`workloads/` |
| **Interface endpoints** | private · **az1 only** (D9) | one ENI each, new on every `make up` | `[E]` the four `egress/` slices |
| **SMUS project app ENIs** | Sandbox · private · both AZs offered | one per running app | created by the blueprint, not by this repository |
| **Probe hosts** | Sandbox/Production, private + isolated | `[E]`, new every session | `[E]` `sandbox/probes/` and `production/probes/` |
| **GitLab** `awsds-prod-gitlab` | **VPC-SharedServices · private** · az1 | one primary private IPv4, kept across stop/start; `gitlab.awsds.internal` and `*.awsds-pages.internal` both carry it (Stage 7 step 1.4) | `[D]` `production/tooling/` |
| **Build runner** `awsds-prod-runner` | **VPC-SharedServices · private** · az1 | `[E]`, new every `make gitlab-up BUILD=1` (Stage 7 step 6.1 and decision 5) | `[E]` `production/runners/` |
| **Deploy runner** `awsds-prod-runner-deploy` and **test runner** `awsds-prod-runner-test` | **VPC-SharedServices · private** · az1 | `[E]`, new every `make gitlab-up` (Stage 8 step 4.3 and decision 11) | `[E]` `production/runners/` |
| **Redshift Serverless workgroup** `awsds-sandbox-warehouse` | Sandbox · **private · both AZs** | ENIs in both private subnets, new on every `make up ENV=sandbox GROUPS=redshift`; reached at `awsds-sandbox-warehouse.<accountId>.us-west-2.redshift-serverless.amazonaws.com:5439`, a name the service derives and which resolves to those ENIs — **no interface endpoint is involved in the 5439 path**. From a space on 2026-10-10 it answered two private addresses, the workgroup's own managed-endpoint ENIs, never the `redshift-serverless` API endpoint's | `[E]` `sandbox/warehouse-compute/`, security group `[P]` in `sandbox/warehouse/` |
| **Redshift Serverless workgroup** `awsds-prod-warehouse` | **VPC-Workloads · private · both AZs** | **the namespace since 2026-10-23; the workgroup raised 2026-10-24 00:23 to 00:47 UTC for Stage 9 9.3, and 2026-10-25 01:38 to 06:12 UTC for v0.4.2's DDL, load and datashare** (step 9.1): ENIs in VPC-Workloads' two private subnets, new on every `make up`, reached at `awsds-prod-warehouse.<accountId>.us-west-2.redshift-serverless.amazonaws.com:5439` from the jobs' security group and, since 2026-11-12, from the deployment project's, whose Glue job loads it since 2026-11-16 (Stage 19 step 4.11); the deploy runner has no path to it, VPC-SharedServices and VPC-Workloads not peering, so its door is the Data API (Stage 9 9.4) | `[E]` `production/warehouse-compute/`, security group `[P]` in `production/warehouse/` |

**No NAT gateway appears in this table, in any VPC** ([D38](plan/decisions/D38-single-egress-hub.md)).

### 2.1 Which slice puts each of those on the network

*The list `./scripts/check-network-doc.py` requires this file to keep naming.*

| Slice | Layer | What it puts on the network |
|---|---|---|
| `sandbox/foundation/` · `staging/foundation/` | `[P]` | one VPC 3×2, its gateway endpoints, its flow log, the per-account child zone |
| `production/foundation/` | `[P]` | **VPC-SharedServices**, the `awsds.internal` **apex** and `awsds-pages.internal`, the cross-account authorisation for the apex, four peering ends |
| `production/networking/` | `[P]` | **VPC-Networking** — the only IGW that serves a host — both hub security groups, the WireGuard Elastic IP, the proxy's allow-list parameter and access log, the zone associations that make the hub resolve everything |
| `production/workloads/` | `[P]` | **VPC-Workloads** and `prod.awsds.internal` |
| `production/vpn/` | `[D]` | the WireGuard host, `wg0` (both families), the `10.90.0.0/24` return route, `vpn.awsds.internal` |
| `production/proxy/` | `[D]` | the Squid host with its own public address, `proxy.awsds.internal`, the reconfigure association |
| `sandbox/egress/` · `staging/egress/` · `production/egress/` · `production/workloads-egress/` | `[E]` | interface endpoints; in the two **compute** VPCs and VPC-Workloads, the DNS Firewall |
| `sandbox/probes/` · `production/probes/` | `[E]` | the throwaway hosts that measure what a `describe` cannot |
| `production/tooling/` | `[D]` | the GitLab host, its data volume, the `gitlab.awsds.internal` and `*.awsds-pages.internal` records, GitLab's security group **and the runners' group**, declared here so GitLab's HTTPS rule never names an `[E]` object (Stage 7 steps 1.2, 1.4) |
| `production/runners/` | `[E]` | the build, deploy and test runners, in the group `tooling/` declares - and no route at all, like the buildbox the build runner replaced at Stage 7 step 6.5 |
| `sandbox/sagemaker/` | `[P]` | **no network object of its own** — it hands the blueprint the VPC, the private subnets and their zone ids, which is what makes every project app land where §5 describes |
| `staging/studio/` · `production/studio/` | `[P]` | **no network object of its own**, applied 2026-11-11 ([Stage 19](plan/stages/stage-19-smus-native-data-product.md) step 4.4): each hands the deployment project's blueprints the account's compute VPC and its private subnets, Staging's `foundation/` VPC and Production's VPC-Workloads. A project environment there creates a security group of its own and a Glue network connection per subnet, which a workflow's worker, its Glue job and its processing job use: `deploy-staging`'s and `deploy-production`'s exist since 2026-11-11 (step 4.6; §9) |
| `production/sagemaker/` · `staging/sagemaker/` | `[P]` | the job security group `awsds-<env>-jobs` and the Glue network connection on the first zone's private subnet, in VPC-Workloads and Staging's VPC (Stage 9 decision 12 (a), applied 2026-10-22): every pipeline-submitted Glue and SageMaker job runs in it |
| `sandbox/warehouse/` | `[P]` | the warehouse's **security group** and one ingress rule per admitted SMUS project. The group is here rather than in the compute slice because it is free and is referenced by the workgroup rather than the reverse, so it survives a `make down` unattached |
| `sandbox/warehouse-compute/` | `[E]` | the **workgroup**, which is what puts ENIs in the two private subnets. Destroyed by `make down ENV=sandbox`: Redshift Serverless has no pause, so *off* means *absent* |
| `production/warehouse/` | `[P]` | **applied 2026-10-23** (Stage 9 step 9.1): the governed warehouse's **security group** `awsds-prod-warehouse` and its ingress rules: TCP/5439 from the jobs' group `awsds-prod-jobs`, group-to-group, with the matching egress rule on `awsds-prod-jobs` since 2026-10-25 (Stage 9 9.4), and TCP/5439 from the deployment project's security group, **applied 2026-11-12** (`sgr-021fb49c3c05b5697`, Stage 19 step 4.11); the group is here for Sandbox's reason, free and referenced by the workgroup, so it survives a `make down` unattached |
| `production/warehouse-compute/` | `[E]` | **first applied 2026-10-24 for Stage 9 9.3's SQL (2 added at 00:23, 2 destroyed by `make down ENV=production` at 00:47 UTC)**: the governed **workgroup**, which puts ENIs in VPC-Workloads' two private subnets. Destroyed by `make down ENV=production`; raised by a sitting that uses the warehouse: 9.3's, and 2026-10-25's DDL, load and datashare with `make up ENV=production ONLY=workloads-egress,warehouse-compute GROUPS=redshift` |

---

## 3. The estate — the VPCs, their peerings, and the one way in and out  `[measured]`

```
                    the internet
                         │
                         │  the only internet gateway that serves a host (§4)
                         ▼
        ┌──────────── VPC-Networking · 10.31.0.0/16 ─────────────┐
        │  public az1:  WireGuard 10.31.160.195  Squid 10.31.160.128
        │               wg0 10.90.0.1/24, fd90::1/64
        │  the ONLY route for 10.90.0.0/24, in this VPC's public table
        └───┬──────────────┬───────────────┬──────────────┬──────┘
   pcx-039c…│      pcx-0409…│      pcx-037f…│      pcx-0145…│
            ▼               ▼               ▼               ▼
      Sandbox          SharedServices    Workloads       Staging
     10.20.0.0/16      10.30.0.0/16     10.32.0.0/16   10.50.0.0/16
            │
            └── pcx-0001…── SharedServices   (INT-09: a notebook clones GitLab)
```

**The absent peerings are the control.** Sandbox↔Staging, Sandbox↔Workloads, Staging↔SharedServices,
Staging↔Workloads and Workloads↔SharedServices do **not** exist. Nothing has to enforce that isolation —
peering is not transitive, so it is free (Lesson 44).

**`NT-11` asserts both sides of every one** `[measured]`: 5 active peerings, routed in both accounts.
A peering routed on one side only is an `active` attachment whose traffic dies in one direction with
no ICMP and no log line — the defect in the reference implementation.

**The peering routes are in the private route tables, not the isolated one**, which is why the build
host is in the private tier and why `production/probes`' isolated host is unreachable from a spoke by
construction.

---

## 4. The route tables  `[measured]`

| Route table | What is in it | What is NOT |
|---|---|---|
| **VPC-Networking · public** | `0.0.0.0/0` → IGW · the two gateway prefix lists · **`10.90.0.0/24` → the WireGuard ENI** | — |
| **every other public tier** | `0.0.0.0/0` → that VPC's IGW · the gateway prefix lists; `workloads-public` carries no default route (read 2026-10-17) | nothing reaches those IGWs: no host sits in those tiers |
| **every private tier** | the peer VPCs' ranges via peering · the gateway prefix lists | **no `0.0.0.0/0`, in any account** — design B in one line |
| **every isolated tier** | the gateway prefix lists, and nothing else, ever | no peering route, no default |

**The single exception in the estate is the `10.90.0.0/24` line**, safe because it never leaves one
VPC: it gives Squid a **per-device** source address instead of one blur. `NT-4` asserts it both ways —
the one `10.90.0.0/24` route inside the hub, and its absence everywhere else.

---

## 5. How a SageMaker app sees the internet  `[as code + measured]`

Three paths, and reading them apart is what makes a failure diagnosable.

| destination | path | cost |
|---|---|---|
| **AWS APIs with an endpoint** | this VPC's interface endpoints, private DNS on | 0.010/h each + 0.010/GB |
| **S3 and DynamoDB** | the `[P]` **gateway** endpoints, by prefix-list route | **free**, and this is where an ECR pull's layers come from |
| **the internet** | **as a client of the proxy**, by name, over the peering | the proxy's `t3.small`; **no per-GB processing charge at all** |

**There is no fourth path.** With no default route, a name the app resolves and then tries to reach
directly has nowhere to go — which is why `NO_PROXY` is **generated per VPC** from that VPC's own
endpoint list (`vpc-egress`'s output) rather than written: a blanket suffix would send a service with
no endpoint into a timeout with no message, where the proxy gives a **403 naming the host**.

**A raw public address matches no name** (`TM-01`, controlled since 2026-11-22). The plane's
`dstdomain` carries `-n` since the proxy's replacement of 2026-11-21, so Squid no longer matches a request
naming an address by the name a reverse lookup of it returns, and the address falls to `deny all`. Without
the flag it did: on 2026-11-21, from a space, `CONNECT 54.213.164.60:443`, an address of
`airflow-serverless.us-west-2.api.aws` whose record is `ec2-54-213-164-60.us-west-2.compute.amazonaws.com`,
read `200 TCP_TUNNEL` while that name is refused. On 2026-11-22 the same request read `403 TCP_DENIED`
with the record unchanged, beside `pypi.org`'s `200` from the same space.

**The names come from the endpoints, not from the service roster** (`vpc-egress-v0.11.1`, 2026-09-09).
A service has one canonical private DNS name; an endpoint answers for **several**, and the bypass list
has to carry all of them or the ones it misses stop being bypassed. Measured in Sandbox: **16 of 18**
interface endpoints answer for at least one name beyond the canonical one, and the list went from **28
entries to 50** the day it was repaired — `datazone.<region>.api.aws` beside
`datazone.<region>.amazonaws.com`, **four** names for `sagemaker.studio`, and
`streaming-logs.<region>.amazonaws.com`, which is a different *label* that no suffix rule covers.
That reading is 2026-09-09's and stays as measured. `bedrock` and `bedrock-runtime` were always-on
from 2026-09-12 to 2026-10-09 and are the `bedrock-base` optional group since, so `no_proxy` carries
their names only in an apply that names the group. What a process inside a space reads is the dated
literal in the image (6d decision 8), and since 2026-10-10 it carries **every** optional group's names
(70 entries, `default-v0.5.0` onward), so no `GROUPS=` value sends a group's calls out through the
proxy, and a group left off times out on its names instead. That literal is generated too: the second
output, `no_proxy_all_groups` (`vpc-egress-v0.17.0`), reads every declarable service's names from the
endpoint-service catalog at plan time, which returns the names `dns_entry` carries (compared on seven
services, 2026-10-10), so it is the same whatever `GROUPS=` an apply named. The `mlflow` group of
`vpc-egress-v0.18.0` (Stage 17) is inside the 72 entries of `default-v0.9.1` (`DE-5`, 2026-10-25): the
MLflow plugin's host, `mlflow.sagemaker.<region>.app.aws`, is under `.app.aws`, which the proxy refuses
to a space with a 403, so an image without the name loses the call (Stage 17 decision 4). The `mwaa`
group, reserved and empty until `vpc-egress-v0.19.0` (2026-10-26), carries `airflow-serverless`, whose
only name is `airflow-serverless.<region>.api.aws`: without the endpoint a space's MWAA Serverless calls
reach the proxy and are refused, `403 TCP_DENIED` five times for the CI/CD CLI's `CreateWorkflow` on
2026-10-26, so a session that deploys from a space is `make up ENV=sandbox ONLY=egress GROUPS=mwaa`. The
name is in the image's literal since `default-v0.10.0`.

**Sandbox's always-on set is eleven endpoints since `vpc-egress-v0.20.0`** (written 2026-12-03).
`sagemaker.studio`, `ecr.api`, `ecr.dkr`, `ec2` and `secretsmanager` left it, idle in CloudTrail's
`vpcEndpointId` and in `AWS/PrivateLinkEndpoints` over the 33 sessions from 2026-09-07 to 2026-11-24,
and `sagemaker.runtime` and `s3tables` became the groups `sagemaker-runtime` and `s3tables`.
`no_proxy_all_groups` loses the five services' 13 names, 60 entries, and the house image carries the
same 60 since `default-v0.11.0` (version 13, 2026-12-03), so a space's call to one of the five goes to
the proxy. A space on version 12, whose literal carries 73, keeps it until its project takes the pin
(*Update project*) and the space restarts; its call to one of the five bypasses the proxy and finds no
endpoint: it times out, or fails to resolve under `sagemaker.aws`, which left the firewall's list with
the endpoint. `DE-5` read version 13 at 60 names on 2026-12-03, and `DE-3` and `GM-4` pass.

**A missing entry fails two different ways and only one of them is visible:**

| the missing name's family | what Squid does | what arrives |
|---|---|---|
| `.api.aws`, `.app.aws`, `.on.aws` | on no compute plane — **403** | nothing; the tool reports a refusal naming the host |
| `.amazonaws.com` | **on** the plane — **200** | a **public** call out through the hub's IGW, carrying neither `aws:SourceVpc` nor `aws:SourceVpce` |

That second row is the fail-open **S3 and DynamoDB are hand-named against**: a *gateway* endpoint has
no private DNS at all, so no reading can produce them, and omitting them sends every S3 call to Squid.
**Eight of the twenty-nine service names of 2026-09-07 were also not derivable from their token** — `ecr.dkr` answers
on `*.dkr.ecr.<region>.amazonaws.com`, `emr-dashboard` on `*.emrappui-prod.…` — which is why none of
this is written by hand. A **wildcard** name is emitted in **both** spellings, bare and dot-prefixed,
because the clients disagree about which one covers a subtree.

**Amazon Q is the one AWS dependency of a space that `NO_PROXY` cannot keep private.** Its endpoint
service, `com.amazonaws.us-east-1.codewhisperer`, exists in `us-east-1` alone, and AWS PrivateLink's
cross-Region catalog read from `us-west-2` (`describe-vpc-endpoint-services --service-regions
us-east-1`, 2026-10-18) offers 92 `us-east-1` services and not this one. So the extension's calls take
the third path, by name: on 2026-09-12 every name it used, `codewhisperer.us-east-1.amazonaws.com` and
`aws-language-servers.us-east-1.amazonaws.com` among them, was `200 TCP_TUNNEL` through the compute
plane's `.amazonaws.com` entry, and `q:SendMessage` reached CloudTrail `us-east-1` from the proxy's
address with no `vpcEndpointId`. The call is refused today by the Control Tower Region ceiling, not by
the network, and the path stays the same whichever way 6d decision due 9 goes (6d step 10.1).

---

## 6. What can reach a SageMaker app  `[as code]`

**Nothing from the internet, by construction**: no public address, no route from a public tier, no
load balancer. From inside the estate, reach needs a peering **and** a security-group rule **and**,
for anything crossing the proxy, a plane on its allow-list. The absent peerings do most of the work.

**The proxy is not a way around them.** `http_access deny to_private` is the **first** rule in
`squid.conf`, above every allow, so a client that asks the proxy for a private address gets a
**403** — measured from two different source planes. Without that rule the proxy would be an L7
bridge between VPCs the peering matrix deliberately keeps apart.

---

## 7. The tunnel — what a packet from a laptop reaches, by profile  `[measured 2026-09-07/08]`

**Two client profiles** (`objectives.md`; 6c pass 8): the same device, the same key, one `AllowedIPs`
line apart. The cloud side is identical under both — the difference is what the laptop sends into the
tunnel — and it was measured from both ends on 2026-09-08 (6c steps 8.3 and 8.4).

| | **monitored** — `AllowedIPs = 0.0.0.0/0, ::/0` | **split-tunnel** — the five VPC CIDRs + `10.90.0.0/24` |
|---|---|---|
| **in** | UDP/51820 to `52.89.212.1`, the estate's **one** world-open rule | the same |
| **the private space** | through the tunnel | through the tunnel — the same six routes, on the `utun` |
| **out of the host** | the `FORWARD` chain accepts **RFC1918 only** and REJECTs the rest with `icmp-admin-prohibited`; a second rule REJECTs **all** forwarded IPv6 — **never reached** (measured 2026-09-07): the host has no IPv6 route, so a tunnelled IPv6 packet is answered *no route* before the chain (`Icmp6OutDestUnreachs` 17197 by 2026-09-08, the rule's counter 0) | **never exercised**: nothing bound for the internet enters the tunnel — `REJECT` **82009 → 82009** across a deliberate burst (four public sites, an IPv6 attempt, three names, two proxied calls), every ICMP counter flat |
| **the internet** | only through the proxy, by name, on the `tunnel` plane | the laptop's own uplink — any protocol, both families, **unmonitored, by decision**: `https://1.1.1.1` answers in 10 ms, `checkip` prints the laptop's address |
| **the masquerade** | everything except traffic bound for the **public tier** — so Squid's log carries `10.90.0.2`, the **device**, not the host | the same — the proxy is still there for whoever asks, and `checkip` through it prints the proxy's current address, never the laptop's |
| **DNS** | the hub's `.2`, every query | the same, **every query**: the App Store client applies a `DNS` line to all of them whatever `AllowedIPs` says (`scutil --dns`: the tunnel's resolver first, no domain restriction) |
| **an AWS call, any permission set** | through the proxy, because everything is | **direct**: no permission set tests the caller's network (read back 2026-09-17 on the nine provisioned persona roles, Stage 6g step 1.3; D39). Measured off the tunnel 2026-09-18 (6g step 1.4): `describe-log-groups` answers, and `list-buckets` is now the set's own *implicit* deny — on 2026-09-08 the same call was an **explicit** deny, `DenyControlPlaneOffVpn`'s, the statement 6g deleted. The monitored half, measured the same day, answers the same through the proxy (6g step 1.4) |
| **the laptop's routes** | the tunnel's default is primary in both families | the `utun`'s default carries the **`I`** flag in both families — interface-scoped, inert; `en0` keeps the primary |

The refusal is real and the sender usually cannot see it. `curl https://1.1.1.1` from a client
read as a **timeout** twice and as `Couldn't connect … after 194 ms` once (2026-09-07): the host
rejects — 27681 packets by 16:54 UTC — but **rate-limits the ICMP it answers with, per destination**,
and a laptop's refused background traffic starves the bucket: 4366 ICMPs sent, **23318 suppressed**
(`OutRateLimitHost`). When one gets through, macOS honours it at once. The evidence lives in the
counters on the refusing side (Lesson 55): the `REJECT` rule and `/proc/net/snmp`'s `Icmp` line, both
in `./aws/vpn.py --on-host`.

**The client's IPv6 enters the tunnel and is rejected there, since 2026-09-07.** `AllowedIPs = ::/0`
was **inert** without a matching `Address` line, so every IPv6-capable application was leaving outside
the tunnel, the proxy and the access log. The ULA closes that; it is **not** a control against the
device's owner (Lesson 56, `runbooks/vpn.md` §C6).

---

## 8. Endpoints and their policies — the trusted-networks axis  `[as code]`

Every interface endpoint carries the same document: **this organization's principals, and the AWS
services acting as themselves**. `aws:ResourceOrgID` is deliberately absent — through these endpoints
pass calls whose *resource* is AWS-owned (public base images, JumpStart artifacts) — and the resource
axis has its own control where it is load-bearing: the **S3 gateway policy** with its enumerated
bucket allow-list. One of its AWS-owned families is measured rather than documented:
`mwaa-serverless-code-files-*-<region>-prod`, the bucket a MWAA Serverless worker's environment
preparation reads a workflow's code from, as `airflow-serverless.amazonaws.com`, through this endpoint
(`vpc-v0.4.0`: Sandbox since 2026-10-11, 6i decision 7, and Staging since 2026-10-19, for Stage 18's
4.4, whose two runs that day passed the preparation; Production's `foundation/` and `networking/` are on `vpc-v0.3.1` and lack it, `workloads/` is on `vpc-v0.4.0` since 2026-10-22 for Stage 10 1.2, and `EG-4` reads it as `mwaa-code`). A refusal by this policy is visible only
as a CloudTrail network activity event with `errorCode` `VpceAccessDenied`. The trail 6i built to record
them, `sandbox/endpoint-audit/`, ran from 2026-10-11 to 2026-10-12 and is recoverable from `c0baddd`.

**The endpoint ids are `[E]` and anchor nothing.** The ids a policy may name are the `[P]` **gateway**
endpoints', and the condition a policy may carry is `aws:SourceVpc`.

**Every endpoint a VPC pays for must be resolvable in it** — `vpc-egress-v0.8.0` fails the plan
otherwise, naming the endpoint. The case that forced it: `sagemaker.studio` answers on
`*.studio.<region>.sagemaker.aws`, a TLD neither `*.amazonaws.com` nor `*.api.aws` covers.

---

## 9. Security groups  `[measured]`

| group | admits |
|---|---|
| `awsds-prod-vpn` `[P]` | UDP/51820 from `0.0.0.0/0` — **the estate's one world-open rule** |
| `awsds-prod-proxy` `[P]` | TCP/3128 from the four spoke CIDRs **and the tunnel range**, and nothing else |
| `awsds-<env>-endpoints` `[P]` | TCP/443 from that VPC's own range |
| `awsds-prod-gitlab` `[D]` | TCP/443 from **three sources and nothing else** (Stage 7 step 1.2): the WireGuard host's group `awsds-prod-vpn` — a same-account, cross-VPC group reference over the peering, since the host masquerades every tunnel packet not bound for the proxy and a laptop arrives as its address; the Interactive **private tiers** by CIDR (`10.20.0.0/18`, `10.20.64.0/18` today, generated from the allocation table), where a SMUS project's app ENI is the source of the INT-09 clone; and the runners' group. No port 22, no port 80 |
| `awsds-prod-runner` `[E]`-attached, `[D]`-declared | **nothing** — no ingress rule at all; declared in `production/tooling/` and attached by `production/runners/` to all three runners |
| the probe groups `[E]` | no ingress; egress scoped to the peers the **peering matrix** generates |
| `awsds-prod-jobs` · `awsds-staging-jobs` `[P]` | TCP from **its own group**, every port: Glue's requirement for a connection's group, so a job's driver and executors reach each other. Egress to its own group, TCP/443 to the VPC's interface-endpoint group and TCP/443 to the S3 prefix list, and in Production TCP/5439 to the warehouse's group `awsds-prod-warehouse`, a rule `production/warehouse/` writes beside its ingress (applied 2026-10-25, Stage 9 9.4: the load job's connection timed out without it). Applied 2026-10-22 (Stage 9 decision 12 (a)); the governed warehouse's `5439` ingress names it (Stage 9 step 9.1) |
| `datazone-<project>-dev`, blueprint-made, one per deployment project: Staging's and VPC-Workloads' measured 2026-11-11 | all traffic from itself; outbound all to `0.0.0.0/0`, which the subnets' routes narrow to the VPC itself, its interface endpoints, the S3 and DynamoDB gateways and, over the peering, VPC-Networking, whose proxy refuses these two ranges everything (the planes `production-workloads` and `staging-foundation`, no entry); routes read 2026-11-11 on both targets' subnets. The `Tooling` environment creates it outside Terraform ([Stage 19](plan/stages/stage-19-smus-native-data-product.md) step 4.6), with two Glue network connections, one per private subnet |
| `awsds-sandbox-warehouse` `[P]` | TCP/5439 from **an admitted SMUS project's own security group**, group-to-group, one rule per project — **never a CIDR**, which would admit every ENI in two /18s including every other project's apps. **No egress rule at all**: nothing in this design has the warehouse originate a connection, and the day `COPY` is granted (5b decision 5) is the day one is written with a named destination. With no project admitted the group has **no ingress rule**, which is the state Stage 5b pass 1 applied in. **One rule since 2026-09-21**, for project `avhvbqn37ty7m8` (6h 2.3), exercised from a space on 2026-10-10 (6h 3.3): the socket's local address inside the container read `169.255.254.3`, not a VPC address, and the group-to-group rule admitted the connection. **A second rule from 2026-11-22 to 2026-12-04**, `sgr-0a6a5eee6dd9bb596` from `datazone-4gqfau9xuo6e4w-dev` (`test-experimentation`, in the workgroup's VPC), by 6h decision 8 (a)'s standing answer, applied at the Sandbox warehouse sitting's 6h step 7 and exercised the same hour from that project's space (6h 5.2b): `5439` open, the session on `sandbox`. 6f 10.2's apply removed it on 2026-12-04 at 17:38 UTC, ahead of the project's deletion; it reads `NotFound` since, and `sgr-04e23a7b3a5b2e198`, from `eighth-experimentation`'s group, is the group's one ingress rule. The wide tag opens no port: from `app-dbt-dev`, outside the map, the socket to `5439` timed out the same day (6h 5.1's after half) |
| `awsds-prod-warehouse` `[P]`, `sg-0f018ef6c4848a9a3` since 2026-10-23 | TCP/5439 from **the jobs' group `awsds-prod-jobs`**, group-to-group and never a CIDR: the two subnets also hold the MWAA Serverless workers (Stage 10), and a CIDR would admit them (Stage 9 step 9.1). **No egress rule at all**, for Sandbox's reason. 6h's per-project layer does not exist here. The deployment project Production holds since 2026-11-11 is admitted since 2026-11-12 by a rule of its own (`sgr-021fb49c3c05b5697`, read back that day beside the jobs' rule), TCP/5439 from its security group `datazone-<project>-dev`, group-to-group: the warehouse workflow's job runs on the project's Glue connections, which carry that group (Stage 19 step 4.11, decision 16 (b)). The project's group admits itself inbound and every destination outbound (read 2026-11-12), so the path needs no egress rule |

**The second world-open rule closed on 2026-09-08 (6c step 6.5)**: `awsds-sandbox-vpn` is destroyed,
the estate holds **one** world-open rule again, and `VP-3` reads **every** account's security groups to
say so (Lesson 31).

---

## 10. DNS — who resolves what  `[measured 2026-09-07]`

**The association matrix is the design** (INT-22). A private zone answers for its **whole subtree**, and
a VPC resolves a zone only by being associated with it — *"you cannot query the Amazon DNS server in a
peer VPC"*.

| Zone | Associated with | Why |
|---|---|---|
| **`awsds.internal`** (apex) | **all five VPCs** | the shared names — `gitlab` (an A record to the GitLab host since Stage 7 step 1.4), `proxy`, `vpn` — and the `[E]` probe records |
| `sandbox.awsds.internal` | Sandbox, VPC-Networking | per-account names, plus the client plane |
| `staging.awsds.internal` | Staging, VPC-Networking | as above |
| `prod.awsds.internal` | the three Production VPCs | **deliberately not Sandbox or Staging** |
| `awsds-pages.internal` | VPC-SharedServices, VPC-Networking | Pages keeps a sibling apex for the cookie-scope reason D36 gives; `*.awsds-pages.internal` is an A record to the GitLab host since Stage 7 step 1.4, so a Pages site resolves from the tunnel and the runners and from no spoke's compute (4.2) |

**`NT-12` reads this table against AWS and is two-sided**: 5, 2, 2, 3, 2 associations **and no
others**. An *extra* association is a spoke resolving into a plane the matrix keeps it out of — the
half no expected-direction test would find.

**The client plane resolves at VPC-Networking's `.2`**, which carries no interface endpoint with
private DNS — measured from the tunnel on 2026-09-07 (6c step 6.2). `agent.datazone.us-west-2.api.aws`
answered three **public** addresses; `<domain-id>.studio.us-west-2.sagemaker.aws` a CNAME to
`studio.us-west-2.sagemaker.aws` and three public ones. In a Chrome pointed at the proxy and nothing
else, the portal, a project, its catalog tab and a JupyterLab space opened **with no Local Network
Access prompt** — the two surfaces that demanded the grant on 2026-08-26. A private zone answers for
its whole subtree, so a client resolving through a VPC full of endpoints inherited every one of their
names (Lessons 40-43).

**The DNS Firewall** is in Sandbox's and Staging's VPCs and in VPC-Workloads (Stage 9 steps 3.3a and
4.3a), and its job is **closing the recursive resolver as an exfiltration channel** rather than
filtering the internet, which the proxy does. Sandbox's allow-list is **twelve** entries — AWS's own
namespaces and this estate's private zones. VPC-Workloads' and Staging's are **four**, AWS's namespaces
only, so `gitlab`, `proxy` and every `prod.awsds.internal` or `staging.awsds.internal` name answer
NXDOMAIN there: GitLab is in a VPC neither peers with, and the proxy refuses both planes everything.
The two carry the same interface endpoints, the jobs' set: `sts`, `logs`, `kms`, `glue`,
`lakeformation` and `sagemaker.api`, Staging's since 4.3a's re-cut (written 2026-10-22, the seven with
`secretsmanager` read `available` by the pipeline's `staging-check` on 2026-10-25) against the four
a worker called there on 2026-10-19 (Stage 18 4.4), and `lakeformation` in both for decision 12 (a)'s
jobs, which vend Lake Formation credentials from inside the VPC. Both slices also name `datazone` since
2026-11-11 (Stage 19 step 4.4), an eighth endpoint at each one's next `make up`: a deployment project's
publishing task and its Glue job's lineage posts call the domain from inside the VPC, and without the
endpoint a post read *"Network is unreachable"* (Stage 18 7.1, 2026-10-19). Both name `athena` since
2026-11-18 (Stage 20 decision 15 (a)), a ninth endpoint at each one's next `make up`: `app-dbt`'s
transform task runs dbt, which queries Athena from the deployment project's subnets, each plan of that
day reading 18 to add where 17 was. The allow-lists stay as they are, since `*.amazonaws.com.` and
`*.api.aws.` cover its names. Each shadows nothing a client needs, since no client resolves in either
VPC. The workers ran on them from both AZs' subnets, with no `ecr.*` and no `monitoring` endpoint, in
every Production app-etl and train run read on 2026-10-25 (Stage 10 verification xvi). VPC-Workloads'
slice also takes an optional group per apply since 2026-10-23,
`make up ENV=production ONLY=workloads-egress GROUPS=redshift` adding the `redshift-serverless` endpoint for
a job that calls the governed warehouse's API from inside the VPC (Stage 9 step 9.1), the way
`sandbox/egress/` takes its groups; without `ONLY=` the apply takes every Production `[E]` slice, the
warehouse's compute among them. Staging's slice takes them too
since Stage 17 step 10.5 (written 2026-11-23, created by 10.6's raises): without the variable, the value
`make up` threads was ignored there. Both name `bedrock-base` for a sitting that runs `app-genai`, and
`endpoint_action_scopes` narrows its two endpoints to the application's calls: `bedrock-runtime` to
`bedrock:InvokeModel` and `bedrock:ApplyGuardrail`, `bedrock` to the `guardrail` task's seven. Each raise
planned 20 to add where the plain `make up` plans 18 (2026-11-23, both slices down). `secretsmanager`
left both on 2026-12-03: it carried no connection in Staging's 10 sessions or VPC-Workloads' 8
(`AWS/PrivateLinkEndpoints`, read 2026-12-01), so the plain `make up` plans 17. Both move from
`vpc-egress-v0.17.0` to `v0.20.0` for Stage 17 steps 10.7 and 9.8 (written 2026-12-04, unapplied), whose
groups they take per sitting: `bedrock-agent` for `app-genai`'s knowledge base, its `bedrock-agent` door
narrowed to the `knowledge_base` and `sync` tasks' eight calls and the three `CreateKnowledgeBase` is also
authorized as, `bedrock-agent-runtime` to `bedrock:Retrieve`; `sagemaker-runtime` for `app-ml`'s endpoint,
`sagemaker.runtime` narrowed to `sagemaker:InvokeEndpoint`. A raise naming `bedrock-base` and the two
groups planned 3 to add on each slice, up with `bedrock-base` (2026-12-04).
`VPC-Networking` carries none: the proxy has to resolve.

**It was ten until 2026-09-09**, when the same reading that repaired `NO_PROXY` was pointed at this
list and found two endpoints both compute VPCs pay for hourly answering on families it did not carry:
`dkr-ecr.<region>.on.aws` (`ecr.dkr`) and `studio.sagemaker.<region>.app.aws` (`sagemaker.studio`).
Both were NXDOMAIN. `app.aws` and `on.aws` joined the list with their apexes, on the argument that put
`sagemaker.aws` there. `sagemaker.aws` left Sandbox's list on 2026-12-03 with the `sagemaker.studio`
endpoint, whose name was its one use; `app.aws` and `on.aws` stay for the `mlflow` and `emr` groups'
names. One consequence: `on.aws` also makes `dzd-<id>.sagemaker.<region>.on.aws` — the
Unified Studio domain's own URL — resolvable, which is the DNS block 6d step 8.6 could attribute to
nothing. **Resolving is not reaching**: that name has no endpoint, so it leaves as a proxy request and
comes back a 403 naming the host. The user allowed it by its exact name on 2026-11-17 (6d decision 6); it
is in `hub-anchors.tf` since 2026-11-18 and in the parameter since 2026-11-20 (version 12, the Sandbox
plane 41 entries to 42), applied with the hub down: the host carries it from the association's first run
after `make hub-up`, which `PX-3` reads.

**The proxy's filters are the estate's egress policy, and they are two kinds of list:**

| plane | source | mode | entries |
|---|---|---|---|
| `tunnel` | `10.90.0.0/24` | **`open`** — everything permitted, everything logged | 0 (a *deny* list, empty by decision) |
| `sandbox-foundation` | `10.20.0.0/16` | `allowlist` — SageMaker's | 42 † ‡ ¶ ‖ |
| `production-foundation` | `10.30.0.0/16` | **`open`** — the build plane † | 0 (a *deny* list, empty by decision) |
| `production-workloads` · `staging-foundation` | `10.32` · `10.50` | `allowlist` | 0 — **refuse everything**, by decision |

† Applied 2026-09-08 (6d steps 8.3/9.3): `0 added, 1 changed, 0 destroyed` — the SSM parameter — and
the re-plan reads `No changes`. `DN-1`, `DN-2`, `DN-3` and `DN-4` all pass, so **code and parameter agree,
entry for entry**. Read back on the host the same evening: the rendered drop-in carries `Rendered
2026-09-09T00:01:22Z`, after the parameter write, its Sandbox list matches the parameter name for name,
and the build plane renders as `acl src_production_foundation` plus a **bare** `http_access allow` — the
tunnel's shape, sitting after `deny to_private` and the port guards and before the backstop. **An `open`
plane emits no `dstdeny_` ACL, and an `allowlist` plane with an empty list emits nothing at all**, so
the rendered file cannot distinguish *refuses everything* from *does not exist*, which is why `PX-3`
compares it against the parameter rather than reading it alone.

‡ **`cloud.r-project.org` was applied 2026-09-11** (6d decision 6). CRAN was
read as `403 TCP_DENIED` from a space on `default-v0.2.0` — three refusals in one second, because R
tries more than one index candidate — and allowed on the reasoning that already put `pypi.org` and
`index.crates.io` here: the plane carries code download for three of the four languages, and R was the
one arbitrarily without it. **conda's two names stay off**, by the same decision: `repo.anaconda.com`
was the negative control the same day, and a solver run in a space would move the distribution's own
pins.

**That apply is also the clearest reading this estate has of how long a plane edit takes to bite.** The
parameter reached version 8 at 19:05:43Z; State Manager's half-hourly association had last run at
19:00:31Z, so a retry at 19:17:43Z was still refused by the old file; the association ran again at
19:30:57Z and the same name answered `200 TCP_TUNNEL` at 19:31:56Z — 1,293,832 bytes of package index
and 70,816 of tarball, from the **same container address** as the refusals. An allow-list edit is an
apply plus at most one interval, which is why `DN-3` (code against parameter) and `PX-3` (parameter
against the running file) are two checks and not one.

**That sentence assumes the host is running, and 2026-09-19 measured what happens when it is not.**
The association is `cron(0/30 * * * ? *)` and had last run at **20:00:40Z**; `make hub-up` started
the host at **20:04:55Z**, four minutes past the tick; at 20:25Z the host was still serving the
`squid.conf` of its **previous session** — 25 entries against the parameter's 32, missing both of
that day's applies, and one of those had been written at 17:12Z while the host was stopped. **Starting
the hub renders nothing.** The scheduled run at **20:30:53Z** reported `Success` with empty stdout,
which is the silence `PX-3` exists to break, and `PX-3` then read 32 against 32.

So the operating rule has two halves. On a running host an edit is an apply plus at most one
interval. **After `make hub-up` the proxy enforces the previous session's allow-list for up to one
interval**, however old the edit is, and a spoke raised inside that window is filtered by a policy
nobody is looking at. The check that answers it is `PX-3`, and only `--on-host` can ask.

¶ **Four Anthropic names entered the plane on 2026-09-19** (the user), applied the same day for
`0 to add, 1 to change, 0 to destroy` with the re-plan reading `No changes`. The parameter went
**version 8 to 9 at 17:12:12Z** and `DN-3` passes against it. **`PX-3` closed at 20:32Z**, after the
hub was raised and the association's next tick rendered the file: 32 against 32, both applies in force
on the host. **A session from a space then reached the direct API the same evening** (the user),
with the managed-settings file deleted by hand inside the container — the behavioural proof, which
`PX-3` cannot give. **Read back from `/awsds/prod/proxy`**, all from one space address: `api.anthropic.com`
200 × 298 and 5.6 MB over an hour, `platform.claude.com` 200 × **2** (the token exchange), and
`claude.ai` and `claude.com` **not at all** — so the browser's half does run on the laptop and those two
entries are justified by no measurement. `mcp-proxy.anthropic.com` was refused twice and
`http-intake.logs.us5.datadoghq.com` ninety-eight times, both kept off deliberately. **CloudTrail is
empty for the window**: no `InvokeModelWithResponseStream` at all, so this access log is the estate's
only record of that hour, and it carries hostnames and bytes and no principal. `api.anthropic.com` and `platform.claude.com` are what a space needs to use Anthropic's API directly
instead of Amazon Bedrock: the first carries the model calls, the second the OAuth token exchange,
which the vendor documents as the path for a Console **and** a claude.ai sign-in. `claude.ai` and
`claude.com` are the browser's half, reached from the tunnel plane when the login is driven from a
laptop and listed so a half-finished sign-in does not cost a second apply.

**They are the first entries here that are not a dependency of the environment**, and the entry
`hub-anchors.tf` carries says so. The Bedrock path's controls do not extend to them: no interface
endpoint answers for these names, so no `vpcEndpointId` attributes a call, and the account's Bedrock
retention mode is an AWS setting that says nothing about this destination. Four hosts from the same
vendor table stay off, each for its own reason — `mcp-proxy.anthropic.com` (claude.ai's MCP
connectors, on by default for that login), `registry.npmjs.org` (plugin and `npx` code download) and
the two Datadog telemetry intakes. `raw.githubusercontent.com` was a fourth until the same day, when
the restore below put it back for a different reason than this footnote refused it for.

‖ **Source control returned on 2026-09-19** (the user), reversing the removal of 2026-09-09:
`github.com`, `api.github.com` and `raw.githubusercontent.com`. Applied the same day for
`0 to add, 1 to change, 0 to destroy`, the re-plan `No changes`, the parameter **version 9 to 10 at
20:13:23Z**, and `DN-3` passing against it. `PX-3` closed at 20:32Z together with the footnote above's,
and the paragraph on how long an edit takes to bite carries what the wait measured. **A connection to
GitHub from the SageMaker environment then succeeded** (the user, the same evening) and is read back
from the same log: `github.com` 200 × 54 and 9.68 MB, `api.github.com` 200 × 29,
`raw.githubusercontent.com` 200 × 7, all from one space address. **Ten GitHub-family names were refused
in the same window**, the most frequent being `release-assets.githubusercontent.com` at eighteen — more
than the two redirect targets this file first named, and none of them needed for a clone, a fetch or a
push. **Nine of those ten joined the plane the same evening** (the user), applied for
`0 to add, 1 to change, 0 to destroy` with the re-plan `No changes` and the parameter **version 10 to
11 at 22:35:18Z**, `DN-1`..`DN-4` green against it. **`PX-3` closed at 23:02Z**, 41 against 41, after
the association's tick at 23:00:59Z — the parameter having been written four and a half minutes past
the previous one, so the wait was forecast from the reading above rather than discovered.

**All nine were then exercised from a space** on 2026-09-20, 01:58:21 → 01:58:25Z: each answered
`200 TCP_TUNNEL` at the proxy, and the two redirect chains completed — a release asset through
`github.com` to `release-assets.githubusercontent.com` at `206`, and a `codeload.github.com` tarball
at `200`. **`ssh.github.com`, `example.com` and `repo.anaconda.com` were refused `403 TCP_DENIED`** in
the same seconds, so the decision to leave the SSH host off is measured and not assumed. `git clone`, `fetch` and `push` from a
Sandbox space work again, as 6d step 3.1 measured them on 2026-09-08 while the names still stood. The
argument that removed them is not withdrawn by the restore and stays written where the entries are:
source control is the path by which code, and whatever a notebook has put beside it, leaves a governed
environment.

**Twelve names, not a namespace.** `dstdomain` matches a bare entry exactly, so each host is its own
entry and `.github.com` would authorise anything anyone publishes under it. The nine added on the
reading are, in its order: `release-assets.githubusercontent.com` (403 × 18, release and asset
downloads), `cli.github.com` (× 3), `gist.github.com` and `objects.githubusercontent.com` (× 2 each),
then `codeload.github.com`, `uploads.github.com`, `github-cloud.githubusercontent.com`,
`pipelines.actions.githubusercontent.com` and `ghcr.io` (× 1 each).

**`ssh.github.com` is the tenth and stays off**, refused by the user when the entry was proposed. It
serves SSH on 443, and the global port guard permits `CONNECT` to 443 while the proxy does not inspect
what the tunnel carries — so allowing it would make `git` over SSH from a space work, with a key, which
no entry here does. A `Connection refused` on that name is this decision, not a fault. Two of the nine
are not fetch paths either: `ghcr.io` makes an arbitrary container image pullable into a space, and
`uploads.github.com` is the release-asset upload endpoint. The build plane never lost GitHub, since
`production-foundation` is `open`.

**The build plane is not an allow-list** (D38 §6, amended 2026-09-08): `VPC-SharedServices` holds the
tooling that **builds** the restricted environment — the build runner since Stage 7, the buildbox before it —
and its control is the reviewed Dockerfile in git, not a hostname list. `open` here still means the three
global denies apply (private destinations, unsafe ports, `CONNECT` to anything but 443), there is still no
default route in that VPC, and the security group still admits only 3128. **`sandbox-foundation` is
unaffected**, which is what source-scoped planes are for.

**Empty means opposite things in the two modes.** The objectives ask for the client's internet to be
*monitored* and the **compute's** to be restricted.

**The remote IDE needs nothing on this plane, and is refused twice by it.** Measured 2026-09-11 (6d step
7): a laptop's VS Code attached to a space asks for `update.code.visualstudio.com` — three `403`s,
seconds after `StartSession` — and then for `marketplace.visualstudio.com`, seven more, because a space's
default is to fetch its own server and its own extensions. Both names stay off the list and the session
works: Remote - SSH copies the server from the laptop when the remote download fails, and
`remote.downloadExtensionsLocally` does the same for a `.vsix`, so those bytes cross the **session**
instead of the proxy. What the session carries is therefore invisible to this list in both directions —
a file channel no list of hostnames describes, which is
[`remote-ide.md`](plan/runbooks/remote-ide.md) §N and an input to Stage 11's threat model. The Toolkit's
own traffic does cross: `aws-language-servers.us-east-1.amazonaws.com` served 50.73 MiB through the
`.amazonaws.com` entry, a public call with no endpoint — the fail-open row of the table above, happening
in practice.

---

## 11. Observability — where a packet leaves a trace  `[as code]`

| trace | where | what it answers |
|---|---|---|
| **VPC flow logs** | one per VPC, `[P]` | ACCEPT/REJECT per flow — *did the packet arrive* |
| **the proxy's access log** | `/awsds/prod/proxy`, `[P]`, 365 days, CloudWatch Logs' own encryption since Stage 12 step 11.1 (2026-12-02); the events written before read only until the old key's deletion on 2027-01-01 | **the requested hostname**, per device on the tunnel plane. This is where an unlisted name is named: `docker pull` says only `Forbidden` |
| **DNS Firewall query log** | `[E]` with its slice | which name was blocked, and by which rule |
| **the handshake log** | `/awsds/prod/vpn`, `[D]` | which peer, how long since its last handshake |
| **CloudTrail** | org-wide | `sourceIPAddress` and `vpcEndpointId` per API call — how the perimeter sees a call |

**The access log has no export to Log Archive yet**: 6c decision due 4 (4.11) was taken as (c) on
2026-09-08, the export is [Stage 11](plan/stages/stage-11-dlp.md) step 5.1's, and `PX-4` reports it as a
note rather than a failure. Until it lands, the author of the allow-list also owns
its record (Lesson 18).

---

## 12. What is deliberately not there

- **Any NAT gateway.** Priced and unbuilt; the contingency is a named candidate with no instance, and
  its first fallback — pull the public image through the proxy and push it into ECR — was measured
  working on 2026-09-06.
- **A Transit Gateway.** Five attachments ≈ USD 182/month standing before a byte, against peering's
  zero per hour. Re-measured 2026-09-06.
- **A Route 53 Resolver endpoint.** Two ENIs ≈ USD 182/month; the free shape is the association matrix.
- **Any interface endpoint in VPC-Networking.** The invariant that keeps the client plane resolving
  publicly.
- **IPv6 anywhere in a VPC.** All five are IPv4-only, measured — which is why the tunnel's ULA rejects
  rather than forwards.
- **`sandbox/probes/`'s isolated-tier default route**, which the build host used to create. The build
  host moved and the route is gone.

---

## 13. The session this was measured in

**2026-09-07**, as the infrastructure user, with `production/vpn` and `production/proxy` **up** and
**every `[E]` slice down**. So: no interface endpoint exists in any account, no probe host, no build
host. Every `[E]` row above is *what the slice builds*, read from the code; every `[P]` and `[D]` row
is read from AWS.

Step **6.2** landed the same day, in §10: the two client-plane names public from the tunnel, and the
portal, a catalog tab and a JupyterLab space opening with no browser grant. **A reading nobody
planned**: a space started while `sandbox/egress` was **down** came up with a working terminal and
JupyterLab stuck at *"IDE configuration in progress"* — under design B the app's DataZone and SageMaker
calls have **no path at all**, and the symptom is silence, not an error (Lesson 42). With the endpoints
up (`getent` → `10.20.x`, STS answering `302`) and the space restarted, everything worked — §5's *"there
is no fourth path"*, met from inside an app.

---

## 14. The instruments

| instrument | reads | run it when |
|---|---|---|
| `./aws/networking.py` | VPCs, routes, peerings, zones, endpoints — `NT-1`..`NT-12` | any network change, and before trusting this file |
| `./aws/proxy.py` | the proxy host, its `[P]` anchors, the ORDER of its rules, running-vs-committed — `PX-1`..`PX-4` | any allow-list or `squid.conf` change |
| `./aws/dns-allowlist.py` | every name on every proxy plane, re-resolved — `DN-1`..`DN-4` | before adding a name, and when one stops working |
| `./aws/vpn.py` | the tunnel host, the EIP, the world-open rule, no network condition on a permission set — `VP-1`..`VP-9` | any VPN question, `--on-host` for what the interface holds |
| `./aws/egress.py` | the interface endpoints as deployed | while an `egress/` slice is up — it is vacuous otherwise |
| `./scripts/check-network-doc.py` | this file against the code | every commit; it decides the mechanical half only |
