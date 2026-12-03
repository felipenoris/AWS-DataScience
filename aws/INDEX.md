# `aws/` — index

Read-only scripts that photograph what is deployed in AWS, and the text snapshots they produce. Nothing
here creates, changes or deletes a resource, and nothing here is infrastructure code; that is
`terraform-live/` from Stage 2 on.

[`docs/GENERAL_PLAN.md`](../docs/GENERAL_PLAN.md) and `docs/plan/` say what *should* be there, the
[`docs/log/`](../docs/log/INDEX.md) files say what was *done by hand*, and these snapshots say what AWS
*reports right now*. The three disagreeing is itself information.

[`probes/`](probes/README.md) is the exception to the read-only sentence, fenced rather than hidden. The
SCP battery attempts the calls a policy forbids, the only way to measure a preventive control, so it
reaches authorization and leaves `AccessDenied` events in CloudTrail. It creates nothing: every probe is
read-only, carries `--dry-run`, or names a prerequisite that does not exist, and the seven that would act
if a deny were missing are refused by the driver anywhere but `Policy Canary`. The scripts on this page are
run to gather information; the battery is run deliberately. Its reports land in `output/` beside these
snapshots.

`./aws/vpn.py --on-host` is the second exception, a flag that is off by default. It reads inside the
WireGuard host through SSM Run Command (the boot log, `wg show wg0`, the peer-name map, the sampler timer,
`lsblk` and `df -h /`), the only way to learn which peers the running interface holds and whether the
filesystem followed the volume after a `root_volume_size` change; no `describe` call answers either. Every
command it carries is a read, but `ssm:SendCommand` is a write API (a Command resource, a mutating
CloudTrail event, code executed on an instance), so the flag is typed rather than assumed. The script names
the read-only path tried first: `ec2:GetConsoleOutput` returned zero bytes on both Stage 4 hosts for
minutes, and could never answer the peer question. Without the flag `vpn.py` is read-only like every other
script here; `--on-host` is run deliberately.

[`dns-allowlist.py`](dns-allowlist.py) needs no AWS identity. Every other file on this page photographs
AWS; that one photographs the public DNS the proxy's allow-lists depend on, reading this repository's own
`.tf` and asking a resolver. Its AWS mode (`--from-api`, the deployed lists) is not the default, because
`egress/` is `[E]` and down most of the time, and the check matters before the slice is brought up. Its
two identity columns below therefore read *none*.

Every script here and in `probes/` answers `-h` or `--help` with its usage, the module docstring, and runs
nothing: no `aws` call, no login, no snapshot. An argument it does not take prints the reason and the
usage on stderr and exits 2, also before any call ([`awslib/cmdline.py`](awslib/cmdline.py)).

## The scripts

| Script | SSO user signed in | Profile it runs as | Writes | Captures |
|---|---|---|---|---|
| [`list-identities.py`](list-identities.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | `awsds-infra-identity` (Identity account, IAM Identity Center delegated administrator, D10) | `output/list-identities.txt` | The Organization: the organization id (the value `aws:PrincipalOrgID` and `aws:ResourceOrgID` are compared against), the management account id, the root and its enabled policy types, the OU tree, every account. The directory: Identity Store instance, groups, users, group memberships. The entitlements: permission sets with what each grants, and every assignment triple. |
| [`AZs.py`](AZs.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user), also behind `awsds-policy-canary`, the same user through a different permission set (D32) | every `awsds-*` profile in `~/.aws/config`, or the ones named as arguments (multi-profile, see below) | `output/AZs.txt` | The availability-zone name → zone ID mapping each account reports, one listing per account, the mappings side by side, and whether they agree. |
| [`org-trusted-access-services.py`](org-trusted-access-services.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) on the `-` fallback | `awsds-infra-identity` by default; another profile as its argument, or `-` for no profile at all, inside CloudShell on Management | `output/org-trusted-access-services.txt` | Which AWS services hold trusted access across the organization, which account is each one's delegated administrator, the `access-analyzer` registration on its own, and whether the `account.amazonaws.com` switch that lets Management rename a member account is on (Stage 6b step 0.5a). |
| [`cloudshell/audit-iam-analyser.sh`](cloudshell/audit-iam-analyser.sh) | [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33), no laptop path | no profile: CloudShell on the Audit account as `AWS Control Tower Admin`. Takes a profile as its argument if one ever exists there | `output/cloudshell/audit-iam-analyser.txt` | The IAM Access Analyzer analyzers of that account and Region: type (the zone of trust), status, tags, archive rules, findings, and a check that there is exactly one, `ORGANIZATION`, `ACTIVE`. |
| [`org-policy-baseline.py`](org-policy-baseline.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user), whether it suffices being section 7's answer; [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) on the `-` fallback, which section 5 needs | `awsds-infra-identity` by default; another profile, or `-` for CloudShell on Management as `AWS Control Tower Admin`, the fallback if the policy reads are denied | `output/org-policy-baseline.txt` | The policy ceiling that already exists: organization id and feature set, the root and its enabled policy types, every node with its id, ARN and full path, the policies attached per node per type, the documents of the ones found, the Control Tower controls enabled per node, and the policy quota. Stage 1c step 7.0 steps 1, 2, 3 and 5 in one pass. |
| [`org-policies.py`](org-policies.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) on the `-` fallback | `awsds-infra-identity` by default; another profile, or `-` for CloudShell on Management | `output/org-policies.txt` | What governs each node now, by `Sid`, with no document bodies: the attachments per node condensed to statement names, what governs each account once inheritance is resolved, the read-only checks no probe can reach, and a per-OU ceiling table. Exits 2 when a check fails, so it can gate a change. Section 1 lists the ids of all four policy types, the argument [Stage 2](../docs/plan/stages/stage-02-terraform-foundation.md) step 5.5 takes; the [1c log](../docs/log/log-stage-01c-preventive-policies.md) carries their attachment dates |
| [`account-bpa.py`](account-bpa.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for the `-` runs in Management, Log Archive and Audit | every `awsds-*` profile, the ones named as arguments, or `-` inside CloudShell for the accounts without a profile (multi-profile) | `output/account-bpa.txt` | The account-level S3 Block Public Access configuration of each account, the four flags side by side, and which accounts nothing is measuring. Read before 7.4, after 7.4 and before 7.5, and at every vend. |
| [`bedrock.py`](bedrock.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | every `awsds-*` profile in `~/.aws/config`, or the ones named as arguments (multi-profile) | `output/bedrock.txt` | What Amazon Bedrock is enabled for, per account, in three layers the console blurs: the **account gates** (the use-case form, the data retention mode, model invocation logging), the **catalogue** (providers, the scoped model set with its lifecycle and inference types, the inference profiles the account holds and how many models each routes to, each type asked for by name because the call with no type returns the system-defined profiles alone, and what each application profile copies), and the **resources that would be billing** (provisioned throughput, custom, imported and marketplace models, guardrails). It decodes the use-case form, which is a blob on both sides of the API and double base64 over flat JSON inside. `BR-7` is an instrument control rather than a finding: it compares the availability reading in an account that submitted the form against one that did not, and reports whether the call distinguishes them. `BR-8` reads **both sides of the per-project grant** — what `terraform-live/sandbox/bedrock/variables.tf` declares against what IAM reports — because the two divergences are different faults: a declared attachment that is gone was removed by something (INT-15's open half), and an attachment nothing declares is undone by the next apply (Lesson 35). The **scoped set is read from the SCP** (`awslib/bedrockscope.py`), never spelled here: this file carried a literal until 2026-09-12 and it still named the generation Stage 6e decision 14 had abandoned the day before, so `BR-4` reported `pass` about three profiles nobody had scoped (Lesson 33). With the document unreadable — standalone in CloudShell — `BR-4` fails naming why, rather than passing on an empty set. |
| [`bedrock-scope.py`](bedrock-scope.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | one profile (`awsds-infra-sandbox-1` by default; the argument picks another) | `output/bedrock-scope.txt` | **The Bedrock scope this repository declares, against what AWS actually does.** The declaration is read out of [`awsds-org-scp-ou-interactive.json`](../terraform-live/identity/org-policies/policies/awsds-org-scp-ou-interactive.json) — by `awslib/bedrockscope.py`, which `bedrock.py` reads too — rather than carried here — the models from `DenyBedrockInvocationOutsideTheScopedModels`' `NotResource`, the Regions from `DenyBedrockReadsOutsideTheRoutedRegions`' condition (Stage 6e decision 15) — because a script with its own copy is one more consumer of a list that already has four (Lesson 33). It watches the facts that are **AWS's and not ours**: a `us.` profile's routing, which AWS can change under a pinned model id with no diff anywhere here, whether a model still holds an agreement, and whether the provider has retired it. `BS-2` every declared profile is `ACTIVE`. **`BS-3` is the one that costs a session**: a Region AWS routes to and the SCP does not name is an invocation denied by our own statement, in a Region where the retention mode is not declared either. `BS-4` is its harmless mirror — a named Region nothing routes to is merely wider than needed. `BS-5` every scoped model holds an agreement; without one that model refuses at the first prompt naming neither the policy nor the grant (`EXC-08`). **`BS-6` fails silently in production**: it reads `get-account-data-retention` in **every enabled Region** rather than the routed three, because the routing can move (decision 16), and a Region reading `inherit` retains the prompt under the vendor default with nothing refusing. `BS-7` compares the SCP against the grant slice's `models` map and the image's pins. `BS-8` reads each scoped model's `modelLifecycle`: a note while it is `LEGACY`, a failure once its public extended access begins or it is `EOL`. The `us.` profile keeps reading `ACTIVE` while its model is retired, so `BS-2` cannot see it. Exits 2 when a check fails. What it cannot see: whether a principal can invoke — that is an intersection (Lesson 28) and only a call answers it |
| [`bedrock-usage.py`](bedrock-usage.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | one profile (`awsds-infra-sandbox-1` by default; `--profile` picks another) | `output/bedrock-usage.txt` | **What Bedrock consumed in a window, per model, and what that costs.** With **no argument it reads this month to now** (UTC); `YYYY-MM` reads one calendar month with a per-day table; two ISO-8601 instants read one window, and **a time with no offset is refused** — this machine's CLI renders timestamps in local time while the API takes UTC, and the reading this script replaced confused the two once. Tokens and invocations come from CloudWatch `AWS/Bedrock` in `us-west-2`, which carries a cross-region `us.` profile's tokens **with invocation logging off** (the Control Tower Region ceiling refuses the other two Regions, and nothing is lost: measured 2026-09-12). Models are the union of `ListMetrics` — which names only series active in the last two weeks — and the scoped set read from the SCP through `awslib/bedrockscope.py`. `BU-1` CloudWatch still holds the window at the resolution asked. **`BU-2` every token is attributed to a model**: the dimensionless series against the per-model sum, the check that catches a model neither listed nor declared. `BU-3` invocations equal the per-model sum plus `InvocationClientErrors`, which AWS publishes only without a `ModelId` (66 = 60 + 6 on 2026-09-12). **`BU-4` CloudTrail agrees per model**: events naming a `modelId` with no `errorCode`, which counts a streaming invocation once despite its sibling event. Refusals are printed from both channels and not asserted, because they do not reconcile (18 `AccessDenied` against 6 client errors in one hour). `BU-5` every model with tokens has a row in `docs/PRICING.md`: the Claude table, or a row naming the model's id (Titan Text Embeddings V2's). **A call through an application inference profile is published under the profile's id**, which names no model (`cp0gmvjv1h8q`, the playground's Haiku 4.5, measured 2026-10-19): the script reads `ListInferenceProfiles` once per type, since the call with no type returns the system-defined profiles alone, rates the row as the system-defined profile whose model ARNs the profile lists, or as the model when it lists `us-west-2` alone, and prints it as `<id> (<model>)`; a profile no longer in the account stays unpriced, with the reason. **An empty window reports `BU-2`..`BU-4` as notes, never as agreement** — an identity over nothing holds whatever the instrument is doing. Verified both ways on 2026-09-12: the evening window read 22/20/3 in both channels, and with `amazon.nova-lite-v1:0` hidden from discovery `BU-2` failed on its 1 input and 16 output tokens and `BU-4` on its one invocation. The dollars are **computed, not billed**: cache writes at the 5-minute rate, which a 1-hour write exceeds; Cost Explorer carries the bill a day late. What it cannot see: which space, user or session spent the tokens — every space invokes as its project role |
| [`declarative-ec2.py`](declarative-ec2.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for the `-` runs | every `awsds-*` profile, the ones named, or `-` inside CloudShell (multi-profile) | `output/declarative-ec2.txt` | The four EC2 settings `awsds-org-declarative-ec2` declares, read back per account against the document. A declarative policy is enforced in the service's control plane, so the battery can only show that a change is refused; this shows what the setting is. Also the one instrument that answers whether a root-attached declarative policy reaches Management, which AWS documentation leaves undecided. |
| [`org-delegation.py`](org-delegation.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) on the `-` fallback | `awsds-infra-identity` by default; another profile, or `-` for CloudShell on Management | `output/org-delegation.txt` | INT-20: can the Identity account manage the organization's policies, and which of them. The organization resource policy in three distinguishable states (present, absent, the read itself denied), decomposed into nine checks: the principal, the read and write halves, the two actions that must be absent, and the three that fail silently, whether the `Resource` list reaches the root, nested OUs and the policy-type ARNs at all (`DEL-9`: a target-only list denies every write and reads like "all refused"). Plus the documents a write would have to reach, split by target class. Exits 2 when a check fails. |
| [`import-ids.py`](import-ids.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | `awsds-infra-identity`, which reaches both planes: Identity Center delegated administrator (D10) and Organizations reads (1c verification (x)) | `output/import-ids.txt` | The import manifest for Stage 2 step 5: the exact strings `terraform import` takes, in the four formats, for every policy, every attachment, the `InfrastructureAccess` set and its assignments; the resolved values of the three template placeholders; and, in section 4, what must not be imported, with the reason. |
| [`tf-backends.py`](tf-backends.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | every `awsds-*` profile, the ones named, or `-` (multi-profile) | `output/tf-backends.txt` | The Terraform state buckets and their keys, side by side: existence, versioning, SSE-KMS and the key's alias, the four BPA flags, the TLS-only statement, the noncurrent-version lifecycle, Object Lock, plus every bucket in each account, so one under an unexpected name is visible. Section 4 decides Stage 2 step 3.4's two keys in Production. Exits 2 when a check fails. |
| [`s3-persistence.py`](s3-persistence.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); the default profile list is this user's own reach, narrower than `awsds-*`, because the four persona sessions belong to different people and each demands its own login | every `awsds-infra-*` profile plus `awsds-policy-canary`, the ones named, or `-` inside CloudShell; multi-profile because a bucket holding governed data in the wrong account is the finding | `output/s3-persistence.txt` | The whole S3 estate and every setting that describes a bucket. `tf-backends.py`, `datalake.py` and `account-bpa.py` each judge one contract and start from the buckets they expect; this file starts from the estate and judges every bucket against the invariants that hold for all of them: in `us-west-2`, public access blocked, encrypted under a named key, ACLs disabled, no wildcard principal, no website, no wildcard CORS. Per bucket: Region, age, origin, versioning and MFA delete, SSE and the key's alias, the four BPA flags, object ownership, the bucket policy one row per statement (`POLICIES.md`'s discipline applied to a resource policy: Sid, effect, principal, action count, condition keys, and whether the statement is `OPEN`), lifecycle, Object Lock, replication with its destinations printed and never judged, access logging, event notifications, tags, and the CloudWatch daily size and object metrics. Plus the four surfaces `list-buckets` does not show: directory buckets, S3 Tables (`S3TableCatalog` is an enabled blueprint, so a project can make one with no Terraform), access points with their own policy and BPA, and multi-region access points. The three `s3control` listings have no CLI paginator and are read to their last page; `SP-9` reads a note, never a pass, while a listing it counts was refused or stopped short. Checks `SP-0`–`SP-9`; exits 2 when a check fails. `none` and `DENIED` never share a cell: a refused per-resource read is a reading of the permission ceiling (section 11's second table), never an error |
| [`networking.py`](networking.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | every `awsds-*` profile, the ones named, or `-` inside CloudShell; multi-profile because a CIDR overlap, a peering and a cross-account zone association are facts between accounts | `output/networking.txt` | The `[P]` networking half per account, side by side: [Stage 3](../docs/plan/stages/stage-03-networking.md)'s preflight and its standing regression. VPCs with default and Account Factory vend artifacts flagged (every vended account carries one, `docs/AWS_STATE.md` §C), the two DNS attributes of step 4.1, subnets with their zone IDs (step 1.5), route tables and routes, IGWs, the gateway endpoint IDs that are the INT-05 anchor (the only endpoint IDs a policy may name, Lesson 3), peerings from both sides (INT-09), the three private zones with associations and pending authorizations (the 4.5 trap), flow logs with retention, NACLs and SGs. Checks `NT-1`–`NT-8` mechanise validation 2 (no route into `10.40.0.0/16`, local routes excluded), step 6.5 (`10.90.0.0/24` nowhere), step 1.2 (no overlap), 4.1, 4.4 and 5. `NT-9` pins the regional endpoint-service catalog against the SMUS portal's browser surfaces: the 2026-08-24 absence (no private door for the portal, which therefore needs public egress under every endpoint set) is held as a family baseline, so AWS shipping one turns up as a red check. `NT-10` reads the deployed interface endpoints' `DnsEntries`, the public names each door seizes in the VPC resolver, and fails when one seizes or shadows a portal name the same page requires over the public internet (the 2026-08-24 breakage, as a check). Exits 2 when a check fails. The `[P]`-stability deliverable is a diff of two runs, either side of a `make down`/`make up` |
| [`egress.py`](egress.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: step 8's endpoint list is per account role, so the set is only readable with the columns side by side | `output/egress.txt` | The `[E]` networking half, plus the burn meter. Interface endpoints (subnet count per D9, private DNS per 8.5), NAT gateways, elastic addresses, every endpoint policy read against step 9 (the org condition, 9.1, and the AWS-owned-bucket allow, 9.3; presence, never completeness, the no-NAT `dnf` probe being the stage's), the service × account matrix read against step 8's lists (not encoded here, Lesson 14), the hourly burn right now (the instrument the forgotten-egress risk gets, D12 having skipped the alerts; zero everywhere is D11 working), and the region's endpoint service-name catalog, which answers stage verification (i) and the `VpcEndpointPolicySupported` flag before anything is paid for. Checks `EG-1`–`EG-4`; exits 2 when a check fails |
| [`dns-allowlist.py`](dns-allowlist.py) | none in the default mode (no session, no profile, no AWS call); [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) on Production for `--from-api` | none by default: it reads `terraform-live/production/networking/hub-anchors.tf`, the `[P]` slice that declares the proxy's five source-scoped planes. `--from-api` adds one read, `ssm:GetParameter` on `/datascience/prod/proxy/allowlist` | `output/dns-allowlist.txt` | The estate's egress policy, which since Stage 6c step 5.7 is Squid's allow-lists rather than the DNS Firewall's: one list per source, so what a person on the tunnel may reach differs from what a notebook may. Per exact hostname: the chain, whether it answers, the terminal address and, with `--whois`, who owns it, the party each entry extends trust to. A leading-dot entry (`.x`) is coverage and is never queried; `*.internal` names are listed and skipped. `DN-1`: every name still answers. `DN-2`: no apex is listed beside its own `.x`, which is `FATAL: Bungled`, a proxy that does not start and every spoke losing the internet at once; nothing else checks it. `DN-3`: the committed planes equal the deployed parameter, the first of two links (`PX-3` in `proxy.py` compares that parameter with the running `squid.conf`). `DN-4`: no plane is `open` except the ones a decision names (`OPEN_BY_DECISION`). Exits 2 when a check fails. What it cannot see: it is not the proxy's resolver. Under an explicit proxy a spoke client resolves nothing and Squid does, so a clean run is a screen and the proof is a request through the proxy |
| [`proxy.py`](proxy.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) on Production | `ec2:DescribeInstances`, `DescribeAddresses`, `DescribeSecurityGroups`, `ssm:GetParameter`, `logs:DescribeLogGroups`, `DescribeSubscriptionFilters` reads. `--on-host` adds `ssm:SendCommand`, a write API carrying only reads, fenced as `vpn.py`'s is | `output/proxy.txt` | The instrument for D38's single internet exit, shaped after `vpn.py` (one way in, one way out). `PX-1`: only the spokes and the tunnel may reach 3128. `PX-2`: no `http_access allow` precedes the private-destination deny; the order is the security property, since one allow above it makes the proxy an L7 bridge between VPCs peering keeps apart. The check reads the committed template with no session and the running file with `--on-host`, both counting toward the verdict. `PX-3`: the running allow-list equals the committed one, the second of two links (`DN-3` in `dns-allowlist.py` is the first, and needs no write API). `PX-4`: the access log group; a missing Log Archive export is a `note`, not a `fail`, because 4.11's second half is an open decision. `PX-5` is retired, not renumbered: no policy names the proxy's address since D39. Exits 2 when a check fails. What it cannot see: whether a request succeeds. Every check reads configuration; the behavioural proof is 6c step 6.3's four probe readings |
| [`vpn.py`](vpn.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | two profiles by default, the VPN home and Identity (the host lives in the VPN home, the permission sets `VP-7` reads in Identity); the ones named, or `-` | `output/vpn.txt` | [Stage 4](../docs/plan/stages/stage-04-vpn.md)'s evidence. The WireGuard host (`[D]`: type, root volume size and type, state, IMDSv2; the disk needs a second call, `DescribeVolumes`, because `DescribeInstances` names the volume and not its capacity; both halves of the shape are slice parameters, so `VP-1` reports them and passes), the `[P]` Elastic IP (printed as `WG_EIP=`, the `Endpoint` every client `.conf` pins), the one world-open SG rule (UDP/51820 and nothing else, never port 22), the handshake log and alarm, and `VP-7`, the guard that no permission set, `InfrastructureAccess` included, tests the caller's network in its inline policy (D39; read through the Identity Center delegated admin). Checks `VP-1`–`VP-9` less `VP-8`, retired when the GuardDuty reading moved to `guardduty.py` and not renumbered, so the Stage 4 log's readings stay unambiguous. Exits 2 when a check fails |
| [`eip-transfer.py`](eip-transfer.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | two fixed profiles, `argv` ignored: the source (`awsds-infra-sandbox-1`) and the destination (`awsds-infra-prod`). Two of the four refusals are invisible from the source account, and the one that matters most fires in the destination at accept time | `output/eip-transfer.txt` | [Stage 6c](../docs/plan/stages/stage-06c-networking-hub.md) step 4.2's preflight: can the WireGuard Elastic IP move from Sandbox to Production without every client `.conf` changing? The source address field by field (allocation, association, pool, `PtrRecord`, border group), the destination's Elastic IP headroom against quota `L-0263D0A3`, and transfers already in flight on both sides. Checks `ET-1`–`ET-7` are the four documented refusals plus the seam: `InvalidTransfer.AddressAssociated` and `AddressLimitExceeded` are raised at accept time, not at enable time, so an unready transfer is discovered with a seven-day clock running and AWS notifying nobody. It prints the two write commands with the ids resolved and runs neither; 4.5's calls are authorized one at a time in chat. Exits 2 when a check fails, and exit 2 before step 4.4 is the expected reading: `ET-2` is false while the Sandbox host still holds the address |
| [`guardduty.py`](guardduty.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | every `awsds-*` profile, the ones named, or `-`; multi-profile because coverage is org-wide, and one account silently uncovered is the finding | `output/guardduty.txt` | [Stage 15](../docs/plan/stages/stage-15-guardduty.md)'s evidence. The detector per account with its status, every feature read from the API (every plan but Runtime Monitoring arrives `ENABLED`, step 0, AI Protection's default being verification ii's reading; `GD-3` reads past the foundational `CLOUD_TRAIL`, `DNS_LOGS` and `FLOW_LOGS`, so any other `ENABLED` after step 3 is drift or an unfinished switch-off), and the delegated-administrator registration visible from Identity. Section 3 names what it cannot see: the org configuration in Audit and Management's own detector (no profiles, D33/D34); the header adds decision 4's alternative, a `GUARDDUTY_POLICY` at the root, whose document replaces that configuration and is not read here either. Checks `GD-1`–`GD-3`; exits 2 when a check fails |
| [`datalake.py`](datalake.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: the lake and its policy live in Data Governance, every legitimate reader in a consumer account (D22), and a pending RAM invitation is visible only from the consumer | `output/datalake.txt` | [Stage 5a](../docs/plan/stages/stage-05a-data-foundation.md)'s evidence, producer and consumers side by side. The lake buckets with their policy branches (vpce/via/sigage/prin; presence, never sufficiency; an `ip` branch fails, and a principal branch must name `s3:PutObject` alone, D39), KMS aliases, the Glue catalog with resource links flagged, crawlers (never scheduled, never at an Iceberg target), the `awsds-data-catalog-maintenance` role and its trust, the Lake Formation `Parameters` reading that defends INT-11 (`DL-5`, the check to read after any apply in `data-governance/data/`), RAM shares and pending invitations, the absence of any consumer `awsds-*` workgroup or `*-derived` bucket (both removed 2026-08-26, D19 revised; `DL-8`/`DL-9` are absence checks), the absence of any EFS beyond a Studio domain's own tagged home (the NFS requirement was withdrawn 2026-08-17; conventions §5.1 rule 2 expects the domain's), Security Hub per account, and the persona's identity half of the drop-box write, read off the provisioned role in each consumer (`DL-12`; `DL-2` measures the resource half, and a cross-account permission is the AND of the two). Checks `DL-1`–`DL-14` (`DL-13` the data lake administrator list per account, `DL-14` the Lake Formation registrations in each consumer); `DL-8` and `DL-14` read every page of `ListWorkGroups` and `ListResources`, which the CLI does not paginate, and a listing not read to its last page leaves them a note, never a pass; exits 2 when a check fails |
| [`studio.py`](studio.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: D26's claim that the domain is a registry, not a runtime, is only readable with Data Governance and the Interactive accounts side by side, and a SageMaker domain in the wrong column is the finding | `output/studio.txt` | [Stage 6](../docs/plan/stages/stage-06a-unified-studio.md)'s evidence, registry and runtimes side by side. DataZone domains visible in every account with the owner read from the ARN (one owned, V2, in Data Governance; one owned anywhere else is INT-12's fallback by accident; a shared-in row is step 1.3 working, the false `FAIL` of 2026-08-21), blueprint configurations read per member account (one in the domain account is a `US-3` `FAIL`, D22), profiles and projects (no Redshift), the blueprint-provisioned SageMaker AI domain per Interactive account (`VpcOnly`, idle shutdown), the D13 permissions boundary on the project roles (INT-15's presence half; survival is a diff of two runs), the step 3 deny Sids in the persona sets, registered images (INT-17's mechanical half), and running apps (the burn). Since Stage 19 it also reads each deployment target's one project with its environments and subscription targets (`US-11`, `INV-21`), the domain account's project roles beside the others, and every role's trust policy where a project role exists: AWS's policy allows such a role `sts:AssumeRole` on every role, so a trust naming the account's root or any principal is `US-12`'s failure (`TM-30`). It reads the grant on every blueprint configuration, which decides what a project's *Resource blueprints* page deploys (`US-14`, `INV-24`), and in each account every resource carrying an environment's tag against the environments a live stack carries: a bucket a deleted environment left is `US-15`'s failure (`INV-25`), any other resource a note. Checks `US-1`–`US-15`; exits 2 when a check fails |
| [`catalog.py`](catalog.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | four fixed profiles: `awsds-infra-data` and `awsds-infra-sandbox-1`, since the domain lives in the registry account and the grants SMUS writes for its projects live in the consumer account, so neither side answers alone, and both deployment targets, whose trails `CT-13` reads and whose grants `CT-7`, `CT-8` and `CT-17` read since their projects exist | `output/catalog.txt` | **The SageMaker Catalog over the governed lake, and the two roads an access act can take** ([Stage 6f](../docs/plan/stages/stage-06f-data-governance.md) step 1.3). On the catalog road a subscription or a direct Share is approved in the portal and DataZone writes a Lake Formation grant; on the register road a grant is written by Terraform and carries a row in [`docs/AWS_STATE.md`](../docs/AWS_STATE.md)'s grant register. A grant on the first road with no row on the second is invisible to every review this estate performs, and `CT-7` is that comparison: **no SMUS-managed principal may hold a grant on `raw`, `curated`, `dropbox` or an LF-Tag**, because the design reads the lake through TBAC re-grants to a persona. `CT-1` reads **`managedAccountId`, never the listing**: `list-domains` in an associated member account returns the shared domain, so the listing alone cannot say where a domain lives — the first draft failed on exactly that and reported the association as a second domain. `CT-2` every listing names a live owning project. `CT-3` the access acts per listing, reported. `CT-4` no data source publishes on import, which is the only switch that creates a listing nobody reviewed. `CT-5` no source over a lake database generates business names with AI (6f decision 3, 2026-10-27), the sources over a project's own database listed as the project's choice. **`CT-6` reads the run history, not the status field**: the `Tooling` blueprint creates a SageMaker data source on a daily cron nobody wrote (Lesson 17), and that source has failed **every day since 2026-08-24** — invisible in the data source's own `status`, which reads `RUNNING` because each run stops only when its successor starts. It reports the sources `FAILING_BY_EXCEPTION` names as one note citing `EXC-11`, with how many it covered (one `Tooling` source per project: two on 2026-10-18), and **fails on any other**, so the check does not sit red while a recorded exception stands (Lesson 50). `CT-8` every `IAMPrincipals` grant carries `context.datazone.projectId` — without the condition that principal is the whole account. **Both read every page of `ListPermissions`**, which the CLI does not paginate: one call answers the first page and a `NextToken`, and later pages can be empty and still carry one (6 pages for 29 grants in Sandbox, 2026-10-21); a listing not read to its last page leaves both checks a note, never a pass. `CT-9` both override policy types are empty, so the owner project's approval stays the control on the catalog road. **Since 6f decisions 2 and 5 (2026-10-27) the subscription is a fulfilment's record and this script the register's join**: `CT-10` judges every grant on a published lake table, whatever its principal, against the publisher's declared read, the administrator's, and the approved subscriptions with a completed grant; `CT-11` fails on a subscription to a lake listing that is a user's or a group's, has no accepted request, was requested by a member of the owning project or approved by anyone but its owner, on a listing whose `approvalRequired` is not `YES`, and on a member of the owning project outside the design; `CT-12` on a published table outside `PUBLISHED_LAKE_TABLES` or carrying `restricted`, `personal` or no classification, on the table or on a column. `CT-13` (Stage 19 decision 17, 2026-11-11) every `StartDataSourceRun` in Sandbox's and Data Governance's trails by the source's own project role: DataZone admits a non-member's start and IAM reaches the action at the domain alone (`SUP-346`); Sandbox's copy names the role, the domain's names only the caller's account and role id, and the one start made on purpose reads as a note by its request id. A data cells filter is read as a grant on its table. The classifiers are exercised against fabricated grants and records, and no account id reaches the report, source names included. Exits 2 when a check fails. What it cannot see: DataZone refuses `GetAsset` and `GetDataProduct` to `InfrastructureAccess` in Data Governance (6f 0.6; the Sandbox session, a project contributor since 2026-10-15, is answered), so a refused `ListPolicyGrants` cell reads `DENIED` rather than empty; and Lake Formation lists no grant to an Identity Center principal: the provisioning role grants `arn:aws:identitystore:::user/*` on a project's database and tables (CloudTrail `BatchGrantPermissions`), `list-permissions` by resource omits it and by principal answers `InvalidInputException` (*LakeFormation Identity Center Configuration not configured for requested catalog*), so `CT-7` and `CT-8` judge the role and `IAMPrincipals` grants alone. `CT-14` judges a deployment project's sources: Glue, one per database, publishing nothing on import and generating no names (Stage 19 step 4.6), where `CT-5` leaves the generation over a project's own database to the project. **The product end of the catalog road** (Stage 19 step 6.1, 2026-11-14) is a project's listing of a table of its own database, in the account its environments live in. `CT-15` fails on a listing `deploy-staging` owns and notes one a chain application's `dev` project owns (decisions 14, 19 (c) and 20 (b)). `CT-16` fails on a deployment project that subscribes and, on a listing a deployment project owns, on an access act that is not a project's request approved by a person among the owner's members (decisions 13 and 15); a Sandbox project's acts are a note that names each one's shape, the owner's Share among them. `CT-17` is `CT-10`'s join in the account that holds the table, the same account or Production's, and fails on a grant that neither the owning project, the blueprint nor an approved subscription with a completed grant explains (decision 11). `CT-18` fails on a listing whose `classification` form is absent or reads other than `public` or `internal` (decision 4); an exception recorded in `docs/AWS_STATE.md` is a note by the asset's id in `UNCLASSIFIED_BY_EXCEPTION`, empty since `EXC-24` closed on 2026-11-14. `CT-19` fails on a listing that publishes a resource link and notes an inventory asset that is one (Stage 19 0.5). For these the script reads Lake Formation's grants in both deployment targets beside the registry's and Sandbox's, each project's environments, its inventory as the session of the account they live in, and Glue's `TargetTable`. **The lineage graph** (Stage 20 step 6.1, 2026-11-24): `CT-21` the last seven days' events by `processingStatus`, a `FAILED` one failing; `CT-22` each Glue table asset hanging from its own table's node, fed by a job's run or a subscription's listing, a deployment project's asset on no node or on a node nothing fed failing (`SUP-097`) and one on another account's node a note (`SUP-483`); `CT-23` the table nodes no asset carries; `CT-24` a deployment project's asset against its `dev` asset's description, README and `classification`, and the table its forms name (`SUP-454`). `aws/tests/test_catalog_lineage.py` holds their cases. `./aws/catalog.py --self-check` runs the product road's rules on sample records with no AWS call, the cases Production's listing cannot show before step 4.12, and `make check` runs it |
| [`remote-ide.py`](remote-ide.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | three fixed profiles — `awsds-infra-sandbox-1`, `awsds-infra-identity`, `awsds-infra-prod`; `--days N` sets `RI-5`'s window (default 7) | `output/remote-ide.txt` | **What the remote-IDE channel rests on, and who opened a session from where** (Stage 6d step 7.9). `sagemaker:StartSession` is called by the client **as the project role**, so the persona sets' deny pair never evaluates on it and what scopes the call is **AWS's** managed policy — versioned, and moving without this repository. `RI-1` the endpoints the space side needs (`sts`, `ssm`, `ssmmessages`, `sagemaker.api`, `datazone`) exist while `sandbox/egress` is up (an empty set is the slice down, a partial one the failure). `RI-2` every space with `RemoteAccess` enabled is at least 8 GiB, its type, memory and the rate `docs/PRICING.md` records printed. **`RI-3` every `StartSession` Allow reaching a project role is conditioned on both the project tag and the user tag** — measured 2026-09-12, AWS's `AllowStartSessionForSpaceRemoteConnection` in `SageMakerStudioProjectRoleMachineLearningPolicy` v43. **`RI-4` the six persona sets carry both deny Sids on the same resource-tag keys the Allow reads**, so the day AWS renames a key the divergence is reported rather than inherited. `RI-5`, reported and not asserted, the `StartSession` calls by caller and source: the proxy's Elastic IP, the VPN host's, or a laptop's own uplink, off the VPN or on the split-tunnel profile. The channel carries no network requirement (D39). The RI-3 and RI-4 rules were exercised against fabricated statements (an unconditioned Allow, a one-tag wildcard, a renamed tag — each fails). What it cannot see: whether a session is live, whether it outlived the tunnel (step 7.7), and which user a project-role call stands for |
| [`rename-check.py`](rename-check.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | four profiles, the reading being the comparison between them: Organizations from Identity, the SMUS and RAM surfaces from the member itself, the lake's grants from the producer | `output/rename-check.txt` | [Stage 6b](../docs/plan/stages/stage-06b-development-becomes-staging.md)'s instrument: is the account that used to be `Development` a Workload target yet, and is anything stranded? Three readings: before (every check `note`s), after (every check passes) and mixed, which is a finding rather than a phase. `RC-3`: an account already in `Workloads` that still holds blueprint configurations cannot delete them from inside itself, because the OU denies `datazone:*`. Read it before each step of 6b and after the last one. |
| [`sandboxlake.py`](sandboxlake.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | one profile, `awsds-infra-sandbox-1`: every object Stage 16 builds (the bucket, the access role, the Access Grants instance and its grants) lives in the Sandbox account | `output/sandboxlake.txt` | [Stage 16](../docs/plan/stages/stage-16-sandbox-lake.md)'s evidence: the sandbox lake and its register. The bucket's shape (versioning, SSE-KMS under `alias/awsds-sandbox-data`, BPA, the TLS statement, no expiry on current objects), the access role's enumerated trust (a wildcard is the finding), the Access Grants location against that role, every grant on the bucket classified by shape (standing per-group, per-project, or a `FAIL` to attribute: `SL-4`; an orphaned `datazone_usr_role_*` grantee is a dead project that skipped [`runbooks/sandbox-lake.md`](../docs/plan/runbooks/sandbox-lake.md) §R; whether a well-shaped grant was authorized is a human diff against `AWS_STATE.md`, which this script does not read; both Access Grants listings are read to their last page, the CLI having no paginator for them, and one that was not leaves `SL-3` or `SL-4` a note), and the persona's inline and attached documents read for the absence of any direct allow on the bucket (vended-only, `SL-5`; a wildcard that merely covers it is a note, never a silent pass). Checks `SL-1`–`SL-5`; exits 2 when a check fails |
| [`warehouse.py`](warehouse.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | two profiles, `awsds-infra-sandbox-1` and `awsds-infra-prod`: [D40](../docs/plan/decisions/D40-redshift-warehouse.md) puts the sandbox class in Sandbox and the governed class in Production, so neither account answers for the warehouse alone. `--sql` adds the database half | `output/warehouse.txt` | **The Redshift Serverless warehouse and its cost ceiling** ([Stage 5b](../docs/plan/stages/stage-05b-redshift-serverless.md), extended by [6h](../docs/plan/stages/stage-06h-redshift-connection.md) and [Stage 9](../docs/plan/stages/stage-09-deployment-targets.md) step 9). `WH-1` the workgroup's shape — base 4, a capped max, not publicly accessible, no Enhanced VPC Routing, two subnets; `WH-1b` the namespace role holds **no** policy, which is where D13 meets the new principal; a missing role fails, because it answers the same two empty lists, and is read only where the namespace exists. `WH-2` the config parameters, **including that the price-performance target reads `DISABLED`**: AWS enables it by default at `Balanced` and does not recommend it at 4 base RPUs, so `ENABLED` is a finding rather than a blank. **`WH-3` is the load-bearing one**: a `serverless-compute` usage limit with `breach_action = deactivate` and no looser second limit beside it — the API's default is `log`, which refuses nothing, so a limit whose action was left alone reads as a ceiling and is not one. `WH-4` all three audit groups carry a retention period (Redshift creates them at `Never Expire` if nobody owns them first, and this estate keeps exactly one such group as a dated exception, `EXC-10`); `WH-4b` both alarms exist. `WH-5` the admin credential is Secrets-Manager-managed. **`WH-6` cannot classify by name and does not try**: a schema's name is thematic by requirement, so it reads instead that each account holds its own class container and not the other's, plus the two inert databases the service creates — `warehouse` *and* `dev`, because naming `db_name` adds a database rather than replacing `dev`. `WH-7` the `AmazonDataZoneProject` tag on **both** workgroup and namespace against the authored map; the tag is **single-valued**, so layer 1 admits one project by it. With `for-use-with-all-datazone-projects` on either object (6h decision 8 (a), `sandbox/warehouse/`'s `all_projects_tag_enabled`) the expectation inverts: that tag at `true` on every existing object, the project tag only while the map holds one entry, and neither tag on the admin secret, read with `secretsmanager describe-secret` only then (`AWS_STATE.md` `INV-20`). In Production either tag fails (D26). `WH-8` enumerates namespaces and workgroups, so a hand-made one is a diff. `WH-14` a shared schema's tables are READABLE: a role holding `USAGE, CREATE ON SCHEMA` carries nothing at table level, so a relation reachable by no role - no table grant, no default privilege for its owner - means the schema is shared in name only and the second project admitted to it sees none of the first's data. A note while no table exists, because the shape is tested by the first table a project writes and not by the grant that let it. `WH-11` layer 2, per admitted project: the slice's policy attached to the project role, and that the role **still carries the D13 boundary** - `iam.tf`'s precondition covers the boundary when the map is edited, this covers the role being recreated afterwards. `WH-15` the meter: an idle workgroup's most recent `ComputeSeconds` interval, which is where D40's "serverless costs nothing idle" stops being a quotation. `WH-12` the schemas, roles and grants, **which needs a database session**: a Redshift grant has no `list-permissions` and is readable only from `SVV_*`. **`WH-13` is a note and always will be**: `SVV_SCHEMA_QUOTA_STATE` and its `STV_` sibling are *refused to a superuser* through the Data API (measured 2026-09-20), so a schema's quota is unreadable on this platform and is proven by breach instead. **`WH-16` the governed datashare reaches the lake's catalog**, read with nothing up: each share `production/warehouse/datashare.tf` names has its Data Catalog consumer `AUTHORIZED` and the lake catalog's association `ACTIVE`. It is the one reading that fails on a producer-side revoke, which leaves every Lake Formation row standing (Stage 9 xxiv). It also prints the **burn** from `ComputeSeconds`, the only cost reading there is while the free trial hides usage from the billing console. **A missing workgroup is a `note`, never a failure**: the compute slice is `[E]` and its absence is the powered-off state. Exits 2 when a check fails |
| [`devenv.py`](devenv.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | one profile, the account folder's own (`awsds-infra-sandbox-1` by default; the argument picks another) | `output/devenv.txt` | The dev-env image's proxy contract against the account that generates it. Since [6d decision 8](../docs/plan/stages/stage-06d-unified-studio-remainder.md) the house image carries `NO_PROXY` as a literal in [`gitlab/awsds/dev-env/dev-env/Dockerfile`](../gitlab/awsds/dev-env/dev-env/Dockerfile), and the list is generated by `<account>/egress` as the output `no_proxy_all_groups`: the copy is dated the moment it is written and a change on the generating side leaves an image that still works. `DE-1`: the Dockerfile declares one `ARG NO_PROXY_LIST`, on one line, with no whitespace inside an entry. `DE-2`: the account's list reads from the egress slice's state object (`s3:GetObject` + `kms:Decrypt`, no terraform binary and no initialised directory), with the last apply's `no_proxy` beside it - **no outputs at all** is the session being down, and `no_proxy` without `no_proxy_all_groups` a slice last applied on a `vpc-egress` older than v0.17.0, each reported as that and not as a divergence. `DE-3`: the baked list is `no_proxy_all_groups` exactly, and the two directions are different faults that both fail - a name in the account and not in the image leaves through the proxy and **succeeds**, without `aws:SourceVpce`; a name in the image and not in the account **times out** against an absent endpoint (Lesson 42). That output carries every optional endpoint group's names whatever `GROUPS=` the last apply named, read from the endpoint-service catalog at plan time, so an image-only name is never a group left off. `DE-4`: the proxy URL agrees with the repository's other copy. **`DE-5`: the image the registry actually holds carries the account's list** - `DE-3` compares the *recipe*, so an image built from an older checkout or registered from an older tag passes it while the domain serves something else. `DE-5` follows the latest image version's `ContainerImage` digest to its manifest and config blob (`sagemaker:DescribeImageVersion`, `ecr:BatchGetImage`, `ecr:GetDownloadUrlForLayer`, one HTTPS GET, no layer pulled), **checks the blob against its own digest before believing it**, and reads the six variables out of its `Env` - none of Docker, or a docker client's own `noProxy` injected over the reading - and compares the list exactly, as `DE-3` compares the recipe. Verified in both directions on 2026-09-12: `default-v0.4.0` bakes all six with the 52-entry list, `default-v0.1.0` - which predates the proxy `ENV` - bakes none. **`DE-6`: every name the last apply's endpoints answer for is in `no_proxy_all_groups`** - the catalog reading against `dns_entry`; a name only the endpoints carry is one the image lacks while `DE-3` passes. Section 2 marks each name of the account's list by whether the last apply carries it. Exits 2 when a check fails. What it cannot see: **which image a space runs**. A space keeps its own version number and can name AWS's SageMaker Distribution from the same portal picker, which bakes no proxy at all (`EXC-09`, and a space created that way on 2026-09-12) - `describe-app`'s `ResourceSpec` is that reading, or `/opt/awsds-proxy.txt` from inside |
| [`supplychain.py`](supplychain.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: D14 puts the registries in Production and every consumer in an Interactive account, so the consumer map (Lesson 14) is read from both sides, the policies from Production and a cross-account read from each consumer | `output/supplychain.txt` | [Stage 7](../docs/plan/stages/stage-07-gitlab-runners-ecr.md)'s evidence, producer and consumers side by side. The GitLab host (`[D]`, stopped between sessions) and the runner (`[E]`, absent between sessions), the `[P]` anchors a restore depends on (buckets, the `gitlab-secrets` container, metadata only and never the value), the TLS surface (the leaves `production/pki/` publishes as parameters, with their days of runway read by `openssl`; the one-source CA root parameter; the two zones' records), ECR repositories with tag immutability and the scanning configuration, the pull-through cache rules against their immutability trap, the CodeArtifact domain, repositories and policy, the GitLab host's bypass literal against `production/egress`'s generated `no_proxy_all_groups` (read from the state object, the way `devenv.py` reads it), the deployed `config/gitlab.rb`'s four `['env']` blocks for the proxy target and the bypass list (read from S3, GitLab down or up) and a runner's rendered user data while one exists (`SC-11`), whether each cache rule has served a pull, the release in the newest backup's name against `gitlab_ce_version`, and a real cross-account read from each Interactive account (INT-01/INT-02's mechanical half). Checks `SC-1`–`SC-13`; exits 2 when a check fails |
| [`cicd.py`](cicd.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: the deploy runner lives in Production and its roles in Staging and the Interactive accounts (INT-08, INT-18), and D17's identical-runtime claim is read with the Interactive accounts side by side | `output/cicd.txt` | [Stage 8](../docs/plan/stages/stage-08-cicd-pipelines.md)'s evidence, the credential layer from every side. The deploy runner (`[E]`, absent between sessions; IMDSv2, the instance profile), its role's enumerated `AssumeRole` reach, the four deploy roles with permissions boundary and single-principal trust, the `*deploy-misuse*` alarm rules, the app-repository grant plus a real cross-account read from Staging (INT-07's mechanical half), the registered dev-env versions side by side (D17's parity), and who assumed a deploy role (CloudTrail's 90-day lookup, the record INT-08 exists for). Checks `CI-1`–`CI-8`; exits 2 when a check fails. INT-17's reconciliation-survival half is a diff of two runs |
| [`deploytargets.py`](deploytargets.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: the lake and the drop-box live in Data Governance, the only principal allowed to write them in Production (D22, D25), Staging's value is what it does not reach (D20), and the persona allows live in Identity | `output/deploytargets.txt` | [Stage 9](../docs/plan/stages/stage-09-deployment-targets.md)'s evidence, producer and targets side by side. The Production data platform (buckets, CMK, the enforced workgroup), the job role with D13's absence read from its own policies, the package groups with their resource policies (D28 item 6), the LF settings in every account that has any (`DT-5`, `DL-5`'s discipline extended), the write share with links and pending invitations (INT-03), the drop-box contract from both sides (INT-10's role-name contract), Staging's read-only share with no copy of a lake table (decision 3), the escape hatch (windowed trust pinned to the Region, closed at rest, alarmed on every assumption by rules in the state that receives `AssumeRole`), the two persona sets' owed allows read through the delegated admin, the five job settings plus the serverless-inference deny on the `Workloads` OU document (step 3.5's decision 9), and Staging's job role and both accounts' job log groups (4.3, `EXC-10`). Since Stage 19 gave each target a project: Lake Formation's full-table flag off in both (`DT-13`, which a project created later may turn red again), and what the project's role does not reach, read from the resources' side (`DT-14`, `TM-30`): no resource tagged for every project, no estate secret with a DataZone tag, no Access Grants location outside the projects bucket, no Lake Formation grant to every IAM principal on a lake database, and the fence of Stage 19 decision 21 (b) in the project roles' D13 boundary, every bucket of the account named in it but the projects bucket and the services each account's `fence.tf` names denied. Checks `DT-1`–`DT-14`; exits 2 when a check fails |
| [`orchestration.py`](orchestration.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: an application is developed in a Sandbox project and the CI/CD CLI deploys it into Staging's deployment project, then Production's, and the provisioned-MWAA reading spans every account, since the OnDemand Workflows blueprint would create a fee-bearing environment in a member account | `output/orchestration.txt` | [Stage 10](../docs/plan/stages/stage-10-orchestration-promotion.md)'s evidence for MWAA Serverless alone (D7 amended; D41's chain layer above the workflows, each chain's schedule and its state among it, is `OR-9`). Per account: the workflows, each the CLI's in the deployment project (status, `TriggerMode`, a cron of their own, which `OR-1` fails since Stage 10 decision 13, the encryption type, the version count against the 50-version quota), their network (two AZs, no default route in the subnets' route tables), each one's execution role, the project's (its boundary, its trust naming `airflow-serverless`, the policies `<env>/studio/` attaches; a release T role fails), its log group and retention (D28 item 5; `EXC-25`), its failure rule matching its ARN and `awsds-prod-model-approval`, recent runs with their type read per run, no provisioned MWAA environment in any account read, the definitions in the account's projects bucket, the registry's register/approve callers (INT-07's registry half read back as behaviour), and Sandbox's blueprint configurations as context. Checks `OR-1`–`OR-9`; exits 2 when a check fails |
| [`sandbox-orchestration.py`](sandbox-orchestration.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | one profile, `awsds-infra-sandbox-1`: the workflows, the processing jobs, the project role, the project bucket and the trail events of [Stage 6i](../docs/plan/stages/stage-06i-sandbox-orchestration.md) are all in the Sandbox account | `output/sandbox-orchestration.txt`, and every version of each contract workflow's definition under `output/sandbox-orchestration/<workflow>/`, as served and with the account ids replaced by placeholders | Stage 6i's evidence: the exercise's three workflows against their project (role, the private tier with no default route, the project key: `SO-2`), where each definition and `Code` object lives and every version (`SO-3`; `demo-bash-operator`'s probe must carry no `Code`), the latest run read per run with each task's last attempt (`SO-4`; for `demo-bash-operator` the PyPI task must fail and every other task succeed), each `demo-devenv-` processing job against the D13 boundary's job settings, the project's key and tag and the registered house image's digest, a job without the template's network isolation a note since Stage 20 decision 13 (`SO-5`), the log groups the exercise makes (`SO-6`, a missing retention is a note, `EXC-10`'s shape), the `shared/orchestration-demo/` prefixes and their encryption (`SO-7`), and CloudTrail's `CreateProcessingJob`: caller, session and `vpcEndpointId` (`SO-8`). Needs a CLI that knows the workflow's `Code` field (2.37.12 does) |
| [`sandbox-ml.py`](sandbox-ml.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | one profile, `awsds-infra-sandbox-1` by default (the argument names another, `-` CloudShell's ambient identity): the project and its roles, the jobs, the registry, the serving objects, the pipelines, the MLflow App and the Bedrock objects of [Stage 17](../docs/plan/stages/stage-17-sandbox-machine-learning.md) are all in the Sandbox account | `output/sandbox-ml.txt`, and each pipeline's live definition under `output/sandbox-ml/` | Stage 17's evidence. `ML-1` the project roles: the tag `EnableSageMakerMLWorkloadsPermissions`, which every create of `SageMakerStudioProjectRoleMachineLearningPolicy` needs as `true` (absent, the stage stops at 0.1), that policy's live default version against the v45 read 2026-10-17 and its `AddTags` condition, the D13 boundary's five statements with the exercise's four instance types read against its ceiling, and the Tooling stack's `enableNetworkIsolation` (0.8). `ML-2` the MLflow Apps: status, the artifact store under a project's prefix, the project key. `ML-3` every training job against the boundary's four job settings, the ceiling, the project role, key and tag and the image's repository, with CloudTrail's `CreateTrainingJob`, admitted or refused: caller, session and `vpcEndpointId`. `ML-4` the group `ml-demo-xgboost`, its tag, its versions and the key on each version's model data. `ML-5` serving: each endpoint as a note with its status, its age and its hourly and daily price, since 4.1's stays up between sittings and no slice reaches it (decision 6), each transform job is read against the key, prefix and tag, and the `Invocations` and `BytesProcessed` metrics are printed. `ML-6` each pipeline against the project role, the settings (a Processing step's network isolation unread since Stage 20 decision 13) and the steps of `examples/sandbox-ml/pipeline/definition.json`. `ML-7` no HyperPod cluster, no Partner AI app, and step 0.2's four quotas, where a zero fails, each beside AWS's default, an increase request's floor, and its newest increase request with the request's status. `ML-8` the Generative AI menu: the `AmazonBedrock*` roles' boundary, the Lambda functions but Control Tower's own, knowledge bases with their embeddings model and store, collections and vector buckets, and the embeddings model against the repository's SCP. `ML-9` the session's interface endpoints, the `mlflow` group, the S3 gateway's `AllowAwsOwnedServiceBuckets`, the DNS Firewall list and `DE-5` from `output/devenv.txt`. `ML-10` `app-ml` in `app-ml-dev` (step 9.9): its jobs against the settings and the tag, no model `app-ml-score-*` older than a day, the candidate under `app-ml/models/latest/` with its archive's hash against `model.json`, the group `app-ml-dev`'s tag and the version carrying the candidate's hash, and the MLflow run `track` logged. `ML-11` `app-genai` in `app-genai-dev` (step 10.9): its guardrail and the hash its newest version carries against `examples/app-genai/guardrail/definition.json`, the project's inference profile for Nova Lite, the two reports under `app-genai/outbox/`, the deny's state on the role, and an empty `ListEnforcedGuardrailsConfiguration` outside 10.4's sitting. "Not built yet" is a note; exits 2 when a check fails. What it cannot see: the space (0.3), the portal's forms (0.7), and the MLflow data plane's calls and `InvokeEndpoint`, which write no management event |
| [`dlp.py`](dlp.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for `-` runs | the same multi-profile shape: the lake and drop-box live in Data Governance, the derived zone (D19; the SMUS project path since 2026-08-26) in the Interactive accounts, and the GuardDuty feature state is org-wide, where one account silently uncovered is the finding | `output/dlp.txt` | [Stage 11](../docs/plan/stages/stage-11-dlp.md)'s evidence, per account, side by side. Macie's per-account state and its delegation, the LF data cells filters under their name contract, the data-event trails (data-only, validated, scoped by `resources.ARN`, delivering into `awsds-data-logs`), the EventBridge rules, alarms and SNS topics of the exfiltration patterns, the two GuardDuty paid features (`DISABLED` before step 4, `ENABLED` everywhere after; the partial state fails in both directions), and the `DenyCloudTrailKill` Sid owed the moment the first member trail exists, and Bedrock's model invocation logging per account and routed Region, which may exist only where Stage 11 decision 11 puts it (`DP-8`, the Regions read from the Bedrock SCP). Checks `DP-1`–`DP-8`; exits 2 when a check fails. Audit is outside every profile: the job history, the internal analyzer and the org configuration are read in its console or CloudShell (`audit-iam-analyser.sh` covers the analyzer half) |
| [`observability.py`](observability.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user); [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33) for the `-` run in Log Archive | every `awsds-infra-*` profile, or the ones named; multi-profile because retention, alarms and quotas are per-account facts and the `[D]` hosts are Production's, while the organization trail's bucket is Log Archive's, which holds no profile and is read only by `-` in its CloudShell | `output/observability.txt` | [Stage 12](../docs/plan/stages/stage-12-observability-finops.md)'s evidence (step 10), per account, side by side. The log groups and their retention, this project's (the `/awsds/` and `awsds-` namespace, or the `Project` tag) apart from the services' own, whose never-expiring groups are a note, `EXC-10`'s decision (`OB-1`); the organization trail's bucket read off the trail, with its versioning, its Object Lock and a lifecycle that expires nothing sooner than 90 days or the lock's retention (`OB-2`, INV-14, decided only by the `-` run in Log Archive); every alarm's SNS target, resolved as a topic of the same account and Region with a confirmed subscription, a policy that admits CloudWatch and a key CloudWatch can use (`OB-3`); the volumes of the `[D]` hosts that `scripts/tfhygiene/layers.py` lists, against the AWS Backup selections that cover them, with DLM as context (`OB-4`); and step 9.1's quotas against 80 % of their limits, each code's name read back (`OB-5`). `OB-3` and `OB-4` read `note` until steps 2 and 8 wire their first alarm or write their first backup plan, then `fail` per alarm or volume left out; exits 2 when a check fails |
| [`vending.py`](vending.py) | [Infrastructure](../docs/ORGANIZATION.md#infrastructure-user) | `awsds-infra-identity`, each unit's profile and its peers' (`awsds-infra-prod`), all read from `scripts/tfhygiene/backend.py`'s `PROFILES`: a vend writes one half of every peering and zone in the unit's account and the other half, with the proxy's plane, in the hub's, and the tree and the assignments are read in Identity. The arguments name units, which are account folders; none means every unit `backend.py` declares (`SMUS_MEMBERS`, and every `foundation` row of `VPC_CIDRS` inside `SANDBOX_SUPERNET`) | `output/vending.txt` | [Stage 14](../docs/plan/stages/stage-14-sandbox-vending.md)'s instrument: whether a business unit's Sandbox is configured in every place a vend writes, since a vend fails as an account that is 90 % configured. Every expectation is generated from `backend.py`'s tables, read as text. `VN-1` the account is `ACTIVE` in `Interactive`/`Sandboxes` and neither it nor the OU carries a policy of its own, per type the root enables, beyond `FullAWSAccess` and `RCPFullAWSAccess` (D37, INV-11); in a run over every unit, every active account in `Sandboxes` is a declared one. `VN-2` the CIDR is the unit's row, inside the supernet, overlapping no other row, and its VPC carries it under the Name the hub's slices resolve. `VN-3` each `PEERINGS` row is an `active` connection routed from every private table of the unit and back to every private subnet, no other peering exists, and the unit names the hand-built unit's peer slices. `VN-4` the child zone `<env>.awsds.internal` is associated with the unit's VPC and `VPC-Networking` alone with its authorization kept (INT-22), and the unit's VPC resolves the apex and its child zone alone, the apex's authorization kept. `VN-5` the proxy's security group admits the range on TCP/3128 and the allow-list parameter carries an `allowlist` plane for it. **`VN-6` reads the group holding `DataScientistAccess` on the unit**: no other seat in `Sandboxes`, and for a unit's own group no seat anywhere else; the shared `sso-group-data-scientists` is unit 1's principal while one unit is declared, its `Workloads` seats a note, and the same group holding a unit's seat at the second unit a failure (Lesson 50). Exits 2 when a check fails. What it cannot see: Control Tower's enabled controls and enrollment (Management only), the rest of a vend's obligations, which other instruments read, and whether a packet arrives |
| [`cloudshell/management-landing-zone-drift.sh`](cloudshell/management-landing-zone-drift.sh) | [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33), no laptop path | no profile: CloudShell on Management. Takes a profile if one ever exists there | `output/cloudshell/management-landing-zone-drift.txt` | Stage 2 verification (iii): whether the Organizations resource policy of step 5.1 shows up as landing-zone drift. The `driftStatus` flag, the manifest that says what the flag compares, the operation history (an update that ran after the delegation and succeeded is the only positive evidence available without writing), and whether the document is still there and still narrowed to two statements. Sections 2-4 are suppressed outside Management and the run exits 2: from a member account both landing-zone calls succeed and return empty, so an unguarded report would state "the landing zone has never run". Section 5 answers from Identity too, because the delegation grants it. It also answers Stage 6b step 0.5b: section 2's `remediationTypes` is the account auto-enrollment switch, and the report says what each state costs. |
| [`cloudshell/management-quotas.sh`](cloudshell/management-quotas.sh) | [`AWS Control Tower Admin`](../docs/ORGANIZATION.md#aws-control-tower-admin-d33), no laptop path | no profile: CloudShell on Management. Takes a profile if one ever exists there | `output/cloudshell/management-quotas.txt` | Whether the account-cap increase has landed, the number the `Staging` vend is held on: the applied value (not the default), how much of it is spent, and any pending request. Refuses to interpret the number outside Management, where the same quota reads `0.0`. |

A profile is an *(account, permission set)* pair; the user is whoever holds the assignment for that pair
([`docs/ORGANIZATION.md`](../docs/ORGANIZATION.md), "Assignments"). Every `awsds-*` profile resolves to the
**infrastructure user**: the five `awsds-infra-*` through `sso-group-infrastructure` →
`InfrastructureAccess`, and `awsds-policy-canary` through the permanent Account Factory direct assignment
of Control Tower's `AWSAdministratorAccess` (D32). Everything runnable from this laptop is one person and
one login. Everything run with `-` is `AWS Control Tower Admin` in CloudShell: `-` exists for Management,
Log Archive and Audit, the accounts where no persona holds an assignment by design and that standing
identity (D33, D34) is the only way in.

`org-policy-baseline.py` and `org-policies.py` walk the same tree at opposite ends of one change. The
baseline is a preflight, run before writing policy (step 7.0): it prints whole documents, the quota and the
organization's metadata, and answers what already exists that must not be duplicated. `org-policies.py` is
a check, run after every attachment and at every vend: it prints no document bodies, binds to `Sid` because
a managed document's id says nothing about its contents (Lesson 23), resolves inheritance down to each
account, and exits 2 on the statements the SCP battery cannot reach (Lesson 22). Use the first when writing
a policy and the second when verifying one.

All but the `cloudshell/` scripts are Python on the uv project at the repository root, sharing the
[`awslib`](awslib/__init__.py) package beside them. The shebang is `#!/usr/bin/env -S uv run --quiet`: uv
resolves `pyproject.toml`, pins the interpreter to `.python-version` and provides the packages, so nothing
is installed or activated beyond uv. Run any of them from anywhere; each locates the repository root
itself:

```bash
./aws/list-identities.py
```

```bash
./aws/AZs.py
```

```bash
./aws/org-trusted-access-services.py
```

```bash
./aws/org-policy-baseline.py
```

```bash
./aws/account-bpa.py
```

```bash
./aws/bedrock.py
./aws/bedrock-scope.py
./aws/bedrock-usage.py
```

```bash
./aws/org-policies.py
```

```bash
./aws/declarative-ec2.py
```

```bash
./aws/org-delegation.py
```

```bash
./aws/import-ids.py
```

```bash
./aws/tf-backends.py
```

```bash
./aws/networking.py
```

```bash
./aws/egress.py
```

```bash
./aws/vpn.py
./aws/remote-ide.py
```

```bash
./aws/eip-transfer.py
```

```bash
./aws/guardduty.py
```

```bash
./aws/datalake.py
```

```bash
./aws/studio.py
```

```bash
./aws/sandboxlake.py
```

```bash
./aws/warehouse.py
```

```bash
./aws/devenv.py
```

```bash
./aws/supplychain.py
```

```bash
./aws/cicd.py
```

```bash
./aws/deploytargets.py
```

```bash
./aws/orchestration.py
```

```bash
./aws/dlp.py
./aws/observability.py
```

```bash
./aws/sandbox-ml.py
```

```bash
./aws/vending.py
```

`cloudshell/` holds the scripts with no laptop path. `management-quotas.sh` and
`management-landing-zone-drift.sh` answer only from Management, `audit-iam-analyser.sh` only from Audit,
the two accounts that hold no CLI profile by design (D33/D34). They run inside CloudShell, signed in as
`AWS Control Tower Admin` through `AWSAdministratorAccess`. CloudShell has no uv, so they are standalone
shell: no `awslib`, no environment, one self-contained file each. Upload the file (Actions → Upload file)
and run it where it lands:

```bash
bash management-quotas.sh
```

```bash
bash audit-iam-analyser.sh
```

```bash
bash management-landing-zone-drift.sh
```

In a clone they are [`cloudshell/management-quotas.sh`](cloudshell/management-quotas.sh),
[`cloudshell/audit-iam-analyser.sh`](cloudshell/audit-iam-analyser.sh) and
[`cloudshell/management-landing-zone-drift.sh`](cloudshell/management-landing-zone-drift.sh); their
reports land in `aws/output/cloudshell/`. All three refuse to interpret a result from the wrong account:
the calls do not error there, they answer with something meaningless that looks like an answer.

A Python script run in CloudShell needs the whole `aws/` folder: the `-` modes of `account-bpa.py`,
`declarative-ec2.py`, `networking.py`, `egress.py`, `observability.py` and the `org-*` scripts import
`awslib`, so the system `python3` runs them as long as the folder is present (clone the repository, or
upload it zipped and unzip). A single `.py` file alone does not work.

They need a live SSO session. If the run stops with `cannot authenticate`:

```bash
aws sso login --sso-session awsds
```

One login covers every script here, whatever profile each declares. The login authenticates against the
access portal, the `awsds` sso-session, and the cached token is keyed by the session name, not by profile
or account: the profiles these scripts run as (`awsds-infra-*`, `awsds-policy-canary`) declare
`sso_session = awsds`. The persona and ctadmin profile families sit on sessions of their own (the roster is
[`AWS-CLI.md`](AWS-CLI.md), "Signing in") and show up as preflight-failed rows in a multi-profile run until
their session is logged in. The profile matters one step later, when a call trades the token for temporary
credentials of its account's role (`sso_account_id` + `sso_role_name`).
`aws sso login --profile awsds-infra-identity` reaches the same session and is equivalent.
[`login.py`](login.py) wraps that command and nothing else.

## `aws/output/` — the snapshots

Untracked (`.gitignore`), and regenerated, never edited. Deleting the folder loses nothing.

The rules, in the order they matter:

1. **Never copy an account id or an email address out of these files into a tracked file** — the rule the
   `secrets` folder carries ([`CLAUDE.md`](../CLAUDE.md)). A snapshot may be read freely and what it says
   may be used freely; the identifiers stay here.
2. **A snapshot is evidence, not intent.** It records what AWS answered at one instant. Why a resource
   exists belongs in [`docs/plan/decisions/`](../docs/plan/decisions/INDEX.md), what was typed to create it
   belongs in [`docs/log/`](../docs/log/INDEX.md), and neither is derivable from a listing.
3. **Check the timestamp in the header before trusting a line.** If the file predates the work being
   reasoned about, re-run the script.

Before reporting anything in a snapshot as a finding, read [`docs/AWS_STATE.md`](../docs/AWS_STATE.md): it
holds what a snapshot is expected to show (`INV-nn`), the differences already accounted for (`EXC-nn` —
the suspended `Sandbox` account at the root is not ours), and what a later stage will change anyway.
Without it, a real finding stops being distinguishable from the ones already known.

## Finding an answer in `output/list-identities.txt`

The file is sectioned and each block prints the command that produced it. Jump to the section, don't read
the file end to end.

| Question | Section |
|---|---|
| What is the **organization id**, the value `aws:PrincipalOrgID` and `aws:ResourceOrgID` take? | 2.1 — `ORG_ID`; the same value, with the enabled policy types beside it, is section 1 of `org-policy-baseline.txt` |
| What is the management account id? | 2.1 — `MGMT_ID` |
| Which policy types can be attached at all (SCP, RCP, tag, declarative)? | 2.2 — the root's `PolicyTypes`, `ENABLED` or not |
| What does the OU tree look like, and how deep is it? | 2.3 — the indented tree first, then one pair of tables per parent |
| Which OU is an account in? | 2.3 — the account appears under its parent |
| Which accounts exist, and are they `ACTIVE`? | 2.4 |
| What is the Identity Store id, and is there exactly one? | 3.1 and 3.2 — 3.2 is a hard check; the report stops there if it fails |
| Which `sso-group-*` groups exist? | 3.3 |
| Which SSO users exist? | 3.4 |
| Who is in a group? | 3.5 — one table per group |
| Which permission sets exist, and how long is a session? | 4.1 and 4.2 |
| What does a permission set actually grant — managed policies, boundary, inline policy, tags? | 4.3 |
| Who can reach which account, through which permission set? | 5.1 (full triples) and 5.2 (same rows, grouped by account) |
| Did something not answer? | 6 — every failed call, with its error |

Section 6 makes an empty block readable: a listing that returns nothing and a listing that was denied look
identical otherwise (Lesson 13, [`docs/plan/lessons.md`](../docs/plan/lessons.md)). Section 6 empty means
every `(none)` in the file is a real none.

## Finding an answer in `output/AZs.txt`

| Question | Section |
|---|---|
| Which zone ID is `us-west-2a` **in this account**? | 2 — one listing per account, or 3 for all of them at once |
| Do the accounts name the same physical datacenter the same way? | 4 — the verdict, with the differing rows printed if they do not |
| Which accounts were actually measured? | 1 — a `(failed)` row is a profile that did not authenticate |
| Is a zone something other than a plain, available AZ? | 2 — `ZoneType`, `State` and `OptInStatus` are in the per-account listing |

The file can mislead in two ways, both stated inside it. An account with **no profile** on this laptop
does not appear at all — `Staging` today, and every Sandbox until Stage 14 gives it one — so the file
is silent about it rather than reassuring. A **single** measured profile agrees with itself, and the check
reports that as *"nothing was compared"* rather than as a pass (Lesson 13).

What was decided from this measurement is [`docs/plan/architecture.md`](../docs/plan/architecture.md) §4.1
and [`docs/plan/open-questions.md`](../docs/plan/open-questions.md) item 3, not this file (rule 2).

## Finding an answer in `output/org-trusted-access-services.txt`

| Question | Section |
|---|---|
| Which services may act across every account in this organization? | 1 |
| Can Management rename a **member** account — is `account.amazonaws.com` trusted access on? | 1 — the derived line under the table, added for Stage 6b step 0.5a |
| Is the Audit account registered as the Access Analyzer delegated administrator? | 2 — the one row Stage 1b step 8.2 creates |
| Who administers GuardDuty / Security Hub / RAM / Config / Identity Center org-wide? | 3 — one row per enabled principal |
| Did something not answer? | 4 |

Section 3 is where the two registrations stop looking alike. *Trusted access* says a **service** may read
the organization and create its own service-linked roles inside member accounts; *delegated administration*
says an **account** operates that service for the whole organization. The first is the prerequisite for the
second, so a service can appear in section 1 with no row worth reading in section 3, which means it is
administered from Management — the default, not a gap. A third case,
`(no delegated administration for this service)`, is the API rejecting the question; Control Tower is one.

Section 1 is an inventory nobody in this project wrote: most of it is what Control Tower switched on when
the landing zone was installed, and a service there that no stage accounts for is a finding (Lesson 17).
The expected content is `INV-09` in [`docs/AWS_STATE.md`](../docs/AWS_STATE.md).

Both calls answer from the Identity account, measured on this script's first run, 2026-08-12, extending the
read boundary of Stage 1b step 4: a delegated administrator for *any* service may make these Organizations
reads, so the management account is needed to *change* this state and not to read it. If a run is denied,
section 4 says so and the fallback is in the script header.

## Finding an answer in `output/cloudshell/audit-iam-analyser.txt`

| Question | Section |
|---|---|
| Was this run in the account it was meant to be run in? | 1 — read it **first**; every other section is about whatever account answered |
| Which analyzers exist here, and since when? | 2 |
| Is the **zone of trust** the organization, or just this account? | 2 and 5 — the `type` column |
| Is anything suppressing findings? | 3 — archive rules; none is expected |
| What has been found, and in which account? | 4 — `resourceOwnerAccount` names the account the exposed resource is in |
| Did something not answer? | 6 |

This script and `cloudshell/management-quotas.sh` do not run from a profile. The organization analyzer
lives in **Audit** (Stage 1b step 8.2) and no project persona holds an assignment there, which
[`docs/ORGANIZATION.md`](../docs/ORGANIZATION.md) records as permanent; the only identity reaching Audit is
`AWS Control Tower Admin`, which D33/D34 keep in the console. So the run is CloudShell inside Audit, and
section 1 resolves the **account name** through Organizations rather than trusting the operator to be where
they think they are — the check the console wizard did not have on 2026-08-12, when it named the zone of
trust and never the account the analyzer was being created in (Lesson 16).

The file can mislead in two ways, both answered inside it. An empty findings table is not evidence: access
*inside* the organization is not external to an organization zone of trust, and the estate is nearly empty
until Stages 2-3, so section 4 prints a **count** rather than leaving an absent table to be read as a pass.
An `ACCOUNT`-type analyzer sitting in Audit stays `ACTIVE`, reports on one near-empty account and raises
nothing, so the `type` is a checked field and not a column (Lesson 13).

## Finding an answer in `output/org-policy-baseline.txt`

| Question | Section |
|---|---|
| What is the organization id, and is `FeatureSet` `ALL` (which RCPs require)? | 1 — `ORG_ID`, printed as a named variable because it is the value `aws:ResourceOrgID` and `aws:PrincipalOrgID` are compared against, and what `render.py` puts in place of `<ORG_ID>` |
| Which policy types may be attached at all? | 1.2 — the same reading as `list-identities.txt` 2.2, kept here so this file stands alone |
| What is an OU's **id**, its **ARN** (which `enable-control` takes), or its **full path** (which `aws:PrincipalOrgPaths` takes)? | 2 |
| What is already attached to this node, and is it AWS's or ours? | 3 — one block per node, one line per policy type |
| What is **already denied** — what should Stage 1c *not* write again? | 4 — the policy documents themselves, and the carve-outs inside them |
| Is this OU registered with Control Tower, and which controls does it already have? | 5 — **an error means unregistered**, an empty list means registered with nothing elective |
| How many policies still fit on this node, and how large may each be? | 6 |
| Did something not answer? | 7 — and *which* calls failed is the answer to Stage 1c verification (x) |

Sections 4 and 6 change what gets written, and both are read *before* the first `create-policy`. Control
Tower's mandatory controls already deny changes to CloudTrail and to the Config recorder on every
registered OU, with the service-role carve-outs that keep the landing zone able to update itself, so a
hand-written duplicate costs SCP budget and adds a second place to get those carve-outs wrong. That is
Stage 1c verification (iii).

In section 5 an error is the answer: `controltower list-enabled-controls` rejects an unregistered target
instead of returning an empty list, so the empty result and the failure mean different things and the
report keeps them apart.

## Finding an answer in `output/account-bpa.txt`

| Question | Section |
|---|---|
| Does this account have account-level S3 Block Public Access, and are all four flags set? | 3 — the verdict table; 2 for the raw answer |
| Which accounts is nobody measuring? | 4 — **read it before reading section 3 as a pass** |
| Which identity produced each row? | 1 — a `(failed)` row is a profile that did not authenticate, never a compliant one |
| How is it set, and in which order relative to the SCP? | 5 — the command, and the interlock that must not be reversed |

`NoSuchPublicAccessBlockConfiguration` is the "not set" answer, not a failure, and it is what to expect
before Stage 1c step 7.4: it is reported as `NOT SET` in sections 2 and 3 and kept out of the failure
section. **A missing account is not a passing account.** Management, Log Archive and Audit hold no project
persona, so they are read from CloudShell (`./aws/account-bpa.py -`) and recorded by hand; `Staging` and
every Sandbox beyond the first have no profile yet, and `EXC-01` is not ours. An account in neither
section 3 nor section 4 is the hole this snapshot exists to expose.

## Finding an answer in `output/org-delegation.txt`

| Question | Section |
|---|---|
| Has the Organizations **policy** delegation been created at all (Stage 2 step 5.1)? | 2 — and it has **three** states, not two |
| Is "no delegation" being confused with "the read was denied"? | 2 — they are separate states on purpose; only the first is the expected pre-5.1 answer |
| Can the delegated administrator reach a **root-attached** document? | 3 — `DEL-6`, the check that decides how much of Stage 2 exists |
| Does it reach the **nested** OU, or only a named one? | 3 — `DEL-7`; AWS excludes child OUs when a single OU is named, and this tree is depth 2 |
| Which policy types does it admit, and does it wrongly grant `Enable`/`DisablePolicyType`? | 3 — `DEL-8` and `DEL-5` |
| Is the type condition on an operator that **denies every write** — one without `IfExists`? | 3 — `DEL-8`, which reads the operator and not only the values |
| Which documents would a write have to reach, and how many are on the root? | 5 |

Section 4 is the main finding. Organizations *reads* already answer from the Identity account with **no**
policy delegation, measured in Stage 1b step 4 and 1c verification (x), so nothing that merely reads is
evidence here and a script built on `describe-policy` would return OK before *and* after step 5.1
(Lesson 13). This file decides **scope, by reading the document** (Lesson 22). The decisive test is a
*write*, named in Stage 2 step 5.0, and it is a human act on Management.

## Finding an answer in `output/import-ids.txt`

| Question | Section |
|---|---|
| What string does `terraform import` take for this object? | 5 — split by slice: 5a documents, 5b attachments, 5c the permission set, 5d the assignments |
| What are `<ORG_ID>`, `<ORG_PATH_DATA>` and `<ACCOUNT_ID_DATA>` right now? | 1 — and how Terraform is meant to derive each |
| Which policies exist, of which type, and where is each attached? | 2 |
| Which permission sets exist, and which one does Stage 2 actually import? | 3 — only `InfrastructureAccess` is marked `yes`, and that is the design |
| What must **not** be imported? | 4 — Control Tower's policies and sets, and the Account Factory direct assignments, each with the reason |

The address is a suggestion; the id is the measurement. Only the configuration knows whether a resource
is `.baseline` or `.this["awsds-org-scp-baseline"]`, and **an import into a `for_each` resource with the
wrong key does not error** — it leaves an orphan in state and a create in the plan. Import one, run
`plan`, then the rest. A manifest with a failed call in it is incomplete, not wrong, and section 6 says
so: importing from a short list leaves objects unmanaged with an empty plan, which looks like success.

## Finding an answer in `output/tf-backends.txt`

| Question | Section |
|---|---|
| Does this account have a Terraform state bucket, and is it versioned, SSE-KMS, closed, TLS-only, lifecycled? | 2 — the side-by-side table; 3 for the verdict |
| Is there already a bucket under the name the bootstrap slice is about to claim? | 2 — the per-account listing of **every** bucket, below the table |
| Does **Production** carry the second key of Stage 2 step 3.4? | 4 — the alias list; Production is the one account that should show two |
| Which accounts is nobody measuring, and which of those is correct? | 5 — **read it before reading section 3 as a pass** |
| Which identity produced each row? | 1 — a `(failed)` row is a profile that did not authenticate, never a compliant one |

"No state bucket" is the expected answer until Stage 2 steps 2 and 3 have run, so it is reported as a
`note` rather than a failure; it becomes a **regression** once that account has been bootstrapped. Bucket
names are **discovered** by matching `tfstate`, not composed from a convention: the `<env>` token for the
Identity account is not settled in any plan file, and a hardcoded guess would report a correctly-named
bucket as missing.

## Finding an answer in `output/s3-persistence.txt`

| Question | Section |
|---|---|
| What buckets exist at all, in every account this identity reaches? | 2 — nothing is filtered, and the `ORIGIN` column separates `awsds-` from what a console or a landing zone made. The `other` rows are gathered again below the table: **read those first** |
| Is anything encrypted under a key nobody can name? | 3 — `KEY` names an **alias**; `(no alias)` is a bucket whose key no later report can refer to. The account's whole alias list is printed below it |
| Can anything outside the organization reach a bucket? | 4 — five independent doors in one table (BPA, object ownership, the policy, a website, CORS), then **every bucket policy one row per statement**. `OPEN` counts `Allow` + wildcard principal + **no** condition tying the caller to an org, an account, a VPC endpoint or an address |
| What leaves this bucket without touching the network? | 5 — **replication and event notifications**: no VPC endpoint policy, no DNS allow-list and no SCP on a reader is anywhere near either. Destinations are printed in full and **judged by nobody**, because whether one is inside the organization is not derivable from a bucket ARN |
| How much is actually in there? | 6 — CloudWatch's **daily** metric, free and lagging: a bucket filled this morning still reads `-` |
| Is there storage that is not a bucket? | 7 — directory buckets, **S3 Table buckets**, access points (their **own** policy and BPA, so a bucket reading 4/4 in section 4 can still be reachable through one) and multi-region access points. None of them appears in section 2 |
| Which accounts is nobody measuring, and which of those is correct? | 10 — **read it before reading section 9 as a pass** |
| A cell says `DENIED` — is the script broken? | 11's **second** table. No: a refused per-resource read is a permission ceiling being measured, sets no exit code, and is kept apart from section 11's first table, which is the calls that should always work |

This file owns no stage contract. A state bucket without a noncurrent-version lifecycle is
`tf-backends.py`'s `BK-5`; the lake's policy branches are `datalake.py`'s; the **account**-level Block
Public Access flag is `account-bpa.py`'s, reported here in section 7 and checked nowhere. Encoding a step
list in two files is Lesson 14, so where a reading here disagrees with one of those three, **that** file is
the owner.

Two readings it cannot give, both named in section 10. `Log Archive` holds no CLI profile, so the
CloudTrail bucket — and `INV-14`'s Object Lock on it — is **not** measured here and must not be read out
of section 5. Section 4 is the **resource** half of every grant only: reach is the intersection of the
bucket policy, the caller's identity policy, the SCP above it and, for the lake, Lake Formation
(Lesson 28), so nothing here proves anyone *can* read a bucket — only who the bucket itself lets in.

## Finding an answer in `output/networking.txt`

| Question | Section |
|---|---|
| Which VPCs exist here, and which of them did **nobody in this project create**? | 2 — the DEFAULT column, plus `NT-1` in 12: every vended account carries an **Account Factory VPC** (`docs/AWS_STATE.md` §C), which is not the default VPC and not ours |
| Are both DNS attributes on (step 4.1)? | 2; checked as `NT-2` |
| Which **zone ID** is each subnet in — is a peering about to be cross-AZ? | 3, read next to `AZs.txt` |
| Does any route table reach into Staging's range (validation 2), or carry the WireGuard client range (step 6.5)? | 4, decided by `NT-3`/`NT-4` — `NT-3` excludes `local` routes on purpose, so a future Staging VPC does not fail against its own local route |
| What may Stage 5a's bucket policies anchor on (INT-05)? | 5 — the gateway endpoint IDs, and only those; the interface endpoints of `egress.txt` are `[E]` and may anchor nothing (Lesson 3) |
| Are the two peerings there — and only the two? | 6, with both sides printed; `NT-6` holds the D20 half |
| Did the step 4.4 zone handshake complete, and is an authorization still pending (the 4.5 trap)? | 7, decided by `NT-8` |
| Is a flow log missing, or retaining forever? | 8; `NT-7` |
| Did somebody add a NACL rule (2.3), or open an SG to the world? | 9 — the SG listing is informational: from Stage 4 on, exactly one world-open rule is expected (UDP 51820) |
| Is the `[P]` half byte-stable across `make down`/`make up`? | the whole file **except section 11**: run, copy aside, cycle, run, `diff` with 11 cut out (the header carries the `awk`) — only the timestamp may change. Section 11 is `[E]` and moves by design; section 10 is regional and does not move with `egress/` at all |
| Does any private door exist for the SMUS portal's browser surfaces? | 10 — the regional endpoint-service catalog filtered to the SMUS families, each row read against the VPC configuration it fits; `NT-9` holds the 2026-08-24 absence as a baseline, so a door appearing is a red check pointing at the client plane's design (D38, D39), never a silent widening |
| Which doors did this estate open, and what DNS names did they seize? | 11 — one row per `aws_vpc_endpoint` of `vpc-egress/endpoints.tf`, with a `DnsEntries` column: an unlisted subdomain of a seized name is NXDOMAIN for every VPC-resolver client, the tunnelled laptop included. `NT-10` tests it against the portal's public-required names; empty is the expected reading while `egress/` is down, and the check says vacuous rather than passing |
| Which accounts is nobody measuring? | 13 — **Staging above all**, whose "peering list is empty" deliverable is unrunnable until the vend |

## Finding an answer in `output/egress.txt`

| Question | Section |
|---|---|
| Which interface endpoints are up, in how many AZs (D9), with private DNS (8.5)? | 2; `EG-2`/`EG-3` |
| Is a NAT running, and which elastic addresses exist? | 3 |
| Does every endpoint policy name the organization (9.1), and does the S3 gateway policy carry the AWS-owned-bucket allow (9.3)? | 4; `EG-1`/`EG-4` — **presence, never sufficiency**: only the stage's no-NAT `dnf` probe shows the allow-list is complete. Account Factory endpoints are notes, not step 9 failures |
| Does each account's endpoint set match step 8's per-role list? | 5 — the matrix, read against the stage file rather than a copy here |
| What is the burn right now — did I forget `make down`? | 6 — the D12 instrument. Zero everywhere is D11 working, not an absent reading |
| What is the Studio endpoint's real service name (verification (i)), does CodeArtifact exist here (8.4), and which services can carry a policy at all? | 7 |
| Which accounts is nobody measuring? | 9 — Staging's list (8.3) is unmeasurable until the vend |

`networking.py` and `egress.py` split one stage the way the stage itself does, and the split is a cadence.
`foundation/` is `[P]` and never destroyed, so `networking.py` is run at each vend, after each Stage 3
pass, and on **both sides of a lifecycle cycle** — the diff of two runs is the stability deliverable.
`egress/` is `[E]` and dies with the session, so `egress.py` is run at the session's two ends: after
`make up` (is the set right) and after `make down` (is anything still burning, the question D12's declined
budget alerts left unasked). Both are **control-plane readings**: the stage's behavioural proofs — `dnf`
through the endpoint, `NXDOMAIN` from Staging, the probe reaching GitLab's port — belong to the stage's
throwaway probe instances, and no describe call substitutes for them (Lesson 20).

Both are readings of [`docs/NETWORK.md`](../docs/NETWORK.md), the network as built: the address plan, every
element holding an internal address, the routes, both egress paths, the VPN, DNS and its firewall, the
security groups. Read it when the question is *what is this supposed to look like*; run these two when the
question is *what does AWS report today*. A `[P]` fact that moves is re-measured here and then written
there.

## Finding an answer in `output/vpn.txt`

| Question | Section |
|---|---|
| Is the WireGuard host there, what type, and is it running or stopped ([D])? | 2 — `stopped` between sessions is D11 working, not an outage |
| What is the **Elastic IP** every client `.conf` pins as its `Endpoint`? | 3 — printed as `WG_EIP=`; also whether it is associated with the host |
| Is anything world-open besides the home's UDP/51820 — in **any** account, port 22 included? | 3, decided by `VP-3` (every `awsds-infra-*` account since 6c 6.5) |
| Is the handshake log shipping, and does the health alarm exist (step 7)? | 4 |
| Does any permission set test the caller's network — `aws:SourceIp`, `aws:SourceVpc` or `aws:SourceVpce` — in its inline policy? | 5, decided by `VP-7` — any hit fails (D39) |

`vpn.txt` ends at section 7 and reads nothing GuardDuty; those questions are in `output/guardduty.txt`.

## Finding an answer in `output/guardduty.txt`

| Question | Section |
|---|---|
| Is the delegated administrator registered, and is it Audit? | 2, decided by `GD-1` — the registration line is printed below the table |
| Is GuardDuty enabled in every measured account? | 2, decided by `GD-2` — up to 24 h of auto-enable propagation is the one excused window |
| Is every optional protection plan off — S3/Malware Protection included? | 2, decided by `GD-3`; red between Stage 15 steps 1 and 3 is the stage in progress, the same red a week later is drift |
| Which accounts is nobody measuring? | 3 — GuardDuty's org configuration in Audit above all, then Management's own detector |

## Finding an answer in `output/datalake.txt`

| Question | Section |
|---|---|
| Do the lake buckets exist with versioning, SSE-KMS and Bucket Keys? | 2, decided by `DL-1` |
| Does each bucket policy carry the three step 1.3 branches and the two guards? | 2 — the `BRANCHES` column; `DL-2` (presence, never sufficiency) |
| Did an apply reset `CROSS_ACCOUNT_VERSION`/`SET_CONTEXT` — the silent INT-11 failure? | 6 and 7, decided by **`DL-5`**, per account — read it after *every* apply that touches a `DataLakeSettings`, in whichever account that is. Both consumers were measured carrying `4/TRUE` of their own, so the hazard is symmetric and the values written into `parameters` come from *that* account's reading |
| Are the IAM-fallback defaults still granting `IAMAllowedPrincipals` (step 5.2)? | 6 and 7, decided by `DL-6` **per account**. In Data Governance the check is guarded on databases existing; in a consumer it is not, because the defaults act at *creation* time and the first local object is the resource link, so the reading is only actionable *before* it |
| Does the maintenance role exist under its exact contracted name, trusting only Glue? | 5, decided by `DL-4` |
| Is a crawler scheduled, or pointed at an Iceberg table — both forbidden (D27)? | 4, decided by `DL-3` |
| Did the shares arrive as resource links, with **no pending RAM invitation**? | 7 and 4, decided by `DL-7` — a `PENDING` row is INT-11's fallback tax. Section 7's tables are read together: a share this side owns that no consumer *holds* is the silent failure; a share both sides show with an empty consumer catalog is normal, because AWS needs a **data lake administrator in the consumer account** before a shared resource is visible there — the admin count is the third table, and a zero explains the emptiness by itself |
| Is the consumer workgroup actually enforcing its result location and scan limit (D19)? | 8, decided by `DL-8` |
| Is the removed derived zone staying removed, and is the VPN home still EFS-free beyond a Studio domain's own home? | 9 and 10, decided by `DL-9`/`DL-10`, both absence checks |
| Is Security Hub on everywhere, with FSBP? | 11, decided by `DL-11` |
| Does the persona hold the **identity** half of the drop-box write, or only the bucket policy? | 12, decided by `DL-12`. It reads the **provisioned role** in each consumer, not the permission set: a set lives in Identity and *becomes* a role in every account it reaches. `DL-2` is the other half, and neither answers alone |
| Which S3 locations does Lake Formation govern in a consumer account, and who registered them? | 6, decided by `DL-14`: a note per SMUS project `dev/` scope under its own project role, a fail for anything else |
| Which accounts is nobody measuring? | 13 — Staging is absent by design (D20), Production joins at Stage 9 |

## Finding an answer in `output/studio.txt`

| Question | Section |
|---|---|
| Does the unified domain exist — exactly one, V2, **in Data Governance**? | 2, decided by `US-1` |
| Is a domain **owned** by any account but Data Governance — INT-12's fallback by accident, or the 1c root deny not holding? (a shared-in row is step 1.3 working — the owner is read from the ARN, never from who is asking) | 2, decided by `US-2` |
| Is anything **SageMaker-shaped** running in Data Governance — the registry/runtime split (step 0's second preflight)? | 4, decided by `US-2` |
| Which blueprints are configured — is any **Redshift-backed**, and is any **outside decision 5's category 1**? | 3, decided by `US-3`, read per account and split in sign: **zero** configurations in the domain account is the pass (one there is the finding, D22 puts no compute there), while in each member account two questions apply with two different messages: the Redshift family (`RedshiftServerless`, and `LakehouseCatalog` — RMS-backed, decision 4) reopens D26/D12, and anything else off the allow-list amends Stage 6 decision 5. The categories are [`docs/SMUS.md`](../docs/SMUS.md) |
| Does the `experimentation` project profile exist, and no profile the script does not contract (the model governance profile is Stage 17 decision 13's; `engineering`'s return is a failure)? | 3, decided by `US-4` |
| Is every Interactive SageMaker AI domain **VpcOnly**, with idle shutdown ENABLED? | 4, decided by `US-5`/`US-7` |
| Does any deployment target carry a domain (D28)? | 4, decided by `US-6` |
| Do the blueprint-provisioned project roles carry the **D13 boundary** (INT-15's presence half)? | 6, decided by `US-8` — survival is a `diff` of two runs either side of a reconciliation |
| Do all six persona sets carry the step 3 deny Sids together? | 7, decided by `US-9` |
| Is an app still running — did `make down` leave a burn? | 5, `US-10` — the same reading `scripts/down-studio-apps.py` makes per env |
| Does each deployment target hold one project, with its environments `ACTIVE`, and which subscription targets do they carry? | 3, decided by `US-11` |
| Does a role's trust name its account's root or any principal, where a project role could assume it? | 6, decided by `US-12` |
| Does each blueprint domain pin the house image's version the profile pins, does the profile pin the newest `CREATED` one, and does each project of `experimentation` hold such a domain (6d decision 16 (a), `INV-23`)? | 4, decided by `US-13`; the three `Tooling` domains `EXC-26` keeps are notes |
| Does each blueprint configuration hold the one grant `sagemaker-prereqs` declares, and none added on a blueprint's *Authorization* tab (`INV-24`)? | 3, decided by `US-14`; the `GRANTS` column |
| What image registrations exist (INT-17's mechanical half)? | 5 |
| Which accounts is nobody measuring? | 9 — Staging until the vend; every Sandbox beyond unit 1 until Stage 14 |

## Finding an answer in `output/sandboxlake.txt`

| Question | Section |
|---|---|
| Does the lake bucket exist with the Stage 16 shape — and is nothing expiring current objects? | 2, decided by `SL-1` |
| Does the access role's trust admit only the Access Grants service plus enumerated project roles? | 3, decided by `SL-2` |
| Is the bucket registered as an Access Grants location, vending the access role? | 4, decided by `SL-3` |
| Does every grant on the bucket classify by shape, and is any grantee a dead project's role (runbook §R owed)? The authorized-or-not half is a human diff against `AWS_STATE.md` | 4 (the classified table), decided by `SL-4` |
| Does the persona still hold NO direct allow on the bucket (vended-only), inline and attached documents both? | 5 (the roster) and 6, decided by `SL-5` — wildcard coverage surfaces as a note |
| Which project roles exist right now (the orphan reading's roster)? | 5 |

## Finding an answer in `output/supplychain.txt`

| Question | Section |
|---|---|
| Is the GitLab host there, what type, and is it running or stopped ([D])? | 2 — `stopped` between sessions is D11 working, not an outage |
| Is a runner still up — did `make down` leave a burn? | 2, `SC-10` — absent between sessions is the design |
| Did port 22 or any world-open rule reach the host's SGs? | 2, decided by `SC-2` |
| Do the `[P]` anchors exist — the versioned backup bucket, the `gitlab-secrets` container? | 3, decided by `SC-3` — **metadata only; this file never reads a secret value** |
| Was the newest backup made by the release a rebuild installs (`gitlab_ce_version`)? | 3, decided by `SC-13` — a difference is a restore that stops at `gitlab-backup restore` |
| How many days of runway do the published leaves have? | 4, decided by `SC-8` |
| Is the CA root published at its one source (INT-19, Lesson 14)? | 4, decided by `SC-9` |
| Does every GitLab component's env block tell the contracted proxy, and carry the bypass list the code holds? | 4, decided by `SC-11` — the S3 object the host loads, readable with GitLab down; the running host is as old as its last `awsds-gitlab-refresh` |
| Do the runners' bootstraps tell the proxy to every layer and the six job variables? | 4, decided by `SC-11` while a runner exists — a note between sessions |
| Do `gitlab.awsds.internal` and `*.awsds-pages.internal` resolve to records at all? | 4 |
| Are the two required repositories tag-**immutable** — the Stage 8 premise? | 5, decided by `SC-4` |
| Is a pull-through cache repository immutable (the documented trap)? | 5, decided by `SC-5` |
| Is scanning BASIC (decision 2's free path) or ENHANCED (the Stage 11 upgrade)? | 5 — reported, not judged |
| Does CodeArtifact hold the domain, `pypi` + `crates`, and a domain policy? | 6, decided by `SC-6` |
| Does the cross-account read answer from every consumer, or did the D35 map miss one? | 7, decided by `SC-7` — a deny after the registry exists fails |
| Which accounts is nobody measuring? | 9 — Staging is deliberately **not** in the consumer map (INT-07 is the pipeline's path) |

## Finding an answer in `output/cicd.txt`

| Question | Section |
|---|---|
| Is a deploy runner up — did `make down` leave a burn? | 2 — absent between sessions is the design; IMDSv2 and the instance profile are checked by `CI-1` |
| May the runner's role assume anything beyond the enumerated `awsds-deploy-*` list? | 2, decided by `CI-4` — a `*`, a wildcard account or a foreign ARN fails |
| Do the four deploy roles exist, each with a **permissions boundary**? | 3, decided by `CI-2` — Staging's row appears only after the vend |
| Does every trust policy admit **only the deploy runner**, only `sts:AssumeRole`? | 3, decided by `CI-3` (INT-08/INT-18's contract) |
| Are the `*deploy-misuse*` alarm rules present and ENABLED (step 4.6)? | 4, decided by `CI-7` |
| Can Sandbox (step 2.4) and Staging (3.0, INT-07) read the application repository? | 5, decided by `CI-5` — which accounts the policy names, and a real read from each |
| Is the same dev-env base image registered in every Interactive account (D17)? | 6, decided by `CI-6` — one lagging row is a 1.6 registration that failed quietly |
| Who assumed a deploy role, and was it ever not the runner (INT-08)? | 7, decided by `CI-8` — the after-the-fact twin of 4.6's alarm |
| Does the test runner give a job any AWS identity (decision 11)? | 2, decided by `CI-9` — its metadata hop limit must read 1, its role nothing beyond its boot reads |
| Did a registration survive a blueprint reconciliation (INT-17)? | a **diff of two runs** — one run cannot answer it |
| Which accounts is nobody measuring? | 9 — Staging until the vend; every Sandbox beyond unit 1 until Stage 14 |

## Finding an answer in `output/deploytargets.txt`

| Question | Section |
|---|---|
| Do the two buckets carry the perimeter branches, and do results expire? | 2, decided by `DT-1` |
| Is the workgroup actually enforcing its result location and scan limit (D19)? | 2, decided by `DT-2` |
| Does every `awsds-prod-model-*` group carry its resource policy (D28 item 6)? | 3, decided by `DT-3` |
| Does a job role reach a lake bucket through plain S3 — D13's absence in Production, D20's in Staging, read from each role's own policies? | 3 and 7, decided by `DT-4` |
| Are the six job log groups declared with a retention wherever a job role stands (`EXC-10`), each under the account data key once `data/` stands? | 3, decided by `DT-12` |
| Did an apply reset the LF `Parameters` anywhere — the silent INT-11 failure, in any account? | 4, decided by **`DT-5`** — read it after *every* `DataLakeSettings` apply |
| Did the write share arrive, with **no pending RAM invitation** (INT-03, INT-11's tax)? | 5, decided by `DT-6` |
| Do the drop-box statement **and** its key name exactly `awsds-prod-job-exec` (the Stage 5a contract, INT-10)? | 6, decided by `DT-7` |
| Does Staging read the lake through `DESCRIBE` and `SELECT` alone, through links that resolve into Data Governance (decision 3)? | 7, decided by `DT-8` |
| Does any Staging table copy a lake table, by its name, outside an application's product database, whose namesake is noted (Stage 19 decision 22 (a))? A catalog not read is a note, never a pass | 7, decided by `DT-8` |
| Is the escape hatch closed at rest, capped at 1 h, alarmed on **every** assumption? | 8, decided by `DT-9` |
| Did the persona sets gain their owed allows — and the Staging set **nothing** (Lesson 22)? | 9, decided by `DT-10` |
| Does the `Workloads` OU document carry the five job settings and the serverless-inference deny, and is it attached? | 10, decided by `DT-11` |
| Is Lake Formation's full-table external access off in both targets (`TM-26`)? | 4 and 11, decided by `DT-13` |
| Does anything in a target wear a tag AWS's project-role policies select on, or does the Access Grants instance or Lake Formation open a hub resource to a project role (`TM-30`)? | 11, decided by `DT-14` |
| Does the project roles' boundary carry the fence, is a bucket of the account outside it, and does it deny the services the account fences, the warehouse's doors among them? | 11, decided by `DT-14` |
| Which accounts is nobody measuring? | 13 — Staging until the vend; Development appears only as a principal in the group policies |

## Finding an answer in `output/observability.txt`

| Question | Section |
|---|---|
| Does every log group this project creates carry a retention, and which? | 2, decided by `OB-1`; the `OWNER` and `BY` columns say why a group counts as the project's |
| Which never-expiring groups are the services' own, and how much do they store? | 2, a note of `OB-1`: no slice declares them, and `EXC-10` records the decision Sandbox's wait on |
| Which bucket does the organization trail deliver to, and which account holds it? | 3, the `BUCKET` and `OWNER` columns, read off `aws-controltower-BaselineCloudTrail` |
| Does the trail's bucket expire a version sooner than 90 days or the lock's retention (`INV-14`)? | 3, decided by `OB-2` in the `-` run in Log Archive's CloudShell; a laptop run notes where the bucket lives |
| Does an alarm notify nobody, or a topic that cannot deliver? | 4, decided by `OB-3`: a `note` until some alarm carries an SNS action, then a `fail` per alarm left out |
| Why does a topic not resolve: its subscription, its policy or its key? | 4, the topic table's `VERDICT` column; the policies are read as shapes, not evaluated |
| Is every volume of the `[D]` hosts in an AWS Backup selection, and what does DLM snapshot today? | 5, decided by `OB-4`: a `note` while the hosts' account holds no backup plan |
| Is a quota of step 9.1 at 80 % of its limit or above? | 6, decided by `OB-5`; with the environment down the counts say little |
| Does each quota code name the quota it stands for (Lesson 38)? | 6, the `QUOTA NAME` column; a code whose name does not match is a note of `OB-5`, never a limit |
| What does a pass here not prove? | 7 |
| Which calls failed, and which checks did they leave unread? | 9 |

## Finding an answer in `output/orchestration.txt`

| Question | Section |
|---|---|
| Do the workflows exist in each account, and do they rest `READY`? | 2, decided by `OR-1` — an absent workflow is a note before pass 2 |
| Does any workflow carry a cron of its own, which decision 13 refuses? | 2, decided by `OR-1`; the schedule and its pause are the chain's (6, decided by `OR-9`) |
| Is each workflow's `NetworkConfiguration` set, in two AZs, with no default route? | 3, decided by `OR-3` (step 1.2's private shape) |
| Do the per-workflow roles carry a boundary, `airflow-serverless` trust alone and **no lake reach**? | 4, decided by `OR-3` |
| Does every workflow log to a **named** group with retention — and did an auto-created `/aws/mwaa-serverless/` group appear? | 5, decided by `OR-2` (D28 item 5) |
| Are the `*-failed` rules and `awsds-prod-model-approval` present and ENABLED? | 6, decided by `OR-4` |
| Which type did each run read, `ON_DEMAND` for a run a chain's machine starts, a scheduled one included (read 2026-10-25)? | 7 — reported, the type read per run because `list-workflow-runs` returns it null; the unattended proof is the machine's execution the schedule started, read in CloudTrail (verification xxiv), the stage's own |
| Is a provisioned MWAA environment burning anywhere (0.29 USD/h each)? | 8, decided by `OR-6` — an account whose listing did not answer is a note, never a pass |
| Did the service-linked role appear at the first `CreateWorkflow` in each account (Lesson 17, steps 0.3/1.6)? | 9 — reported both ways, absent is the pre-stage baseline |
| Is each account's definition under `workflows/` in its own outputs bucket, `awsds-prod-outputs` or `awsds-staging-outputs`, with the S3 `VersionId` pinned (decisions 1, 6 and 17)? | 9, decided by `OR-5` |
| How many workflow versions exist against the 50-version quota (risk 4)? | 2, decided by `OR-7` |
| In each target, was each registry version proposed `PendingManualApproval` by a project role, and each approval the target's deploy role's, `awsds-deploy-staging` or `awsds-deploy-prod` (Stage 17 decision 16 (b) read as behaviour)? | 10, decided by `OR-8` |
| Does any Sandbox carry a `Workflows` blueprint configuration? | 11 — context; `./aws/studio.py` `US-3` is the check |
| Which accounts is nobody measuring? | 13 — Sandbox's portal-authored workflows, the Sandboxes beyond unit 1, GitLab's objects |

## Finding an answer in `output/sandbox-ml.txt`

| Question | Section |
|---|---|
| Does the project role carry `EnableSageMakerMLWorkloadsPermissions` as `true` (step 0.1)? | 2, decided by `ML-1`; absent, the stage stops and takes decision 9 |
| Has AWS moved the ML policy past v45, and does its `AddTags` still refuse the `AmazonDataZone*` keys? | 2, a note of `ML-1` either way; verification viii is the stage's |
| Does the D13 boundary carry its five statements, and which of the exercise's instance types are on its ceiling? | 2, decided by `ML-1` |
| Does the Tooling environment ask for network isolation (step 0.8)? | 2, a note of `ML-1` |
| Is the MLflow App's artifact store under the project's prefix, under the project key (verification iv)? | 3, decided by `ML-2` |
| Did every training job carry the four settings and the project's role, key and tag? | 4, decided by `ML-3` |
| Was a negative refused or admitted, by whom, and through which door? | 11, `ML-3`: the trail's `CreateTrainingJob` with its `errorCode` or its `vpcEndpointId` |
| Does `ml-demo-xgboost` carry the project tag, and is each version's model data under the project key? | 5, decided by `ML-4` |
| Which endpoint stands, since when, and what does it bill? | 6, a note of `ML-5` per endpoint: status, age, instance type and count, USD an hour and a day |
| Did a transform job write under the project's key, prefix and tag? | 6, decided by `ML-5` |
| How much did an endpoint or the `mlflow` endpoint carry (verifications vi and xv)? | 6 and 10, the `Invocations` and `BytesProcessed` metrics: a metric with no traffic in the window is absent, not zero |
| Does the live pipeline keep the committed source's steps, the project role and the four settings? | 7, decided by `ML-6`; the live definitions are under `output/sandbox-ml/`, and `pipeline.py compare` in the space is the full comparison (verification xvi) |
| Did anything create a HyperPod cluster or a Partner AI app? | 8, decided by `ML-7` |
| Is a quota the exercise needs at zero (verification xxi)? | 8, decided by `ML-7` |
| Was an increase requested for a zero quota, and where does the request stand? | 8, the `LATEST REQUEST` column and `ML-7`'s detail: the newest request per quota code, its desired value, date and status |
| Do the `AmazonBedrock*` roles carry a boundary, and which model and store back the knowledge base? | 9, `ML-8` |
| Does the repository's SCP admit the embeddings model (decision 11)? | 9, a note of `ML-8`; `./aws/org-policy-baseline.py` prints the attached document |
| Are the session's endpoints up, the `mlflow` group among them, and does the S3 gateway admit AWS's two buckets (verification iii)? | 10, decided by `ML-9` |
| Does the DNS Firewall list resolve the MLflow data plane's names (verification vi)? | 10, `ML-9`: a note until the names are known |
| Does the image the registry holds carry the account's proxy list? | 10, `DE-5` read from `output/devenv.txt`; run `./aws/devenv.py` first |
| Did `app-ml`'s jobs carry the settings and `app-ml-dev`'s tag, and does a scoring run leave a model behind? | 12, decided by `ML-10` |
| Does the candidate's archive match `model.json`, and which version of `app-ml-dev` carries its hash? | 12, decided by `ML-10`; a dev version's approval status is a note |
| Did `track` log the candidate's evaluation in `app-ml-dev`'s MLflow App? | 12, a note of `ML-10`: the run layout is MLflow's, unmeasured |
| Does `app-genai`'s guardrail carry the checkout's definition hash, and what did its reports read? | 13, decided by `ML-11` |
| Which application inference profile does 10.4's `DEV_MODEL_ID` name? | 13, `ML-11`: none until the project's first Nova Lite call |
| Is the guardrail deny on `app-genai-dev`'s role, and is the account-level configuration empty between sittings? | 13, `ML-11` |
| Which calls failed, and which checks did they leave unread? | 15 |

## Finding an answer in `output/vending.txt`

| Question | Section |
|---|---|
| Which units were measured, and which `backend.py` list declares each? | 1 |
| Is the unit's account `ACTIVE` in `Sandboxes`, and does it or the OU carry a policy of its own? | 2, decided by `VN-1` |
| Is every active account in `Sandboxes` a declared unit? | 2, decided by `VN-1` in a run over every unit; a run naming a subset reads a note |
| Is the unit's CIDR its own row, inside the supernet and overlapping no other, and does its VPC carry it under the Name the hub resolves? | 3, decided by `VN-2` |
| Is each of the unit's `PEERINGS` rows an active connection, routed from every private table and back to every private subnet? | 4, decided by `VN-3` |
| Does the unit hold a peering the matrix lacks, or lack a peer slice the hand-built unit has? | 4, decided by `VN-3` |
| Is the child zone associated with the unit's VPC and `VPC-Networking` alone, with both authorizations kept? | 5, decided by `VN-4` |
| Does the unit's VPC resolve the apex, where `gitlab.awsds.internal` lives, and no zone it is kept out of? | 5, decided by `VN-4` |
| Does the proxy admit the unit's range, on its security group and in an allow-list plane? | 6, decided by `VN-5`; a plane with no name on it is a note |
| Which group holds `DataScientistAccess` on the unit, and which other seats does it hold? | 7, decided by `VN-6` |
| What does a pass here not prove? | 8 |
| Which calls failed? | 10 |

## `sandbox-ml.py`, written for Stage 17

`sandbox-ml.py` was written 2026-10-17 from the [Stage
17](../docs/plan/stages/stage-17-sandbox-machine-learning.md) roteiro, in a cloud session with no AWS
credentials, before the stage runs: its first run, step 0.1's before, is the laptop's. Until the stage
runs, every absent object reads as a `note`; a partial build fails loudly. Its contracts: the project
role's prefix (`datazone_usr_role_`), the managed policy and the version read 2026-10-17
(`SageMakerStudioProjectRoleMachineLearningPolicy` v45, whose create, tag and MLflow statements are
v44's), the group `ml-demo-xgboost`, the prefix
`shared/ml-demo/`, the exercise's four instance types and the ceiling negative `ml.m5.2xlarge`, step
0.2's quotas by name, the S3 gateway endpoint `awsds-sandbox-s3-gateway` and its
`AllowAwsOwnedServiceBuckets`, the pipeline's source `examples/sandbox-ml/pipeline/definition.json`, and
the embeddings model `amazon.titan-embed-text-v2:0`, whose admission it reads from this repository's SCP
document through `awslib/bedrockscope.py`. Its parsing and its verdicts were exercised that day against a
fabricated `aws` executable. Its first answers from AWS came on the laptop the same evening, with the
session down: every call returned, and `ML-7` failed on three quotas at zero; its second run, on
2026-10-18, passed every check with them at 20, 8 and 8 ([the Stage 17
log](../docs/log/log-stage-17-sandbox-machine-learning.md)). Three of its checks are halves: `ML-3` reads
the jobs that exist and the trail's events, so a refusal that never reached CloudTrail is invisible to
it; `ML-6` compares the steps' names, types and job settings, while `pipeline.py compare` compares the
whole definition; and `ML-8` reads the SCP as this repository declares it, while
`./aws/org-policy-baseline.py` prints the attached document.

`ML-10` and `ML-11` were added 2026-11-20 from steps 9.9 and 10.9, with nothing up. Their contracts: the
projects `app-ml-dev` and `app-genai-dev` by id, the model prefix `app-ml-score-` and a day's age, the
group `app-ml-dev`, the suffix `/artifacts/evaluation.json` of an MLflow run's key, the guardrail
`app-genai-<project id>` against `examples/app-genai/guardrail/definition.json`, and the model
`amazon.nova-lite-v1:0`. Their first run, at 21:04 UTC that day, returned every call: two passes and nine
notes for the objects 9.6 and 10.4 create. One half: `ML-10` finds the MLflow run by its key's suffix in
the artifact store, a layout that is MLflow's and unmeasured.

## `sandboxlake.py`, written for Stage 16

`sandboxlake.py` was written 2026-08-26, at the stage's creation. Until the stage runs, the bucket and role
rows read `note`; the Access Grants sections read whatever the SMUS-born instance already holds, the
baseline its pass 0 records. Its contracts: the bucket name (`awsds-sandbox-lake`), the access role
(`awsds-sandbox-lake-access`), the key alias (`alias/awsds-sandbox-data`, decision 1's recommendation, so a
different key fails rather than passing silently) and the two grantee classes (`AWSReservedSSO_*`,
`datazone_usr_role_*`). Two of its checks are halves: `SL-1`'s policy reading is presence, never
sufficiency, and the behavioural proofs — the in-project read/write through the S3 connection, the
`s3-read-write` vend, the two refusals — are the stage's own (Lesson 20).

## `vending.py`, written for Stage 14

`vending.py` was written 2026-10-18 from [Stage 14](../docs/plan/stages/stage-14-sandbox-vending.md)'s
mechanical half, against the hand-built unit, while the stage is blocked on the account quota. Every
object it reads is `[P]`, so its first run, with the environment down, was complete: `sandbox` read as
nine passes and one note, every verdict the one the stage predicts
([the log](../docs/log/log-stage-14-sandbox-vending.md)). Two controls stand beside that run. The same
day `./aws/vending.py staging` read Staging, which is no unit, as four failures (`VN-1`, `VN-2`, `VN-3`'s
peer slices, `VN-6`) while its hub peering, zone and plane passed; and every judge's failure branch was
exercised against fabricated readings under Python 3.14 and 3.9. Its contracts: `backend.py`'s tables,
read as text so `aws/` still imports nothing from `scripts/`; the hand-built unit `sandbox` as the
reference for peer slices; the OUs `Interactive`, `Sandboxes` and `Workloads`; the zones
`awsds.internal` and `<env>.awsds.internal`; the parameter `/datascience/<env>/proxy/allowlist` and the
group `awsds-<env>-proxy` that `proxy.py` reads, with the hub's env token; `DataScientistAccess`,
`sso-group-data-scientists` and the prefix `sso-group-data-scientists-`. `VN-6` rests on
`ListAccountAssignmentsForPrincipal`, which its API reference reserves to the management account and
which answered from the delegated administrator (2026-10-18). Two of its checks are halves: `VN-5` reads
the parameter, while whether the host serves it is `proxy.py --on-host` (`PX-3`); `VN-1` reads the
attachments, while the controls enabled on `Sandboxes` answer only from Management.

## `observability.py`, written for Stage 12

`observability.py` was written 2026-10-17 from [Stage
12](../docs/plan/stages/stage-12-observability-finops.md)'s step 10, in a cloud session with no AWS
credentials, before the stage runs. Its first runs, on 2026-10-18
([the log](../docs/log/log-stage-12-observability-finops.md)), were the `-` run in Log Archive's
CloudShell, which passed `OB-2` with the bucket as `INV-14` records it, and the laptop's over the five
profiles with the environment down, every verdict the one predicted; no call failed. Steps 2 and 8
are not built, so `OB-3` reads `note` until some alarm measured carries
an SNS action and `OB-4` until the `[D]` hosts' account holds a backup plan; from then on an alarm that
notifies nobody, or a volume no plan covers, fails (Lesson 50). Its contracts: the project's namespace
(`/awsds/`, `awsds-`) and the `Project` tag every slice's `default_tags` stamps; the trail
`aws-controltower-BaselineCloudTrail`, whose `S3BucketName` names the bucket, and step 3.2's 90-day floor;
the `[D]` rows of `scripts/tfhygiene/layers.py`, with `DORMANT_HOST_NAMES`, and `ENV_TOKENS` and
`PROFILES` from `backend.py`, all read as text so `aws/` still imports nothing from `scripts/`; the quota
codes `L-0263D0A3`, `L-29B6F2EB` and `L-1B52E74A`, each name read back; and the SageMaker usage quotas by
their names (`<type> for endpoint usage`). Its parsing and its verdicts were exercised that day against a
fabricated `aws` executable, under Python 3.13 and under 3.9, CloudShell's. It reads past step 10's wording
in three places: `OB-2` also holds the lifecycle to the lock's own retention, `OB-3` reads a topic's
subscription, policy and key rather than its existence, and `OB-5` adds the gateway endpoints' Regional
quota beside 9.1's per-VPC one. Two of its checks are halves: `OB-3` reads the topic and key policies as
shapes, so a `Deny` or a narrower condition elsewhere is not seen, and the delivery itself is step 2.4's;
`OB-4` matches a backup selection with `*` as its only wildcard, takes a plan an Organizations backup
policy made (id `orgs/`) on its selection alone, since Management's opt-in governs it and no profile reads
that, and leaves whether a plan restores to step 8.4.

## `orchestration.py`, written for Stage 10

`orchestration.py` was written 2026-08-16, from the
[Stage 10](../docs/plan/stages/stage-10-orchestration-promotion.md) roteiro, before the stage runs, and its
rules were rewritten on 2026-11-16 for [Stage 19](../docs/plan/stages/stage-19-smus-native-data-product.md)'s
cut-over, when the CI/CD CLI's workflows replaced release T's. It reads MWAA Serverless in Staging and
Production, and D41's chain layer above the workflows is `OR-9`. Its contracts: every workflow of a target
named `<application>_<project>_<workflow>` for the account's deployment project (`deploy-staging`,
`deploy-production`) and carrying no cron (Stage 10 decision 13); its execution role the project's,
`datazone_usr_role_<project id>_<environment id>`, under `awsds-<env>-project-boundary` with the policies
`<env>/studio/` attaches; its log group the service's, `/aws/mwaa-serverless/<domain id>-<project
id>/<workflow>`, with a retention; its definition under `<domain id>/<project id>/shared/` in
`awsds-<env>-smus-projects`; its failure rule `awsds-<env>-wf-<application>-<workflow>-failed`, matching its
ARN up to the service's suffix; the approval rule `awsds-prod-model-approval`; and the chain layer's names,
`awsds-<env>-chain-*`, `awsds-<env>-chains` and the two roles, which carry no boundary and no managed policy.
A workflow outside those names, or a role named `awsds-<env>-wf-*`, fails as release T's. Its first run on
the rewritten rules, at 2026-11-16 03:57:54Z, read five failures, `OR-2`'s groups with no retention
(`EXC-25`). Two of its checks are halves: section 7 shows run rows, while the *unattended* proof, an
execution the schedule starts, is the stage's own, read in CloudTrail on 2026-10-25 (Stage 10 6.1); and
`OR-8` reads the registry record after the fact, the preventive half being the groups' policies, which
`deploytargets.py` `DT-3` owns, and `<env>/studio/workflows.tf`'s denies of an approval and of a version
not `PendingManualApproval` by a project role. A lookup that read no such write is a note: an absence, not a
pass. The rule is `registry_verdicts()`, tested in `aws/tests/test_registry_and_namesakes.py`.

## `deploytargets.py`, written for Stage 9

`deploytargets.py` was written 2026-08-16, from the
[Stage 9](../docs/plan/stages/stage-09-deployment-targets.md) roteiro, before the stage runs. An
absent resource reads as a `note` until the pass that creates it has applied, read from that pass's own
objects, and as a failure after it (since 2026-10-22, Lesson 50); a *partial* pass fails loudly. Its
contracts: the job roles (**`awsds-prod-job-exec`**, the same name Stage 5a's drop-box statement and key
grant carry, and `awsds-staging-job-exec`), the workgroups (`awsds-prod-athena`, `awsds-staging-athena`),
the buckets (`awsds-prod-outputs`, `awsds-prod-derived`), the account data CMKs (`alias/awsds-prod-data`,
`alias/awsds-staging-data`), the package-group prefix (`awsds-prod-model-`), the debug pair
(`awsds-prod-debug`, rules `*debug-assume*`, in `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`), and the
`Workloads` OU document (`awsds-org-scp-ou-workloads`, with sagemaker-denies' five Sids and
`DenySageMakerServerlessInference`). Three of its checks are halves: `DT-11` reads the job settings by Sid,
while whether they refuse a submitter other than the job's own role is the battery's Stage 9 rows and
Stage 10's first job (verification xv); `DT-6` shows the write share was
*granted*, while whether an LF-aware cross-account Iceberg write *lands* is step 2.4's job run (INT-03's
least-travelled variant); and `DT-4` reads D13's absence from the role's policies, while the behavioural
converse (the direct `PutObject` dying) is the same step's pair.

## `cicd.py`, written for Stage 8

`cicd.py` was written 2026-08-16, from the [Stage 8](../docs/plan/stages/stage-08-cicd-pipelines.md)
roteiro, before the stage runs. Until it runs, every absent resource reads as a `note`; a *partial* build
fails loudly. Its contracts: the deploy runner name (`awsds-prod-runner-deploy`, instance and role), the
four deploy-role names (`awsds-deploy-staging`, `awsds-deploy-prod`, `awsds-deploy-devenv-sandbox`,
`awsds-deploy-devenv-dev`), the alarm-rule fragment (`deploy-misuse`), the application repository
(`awsds-prod-ecr-app-etl`). Its first run measured a clean pre-stage state — nothing
deploy-credential-shaped anywhere, every reading a `note`, zero failures — the baseline the pass-1 apply
will be diffed against. Two of its checks are halves: `CI-5`'s behavioural proof is a real promotion's pull
(3.2), and `CI-6` reads parity, not whether the registration *survives reconciliation*, which is a diff of
two runs (INT-17).

## `supplychain.py`, written for Stage 7

`supplychain.py` was written 2026-08-16, from the
[Stage 7](../docs/plan/stages/stage-07-gitlab-runners-ecr.md) roteiro, before the stage runs. Until it
runs, every absent resource reads as a `note`; a *partial* build fails loudly. Its contracts: the two Name
tags (`awsds-prod-gitlab`, `awsds-prod-runner*`), the two required repositories (`awsds-prod-ecr-base`,
`awsds-prod-ecr-dev-env`), the CodeArtifact domain (`awsds-prod-packages`, repos `pypi`/`crates`), the
secret container (`awsds-prod-gitlab-secrets`) and the CA root parameter
(`/datascience/prod/pki/ca-root-pem`). Its first run measured a clean pre-stage state: nothing
supply-chain-shaped existed in Production, every reading a `note`, zero failures — the baseline the
pass-0 apply was diffed against. That apply happened on 2026-08-21 (Stage 6 pass 0, Stage 7 step 5.a):
both ECR repositories and the CodeArtifact domain with its two repositories now exist, so `SC-4` and
`SC-6` read `pass` while the two GitLab rows and the CA-root row still read `note` — Stage 7's remaining
half, not a regression. `SC-7` is one-sided: it exercises the consumer map with a **real cross-account
read** from each Interactive profile, because a policy listing in Production cannot show a missing
consumer (Lesson 13). **Stage 7 pass 1 (2026-10-12) rewrote `SC-8` and added `SC-11` and `SC-12`**:
decision 1 terminates TLS on GitLab's own nginx, so nothing is imported into ACM and the runway is read
from the leaves `production/pki/` publishes; `SC-11` is step 8.4's comparison of the host's dated bypass
literal with `egress/`'s generated list, in both directions; `SC-12` is step 5.2's first-pull reading made
durable, one row per cache rule. **`SC-13` was added 2026-10-16** (Stage 7 decision 10): the release in
the newest backup's name against `gitlab_ce_version`, the pin a rebuild installs; its first run read
19.4.2 on both sides. **`SC-11` was extended 2026-10-18** (Stage 7 step 8.4's remainder): it also reads the
deployed `config/gitlab.rb` for the proxy target and the bypass list in its four `['env']` blocks, with
GitLab stopped, and a runner's rendered user data while an instance exists (a note while none does).

## `eip-transfer.py`, written for Stage 6c step 4.2

`eip-transfer.py` was written 2026-09-06, at
[Stage 6c](../docs/plan/stages/stage-06c-networking-hub.md) step 4.2, the only script here written for one
act rather than for a stage's standing evidence. An Elastic IP transfer has four documented refusals, and
**two of them are raised in the destination account at accept time**, after `enable-address-transfer` has
already succeeded and a **seven-day** clock is running that AWS notifies nobody about. The failure mode is
a call that succeeded with the wrong thing now pending in another account, which no single-account
`describe-addresses` can predict and no error message will volunteer. Its first run, before step 4.4, read
six of seven passing with `ET-2` red because the Sandbox host still held the address: the expected reading,
stated in its own header, and which row is red separates *not yet* from *never* (Lesson 50). It survives
the stage as the instrument for any later address move; an Elastic IP is `[P]` because it outlives the
accounts it sits in.

## `vpn.py` and `datalake.py`, written for Stages 4 and 5

Both were written 2026-08-16, from the [Stage 4](../docs/plan/stages/stage-04-vpn.md) and
[Stage 5a](../docs/plan/stages/stage-05a-data-foundation.md) roteiros, before either stage runs. Until each
stage runs, every absent resource reads as a `note` ("expected before Stage N step M"), so today's clean
state passes and a *partial* build fails loudly. Their first run measured what `DL-5` exists to defend:
Data Governance answers `CROSS_ACCOUNT_VERSION=4, SET_CONTEXT=TRUE` with no admins declared — the INT-11
state Stage 5a step 5.4 must carry through its first apply — and confirmed the `IAMAllowedPrincipals`
create-defaults are still in place, which step 5.2 removes. Each script names its contracts (the
`awsds-*-vpn` Name tag, the network-origin keys `VP-7` refuses, the `awsds-data-catalog-maintenance` role
name)
so a rename fails in a check rather than in a stage.

## `studio.py`, written for Stage 6

`studio.py` was written 2026-08-16, from the [Stage 6](../docs/plan/stages/stage-06a-unified-studio.md)
roteiro, before the stage runs. Until it runs, every absent resource reads as a `note`; a *partial* build
fails loudly. Its contracts: the two project-profile names (`experimentation`, `engineering`), the two
step 3 Sids (`DenySageMakerJobsOffVpc`, `DenySageMakerInstanceCeiling`) and the `project-boundary` name
fragment. Two of its checks are halves: `US-8` reads the boundary's *presence*, never whether it survives a
blueprint reconciliation (INT-15's behavioural half is a diff of two runs), and `US-2`'s registry reading
cannot exercise the SCP carve-out (step 0's probe is a write, and it is the user's). Its first run measured
two things: Data Governance holds nothing SageMaker-shaped (`US-2` pass, step 0.4's premise), and
`datazone:ListDomains` from Production is denied naming the Workloads document — D28's headless ceiling
holding, which the script read as a pass, not a failed call.

Since 2026-11-11 the deployment targets are read as [Stage 19](../docs/plan/stages/stage-19-smus-native-data-product.md)
decision 6 (b) builds them: associated to the domain, each with a deployment project and no SageMaker AI
domain. The same refusal from Production or Staging is a `US-2` note, that stage's step 4.1 not applied;
after it an empty answer there is a `US-2` failure, a blueprint configuration beyond `Tooling` and
`DataLake` a `US-3` one, the profiles `deployment-staging` and `deployment-production` are admitted by
`US-4`, and `US-6` passes on no SageMaker AI domain in either account.

## The scripts written for Stage 2

`org-delegation.py`, `import-ids.py`, `tf-backends.py` and `cloudshell/management-quotas.sh` were written
2026-08-15. [Stage 2](../docs/plan/stages/stage-02-terraform-foundation.md) is the first stage that has to
**feed an AWS-generated identifier back into a command** rather than read it. A snapshot tolerates a stale
line because a human reads it and notices; an import id is pasted into a state file, and a wrong one
produces an orphan and a create rather than an error. So each of the three Python scripts names what it is
*not* authoritative about: `import-ids.py` owns the id and not the Terraform address, `org-delegation.py`
owns the delegation's scope and not whether a write will land, `tf-backends.py` owns what is there and not
what should be.

`org-policies.py` §1 listed ids for `SERVICE_CONTROL_POLICY` only and reduced the RCP to a presence check,
so three of the ten attached documents had no id in any snapshot and existed only in the 1c log. All four
types now carry theirs.

## `networking.py` and `egress.py`, written for Stage 3

Both were written 2026-08-15, from the [Stage 3](../docs/plan/stages/stage-03-networking.md) roteiro before
the stage starts, because the stage's own validations are the kind of reading that otherwise gets done
once, in one console tab, per account. Their first run measured something no plan file had: every vended
account carries an **Account Factory VPC** with an S3 gateway endpoint on the default full-access policy,
recorded in [`docs/AWS_STATE.md`](../docs/AWS_STATE.md) §C and decided in Stage 3. Both scripts report
those artifacts as `note` rows tied to that decision, so today's known state reads clean and a *new*
deviation still fails loudly.

## Adding a script here

Keep the shape, so that one file explains all of them:

- **Read-only.** A script that changes something does not belong in `aws/`.
- **Call `cmdline.check(argv, __doc__, ...)` first** in the entry point, declaring every option the script
  takes, and open the file with a docstring that names the arguments: it is the usage `--help` prints.
  `aws/tests/` fails a program that answers `-h`, `--help` or an unknown option any other way, or that
  calls out before answering (`uv run pytest`, part of `make check`).
- **Build on [`awslib`](awslib/__init__.py)**, the package beside the scripts: `context` (repo root, output
  dir, the CloudShell fallback), `awscli` (the CLI as a subprocess, with `run`'s capture/tolerate
  semantics), `report` (sections, `column -t` tables, the failed-calls log), `profiles` (discovery and the
  preflight). The scripts shell out to the `aws` CLI rather than using an SDK: the report prints the exact
  command above each block, and the battery reads the CLI's error wording. `awslib` must stay
  standard-library-only and must import nothing from outside `aws/`, or the CloudShell fallback dies.
  [`cloudshell/`](cloudshell/management-quotas.sh) is the exception: its scripts run where neither uv nor
  the repository may exist, so they stay standalone shell — one self-contained file each, no `awslib`,
  uploadable alone.
- **One profile per script**, named at the top, with the reason that profile can see what it sees, and
  **name the SSO user behind it in the table above**: a profile is an *(account, permission set)* pair and
  the user is a second fact. `AZs.py`, `account-bpa.py` and `declarative-ec2.py` are the exceptions,
  because in all three the subject is a *per-account* fact whose meaning is the comparison **between**
  accounts — an AZ name→ID mapping is only interesting next to another account's, and a setting that is
  right in every account but one is that account's hole. All three print the caller ARN
  of every profile in section 1. Multi-profile is for a script whose subject is the difference between
  accounts.
- **Output to `aws/output/<script-name>.txt`**, one file per script (`awslib.context` creates the folder).
- **Print the command above its output** (`Report.show`) so any line can be re-derived by hand, and prefer
  `--output table` over post-processing.
- **Print reused identifiers as `NAME=value` lines** (`MGMT_ID`, `ROOT_ID`, `IDS`, `INST`) where they are
  resolved, so a reader can re-run any later command by hand.
- **Log every failed call into a final section** rather than letting it read as an empty result.
- **Number the sections** and list them in the header, then add the row to the table above and to the
  question table.

---

*Project root: [`README.md`](../README.md) · CLI recipes run by hand: [`aws/AWS-CLI.md`](AWS-CLI.md) ·
What was done by hand: [`docs/log/INDEX.md`](../docs/log/INDEX.md)*
