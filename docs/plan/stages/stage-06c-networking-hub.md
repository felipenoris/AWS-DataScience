# Stage 6c — Networking: three VPCs in Production and one egress for the estate

| | |
|---|---|
| **Status** | **Done 2026-09-08**, passes 0-8 ([log](../../log/log-stage-06c-networking-hub.md)). The stage built [D38](../decisions/D38-single-egress-hub.md): three VPCs in Production — `production/foundation/` re-labelled **VPC-SharedServices**, **VPC-Networking** (the hub) and **VPC-Workloads** — five peerings generated from one matrix, the `awsds.internal` zone family with its association matrix (INT-22), two `[D]` hub hosts over `[P]` anchors in `production/networking/` (the WireGuard host on the Elastic IP transferred from Sandbox, and the Squid proxy, the estate's single internet exit), zero NAT gateways and no default route in any spoke. The VPN client resolves in the hub, which repaired the client-plane DNS shadowing of Lessons 40-43, and a laptop has two profiles, **monitored** and **split-tunnel** (pass 8). [D39](../decisions/D39-access-by-identity.md) superseded 6.6's acceptance and decision due 3, and [Stage 6g](stage-06g-access-by-identity.md) retired `PX-5`, 4.12's identity half and, by its decision 1 (2026-09-17), the proxy's Elastic IP: the proxy's public address is the instance's own since. Since 2026-11-22 a plan-time precondition holds both hub hosts' rendered user data under EC2's 16,384 bytes (`production/proxy/`, `wireguard-v0.9.0`; `SUP-407`). Left to other stages: the access log's export to Log Archive (decision due 4, taken as (c)) is [Stage 11](stage-11-dlp.md) step 5.1's; pass 8's consequence for the deep link went to 6d decision due 4 with its 7.5, and its Stage 11 half (step 3.4's input (f), 5.2's portal rule) was retired by D39; the no-public-address gate's IGW and address halves (1.5) are unwritten, and Stage 13 counts on them; Stage 13's public ALB is the second listener of 1.4's enumeration |
| **Prerequisites** | [Stage 3](stage-03-networking.md) (the `vpc` and `vpc-egress` modules, the peering pattern in `production/foundation/peers.tf`, the `[P]`/`[E]` split), [Stage 4](stage-04-vpn.md) (the `wireguard` module and its `[P]` anchors), [6a](stage-06a-unified-studio.md) (the endpoint lists and what a Studio app needs), **[6b](stage-06b-development-becomes-staging.md)** (the account already `staging`; its step 4.1 freed `10.40.0.0/16`) |
| **Consumes** | [D4](../decisions/D04-vpn-wireguard.md), [D5](../decisions/D05-sagemaker-egress.md), [D6](../decisions/D06-dlp-approach.md), [D9](../decisions/D09-az-count.md), [D11](../decisions/D11-lab-lifecycle.md), [D12](../decisions/D12-budget-ceiling.md), [D14](../decisions/D14-supply-chain-account.md), [D15](../decisions/D15-tls-internal.md), [D35](../decisions/D35-sandbox-cardinality.md), [D36](../decisions/D36-internal-pki.md), **[D38](../decisions/D38-single-egress-hub.md)** (written 2026-09-05; this stage builds it) |
| **Proves** | [INT-05](../integrations.md) and [INT-06](../integrations.md) re-keyed on the hub; [INT-16](../integrations.md)'s closing choice (6.6, superseded by D39); **INT-21** (every account's compute reaching a Production-owned proxy over peering) and **INT-22** (the `awsds.internal` zone × VPC association matrix) |

*The network as built is [`docs/NETWORK.md`](../../NETWORK.md), rewritten from this stage's readings at
6.7; the slice tree is [`conventions.md`](../conventions.md) §6; the VPN host and its clients are
[`runbooks/vpn.md`](../runbooks/vpn.md).*

---

**Objective:** one internet egress for the whole cloud, behind one HTTP/HTTPS proxy, with the VPN client a
client of the private network that reaches the internet the way every other client does. Three VPCs in
Production, five peerings, no NAT gateway anywhere, no default route in any spoke.

## The design premise: peering shares an address, never a path

VPC peering shares an address, never a path (Lesson 44); [D38](../decisions/D38-single-egress-hub.md) §1
carries the AWS peering guide's wording and the argument. What the stage built from it:

1. **The single egress reaches a spoke only as an explicit proxy**, an address inside `VPC-Networking` that
   clients are configured to use. There is no transparent path.
2. **No spoke has a default route** ([D5](../decisions/D05-sagemaker-egress.md)'s design B). A raw address
   and DNS-over-HTTPS to a public resolver, the two bypasses design A could not close, both need a route the
   spoke no longer has.
3. **A NAT gateway would serve only the VPC it lives in**, so none is built; 5.9 says when one would be.
4. **Each VPC keeps its own free S3 and DynamoDB gateway endpoints**: they do not cross a peering, and they
   are the `aws:SourceVpce` anchors INT-05 names.
5. **Interface endpoints stay per VPC, never centralized in the hub.** Centralized, they would put
   compute-plane private zones back on the resolver the VPN client uses (Lesson 43), and every spoke's AWS
   call would carry the hub's `aws:SourceVpc`.

A sixth limitation on the same page decided pass 2: *"You cannot connect to or query the Amazon DNS server
in a peer VPC."* A spoke resolves at its own `.2` only, so every name it must resolve comes from a zone
associated with its own VPC, and the association matrix is the design (INT-22).

The WireGuard host forwards tunnel packets to RFC1918 destinations only and refuses the rest, where the
user cannot revert it: a laptop on the monitored profile with no proxy configured reaches the intranet and
nothing beyond it.

## What this stage built, and in which account

| Object | Slice | Layer | Note |
|---|---|---|---|
| `VPC-SharedServices` **10.30.0.0/16** | `production/foundation/` | `[P]` | Stage 3's VPC, re-labelled at 1.1. GitLab, Pages and the runners since Stage 7 |
| `VPC-Networking` **10.31.0.0/16** | `production/networking/` | `[P]` | The hub, the only IGW that serves a host. Also both hub hosts' `[P]` anchors: the WireGuard Elastic IP, two security groups, the host-key secret, the proxy's allow-list parameter and access log |
| `VPC-Workloads` **10.32.0.0/16** | `production/workloads/` | `[P]` | The production runtime: SageMaker, MWAA Serverless workers, production jobs. No IGW route |
| WireGuard host | `production/vpn/` | `[D]` | Instance only. Its Elastic IP was transferred from Sandbox, so no client `.conf` changed its `Endpoint` |
| Squid host | `production/proxy/` | `[D]` | Instance only. The estate's single internet exit |
| `awsds.internal`, three child zones, `awsds-pages.internal` | `production/foundation/` and each owning account | `[P]` | The association matrix, INT-22 |
| Five peerings | requester per spoke, accepter in Production | `[P]` | `VPC-Networking` × 4, `VPC-SharedServices` × Sandbox |
| Interface endpoints | every VPC except `VPC-Networking` | `[E]` | Single AZ (D9), private DNS on. One `egress/`-shaped slice per VPC, since a slice reads one VPC: `sandbox/egress/`, `staging/egress/`, `production/egress/` (SharedServices), `production/workloads-egress/` |
| DNS Firewall | every compute VPC | `[E]` | Closes the recursive resolver as an exfiltration channel (5.7) |
| **Zero** NAT gateways | — | — | 5.9 names the contingency |

Both hosts' `[P]` anchors live in `networking/`, never in a `[D]` slice (`conventions.md` §5.1, the `[D]`
layer): a `make down` that destroys a host must not release an Elastic IP or the host key (Lesson 4).

---

## Steps

### 0. Prepare the vocabulary and the modules

The tooling learned about three VPCs in one account before any folder existed: `layers.py` refuses a slice
kind it has no rank for, the address table held one range per account, and two names in the `vpc` module
are account-unique, a create-time conflict no `plan` shows.

- **0.1** `D38`, `Lesson 44`, `INT-21`, `INT-22`, Recipe E and Recipe F, written 2026-09-05, were read on
  2026-09-06 and stood as written; the pass added code, not prose.
- **0.2** `VPC_CIDRS` in `scripts/tfhygiene/backend.py`, keyed per **(account, slice)**, replaced the
  per-account `CIDRS` on 2026-09-06: Sandbox 10.20.0.0/16, Staging 10.50.0.0/16, and Production's
  `foundation` 10.30, `networking` 10.31 and `workloads` 10.32. Every reader was asking a per-VPC question
  (Lesson 33), and the three `foundation/` slices re-planned `No changes` after the swap. **`10.40.0.0/16`
  is free and stays unallocated**, against 6b step 4.1's *"6c consumes"* (the stage that builds the thing
  is the correct side, Lesson 32), so `networking.py`'s `NT-3`/`NT-5`/`NT-6` have no expiry date.
  `10.60.0.0/16` is reserved for the `shared` account D38's trigger names, `10.16.0.0/13` stays the Sandbox
  supernet and `10.90.0.0/24` the WireGuard client range. `NETWORK_SLICES` gained the four new slices and
  the subset `VPC_SLICES`, the slices that create a VPC rather than live inside one; the address plan is
  authored before a slice's folder exists.
- **0.3** `RANKS` in `scripts/tfhygiene/layers.py` gained `networking` (21), `workloads` (23), `proxy` (41)
  and `workloads-egress` (51) on 2026-09-06, rank before folder (Recipe C). `up` ascends and `down`
  descends, so the proxy comes up before every `egress` slice (50) and goes down after it, which keeps a
  spoke's package path alive for the whole life of an `[E]` session.
- **0.4** `vpc-v0.2.0` (2026-09-06) builds every name and tag from one `local.name_prefix` carrying a
  `name_suffix`: the flow-log log group `awsds-<env>-vpc-flow-logs` and the calling slice's flow-log IAM
  role of the same name are account-unique, a create-time conflict for three VPCs in one account, and the
  suffix reaches every `Name` tag too, which `./aws/networking.py` reads. It is generated per (account,
  slice) from `VPC_NAME_SUFFIXES`, keyed like `VPC_CIDRS` so the address plan and the naming plan cannot
  drift, and emitted only when non-empty: `sandbox/foundation` and `staging/foundation` re-planned
  `No changes` on the version alone. Production's plan is 1.1's.
- **0.4a** `vpc-egress` carries account-unique names too — the DNS-firewall log group
  `/awsds/<env>/dns-firewall`, the rule group, its two domain lists and the query-log config, all
  `awsds-<env>-egress` — so it takes the same `name_suffix`. Deferred on 2026-09-06 to 5.1's `v0.6.0`, so
  one version carried both the suffix and the NAT removal: `production/egress/` set no `dns_firewall`, and
  no second Production VPC ran a firewall before 5.1.
- **0.5** `VPN_HOMES` rows became `(account, slice)` on 2026-09-06, and `identity/sso/` and
  `data-governance/data/` read the slice a row names through `terraform_remote_state`: the hub's Elastic
  IP, VPC id and gateway endpoint live in `production/networking/`, not in a `foundation/`. The rows changed
  at 4.12 (the union) and 6.5 (the trim); `VPN_HOMES` left with the condition it fed at Stage 6g (D39).
- **0.6** The peering pattern learned three VPCs: the peering map moved into `backend.py`'s `PEERINGS`,
  landing with 3.1, so both sides of every peering are generated from one list (Lesson 14), and the
  accepter's `Name`-tag lookup is built from the generated `name_suffix`, pulled forward to pass 2 after
  1.1's rename broke it.
- **0.7** `scripts/check-network-doc.py` rules A and B read `VPC_CIDRS` per (account, slice), and
  `docs/NETWORK.md` §2.1 names every network-bearing slice. Rule B keeps a branch for an allocation with no
  slice on disk, a row written before its slices exist.

### 1. Build the Production VPCs

Nothing here costs money at rest. Re-labelling the existing VPC was the least-churn choice: GitLab was
always planned in 10.30's private tier, and both peering accepters and the four zone associations pointed
at it.

- **1.1** `production/foundation/` re-labelled `VPC-SharedServices` on 2026-09-06 with `vpc-v0.2.0`'s
  `name_suffix = "shared"`: `8 to add, 13 to change, 8 to destroy`, the same eight replacements 6b step
  4.4 measured (four security groups, the flow-log group, its IAM role and inline policy, the flow log),
  tags changed in place, and the VPC, subnet, route-table, IGW and gateway-endpoint ids unchanged, both
  peerings `active` under the same `pcx-` ids. The VPC tags as `awsds-prod-shared-vpc`. The rename broke
  both spokes' `data "aws_vpc" "production"` lookups (`no matching EC2 VPC found`) until pass 2 built the
  tag from the generated suffix: a name another account resolves by moved while every id-shaped gate read
  clean (Lesson 48).
- **1.2** `production/networking/`, `VPC-Networking` (10.31.0.0/16), applied 2026-09-06 (`30 to add`):
  the `vpc` module with `name_suffix = "networking"`, both AZs by `zone_id` (D9), the IGW and the public
  tier's `0.0.0.0/0` route to it, S3 and DynamoDB gateway endpoints on every route table, flow logs on. It
  declares no zones (`production/foundation/` owns the apex), no peering and no `peers` input: 3.1's
  matrix is the map it needs.
- **1.3** `production/workloads/`, `VPC-Workloads` (10.32.0.0/16), applied 2026-09-06 (`29 to add`) with
  no IGW route in any table. `vpc-v0.3.1` added `public_internet_route`, since the module's
  `aws_route.public_internet` had been unconditional; the gateway is still created when it is false, so
  whether a VPC is private stays a question about a route table. Read back from AWS:
  `awsds-prod-workloads-public` 0 IGW routes, `awsds-prod-networking-public` 1. Two private subnets in two
  AZs, because MWAA Serverless's private-routing shape requires them (Stage 10): the estate's one D9
  exception. Its endpoint set stays single-AZ (Stage 10 decision 3, 2026-10-22). `vpc-v0.3.0` is
  abandoned on origin: a piped `git commit` hid its hook failure and the tag landed on the wrong commit
  (Lesson 46).
- **1.3a** `production/workloads-egress/`, `VPC-Workloads`' `[E]` endpoint slice, written 2026-09-06 with
  both endpoint lists empty: the module's `core_services` default would have put eight interface
  endpoints (0.080/h) in a VPC nothing ran in, against its own *"Overridden never"* (Lesson 49). Rank 51,
  just above `egress` (50). Stage 9 step 3.3a named its endpoints.
- **1.4** The ingress invariant: internet-originated traffic terminates only in `VPC-Networking`'s public
  tier, and every listener there is enumerated — the WireGuard host's UDP/51820, with Stage 13's public ALB
  to be the second. A world-open rule anywhere else is a finding; `./aws/vpn.py` `VP-3` reads every
  account's security groups for one since 6.5.
- **1.5** The no-public-address gate (*"fails on any IGW route, public IP or world-open security-group
  rule outside that tier, in any account"*) was corrected before being written on 2026-09-06: as specified
  it is red from its first run, since every spoke's public tier but `workloads-public` keeps Stage 3's IGW
  route with no host behind it (`docs/NETWORK.md` §4), so it needs a discriminator (Lesson 50).
  `./aws/networking.py` carries no such check; `VP-3` covers the world-open half. The IGW-route and
  public-address halves, with that discriminator, are unwritten, and [Stage 13](stage-13-public-web-tier.md)'s
  risks count on this gate as a control for its public ALB.

### 2. Build the internal DNS — `awsds.internal` and the association matrix

Private zones do not delegate, overlapping zones resolve by most-specific match, a VPC cannot query a
peer's resolver, and a VPC associated with a matching zone that holds no record gets NXDOMAIN rather than a
public answer. A missing association is therefore indistinguishable from a name that does not exist, so
the matrix is written down (`docs/NETWORK.md` §10, INT-22) and read by a check; nothing derives it.

- **2.1** The apex `awsds.internal`, owned by `production/foundation/` and applied 2026-09-06, holds the
  shared names only: `gitlab`, `proxy`, `vpn`, and the `[E]` probe records. Each host record is declared in
  the `[D]` slice that owns the address (`proxy` in `production/proxy/`, `vpn` in `production/vpn/`): pass
  4 built both hosts without them, and `proxy.awsds.internal` read NXDOMAIN until 5.7 found it
  (Lesson 34). `gitlab` came with Stage 7.
- **2.2** The child zones, applied 2026-09-06, each owned by the account whose names it carries:
  `sandbox.awsds.internal` (Sandbox), `staging.awsds.internal` (Staging), `prod.awsds.internal`
  (`production/workloads/`).
- **2.3** Pages keeps its own apex, `awsds-pages.internal`, in `production/foundation/`: a sibling under
  the shared apex would weaken the cookie-scope separation D36's two apexes exist for.
- **2.4** `NT-12` (`./aws/networking.py`) reads the matrix in `docs/NETWORK.md` §10 against AWS. Written
  2026-09-07 at 2.6 rather than here, because both zone families coexisted through pass 6 and a matrix
  equality check would have been red throughout (Lesson 50). It is two-sided — a missing association
  NXDOMAINs where the matrix says a name resolves, an extra one is a spoke resolving into a plane INT-22
  keeps it out of — and it finds each VPC by CIDR, not by `Name` tag (Lesson 48). `NT-8`, which read the
  old family, is retired, not renumbered.
- **2.5** The authorization direction is reversed for the spoke-owned child zones: the zone owner runs
  `create-vpc-association-authorization` for Production's `VPC-Networking` (one per VPC, no console path)
  and Production associates. AWS recommends deleting an authorization once used; this project keeps it in
  Terraform state (`aws_route53_vpc_association_authorization`, as `peers.tf` keeps the peering pair) so
  the destroy order stays expressible. Every zone carries `ignore_changes = [vpc]` from its first apply, or
  each later plan in the owning account would remove the association the other account made. Read back
  2026-09-06 (INT-22).
- **2.6** The old family retired, create-then-retire since zones cannot be renamed: `prod.internal` and
  `pages.internal` destroyed 2026-09-07 with their four authorizations and four cross-account associations
  (`0 to add, 0 to change, 10 to destroy`), gated on 6.1's DNS pair; `sandbox.internal` at 6.5
  (2026-09-08), with the apply that unfroze `sandbox/foundation`. The probe records went to the apex, not
  to `prod.awsds.internal`, which INT-22 does not associate with Sandbox, where they are resolved.

### 3. Build the peerings and generate every route from one map

The isolation rule in the user's brief, Interactive and Workloads never talk, is enforced by the absence of
a peering, the cheapest control in the design; deploys are AWS API calls and need no L3 path into a target
VPC.

- **3.1** The matrix is `PEERINGS` in `scripts/tfhygiene/backend.py` (0.6), and both sides of every row
  are generated from it (2026-09-06):

  | Requester | Accepter | Why |
  |---|---|---|
  | Sandbox | `VPC-Networking` | VPN reach, the proxy |
  | Staging | `VPC-Networking` | the proxy |
  | `VPC-Workloads` | `VPC-Networking` | the proxy |
  | `VPC-SharedServices` | `VPC-Networking` | the proxy, and the VPN's reach to GitLab |
  | Sandbox | `VPC-SharedServices` | `git clone` from a notebook (INT-09 re-homed), the laptop to GitLab and Pages |

  **Not built, and the omission is the control:** Sandbox ↔ Staging, Sandbox ↔ `VPC-Workloads`,
  `VPC-SharedServices` ↔ Staging, `VPC-SharedServices` ↔ `VPC-Workloads`. The step retired Stage 3's
  Staging ↔ `VPC-SharedServices` peering, on which INT-09 had ridden, and with it 6b step 4.5's five
  `moved {}` blocks. It is also where the zone matrix and the peering matrix part: Staging keeps its apex
  association and loses the peering (`local.zone_vpcs` beside `local.peer_vpc_ids` in `peers.tf`,
  Lesson 51).
- **3.2** The two absent peerings into the deployment targets: deployment is an API act
  ([D38](../decisions/D38-single-egress-hub.md) §6b). The runner assumes a role across the account
  boundary, artifacts travel as ECR images, CodeArtifact packages and S3 objects through an endpoint in the
  target's own VPC, and nothing in a deployment target clones a repository (D28). The two peerings would
  give the host that executes repository-supplied build code standing L3 reach into both targets, widening
  the blast radius D14 accepted (Lesson 2).
- **3.3** The trigger for a peering into a deployment target is a shared service consumed at runtime
  rather than at deploy time; D38 §6b lists the candidates, none of which exists. The internal CA is not
  one: D36 issues no CRL and runs no OCSP responder. A regional service or an endpoint comes first, and a
  peering is the last resort, generated from the same matrix.
- **3.4** Both sides applied 2026-09-06, the accepter in Production (`foundation/` for SharedServices,
  `networking/` for the hub). A same-account peering is one resource with `auto_accept`, selected by the
  generated `same_account` field. Every route is subnet-scoped on both sides, never the peer's whole CIDR,
  so a tier the peer adds later is not reached by default. Sandbox ↔ `VPC-SharedServices`, Stage 3's
  hand-written INT-09 peering, joined the matrix behind `moved {}` blocks (`0 to add, 2 to change,
  0 to destroy`): re-created, a peering comes back `pending-acceptance` with every route pointing at a dead
  id. A backgrounded plan with a missing variable hung on its prompt here and held the state lock; every
  plan and apply carries `-input=false` since (`SUP-304`).
- **3.5** Every spoke's private route tables route to `VPC-Networking`'s private and public tiers, since
  both hosts live in the public one, and the hub's tables route back to the requesters' private subnets.
  The hub's isolated tier is never a destination.
- **3.6** `NT-4` was re-cut on 2026-09-06, before 4.7 needed it: no route overlaps `10.90.0.0/24` outside
  the hub, paired with the positive reading of the one such route, in `VPC-Networking`'s public table
  toward the WireGuard host's ENI, so the exception is asserted rather than excluded. The hub is
  identified by its CIDR, not by an id or a tag.
- **3.7** `NT-11`, written 2026-09-06 as two findings that never share a verdict: *declared but not
  routed*, an `active` peering with no route on one side, named by side; and *routed but not active*, a
  route to a deleted, failed or pending peering, a blackhole. It asserts only about accounts it read,
  since "no route found" and "no session" are the same silence, and both branches were proven on
  synthetic input. Read 2026-09-06: 5 active peerings, both sides routed.

### 4. Move the VPN and build the proxy — the cut-over

The estate's entry point and its exit point both moved account, in one sitting on 2026-09-06. Two hosts
keep a compromise of either off the other: the WireGuard host receives untrusted UDP from the internet,
and the Squid host parses untrusted internet responses.

- **4.1** The hub's `[P]` anchors, `production/networking/hub-anchors.tf`, applied 2026-09-06 (`6 to
  add`): the WireGuard security group `awsds-prod-vpn` (UDP/51820 world-open, nothing else), the proxy's
  `awsds-prod-proxy` (TCP/3128 from the spoke and tunnel CIDRs only), the empty host-key secret, the
  proxy's allow-list parameter and, until Stage 6g decision 1, the proxy's Elastic IP. The parameter is
  `/datascience/<env>/proxy/allowlist`: Parameter Store refuses `/awsds/…` (`SUP-067`). The tunnel range
  reaches the slice as a generated `wireguard_peer_cidr`, keyed on `VPN_HOST_SLICE`. The WireGuard
  address arrived at 4.6, by `import`, rather than being allocated here.
- **4.2** `./aws/eip-transfer.py`, a read-only preflight, answers the four documented refusals across
  both accounts before either write: the address disassociated, no reverse-DNS record, not from a BYOIP,
  IPAM or CoIP pool, the destination under its Elastic IP quota. All but the pool are refused only at
  accept time, as AWS's page says (`SUP-063`). It prints the two write commands rather than running them.
- **4.3** The user copied the host key by hand, `get-secret-value` in Sandbox to `put-secret-value` in
  Production, never through Terraform or Claude: the key is what keeps every client's public key valid.
- **4.4** The address was disassociated by destroying `sandbox/vpn/`'s `aws_eip_association` alone;
  `make down` stops the host and leaves the address associated.
- **4.5** The address moved by `aws ec2 enable-address-transfer` in Sandbox and `accept-address-transfer`
  in Production, one authorization each, on 2026-09-06: same Region, no charge, seven days to accept and
  nobody notified. It kept its value and arrived under a new allocation id (verification 1, `SUP-062`).
- **4.6** Both states followed: an `import {}` of the new allocation id in `production/networking/` on
  2026-09-06, and in `sandbox/foundation/`, at 6.5 (2026-09-08), a `removed` block, so neither side creates
  or releases the address:

  ```hcl
  removed {
    from = aws_eip.wireguard
    lifecycle {
      destroy = false
    }
  }
  ```

- **4.6a** No module-name collision between the two hosts (read 2026-09-06): the `wireguard` module builds
  `awsds-<env>-vpn` and `awsds-<env>-vpn-health` and the proxy slice `awsds-<env>-proxy-*`, so no bump
  was needed; `vpc-egress` was the module that needed a suffix (0.4a).
- **4.7** `production/vpn/` `[D]`, built 2026-09-06 in `VPC-Networking`'s public tier from
  `wireguard-v0.5.0`: `forward_destinations` lets tunnel packets reach RFC1918 destinations only and
  REJECTs the rest, and `no_masquerade_cidrs` exempts traffic bound for the hub's public tier, so Squid
  sees the device's `10.90.0.x`. The hub's public route table sends `10.90.0.0/24` to the WireGuard host's
  ENI, the one exception 3.6 names, which gives the access log a per-device address with no logging
  change. `vpc_nat_cidrs` was removed rather than renamed. `./aws/vpn.py` was re-homed to Production the
  same sitting, or `VP-3` would have kept reading `pass` about Sandbox (Lesson 31).
- **4.7a** The tunnel gained an IPv6 ULA on 2026-09-07 (`wireguard-v0.6.0`): `AllowedIPs = ::/0` had been
  inert without an IPv6 `Address` (`SUP-332`, Lesson 56), and a live client held nine connections outside
  the tunnel, four on a global IPv6 address. IPv6 now enters the tunnel and is refused at the host, which
  has no IPv6 route (`SUP-338`); the `ip6tables` `REJECT` stays as the backstop, and `fd90::<n>` mirrors
  `10.90.0.<n>`. It is no control against the device's owner, and macOS keeps the physical default as an
  interface-scoped route for sockets that predate the tunnel (`SUP-333`). `vpn.md` §C6 carries the client
  side.
- **4.8** `production/proxy/` `[D]`, built 2026-09-06 in the same public tier: Squid from the Amazon Linux
  2023 repositories, listening on plain TCP/3128. Its `squid.conf` order is the security property:
  `http_access deny` to private destinations (`dst` over 10/8, 172.16/12, 192.168/16, 169.254/16 and
  100.64/10) before every allow, so the proxy is never an L7 bridge between VPCs that peering keeps apart
  and a public name resolving to a private address is caught; unsafe ports and `CONNECT` to anything but
  443 denied; the per-plane lists (4.9); `deny all` last, so an unlisted name is a fast, named 403 rather
  than a timeout.
- **4.9** The proxy's planes derive from the peering matrix plus the tunnel, one source CIDR each, so a
  spoke the security group admits always has a plane (Staging's was missing from the first draft). Each
  plane carries a `mode`: the compute spokes are `allowlist` (`sandbox-foundation` is D5's short list for
  SageMaker); the tunnel is `open`, a deny-list empty by decision, everything permitted and logged; the
  build plane `production-foundation` is `open` since D38's amendment of 2026-09-08. The three global
  denies of 4.8 hold on every plane. The client plane began as a 23-name allow-list, stricter than the
  compute's, until the user found it on 2026-09-07: `objectives.md` restricts the compute and monitors the
  client, and an institutional web filter is a deny-list over an open default (Lesson 57). The plan-time
  collision check reads both kinds of list, and an unknown `mode` fails the plan.
- **4.10** The lists are `[P]` data in the SSM parameter, rendered at boot and never state on a `[D]` disk
  (Lessons 4 and 58): Standard tier, free and capped at 4 KB, a plan-time precondition holding the JSON
  under 3,800 bytes; an outgrown list splits per plane rather than paying for Advanced. A State Manager
  association re-renders it half-hourly (`cron(0/30 * * * ? *)`; a `rate()` schedule refuses
  `ApplyOnlyAtCronInterval`, `SUP-068`) and runs `squid -k reconfigure`, so a list edit needs no write from
  the laptop, no host replacement and no outage. `./aws/proxy.py` `PX-3` diffs running against committed.
- **4.11** The access log, `/awsds/prod/proxy`, is `[P]` in `production/networking/`, not in the proxy
  slice, so it outlives the host it describes: the CloudWatch agent writes time, source, CONNECT host,
  status and bytes in and out, and the proxy's role holds `CreateLogStream`/`PutLogEvents` and no delete.
  Retention is 365 days. It carried a customer managed key, `alias/awsds-prod-proxy-log`, until Stage 12
  decision due 6 moved it to CloudWatch Logs' own encryption. The export to Log Archive, so the author of
  the allow-list does not own its record (Lesson 18), is decision due 4.
- **4.12** The VPN-only conditions were re-keyed onto the proxy on 2026-09-06: `VPN_HOMES` yielded
  `aws:SourceIp` = the proxy's Elastic IP and `aws:SourceVpc` = `VPC-Networking`, and `trusted_vpce_ids`
  gained the hub's S3 gateway endpoint, because S3 from the proxy leaves through that gateway; both
  branches of `DenyControlPlaneOffVpn` (`NotIpAddress` with `StringNotEqualsIfExists`) were therefore
  load-bearing (verification 4). It was applied as a union of the old and new rows first, as
  `InfrastructureAccess`, which carries no VPN-only deny (open question 17), and trimmed at 6.5 once pass 6
  had measured it: a single cut-over apply was one typo from locking out every persona. D39 removed the
  condition at Stage 6g.
- **4.13** The old home went in two halves: the host on 2026-09-06, and at 6.5 (2026-09-08) the Sandbox
  anchors, `sandbox.internal` and `terraform-live/sandbox/vpn/`. The Elastic IP was forgotten, never
  released, being Production's `[P]` allocation; `VP-2` reads no orphan.

### 5. Turn the spokes into design B

With the proxy reachable, the NAT gateways were the last transparent path. Removing them made the proxy's
allow-list the single filter and made the SMUS network-isolation page's required endpoint list apply,
because its premise, no public egress, became true.

- **5.1** `vpc-egress-v0.6.0` (2026-09-06) deleted the NAT half — `nat.tf`, `egress_mode`,
  `nat_public_subnet_id`, `private_route_table_ids` — and carried 0.4a's `name_suffix` through one
  `name_prefix` local. It was a code change, never a destroy: every `egress/` slice is `[E]` and was down,
  so the estate held zero NAT gateways, default routes and interface endpoints that day, and no later
  `make up` creates one. Three NATs had been in the code, `production/egress/`'s (`egress_mode = "A"`)
  among them. The same commit removed `&& var.egress_mode == "A"` from `dns_firewall_enabled`, which would
  otherwise have disabled the firewall 5.7 keeps (Lesson 51).
- **5.2** Sandbox's required endpoint set was completed as code on 2026-09-06: the three SageMaker names
  and `s3tables`, plus `datazone` (removed 2026-08-25 only because its private zone shadowed a client-plane
  name, which cannot happen once the client resolves in the hub), `ssm`, `ssmmessages`, `ec2messages`,
  `ec2` and `secretsmanager`. Each name was checked against the Region's catalog
  (`describe-vpc-endpoint-services`): `us-west-2` has no `q` endpoint service (`SUP-082`). `s3tables`
  serves the `S3TableCatalog` blueprint, which the S3 gateway endpoint does not cover; it was always-on
  until `vpc-egress-v0.20.0` made it a group (`docs/SMUS.md`). That version cut every set to what the
  sessions call, and each slice's code holds its own.
- **5.3** The endpoints of the enabled blueprint families are a per-apply flag (decision due 1):
  `optional_service_groups`, empty by default (`vpc-egress-v0.5.0`, 2026-09-06), threaded by `make up
  ENV=<x> GROUPS=...`. A family nobody uses that day costs nothing, and nothing is removed from the
  portal. The group map lives in the module with a closed-list validation, because an unknown group name
  contributes nothing and the apply succeeds, so the blueprint fails on first use exactly as with no flag.
  `mwaa` stayed reserved and empty until Stage 10 filled it with `airflow-serverless` alone
  (`vpc-egress-v0.19.0`, 2026-10-26).
- **5.4** `sagemaker.runtime` must be active in the client's AZ or its private DNS fails (the SageMaker AI
  guide), which collides with D9's single-AZ endpoints as a resolution error rather than a cross-AZ charge.
  The three ways out: pin the SMUS app subnets to the endpoint's AZ (free; the blueprint takes a subnet
  list), put `sagemaker.runtime` alone in both AZs, or accept the failure. Taken 2026-09-06: pin the
  subnets, D9 intact (decision due 2); measured at [6d](stage-06d-unified-studio-remainder.md) step 3.
- **5.5** Every instance-bearing spoke carries Session Manager's trio, `ssm`, `ssmmessages` and
  `ec2messages`: Session Manager does not work through an HTTPS proxy listener, and the shell that reads
  the proxy's own log must not depend on the proxy (Lesson 24). Sandbox got it at 5.2 and
  `VPC-SharedServices` on 2026-09-06, one step ahead of 5.8's build host. `VPC-Workloads` bears no
  instance and takes none, a refusal written in its slice; `VPC-Networking`'s two hosts reach SSM through
  the IGW (verification 2).
- **5.6** `NO_PROXY` is generated per VPC from that VPC's endpoint list (`vpc-egress-v0.7.0`, 2026-09-06):
  a service with no endpoint then reaches the proxy and gets a 403 naming the host, where a blanket
  `.us-west-2.amazonaws.com` sends it to a route that does not exist, a silent timeout (Lesson 42). A
  `data "aws_vpc_endpoint_service"` per declared service reads the private DNS name at plan time, because
  no rule derives every service's name from its token (`SUP-080`). The S3 and DynamoDB
  gateways are hand-named in the fixed half, since a gateway has no private DNS name: omitted, every S3
  call would leave through the proxy as a public call carrying neither `aws:SourceVpc` nor
  `aws:SourceVpce`, and the data perimeter would fail open. The fixed half also carries `169.254.169.254`,
  `169.254.170.2`, `localhost`, `127.0.0.1`, `.awsds.internal` and `.awsds-pages.internal`. No CIDR, no
  leading wildcard and no port: GitLab documents that `NO_PROXY` wildcards work only as suffixes and that
  a port breaks DNS resolution for repository mirroring, and three output preconditions refuse `*`, `/`
  and `:`. The egress slices' `outputs.tf` carry the rule that `gitlab/awsds/dev-env/base` bakes in no
  proxy variable. The delivery into a space this step assumed, `ContainerEnvironmentVariables`, caps a
  value at 256 characters, so 6d decision 8 puts the variables in the image (`docs/SMUS.md`).
- **5.6a** Staging keeps its DNS Firewall (2026-09-06), the question 6b step 5.1 deferred here. Filtering
  the internet ended with the last default route at 5.1; what is left is 5.7's job, closing the recursive
  resolver as an exfiltration channel, a property of a VPC where code runs, and Staging runs promoted
  models unattended. `dns_firewall = true` and the `./aws/dns-allowlist.py` row moved together.
- **5.7** The DNS Firewall was re-cut on 2026-09-06 in every compute VPC, its job no longer filtering the
  internet but closing the recursive resolver: the list went from 63 entries to 10, the families
  `*.amazonaws.com`, `*.api.aws`, `*.sagemaker.aws` and the two private zones, with the `BLOCK`-NXDOMAIN
  `*` rule kept. `VPC-Networking` carries none, since the proxy has to resolve. `*.sagemaker.aws` was
  missing from the step's list and would have orphaned the paid `sagemaker.studio` endpoint as an
  NXDOMAIN, so `vpc-egress-v0.8.0` makes that a plan-time failure: a precondition built from the same
  endpoint-service reading `NO_PROXY` uses, kept in a separate local because the two syntaxes are not
  translatable by transcription (Lesson 53). A single `*` at the top of the old Sandbox list (`f6bb316`,
  2026-08-23) had made the firewall a default-allow. `EXC-05` and `EXC-06` closed with the re-cut, and
  `EXC-04` the same day at `vpc-egress-v0.10.0` (`SUP-315`). `./aws/dns-allowlist.py` was re-aimed at
  Squid's planes (`hub-anchors.tf`, or the parameter with `--from-api`): `DN-1` every listed name answers;
  `DN-2` Squid's overlap outcomes, an apex beside its own `.x` being `FATAL: Bungled` (`SUP-331`); `DN-3`
  committed equals deployed, the first link of the chain whose second is `PX-3`; `DN-4` no plane is `open`
  except the ones a decision names (4.9).
- **5.8** The build host moved to `production/buildbox/` in `VPC-SharedServices`' private tier on
  2026-09-06, since the isolated tier has no route to the hub, and was exercised end to end; Stage 7 step
  6.5 later retired it. The run left facts the estate still uses: an explicit proxy is told in four places
  on a host (`/etc/environment`, a docker daemon drop-in, `~/.docker/config.json`, and the boot script's
  own exported environment); `dnf.conf`'s `proxy=` has no exclusion, so the bypass comes from the
  environment, and AL2023's repositories are reached by `s3.dualstack.<region>.amazonaws.com`, which
  `vpc-egress-v0.9.1` added to `NO_PROXY` for both gateway services (`SUP-081`; `v0.9.0` is abandoned on
  origin, Lesson 46); `public.ecr.aws` redirects blobs to a CloudFront distribution that must itself be on
  the plane, named from the access log since `docker pull` says only `Forbidden` — one distribution, never
  `.cloudfront.net` (`SUP-085`). Verified inside a build container: `pypi.org` 200, `example.com` 403, the
  AL2023 dualstack name 200 direct, a `docker pull` completed, and `http://10.32.0.10/` 403, 6.3's
  L7-bridge reading taken early.
- **5.9** The NAT contingency, restated 2026-09-06 (D38's third amendment): a NAT gateway is built only for
  a named service that needs the internet and cannot be told about a proxy, in that service's own VPC,
  with its own cost row and a removal trigger. MWAA Serverless is not one: its private-routing shape
  forbids a NAT route, and the requirements that demand NAT gateways belong to its public shape
  (Lesson 41). The one candidate was ECR's pull-through cache, whose first pull AWS documents as possibly
  needing a route to the internet, measured at [Stage 7](stage-07-gitlab-runners-ecr.md) step 5.2. 5.8's
  run added a fallback ranked first: pull the public image through the proxy and push it into ECR,
  exercised end to end that day with the layers on the free S3 gateway path. It does not make the
  pull-through cache work, which fetches upstream on the service's own behalf.

### 6. The readings that close the stage

Every claim in the stage is about a path, and a path is measured, never read off a diagram; each reading
had two distinguishable outcomes.

- **6.1** Measured 2026-09-07 by the user from a client whose `.conf` changed one line, `DNS = 10.31.0.2`,
  the `Endpoint` and `PublicKey` standing: the address transfer and the hand-copied key paying off. The
  DNS pair discriminated (`prod.awsds.internal` answered, `sandbox.internal` did not);
  `proxy.awsds.internal` resolved to a private address in the hub's public tier; there was no internet
  without the proxy; and `curl -x` printed the proxy's Elastic IP. The no-proxy reading
  was a timeout, not a refusal: the host had rejected 8453 packets, which only the counter on the refusing
  side shows (Lesson 55; 6.4 found the mechanism). The access log carried
  `10.90.0.2 CONNECT checkip.amazonaws.com:443 200`, a per-device address: 4.7's exemption and 4.11's log
  working end to end.
- **6.2** The client-plane shadowing closed on 2026-09-07, read by the user (Lesson 43's repair): from the
  tunnel, `agent.datazone.us-west-2.api.aws` and `<domain-id>.studio.us-west-2.sagemaker.aws` resolve to
  public addresses, and in a Chrome launched with `--proxy-server` alone the IdC start page, the portal, a
  project, its catalog tab and a JupyterLab space opened with no Local Network Access prompt (`SUP-330`,
  verification 3). A space started while `sandbox/egress` was down hung at *"IDE configuration in
  progress"* with a working terminal, until `make up ENV=sandbox` and a restart (`SUP-219`).
  `docs/NETWORK.md` §10 carries the readings.
- **6.3** The isolation was proven on 2026-09-06 from the Sandbox spoke, four readings added to the
  peering probe's user data and read on the console with `get-console-output`; the probes carry no IAM
  role, so the readings repeat with no SSM path:

  | reading | result | what it proves |
  |---|---|---|
  | internet **without** the proxy | silence | no default route, design B's core claim |
  | an address in `VPC-Workloads`, **through** the proxy | **403** | `http_access deny to_private` fires before every allow: the proxy is not an L7 bridge between VPCs |
  | a name on this plane | **200** | the peering, the proxy and this source CIDR's list |
  | a name on **no** plane | **403** | the allow-list is enforced, not merely configured |

  The refused probes use `http://`, because a refused `CONNECT` reads `000` at `curl` (`SUP-339`). The
  mirror was taken from `VPC-SharedServices` at 5.8 (`http://10.32.0.10/` → 403): `VPC-Workloads` has no
  probe, holding no endpoint for one (5.5). The probes' peers are derived from `PEERINGS`
  (`probe_peer_cidrs()`) since the hand-kept `PROBE_PEERS`, blind to pass 3's peering, surfaced here as a
  timeout (Lesson 33).
- **6.4** The drop rule was proven on 2026-09-07: the user's no-proxy `curl https://1.1.1.1` timed out, and
  once failed in 194 ms, while `./aws/vpn.py --on-host` read the `FORWARD` `REJECT` counter grow 21040 →
  27681 and the nat `RETURN` for the proxy's subnet grow only by the session's own proxy use. The host
  sent 4366 refusals and suppressed 23318: Linux rate-limits the ICMP a `REJECT` promises, per
  destination, and a laptop's refused background traffic drains the bucket (`SUP-335`), so the timeout
  was the host's silence, not the client's deafness. The `ip6tables` rule has never fired, a tunnelled
  IPv6 packet dying at the routing lookup (`SUP-338`). `vpn.py --on-host` reads the ICMP counters since;
  `docs/NETWORK.md` §7 holds the accounting.
- **6.5** Pass 6 closed on 2026-09-08. Both laptop proofs (the `s3-read-write` tool and
  `runbooks/sandbox-lake.md` §T's laptop half) ran from the new tunnel through the proxy as the Data
  Scientist, each vend naming its own role, and CloudTrail answered verification 4. The union was trimmed
  to `VPN_HOMES = [("production", "networking")]`: `identity/sso` `0 to add, 6 to change` as
  `awsds-infra-identity`, `data-governance/data` `No changes`. `sandbox/foundation` was unfrozen as
  `awsds-infra-sandbox-1`, `0 to add, 0 to change, 4 to destroy`: the Elastic IP forgotten by `removed {}`,
  and `sandbox.internal`, the world-open group, the host-key secret container and its policy destroyed.
  `terraform-live/sandbox/vpn/` was deleted with an empty state, its `layers.py` row with it. `VP-3`
  reads every account's security groups since, and read one world-open rule in the estate that day.
  `NT-10` was re-cut the same sitting: a client-plane seizure in a compute VPC is design B working, and
  only one in the hub is a finding (Lesson 50).
- **6.6** INT-16's closing choice, taken 2026-09-07 by the user after 6.2: (ii), a recorded acceptance of
  the portal's reach from any network with an IdC session, over (i), narrowing the domain execution role's
  calls to the proxy's address. [D39](../decisions/D39-access-by-identity.md) superseded it: the portal's
  ingress from any network is the design. Fallback (i) was authored nowhere. Its shape was `NotIpAddress`
  on the proxy's address and `StringNotEqualsIfExists` on `aws:SourceVpc`, keeping the `aws:userid` and
  `aws:ViaAWSService` carve-outs, and never AWS's `DenyUserAccessFromUnauthorizedVPCs`, whose
  `StringNotEquals` on `aws:SourceVpc` matches when the key is absent, as on every browser-origin call, and
  so denies the portal outright.
- **6.7** `docs/NETWORK.md` was rewritten on 2026-09-07 from the readings, not from this file: the
  `describe-*` calls across three profiles plus `NT-1`..`NT-12`, `PX-1`..`PX-5`, `DN-1`..`DN-4`,
  `VP-1`..`VP-9` and the rendered proxy parameter. `./scripts/check-network-doc.py` wants every subnet
  CIDR written literally. `docs/AWS_STATE.md`'s rows were restated as records.

### 7. Close the stage — cost, lifecycle and the operational instruments

The hub makes one account's `[D]` hosts a dependency of every other account's session, INT-21's
availability cost; left alone, a stopped hub host is a blackhole rather than an error.

- **7.1** `make hub-up` / `make hub-down` (2026-09-06) run `./scripts/slices.py up --env production
  --only vpn,proxy`, so a session starts the two hub hosts without GitLab or Production's `[E]` endpoints.
  `--only` narrows and never widens, is a closed list (an unknown name is an error, not a run that does
  nothing), and filters the `[D]` hook as well as the `[E]` loop. It takes no `ENV`: there is one hub.
- **7.2** A spoke's `make up` reads the hub hosts by their `Name` tags before the `[D]` hook and the first
  apply, and refuses while the proxy is stopped, naming it (2026-09-06; Stage 6g decision 2 dropped the
  WireGuard host from the refusal on 2026-09-17). A read that fails is waived with a printed reason, since
  a spoke operator may hold no Production session (Lesson 13); a read that succeeds and says `stopped` is
  what refuses.
- **7.3** `./aws/proxy.py` (2026-09-06), read-only with a typed `--on-host` fence around
  `ssm:SendCommand`, shaped after `vpn.py`: `PX-1` the security group admits TCP/3128 from the spoke and
  tunnel CIDRs only; `PX-2` no `http_access allow` precedes the private-destination deny, read from the
  committed template and the running host alike; `PX-3` the running lists equal the committed parameter;
  `PX-4` the access log group exists, a note while its export is decision due 4's. `PX-5`, the proxy's
  address in the persona deny, is retired after D39 rather than renumbered.
- **7.4** The cost was re-measured on 2026-09-06 against offer files republished 2026-08-31 (Lesson 6): the
  `us-west-2` Transit Gateway and Resolver-endpoint rows held, and `sa-east-1`'s Transit Gateway
  attachment, 0.09/h rather than 0.05, was corrected, the error having flattered the rejection (Lesson 7).
  `docs/plan/cost-model.md`'s hourly table was rewritten on the zero-NAT basis with counted endpoints, and
  `architecture.md` §4.3a's proxy cell names the measured host, sized up from a `t3.nano` after `dnf` was
  OOM-killed on 415 MiB (`SUP-405`), and its absent per-GB charge.

### 8. The split-tunnel client profile

The **monitored** profile, under which every earlier reading was taken, sends all of a laptop's traffic
into the tunnel and so through Squid: the institution's shape, and `objectives.md`'s. The user asked on
2026-09-08 for a **split-tunnel** profile beside it for building the project: the tunnel carries the
private address space only, and the client's internet leaves through its own uplink. The names are the
requirement's; *open* is a proxy plane's `mode`, a different object. The two profiles differ on the laptop
alone — one `AllowedIPs` line, the same key, no host edit, no roster row, no apply — because `AllowedIPs`
is a routing directive of the device's owner and never a control (`vpn.md` §C6), and the host's `FORWARD`
chain refuses every tunnel packet bound for the internet under either. `docs/NETWORK.md` §7 is the reach
table by profile, and `vpn.md` §C7 the rule for choosing.

- **8.1** `vpn.md` §C7, written 2026-09-08 from the design and the client's source, holds the two
  profiles: what each reaches and by which door, the one discipline (one profile active at a time, the
  same key being one peer on the host), and decisions due 5 and 6. The client runbook's §3.3 carries the
  second template, `AllowedIPs = 10.20.0.0/16, 10.30.0.0/16, 10.31.0.0/16, 10.32.0.0/16, 10.50.0.0/16,
  10.90.0.0/24`: the five VPC CIDRs and the tunnel's own range, never `10.0.0.0/8`, which captures a home
  LAN numbered in `10.x`. A new VPC adds its CIDR to that line.
- **8.2** The user amended the requirement on 2026-09-08: `objectives.md`'s VPN bullet names two types of
  VPN access, **monitored** and **split-tunnel**, with nothing changing on the cloud side. Claude's half:
  `institutional-delta.md`'s device-trust row, `docs/NETWORK.md` §7, the pair's row in `GLOSSARY.md`, and
  `architecture.md` §3's full-tunnel sentence.
- **8.3** Measured 2026-09-08 (02:30-02:53 UTC) by the user and Claude from the same laptop, the `.conf`
  matching the template line for line. The IPv4 default stays on `en0`, the six private routes sit on the
  `utun`, and the `utun` defaults in both families carry `I`, interface-scoped and inert (`SUP-337`): the
  discriminator is the flag, not the absence of a `fd90::` default. The tunnel's resolver answers every
  query (verification 5, `SUP-336`). `https://1.1.1.1` answered `301` in 10 ms direct, check 3 inverted;
  `checkip` printed the laptop's own address direct and the proxy's through it; `ssh -T git@github.com`
  reached GitHub. The persona pair on one command, the Data Scientist's `list-buckets`: direct, an explicit
  deny; through the proxy, an implicit one; and `list-caller-access-grants`, a read the persona holds,
  refused direct and listed the two `READWRITE` grants through the proxy. D39 has since removed the network
  branch those readings separated. `get-caller-identity` discriminates nothing: AWS documents that it
  needs no permission and that an explicit deny does not affect it. Check 1 is read on the WireGuard app's
  window, since `wg show` does not list a Network Extension tunnel.
- **8.4** `./aws/vpn.py --on-host` read the host before and after a deliberate burst under the
  split-tunnel profile (2026-09-08, 02:53:04Z and 02:55:01Z, both `ssm:SendCommand`s authorized by the
  user): `FORWARD` `REJECT` 82009 → 82009, `ip6tables` 0 → 0, the nat `RETURN` for the proxy's subnet
  3622 → 3624 (the two proxied calls and nothing else), `OutRateLimitHost` flat. The profile is what it
  claims, not merely a file that parsed (Lesson 54).
- **8.5** Restated on 2026-09-08 from the readings: `docs/NETWORK.md` §7 with a profile column, the
  client runbook's check 1, `vpn.md` §C7, and `lessons.md`'s second list (the App Store client's two
  behaviours). Two consequences went to the stages that own them. Stage 11 step 3.4 gained input (f): a
  split-tunnel portal session arrives from the laptop's own address, so 5.2's rule fires on the lab's own
  sessions unless the portal is opened in the proxied Chrome, and 5.2's arming test is taken under the
  monitored profile. 6d decision due 4 gained the line that Method 1's deep link is expected to work under
  split-tunnel with nothing configured, and 6d 7.5 reads it under both profiles. D39 later retired the
  Stage 11 input with 5.2's rule.

## Decisions due while executing

1. **The optional-endpoint trade for the two enabled blueprint families** (5.3). Taken 2026-09-06 by the
   user: both families stay enabled, and their endpoints are a per-apply flag (`GROUPS=...`), empty by
   default; `make help` documents it.
2. **The `sagemaker.runtime` AZ answer** (5.4). Taken 2026-09-06: pin the subnets (free; D9 intact).
3. **INT-16's closing choice** (6.6). Taken 2026-09-07: (ii), recorded acceptance; superseded by D39, which
   removed the requirement the acceptance deviated from.
4. **How the proxy's access log reaches Log Archive** (4.11). Taken 2026-09-08 by the user: (c), the
   365-day in-account retention stands until Stage 11, recorded. The rates were measured first
   (`PRICING.md`, `SUP-053`): the log ran 0.13-0.53 MB/day and Firehose is 0.029 USD/GB, under a cent a
   month whichever way, so the money did not decide. (a), a subscription filter into a Firehose in Log
   Archive, and (b), a scheduled `CreateExportTask` to a Log Archive bucket, both need objects built by
   hand in an account with no CLI profile and no IaC (Lesson 35's shape), while the record's destruction is
   not silent meanwhile: `DeleteLogGroup` and `PutRetentionPolicy` are management events on the
   organization trail, which lands in Log Archive. [Stage 11](stage-11-dlp.md) step 5.1 decides where
   every log the author must not own lands (its decision 7), and `/awsds/prod/proxy` joins that delivery;
   `PX-4` carries it as a note.
5. **One key, or one per profile** (8.1). Taken 2026-09-08 by the user: one key. The profile is invisible
   to the host; a key per profile would have named the profile in the handshake log at the price of a
   roster row per device, an instance replacement (`vpn.md` §K4), and a second tunnel address per device.
6. **Where the split-tunnel profile resolves** (8.1). Taken 2026-09-08 by the user: `DNS = 10.31.0.2` in
   both profiles, one line of difference between the two files. The App Store client applies a `DNS` line
   to every query (`SUP-336`), so under split-tunnel every name resolves through the hub, at one tunnel
   round trip per uncached name and with CDN answers geolocated to Oregon. The refinement, if that shows,
   is a scoped resolver with no `DNS` line (`/etc/resolver/awsds.internal` → `10.31.0.2` on macOS,
   `resolvectl domain %i ~awsds.internal ~awsds-pages.internal` on Linux), documented and not exercised;
   `dig` ignores scoped resolvers, so its reading is `dscacheutil -q host -a name proxy.awsds.internal`.

## Verifications to answer while executing

1. Does the allocation id survive the address transfer? **Answered 2026-09-06 at 4.5: no.** The address
   kept its value and arrived under a new `eipalloc-` id, so 4.6 imported the new id (`SUP-062`).
2. Does Session Manager reach both hub hosts through the IGW with no interface endpoint? **Answered
   2026-09-06: yes.** Both are read over SSM (`vpn.py --on-host`, `proxy.py --on-host`) with
   `VPC-Networking` carrying no endpoint.
3. Does the SMUS portal open with no browser grant once the client resolves in the hub? **Answered
   2026-09-07 at 6.2: yes.** The portal, the catalog tab and a JupyterLab space opened with no Local
   Network Access prompt, and both client-plane names resolve public from the tunnel.
4. Which door does a laptop's S3 call take after the re-keying, the hub's gateway endpoint or the proxy's
   public address? **Answered 2026-09-08 at 6.5: both, by service family.** `sts` arrived from the proxy's
   Elastic IP with no endpoint; `s3control` (`GetDataAccess`, `ListCallerAccessGrants`) from the proxy
   host's private address through `VPC-Networking`'s S3 gateway endpoint, so `trusted_vpce_ids` was
   complete (`SUP-042`).
5. Does the App Store client apply a `DNS` line to every query under a split `AllowedIPs`, as its source
   says (`matchDomains = [""]`)? **Answered 2026-09-08 at 8.3: yes.** `scutil --dns` lists the tunnel's
   resolver first with no domain restriction, `/etc/resolv.conf` names it, and `dig` resolved a private
   name through it (`SUP-336`).

## Risks

- **One stopped hub host takes every account's internet with it**, INT-21's availability cost; 7.1 and
  7.2 turn it from a blackhole into a refusal that names the proxy.
- **The split-tunnel profile becomes the only one used**, and the monitored one survives as a file nobody
  brings up (Lesson 5). `vpn.md` §C7 names the moments the monitored profile is mandatory, and an access
  log empty across a sitting that claims to have tested a persona is the finding.
- **A service that cannot use a proxy is discovered late**: 5.9's per-VPC NAT contingency is the answer.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
