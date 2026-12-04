# Stage 4 — VPN access

| | |
|---|---|
| **Status** | **Done 2026-08-18** ([log](../../log/log-stage-04-vpn.md)). Passes 1 to 3 ran 2026-08-16 to 2026-08-18 in Sandbox and built what the table below lists, with two enrolled devices and the server-side MTU (`SUP-329`); pass 4, GuardDuty (step 10), left whole for [Stage 15](stage-15-guardduty.md) on 2026-08-18, on the user's direction. The module moved to x86_64 at `wireguard-v0.3.0` on 2026-08-20 (D4 amended, [`vpn.md`](../runbooks/vpn.md) §S6). [Stage 6c](stage-06c-networking-hub.md) moved the host and its anchors to Production's `VPC-Networking` on 2026-09-06 (D38), the Elastic IP transferred and the host key copied by hand, so no client config changed. [D39](../decisions/D39-access-by-identity.md) retired step 8, and [Stage 6g](stage-06g-access-by-identity.md) step 1 deleted the statement on 2026-09-17. Left open: the host runs without a detector until Stage 15 (Risks), and no boot has exercised the key fetch's retry loop (verification (viii)) |
| **Prerequisites** | [Stage 3](stage-03-networking.md), done 2026-08-16: `sandbox/foundation/`'s public subnet, internet gateway and S3 gateway endpoint with its 9.3 allow-list, which this stage exercised first (verification (i)), and the Sandbox↔Production peering (Stage 3 step 6). D4 decided self-managed WireGuard |
| **Consumes** | [D4](../decisions/D04-vpn-wireguard.md), [D6](../decisions/D06-dlp-approach.md), [D11](../decisions/D11-lab-lifecycle.md), [D16](../decisions/D16-break-glass.md), [D26](../decisions/D26-unified-studio.md), [D35](../decisions/D35-sandbox-cardinality.md) |
| **Proves** | [INT-16](../integrations.md), superseded by D39. The API and console half was answered here (verifications (iv) and (vi), `SUP-004`); the portal half at Stage 6 step 1.7 on 2026-08-22, negative: a permission-set `aws:SourceIp` deny does not reach the Unified Studio portal, which is entered by an Identity Center sign-in (`SUP-180`) |

*Read with [`docs/plan/conventions.md`](../conventions.md) (naming, layout, `[P]`/`[D]`/`[E]`). The VPN's
operation (the host's start, stop and shape, the keys, the client's failure modes) is
[`vpn.md`](../runbooks/vpn.md); the client's procedure is
[`client-vpn-proxy-configuration.md`](../runbooks/client-vpn-proxy-configuration.md).*

---

**Objective:** the only human path into the private network. Its second half, a policy extending "only" to
the AWS control plane (step 8), was retired by D39.

## What this stage built, and where it lives now

| Object | Built in 2026-08 | Now |
|---|---|---|
| The Elastic IP, the WireGuard security group, the host-key secret container | `sandbox/foundation/` `[P]` (step 2) | `production/networking/` `[P]` since 6c pass 4; the Sandbox group and secret destroyed at 6c step 6.5 (2026-09-08), and `sandbox/foundation/vpn-anchors.tf` keeps a `removed` block for the transferred address |
| The WireGuard host: instance, user data, peers, handshake log, alarm | `terraform-modules/wireguard/` + `sandbox/vpn/` `[D]` (steps 1, 3, 4, 7) | `production/vpn/` `[D]`; `sandbox/vpn/` retired at 6c step 6.5 (2026-09-08) |
| `DenyControlPlaneOffVpn` on the six persona permission sets | `identity/sso/` `[P]` (step 8) | deleted at Stage 6g step 1 |
| The client configuration | the laptop (steps 5, 9) | `client-vpn-proxy-configuration.md` §3 |

The VPN home is a role an account plays (D35), never "the Sandbox account": `Sandbox Account 1` played it
until 6c step 4.7, and Production plays it since 2026-09-06 (D38). `./aws/vpn.py`'s `VPN_HOME_PROFILE`
moves with the host; its Name-tag pattern `awsds-*-vpn` matches both.

| Pass | Steps | Where | Applied |
|---|---|---|---|
| 1 | 2, then 1, 3, 4, 7 | `sandbox/foundation/`, `sandbox/vpn/` | 2026-08-17 |
| 2 | 5, 6 | the laptop; readings | 2026-08-17; the server MTU 2026-08-18 |
| 3 | 8, 9 | `identity/sso/`; `README.md` | 2026-08-17 |
| 4 | 10 | moved whole to Stage 15 | — |

## Who executes each action

[Stage 15](stage-15-guardduty.md) uses these markers.

| Marker | Meaning |
|---|---|
| **[Claude]** | repository edits and read-only AWS calls, done without asking |
| **[Claude⚡]** | `terraform apply` or any AWS write, run only after the user authorizes that specific action in chat, with the SSO user, the account and the permission set stated first |
| **[user]** | console and CloudShell acts, everything on the laptop (keys, client config, the tunnel pairs), and the log entries the user writes |

## Steps

### 1. The WireGuard host — `terraform-modules/wireguard/` and `sandbox/vpn/`, layer `[D]`

The host is stopped between sessions and never destroyed (D11), and Terraform still replaces it: the AMI
is read from an SSM public parameter, so a new AL2023 release forces a replacement at the next apply
(`SUP-312`), and `user_data_replace_on_change = true` because user data runs at first boot only. A rebuild
is made invisible rather than prevented: the address, the security group and the host key live in `[P]`
(step 2, decision 4).

- **1.1** `terraform-modules/wireguard/` built a `t4g.nano` on the AL2023 arm64 AMI (x86_64 since
  `wireguard-v0.3.0`, `vpn.md` §S6) in a public subnet, with IMDSv2 required (`VP-4`) and an instance
  profile carrying `AmazonSSMManagedInstanceCore`, Session Manager being the only shell (step 3). The Name
  tag `awsds-<env>-vpn` is a contract: `./aws/vpn.py` and `scripts/slices.py`'s `dormant()` find the host
  by it. `zone_index` (default 0) picks the public subnet, because `t4g.nano` capacity was measured absent
  in one `us-west-2` AZ at Stage 3. No input is a literal: the network anchors arrive through
  `terraform_remote_state`, the peers from the tracked roster (4.1), the peer CIDR from the generated
  `terraform.auto.tfvars`. The host key is not an input: the instance fetches it at first boot with its own
  role, and the module's `iam.tf` grants `GetSecretValue` on that one ARN.
- **1.2** The user data installs `wireguard-tools` and `iptables-nft` from the AL2023 repository, turns IP
  forwarding on and masquerades on the primary interface. VPC peering forwards only packets whose source
  and destination both sit in the two VPCs' CIDRs, so a forwarded tunnel packet carries the host's own
  address, and a security group behind a peering admits the WireGuard host's security group, never the
  client range `10.90.0.0/24`: a rule against the client range never matches, and the symptom is a clone
  that hangs. Since 6c step 4.7 the masquerade exempts the hub's public subnets (`no_masquerade_cidrs`), so
  the proxy sees each device's tunnel address.
- **1.3** The slice joined the D11 machinery in the commit that created it: `"vpn": 40` in `RANKS`
  (`scripts/tfhygiene/layers.py`), below `egress` (50), so `make up` starts the tunnel before the `[E]`
  slices and `make down` stops it after them; the `[D]` row, priced from `docs/PRICING.md`; and the body of
  `scripts/slices.py`'s `dormant()`, which stops and starts the host by its Name tag and never destroys it
  (merged 2026-08-16, PR #9).
- **1.4** `sandbox/vpn/` applied 2026-08-17. The instance took 11 minutes: 13 `RunInstances` calls were
  refused with `InsufficientInstanceCapacity` in `usw2-az1` before the provider's retry succeeded. The
  first boot installed its packages through the S3 gateway endpoint in 35 seconds (verification (i)) and
  fetched the key in two seconds (verification (viii)). A wrong 9.3 allow-list fails as a host that never
  finishes its user data, a hang rather than an `AccessDenied`; the `cloud-init` output is read over SSM,
  or with `aws ec2 get-console-output`, which needs no endpoint. The state holds the rendered user data in
  plaintext, with no key in it (`SUP-310`).

### 2. The `[P]` anchors — an amendment to `sandbox/foundation/`

The anchors survive every `make down` and every instance rebuild; they were applied before step 1, which
reads them as inputs.

- **2.1** The Elastic IP lives in `foundation/`, never in `vpn/`: the endpoint address survives an
  instance rebuild, and every client's `Endpoint` line pins it (D4). The allocation id and the public IP
  are exported. The address may not change, which is why 6c transferred it between accounts rather than
  allocating a new one.
- **2.2** The WireGuard security group lives in `foundation/` and is exported: it is referenced across
  slices and accounts (1.2's rule), and only a group that survives every lifecycle is worth referencing.
- **2.2a** The host-key secret container `awsds-<env>-vpn-host-key` (decision 4) is an
  `aws_secretsmanager_secret` with no value resource, so the value never crosses Terraform: no state copy,
  no plan copy. Its resource policy, Sid **`DenyValueReadExceptHostAndInfrastructure`** (`VP-9`), denies
  `secretsmanager:GetSecretValue` to every principal whose `aws:PrincipalArn` is neither the instance role
  `awsds-<env>-vpn` (a name contract with the module's `iam.tf`, since `foundation/` cannot read a `[D]`
  slice's outputs) nor `AWSReservedSSO_InfrastructureAccess_*`. The deny covers the value read alone: a
  deny on `secretsmanager:*` would put the container's own management behind a deny only its author could
  lift. The container is `[P]` because the value must outlive every instance, and a scheduled deletion
  blocks the name for the 30-day recovery window, so a slice that owned its container could not rebuild.
- **2.3** `sandbox/foundation/` applied 2026-08-17.

### 3. The security group's contents

There is no port 22 in this design: the preinstalled SSM agent reaches the SSM endpoints outbound from the
public subnet with no interface endpoint (verification (iii)), and Session Manager is the shell (`vpn.md`
§K0a).

- **3.1** The step 2 group admits inbound UDP/51820 from `0.0.0.0/0` and nothing else; egress is open.
  `VP-3` holds the estate to this one world-open rule. Rule descriptions avoid the apostrophe (`SUP-064`).

### 4. The peers

Revoking a device is deleting one roster entry, the price D4 accepted for having no Identity Center
integration. The procedures (adding, revoking, rotating) are `vpn.md` Part K.

- **4.1** Each device generates its own key pair, and the private half never leaves it; a phone's WireGuard
  app generates the pair inside the device and shows only the public key. The public halves go into the
  tracked roster `peers.auto.tfvars`, a map keyed by device name with an authored `host` number, so
  revoking a device renumbers no other tunnel address. `./scripts/check-tfvars-shape.py` checks the
  roster's structure, never its content, because a WireGuard private key is indistinguishable from a
  public one by format. The roster rides the user data, so a roster change replaces the instance. Two
  devices were enrolled on 2026-08-17; the commands are `vpn.md` §K4 and
  `client-vpn-proxy-configuration.md` §3.
- **4.2** The peer CIDR `10.90.0.0/24` is not chosen here: it sits in Stage 3 decision 1's allocation table
  in `scripts/tfhygiene/backend.py` and reaches the slice through the generated `terraform.auto.tfvars`.
  Behind the masquerade (1.2) no VPC sees the range; its one job is not colliding with a home or café LAN,
  where the collision is a tunnel that comes up and routes nothing. The roster's apply on 2026-08-17
  replaced the instance, and the new host's interface key and address read identical to the old one's: no
  client config moved (decision 4).
- **4.3** The user generated the host's key pair once on the laptop, outside the repository, and enrolled
  the private half into 2.2a's secret with `put-secret-value --secret-string file://host-private.key`,
  never a pasted literal, before 1.4, so the first boot's fetch returned at once. The check reaches no
  terminal with either half:
  `… get-secret-value … --query SecretString --output text | wg pubkey | diff - host-public.key`. Every
  client config pins the server's public key as well as its address, and both outlive the instance
  (decision 4). `host-private.key` is scratch, deleted once the tunnel proves. The commands are `vpn.md`
  §K3.

### 5. The client configuration — full tunnel, not split

Step 8's `aws:SourceIp` condition was the reason for the full tunnel; since D38 the monitored profile's
full tunnel sends the laptop's whole internet through the proxy (`vpn.md` Part C; §C7 is the split-tunnel
profile).

- **5.1** `AllowedIPs = 0.0.0.0/0, ::/0`, both families, so IPv6 traffic cannot bypass the IPv4-only
  tunnel on a dual-stack network (`vpn.md` §C6). `Endpoint = <the Elastic IP>:51820`,
  `PersistentKeepalive = 25`. The MTU is 1280 on both ends (`SUP-329`).
- **5.2** `DNS` points at the VPN home VPC's resolver, `.2` of its CIDR: `10.20.0.2` in Sandbox,
  `10.31.0.2` since 6c. It makes private hosted zones and interface-endpoint names resolve on the laptop.
- **5.3** Every byte of a full tunnel, browsing included, bills as data transfer out (~USD 0.09/GB):
  connect for lab sessions, not as an always-on VPN (`vpn.md` §C5).

### 6. No return routes for the peer network — an audit, not a build

- **6.1** `./aws/networking.py` read `pass` on 2026-08-17: `NT-4`, no route to `10.90.0.0/24`, and one
  world-open rule in the estate, UDP/51820. A route for the client range in a spoke is dead configuration,
  since peering does no edge-to-edge routing; since 6c, `NT-4` allows the range in `VPC-Networking` alone,
  where the tunnel terminates.

### 7. Observability on the one exposed host

- **7.1** The host generates its handshake log, because WireGuard writes no log file: a systemd timer
  appends `wg show all latest-handshakes` (never the `dump` form, which prints the private key) to a local
  file once a minute, with device names from `/etc/wireguard/peer-names`. A `peer=unknown` line is a peer
  the roster does not know.
- **7.2** The CloudWatch agent, installed from the AL2023 repository, ships the file to `/awsds/<env>/vpn`,
  30-day retention. Its shipping path worked on 2026-08-17, closing verification (i)'s residual.
- **7.3** One alarm, `awsds-<env>-vpn-health`, on the instance status checks (decision 2).

### 8. ~~Restrict the AWS control plane to the VPN~~ — retired by D39

D39 has AWS reached by identity from any network; [Stage 6g](stage-06g-access-by-identity.md) step 1
deleted the statement from the six persona sets on 2026-09-17. The ids other files cite:

- **8.1** The statement, Sid `DenyControlPlaneOffVpn`: `Deny` on `*` with `NotIpAddress aws:SourceIp` on
  the Elastic IP list and `BoolIfExists aws:ViaAWSService: false`, the carve-out for on-behalf calls that
  are not forward access sessions (those keep the caller's source IP). Stage 5a pass 4d added an
  `aws:SourceVpce` branch on 2026-08-20 (verification (iv)), and 6c re-keyed the address onto the proxy's.
- **8.2** One shared fragment beside `shared_denies` in `policies-shared.tf`, composed into the six persona
  sets' `source_policy_documents` in one diff (`DataScientistAccess`, `DataScientistStagingAccess`,
  `DataScientistProdAccess`, `DeploymentManagerAccess`, `GovernanceManagerAccess`, `DevEnvStewardAccess`),
  never `InfrastructureAccess`: a subset named by hand leaves the rest uncovered (Lesson 14). A permission
  set's inline policy holds at most 10,240 non-whitespace bytes, and an overflow fails at provisioning, not
  in `plan` (verification (vii)).
- **8.3** `identity/sso/` applied 2026-08-17, six sets changed, `VP-7` passing on all six. The
  control-plane pair ran the same day over the five exercisable sets, as each persona's CLI identity, added
  for it (`aws/AWS-CLI.md`), with
  `logs:DescribeLogGroups` as the probe: granted to every set, so the off-tunnel refusal *"with an explicit
  deny in an identity-based policy"* was the deny overriding an allow (`SUP-004`). `InfrastructureAccess`
  stayed outside (open question 17, option a): the `[D]` host is started with `ec2:StartInstances` as the
  infrastructure user, which the deny would have permitted only from the stopped host's address.
- **8.4** The deny never gated the Unified Studio portal, entered by an Identity Center sign-in rather than
  an IAM call (INT-16, negative at Stage 6 step 1.7, 2026-08-22).

### 9. The client instructions

- **9.1** Delivered as a pointer on 2026-08-17: the procedure is the runbooks', and `README.md` carries why
  a rebuild changes no client config, the endpoint address and the host key both being `[P]`.

### 10. ~~Enable GuardDuty org-wide~~ — moved whole to Stage 15 (2026-08-18)

Steps 10.0 to 10.6, decisions 3 and 5, verifications (v) and (ix) and the `VP-8` instrument are
[Stage 15](stage-15-guardduty.md)'s steps 0 to 6 one for one (10.2a became its step 2a plus decision 3,
`VP-8` became `./aws/guardduty.py`); the number stays reserved, since files written before the split cite
"Stage 4 step 10".

## Decisions due while executing

1. **Where the step-8 statement lands** (8.2): a second shared fragment, consumed by the six persona sets in
   one diff (2026-08-17); per-set statements would have been Lesson 14 with six copies. The
   `InfrastructureAccess` half was declined (8.3). Retired with step 8.
2. **What "unhealthy" means for the alarm** (7.3): the EC2 status-check alarm, with
   `treat_missing_data = "notBreaching"` because a stopped instance publishes no status checks (2026-08-16).
   The handshake log stays a diagnostic: a handshake-age alarm would fire every time the operator
   disconnects.
3. ~~**Findings routing** (10.4)~~ — moved to [Stage 15](stage-15-guardduty.md), its decision 2.
4. **Where the WireGuard host key lives** (2.2a, 4.3): a `[P]` Secrets Manager secret, read by the instance
   at first boot (2026-08-16, the third design review). The pair is generated on the laptop, never by
   Terraform or on the host: a key born on first boot dies with an instance that the SSM-resolved AMI and
   `user_data_replace_on_change` replace on schedule, breaking every client config silently (Lesson 4). The
   user data carries only the secret's ARN, so `ec2:DescribeInstanceAttribute` yields a pointer; every read
   of the value is a CloudTrail management event; and the containment rides on the object, the resource
   policy of 2.2a, with no per-set fragment to repeat. Rejected: an SSM `SecureString`, which has no
   resource policy to carry the deny, and an S3 object, whose reads are data events CloudTrail does not
   record by default. The prices: USD 0.40/month plus 0.05 per 10k reads (`docs/PRICING.md`); a first-boot
   fetch that retries, each `say`-line naming its cause, until the address association gives the host a
   route and the value exists; rotation is `put-secret-value`, a deliberate `-replace` and every client
   config (`vpn.md` §K3); and Secrets Manager's automatic rotation stays off forever, since it would replace
   the key without touching a client config (`VP-9` fails if `RotationEnabled` reads true).
5. ~~**How Audit's own detector loses the add-ons it was born with** (10.0, 10.3)~~ — moved to
   [Stage 15](stage-15-guardduty.md), its decision 1.

## Verifications to answer while executing

| # | Question | Step |
|---|---|---|
| i | Does the host finish its user data through the S3 gateway endpoint alone? **Yes, 2026-08-17**: `dnf -y install wireguard-tools iptables-nft amazon-cloudwatch-agent` took 35 seconds through the gateway endpoint, whose prefix-list route wins over the internet gateway, with no NAT in the path. Stage 3's 9.3 allow-list is complete for AL2023 core and the CloudWatch agent, which answers Stage 3 verification (iii); the agent's shipping path, a different entry, worked the same day (7.2) | 1.4, 7 |
| ii | Does the Elastic IP association survive a stop/start? **Yes**, by the EC2 documentation (2026-08-16): the address belongs to the network interface, which persists across stop/start, and bills while the instance is stopped. Observed 2026-08-17 on the stopped instance: `VP-2` passing, no `AssociateAddress` in CloudTrail | 2.1 |
| iii | Does SSM reach the host with no `ssm*` interface endpoint in the account? **Yes, 2026-08-17**: at 1.4 the agent registered `Online` and an `AWS-RunShellScript` invocation returned `Success` over the public path, the channel `start-session` uses; the laptop half, `start-session` through the locally installed `session-manager-plugin`, closed the same day | 3, 1.4 |
| iv | Does every service-on-behalf flow survive the deny with the tunnel up? **Yes, 2026-08-17, completed 2026-08-20.** Tunnel up, as the Data Scientist User, CloudWatch log groups, Logs Insights, the Glue catalog and Athena workgroups worked. The refusals met were attributed from their wording to other causes, among them a console opened in `us-east-2` meeting the Region ceiling (the console has to be on `us-west-2`) and a Logs Insights grant that was short (`SUP-052`). The pair made no direct S3 call, the one surface the deny broke: S3 through the gateway endpoint arrives with the host's private address and a `vpcEndpointId`, never the Elastic IP (`SUP-042`), and the `aws:SourceVpce` branch of Stage 5a pass 4d fixed it on 2026-08-20. Residuals that stay reusable: a probe read by its wording must be an action chosen for producing IAM's canonical wording, which Logs Insights does not; and a control-plane pair must include a gateway-endpoint destination, or it samples only surfaces that share one egress path | 8 |
| v | ~~Does auto-enable `ALL` reach Management; does a later vend arrive covered?~~ — moved to [Stage 15](stage-15-guardduty.md), its verification (i) | — |
| vi | With the tunnel down, does an Identity Center sign-in complete? **Yes, 2026-08-17**: `aws sso login` and `sso:GetRoleCredentials` succeeded off-VPN, and the first call made with the credential was denied (`SUP-004`). Off the network a session yields reconnaissance, the accounts and the roles, and nothing actionable. Context for INT-16, not INT-16 | 8 |
| vii | Do the six composed inline policies stay under the 10,240 non-whitespace-byte permission-set quota? **Yes, 2026-08-17**, read from the plan's rendered output (8.2): the fragment cost 304 bytes per set, and the largest set, `DeploymentManagerAccess`, read 4,867 | 8.2 |
| viii | Does the first boot's key fetch behave as designed, and is the read auditable? **Answered 2026-08-17 (1.4).** The fetch took two seconds and no retry, so the retry loop is unexercised; the value read 44 bytes, the `tr -d '\n'` form 4.3 enrolled (`vpn.md` §K3). CloudTrail recorded `GetSecretValue` as a management event by `assumed-role/awsds-sandbox-vpn/i-…`, with no error. The state holds the rendered user data in plaintext rather than a hash (`SUP-310`), and no key: the ARN and `PrivateKey = $HOST_KEY`, a variable filled on the host | 1.4, 4.3 |
| ix | ~~What does `get-detector` return in a freshly enabled account?~~ — moved to [Stage 15](stage-15-guardduty.md), its verification (ii) | — |

## Risks

- **The exposed host runs without a detector until Stage 15 runs**: the cost of the GuardDuty split, argued
  in [`institutional-delta.md`](../institutional-delta.md).
- **The key fetch is a dependency of every first boot** (decision 4). A wrong resource policy, a missing
  IAM allow and an unenrolled value all present as the `say`-line loop, each retry naming its cause: read
  the console output (1.4) before touching anything else. It is exercised only at an instance replacement
  (`vpn.md` §K6 for the operator's tunnel during one).

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
