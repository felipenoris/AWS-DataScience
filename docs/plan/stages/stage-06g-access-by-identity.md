# Stage 6g — Access to AWS by identity, and the VPN for the private network

| | |
|---|---|
| **Status** | **Done 2026-11-22** ([log](../../log/log-stage-06g-access-by-identity.md)). [D39](../decisions/D39-access-by-identity.md), the requirement change [`objectives.md`](../objectives.md) records, executed on 2026-09-17: `DenyControlPlaneOffVpn` left the six persona permission sets (1.3), and the lake's `DenyOutsideTrustedNetworks` lost its address branch and the hub's gateway endpoint while the drop-box admits `DataScientistAccess`'s `s3:PutObject` by principal (2.3). No permission set carries a network-origin condition (`INV-19`), and `VP-7` fails if one returns (decision 3). The proxy wears its instance's own public address (decision 1), and `make up`'s hub precondition refuses on the proxy alone (decision 2). The behavioural pairs were measured on 2026-09-18 off and on the tunnel (1.4, 2.4), verification ii was read on 2026-10-18 and iv on 2026-11-22. |
| **Prerequisites** | None |
| **Consumes** | [D6](../decisions/D06-dlp-approach.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D18](../decisions/D18-data-scientist-access.md), [D38](../decisions/D38-single-egress-hub.md), [D39](../decisions/D39-access-by-identity.md) |
| **Proves** | Nothing new crosses an account boundary. Retired: [INT-16](../integrations.md) as a recorded deviation. Changed in shape: [INT-05](../integrations.md)'s laptop half, from an address branch to a principal branch |

---

**Objective:** a persona reaches the AWS console, the APIs and the SageMaker Unified Studio portal from any
network with its Identity Center session; the laptop's drop-box write reaches the lake by principal; the
private network stays behind the VPN; and every instrument, runbook and document that described the
previous perimeter says what the estate does after the applies.

## What this stage changed, and in which account

| Account | What changed | Slice | Profile |
|---|---|---|---|
| `Identity` | `DenyControlPlaneOffVpn` left the six persona permission sets, provisioned into `Sandbox`, `Staging`, `Production` and `Data Governance` | `identity/sso/` | `awsds-infra-identity` |
| `Data Governance` | `DenyOutsideTrustedNetworks` lost its Elastic IP branch and `VPC-Networking`'s gateway endpoint; the drop-box admits `DataScientistAccess`'s `s3:PutObject` by principal | `data-governance/data/` | `awsds-infra-data` |
| `Production` | the proxy's `[P]` Elastic IP released (decision 1) | `production/networking/`, `production/proxy/` | `awsds-infra-prod` |
| — | `scripts/tfhygiene/backend.py`'s `VPN_HOMES` emission removed, `make up`'s precondition (decision 2), the instruments, the runbooks and the documents | repository | — |

**Unchanged:** the WireGuard host, every proxy plane, the compute's egress, the SMUS configuration, the
lake's workload doors, and both VPN client profiles.

---

## Steps

### 0. Read what the removal opens, before anything is removed

A deny over `*` hides what the allows beneath it say: Stage 5a pass 4d measured on 2026-08-20 that
`DenyControlPlaneOffVpn` had been masking the drop-box write and D13's refusal until an on-tunnel session
exercised both (Lesson 20's mirror).

- **0.1** What the removal opened, read 2026-09-17 from the deployed sets (`sso-admin` in Identity; the
  AWS-managed `CloudWatchLogsReadOnlyAccess` v12 and the customer-managed `awsds-org-project-storage-vending`
  v1 in Sandbox), which matched the code: every allow of the six persona sets became callable from any
  network. `InfrastructureAccess` carries `AdministratorAccess` and no inline policy, so each reach already
  existed for that set. The data-plane calls were `lakeformation:GetDataAccess`, `s3:GetDataAccess` and
  `s3:ListCallerAccessGrants` on Sandbox's Access Grants instance, `ecr:GetAuthorizationToken`, Production's
  Athena discovery and the drop-box write with its KMS pair; every other set's writes stayed refused by its
  own deny, `GovernanceManagerAccess`'s excepted. The table is that day's reading, before 1.3:

  | Set | Accounts | Reads | Writes | Credential vending |
  |---|---|---|---|---|
  | `DataScientistAccess` | Sandbox | SageMaker `Search`/`List*`/`Describe*`, Glue metadata, LF-Tag reads, CloudWatch Logs | the drop-box `s3:PutObject` with the lake key through S3, still confined by the bucket until step 2 | `lakeformation:GetDataAccess`; `s3:GetDataAccess` and `s3:ListCallerAccessGrants` on Sandbox's Access Grants instance; `ecr:GetAuthorizationToken` |
  | `DataScientistStagingAccess` | Staging | SageMaker, Glue metadata, CloudWatch Logs | none (`DenyEveryWrite`) | none |
  | `DataScientistProdAccess` | Production | SageMaker, Glue metadata, ECR metadata, Athena discovery, CloudWatch Logs | none (`DenyProductionControlPlane`) | `ecr:GetAuthorizationToken` |
  | `DeploymentManagerAccess` | Sandbox, Staging, Production | SageMaker job and registry status, Glue metadata, ECR scan findings, Step Functions and Scheduler, CloudWatch Logs | none (`DenyControlPlaneInFull`, `DenyDataReadPaths`, `DenyDecryptOutsideTheWorkflowService`) | none |
  | `DevEnvStewardAccess` | Production, Sandbox | ECR, SageMaker image registration, build logs | none (`DenyShippingTheArtifactItApproves`, `DenyReadingData`) | none |
  | `GovernanceManagerAccess` | Data Governance | Glue metadata, Lake Formation, DataZone, Macie findings | **Lake Formation grants, revocations and LF-Tag administration; DataZone subscription decisions and project membership** | none (`DenyReadingTheRows`) |

  - **Two reaches no decision named were accepted without an alarm**, by the user the same day (D39), the
    organization trail being the record: the Governance Manager's entitlement writes (Lake Formation grants,
    revocations and LF-Tag administration; DataZone subscription decisions and project membership), and the
    contents of CloudWatch Logs for the four sets holding `CloudWatchLogsReadOnlyAccess`. Neither exceeds
    `InfrastructureAccess`'s standing reach, and no step in Stages 11 or 12 alarms on a Lake Formation grant
    or a DataZone subscription decision.
  - **The vending path does not open the governed lake.** Data Governance's `DataLakeSettings` read
    `AllowExternalDataFiltering: false`, `AllowFullTableExternalDataAccess` unset and no authorized session
    tag value; as the vendor documents those settings, no Lake Formation credential for a governed table
    goes to a caller outside an integrated engine (unexercised). Sandbox reads
    `AllowFullTableExternalDataAccess: true`, set by SMUS (Stage 16), which reaches the projects' own tables.
- **0.2** The before, read 2026-09-17: `./aws/vpn.py` `VP-7` passed with the deny on all six sets, each
  testing `aws:SourceVpc` as well as the address, and not on `InfrastructureAccess`; `./aws/proxy.py` `PX-5`
  read `184.33.8.126` in the deny on six sets; `./aws/datalake.py` `DL-2` passed on the five lake buckets,
  each reading `ip+prin+sigage+via+vpce`. CloudTrail from 2026-09-10T04:41Z in `us-west-2` and `us-east-1`,
  in Sandbox, Staging, Production and Data Governance, held about 146,000 management events and none by a
  persona set, while the same filter on `sessionIssuer.userName` returned the `InfrastructureAccess`
  sessions, all from a laptop's own uplink or a service and none through a hub address, so the absence is
  evidence: no refusal of the deny was on record, and 1.4's before half was provoked rather than read.
- **0.3** The consumers of the hub's addresses, read 2026-09-17 with `git grep` (Lesson 48): a policy value in
  `identity/sso/` and `data-governance/data/` only, both fed by `backend.py`'s `VPN_HOMES` from
  `production/networking/`'s outputs; no instrument read them, and the repository recorded no third party
  that allow-lists the egress address. So `VPN_HOMES` went entirely at 2.1, and decision 1 found no consumer
  outside the documents.

### 1. Delete the persona deny — `identity/sso/`

- **1.1** The code, in one commit on 2026-09-17: the `control_plane_vpn` document in `policies-shared.tf` and
  its composition into the six sets (`policies-data-scientists.tf`, `policies-approvers.tf`), the two address
  preconditions in `permission-sets.tf`, the `vpn_egress_cidrs` and `vpn_egress_vpc_ids` locals, the
  `vpn_home` remote state, the `vpn_homes` variable and `backend.py`'s emission of it, with the comments
  that argued the deny.
- **1.2** The plan read `0 to add, 6 to change, 0 to destroy`, each inline policy losing
  `DenyControlPlaneOffVpn` alone (273 bytes), every other statement identical.
- **1.3** Applied 2026-09-17, re-plan `No changes`. Read back on the nine provisioned persona roles in Sandbox,
  Staging, Production and Data Governance: no `DenyControlPlaneOffVpn` and no network-origin key on any
  (`DataScientistAccess` 19 → 18 statements).
- **1.4** The pair on one principal, measured 2026-09-18 as `awsds-scientist-sandbox` (`DataScientistAccess`):
  - **Off the tunnel, with no proxy configured**, `aws logs describe-log-groups` answers, where the deny
    refused it explicitly before 1.3 (i). `aws s3 ls` is refused implicitly, *"not authorized to perform:
    s3:ListAllMyBuckets because no identity-based policy allows"*, the set's own silence, so the explicit
    refusal measured 2026-09-08 has no successor. The negative control, `iam:ListUsers`, reads the same
    shape and names no policy, which separates an implicit refusal from an explicit one (Lesson 24).
    `aws sts get-caller-identity` is no evidence either way, since no policy can deny it. Neither
    `proxy.awsds.internal` nor `vpn.awsds.internal` resolves with the tunnel down (v). A list of either lake
    bucket is refused at the identity layer (`s3:ListBucket`, implicit) and never reaches the bucket policy
    (Lesson 28), so 2.4's evidence is the two `PutObject`s.
  - **On the monitored profile**, the hub up and the full tunnel connected, the private names resolve, and
    the same calls through `HTTPS_PROXY=http://proxy.awsds.internal:3128` answer as they do off the tunnel,
    the Squid access log attributing each line to the device's tunnel address, not the WireGuard host's:
    `10.90.0.2 CONNECT sts.us-west-2.amazonaws.com:443 200 … TCP_TUNNEL` (vi). A `200 … TCP_TUNNEL` there is
    the tunnel being opened, never the call being authorized: the `s3` line is the refused `ListBuckets`. The
    log was read as `awsds-scientist-prod`, D39's accepted CloudWatch Logs reach exercised: the persona reads
    a Production log group from a laptop.

### 2. Admit the laptop to the lake by principal — `data-governance/data/`

- **2.1** The code, 2026-09-17. `DenyOutsideTrustedNetworks` lost the `aws:SourceIp` branch (`184.33.8.126/32`,
  `52.89.212.1/32`) and `vpn_home_vpce_ids`, `trusted_vpce_ids` keeping `consumer_vpce_ids`, Sandbox's
  endpoint. On the drop-box it denies every action but `s3:PutObject`, beside
  `DenyLetterboxPutOutsideTrustedNetworksToAllButTheWriter`, which names the persona through
  `data_scientist_writer_pattern`, and `DenyPutOutsideTheLetterboxOffTrustedNetworks`, which keeps the
  exemption on the prefix. The principal branch is bound to the action and the bucket as well as to the
  principal `AllowInteractiveWriterPutOnly` names, so no allow written later inherits it (Lesson 29); the
  persona's every other action and every other principal keep the network condition. `VPN_HOMES` left
  `backend.py` with its renderer, and `buckets.tf`'s branch comments and the slice's `README.md` changed in
  the same commit.
- **2.2** The plan read `0 to add, 5 to change, 0 to destroy`, read statement by statement against this design.
- **2.3** Applied 2026-09-17, re-plan `No changes`. The five deployed bucket policies read back with no
  `aws:SourceIp` and no hub endpoint.
- **2.4** The contrast, measured 2026-09-18 with 1.4, tunnel down (iii):
  - The persona's `PutObject` into `s3://awsds-data-dropbox/incoming/2026/09/18/awsds-6g-24-probe.txt`
    (213 bytes) succeeded: the principal branch admits the write from any network, and the lake CMK vended a
    data key on the same call. The same file into `awsds-data-raw` was refused by the identity policy's
    implicit deny, *"not authorized to perform: s3:PutObject … because no identity-based policy allows"*, so
    `DenyOutsideTrustedNetworks` is attached rather than exercised for this principal (Lesson 20). The same
    put through the tunnel (`…/awsds-6g-24-probe-tunnel.txt`), Claude's beyond the two the user authorized,
    also succeeded: the exemption is the principal, not the path. Both objects joined `EXC-02`, closed with
    their delete on 2026-10-24.
  - **The perimeter itself stays verified by reading** (Lesson 22): `InfrastructureAccess` in Sandbox, allowed
    by identity and off the trusted networks, was refused the same put into `awsds-data-raw` by the lake key's
    policy, so no laptop principal is identity-allowed, key-admitted and outside the trusted networks at
    once. The lake's [`README.md`](../../../terraform-live/data-governance/data/README.md) records the reading
    beside `DenyOutsideTrustedNetworks` and its two drop-box siblings.
  - **The Athena read, 2026-11-22** (iv), as the principal the user chose: the project role, through 6f step
    11's subscription, since the role holds no grant of its own on `curated` (6f 0.7, `CT-7`) and
    `DataScientistAccess` carries no `athena:` action since 2026-08-26 (D19). A query in
    `eighth-experimentation`'s query editor, with no space, returned 10 rows of `curated.trades` as the project
    role with the Data Scientist User as source identity, Lake Formation vending `SELECT` in both accounts and
    the lake key decrypting for `awsds-data-lf-registration` (`SUP-416`). That role is a Data Governance
    principal, which `DenyOutsideTrustedNetworks` exempts through `aws:PrincipalAccount`, a branch 2.3 did not
    change; a space adds only the Athena call through Sandbox's `athena` interface endpoint, which 2.3 did not
    touch either.

### 3. The instruments, in the sitting of each apply

Each instrument was edited and run after its apply, 2026-09-17 (Lesson 50).

- **3.1** `./aws/vpn.py` `VP-7`, inverted into D39's regression guard (decision 3): it passes when no
  permission set, `InfrastructureAccess` included, carries a statement testing `aws:SourceIp`,
  `aws:SourceVpc` or `aws:SourceVpce`, and fails when one appears; its classifier separates the three keys
  against fabricated policies.
- **3.2** `./aws/proxy.py` `PX-5` retired: no policy names the proxy's address, and the script reads the
  proxy's account alone, `PX-1`..`PX-4`.
- **3.3** `./aws/datalake.py` `DL-2` keeps requiring the endpoint, service and signature-age branches, and fails
  a lake bucket carrying an `aws:SourceIp` branch or a drop-box principal branch naming more than
  `s3:PutObject`; fabricated `s3:*` and `NotAction` exemptions and an address branch fail it.
- **3.4** `./aws/deploytargets.py` `DT-1` expects, on `awsds-prod-outputs`, endpoint and service branches, a
  principal branch for `DataScientistProdAccess`'s reads and no `aws:SourceIp` branch.
- **3.5** `RI-5`, `studio.py`, `NT-9`, `eip-transfer.py`, `aws/INDEX.md` and `aws/AWS-CLI.md` state the channel
  and the addresses without a network requirement.

### 4. The documents that describe the running estate, in the sitting of the applies

The descriptions followed the applies on 2026-09-17.

- **4.1** The estate's documents, `docs/AWS_STATE.md` gaining `INV-19`: no permission set carries a
  network-origin condition, read by `VP-7`.
- **4.2** The runbooks.
- **4.3** `s3-read-write/`, which had said the handshake is denied off the VPN.
- **4.4** The comments in the slices and scripts that named the deny or the addresses. **The security group
  description in `hub-anchors.tf` stays as it is**: it is still true, and changing a description replaces
  the group. `terraform-modules/wireguard/variables.tf`'s two comments were corrected on 2026-12-03,
  without a tag of their own; `wireguard-v0.9.0` keeps the old text until the module's next tag.

---

## Verifications

| # | Question | Step |
|---|---|---|
| i | Does a persona call from outside the VPN, with no proxy configured, answer after 1.3, and what did the same call's refusal name before it? **Answered 2026-09-18**: `describe-log-groups` answers off the VPN with no proxy, where the deleted deny refused it explicitly before 1.3 | 0.2, 1.4 |
| ii | Did the removal open anything 0.1 did not list? **Answered 2026-10-18 by reading: no.** 1.3's plan removed `DenyControlPlaneOffVpn` and changed no other statement, so what it opened is the allows 0.1 listed from the deployed sets, and 1.4's two calls answered as that list predicts. The one Allow added by then was [5b](stage-05b-redshift-serverless.md)'s `ReadRedshiftServerlessStatus` on `DataScientistAccess` (2026-09-20), six `redshift-serverless` reads, reachable from any network as every allow is under D39 | 0.1, 1.4 |
| iii | Does the drop-box take the persona's write from any network while the same persona's write to another lake bucket still fails, and which policy refuses it? **Answered 2026-09-18**: yes, the drop-box took the `PutObject` off the VPN and through the tunnel, and `awsds-data-raw` refused it at the identity layer, so `DenyOutsideTrustedNetworks` is attached, not exercised, for this principal | 2.4 |
| iv | Is the lake's read path from a Sandbox space unchanged? **Answered 2026-11-22: yes.** The project role read 10 rows of `curated.trades` through 6f step 11's subscription, from the query editor with no space, Lake Formation vending in both accounts and the registration role decrypting the objects. A space adds only the Athena call through its endpoint, which 2.3 did not change | 2.4 |
| v | Does the private network stay closed off the VPN? **Answered 2026-09-18**: yes, neither `proxy.awsds.internal` nor `vpn.awsds.internal` resolves with the tunnel down | 1.4 |
| vi | Does the monitored profile still work end to end, its access log attributing each device? **Answered 2026-09-18**: yes, the calls answer through the proxy and the access log attributes each line to the device, `10.90.0.2` | 1.4 |

## Decisions due

1. **The proxy's public address** (D38). After 2.3 no policy names it, and what binds to it is CloudTrail
   attribution and any third party that allow-lists the estate's egress, of which 0.3 found none. **Taken
   2026-09-17 as recommended: the instance's own address**, released at every stop and billed only while the
   host runs, where the `[P]` Elastic IP billed USD 0.005/h while the hub was stopped: about USD 3.3/month
   saved at the measured 68.7 hours of uptime per 30 days, against about 0.34 for the instance's address.
   - `aws_eip.proxy` and its two outputs left `production/networking/`, whose apply released `184.33.8.126`;
     `52.89.212.1`, the WireGuard host's, was then the estate's only Elastic IP. `production/proxy/` sets
     `associate_public_ip_address = true` and lost the association and the `ignore_changes` the `[P]` address
     needed. Its apply replaced the host, a replacement already owed to the SSM-resolved `ami` and to a
     `user_data` comment changed in `c70e73e`, which the address change alone would not have forced.
   - **The public address is per run, the private one survives a stop**: `35.90.250.102` on 2026-09-17 and
     `52.10.244.25` on 2026-09-18, one instance, private `10.31.160.140` throughout. `./aws/proxy.py` reads the
     current one.
   - A comment in `user-data.sh.tftpl` corrected after that apply left the next apply of `production/proxy/`
     owing a replacement, and `make hub-up` is not that apply: the hook starts and stops a `[D]` slice, which
     is applied only by hand (2026-09-18's `hub-up` brought the host back unchanged). Stage 12 2.2's hub
     sitting applied it on 2026-11-21: the new host, `i-071bcc561f75b51d7`, carries the corrected comment.
     It runs `65254241`'s template, and `main`'s has since gained #356's step (0), so the next apply of
     `production/proxy/` replaces the host, the estate's single internet exit, again. That apply is owed
     since 2026-11-22, outside any sitting that uses the proxy, and `i-071bcc561f75b51d7` still served on
     2026-12-03 (Stage 12's log).
2. **The spoke precondition of `make up`** (6c step 7.2), which refused while either hub host was stopped.
   **Taken 2026-09-17: the proxy alone**, against the recommendation to keep both. Since D39 nothing a spoke
   applies, and no session it opens, needs the private network, so a stopped tunnel is no reason to refuse
   an apply; `hub-up` still starts both hosts, and `slices.py` reports the tunnel's state beside the proxy's
   without refusing on it. Exercised with both hosts stopped: the refusal named `awsds-prod-proxy` and the
   tunnel row read `(the private network only - no refusal, D39)`. Fabricated states cover the rest: proxy
   running and tunnel stopped proceeds, proxy stopped and tunnel running refuses, both `UNREADABLE` waives
   (Lesson 13's asymmetry).
3. **`VP-7`: inverted or retired.** **Taken 2026-09-17 as recommended: inverted**, and run after 1.3 (3.1). A
   network condition re-added to a persona set by a later change breaks nothing on the tunnel, so no other
   instrument would notice it.

## Risks

- **An allow nobody reviewed is reachable from any network** (D39); 0.1 was that review for the removal.
- **The identity premise is modelled, not enforced** (D39). Identity Center's own directory admits a sign-in
  from any device; Stage 11's threat model carries the residual.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
