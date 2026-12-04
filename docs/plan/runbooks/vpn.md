# Runbook — The VPN

The WireGuard host runs in `VPC-Networking`'s public tier in **Production** since
[Stage 6c](../stages/stage-06c-networking-hub.md) (2026-09-06): profile `awsds-infra-prod`, tag
`awsds-prod-vpn`, slice `production/vpn/`, with its `[P]` anchors (the Elastic IP `52.89.212.1`, the
security group and the host-key secret) in `production/networking/` (§S1). A client's `DNS` is
`10.31.0.2`, `VPC-Networking`'s resolver (client runbook §3.3): a VPC's `.2` resolver answers only
queries born inside that VPC, never across a peering, so with any other value the tunnel comes up and
nothing resolves. The host is not a NAT: it rejects every tunnel packet not bound for an RFC1918 address,
and a client's internet is the proxy's, by name ([D38](../decisions/D38-single-egress-hub.md)). The
tunnel is required for the private network only; AWS is reached by identity, from any network (§S4).

Every reading in this file was taken under the **monitored** profile; the split-tunnel profile is §C7.
The procedures a device's owner follows — the session up and down, the `.conf`, up with its four checks,
down, and the proxy on macOS and Linux — are
[`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md).

| | |
|---|---|
| **Scope** | The whole VPN surface. **Part S — the system**: the pieces and which slice owns each, how a packet travels, what the VPN is not (the `egress/` slices), the host-only start and stop (§S5; the session order is the client runbook's §1 and §2) and the host's shape (§S6). **Part C — the client**: what an enrolled device may reach (§C5a), the failure modes WireGuard is silent about (§C4), the cost (§C5), the IPv6 address that routes nowhere (§C6) and the two profiles (§C7); the procedure itself (the `.conf`, up, the four checks, down) is [`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3. **Part K — the server**: the shell on the host (§K0a), the two kinds of key pair, and the procedures — recovery, revocation, host rotation, device rotation (the last also being how a device is *added*) |
| **Operator** | Parts S and K: the **infrastructure user**, profile `awsds-infra-prod` (`InfrastructureAccess` in `Production`). Part C: the device's owner, on the device — no AWS profile and no SSO session; nothing in that part calls an AWS API |
| **The standing rules** | **Loss is answered by recovery, never by rotation** (Part K): a new host key forces an instance replacement and breaks every client config at once, because each pins the server's public key. Rotate for compromise (§K3), recover for loss (§K1); Secrets Manager's own rotation feature is the mechanised violation, off forever (§K5, `VP-9`). **Full tunnel in the monitored profile** (Part C): `AllowedIPs = 0.0.0.0/0, ::/0`, both families. Under [D38](../decisions/D38-single-egress-hub.md) the tunnel host reaches no public address, so the laptop's whole internet, AWS calls included, travels tunnel → proxy and is logged. The split-tunnel profile (§C7) sends the internet out the laptop's own uplink on purpose |
| **The picture around it** | [`docs/NETWORK.md`](../../NETWORK.md) — every VPC, subnet, route table and address in the estate, and where this host sits. This file is the procedure; that one is a packet's whole path |

---

## Part S — the system: components, topology, and the host's power state

*The readings in this part were taken in the account (route tables, endpoint ids, bucket-policy
conditions read back), not inferred from the code; the dates mark them.*

### S1. The components, and which slice owns each

The VPN is two slices plus a tracked roster, split along the `[P]`/`[D]` line (D11): what must survive
forever, and what is powered off between sessions. All of it is in Production, in `VPC-Networking`,
beside the proxy.

| Piece | Where · layer | What it is |
|---|---|---|
| The **Elastic IP** allocation | `production/networking/` · `[P]` | `52.89.212.1`, the one stable address, pinned by every client (`Endpoint =`). It survives every host stop, start and replacement; only its *association* follows the instance. No policy names it (§S4) |
| The **security group** `awsds-prod-vpn` | `production/networking/` · `[P]` | carries the estate's only world-open rule, UDP/51820; `VP-3` reads every account's security groups and expects exactly that one |
| The **host-key secret** `awsds-prod-vpn-host-key` | `production/networking/` · `[P]` | the container for the host's private key, read by the instance at boot; resource-policy deny on every other reader (§K0) |
| The **WireGuard host** | `production/vpn/` · `[D]` | one **x86_64** burstable instance in `VPC-Networking`'s public subnet, `usw2-az1`. `t3.nano` by default, the size a slice parameter (§S6), tag `Name=awsds-prod-vpn` — the tag is what everything looks the host up by (§K0a). `wg0` at `10.90.0.1/24`, MTU 1280, IMDSv2 required, no port 22, no key pair; the shell is SSM (§K0a) |
| Its **name** `vpn.awsds.internal` | `production/vpn/` · `[D]` | an A record at the host's private address, in the `[P]` apex zone |
| The **handshake log + alarm** | `production/vpn/` · `[D]` | log group `/awsds/prod/vpn` (30 days) with per-peer named lines, and the health alarm `awsds-prod-vpn-health` |
| The **roster** `peers.auto.tfvars` | the repository (tracked) | every enrolled device's public key and `host` number. Public halves only; the shape gate `./scripts/check-tfvars-shape.py` refuses the regressions it can see (§K5). Each entry costs the host's user data about 160 bytes, and the plan refuses a user data over EC2's 16,384: 1,928 bytes were free on 2026-11-22, and `module.wireguard.user_data_bytes` in `terraform console` reads the count |
| **The proxy** — not part of the VPN | `production/proxy/` · `[D]` + `production/networking/` · `[P]` | a second `[D]` host in the same subnet: Squid, at `proxy.awsds.internal:3128`, on the public address its instance is given at start. It is the estate's only way to the internet, and therefore the client's, with its own instrument (`./aws/proxy.py`, `PX-1`..`PX-4`). It is listed here because a VPN session that cannot reach it has no internet, and because `make hub-up` starts both (§S5) |

`./aws/vpn.py` reads all of it, `VP-1` through `VP-9` (`VP-8` retired), with Production as its VPN home
(`VPN_HOME_PROFILE`), and is the first thing to run when a question about this system comes up.

### S2. The topology — how a packet travels

The host sits in the public subnet of `VPC-Networking` and is not a way out (measured 2026-09-06, Stage
6c pass 4).

```
laptop 10.90.0.2 ──wg0──▶ host 10.31.160.x  (wg0 at 10.90.0.1)
                              │
                              │  FORWARD chain, D38's perimeter:
                              │    -d 10.0.0.0/8, 172.16/12, 192.168/16   ACCEPT
                              │    anything else                          REJECT icmp-admin-prohibited
                              ▼
          ┌───────────────────┼───────────────────────────┬─────────────────────────┐
          ▼                   ▼                           ▼                         ▼
   the PROXY, by name       the four spoke CIDRs    S3 / DynamoDB prefix     0.0.0.0/0 → IGW
   not masqueraded:          over peerings           lists → the [P] gateway  (the host's own
   Squid sees 10.90.0.x      (masqueraded)           endpoints               traffic only - no
                                                                             tunnel packet
                                                                             reaches it)
```

Three mechanisms, which must not be confused:

- **The FORWARD chain is the perimeter, not a route.** `wg0`'s `PostUp` accepts forwarded packets bound
  for RFC1918 and rejects the rest with `icmp-admin-prohibited`. There is no route to remove: the host
  has an IGW default in its subnet because it needs one itself (the SSM agent, the CloudWatch agent, its
  own `dnf`), and it carries no tunnel packet there.
  The host refuses and the client usually sees a timeout (measured 2026-09-07): the host rate-limits the
  ICMP errors it sends, per destination, and a laptop whose background applications are refused several
  times a second drains the bucket — **23318** of 27681 refusals silenced at Stage 6c step 6.4
  (`SUP-335`). The sender retransmits until it gives up, and fails fast (`curl: (7) … after 194 ms`)
  when a token happens to be free; macOS honours the ICMP the moment it arrives. The counters are the
  only place the refusal is legible — the
  rule's, and `/proc/net/snmp`'s `Icmp` line — which is why §C4's escalation path is
  `iptables -L FORWARD -n -v` over an SSM session rather than a better reading of the client's error. The
  rejected-packet count also measures how much the laptop tries to send straight to the internet while a
  full tunnel is up.
- **The masquerade has a hole in it.** Everything forwarded is source-NATed to the host's own address
  except traffic bound for the public tier, so Squid sees `10.90.0.x` and the proxy's access log carries
  a per-device address. It costs the ENI's `source_dest_check`, which is off, and it needs the route
  below.
  Do not widen the exemption to the whole VPC CIDR. The resolver at `10.31.0.2` lives inside
  `10.31.0.0/16` and is not in a public subnet; exempting the `/16` would stop masquerading DNS, the
  resolver would see a `10.90.0.x` source it does not serve, and the tunnel's DNS would die with
  everything else still working.
- **One route, in one table — the estate's only sight of `10.90.0.0/24`.** `10.90.0.0/24 → the host's
  ENI` in `VPC-Networking`'s public route table, so the proxy's replies find their way back. It never
  leaves the VPC; `NT-4` asserts both halves: no route overlapping the tunnel range outside the hub, and
  exactly one inside it.

A client can reach three things: RFC1918 addresses the peerings carry, the private zones the hub's
resolver answers for, and whatever the proxy's `tunnel` plane allows. The third is a policy list in
`production/networking/`'s SSM parameter; `./aws/dns-allowlist.py` resolves every name on it.

### S3. The `egress/` slices, outside the VPN path

No `egress/` slice is part of the VPN path, and starting one for a VPN session is pure cost. The split
is topological:

| | The VPN host (`production/vpn/`, `[D]`) | An `egress/` slice (`[E]`) |
|---|---|---|
| Serves | devices **outside** AWS, over the tunnel | resources **inside** a private subnet, with no public address |
| Exit | none for tunnel traffic: the client's internet is the **proxy**, a separate `[D]` host | none. There are zero NAT gateways in this estate (D38); an `egress/` slice is interface endpoints and, in Sandbox, Staging and `VPC-Workloads`, a DNS Firewall |
| Endpoints | the `[P]` **gateway** endpoints of the hub (free, always there) | the `[E]` **interface** endpoints, billed hourly, new ids every `make up` |
| Who needs it | a laptop reaching a private address or name, and the monitored profile's internet (§S4) | Stage 6's notebooks, Stage 7's GitLab host and runners — anything that lives in a private subnet, whose only management path is the `ssm` trio |
| At-rest burn | USD 0.0052/h on D4's `t3.nano`, plus the proxy's 0.0208 and its public IPv4's 0.005 | 0.010/h per interface endpoint; `make status` prices each slice by the endpoints its state holds |

A session that needs only the tunnel starts only the hub (§S5): `make hub-up`, 0.0310/h
(`scripts/tfhygiene/layers.py`).

The host is a NAT for no subnet: the isolated-tier NAT it carried until 2026-09-06 is retired, and its
input `vpc_nat_cidrs` with it at `wireguard-v0.5.0`. Lesson 28, reach is an intersection, applies to the
proxy: a spoke its security group admits and its allow-list has never heard of is reachable and mute.

### S4. What the tunnel is required for

The private network, and nothing else ([D39](../decisions/D39-access-by-identity.md)): a private address
or an `awsds.internal` name — GitLab and Pages, the proxy, a host. A person reaches the AWS console, the
APIs and the SageMaker Unified Studio portal with an Identity Center session from any network, tunnel up
or down, with or without the proxy.

- **No permission set carries a network condition.** No set, `InfrastructureAccess` included, has a
  statement testing `aws:SourceIp`, `aws:SourceVpc` or `aws:SourceVpce`; `./aws/vpn.py` `VP-7` fails
  the day one appears.
- **The lake admits a laptop by principal, and only for the drop-box write.** `DenyOutsideTrustedNetworks`
  on the five `awsds-data-*` buckets admits a consumer's gateway endpoint, a `Data Governance` principal,
  or a service acting for its caller, and names no address. `VPC-Networking`'s gateway endpoint is not a
  trusted one, so the tunnel adds nothing at the lake. `DataScientistAccess`'s `s3:PutObject` into the
  drop-box's `incoming/*` is admitted from any network; any other call a laptop makes to a lake bucket,
  as a principal outside `Data Governance`, is refused at the resource
  ([`data-governance/data/README.md`](../../../terraform-live/data-governance/data/README.md)).
- **The access log records what a connected laptop reached, never who reached AWS.** A call made
  outside the proxy leaves no line in `/awsds/prod/proxy`; CloudTrail's per-principal record is what
  attributes it.

### S5. Start and stop the host

The session lifecycle — `make hub-up`, a spoke's `make up ENV=…`, and the order down — is
[`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §1 and §2.

`[D]` means the host is stopped between sessions and started for one — never destroyed, never re-applied
by a lifecycle target (refusal 5 in `scripts/tfhygiene/layers.py`). Across stop/start nothing moves: the
Elastic IP stays associated (Stage 4 verification (ii), `VP-2`), the EBS volume keeps `/etc/wireguard/`,
and every client config stays valid.

**The host-only start**, when the tooling is unavailable or the question is exactly one host: two
commands as the infrastructure user in Production (`InfrastructureAccess`). Neither needs the tunnel,
which is what makes this the way back in. The instance id is `[D]` state: it survives stop/start, but a
roster change replaces the host and the id with it (§K2/§K4), so it is looked up at the moment of use by
the Name tag and written down nowhere:

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 describe-instances --region us-west-2 --filters 'Name=tag:Name,Values=awsds-prod-vpn' --query 'Reservations[].Instances[].[InstanceId,State.Name]' --output text
```

No state filter, on purpose: a `stopped` row is D11 working; no row at all is a finding (the slice was
never applied, or the host is gone). Then, with the id the read printed:

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 start-instances --region us-west-2 --instance-ids <INSTANCE_ID>
```

The guarded one-liner, for when the lookup must be programmatic — a `&&`-chain that carries an empty id
forward converts "no host" into a confusing downstream error (Lesson 25):

```bash
ID=$(AWS_PROFILE=awsds-infra-prod aws ec2 describe-instances --region us-west-2 --filters 'Name=tag:Name,Values=awsds-prod-vpn' --query 'Reservations[0].Instances[0].InstanceId' --output text); if [ -z "$ID" ] || [ "$ID" = "None" ]; then echo "no VPN host found - a finding, not a retry"; else AWS_PROFILE=awsds-infra-prod aws ec2 start-instances --region us-west-2 --instance-ids "$ID"; fi
```

Starting only the WireGuard host is half a session: the tunnel comes up and the client has no internet,
because the internet is the proxy — `awsds-prod-proxy`, the same two commands with the other tag. `make
hub-up` is the form that cannot forget one of them.

§K0a's other two lookups — `./aws/vpn.py` and `terraform output -raw instance_id` — answer the same
question with more context around it.

**`InsufficientInstanceCapacity` on start is transient until proven otherwise: retry, change nothing**
(measured 2026-08-19). A stopped instance holds no hardware, so every start re-contests capacity like a
fresh launch, and a nano pinned to one AZ is where the pool runs dry first. The first start after a
`make down` returned exactly this — `An error occurred (InsufficientInstanceCapacity) … reached max
retries: 2` — with the instance left cleanly `stopped`, the type confirmed *offered* in the AZ (so not a
configuration problem), and the retry succeeding minutes later. If it persists for ~30 minutes, the
fallback is `t3.micro`, an admitted value of the slice's `instance_type` parameter (§S6): the interface
key comes from the `[P]` secret and the address from the `[P]` allocation, so client configs do not move
(measured at Stage 4 step 4.2). Never an AZ change — the subnets anchor on `zone_id` in `[P]`
`production/networking/` — and never a configuration change on the first transient signal. The reading
was taken on Graviton (`t4g.nano`, the host's family until 2026-08-20): it carries the procedure, which
is EC2 behaviour, and not a claim that the `t3` pool in this zone runs dry the same way.

**After the start**: `./aws/vpn.py` must read `running` with everything passing; the SSM agent needs a
further minute before a shell works (§K0a's `Online` check); the tunnel itself needs only the handshake
(client runbook §3.4).

**The direct stop**, when the tooling is unavailable — after the tunnel is down on every device (client
runbook §2; with a full tunnel up, a stopped host strands the laptop's default route until `wg-quick
down` runs):

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 stop-instances --region us-west-2 --instance-ids <INSTANCE_ID>
```

**What bills while everything is stopped** is the monthly floor, not an hourly rate: the tunnel's
Elastic IP (~USD 3.65), the host-key secret ~0.40, and the two 8 GB gp3 volumes. The proxy's address is
its instance's own and bills only while it runs (6g decision 1).
`make status` sums the hourly side as its passive burn; the floor is `docs/plan/cost-model.md`'s.

### S6. Switch the host's shape — `instance_type` and `root_volume_size`

The host's shape is two parameters of `production/vpn/`, both held in one tracked tfvars:
`instance_type` — `t3.nano` (D4's shape, the default) for a tunnel that only forwards, `t3.medium`
(2 vCPU, 4 GiB) when the host needs room to work in, `t3.micro` as §S5's capacity fallback — and
`root_volume_size`, GiB of gp3 root disk, `8` by default. They are not symmetrical: the type switches in
both directions, the disk only grows.

**Every size above builds from `wireguard-v0.8.1` on, the nano included.** A cold `dnf` on AL2023 peaks
at about 620 MiB (the repository's metadata was 91 MB on 2026-11-21), the nano holds 415 MiB of RAM and
as much zram, and on v0.7.0 the OOM killer took its first boot's install (`SUP-405`, `SUP-406`). The user
data's step (0) writes a 1 GiB swap file and masks update-motd, whose `dnf check-update` runs at every
boot, before the first `dnf`. Measured on 2026-11-22: the nano's first boot on v0.8.1 finished step (1)'s
`dnf` in 65 s and reached `END` 86 s after power-on, with no OOM line. The swap file stays on the disk,
so a size switch is the stop and start below.

**The AMI decides the family; the parameter decides only the size within it.** The `wireguard` module
pins the Amazon Linux 2023 x86_64 image by SSM parameter —
`/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` — and an AMI is specific to its
processor architecture, so every value assigned is an Intel/AMD one. `t3.medium` and
`t4g.medium` are the same 2 vCPU / 4 GiB shape and are not interchangeable here: `t4g` is arm64, and EC2
refuses the request rather than handing back a host that boots badly. The variable carries no
`validation` block, so EC2's refusal at apply is the architecture check; a size outside the three above is
chosen with the two pre-flight reads below.

**A change of architecture is a host replacement, never a switch.** Graviton is not a value of this
parameter: it is an AMI change inside the module (a different SSM parameter), as the move from arm64 to
x86_64 was on 2026-08-20 (`wireguard-v0.3.0`, D4 amended). The plan reads `must be replaced`, the signal
to stop and read §K2/§K4. What survives is what is `[P]`: the address (`production/networking/`'s
Elastic IP) and the server's public key (its private half in `production/networking/`'s secret,
re-fetched at first boot), so no client `.conf` changes and no device is re-enrolled. The root volume
does not survive, nor anything ever put on the host by hand: `/etc/wireguard/` is rebuilt by the user
data from the `[P]` secret and the tracked roster. A `root_volume_size` already grown is re-created at
its assigned size, since a replacement is not a `ModifyVolume`. The user data is architecture-neutral
(the module's header).

#### How the shape is selected — `instance_type.auto.tfvars`

`terraform-live/production/vpn/instance_type.auto.tfvars` is tracked, and is the only tfvars in this
tree a person edits to change what is running. Its name is narrower than its contents — it also holds
the disk key — and its header says why it is not renamed.

| To | Do | Then |
|---|---|---|
| **Switch the type up** | assign it: `instance_type = "t3.medium"` | `terraform apply` on the slice |
| **Go back to the default type** | **comment the assignment out** | `terraform apply` on the slice |
| **Grow the disk** | assign it: `root_volume_size = 64` | `terraform apply` on the slice |
| **Shrink the disk** | **not an apply of this file**: a host replacement | EBS cannot shrink a volume — see below |

With nothing assigned, `variables.tf`'s defaults govern — `t3.nano`, D4's shape, on 8 GiB — so for the
type, commenting the line out is the way back, and the plan reads `~ instance_type` with `1 to change`
in that direction as it did on the way up (both readings measured 2026-08-20, on a bare `plan` with no
flags). For the disk the same act does not do the same thing; the next subsection is that difference.

Three properties of this arrangement, each chosen against a specific failure:

- **The `.auto.` in the filename is load-bearing.** Terraform auto-loads any `*.auto.tfvars` in the
  working directory, so the file is read by a bare apply:

  ```bash
  AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/vpn apply -input=false
  ```

  There is no `-var-file` to forget. A forgotten one would plan the host back to the default with
  nothing to warn you: the plan reads `1 to change` either way.
- **It is tracked, and `.gitignore` names it in full.** The way back to the default is a commented-out
  line, a change that has to reach the repository as reliably as the one that set it, and the negation
  names the file in full so it cannot admit the generated `terraform.auto.tfvars` beside it, which holds
  the region and the CIDR.
- **`./scripts/check-tfvars-shape.py` allows it exactly the two keys above.** The file is committable
  because both are sizes — no id, no address, no key material; the gate keeps that true when somebody
  adds `zone_index` or a CIDR. A key belongs in this file only if it is a size.

`make up` / `make down` do nothing with this: a `[D]` slice is started and stopped, never applied
(refusal 5), so every change here is a deliberate apply.

#### The disk — `root_volume_size`, and how it differs from the type

**It only goes up.** An EBS volume is grown in place — the provider issues `ModifyVolume`, without even
stopping the instance — but EBS cannot shrink a volume. Commenting the assignment out plans the shrink as
an in-place change, `~ volume_size 64 -> 8` with `1 to change`, and the apply fails at `ModifyVolume`
with *"InvalidParameterValue: New size cannot be smaller than existing size"*; no flag, re-run or `force`
completes it (measured 2026-08-21, `SUP-314`). Going smaller is a host replacement, an explicit
`-replace` of the instance (§K3 step 4's form), which read `2 to add, 1 to change, 2 to destroy` and
deleted the old volume with the old instance: a new root volume, `/etc/wireguard/` rebuilt from the `[P]`
secret and the roster — Part K's territory. Assign the disk expecting to keep it.

**Growing the volume is not growing the filesystem.** `ModifyVolume` hands the instance more block
device; the partition and the XFS filesystem on top of it are untouched until something grows them, and
on AL2023 that something is cloud-init's `growpart`, which runs at boot:

| If the disk change… | The filesystem… |
|---|---|
| rides along with an `instance_type` switch | grows by itself — that apply stops and starts the host, so `growpart` runs |
| goes out **alone**, host left running | does **not** grow, until a reboot or until the pair below is run by hand |

The by-hand pair, in an SSM session (§K0a), when the volume grew and the host was not restarted:

```bash
sudo growpart /dev/nvme0n1 1 && sudo xfs_growfs -d /
```

**It is a standing cost, where the type is an hourly one.** A stopped instance bills nothing per hour;
its EBS volume bills every hour of the month — the deal a `[D]` slice makes, which
`scripts/tfhygiene/layers.py`'s own comment says about the volume and the Elastic IP. At the `us-west-2`
gp3 rate of **0.08 USD/GB-mo** (`docs/PRICING.md` §8):

| `root_volume_size` | USD/month, standing, tunnel up or down |
|---|---|
| 8 GiB — the default, and what the cost tables are written against | ~0.64 |
| 64 GiB | ~5.12 |
| 128 GiB — the validation's ceiling | ~10.24 |

The ceiling is where a fat-fingered `640` — ~51 USD/month, D12's whole budget, on a host that may never
be started — is caught at plan time rather than on a bill. Raising it is a decision taken against that
budget, with this table in hand.

#### What is not coupled to these parameters

**The cost model stays written against `t3.nano` on 8 GiB.** `scripts/tfhygiene/layers.py` carries
`0.0052` for the slice and `docs/PRICING.md` §3's WireGuard row prices the nano, and neither follows the
parameter. While a larger host runs, `make status` understates the passive burn: a `t3.medium` is
**0.0416 USD/h**, eight times the figure quoted (`docs/PRICING.md` §8, beside the Graviton rates the
host left). One baseline in the cost tables beats a table that drifts with a knob.

The disk understates in a worse direction. `docs/PRICING.md` §2's `WireGuard EBS (8 GB) + CloudWatch
logs` row prices the default and does not follow this file either, so at 64 GiB the monthly floor is
understated by **~4.50 USD**, and that gap accrues while the lab is shut down. `docs/PRICING.md` prices
what a fresh clone builds; what a particular host was grown to is this section's table, and the log's.

**`./aws/vpn.py` reports the shape, it does not judge it.** `VP-1` passes at any admitted shape and,
when the type or the root volume is not the baseline (`BASELINE_INSTANCE_TYPE`,
`BASELINE_ROOT_VOLUME_SIZE_GIB`), names what it found and the cost line it understates: the hourly
figures for the type, the monthly floor for the disk. A check that failed here would go red about a
change somebody made on purpose (Lesson 31); a check that stayed silent would leave the cost gap with
nowhere to surface.

#### Before the switch — the pre-flight reads

As the infrastructure user in Production (`InfrastructureAccess`, profile `awsds-infra-prod`):

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 describe-instance-types --region us-west-2 --instance-types t3.medium --query 'InstanceTypes[].[InstanceType,ProcessorInfo.SupportedArchitectures[0],VCpuInfo.DefaultVCpus,MemoryInfo.SizeInMiB]' --output text
```

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 describe-instance-type-offerings --region us-west-2 --location-type availability-zone-id --filters 'Name=instance-type,Values=t3.medium' --query 'InstanceTypeOfferings[].Location' --output text
```

The first is the architecture check: `x86_64`, or stop here. The second is the one people skip: the host
is pinned to one zone id by `zone_index`, and the subnets it may use are `[P]` in
`production/networking/`, so a type not offered in that zone is a type this host cannot have — the
symptom arrives later, as an `InsufficientInstanceCapacity` that looks like §S5's transient one and
never clears. Run it for the size being selected: `t4g.medium`, read as offered in all four `us-west-2`
zone ids on 2026-08-20, says nothing about a `t3` size.

The price, when the size being selected has no row yet — `us-east-1` regardless of where the instance
runs, because that is where the endpoint lives, and it needs a session like any other call
(`docs/PRICING.md` §0's `curl` against the bulk endpoint is the credential-free alternative):

```bash
AWS_PROFILE=awsds-infra-prod aws pricing get-products --region us-east-1 --service-code AmazonEC2 --filters 'Type=TERM_MATCH,Field=instanceType,Value=t3.medium' 'Type=TERM_MATCH,Field=regionCode,Value=us-west-2' 'Type=TERM_MATCH,Field=operatingSystem,Value=Linux' 'Type=TERM_MATCH,Field=tenancy,Value=Shared' 'Type=TERM_MATCH,Field=preInstalledSw,Value=NA' 'Type=TERM_MATCH,Field=capacitystatus,Value=Used' --query 'PriceList' --output text | jq -r '.terms.OnDemand|to_entries[0].value.priceDimensions|to_entries[0].value.pricePerUnit.USD'
```

#### The switch itself — a stop and a start, performed by Terraform

EC2 requires the instance to be stopped before its type changes; the AWS provider does the stop, the
modify and the start itself, in one apply. Read the plan and confirm which shape it is:

```bash
AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/vpn plan -input=false
```

No `-var` and no `-var-file` follows `plan`: the tfvars is auto-loaded.

- **`~ instance_type` with `Plan: 0 to add, 1 to change, 0 to destroy`** — the switch, the expected
  reading in either direction.
- **`~ root_block_device[0].volume_size`, and still `1 to change`** — the disk. `root_block_device` is a
  block inside `aws_instance`, not a resource of its own, so moving both keys in one apply still counts
  one changed resource. `1 to change` is not by itself proof that only the type moved, and a shrink reads
  the same way until its apply fails (`SUP-314`): read the attribute lines and the arrow's direction, not
  the tally.
- **anything `must be replaced`** — not a shape change. Something else moved with it — the user data,
  the roster, or the AMI parameter, which the plan prints as `ami = (sensitive value) # forces
  replacement` (`SUP-312`) — and the consequences are §K2/§K4's.

Then the apply, in the order the session teardown establishes:

1. **Tunnel down on each device first**
   ([`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3.5). With a full tunnel
   up, a stopped host strands the laptop's default route until `wg-quick down` runs.
2. `terraform apply` on the slice — a deliberate, authorized apply
   (`docs/plan/runbooks/terraform-changes.md`). Nothing to pass: the file is already what the plan just
   read.
3. Bring the tunnel back up (client runbook §3.4) and read its checks.

**What survives** — the same in both directions:

| Survives | Because |
|---|---|
| The **instance id** | it is a modify, not a replacement — the same instance restarts |
| `/etc/wireguard/`, so the **host's private key and the peer roster** | the EBS root volume is kept across stop/start, and a `ModifyVolume` that grows it keeps its contents too. The user data does **not** re-run — it is first-boot only — so nothing re-fetches the `[P]` secret, and nothing needs to |
| The **address**, so **every client `.conf` stays valid** | the public IPv4 is the `[P]` **Elastic IP**. The documented "we release the public address on stop/start" warning applies to *auto-assigned* addresses; this host has none (`associate_public_ip_address = false`) |
| The **private IPv4**, and with it the security group, the subnet and the AZ | stop/start keeps the primary ENI |

**After — the readings, in the order they become answerable.** `./aws/vpn.py` first: `VP-1` must name the
new shape with `state running`, and `VP-2` must still read the Elastic IP associated (the one loss that
would be silent until a client tried to connect). The SSM agent needs a further minute before a shell
works (§K0a's `Online` check). The tunnel itself needs only the handshake (client runbook §3.4). `make
status` keeps quoting the nano rate — expected, per the coupling note above.

**If the disk moved, read both halves.** `VP-1` and section 2's `ROOT DISK` column report the block
device (`DescribeVolumes`); the filesystem is read inside the host, by `./aws/vpn.py --on-host` (section
2a) or in a shell (§K0a):

```bash
lsblk && df -h /
```

`lsblk` must show the new size on the device, and `df -h /` the new size on the filesystem. They can
disagree (the `growpart` note above): a device that grew under a filesystem that did not is a host with
the space it was billed for and none of the space it was given. Read both.

**If the start fails with `InsufficientInstanceCapacity`, §S5's rule holds: retry, change nothing.** A
stopped instance holds no hardware, and a switch re-contests the pool at the new size in the same pinned
AZ. Transient until proven otherwise, and the `describe-instance-type-offerings` read above is what
proves it is not a configuration problem. §S5's fallback is `t3.micro`, an admitted value of this
parameter, so the fallback is this same procedure with a different value in the same file.

---

## Part C — the client: what it may reach, and when it does not work

*The procedure — the values, writing the `.conf`, up with its checks, down — is
[`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3, beside the proxy
configuration of the same laptop (its §4). This part holds what a device's owner needs once the
procedure has been followed: the failure modes WireGuard is silent about by design (§C4), the cost
(§C5), the planes (§C5a), the IPv6 address that routes nowhere (§C6) and the two profiles (§C7). The
operator is the device's owner, on the device: nothing in this part calls an AWS API.*

### C0-C3. The values, the config, up with its checks, and down

All four are [`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3. Two rules
stay here because they belong to the design rather than to the procedure. **Full tunnel in the
monitored profile** — the standing rules above say what it carries, and §C7 is the split-tunnel
profile beside it. And if `PublicKey` or `Endpoint` ever changes without §K3 having been run, that is a
finding, not a reconnection problem.

### C4. When it does not work

- **The handshake works, `wg show` counts traffic both ways, DNS answers — and no site loads.** This is
  **MTU** (measured 2026-08-17, on phone tethering; `SUP-329`). The symptom is graded by packet size: the
  148-byte handshake and a DNS query succeed, a TLS exchange's full-MSS certificate chain times out, and
  WireGuard's DF bit drops the oversized packet with no error at either end, so the natural suspicion is
  a broken host. Two answered `dig`s rule the host out on their own: the VPC
  resolver replies only if the packet was forwarded *and* source-NATed to an address inside the VPC, so
  DNS working means the whole server side is working.
  The fix is `MTU = 1280` under `[Interface]` (already in the client runbook's template, §3.3 — if a
  config predates it, this is what to add). Take the tunnel down and up: editing the file while the
  interface is up does not change its MTU.
  The server pins 1280 as well, so a config missing the line still receives fine and stalls on what it
  *sends* — large uploads, a `git push`, a form with an attachment. A device with no `MTU` line stalling
  in both directions is a finding about the server's pin, not a client problem: read `ip link show wg0`
  on the host in a Session Manager shell (§K0a; `./aws/vpn.py --on-host` does not read it) and expect
  `mtu 1280`. To confirm it was MTU rather than assume it, before and after:

  ```bash
  ping -D -s 1372 -c 3 10.90.0.1 ; ping -D -s 1200 -c 3 10.90.0.1
  ```

  `-D` sets don't-fragment; 1372 of payload is 1400 bytes on the wire. 1200 passing while 1372 fails is
  the proof; both failing means the problem is elsewhere and the next bullet is where to look.
  The target is `10.90.0.1` and not a public address: the host rejects every forwarded packet not bound
  for an RFC1918 address, so against `1.1.1.1` both sizes fail identically and the reading says nothing.
  `10.90.0.1` is `wg0`'s own address, the tunnel's far end, so it isolates the tunnel from everything
  beyond it and is reached by the host's INPUT path rather than its FORWARD chain, where the rejection
  rule does not apply.
  *First use of this form is also its first verification: if both sizes fail here, say so rather than
  concluding MTU.*
- **No handshake ever appears, and there is no error.** The network is dropping **outbound UDP/51820** —
  common on corporate and café Wi-Fi. WireGuard is silent about it by design: it is a UDP protocol that
  never answers unauthenticated packets, so there is nothing to time out visibly. Test from another
  network before suspecting anything in AWS.
- **IPv6 appears broken while connected — and it must.** The tunnel carries a ULA (`fd90::/64`) so that
  the client's `AllowedIPs = ::/0` is a real route, and the host refuses every IPv6 packet it receives
  (§C6). Without the ULA the directive is inert — `wg-quick` installs a route only for a family the
  interface has an address in (`SUP-332`) — so every IPv6 application leaves outside the tunnel and
  outside the proxy's log (Lesson 56, measured). Happy Eyeballs falls back to IPv4; a site may pause a
  moment first.
- **`handshake_age_s` grows without resetting** in the log group `/awsds/prod/vpn`. With
  `PersistentKeepalive = 25` the keepalives count as data, so a live tunnel renegotiates about every two
  minutes and the age returns to zero on its own. **An age that only grows means the client stopped
  sending** — the tunnel was taken down (the ordinary case), or the device slept, the network changed,
  or a NAT expired the UDP mapping. The log cannot tell those apart; the device can.
- **`peer=unknown` in that log** is not a client problem at all: it is a peer the roster does not know
  about (§K4).
- **Everything resolves, the proxy answers — and one particular site does not.** The `tunnel` plane is
  `open` (§C5a), so a refusal by the proxy is one of the three global denies or an entry on the plane's
  deny list, which is empty by decision. `/awsds/prod/proxy` carries what was actually refused, and
  `./aws/dns-allowlist.py` lists every name on every plane without an AWS session. Over HTTPS a proxy
  refusal reads `000` at `curl`, and a `403` at the client can be the origin's, inside a tunnel the proxy
  admitted (`SUP-339`). Changing a list is an edit to `production/networking/`'s SSM parameter, and it
  reaches the running host on a half-hour schedule — no host replacement, no outage.
- **The browser has no internet while `curl -x` works.** The proxy is not transparent: a client that has
  not been *told* about it does not fail over to it, it hangs. On macOS the browser reads the **system**
  proxy setting, which is not consulted while a NetworkExtension tunnel is primary (`SUP-334`);
  `scutil --proxy`, run with the tunnel up, shows what applications are handed. The working paths are
  the client runbook's §4.1 [b] and [c].
- **Nothing above settled it, and the suspicion has moved to the server.** That is where this part
  stops by design — the checks in the client runbook's §3.4 exist to rule the device in or out *before*
  anybody signs in to AWS. A shell on the host is an SSM session, opened by the **infrastructure user**
  and not by the device's owner: §K0a, which is also where the `--target` instance id comes from. It
  works with this tunnel down.

### C5. What it costs

Every byte the device sends anywhere transits two instances — the WireGuard host, then the proxy — and
leaves AWS from the proxy's ENI, billing as data transfer out at ~USD 0.09/GB, ordinary browsing
included. The two hops are in the same VPC, so nothing is charged for crossing between them; the second
hop buys a hostname in an access log and an allow-list in front of it.

Connect for lab sessions; this is not an always-on VPN (Stage 4 step 5.3). And the two hosts are `[D]`:
`make hub-down` when the session ends (§S5).

### C5a. What the tunnel may reach — the client's plane, and the compute's beside it

The two filters the objectives ask for are not the same kind of list.

**The client plane is `open`: everything is permitted and everything is logged.** That is
`objectives.md`, twice — *"all internet access will be monitored … the user can therefore use
the browser to reach the internet"*, and *"the restriction is on the SageMaker-managed
compute, never on the user's (client's) machine"*. Its list is a **deny** list, and it is
empty by decision (2026-09-07): the control for this plane is the access log, which is what
the word *monitored* names.

| plane | source | mode | list | an entry means |
|---|---|---|---|---|
| **`tunnel`** — this runbook's subject | `10.90.0.0/24` | **`open`** | **empty** (`proxy_deny_tunnel`) | a name the estate's people may **not** reach |
| `sandbox-foundation` — **SageMaker's** | `10.20.0.0/16` | `allowlist` | `proxy_allow_sandbox` | the only kind of name that plane **may** reach |
| `production-foundation` — GitLab and its runners | `10.30.0.0/16` | **`open`** | **empty** (`proxy_deny_shared`) | a name a build may **not** fetch |
| `production-workloads` | `10.32.0.0/16` | `allowlist` | empty by decision | nothing may be reached |
| `staging-foundation` | `10.50.0.0/16` | `allowlist` | empty | as above |

**Empty means opposite things in the two modes.** An empty **allow**-list emits no rule at all, so the
source falls to `squid.conf`'s final `http_access deny all` and is refused by name. An empty
**deny**-list emits a bare `http_access allow`, so everything passes. `./aws/dns-allowlist.py` `DN-4`
fails the moment a plane goes `open` without being named among the script's decided exceptions.

**The build plane is `open`** because a build host's control is the reviewed Dockerfile rather than a
hostname list (D38 §6, amended at Stage 6d steps 8.3/9.3): it reaches any public name, every one is
logged, and the three global denies below still apply to it.

**SageMaker's list** is D5's *"short list"* under [D38](../decisions/D38-single-egress-hub.md): the local
`proxy_allow_sandbox` in `hub-anchors.tf` (below), which `./aws/dns-allowlist.py` prints and resolves.
[`NETWORK.md`](../../NETWORK.md)'s plane table carries when each family joined, in its footnotes; the
IDE names are [`sg-proxy.md`](sg-proxy.md)'s.

**What these lists match is the name the client requested, and never a DNS answer** (measured
2026-09-08, `SUP-331`). Squid reads the `Host:` header, or the target of a `CONNECT`, and then resolves
that name itself — no CNAME chain is evaluated anywhere in the estate. Consequences that look alike and
are opposite:

- **A CNAME is invisible.** `static.crates.io` is a CNAME into a CDN, and it works because the CDN's name
  never appears in the request. Nothing about the chain has to be listed.
- **An HTTP redirect is a new name.** `github.com` → `codeload.github.com` and `public.ecr.aws` → its
  CloudFront distribution are two requests, and the second must itself be on the plane. Both were measured
  as `403 TCP_DENIED` before being understood.
- **A bare entry matches exactly.** `github.com` on the plane does **not** cover `api.github.com` or
  `raw.githubusercontent.com`; only a leading dot (`.x`) covers a subtree, and a list carrying both `.x`
  and `x` refuses to load (`SUP-331`).

Because the control is *which names may be requested*, an allowed CDN host fronts whatever that CDN
serves — an accepted residual, recorded in D38 §6 and Stage 11's threat model.

**Three denies sit above every plane and are not in any list**: private destinations (the L7-bridge
control), unsafe ports, and `CONNECT` to anything but 443. `open` means open to the internet, never
open to the estate.

**Where to change one**: the lists are `[P]` locals in
[`production/networking/hub-anchors.tf`](../../../terraform-live/production/networking/hub-anchors.tf),
rendered into an SSM parameter. An **edit to a list** reaches the running host on a half-hour State
Manager schedule — no host replacement; `DN-3` reads the code against the parameter, and `PX-3` speaks
for the running `squid.conf`. An edit to the **renderer** does not: that script is written by user data
and needs a new host, and the association reports `Success` for running the old one (2026-09-07).

### C6. The IPv6 half — the ULA address, and what it closes

**What it fixes.** `AllowedIPs = 0.0.0.0/0, ::/0` beside an IPv4-only `Address` line leaves the `::/0`
half **inert**: `wg-quick` installs routes only for the address families the interface **has an address
in** (`SUP-332`), so no IPv6 route enters the tunnel at all. The `Address` line therefore carries its
`fd90::<host>/128` half; the template in
[`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3.3 has it, and a config
without it is the one edit to make. Measured on a live client without it (2026-09-07) — nine
established connections were on the device's own uplink, four of them on a **global IPv6 address**, and
*none* on the tunnel:

```
   5 connections on 192.168.18.45      the Wi-Fi address (IPv4, interface-scoped route)
   4 connections on 2804:…             a global IPv6 address, outside the tunnel entirely
   0 connections on 10.90.0.2          the tunnel
```

**It does not carry IPv6 traffic and is not meant to.** Every VPC in this estate is IPv4-only
(measured), so the host has no IPv6 uplink. With the ULA in place IPv6 enters the tunnel and is refused
there, but not by the rule written for it: the host has no IPv6 route at all, so a tunnelled IPv6 packet
is answered *no route* at the routing lookup, before the `FORWARD` chain sees it (`SUP-338`). The
`ip6tables` `REJECT` beside the IPv4 rule, added so that a dropped packet would leave a counter behind
(Lesson 55), read **0** while `Icmp6OutDestUnreachs` read **191**. The refusal is real and counted, in
`/proc/net/snmp6` (`./aws/vpn.py --on-host` prints it); the rule stays as the backstop for the day a
route exists. Lesson 56's shape, one layer down: the routing table is the control.

**It is not a control against the device's owner.** `AllowedIPs` on the *client* side is a routing
directive: whoever holds the laptop can delete the IPv6 `Address` line and have IPv6 leave the tunnel
again. Nothing on a WireGuard server can compel a peer to send it traffic. What this closes is an
accidental leak — the config does what it claims — and nothing on the cloud side enforces it: an AWS
call is admitted by identity from any network (§S4), and the proxy's planes govern only what crosses the
tunnel. The institutional answer to the client half is an **MDM profile** the owner cannot edit
([institutional-delta.md](../institutional-delta.md)), and it is not built here.

**`fd90::` mirrors `10.90.` on purpose**, a departure from RFC 4193's randomly-generated global ID, which
exists so two private networks can merge without colliding. This prefix never leaves the tunnel and the
estate has no other IPv6, so that collision cannot happen, and `fd90::2` is the device `10.90.0.2`: the
roster, the handshake log and the proxy's access log all key on the host number.

**The IPv4 leak the ULA does not close.** macOS keeps the physical default route as an interface-scoped
entry (`I` in `netstat -rn`'s flags), so a socket already associated with `en0` keeps using it — a
connection established *before* the tunnel came up survives the tunnel coming up (`SUP-333`). New
connections take the tunnel and die. Nothing in a WireGuard config changes that; bring the tunnel up
before starting anything the access log should record, because a socket that predates the tunnel leaves
by the uplink, unlogged.

### C7. The monitored and the split-tunnel profile

*The requirement is `objectives.md`'s VPN bullet: two types of VPN access. This section is the design's
half; the procedure — the second template and the inverted check — is
[`client-vpn-proxy-configuration.md`](client-vpn-proxy-configuration.md) §3.3 and §3.4, and
`NETWORK.md` §7 carries the readings, profile by profile (Stage 6c 8.3 and 8.4).*

**One device, one key, two `.conf` files that differ in one line.**

| | **monitored** — the institution's | **split-tunnel** — the lab's, for building the plan |
|---|---|---|
| `AllowedIPs` | `0.0.0.0/0, ::/0` | the five VPC CIDRs of `NETWORK.md` §1 and the tunnel's own range: `10.20.0.0/16, 10.30.0.0/16, 10.31.0.0/16, 10.32.0.0/16, 10.50.0.0/16, 10.90.0.0/24` |
| the private address space | through the tunnel | through the tunnel — **the same** |
| the client's internet | enters the tunnel, is refused by the host's `FORWARD` chain (§S2), and exists only through the proxy — by name, HTTP/HTTPS, logged (§C5a) | leaves through the laptop's own uplink — any protocol, both families, **unmonitored, by decision** |
| DNS | the hub's `.2`, every query | **the same** (Stage 6c decision due 6): the App Store client applies a `DNS` line to every query whatever `AllowedIPs` says (`SUP-336`: `matchDomains = [""]` in its source, and `scutil --dns` showing the tunnel's resolver first, with no domain restriction), and `wg-quick` writes it on every network service. One tunnel round trip per uncached name (194 ms, measured at 6c step 6.4) and CDN answers geolocated to Oregon; the refinement is a scoped resolver with no `DNS` line (`/etc/resolver/awsds.internal` → `10.31.0.2`; `resolvectl domain %i ~awsds.internal ~awsds-pages.internal` on Linux), documented and not exercised — `dig` cannot read it, `dscacheutil -q host -a name proxy.awsds.internal` can |
| AWS calls, every permission set | through the proxy, because everything is | **direct — no proxy anywhere**: the console, a persona's CLI, Terraform, `make`, every `aws/` script. No policy tests the network a person calls from (§S4) |
| SSH to `github.com:22`, non-HTTP protocols, IPv6 | no path (client runbook §4.3) | the laptop's own |
| the SMUS portal and a space in the browser | through the proxied Chrome | direct, from the laptop's own address |
| a remote IDE on a space (6d step 7) | the proxy has to reach the client's processes ([`remote-ide.md`](remote-ide.md) §W) | nothing to configure: a public AWS name is not routed into the tunnel (`remote-ide.md` §W) |
| what it is for | any reading of the access log; anything that models the institution | advancing the plan |

**Why the host is untouched.** The host holds one peer per key, and its `AllowedIPs` for that peer is
the client's own address — identical under both profiles. What decides what *enters* the tunnel is the
client's `AllowedIPs`, a routing directive of the device's owner (§C6). The `FORWARD` chain, the
masquerade and its hole, the return route and the proxy's planes are the same for both; under
split-tunnel the chain's `REJECT` is never reached, because nothing bound for the internet arrives.
Nothing on the cloud side can tell the two apart. No roster row, no Elastic IP, no instance, no apply,
and no `aws/vpn.py` check moves.

**The one discipline: one profile active at a time.** The same key is one peer on the host. With two
tunnels live on it, the host answers whichever spoke last, and the symptom is a tunnel that works in
bursts. Bring one down before the other comes up — in the app, *deactivate* first, then *activate*.

**What the split-tunnel profile changes in the reading of this runbook.** §C4's *"no internet without
the proxy"* holds under monitored only; the client runbook's check 3 inverts (a `2xx`/`3xx` is the pass,
a timeout the finding). §C6's ULA line stays in the file and is inert under split-tunnel by design — the
client's IPv6 is its own. §S2's rejected-packet counter, which under monitored doubles as *how much the
laptop tries to send straight to the internet*, must stay flat across a split-tunnel session; Stage 6c
step 8.4 read **82009 → 82009** across a deliberate burst. In `netstat -rn` the tunnel's default route
carries the `I` flag in both families — interface-scoped, inert — where the monitored profile's has
none: the discriminator is the flag, not the line (`SUP-337`). The access log carries nothing of a
split-tunnel session except what an application was pointed at the proxy for.

**What it is not.** Not a control, in either direction (§C6): the owner chooses the file, and in the
institution that line is fixed by MDM and the split-tunnel profile does not exist
([institutional-delta.md](../institutional-delta.md)). Not a change to the monitored profile, which stays
the institution's and the requirement's. Not a NAT: the host forwards nothing to the internet under
either profile. And not *open* — that word is the proxy plane's `mode` (§C5a), a different object.

**The decisions behind it** (Stage 6c decisions due 5 and 6): one key per device, never one per profile —
a key per profile would name the profile in the handshake log at the price of a roster row, an instance
replacement (§K4) and a second address per device; and `DNS = 10.31.0.2` in both files.

---

## Part K — the server: the shell, the keys, the procedures

*Stage 4 decision 4 names where the keys live. The operator is the infrastructure user,
**`awsds-infra-prod`**. Bare step numbers in this part are Stage 4's, except inside a procedure (K1 to K4),
where they number that procedure's own steps.*

The rule held through the host's move to Production on 2026-09-06: the key's *value* was copied by hand
into the new `[P]` secret — §K1's recovery path, on a migration — and not one client config moved and
not one peer was re-enrolled.

### K0. Where each half lives

| Half | Designed home | Other copies |
|---|---|---|
| Host **private** | **The `[P]` Secrets Manager secret `awsds-prod-vpn-host-key`** (step 2.2a) — value written by the user at enrollment (`put-secret-value`, step 4.3), read by the instance role at first boot; its resource policy denies `GetSecretValue` to everything else in the account except `InfrastructureAccess`, and **every read is a CloudTrail management event** | `/etc/wireguard/wg0.conf` on the host's EBS volume, which `[D]` keeps across stop/start. **Not the user data** — it carries the secret's ARN, so `ec2:DescribeInstanceAttribute` yields a pointer; **not the state** — the state stores the rendered script **in full**, and the script has no key in it: the ARN, and a shell variable that receives the fetched value (below); **not the laptop** — the enrollment file is scratch, deleted once the tunnel proves (4.3) |
| Host **public** | `host-public.key` on the laptop, written beside the private half at enrollment (step 4.3) — `644`, not secret, and kept after `host-private.key` is deleted | pinned in every client config's `PublicKey =` line — and recoverable **without touching the secret**: any client config, or `wg show wg0 public-key` over SSM |
| Device **private** | that device, only — it never leaves it (step 4.1) | none, by design |
| Device **public** | `peers.auto.tfvars` — the **tracked** roster, so git history holds every version of it | EC2's stored user data, the host (`wg show`, `/etc/wireguard/peer-names`), and re-derivable on the device from its private half |

Both halves were confirmed at the first apply (2026-08-17, step 1.4). CloudTrail's event history in the
VPN home shows the boot's `GetSecretValue` as a management event, principal `assumed-role/awsds-prod-vpn/i-…`, no
error: the audit half of decision 4, exercised rather than assumed (Lesson 20; verification (viii)).
`terraform state pull` shows `user_data` as the rendered script in full, in plaintext (`SUP-310`).
**There is no key in that script**: what the state holds is the secret's ARN and the line
`PrivateKey = $HOST_KEY`, a shell variable expanded on the host at boot. Read the mechanism as *the key
never crosses Terraform*, never as *the state is a hash*: the second would also make anything else in a
user data look protected, and nothing is.

### K0a. The shell on the host — an SSM session, and where `--target` comes from

There is no port 22 anywhere in this design (step 3), and no bastion and no key pair either. The AL2023
AMI ships the SSM agent, the instance role carries `AmazonSSMManagedInstanceCore` and nothing else, and
the agent registers itself over its **outbound** connection — so a shell is opened *through the agent*,
never toward it ([`terraform-modules/wireguard/iam.tf`](../../../terraform-modules/wireguard/iam.tf)).
Every `start-session` in this file (§K1's item 2, §K4's stopgap) is this section; so is every "over SSM"
in Part C.

#### The prerequisites, and the one that is not an AWS grant

| | |
|---|---|
| **The plugin, on the laptop** | `session-manager-plugin` — a **local install**: `brew install --cask session-manager-plugin` (1.2.835.0). Without it the call fails on the laptop with `SessionManagerPlugin is not found`, having reached AWS perfectly well |
| **The identity** | The infrastructure user, profile `awsds-infra-prod` (`InfrastructureAccess` in `Production`), one `aws sso login --sso-session awsds` behind it. Confirm it *before*, not after a confusing denial: `aws sts get-caller-identity` |
| **A `running` host** | `[D]` means stopped between sessions by design (D11), and a stopped instance is not a target: `TargetNotConnected`. **§S5 is how it is started** — **`make hub-up`**, which starts this host and the proxy and raises no `[E]` slice |

**The tunnel does not have to be up.** No permission set carries a network condition (§S4), so
`ec2:StartInstances` and `ssm:StartSession` answer from any network, and this session is the routine way
back into a host whose tunnel is broken. What an institution puts around an administrative credential
that works from anywhere is [institutional-delta.md](../institutional-delta.md)'s *Admin access and the
VPN* row.

#### Finding `--target`, and why the id is never written down

The instance id is **`[D]` state**. It survives every `make down` / `make up` — those stop and start,
never destroy — but **a peer roster change replaces the host** (§K4), and the replacement carries a new
id. So it is looked up at the moment it is used, and copied into no script, no config and no note; what
*is* stable, and what the tooling pins instead, is the Name tag.

**a. `./aws/vpn.py` — the read-only snapshot, and the one to reach for.** No working tree, no Terraform
state, nothing but a session:

```bash
aws sso login --sso-session awsds
```

```bash
./aws/vpn.py awsds-infra-prod
```

The id is the `INSTANCE` column of section **2. The WireGuard host ([D])** in `aws/output/vpn.txt`, and
the same row answers the third prerequisite in the same glance:

```
INSTANCE              TYPE       ROOT DISK    STATE     SUBNET        PUBLIC IP     IMDS
i-0…                  t3.nano    8 GiB gp3    running   subnet-0…     <the EIP>     required
```

That file is untracked and carries account ids: read it, never copy out of it
([`aws/INDEX.md`](../../../aws/INDEX.md) rule 1).

**b. `terraform output` — when the working tree is already open.** The slice publishes the id for
exactly this purpose:

```bash
terraform -chdir=terraform-live/production/vpn output -raw instance_id
```

It reads the **state**, so it needs a slice initialised against its real backend — the
`-backend=false` trap answers with an empty local state rather than with an error
([terraform-changes.md](terraform-changes.md)).

**c. `aws ec2 describe-instances` — the Name-tag contract, direct.** The host is tagged
`awsds-<env>-vpn`, and that tag is a **documented contract** (step 1.1) — it is what `./aws/vpn.py`
itself filters on, rather than any id:

```bash
AWS_PROFILE=awsds-infra-prod aws ec2 describe-instances --region us-west-2 --filters 'Name=tag:Name,Values=awsds-*-vpn' 'Name=instance-state-name,Values=running' --query 'Reservations[].Instances[].[InstanceId,State.Name]' --output text
```

**Empty output covers two different facts**: the host is stopped, or there is no host. Drop the state
filter to tell them apart — a `stopped` row is D11 working, no row at all is a finding.

**Then ask whether the agent is actually connected**, because `running` is necessary and not
sufficient — the agent registers a minute or so after boot, and this is also the one call that fails
usefully when SSM is what is broken:

```bash
AWS_PROFILE=awsds-infra-prod aws ssm describe-instance-information --region us-west-2 --query 'InstanceInformationList[].[InstanceId,PingStatus,AgentVersion]' --output text
```

`Online` is the answer. An empty list, or anything else, and `start-session` will return
`TargetNotConnected` however right the id is — at which point the id was never the problem, and
`aws ec2 get-console-output --instance-id <this> --latest` is the read that needs no agent at all.

#### The session

```bash
AWS_PROFILE=awsds-infra-prod aws ssm start-session --target i-0… --region us-west-2
```

The shell lands as `ssm-user` with `sudo` available; `exit` or `Ctrl-D` closes it. **`StartSession` is a
CloudTrail event and names who opened the shell**, so this path is audited where port 22 would not be.

**`wg show wg0`, and never `wg show all dump`.** The dump form prints the interface's **private key** on
its first line. The host's own sampler avoids that form for this reason (step 7), and so does
`./aws/vpn.py --on-host`; in an interactive shell nothing enforces it but the person typing.

The three reads worth knowing, in the order they answer things:

```bash
sudo wg show wg0
```

**Which peers the running interface actually holds** — the roster the kernel is enforcing, read
line by line against the tracked `peers.auto.tfvars`. This is the answer no `describe` call can give
(verification (iii)), and a peer here that the roster does not have is §K4's `wg set` stopgap or a hand
edit — either way, drift that the handshake log has been calling `peer=unknown`.

```bash
ip -d link show wg0
```

**The server's own MTU** — `mtu 1280`, the module's pin since `wireguard-v0.2.0`; an unpinned interface
on a jumbo-frame VPC reads 8921 (`SUP-329`). The client half is §C4.

```bash
grep -a AWSDS-VPN /var/log/cloud-init-output.log ; cloud-init status
```

**What the boot did** — the first thing to read when the host is up and the tunnel never comes up.

`./aws/vpn.py --on-host` runs the first and the last of those reads — not the MTU — beside the roster's
name map, the sampler, the disk, the `FORWARD` and `nat` counters and the ICMP lines. Neither path is
read-only in the API sense: `SendCommand` and `StartSession` are both mutating calls and CloudTrail
records both. The flag captures the output into `aws/output/vpn.txt`, a session leaves the reading in a
terminal: take the session when a person is asking a question, the flag when the answer has to be filed.

**A session is not a way to change anything.** Whatever is typed here that alters the host is
state living only inside a `[D]` resource, and it disappears at the next replacement with nobody told
(Lesson 4; Lesson 5). §K4's `wg set` is the one named exception, and it is named so it stays one.

### K1. Procedure A — recovery: a copy is lost, no compromise suspected

The roster is tracked (a lost working tree comes back with `git clone`) and the key's designed
home is the `[P]` secret, so most losses cost nothing. Find the case, apply its one answer —
none of them is a new key:

1. **The enrollment file on the laptop is gone.** That is the schedule working, not a loss —
   4.3 deletes it once the tunnel proves. Nothing to do.

2. **A new client config needs the host's public key.** Take it without touching the secret:
   `host-public.key` on the laptop (§K0), the `PublicKey =` line of any existing client config,
   or — tunnel or no tunnel — `wg show wg0 public-key` in an SSM session (§K0a: the plugin, the
   identity, and where `--target` comes from).

3. **The value itself must be re-read** — rebuilding everything from nothing. Sign in and
   confirm the identity first, then pipe the read straight into `wg pubkey` when the public
   half is all that is wanted, so the private half never lands in a terminal:

   ```bash
   aws sso login --sso-session awsds
   ```

   ```bash
   aws sts get-caller-identity --profile awsds-infra-prod
   ```

   ```bash
   aws secretsmanager get-secret-value --profile awsds-infra-prod --region us-west-2 \
     --secret-id awsds-prod-vpn-host-key --query SecretString --output text | wg pubkey
   ```

   The read is a CloudTrail line naming this session: the design working, not an incident to
   explain.

4. **The secret was deleted.** Deletion is scheduled, never immediate —
   `recovery_window_in_days = 30` — so inside the window one call undoes it:

   ```bash
   aws secretsmanager restore-secret --profile awsds-infra-prod --region us-west-2 \
     --secret-id awsds-prod-vpn-host-key
   ```

   Past the window the value is gone with the name, and this is the **one** loss that forces
   §K3 — which is why deleting this secret is never routine housekeeping.

5. **Everything but the running host is gone** (secret past its window, laptop, repo clone):
   the EBS copy remains. SSM session, `sudo cat /etc/wireguard/wg0.conf`, re-enrol the
   `PrivateKey` value with `put-secret-value` (step 4.3's command, `file://` and all) **before
   anything replaces the instance** — then the designed home is whole again.

### K2. Procedure B — revoke a device (lost, stolen, offboarded)

1. Delete the device's one entry from `peers` in `peers.auto.tfvars` — a tracked file, so the
   revocation is a commit with a date on it. Never renumber the others — `host` is authored per
   peer so a revocation cannot silently invalidate anyone else's config.
2. Plan, and expect **two resources replaced by one cause**: the instance — the peer list rides
   the user data, and `user_data_replace_on_change = true` deliberately makes any peer change
   produce a new host — and its `aws_eip_association`, which follows the instance id. The address
   itself never changes. The replacement host re-fetches the **current** secret value at boot, so
   a §K3 rotation already enrolled but not yet applied lands together with the revocation.
3. Apply, with the tunnel down on the operator's device (§K6). The tunnel drops for the replacement
   window (minutes). The Elastic IP survives — the allocation is `[P]` in `production/networking/`, only
   the association lives here — so the remaining devices reconnect **with their configs untouched**.
4. Verify: the handshake log (or `wg show` over SSM) no longer lists the revoked public key;
   `./aws/vpn.py` for the standing checks.
5. **If the device was stolen rather than lost**, WireGuard is the smaller half of the event: the
   same machine likely held SSO sessions — sessions able to read the secret, from any network (§S4) —
   and this repository. Revoke its Identity Center sessions first, and treat §K3 as triggered.

### K3. Procedure C — rotate the host pair (the key, or a session that could read it, is compromised)

1. Generate the new pair on the laptop, as at enrollment — **outside the repository**, `umask 077`
   for a `600` private half at creation, `tr -d '\n'` so the stored value is exactly 44 bytes rather
   than 45, and **no output on screen**: both halves go to disk, so nothing lands in scrollback
   (measured 2026-08-17). Read the new public half from the file at step 5 (`cat host-public.key`):

   ```bash
   (umask 077 && wg genkey | tr -d '\n' > host-private.key) && wg pubkey < host-private.key > host-public.key
   ```

2. Enrol the new value — `file://`, never a pasted literal (§K5):

   ```bash
   aws secretsmanager put-secret-value --profile awsds-infra-prod --region us-west-2 \
     --secret-id awsds-prod-vpn-host-key --secret-string file://host-private.key
   ```

   The old value stays readable as `AWSPREVIOUS` until the next put — harmless here: rotation
   is for compromise, and the old key is burnt either way.
3. Delete any compromised device entries from the roster (§K2) in the same window — one
   replacement, not two. **Read §K6 before applying**: the replacement takes the tunnel away
   mid-apply.
4. **Replace the instance deliberately.** The new value changed nothing Terraform can see — the
   user data carries only the ARN — so the rebuild is explicit:

   ```bash
   terraform apply -input=false -replace='module.wireguard.aws_instance.this'
   ```

   (from the slice, as `awsds-infra-prod`, per
   [terraform-changes.md](terraform-changes.md) Recipe A). The same two-resource replacement as
   §K2 follows — the instance and its association. The Elastic IP does not change, so no client's
   `Endpoint` line moves.
5. Update the `PublicKey =` line in **every** device's client config with the new public half —
   read it from `host-public.key` (step 1 put it there and printed nothing) — all of them at once,
   because old configs stop handshaking the moment the new host is up. `Endpoint` and `Address` stay
   as they are. Delete the scratch `host-private.key`; `host-public.key` may stay (§K0).
6. Verify per device: a handshake with the tunnel up, then the client runbook's §3.4 checks. The new
   boot's `GetSecretValue` is one more CloudTrail line.

### K4. Procedure D — a device rotates its own key (and how its public half reaches the server)

The mirror of §K3: **one client's half changes and the host's does not.** Reach for it when a device
is reinstalled or reimaged, when its private key is suspected compromised while the host is not, or
when a person simply wants a fresh key. It is also the shape of *adding* a device — steps 1, 2 and 4
are step 4.1 of the stage, with an insertion instead of an edit.

Two facts decide everything below. First: the host's public key does not move, so every other device's
config is untouched, and the rotating device changes exactly one line of its own — `Endpoint`,
`Address` and the server's `PublicKey =` all stay. Second: the roster rides the user data, so
publishing a peer is an instance replacement (§K2's cost, for the same reason), which is why anything
else pending goes in the same window.

1. **On the device, generate the new pair.** On a laptop, the silent form — outside the repository,
   both halves to disk, nothing in scrollback:

   ```bash
   (umask 077 && wg genkey | tr -d '\n' > laptop-private.key) && wg pubkey < laptop-private.key > laptop-public.key
   ```

   On a phone or tablet, run nothing: the WireGuard app generates the pair inside the device and
   shows the public key on screen. Either way **the private half never leaves the device** — it is
   the one key in this design that has no copy anywhere, by choice.

2. **Publish the public half into the roster** — `peers.auto.tfvars`, the tracked file. Replace that
   entry's `public_key` and **keep its `host` number**: the device keeps its tunnel address, so no
   other config, route or condition anywhere in the estate has anything to notice. Read the value
   with `cat laptop-public.key` (or off the phone's screen) — never retyped.

   ```hcl
   peers = {
     "felipe-laptop" = { public_key = "<the NEW 44-char base64>", host = 2 }
   }
   ```

   `./scripts/check-tfvars-shape.py` holds the file to structure; it cannot tell a private key from a
   public one, and nothing can — that is why the generation stays on the device.

3. **Apply it — this is what "publishing to the server" actually means.** Sign in as the
   **infrastructure user** (`awsds`), account **`Production`**, permission set **`InfrastructureAccess`**
   — profile `awsds-infra-prod`. **Read §K6 first.** Then, per
   [terraform-changes.md](terraform-changes.md) Recipe A:

   ```bash
   ./scripts/gen-backend-hcl.py production vpn && ./scripts/gen-tfvars.py production vpn
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/vpn init -backend-config=backend.hcl -input=false
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/vpn plan -input=false -out="$HOME/tmp/vpn-peer.tfplan"
   ```

   **Expect two resources replaced by one cause** — the instance, because the peer list rides its user
   data, and its `aws_eip_association`, which follows the instance id. **The address does not change**
   (the allocation is `[P]`, a slice away). Read the plan, then apply that exact file. The tunnel drops
   for the replacement window — minutes, and **longer if nano capacity is short in the AZ**: the
   first build took 11 minutes across 13 refusals (step 1.4). Budget for that before starting.

4. **On the device, swap one line.** The config's own `PrivateKey =` becomes the new private half —
   from `laptop-private.key`, or regenerated in place by the phone app. Nothing else in the file
   changes. Delete `laptop-private.key` once the tunnel proves, exactly as 4.3 does for the host's.

5. **Verify, and know what "unknown" means.** A handshake from the device with the tunnel up; then
   `wg show wg0` over SSM, or the handshake log group `/awsds/prod/vpn`, whose lines carry the
   **device name** because the host renders `/etc/wireguard/peer-names` from the same roster. A log
   line reading `peer=unknown` is a peer the roster does not know about — a drift alarm.

#### The stopgap — `wg set` on the host

`wg set` admits a public key in seconds without replacing anything, and must not be mistaken for step
3. Over SSM (§K0a — the session, and how the `--target` id is found rather than remembered):

```bash
sudo wg set wg0 peer <NEW_PUBLIC_KEY> allowed-ips 10.90.0.<N>/32 && sudo wg show wg0
```

```bash
sudo wg set wg0 peer <OLD_PUBLIC_KEY> remove
```

**What this changes is the running kernel state and nothing else.** `/etc/wireguard/wg0.conf` is not
touched, so a `wg-quick` restart, a reboot, **or the next `make down` / `make up` cycle** — which stops
and starts this very host — silently drops the peer. The handshake log will call it `peer=unknown` for
as long as it lasts, because `peer-names` does not have it either. Use it to unblock someone mid-session
if you must; **the roster commit and step 3 follow in the same sitting**, or the estate is running a
configuration no file describes (Lesson 5: an intention is not a control; Lesson 4: state living only
inside an `[E]`/`[D]` resource).

### K5. What must never be done

- **Never answer loss with a new key.** §K1 costs at most one audited read; an unnecessary §K3 costs
  every device's config in the same minute.
- **Never enable automatic rotation on the secret** — a rotation Lambda would replace the key
  without touching a single client config: the one rule violated by machine, silently, on
  schedule. `./aws/vpn.py` `VP-9` fails the moment `RotationEnabled` reads true.
- **Never pass the key as a `--secret-string` literal** — `file://` keeps it out of the shell
  history; the enrollment file is deleted once the tunnel proves (step 4.3).
- **Never generate the key inside the repository working tree.** `*.key` is git-ignored (2026-08-17),
  and that net is not enough: pre-commit's `detect-private-key` reads PEM armor and a WireGuard key is
  bare base64, indistinguishable from the public halves this repository commits on purpose, so a
  differently-named file would be caught by nothing.
- **Never hand-edit `/etc/wireguard/wg0.conf` on the host.** It is rendered from the user data,
  so an edit there survives a reboot and dies at the next instance replacement — the worst of the
  two failure modes, because in between it is a running configuration that no file in this
  repository describes and no instrument reads. `wg set` (§K4's stopgap) is the honest version of
  the same impulse: it is obviously temporary, and the handshake log calls its peer `unknown`.
- **Never rebuild the peer map from memory** — read it out of the user data or the host.
  A remembered `host` number that is wrong renumbers someone's tunnel address silently.
- **Never let `wg show all dump` near a log or the chat** — its first line is the interface's
  private key. The host's own sampler uses `latest-handshakes` for exactly this reason.
- **Never put a private key in any tfvars** — the design no longer has a key file at all, and
  `./scripts/check-tfvars-shape.py` still refuses the two regressions it can see: a tracked
  `host-key.auto.tfvars` (the pre-review design coming back) and a `host_private_key` line in
  the roster. A key that was ever pushed is rotated (§K3), never merely deleted.

### K6. The operator's tunnel during a host replacement

§K2, §K3 and §K4 all replace the instance (§K3's `-replace` included), and the tunnel is gone for the
replacement window. **Take it down on the operator's device before the apply**, under either profile: a
host that is down strands the monitored profile's default route and both profiles' DNS (client runbook
§2), and with them the apply's remaining provider calls. No permission set needs the tunnel (§S4), so
the apply runs from the laptop's own uplink, in the order §S6's switch uses. Revoking the only enrolled
device needs nothing more than the infrastructure user's session.

---

*Stage: [stage-04-vpn.md](../stages/stage-04-vpn.md) · Decision: [D4](../decisions/D04-vpn-wireguard.md) ·
Slice: [`terraform-live/production/vpn/`](../../../terraform-live/production/vpn/) ·
By-hand changes: [terraform-changes.md](terraform-changes.md)*
