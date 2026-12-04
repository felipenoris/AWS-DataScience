# Log — Stage 6d: Unified Studio, what 6a left owed

*The stage file is [`docs/plan/stages/stage-06d-unified-studio-remainder.md`](../plan/stages/stage-06d-unified-studio-remainder.md).
Every entry names whose hand wrote it. `[Claude]` is a reading or an authored change; `[Claude⚡]` is
an apply; `[user]` is something done by hand, with any measurement pasted verbatim.*

---

## 2026-09-07 — readings taken ahead of the stage: 3.6 and 7.2

*Stage 6c's pass 6 is waiting on four `[user]` readings, so the two 6d steps that need nothing from
anybody were taken first. Each is a **lead time**, not a portal click.*

### 3.6 — the portal surfaces, measured against the Region's own catalog

- **[Claude] All four names exist in `us-west-2`** — read from
  `describe-vpc-endpoint-services`, not from the vendor table:

  | name | in the catalog | in an estate list |
  |---|---|---|
  | `logs` | yes | **yes** — it is in `vpc-egress`'s `core_services`, so **CloudWatch is already covered in every VPC** |
  | `sqlworkbench` | yes | **no** |
  | `sqlworkbench-v2` | yes | **no** |
  | `codeconnections.api` | yes | no — **Stage 7's** input (open question 26's `gitConnectionArn`), not this stage's |
  | `codestar-connections.api` | yes | no — same, and the older spelling of it |

- **[Claude] The finding is the asymmetry.** One of the two surfaces the optional table names is
  covered by accident — `logs` was in the core list from Stage 3 for a different reason — and the
  other, **Portal Query Editors, has no endpoint in any VPC**. Under design B that is not a slower
  path, it is **no path at all**: a portal feature that exists in the UI and fails on first use.
- **[Claude] What is not decided here, deliberately.** Both spellings exist, and which one the portal
  actually calls is a measurement that needs the feature opened — a step that belongs to whoever
  opens it. Adding both would be 0.020/h for a feature nobody has used; adding neither is the state
  today. **Recorded as a named gap**: the symptom will be a 403 or a timeout with `sqlworkbench` in it.

### 7.2 — which principal makes the remote-IDE call

- **[Claude] The answer is worse than the step feared.** 6a step 3.2
  attached two denies — `DenyRemoteSessionOnSomeoneElsesSpace` and `DenyRemoteSessionAsSomeoneElse`,
  both on `sagemaker:StartSession` — to the **six persona sets**, to *scope* the remote-IDE channel
  rather than deny it. Read back from Identity Center today, `DataScientistAccess` carries:

  ```
  Deny   DenyRemoteSessionOnSomeoneElsesSpace   sagemaker:StartSession
  Deny   DenyRemoteSessionAsSomeoneElse         sagemaker:StartSession
  Allow  ReadSageMakerStatus                    sagemaker:Search, List*, GetSearchSuggestions, Describe*
  ```

  **There is no `Allow` for `sagemaker:StartSession` anywhere in the set.** The only SageMaker Allow
  is read-only status. And `policies-sagemaker.tf` says in its own comment where the grant does live:
  *"these six sets are not where `sagemaker:StartSession` is granted — the project role is"*.
- **[Claude] So the pair is attached to a principal that cannot make the call, and absent from the
  principal that can.** Whichever way 7.5's CloudTrail resolves the caller, the conclusion holds:
  - if the laptop connects with the **persona's** credentials, the call fails for want of an
    `Allow` — an access-denied that is **not** the deny pair, and that reads like a broken feature
    rather than a scoping decision;
  - if it connects with the **project role**, it succeeds **unscoped**, because that role carries
    neither deny.
  Either way **the objective's scoping was granted by nothing** (Lesson 18, with Lesson 28
  underneath: the grant and the constraint are in two different slices, and neither file shows the gap).
- **[Claude] The repair the step already names is the right one, and it is not a new SCP.** An SCP would
  deny the feature rather than scope it. The estate has exactly one instrument that reaches a role a
  blueprint writes: **the D13 permissions boundary of 6a step 2.1**. The two conditions move there.
  **Not done here**: it changes a boundary on a blueprint-authored role, the boundary field is
  write-only (always `get-role`, never `list-roles`), and 7.5's CloudTrail is what names the role to
  attach it to.
- **[Claude] What this does not settle**: whether a space is created with remote access at all (7.3,
  the user's decision) and which of the three connection methods works (7.4). The reading above makes
  7.3's recommendation stronger rather than weaker — *on for one space, by hand, off as the default* —
  because the scoping everyone assumed was in place is not.

## 2026-09-07 — 7.1: the required set derived from the vendor's pages, and the Sandbox list already had it

*The step said to take it first because a missing endpoint is a slice edit with a lead time. There is
no missing endpoint. What the pages carry instead is three requirements the step never asked about
and one fact that re-frames 7.2.*

- **[Claude] Eight pages read, two of them the ones `REFERENCES.md` had carried since 2026-08-16
  without a consumer** — the SMUS admin guide's *Configuring remote access* and *Network configuration
  for remote access* — plus the SageMaker AI guide's remote-access family (the concept page, *Set up
  remote access*, *Set up Remote IDE*, the private-subnet pair, the ABAC page), the VS Code remote FAQ
  both AWS pages delegate to, and the `session-manager-plugin`'s own source for the one question no
  page answers.
- **[Claude] The space side needs seven names, and `sandbox/egress/` declares all seven.** The SMUS
  isolated-VPC table, read against the slice:

  | vendor row | service token | where the estate has it |
  |---|---|---|
  | STS | `sts` | `core_services` |
  | SSM | `ssm` | `extra_services`, 6c 5.5 |
  | SSM-Messages | `ssmmessages` | `extra_services`, 6c 5.5 |
  | SM Studio | `sagemaker.studio` | `extra_services`, Stage 3 |
  | SM Runtime | `sagemaker.runtime` | `extra_services`, Stage 3 |
  | SM API | `sagemaker.api` | `extra_services`, Stage 3 |
  | DataZone | `datazone` | `extra_services`, back at 6c 5.2 |
  | DataZone FIPS | `datazone-fips` | **not declared, not needed** — a compliance variant |

  The SageMaker AI guide's private-subnet page adds only `ssm` and `ssmmessages` *"in addition to the
  standard set"*. **`ec2messages` is on neither page** — 6c 5.5's trio was two-thirds this channel's
  answer; the third entry serves the probe hosts, which is the reason it was added. **No slice edit.**
- **[Claude] The endpoint policy already carries the vendor's recommended branch.** AWS's page asks
  for `aws:PrincipalIsAWSService: true` on the `ssm` and `ssmmessages` endpoints, because the space's
  SSM registration is made by an AWS service principal that carries no `aws:PrincipalOrgID`.
  `vpc-egress`'s policy has had exactly that second statement (`AllowAWSServicePrincipals`) since
  Stage 3, for flow-log delivery — so the registration passes statement 2 rather than dying at
  statement 1, and a refusal at the endpoint is **not** one of 7.4's failure modes.
- **[Claude] The laptop side needs five names and the tunnel plane is `open`.** The SageMaker AI
  guide's local prerequisites: `ssm.<region>.amazonaws.com`, `ssm.<region>.api.aws`,
  `ssmmessages.<region>.amazonaws.com`, `ec2messages.<region>.amazonaws.com` — plus
  `api.sagemaker.<region>.amazonaws.com`, which Methods 2 and 3 call from the laptop for
  `StartSession` itself. Since the 2026-09-07 decision the tunnel plane refuses nothing, so the list
  is a diagnosis aid, not an ACL edit. **What is left is whether each program honours the proxy:**
  `aws` does (botocore). `session-manager-plugin` dials with gorilla's `websocket.DefaultDialer`,
  whose `Proxy` field is `http.ProxyFromEnvironment` — read from `websocketutil.go`, not measured —
  so it honours `HTTPS_PROXY` **when the variable reaches its process**. That is the catch: Method 1's
  deep link opens VS Code from the browser, and a macOS app opened that way inherits no shell
  environment (issue #67's neighbour), so the plugin dials `ssmmessages` directly, the WireGuard host's
  FORWARD chain rejects it, and the symptom is a **timeout** (Lesson 55). Method 3 from a terminal
  that exported the variables is the only method whose process tree the user controls. Written into
  7.1 and 7.5 so the first timeout is diagnosed as the environment and not as the endpoint set.
- **[Claude] Three requirements the pages carry that the step did not ask about**, each checked
  against the estate the same sitting:
  - **≥ 8 GB of memory**, and `ml.t3.medium` — the estate's default and its only measured Studio
    price — is named **unsupported**. `ml.t3.large` and `ml.m5.large` are inside
    `sagemaker-denies`' ceiling, and **neither is priced** in `PRICING.md` §8: a measurement owed
    before 7.3, not an estimate (Lesson 6).
  - **SMD ≥ 2.7, or a BYOI carrying `curl`/`wget`, `unzip`, `tar`, `gzip`** — `images/base/` is
    `sagemaker-distribution:4.3.0-cpu` and installs `curl` and `unzip`; and **TIP must be off** —
    delivered `false` and non-editable by 6a decision 2, which named this feature as its reason.
  - **The VS Code server is downloaded by the space**, from `update.code.visualstudio.com` and
    `vscode.download.prss.microsoft.com` (extensions: `marketplace.visualstudio.com`,
    `*.gallerycdn.vsassets.io`). The vendor's private-subnet answer is an HTTP proxy with those names
    allowed — on this estate a **compute-plane widening**, the plane the user's rule keeps
    restricted. Two shapes avoid it: VS Code's `remote.SSH.localServerDownload = always` with
    `remote.downloadExtensionsLocally = true` (the laptop downloads on the open plane and pushes
    through the SSH tunnel), and AWS's pre-packaged tarball installed by a lifecycle configuration
    from S3. Recorded as **decision due 5**, recommended: the client settings.
- **[Claude] The pages re-frame 7.2.** The SMUS
  guide names the **project role** as the principal that must hold `StartSession`, and says AWS's
  managed policy *"has already been updated to provide access for the Spaces they own"* —
  conditioned on `AmazonDataZoneProject` and `datazone:userId`, the same two tags as the estate's
  denies, in **Allow** form, on the principal that makes the call. Three consequences:
  - **The method decides the perimeter.** With the deep link the portal makes the call server-side as
    the project role — `DenyControlPlaneOffVpn` never sees it, the portal is reachable off-VPN
    (INT-16), the data channel is a token-bearing WebSocket — so **that method is usable entirely off
    the VPN**, and 7.5's expected reading (*the proxy's Elastic IP as `sourceIPAddress`*) is wrong for
    it: the address will be AWS's. With SSH or the Toolkit the laptop's credentials call it and the
    VPN statement applies.
  - **The persona pair would deny everything, not scope.** A persona's SSO session carries no
    `AmazonDataZoneProject` or `datazone:userId` principal tag, so `StringNotEquals` against an
    unresolvable variable is true for every space. The guard `policies-sagemaker.tf` describes —
    *"a deny is what survives someone else granting it"* — is a kill-switch, not a scoping.
    The 2026-09-07 morning reading said *granted by nothing*; the precise sentence is **scoped by
    AWS's Allow on the project role if that policy is attached, and by nothing of ours**.
  - **No method is both VPN-bound and scoped today.** Decision due 4 re-framed: choose the method
    first, after 7.4/7.5 read each one's caller and address. Recommended if VPN-only is to be true of
    this channel: Method 3, a tag-scoped Allow on the persona sets keyed on something a persona session
    carries (the vendor's ABAC example uses `IDC_UserName` through Identity Center's attributes for
    access control; the one space is tagged by hand at 7.3), the pair rewritten to that key, and
    `StartSession` **denied on the D13 boundary** so the deep link's path closes.
- **[Claude] One reading not taken**: whether the Sandbox project
  role actually carries AWS's conditioned Allow — `list-attached-role-policies` and the inline
  documents, as `awsds-infra-sandbox-1`. The SSO session had expired; the user was asked for the
  sign-in (infrastructure user, `Sandbox`, `InfrastructureAccess`). It decides whether the deep-link
  path is *AWS-scoped* or *unscoped*, and nothing above changes with the answer except that word.

## 2026-09-07 — the session audited, the documentation swept for 6b/6c, and the plans re-cut

*Done at the user's request after 7.1, in this order: the transcript against the logs, then every living
document against what 6b and 6c built, then the plans for what remains.*

- **[Claude] The log audit found nothing missing from the session's final stretch** (the messages from
  2026-09-06 23:27 to 2026-09-07 05:13, read from the transcript): 6.1's four readings verbatim, the
  client-plane inversion, issue #67, the ULA, Lessons 55-58, 2.6/2.4, 6.7 and this stage's first readings
  each have a section in the 6c or 6d log. What said less than the repository knew were the **living
  documents**, not the logs.
- **[Claude] Twenty-five files corrected in the sweep**, found by three regex families (network terms,
  account terms, plane and remote-IDE claims) over every non-historical document. `conventions.md` §6
  still put a NAT in every `egress/`, the WireGuard host *and* a NAT instance in `sandbox/vpn/`, the
  buildbox in Sandbox, and carried **two `staging/` blocks** — one the migrated tree, one the planned
  target — now merged; `terraform-live/README.md` counted 26 slices, said *"no `staging/`"* and kept the
  VPN anchors in `sandbox/foundation/`; the root README pointed at `sandbox/vpn/peers.auto.tfvars`;
  GLOSSARY, `architecture.md` (the tree, the four roles) and `institutional-delta.md` still had four
  environments and a Development account; PRICING and `cost-model.md` carried the design-A hour and eight
  zones; `AWS_STATE.md`'s *"no Staging"* and *"one NAT per account"* rows stood unstruck; INT-21 read
  *"half built"*; `vpn.md` still said IPv6 was *"deliberately black-holed"* — Lesson 56's own sentence,
  in the runbook that lesson came from; the scp-battery and terraform-changes runbooks and Stage 11 named
  `awsds-infra-dev`; D15, D36 and D38 kept predictions as facts (`pages.internal` *"stands"*, *"three NAT
  gateways to destroy"*); both stage indexes read *not started* for 6c and 6d. Historical prose in the
  stage files and the logs was left alone — those are records.
- **[Claude] Three plans re-cut.** 6c's pass 6 into owned sub-steps — 6.2, 6.4, 6.5, 6.6, each `[user]`
  half named, the union trim and the `removed {}` in their order, `VP-3` widened to every account (it
  reads Production alone today, Lesson 31) — with its Status row taken from *"passes 0 and 1"* to the
  truth and two verifications answered. 6d's step 7 around the method finding: the per-method table,
  7.3-7.9 (`./aws/remote-ide.py` is 7.9), decision due 6 for the names step 3 will produce — **`conda`
  and CRAN are not on the compute plane**, and CodeArtifact needs no Sandbox endpoint because
  `.amazonaws.com` is — and 4.1/4.4 read against the vendor: the **`Workflows` blueprint is the
  provisioned MWAA shape**, not the serverless one D7 chose, and serverless workflows *"run with their
  own execution role and worker"*. Stage 7 against 6c as built: five corrections, the sharpest that the
  proxy has **no TLS listener**, so the leaf 2.4 planned for it is not issued.
- **[Claude] Three vendor pages re-read for the review, and none contradicted the plan**: ECR's
  pull-through page still says the first pull *"may require a route to the internet"* (Stage 7 quotes it
  right; 6c 5.9's measured fallback now ranks first); GitLab Runner's proxy page has the four layers 6.2
  lists; the SMUS blueprint and workflow pages are what re-cut 4.1.
- **[Claude] One script extended for a step that had no instrument**: `./aws/vpn.py --on-host` now prints
  the FORWARD chain (both families) and the nat `POSTROUTING` counters, so 6c 6.4 reads the REJECT
  rule's packet count across the user's attempt — the only place that refusal is legible (Lesson 55).
  Eighteen read commands; the ban list is unchanged.

## 2026-09-07 — the pending reading, two prices, and the space-path ceiling removed at the user's request

*After the sign-in (infrastructure user, `Sandbox`, `InfrastructureAccess`). Everything below is a read
except the Terraform change, which is authored, tagged and planned — and not applied.*

- **[Claude] The project role's policies — the reading 7.1 left pending.**
  One DataZone role in Sandbox, `datazone_usr_role_<project>_<env>`, under the boundary
  **`awsds-sandbox-project-boundary`** (D13's; `get-role`), with three AWS managed policies and no inline
  document: `SageMakerStudioProjectUserRolePolicy`, `SageMakerStudioProjectRoleMachineLearningPolicy` and
  the Bedrock knowledge-base service-role policy. **The second carries
  `AllowStartSessionForSpaceRemoteConnection`** — `Allow sagemaker:StartSession` on `space/*`, conditioned
  on `aws:ResourceTag/AmazonDataZoneProject = ${aws:PrincipalTag/AmazonDataZoneProject}` and
  `aws:ResourceTag/AmazonDataZoneUser = ${aws:PrincipalTag/datazone:userId}` — the vendor's page, verbatim,
  on the principal that makes the call. The role's own tags carry the project, domain, environment,
  `AmazonDataZoneBlueprint=Tooling`, the Spaces domain id and the VPC; the *principal* tags the conditions
  read come from the session SMUS opens, not from these. Nothing in 7.1's conclusions changes: the
  deep-link path is **AWS-scoped**, and by nothing of ours.
- **[Claude] The domain and its one space**: one SageMaker AI domain (`SageMakerUnifiedStudio-<project>-<env>-dev`,
  `InService`), one JupyterLab space at **`ml.t3.medium`**, **`RemoteAccess: DISABLED`**, owned by the
  user's profile. The field 7.3 toggles exists per space and reads back.
- **[Claude] Two prices measured** (Price List Query API, `AmazonSageMaker`, `us-west-2`; `ml.t3.medium`
  read beside them as the control and it returned the 0.050 `PRICING.md` already carries):
  **`ml.t3.large` 0.100/h**, **`ml.m5.large` 0.115/h**, JupyterLab and Code Editor identical;
  `sa-east-1` 0.161 (JupyterLab only — the offer has no Code Editor row for `t3.large` there) and 0.184.
  Two rows in `PRICING.md` §8; 7.3's pricing sub-step closed.
- **[Claude] Identity Center's ABAC pages read for decision 4**: attributes for access control are
  enabled on the instance (`CreateInstanceAccessControlAttributeConfiguration`, or **Settings → Attributes
  for access control**), a key is mapped to a value from the identity store, and it arrives in the account
  as a **session tag** readable as `aws:PrincipalTag/<key>` in every IAM policy type. The mechanism the
  `IDC_UserName` recommendation needs exists, and it is a console act in the Identity account.
- **[user] The instance-type ceiling no longer reaches spaces.** Asked mid-session: *"não colocar mais
  nenhum limite no tipo de instância que o usuário pode criar via Code Spaces"*. **[Claude]**
  `sagemaker-denies`' `DenySageMakerInstanceCeiling` moved from `Action: sagemaker:*` to **`NotAction:
  CreateApp, CreateSpace, UpdateSpace`** — the reach stays bounded by the key (a request carrying no
  `sagemaker:InstanceTypes` is untouched by `ForAnyValue`, as before) and now excludes the three calls
  that create or resize a space's app; jobs, endpoints and notebook instances keep the list. Read as
  *spaces exempt, jobs kept* — the user's sentence names spaces; dropping the ceiling entirely is one
  statement fewer if that is what was meant. **Simulated before it was tagged** (`simulate-custom-policy`,
  ten cases): `CreateTrainingJob`/`CreateProcessingJob` at `ml.p4d.24xlarge`/`ml.g5.xlarge` →
  **explicitDeny**, the same at `ml.m5.large` → allowed; `CreateSpace`/`UpdateSpace`/`CreateApp` at p4d/g5
  → **allowed**; `ListSpaces`, `DescribeDomain`, `s3:ListAllMyBuckets`, `glue:GetDatabases` with no key →
  allowed. Tagged **`sagemaker-denies-v0.2.0`** and **`sagemaker-prereqs-v0.4.0`** on the same commit (the
  boundary composes the denies by relative path, so its tag moves too); both callers bumped in the
  second commit; **plans read `0 to add, 6 to change, 0 to destroy`** in `identity/sso/` (the six persona
  sets, in place) and **`0 to add, 1 to change, 0 to destroy`** in `sandbox/sagemaker/` (the boundary
  policy, in place), the diff being the one statement. **Not applied** — the two applies (`identity/sso/`
  as `awsds-infra-identity`, `sandbox/sagemaker/` as `awsds-infra-sandbox-1`) wait for the word. **What it
  gives up**: an `ml.p4d` Code Editor space bills USD 30+/h and D12's budget notifies nobody;
  the Tooling idle shutdown bounds an idle space and nothing bounds a busy one.

## 2026-09-07 — the two applies, authorized in chat, and the ceiling read back from both objects

- **[Claude⚡] `identity/sso/` applied as `awsds-infra-identity`**: the six persona inline policies
  modified in place (`Modifications complete` on all six, 7-9 s each); re-plan **`No changes`**.
- **[Claude⚡] `sandbox/sagemaker/` applied as `awsds-infra-sandbox-1`**: `Apply complete! Resources: 0
  added, 1 changed, 0 destroyed` — the boundary policy `awsds-sandbox-project-boundary`, now at
  version **v2**; re-plan **`No changes`**.
- **[Claude] Read back from the live objects, not from the plan**: `get-policy-version` on the boundary's
  default version shows `DenySageMakerInstanceCeiling` as `Deny` with `NotAction`
  `[UpdateSpace, CreateSpace, CreateApp]` and the seven-type list unchanged;
  `get-inline-policy-for-permission-set` on all seven sets shows the same shape in the **six** persona
  sets and no ceiling statement in `AWSServiceCatalogEndUserAccess`, as before. `./aws/studio.py` reads
  **0 FAILED** — `US-8` all three blueprint-provisioned roles bounded, `US-9` both Sids in all six sets,
  `US-10` zero running apps; the seven persona and `ctadmin` profiles it could not authenticate are
  other `sso-session`s with no token (section 10), not findings.
- **What changed for a data scientist**: a Code Editor or JupyterLab space may now be
  created or resized at any `ml.*` type — from the portal (the project role, under the boundary) or by
  API (the persona set) — while a training, processing, tuning or transform job, an endpoint config or a
  notebook instance still refuses a type outside the seven.

## 2026-09-08 — the first working session under the proxy: 3.2 closed, 3.1 half taken, 3.3 read

*The user asked whether the plan anywhere tested a JupyterLab space's internet through the proxy, and
then ran the test the same night. Nothing was raised for it: `./scripts/slices.py status` read
`production/vpn` **UP**, `production/proxy` **UP**, `sandbox/egress` **UP** (27 resources), burn
**0.2040 USD/h**. The variables were exported by hand in the space's terminal — the durable delivery is
still 2.2's `ContainerEnvironmentVariables`, unapplied — and the space runs the **stock** image, not the
house image, which is why 3.1 is half taken rather than done.*

### [user] The terminal, verbatim

*(The `NO_PROXY` export carried the 28-entry value read from `terraform output -raw no_proxy` on
`sandbox/egress`; the identity output's account id and role ARN are elided here, per this folder's rule.)*

```
sagemaker-user@default:~$ curl https://pypi.org
curl: (6) Could not resolve host: pypi.org
sagemaker-user@default:~$ export no_proxy="$NO_PROXY" http_proxy=http://proxy.awsds.internal:3128 https_proxy=http://proxy.awsds.internal:3128 HTTP_PROXY=http://proxy.awsds.internal:3128 HTTPS_PROXY=http://proxy.awsds.internal:3128
sagemaker-user@default:~$ curl -s -o /dev/null -w '%{http_code}\n' --max-time 20 https://pypi.org/
200
sagemaker-user@default:~$ curl -s -o /dev/null -w '%{http_code}\n' --max-time 20 http://example.com/
403
sagemaker-user@default:~$ curl -s -o /dev/null -w '%{http_code}\n' --max-time 10 --noproxy '*' https://pypi.org/
000
sagemaker-user@default:~$ getent hosts sts.us-west-2.amazonaws.com && aws sts get-caller-identity
10.20.32.164    sts.us-west-2.amazonaws.com
{
    "UserId": "AROA47P7U4BDOUDA4B63F:SageMaker",
    "Account": "<elided>",
    "Arn": "arn:aws:sts::<account>:assumed-role/datazone_usr_role_<project>_<env>/SageMaker"
}
sagemaker-user@default:~$ pip download --no-deps -d /tmp/proxytest requests
Collecting requests
  Downloading requests-2.34.2-py3-none-any.whl.metadata (4.8 kB)
Downloading requests-2.34.2-py3-none-any.whl (73 kB)
Saved /tmp/proxytest/requests-2.34.2-py3-none-any.whl
Successfully downloaded requests
sagemaker-user@default:~$ curl -s -o /dev/null -w '%{http_code}\n' --max-time 20 http://repo.anaconda.com/pkgs/main/noarch/repodata.json
403
sagemaker-user@default:~$ curl -s -o /dev/null -w '%{http_code}\n' --max-time 20 http://cloud.r-project.org/src/contrib/PACKAGES
403
sagemaker-user@default:~$ curl -sL -o /dev/null -w '%{http_code}\n' --max-time 30 https://github.com/psf/requests/archive/refs/tags/v2.32.3.tar.gz
000
```

### [Claude] 3.2 is closed, and by two channels that do not share a failure mode

- **CloudTrail, from inside the account.** The `sts:GetCallerIdentity` the user typed
  (`aws-cli/2.36.31 … md/command#sts.get-caller-identity`, 03:49:25Z) carries **`vpcEndpointId`
  `vpce-0f5adbfef0071b8e5`** — confirmed by `describe-vpc-endpoints` as `com.amazonaws.us-west-2.sts`,
  Interface, private DNS on — `sourceIPAddress` **10.20.66.132** (the app ENI) and
  `clientProvidedHostHeader` `sts.us-west-2.amazonaws.com`, by the project role's `SageMaker` session.
  With `HTTPS_PROXY` set, the AWS call did **not** go to Squid: the 4d defect shape has not returned.
- **The proxy's own access log, from the other side.** The session's window carries **no AWS name at
  all**. An absence is weak evidence on its own and is not weak here: had `NO_PROXY` failed,
  `sts.us-west-2.amazonaws.com` would be a `CONNECT` line beside the others, because `.amazonaws.com`
  **is** on the `sandbox-foundation` plane — the proxy would have permitted it, and the call would have
  arrived carrying neither `aws:SourceVpc` nor `aws:SourceVpce`.
- `getent hosts` returning **10.20.32.164** for `sts` is the same address 6c step 6.2 recorded on
  2026-09-07 from a restarted space — an unplanned cross-check on the endpoint set.

### [Claude] 3.3 — what the proxy saw, and the GitHub redirect confirmed by name

`./aws/proxy.py --on-host` (authorized in chat; `ssm:SendCommand`) read **`PX-1`, `PX-2`, `PX-3`, `PX-5`
`pass`, `PX-4` the standing note** — five planes, entry for entry, the render current. The report does
not carry the access log, so the log group was read directly (`filter-log-events` on
`/awsds/prod/proxy`, `awsds-infra-prod`):

```
2026-09-08T03:48:58+0000 10.20.66.132 CONNECT pypi.org:443 200 TCP_TUNNEL
2026-09-08T03:49:10+0000 10.20.66.132 GET http://example.com/ 403 TCP_DENIED
2026-09-08T03:49:34+0000 10.20.66.132 CONNECT pypi.org:443 200 TCP_TUNNEL
2026-09-08T03:49:35+0000 10.20.66.132 CONNECT files.pythonhosted.org:443 200 TCP_TUNNEL
2026-09-08T03:49:35+0000 10.20.66.132 CONNECT pypi.org:443 200 TCP_TUNNEL
2026-09-08T03:49:44+0000 10.20.66.132 GET http://repo.anaconda.com/pkgs/main/noarch/repodata.json 403 TCP_DENIED
2026-09-08T03:49:48+0000 10.20.66.132 GET http://cloud.r-project.org/src/contrib/PACKAGES 403 TCP_DENIED
2026-09-08T03:49:53+0000 10.20.66.132 CONNECT codeload.github.com:443 403 TCP_DENIED
2026-09-08T03:49:53+0000 10.20.66.132 CONNECT github.com:443 200 TCP_TUNNEL
```

- **The redirect trap is now measured on a third source plane.** `github.com` is on the list and answered
  `200`; the release tarball redirects, and `codeload.github.com` — a name nobody put on any plane — was
  refused in the same second. Same shape as `public.ecr.aws` → CloudFront (2026-09-06, a build host),
  and the same remedy: read the new name out of this log, never widen to the namespace.
- **The `403`s are legible because the refused probes used `http://`** — over `https` the refusal is a
  CONNECT refusal and `%{http_code}` reads `000`, which is exactly what the tarball line returned to the
  user while the proxy was logging a named `403`.
- **The source address in every line is the app ENI, 10.20.66.132** — a spoke reaches 3128 over the
  peering, un-masqueraded, so the log is per-workload the same way the tunnel's is per-device.

### [Claude] The reading that is weaker than it looks

`curl --noproxy '*' https://pypi.org/` returned `000`, and the step wanted that read as *no default
route*. It is not: the user's **first** command, before the proxy variables were exported, returned
**`curl: (6) Could not resolve host: pypi.org`** — the Sandbox DNS Firewall, whose allow-list is the four
families of 6c step 5.7. So the `000` measured a **resolution** refusal, and the absent route was never
reached. Both facts are true — there is no default route, as code — but this measurement cannot separate
them (Lesson 42). **The routing half stays 6c step 6.3's probe**, which uses `checkip.amazonaws.com`: a
name inside `*.amazonaws.com`, so it resolves and then has nowhere to go. The `000` is not the route's
proof.

The same reading is the design working: with an explicit proxy the client never resolves the destination
— the name is handed to Squid — which is what allowed the DNS list to fall from 63 entries to 10.

### [Claude] What this closes, and what it does not

| | |
|---|---|
| **3.2** | **Closed** — two channels, above |
| **3.3** | **Read for this session** — the nine lines above; `PX-1`/`PX-2`/`PX-3`/`PX-5` `pass` |
| **3.1** | **Half taken.** Python measured end to end (`pip`, index **and** file host); `conda` and CRAN refused **by name**, which is decision due 6's evidence. **`uv`, `Pkg` (Julia) and R were not run** — a `curl` to a package host is a network reading, not a package manager's. And this was the **stock** image: 3.1 is written to be taken in the house image, where Julia and R are image-delivered, so the ecosystems that matter most to it are exactly the ones still owed |
| **3.4** | **Untouched.** The DataZone agent, the S3 Access Grants plugin and Amazon Q run in the server's process tree, which saw no `export` of the user's |
| **2.2** | Still the durable path. Everything above dies with the shell |

---

## 2026-09-08 — the second sitting: two components that never saw the proxy, and step 8

*The user kept working in the space after the entry above and hit two failures that look like the
allow-list and are not. Both were run by the user; the readings, the plane entry and the plan edits are
Claude's. Nothing was applied.*

### [user] `apt`, and the two runs whose identity is the measurement

*(The `Ign:` block repeats three times in each run — `apt`'s own retries. Elided as `[…]`; nothing else
is removed.)*

```
sagemaker-user@default:~$ sudo apt update
Ign:1 http://security.ubuntu.com/ubuntu noble-security InRelease
Ign:2 http://archive.ubuntu.com/ubuntu noble InRelease
Ign:3 http://archive.ubuntu.com/ubuntu noble-updates InRelease
Ign:4 http://archive.ubuntu.com/ubuntu noble-backports InRelease
[…]
0% [Working]^C
```

Then the six proxy variables were exported in that same shell — the 28-entry `NO_PROXY` and the four
`http_proxy`/`https_proxy` spellings — and the command was run again:

```
sagemaker-user@default:~$ sudo apt update
Ign:1 http://security.ubuntu.com/ubuntu noble-security InRelease
[…]
Err:2 http://archive.ubuntu.com/ubuntu noble InRelease
  Could not resolve 'archive.ubuntu.com'
Err:3 http://archive.ubuntu.com/ubuntu noble-updates InRelease
  Could not resolve 'archive.ubuntu.com'
Err:4 http://archive.ubuntu.com/ubuntu noble-backports InRelease
  Could not resolve 'archive.ubuntu.com'
Err:1 http://security.ubuntu.com/ubuntu noble-security InRelease
  Could not resolve 'security.ubuntu.com'
Reading package lists... Done
[…]
W: Some index files failed to download. They have been ignored, or old ones used instead.
```

### [Claude] What that proves: the export changed nothing

`archive.ubuntu.com` and `security.ubuntu.com` **are** on `proxy_allow_sandbox` — they have been since
6c step 4.9. So this is not the allow-list. It is not the proxy at all: the message is `Could not
resolve`, and **an explicit-proxy client never resolves the destination** — it hands the name to Squid.
A resolution attempt is therefore proof that `apt` was not using a proxy, and the refusal came from the
Sandbox DNS Firewall, whose ten entries are four families that do not include Ubuntu's archives and by
design never will.

**Why the export did not help: the two runs are identical.**
`sudo` on Ubuntu defaults to `env_reset`, and `http_proxy` is not in its `env_keep`: the variables were
stripped at the `sudo` boundary and `apt` ran with a clean environment. Not "the proxy failed" — *the
process never saw one*. This is the same class as 6c 5.8's *"the host is told in four places"*, arriving
on the notebook side, and it revises **2.2**: `ContainerEnvironmentVariables` sets a *process*
environment, which is exactly what `sudo` discards.

### [user] The repair, first attempt, using `apt`'s own option rather than the environment

```
sudo apt -o Acquire::http::Proxy="http://proxy.awsds.internal:3128" -o Acquire::https::Proxy="http://proxy.awsds.internal:3128" update
Hit:1 http://archive.ubuntu.com/ubuntu noble InRelease
Get:2 http://security.ubuntu.com/ubuntu noble-security InRelease [126 kB]
Get:3 http://archive.ubuntu.com/ubuntu noble-updates InRelease [126 kB]
Get:4 http://archive.ubuntu.com/ubuntu noble-backports InRelease [126 kB]
Get:5 http://security.ubuntu.com/ubuntu noble-security/main amd64 Packages [1240 kB]
Get:6 http://archive.ubuntu.com/ubuntu noble-updates/restricted amd64 Packages [1902 kB]
Get:7 http://archive.ubuntu.com/ubuntu noble-updates/universe amd64 Packages [2151 kB]
Get:8 http://archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages [1562 kB]
Get:9 http://security.ubuntu.com/ubuntu noble-security/restricted amd64 Packages [1791 kB]
Get:10 http://security.ubuntu.com/ubuntu noble-security/universe amd64 Packages [1530 kB]
Fetched 10.6 MB in 3s (3608 kB/s)
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
41 packages can be upgraded. Run 'apt list --upgradable' to see them.
```

**10.6 MB at 3608 kB/s through the proxy** — the OS-package half of the compute plane, exercised for the
first time. `-o Acquire::http::Proxy` needs no environment and no sudoers change, which is why it is the
*test*; the durable form is `/etc/apt/apt.conf.d/01proxy` in the house image, plus a sudoers `env_keep`
so that a person's exported variables survive `sudo` for everything that is not `apt`. Both are now
2.2's.

**One incidental fact**: the packages are **`amd64`** — the only architecture reading this estate has
taken from inside a space, and it contradicts a string in the next section.

### [user] A Code Editor space, nothing configured, failing on its own startup

*A different space, a different app type, no proxy variables set anywhere. The user was installing the
`Anthropic/claude-code` extension. Excerpted — the `[Network]` failures are numbered `#69` through `#74`
and only three are kept.*

```
2026-09-08 12:21:23.328 [info] [Window] Resolving connection token (…studio.us-west-2.sagemaker.aws)...
2026-09-08 12:21:36.742 [info] [Window] Auto updating outdated extensions. amazonwebservices.amazon-q-vscode, amazonwebservices.aws-toolkit-vscode, ms-python.python, ms-toolsai.jupyter
2026-09-08 12:22:13.453 [error] [Window] An unknown error occurred. Please consult the log for more details.
2026-09-08 12:22:24.584 [info] [Window] Auto updating outdated extensions. amazonwebservices.amazon-q-vscode, amazonwebservices.aws-toolkit-vscode, ms-python.python, ms-toolsai.jupyter
2026-09-08 12:22:27.173 [error] [Network] #69: https://open-vsx.org/vscode/asset/Anthropic/claude-code/2.1.263/Microsoft.VisualStudio.Code.Manifest?targetPlatform=alpine-arm64 - error GET Failed to fetch
2026-09-08 12:22:27.654 [error] [Window] Error: getaddrinfo ENOTFOUND open-vsx.org
    at GetAddrInfoReqWrap.onlookupall [as oncomplete] (node:dns:122:26)
2026-09-08 12:22:27.666 [error] [Window] getaddrinfo ENOTFOUND open-vsx.org: Error: getaddrinfo ENOTFOUND open-vsx.org
2026-09-08 12:22:28.120 [error] [Window] Error: getaddrinfo ENOTFOUND open-vsx.org
```

Six `[Network]` failures, **four** `getaddrinfo ENOTFOUND open-vsx.org`, and the socket to the space
itself connected in 721 ms — the space works; its gallery does not.

### [Claude] Which side asked, settled by the shape of the error

The candidates are the **space's** VS Code server and the **laptop's** browser, and they resolve through
different resolvers. The laptop's DNS goes down the tunnel to `10.31.0.2`, which is `VPC-Networking`'s
resolver — and **`production/egress` leaves `dns_firewall` at its default `false`**, the module's own
variable saying *"false in the hub, which must resolve everything the proxy is asked to fetch"*. So a
laptop **resolves `open-vsx.org` successfully**; under the monitored profile it would then be *rejected*
by the host's FORWARD chain, and under split-tunnel it would simply work. Neither of those is
`ENOTFOUND`.

Only the Sandbox VPC has a resolver that answers this way. **The space asked.** `/awsds/sandbox/dns-firewall`
(30-day retention, the rule action beside the name) turns that from an argument into a record, and that
reading is step 8.2.

**The failure is not the allow-list.** `ENOTFOUND` means the server resolved the name itself,
which an explicit-proxy client never does — the same reading as `apt`, one layer up. Two components, one
cause: **no proxy in the process**. That is a cheaper repair than *"the component has no proxy support"*,
and the two have different fallbacks (D38's endpoint, then the per-VPC NAT contingency), only one of
them expensive.

**And the failing extensions are AWS's own.** `amazonwebservices.amazon-q-vscode` and
`amazonwebservices.aws-toolkit-vscode` update themselves at every space start. **Every Code Editor space
in this estate produces this failure, in silence**, and reads as a broken IDE rather than as a policy.

**One string is unexplained.** The requests asked for
`targetPlatform=alpine-arm64`; the JupyterLab space an hour earlier fetched `amd64` Ubuntu packages, and
the SageMaker Distribution image is not Alpine. It is more likely VS Code's own fallback than a fact
about the space, but nothing here measured it — `uname -m` and `/etc/os-release` from that terminal
settle it, and that is step 8.7. Recorded as a **string, not a finding** (Lesson 38).

### [Claude] What was authored, and none of it is applied

| | |
|---|---|
| `hub-anchors.tf` | **`open-vsx.org` added to `proxy_allow_sandbox`** (20 → 21 names) with the reasoning inline: why a gallery is the same class of path as `pypi.org`; why **this entry alone changes nothing** while the server has no variables; that the **asset host is unread** and, if the download fails after the manifest succeeds, its name is a `403` in `/awsds/prod/proxy` exactly as `public.ecr.aws` → CloudFront was; and that it propagates to `production-foundation` by the derivation — right today, and Lesson 51's fork condition named. `terraform fmt` clean, `terraform validate` **Success**, no `dstdomain` collision (there is no `.open-vsx.org` sibling) |
| Stage file | **Step 8 added** — seven sub-steps, 8.1 already done. 3.1 carries `apt`; 3.4 carries the gallery and hands it to step 8; **2.2 grew two image-side files**; decision due 6 records `open-vsx.org` as **taken by the user**, with `conda` and CRAN still open; the risk row's diagnosis order revised |
| Not done | **The apply.** A list edit reaches the host on the State Manager half-hour with no host replacement, so `PX-3` will read red between the two — expected, and 8.3 says to read it twice |

### [Claude] The decision the user took, and the qualifier it puts on the one that remains

`open-vsx.org` is allowed, on the user's instruction in this sitting. The argument is symmetry rather
than convenience: this plane already carries five package indexes, and an extension gallery is the same
kind of channel. Refusing it would not have been a narrower perimeter — it would have been the same
perimeter with one ecosystem missing for no stated reason.

Decision due 6 is written as *"every `403` the proxy
logs is a name to allow or a loss to record"*, and this name **never produced a `403`**: it failed at
resolution, upstream of the proxy, and the proxy's log has no line for it at all. So that decision's
instrument reads a **floor**, not the whole list — a missing name can fail without ever reaching the
log, and the second instrument for it is `/awsds/sandbox/dns-firewall`.

---

## 2026-09-08 — the third sitting: the attribution recorded, and the build plane stops being an allow-list

*The user read `hub-anchors.tf`, reported three more measurements from the JupyterLab space (Rust and
crates installed, GitHub cloned, random sites refused), asked a mechanism question about CNAMEs, and then
took a decision about the build plane. The readings, the code and the plan edits are Claude's; the decision
is the user's. **Nothing was applied.***

### [Claude] The mechanism question, answered — a CNAME is invisible to this filter, a redirect is not

The user asked whether the proxy allows a listed name whose DNS resolves into some CDN. **Yes, and the
reason is that Squid never looks.** `dstdomain` matches the hostname the client **requested** — the
`Host:` header, or the target of a `CONNECT` — and then Squid resolves that name itself and connects. No
CNAME chain is evaluated anywhere in the estate. So:

| what the client asks for | what Squid sees | outcome |
|---|---|---|
| `static.crates.io`, which is a CNAME into a CDN | `static.crates.io` | **allowed** — the CDN's name never appears |
| `github.com`, for a clone | `github.com` | **allowed** |
| `github.com` → **HTTP 302** → `codeload.github.com` | two requests, two names | first allowed, **second refused** (measured 3.1) |
| `public.ecr.aws` → **HTTP redirect** → a CloudFront distribution | two names | the second had to be listed by name (6c 5.8) |

**A CNAME and an HTTP redirect look alike from the outside and are opposite here.** A CNAME is resolution,
which this filter does not perform; a redirect is a new request with a new name, which is the only thing
this filter reads. The old DNS Firewall had it the other way round — it evaluated chains and needed
`TRUST_REDIRECTION_DOMAIN`, and never met a redirect at all (Lesson 53).

**One consequence**: because the control is *which names may be
requested*, an allowed CDN host is a front for whatever that CDN serves. D38 §6 already records domain
fronting through an allowed CDN as an accepted residual, in Stage 11's threat model.

### [Claude] 8.2 taken — `/awsds/sandbox/dns-firewall`, 2026-09-08 15:10-15:40 UTC, 358 events

`storedBytes` read **0** for this group and the streams were live; the field lags by hours, and a listing
of streams is the reading that settles it. The window covers both spaces.

| name | action | queries | source |
|---|---|---|---|
| `open-vsx.org.` | **BLOCK** | 8 | `10.20.65.56` |
| `idetoolkits.amazonwebservices.com.` | **BLOCK** | 20 | `10.20.65.56` |
| `idetoolkits-hostedfiles.amazonaws.com.` | *allowed* | 13 | `10.20.65.56` |
| `api.github.com.` | **BLOCK** | 12 | `10.20.65.56` |
| `raw.githubusercontent.com.` | **BLOCK** | 12 | `10.20.65.56` |
| `pypi.org.` | **BLOCK** | 8 + 8 | both spaces |
| `archive.ubuntu.com.` · `security.ubuntu.com.` | **BLOCK** | 4 each | `10.20.16.8` |
| `s3.us-west-2.amazonaws.com.` · `datazone.us-west-2.api.aws.` · `sts…` | *allowed* | 33 · 8 · 4 | `10.20.16.8` |

**8.2 is answered as predicted: the space asked.** `10.20.65.56` is a Sandbox address, and the ENIs are
gone (the spaces were stopped), so the two sources are named by their behaviour rather than by a lookup —
unambiguously: one queried `open-vsx.org`, `idetoolkits` and `api.github.com` (the **Code Editor**), the
other `archive.ubuntu.com`, `pypi.org`, `datazone` and the projects bucket (the **JupyterLab** space).

**Three names nobody had listed, and one of them is a domain this estate had not noticed:**

- **`idetoolkits.amazonwebservices.com` — `amazonwebservices.com` is not `amazonaws.com`.** A different
  registrable domain, AWS's, and `.amazonaws.com` on the plane does not cover a byte of it. Beside it in
  the same log, `idetoolkits-hostedfiles.amazonaws.com` **was** allowed — the two hosts of one feature,
  split across two domains, one covered and one not.
- **`api.github.com` and `raw.githubusercontent.com`.** The plane carries `github.com` as a **bare** name,
  and Squid's `dstdomain` matches a bare name **exactly**. Neither is covered — which is the same reason
  `codeload.github.com` was refused at 3.1, now stated as a property of the entry rather than as an
  incident.

**Two independent confirmations arrived free.** `pypi.org` BLOCK from `10.20.16.8` is the `curl` before
the export in 3.1; `archive.ubuntu.com` and `security.ubuntu.com` BLOCK from the same address is
`sudo apt update`. Both entries above were written from the terminal output alone; the resolver's own log
agrees with them.

**Every name is queried twice** — bare, and with `.us-west-2.compute.internal` appended by the VPC search
domain — and both forms are blocked. It doubles the log volume and is not a finding.

### [user] The decision: the build plane is not what the objectives restrict

Reading `proxy_allow_shared`, the user observed that it exists to serve the buildbox, that the buildbox is
today's stand-in for the CI/CD pipeline, and that a pipeline's external access is criticised **by the code
that defines it** rather than by a network list — the pipeline's whole job being to build the image for the
environment that *is* restricted. Decision: **the buildbox reaches the internet through the proxy with no
allow-list**, and `proxy_allow_shared` goes.

**Claude's reading agrees, and adds the practical half.** The list was a treadmill: every base image, every
package source, every registry redirect is a name somebody must read out of `/awsds/prod/proxy` and add.
`d5l0dvt14r5h8.cloudfront.net` was exactly that, and the comment carrying it said so — *"REVISION TRIGGER,
and it is a WHEN rather than an IF"*. A control whose maintenance cost is a refusal nobody can predict,
guarding a host whose real control is elsewhere, is one that gets widened in a hurry by whoever is blocked.

**One caveat was raised and accepted: a plane is a CIDR, not a host.** `10.30.0.0/16` is all of
`VPC-SharedServices` — the buildbox today, the GitLab runners from Stage 7. That is the intent, and it is
inherited by anything else that lands in that VPC for an unrelated reason (Lesson 29). Written into the
`.tf`, into D38 §6 and into the buildbox runbook: a host that should not have the open internet does not
belong in SharedServices.

### [Claude] What was authored

| | |
|---|---|
| `hub-anchors.tf` | `proxy_allow_shared` **deleted** with its CloudFront entry; `proxy_deny_shared = []` in its place; a second map `proxy_deny_by_plane` whose **membership is the mode**, so the merge no longer hard-codes `"allowlist"`. Two new preconditions: a plane in **both** maps fails at plan time; the "plane no peering generates" check reads both key sets |
| `aws/dns-allowlist.py` | The grammar reads **both** plane maps, both **required** — a missing deny map would make an `open` plane read as an allow-list with nothing on it, the exact inversion this parser exists to prevent. **`DN-4` rewritten rather than relaxed**: *"no plane is `open` except the ones a decision names"*, against `OPEN_BY_DECISION` whose values are the **reasons**, printed in the pass line. A new plane going open still fails (Lesson 50). Two stale paragraphs corrected — one still called DN-4 *"information, not a warning"* |
| `D38` §6 | **Amended in place**, dated, with what the amendment does **not** change: the three global denies, the absent default route, the security group's single port, and `sandbox-foundation` staying an allow-list. Plus what moved — a control from the network to code review — and the institutional delta that follows |
| Stage 6d | **Step 9** (six sub-steps), 8.2 closed with the reading, 8.6 re-aimed at the three names, deliverables/validation/decision 6 and a new decision 7 |
| `history.md`, `decisions/INDEX.md`, `institutional-delta.md`, `NETWORK.md`, `vpn.md`, `buildbox.md`, `buildbox/README.md`, `buildbox/main.tf` | the amendment carried to every place that described the build plane as an allow-list |

### [Claude] The readings taken, and the middle state to expect

- **`terraform plan` on `production/networking/`: `0 to add, 1 to change, 0 to destroy`** — the SSM
  parameter, with all four preconditions passing (a precondition failure fails the plan, so this is their
  proof as well).
- **`./aws/dns-allowlist.py`**: `DN-1` pass (20 resolvable names), `DN-2` pass (no `dstdomain` collision),
  **`DN-4` pass** naming both open planes with their reasons. The plane table now reads
  `production-foundation open 0`, `sandbox-foundation allowlist 21`.
- **`DN-3` fails, and its failure is the diff**: `sandbox-foundation: only in code ['open-vsx.org']`;
  `production-foundation: only deployed [the 20 names]`. Exactly the two authored changes and nothing else.

**The middle state to expect after the apply**: `DN-3` green immediately, `PX-3` green up to **half an hour
later** on the State Manager schedule, with no host replacement. A green `DN-3` beside a red `PX-3` is that
window, not a failure.

### [user] Three more friction readings from the JupyterLab space, all as designed

Rust installed and crates fetched (`sh.rustup.rs`, `index.crates.io`, `static.crates.io`,
`static.rust-lang.org` — four of the plane's entries); GitHub repositories cloned (`github.com`); random
sites off the list refused by Squid. Together with `pip` at 3.1 that is **Python, Rust and source** measured
end to end on the compute plane. Still owed by 3.1: `uv`, `Pkg` (Julia) and R, in the house image.

### [Claude⚡] The apply, authorized in chat the same sitting

One apply for steps 8 and 9 — the two edits are the same parameter in the same slice, and applying twice
was the named mistake to avoid. Recipe A, `production/networking/`, `awsds-infra-prod`
(`InfrastructureAccess` on `Production`).

```
aws_ssm_parameter.proxy_allowlist: Modifying... [id=/datascience/prod/proxy/allowlist]
aws_ssm_parameter.proxy_allowlist: Modifications complete after 2s
Apply complete! Resources: 0 added, 1 changed, 0 destroyed.
```

Re-plan: **`No changes. Your infrastructure matches the configuration.`**

**The first link of the chain closed, and the second is owed.** `DN-3` went from the failure that *was*
the diff to `pass — 5 planes, entry for entry`; `DN-1`, `DN-2` and `DN-4` pass beside it, `DN-4` naming
both open planes with their reasons. **Code and parameter agree.** What no reading here can say is what
the proxy is *enforcing*: `PX-3` reads the running `squid.conf` and needs `--on-host`, an
`ssm:SendCommand` — a write API carrying only reads, so it is taken deliberately, and it is worth taking
only once the State Manager half-hour has passed. `PX-1`, `PX-2` and `PX-5` pass against the committed
file; `PX-4` carries its standing note.

**Still owed by step 9**: 9.5, one full build and push across the plane, which is the only thing that
exercises the deleted CloudFront entry's absence.

### [user] The running `squid.conf`, read on the host — the second link closes

*The user ran `./aws/proxy.py --on-host` and then an interactive `start-session`, pasting both files.
Claude verified the rendered list against the deployed parameter by hand, name for name.*

The drop-in's own header carries the timestamp that settles the ordering: **`Rendered
2026-09-09T00:01:22Z`** — the association run at 21:01:22 -03:00, and the parameter was written at
**20:58:42 -03:00**. The render is **after** the apply, by the file's own record rather than by
inference.

```
acl src_production_foundation src 10.30.0.0/16
http_access allow src_production_foundation

acl src_sandbox_foundation src 10.20.0.0/16
acl dst_sandbox_foundation dstdomain .amazonaws.com … github.com open-vsx.org
http_access allow src_sandbox_foundation dst_sandbox_foundation

acl src_tunnel src 10.90.0.0/24
http_access allow src_tunnel
```

| | |
|---|---|
| `sandbox-foundation` | **21 names, same order, same content** as the parameter — diffed, not eyeballed; `open-vsx.org` last |
| `production-foundation` | `dst_production_foundation` **gone**; a **bare** `http_access allow` in its place |
| `d5l0dvt14r5h8.cloudfront.net` | **absent from both files** |
| `squid.conf` part 1-4 | unchanged: `deny to_private` line 1, the port guards, the include, `deny all` last |

**The build plane now renders exactly like the tunnel**: two `open` planes, two bare allows, both sitting
**after** `deny to_private` and the port guards and **before** the backstop. "Open to the internet, never
open to the estate" is not a claim about this change — it is the position of the include in the file.

**One prediction was wrong in its detail.** Claude expected an empty
`dstdeny_production_foundation` ACL. There is none: the renderer emits **no ACL at all** for an empty
list, of either kind. So the observable signature of an `open` plane is `acl src_X` followed by a bare
`http_access allow src_X` — not a `dstdeny_` line, and somebody grepping for one would conclude the
change had not landed.

**A legibility note follows from the same rule.** `production-workloads` and
`staging-foundation` are `allowlist` with empty lists, so they render as **nothing** — they are absent
from the file entirely. On the host, *"a plane that refuses everything"* and *"a plane that does not
exist"* are indistinguishable. The behaviour is right either way (the backstop refuses that source by
name), and the typo case is caught upstream by the `.tf` precondition — but it is why the **parameter**,
not the rendered file, is the source of truth for which planes exist, and why `PX-3` compares the two
rather than reading either alone.

**Step 9's remaining item is 9.5**: one full build and push, the only thing that exercises the deleted
CloudFront entry's absence.

## 2026-09-08 — the fourth sitting: 9.5 exercised, and the allow-list would have refused this build

*The build and the push are the user's hand, in one buildbox session. Every reading below is Claude's,
taken afterwards from the registry and from the proxy's own access log — the user ran nothing to produce
them.*

### [user] The build ran, and both images are in the ECR

> Rodei o build completo das imagens, e publiquei no ECR com a tag v0.1.1

### [Claude] The push, read from the registry rather than from the report

`aws ecr describe-images` on both repositories, profile `awsds-infra-prod`:

| repository | tag | digest | stored | pushed |
|---|---|---|---|---|
| `awsds-prod-ecr-base` | `default-v0.1.1` | `sha256:a4b763a3…1ea6` | 3 959 751 977 B | 22:16:59 -03 |
| `awsds-prod-ecr-dev-env` | `default-v0.1.1` | `sha256:6916fc13…6d13` | 5 636 978 991 B | 22:19:07 -03 |

Both repositories are `IMMUTABLE` and both still carry `default-v0.1.0` from 2026-08-22, so the two tags
are four objects, not two — the digests above are the identity, the tag is the pointer (`SMUS.md`,
"the tag is not the identity").

### [Claude] What the build actually fetched — 196 requests

`/awsds/prod/proxy`, filtered to the build window. **196 requests, all from `10.30.47.211`**, a
`VPC-SharedServices` address — which is the first thing the reading confirms: the source matched
`acl src_production_foundation src 10.30.0.0/16` **by CIDR**, exactly as the plane is defined. 4.67 GiB
in 27 minutes 46 seconds, `00:39:55Z` → `01:07:41Z`.

| destination | req | MiB | on the 21-name list? |
|---|---:|---:|---|
| `d5l0dvt14r5h8.cloudfront.net` | 3 | 3758.5 | only on the deleted `proxy_allow_shared` |
| **`conda.anaconda.org`** | **155** | **368.2** | **no — on no list, of either plane** |
| `julialang-s3.julialang.org` | 1 | 277.2 | yes |
| `storage.julialang.net` | 2 | 222.7 | yes |
| `static.rust-lang.org` | 8 | 145.1 | yes |
| `archive.ubuntu.com` | 11 | 6.5 | yes |
| `security.ubuntu.com` | 5 | 4.5 | yes |
| `public.ecr.aws` | 4 | 0.1 | yes |
| `us-west.pkg.julialang.org`, `pypi.org`, `pkg.julialang.org` | 6 | 0.2 | yes |
| `10.31.0.1` | 1 | 0.0 | the boot probe — **403 `TCP_DENIED`** |

**The first line of the boot log read as the fix intended**: `pypi.org` 200, then `10.31.0.1` 403. The
probe corrected earlier the same day (it had asserted `example.com → 403`, which the amendment
falsified) now measures the control that survives an `open` plane — `deny to_private`, line 1 of
`squid.conf`, above every allow.

**`conda.anaconda.org` is on no allow-list.** Not on `proxy_allow_sandbox`'s 21 names, not on the
`proxy_allow_shared` that used to derive from them, and `.amazonaws.com` does not cover it. It is 155 of
the 196 requests and 368 MiB — and it could have been foreseen: 3.1 recorded on
2026-09-08 that **`conda` and CRAN are refused by name on the compute plane**. Nothing carried that
reading across to the build plane, because on the build plane it had never cost anything.

**So under the design this sitting replaced, this build fails.** The timing says where:

| | |
|---|---|
| `00:42:18` → `00:43:24` | `public.ecr.aws` — the manifest, 4 requests |
| `00:44:24` → `00:45:35` | the CloudFront distribution — **3.76 GiB of layers in 71 seconds** |
| `00:46:36` → `00:56:20` | `conda.anaconda.org` — 155 requests over ten minutes |

The refusal would have landed **one minute after** the 3.76 GiB pull completed, on the step after the one
the old allow-list had been patched for. The deleted comment called its own next revision *"a WHEN rather
than an IF"*, and the when was **the next build**.

The deleted list's CloudFront entry came from a failed `docker pull`, so what had been exercised against
it was the *pull* and nothing beyond: a list believed complete because it was only ever tested to its
first step.

### [Claude] Two readings the log gives away for free

**Squid is caching, and only for `apt`.** `archive.ubuntu.com` and `security.ubuntu.com` are the only
`GET` rows — apt speaks plain HTTP, so the proxy sees whole URLs, and one of the eleven came back
**`304`**. Everything else is `CONNECT`/`TCP_TUNNEL`, opaque by construction. Whatever caching the hub
does for a build, it does for the distro packages only.

**The `open` mode delivered precisely what it promised**: it restricted nothing and recorded everything —
every name, every byte, per request. The plane is not "unmonitored", it is *monitored instead of
restricted*.

### [Claude] The rebuild is the same recipe

`images/` carries **no commit** between `default-v0.1.0` and `default-v0.1.1` (last change `e49aa28`).
The two are the same Dockerfiles built seventeen days apart, and the entire delta is upstream drift:
`base` **+942 bytes**, `dev-env` **-11.8 MB**. That makes the patch bump the right shape, and makes one
property explicit: **the recipe is not reproducible
byte-for-byte**. A pipeline that assumes it is will report a change on every run and push a new digest
for none. Recorded in `buildbox.md` beside the spent-tag list, and in `SMUS.md`'s tag record.

### [Claude] 9.6 — nothing was written to the deny list

The build plane's deny list is empty, and this sitting adds nothing to it. There is no written policy
naming something a **build** may not fetch, and inventing one from this session's traffic would be the
allow-list treadmill in mirror image. Stage 11 owns the policy; this entry records that the list was
looked at, on the day the plane was first exercised, and left empty deliberately.

### [user] The teardown

The user brought `production/egress` down after the session. Verified: `production/egress` **down**,
`production/buildbox` **down**; estate burn back to **USD 0.2040/h** from the 0.3340/h the two doors cost
while a build is running. `production/vpn` and `production/proxy` remain up, as they are meant to be.

## 2026-09-08 — the fifth sitting: step 8 measured, and the setting works everywhere except the gallery

*The user applied the setting, restarted the space twice and pasted three logs. Claude read
`/awsds/prod/proxy`, `/awsds/sandbox/dns-firewall` and the VPC endpoints afterwards. Two of the three
readings below are **paired before/after comparisons the user did not set out to produce**: a space
restart gives the container a new address, so each restart cut the log into two non-overlapping windows
attributable by source.*

### [user] 8.7 — the terminal, and the unexplained string retires

```
sagemaker-user@default:~$ uname -m
x86_64
sagemaker-user@default:~$ cat /etc/os-release
PRETTY_NAME="Ubuntu 24.04.4 LTS"
VERSION_CODENAME=noble
ID=ubuntu
```

`x86_64`, glibc, Noble. **`targetPlatform=alpine-arm64` describes nothing in that container** — not the
architecture, not the libc, not the distribution. It is also not the cause of anything: the failure is
`getaddrinfo`, and a platform string sits in the URL *path*, downstream of resolution. Retired as VS
Code's own detection, which is what [Lesson 38](../plan/lessons.md) prescribed when it was written down
as a string rather than a finding. One coincidence recorded **without** promotion: `arm64` is the
**laptop's** architecture and the workbench runs in the laptop's browser (every stack trace is
`browser/workbench.js`), so a client-side probe is the likelier author than the server. Nothing measured
it; nothing depends on it.

> **Falsified the next day — 2026-09-09. The hypothesis above is wrong, and so is the sentence before
> it.** The Open VSX API, queried from the space, returns `targetPlatform: alpine-arm64` for this
> extension whenever **no platform is named** — at the root and at `/latest` alike — and `linux-x64` only
> when the path asks for it. So VS Code was not detecting a platform at all: the workbench queried the
> gallery, got that variant back as *the* version, and echoed its platform into the asset URL. The
> laptop coincidence was a coincidence. This paragraph stands as written because it records what was
> believed at the time; the reading that overturns it is in the sixth sitting below. **Lesson 38 twice
> over** — the string was correctly written down rather than believed, and then the *explanation* of it
> was believed one reading too early.

### [user] The environment inside the Code Editor, which answers a question 2.2 had left open

The terminal carries **no proxy variable of any kind** — and three lines say why that is a fact about the
*server*, not about the shell:

```
declare -x SUPERVISOR_ENABLED="1"
declare -x SUPERVISOR_PROCESS_NAME="codeeditorserver"
declare -x SAGEMAKER_APP_TYPE="CodeEditor"
```

The terminal is a child of the code-server process, which is a **supervisord program**. So the terminal's
environment *is* the server's environment, and reading one reads the other. That is the mechanism behind
2.2's note that a Code Editor app is not covered by a JupyterLab image configuration, and it is also why
candidate (b) has a shape: whatever writes those variables has to reach a supervisord program, not a
login shell.

### [Claude] 8.4 — the split is real, and it is the inverse of the prediction

The stage predicted *"gallery proxied, extension host not"*. **It is the extension host proxied and the
gallery not.**

The first restart cut the log cleanly: `10.20.102.237` ran 02:15:00→02:18:48Z and `10.20.79.130` ran
02:20:02→02:27:08Z, with **no overlap** — the same space, 74 seconds apart, before and after.

| name | before the restart | after |
|---|---|---|
| `idetoolkits.amazonwebservices.com` | DNS **BLOCK** ×20 | Squid **403** ×6 |
| `api.github.com` | DNS **BLOCK** ×12 | Squid **403** ×2 |
| `raw.githubusercontent.com` | DNS **BLOCK** ×12 | Squid **403** ×6 |
| `pypi.org` | DNS **BLOCK** ×8 | Squid **200** ×5 |
| **`open-vsx.org`** | DNS **BLOCK** | **DNS BLOCK ×24 — it did not move** |

After the restart the space made **98 proxied requests carrying 96 MiB**, including 52 MiB of AWS
language servers from `us-east-1`. `open-vsx.org` **never appears in the proxy log at all**, in any
window, from any address.

**So the diagnosis of the second sitting no longer covers this component.** *"No proxy in the process,
never a refused one"* was right at 12:21 and is false by 23:22: the process has one, the extension host
uses it, and the gallery does not. That is a **more expensive** class of failure than the one it replaces
— a component that ignores a configured proxy is not repaired by configuring the proxy somewhere else —
and it shifts the burden of proof onto (b) and (c), which deliver the same fact by another route.

### [user] The second restart, and it confirms the fix by confirming its absence

The user added the two names by hand and restarted again. `datazone.us-west-2.api.aws` **disappeared from
the proxy log entirely** and appears only in the resolver's, answered normally. The five remaining
refusals are unchanged in name and roughly in count, from both post-fix addresses. **A hand-patch that
removes exactly one row and leaves the other five is the cause confirmed**, not merely a symptom
relieved — which is what promotes 8.8 from a hypothesis about a data source to a defect with a
reproduction.

`open-vsx.org` was blocked 12 more times in the same window. The gallery result is now measured twice,
across two restarts and three container addresses.

### [Claude] 8.8 — one name per endpoint, where AWS answers for several

`datazone.us-west-2.api.aws` was refused **11 times** on a service that has an interface endpoint **in
this VPC**. Read from the endpoints rather than from the module's assumption:

| endpoint | names it answers for | in the generated list |
|---|---|---|
| `com.amazonaws.us-west-2.datazone` | `datazone.us-west-2.amazonaws.com`, **`datazone.us-west-2.api.aws`** | the first only |
| `aws.sagemaker.us-west-2.studio` | four, **two of them wildcards** | the first only |

`no-proxy.tf` reads `data.aws_vpc_endpoint_service.private_dns_name` — a **string**, the service's
canonical name — while the names AWS actually answers for live on the **endpoint**, in `dns_entry`, as a
list. The file already carries two hand-patches of exactly this shape: the gateway pair (a gateway
endpoint has no private DNS at all) and the `dualstack` spellings, added on 2026-09-06 after a build host
failed its first boot. **This is the third instance of one cause — the roster yields fewer names than the
resolver serves** — and `.api.aws` and `.app.aws` make it a *domain-family* problem rather than a
spelling one, exactly as `amazonwebservices.com` was at 8.2.

**The two repairs for a `403` are indistinguishable from the symptom.** A name with an endpoint
belongs in the bypass list, where the call keeps `aws:SourceVpce`; putting it on the proxy's allow-list
instead makes it *work* while sending it out through the hub as a public call. The first thing 8.6 asks
of a refused name is therefore not *may this be fetched* but **does this have an endpoint** — a question
the plane's list cannot answer and the endpoint roster can.

### [Claude] What step 8 now owes, and one name that fits no category yet

Five names are genuine allow-or-lose decisions (8.6): `idetoolkits.amazonwebservices.com`,
`raw.githubusercontent.com`, `api.github.com`, `sagemaker-unified-studio-mcp.us-west-2.api.aws`,
`ide-toolkits.app-composer.aws.dev`. **The asset host is still unread** — the gallery never reached a
redirect.

A sixth is in neither column. `dzd-<id>.sagemaker.us-west-2.on.aws` — the SMUS domain's own URL — is
**DNS-blocked** from every space address in every window read today: not in the bypass list, not on the
plane, and not resolvable. It has been failing throughout and nothing has attributed it. Recorded as an
open name, not a finding.

## 2026-09-09 — the sixth sitting: step 8 closes, and the compute plane loses source control

*The user ran every probe and took the decision; Claude read the logs, the service model and the
endpoints, and made the apply the user authorized. Two inferences Claude had committed earlier the same
night are falsified below, both in the same direction.*

### [user] The two probes — and the environment reaches what the setting could not

The gallery client was invoked directly, outside the running server:

```
$ ... && unset VSCODE_IPC_HOOK_CLI && code-editor-server --install-extension Anthropic.claude-code ...
Installing extensions...
Server returned 403
```

**No `getaddrinfo`.** Every earlier gallery attempt died at resolution; this one connected and got an
**HTTP** answer. So **the client honours `http_proxy`/`https_proxy` and ignores the `http.proxy`
setting** — and the plan had said, four hours earlier, that environment variables *"deliver the same fact
by another route, so neither is expected to reach a client that ignores `http.proxy`"*. That reasoning
treated two delivery routes as one fact. **They are read by different code, and only the setting is
ignored.** (b) and (c) went back to being the repair rather than being ruled out.

The `unset` is not incidental: with `VSCODE_IPC_HOOK_CLI` set, the `remote-cli` forwards the call into
the **already running** server and measures its environment instead of the shell's.

### [Claude] The `403` is Squid's, and it names the last unread host

The proxy log carries the whole install in sequence, from the space's own address:

| `03:32:00Z` | `CONNECT open-vsx.org:443` | **200** — the API, on the plane |
|---|---|---|
| `03:32:00Z` | `CONNECT openvsx.eclipsecontent.org:443` | **403** — the download, on no plane |

**`open-vsx.org` serves the API and `openvsx.eclipsecontent.org` serves the bytes.** That is the redirect
shape 8.6 predicted from `public.ecr.aws` → CloudFront and `github.com` → `codeload`, and the reason
8.1's single entry was never going to be enough: **it authorised the question and refused the answer.**
The negative control arrived free in the same minutes — the **tunnel** plane, which is `open`, reached
that host with a `200`, so the name was refused by this list and by nothing else.

### [Claude] The delivery mechanism, read from the service model — and it is step 2's question

Both candidates exist. `StudioLifecycleConfigAppType` includes **`CodeEditor`** (b), and
**`CodeEditorAppImageConfig`** exists with `ContainerConfig.ContainerEnvironmentVariables`, symmetric to
the JupyterLab shape 2.2 already plans to use (c).

**But neither attaches to a space.** `SpaceSettings.CodeEditorAppSettings` is a *different shape* —
`SpaceCodeEditorAppSettings`, carrying only `DefaultResourceSpec` and `AppLifecycleManagement`.
`LifecycleConfigArns` and `CustomImages` live **only** on `UserSettings.CodeEditorAppSettings`: the domain
default or a user profile, which in this estate the **`Tooling` blueprint** provisions.

**So the delivery question and INT-17 are the same question**, and 8.4 is not independent of step 2 after
all — it is blocked behind **2.4**, *does an attachment we make to a blueprint-provisioned domain survive
reconciliation*. Two mechanisms, one risk, which removes the argument for (b) as a bridge: it buys no
risk reduction over (c), only earliness.

### [user] Decision due 6, taken in full — and the first time it has subtracted

Allowed as one block, on the reasoning that each is the IDE working normally: the gallery's two names,
plus `idetoolkits.amazonwebservices.com`, `ide-toolkits.app-composer.aws.dev` and
`sagemaker-unified-studio-mcp.<region>.api.aws`. None has a VPC endpoint — the test that keeps an
allow-list entry from being a bypass-list one.

**Refused: `api.github.com` and `raw.githubusercontent.com`. Removed: `github.com`** — a name that was on
the plane, and that **worked**: 3.1 cloned a repository from a space the day before.

A name is judged not by whether it works but by whether an *interactive compute* plane should reach it,
and source control is the path by which code — and whatever a notebook has put beside it — leaves a
governed environment. `objectives.md` carries data-leakage protection as a requirement of its own; this
is that requirement costing something. **What it costs is written into the `.tf` beside the gap it
leaves**, so nobody re-adds the name as a bug fix: `clone`, `fetch` and `push` from a Sandbox space now
fail. **The build plane is untouched** — `production-foundation` is `open`, so the buildbox and the future
pipeline still reach GitHub, which is where a build belongs.

Claude noted the measured consequence before writing, and the user confirmed. `conda` and CRAN, this
decision's original two, remain undecided.

### [Claude⚡] The apply, and two gates that disagreed about one name

`0 to add, 1 to change`; parameter **6 → 7** at 01:24:39 -03:00; re-plan `No changes`; `DN-1`..`DN-4` all
pass.

**One name cost two rounds, and neither gate was wrong.** `check-tf-conventions` refused the literal
`us-west-2` in `sagemaker-unified-studio-mcp.us-west-2.api.aws` — a hard-coded region is a portability
defect that reads as data. Rewritten as `${data.aws_region.current.region}`, `dns-allowlist.py` then went
**red**, because it resolves `${var.region}` and **reports** any other interpolation as unresolved rather
than guessing. **Terraform says `No changes` for either form**, so the instrument was the only thing in
the toolchain that could tell the two apart. The `.tf` now carries why the form is what it is.

*A process note:*
the apply's output was piped through `tail -8`, which cut off the sentence saying what happened; a second
apply was then run on a spent plan and returned `Saved plan is stale`. The first apply had succeeded
(Lesson 46, in its smallest form).

### [user] `PX-3` green — the check that can see a removal

`sandbox_foundation allowlist 24` on the running host, **entry for entry**, the association having run at
01:31:18 after the 01:24:39 write.

**That verdict is what proves `github.com` is gone.** A drop-in lists what a plane allows and never what
it stopped allowing, so a removal leaves nothing a reader could grep for — an absence is indistinguishable
from a name that was never there. Only the parameter-against-host comparison can see one. It also resolves
the interpolation end to end: the host carries the region expanded, which no reading of the `.tf` alone
could confirm.

The running file shows **three** planes against the parameter's five, exactly as 9.4 recorded: an empty
`allowlist` plane renders as nothing.

### [user] 8.5 closes, on its own criterion

```
Installing extension 'anthropic.claude-code'...
Extension 'anthropic.claude-code' v2.1.266 was successfully installed.
rc=0
```

And the access log is the criterion the step was actually written to require — a `200` naming the gallery,
produced by the gallery client rather than by a `curl`:

| host | | |
|---|---|---|
| `openvsx.eclipsecontent.org` | **200** ×3 | **96.32 MiB** — the `.vsix` itself |
| `open-vsx.org` | **200** ×5 | the API |
| `idetoolkits.amazonwebservices.com` | **200** ×6 | was `403` |
| `sagemaker-unified-studio-mcp.us-west-2.api.aws` | **200** ×3 | was `403`; the interpolation, resolved |
| `ide-toolkits.app-composer.aws.dev` | **200** ×2 | was `403` |
| `api.github.com`, `raw.githubusercontent.com` | **403** ×15 | **refused by decision**, still asked at every start |

Five names moved `403` → `200` and the two refused ones did not. That is the decision, measured on both
sides, in one window.

### [Claude] What step 8 closes and what it does not

**Closed**: 8.1, 8.2, 8.3, 8.5, 8.6, 8.7. **8.4 has its answer but not its delivery** — the mechanism is
an *environment*, and the only place to attach one is the blueprint-provisioned domain, so it waits on
2.4. **8.8 is open**: the `no_proxy` generator defect.

**The thing that works is not the thing a user does.** Everything above is `code-editor-server`
invoked by hand with variables a person exported. **Opening the space and clicking Install still fails**,
because the server supervisord starts has none of them. Step 8 has therefore produced a *proof* and not
yet a *fix* (Lesson 5).

**The platform build was read, and it is `linux-x64`** — `anthropic.claude-code-2.1.266-linux-x64`. So
`code-editor-server` negotiates the platform correctly, and **8.7's second defect belongs to the browser
workbench alone**: the `alpine-arm64` it asks for is the registry's default reaching a client that named
none. The `.vsix` contingency is needed only where that path is in use.

**Installing it properly produced a third face of the same defect.** Into the server's own
`--extensions-dir`, the extension appears and the `Install` button goes — then **clicking it raises an
error**. Not an update: `claude-code` is **absent** from the `Auto updating outdated extensions` list,
yet the workbench fetches `Microsoft.VisualStudio.Code.Manifest` for the version **already installed**,
fails, and prints `An unknown error occurred`. That is the extension's **detail page**, which is a gallery
read. So the missing proxy costs three things rather than one: the startup auto-update, installing from
the UI, and **viewing an extension that is already installed** — which widens what step 2's delivery is
worth, since the fix is the same and the surface it repairs is larger than *"cannot install"*.

**The extension itself runs** — confirmed from the command palette. The two are cleanly separated: the
extension is fine, the IDE's marketplace surface is not, and the only broken action left in this space is
the one that reads the gallery.

**The procedure is written down.** [`sg-proxy.md`](../plan/runbooks/sg-proxy.md)
§*Installing an extension in a Code Editor space* carries the invocation with the reason for each
load-bearing part — three of which were learned by getting them wrong first — the reload it needs, what
stays broken afterwards so nobody reads the detail-page error as a botched install, and the `403` path
with 8.6's rule that a refused name **with** a VPC endpoint belongs in the bypass list and never on the
allow-list. It also says the two things that bound it: **per space, dies with the space**, and **only
until step 2 delivers the environment**.

## 2026-09-09 — the seventh sitting: 8.8, and the guard that moved with the reading

*Claude took every measurement, wrote the code and the documents, and ran the one apply the user
authorized; the user authorized the applies up front, took the two decisions below, and asked for this
entry. One inference Claude made mid-sitting was falsified by its own measurement and is recorded as
such rather than repaired silently.*

### [Claude] The defect measured before a line was written — sixteen of eighteen, not two

`describe-vpc-endpoints` on Sandbox, `DnsEntries` per interface endpoint. 8.8 had recorded two endpoints
answering for a name the generated list did not carry. The reading says **16 of 18**:

| endpoint | names it answers for, beyond the canonical one |
|---|---|
| twelve services | an `.api.aws` twin apiece |
| `logs` | `logs.<region>.api.aws`, **`streaming-logs.<region>.amazonaws.com`**, `streaming-logs.<region>.api.aws` |
| `ecr.dkr` | `dkr-ecr.<region>.on.aws` and its wildcard — a fifth AWS domain family |
| `sagemaker.studio` | four names, two of them wildcards, across `sagemaker.aws` and `app.aws` |
| `ec2messages`, `secretsmanager` | nothing — the only two with a single name |

**The `403`s that started this were loud by luck of the domain family.** `.api.aws` is on no compute
plane, so those refusals were visible. `.amazonaws.com` **is** on the plane — so
`streaming-logs.<region>.amazonaws.com` was answered **200**, left through the hub's IGW as a **public**
call, and arrived carrying neither `aws:SourceVpc` nor `aws:SourceVpce`. It is a different *label* under
a family the list already had, so no suffix rule covered it and no instrument would ever have reported
it. That name is the reason this was worth fixing in the generator rather than by adding entries.

**`dns_entry` also carries the endpoint's own names** — regional and zonal, `vpce-<id>-<hash>.…`.
Excluded: nothing dials them (`private_dns_enabled` is true on every endpoint the module makes) and they
embed an `[E]` id, so carrying them would make `NO_PROXY` churn on every up/down cycle. **Filtered on the
`vpce-` prefix, not on a `.vpce.amazonaws.com` suffix** — `sagemaker.studio`'s end in
`.vpce.sagemaker.aws`, and a suffix filter would have let four through. That is a measurement, not a
style choice.

### [user] Two decisions, both taken before any code was written

1. **The two DNS Firewall families.** Widening the module's coverage precondition to the same reading
   exposed two endpoints both compute VPCs pay for hourly that were **NXDOMAIN**:
   `dkr-ecr.<region>.on.aws` and `studio.sagemaker.<region>.app.aws`. Taken: **add `app.aws` and `on.aws`
   to `sandbox/egress` and `staging/egress`**, on the argument that put `sagemaker.aws` there. The
   alternative — fix `NO_PROXY` alone and record the gap — was refused for a reason the measurement had
   made concrete: a bypassed name stops asking Squid and starts asking the resolver, so fixing one half
   would have converted a legible `403` into an unattributable NXDOMAIN for exactly those names.
2. **Both spellings for a wildcard name**, bare and dot-prefixed. requests/botocore do a plain
   `endswith`, so bare covers the subtree *and* the apex while dot-prefixed covers the subtree only; a
   strict suffix matcher is the mirror image. Neither is right under all of them. Four extra entries.

### [Claude⚡] The module, the tags, and the one apply

Recipe B, twice — the second cycle is the next entry's subject. `vpc-egress-v0.11.1` on all four
callers; `sandbox/egress` was the only egress slice with anything in state (48 resources), so it is the
only one applied. The other three are `[E]` and down and take the module on their next `make up`.

- `terraform plan`: **`0 to add, 1 to change, 0 to destroy`** — the firewall domain list, in place.
- Applied. **Re-plan: `No changes`.**
- The bypass list: **28 → 50 entries, nothing removed.** Twenty-two added.
- Read back from Route 53 Resolver rather than from state: **14 domains live** (the ten, plus
  `app.aws.`, `*.app.aws.`, `on.aws.`, `*.on.aws.`).
- `./aws/dns-allowlist.py --from-api awsds-infra-prod`: `DN-1`..`DN-4` **pass**. `./aws/egress.py`:
  **69 pass, 0 fail**, with `EG-5`'s standing note that 18 interface endpoints are metered at
  ~USD 0.180/h. Neither instrument touches the proxy planes, which this change does not alter.

### [Claude] `vpc-egress-v0.11.0` is tagged and was never deployed, and its own measurement is why

`dns_entry` is a **resource attribute**. On a VPC whose endpoints do not exist yet it is
`(known after apply)`, so the whole coverage condition is unknown and Terraform **defers it to apply**.
Measured on `staging/egress`, torn down: `terraform plan` printed `20 to add`,
`no_proxy = (known after apply)` and **raised nothing** — where the same code with a missing family used
to fail before a single resource was touched.

6c step 5.7 wrote that precondition to turn a silent NXDOMAIN into *a plan-time failure naming the
endpoint*. v0.11.0 had quietly taken the plan half away. **The repair produced Lesson 39 in a step
written to remove a different defect**, which earned it a lesson of its own: **Lesson 59**.

v0.11.1 brings the service data source back **for the guard alone, never for the output**, and splits
the precondition in two — `declared` (one name per service, plan-time, narrow) and `served` (every name,
complete, sometimes late) — with **one matcher mapped over both lists** rather than two copies of it.
Each message names its reading. The v0.11.0 tag stays where it is; never retag.

### [Claude] Both halves have a negative control

A guard that passes proves nothing on its own.

| control | result |
|---|---|
| the two families removed for one plan, `sandbox/egress` (up) | precondition fails naming **all four** uncovered names |
| `sagemaker.aws` removed for one plan, `staging/egress` (**torn down**) | fails **in the plan**, naming `*.studio.us-west-2.sagemaker.aws` **and its own reading** — the proof that the plan-time bite came back |

### [Claude] 8.6's orphan, attributed for free

`dzd-<id>.sagemaker.us-west-2.on.aws` — the Unified Studio domain's own URL, DNS-blocked from every
space address in every window read on 2026-09-08, in the bypass list of nothing and on the plane of
nothing, attributed to nothing. It is **`.on.aws`**, a family the DNS Firewall did not carry. That is
the attribution, and it arrived as a side effect of listing what the endpoints answer for.

It resolves now. **Resolving is not reaching**: it has no endpoint, so it leaves as a proxy request and
returns a `403` naming the host — the diagnosable failure rather than the silent one. Whether to allow
it on the plane is decision due 6's, unchanged by this.

### [Claude] The documents the fix made false

- **`NETWORK.md`** said the list is read from `describe-vpc-endpoint-services` at plan time, which is no
  longer how it is built or when. Replaced, with the table that matters: a missing entry in an
  `.api.aws`-shaped family is a visible `403`, and one in the `.amazonaws.com` family is a silent `200`
  arriving without `aws:SourceVpce`. The firewall is **fourteen** entries, not ten. And
  `sandbox-foundation` reads **24**, not 21 — stale since decision 6 was taken in full the day before,
  counted from `hub-anchors.tf` rather than assumed.
- **`AWS_STATE.md`**'s "sixty-three entries to ten" gained its successor.
- **`sg-proxy.md`** carried the **28-entry** export string in *Latest reading* and a 32-entry settings
  array, two of whose entries were the user's hand-patch of 2026-09-08. Both replaced from the
  post-apply output. The array is the output **plus exactly two entries the generator cannot produce** —
  the glob spelling of the two internal zones, which is VS Code's syntax and not the environment's. The
  hand-patch is gone rather than annotated: at the user's reading, a correct list makes a paragraph
  explaining the incorrect one unnecessary.
- **`CLAUDE.md`**'s 8.8 bullet and Lesson 59's recognition key.

### [Claude] What 8.8 closes, and what it does not

**Closed**: the generator, the guard, the two families, and the runbook's two stale copies. 8.8 itself.

**Not closed, and both are the same shape — a fix nobody has yet seen work where it matters:**

1. **Applied in Sandbox only.** `staging/egress`, `production/egress` and `production/workloads-egress`
   are `[E]` and down; they take `v0.11.1` on their next `make up`, unverified until then.
   `staging/egress` is the one that matters — it carries a firewall and both new families.
2. **The in-space proof is the user's.** DataZone working from a space with **no** hand-patch in
   `http.noProxy` needs a running space, and no API reading substitutes for it. That is the test this
   sitting hands over.

**One operational note**: the infrastructure user's SSO session expired mid-sitting — the cached token
file was gone mid-command — so the runbook's export string was rebuilt from the post-apply output
already on disk rather than re-read live. The user signed in again for the verification below.

### [user ran the space, Claude read] The in-space proof — the name left the proxy log, and CloudTrail says which door it took

The user opened the `editor` Code Editor space, pasted the 52-entry array from
[`sg-proxy.md`](../plan/runbooks/sg-proxy.md) into User Settings, and restarted the space. **CloudTrail
dates the restart to the second**, which matters because the container address changes with it and that is
what cuts the proxy log into two non-overlapping windows (the 8.4 method):

| time (−03) | event | by |
|---|---|---|
| 19:39:49 → 19:40:46 | `CreateApp` | the user's browser, then the service |
| **19:43:50** | `DeleteApp` `editor`/CodeEditor | **the user — the restart's stop half** |
| **19:44:02** | `CreateApp` | **the user — the restart's start half** |
| 20:40:30 | `DeleteApp` on the **JupyterLab** space | `AWSServiceRoleForAmazonSageMakerNotebooks` |
| 20:47:20 | `DeleteApp` `editor`/CodeEditor | idem |

So the proxy log's two source addresses are the pair: **`10.20.74.163`** (2 requests, the pre-restart app)
and **`10.20.104.252`** (76 requests, 22:45:06→22:47:15Z — **the app running the new list**).

**`datazone.us-west-2.api.aws` is absent for `10.20.104.252`.** Searched across the log group's whole life
(retention 365 days, created 2026-09-06) the name has exactly three sources, and the contrast is between
two space containers on the same day:

| source | plane | result |
|---|---|---|
| `10.20.79.130` | a Sandbox space, earlier on 2026-09-09 | **`403` × 11** — the refusals that opened 8.8 |
| **`10.20.104.252`** | **the Sandbox space, after the restart** | **absent** — while making 76 other proxied requests in the same minutes |
| `10.90.0.2` | the tunnel — the laptop's browser reaching the portal | `200` × 23 (09-07) and × 14 (09-09), expected and unrelated |

**The absence is a door rather than a silence, which a proxy log cannot prove on its own.**
CloudTrail for the same window, `datazone.amazonaws.com`, filtered to that container:
`GetDomainExecutionRoleCredentials` × 4, `ListConnections` × 3, `GetUserProfile` × 1 — **eight calls, every
one carrying `vpcEndpointId vpce-0fb1f3ed96ef5653c`**, the Sandbox `datazone` interface endpoint. The app
did make the calls; they took the endpoint. Two channels that do not share a failure mode, which is the
shape 3.2 established.

**`streaming-logs.<region>.amazonaws.com` has never appeared in this log group at all** — zero hits over
its whole life. The entry is therefore **preventive and unexercised**: the fail-open it closes was real —
that name is on the compute plane's `.amazonaws.com`, so it would have been permitted and would have
arrived without `aws:SourceVpce` — but nothing has been measured taking it. Recorded as an absence with
its window, not as a hole that was seen and closed.

**Decision 6's subtraction is enforced and visible in the same burst**: `api.github.com` **`403` × 5** and
`raw.githubusercontent.com` **`403` × 3**, beside `idetoolkits.amazonwebservices.com`,
`ide-toolkits.app-composer.aws.dev` and `sagemaker-unified-studio-mcp.<region>.api.aws` all **`200`** — the
names allowed and the names refused, one day later, in one window.

**Two things read off the same burst that belong to other steps:**

- **Idle shutdown was observed, unasked — step 5.1's first half.** Both apps were deleted by
  `AWSServiceRoleForAmazonSageMakerNotebooks`, the JupyterLab space's at 20:40:30 and `editor`'s at
  20:47:20, `FailureReason` null. The Code Editor app had run 63 minutes.
- **The volume, and it is one host.** The post-restart container moved **98.1 MiB in 76 requests**, of
  which **`aws-language-servers.us-east-1.amazonaws.com` alone is 52.4 MiB in two** — the largest single
  item at every app start, through a `t3.micro` proxy. `files.pythonhosted.org` is 36.7 MiB in 51.
  *(Corrected the same sitting: the first figures were the log's raw byte counts read as MiB. The field
  is `%<st` — bytes from the upstream server — and it is bytes.)*
- **And two `t4g.nano` probes are running** in Sandbox since 21:27Z — `awsds-sandbox-probe-perimeter` and
  `awsds-sandbox-probe-peering`, the `[E]` Stage 3 slices — doing nothing but `ssm` and `time.aws.com`
  lookups every twenty minutes. The `time.aws.com` `BLOCK`s in `/awsds/sandbox/dns-firewall` are theirs
  (chrony), which attributes a block that had none.

### [Claude, at the user's request] The log-reading itself became a runbook

Four sittings have now diagnosed something by reading a log group, and each rediscovered the same
mechanics. [`log-debugging.md`](../plan/runbooks/log-debugging.md) is that, written from the commands
Stages 4, 5, 6a, 6c and 6d actually ran rather than from what the APIs offer: the map, the three
commands, then one section per **kind of event** — the Squid access log, the resolver query log,
CloudTrail, flow logs, the VPN host, Studio.

**Writing it required two readings, and both produced something.**

- **The inventory was measured, not listed from the code.** `describe-log-groups` in both accounts turned
  up **three families this estate did not create**: `datazone-<id>-dev`, one per DataZone project, whose
  retention the service picks — **3, 30 and 731 days in one account on one day**; `/aws/sagemaker/studio`
  and `/aws/mwaa-serverless/<domain>/<workflow>`, both retention `None`, which is **never expires**.
  Lesson 17 in a place nobody had looked: a service that sets itself up creates objects nobody chose, and
  731 days of retention is a cost line nobody priced. **And one of them is a finding for another step**:
  an MWAA Serverless workflow log group exists in Sandbox, so **step 4.1's surface has already been
  exercised** by somebody — the step should read that group before assuming it must be enabled.
- **The two record formats were read off live records rather than described from memory.** Squid's is
  *declared* — `logformat awsds` in `squid.conf.tftpl` — and says `%<st`, bytes from upstream. The
  resolver's is JSON, and its `firewall_rule_action` field is **absent** on an allowed query rather than
  set to `ALLOW`, which is a thing to know before writing a filter that looks for one.

**Reading the format corrected this entry.** The byte figures above were first written as MiB from
the log's raw counts — `aws-language-servers` as *54.98 MiB* — with no division. The post-restart
container moved **98.1 MiB in 76 requests**, of which that host is **52.4 MiB**. Corrected in place, and
the trap is in the runbook's §8 with its date, because the error is invisible: it produces a number of
plausible size in the right column.

### [Claude, at the user's request] The MWAA Serverless log group — step 4 had already run, unread, since 2026-08-27

The runbook's inventory turned up `/aws/mwaa-serverless/dzd-<domain>-<project>/MyWorkflow-<epoch-ms>` in
Sandbox, retention `None`. The user asked for it to be opened. **Nothing was submitted to produce any of
what follows** — it is a run from 2026-08-27 that nobody had read.

`aws mwaa-serverless list-workflows` returns **one workflow, `READY`**, created 2026-08-27 18:57 UTC,
`TriggerMode: manual_only`. The log group holds **one run, one task, two attempts**, 18:58 and 19:04, and
**both failed**.

**Four of step 4's questions are answered by that one object.**

| | reading |
|---|---|
| **4.1** — what enables the surface | **Nothing.** It exists with 6a's eleven blueprint configurations unchanged — no `Workflows` blueprint, no capability prompt. 6a's decision 5 does not re-open |
| **4.4** — the run's identity | **`datazone_usr_role_<project>_<domain>`, session name `AmazonMWAAServerless`.** The vendor's *"its own execution role and worker"* is **false for the role half**: there is no per-workflow role. **This is the governance-favourable outcome** — a blueprint-authored role sits inside the D13 boundary's reach |
| **4.6** — the network shape | **Measured, not read from a page**: the workflow's `NetworkConfiguration` carries **two subnets in two AZs**, `awsds-sandbox-private-usw2-az1` and `-usw2-az2`, this estate's own private tier, and one security group. Encryption is a `CUSTOMER_MANAGED_KEY` on `alias/awsds-sandbox-project` — ours |
| **4.3** — the definition | Readable two ways: inline as `WorkflowDefinition`, and at `DefinitionS3Location` = the projects bucket, `dzd-<domain>/<project>/dev/workflows/<name>.yaml` |

**And the run failed on this estate's own control, with the wording naming it:**

```
AccessDeniedException … not authorized to perform: sagemaker:CreateTrainingJob on resource:
arn:aws:sagemaker:us-west-2:<acct>:training-job/Notebook-task-… with an explicit deny in a
permissions boundary: arn:aws:iam::<acct>:policy/awsds-sandbox-project-boundary
```

The statement is **`DenySageMakerJobsOffVpc`** — `Null sagemaker:VpcSubnets = true`, read back from the
policy.

**Two things follow that were in no plan file.**

- **A "Notebook task" in a SMUS workflow IS a SageMaker training job.**
  `SageMakerNotebookOperator` executes the notebook by calling `CreateTrainingJob`. That is why a
  **compute** control reaches the **orchestration** surface at all — the two were being reasoned about as
  separate perimeters.
- **The portal emits `compute: {}`** — an empty block, so the operator supplies no `VpcConfig`, so the
  boundary denies. **Every default notebook workflow in this estate is dead on arrival** until that block
  carries subnets. It is 4.5's sharpest lint rule and a Stage 10 input.

**Step 1's deny pair is exercised in substance and not in the object it was written for** (Lesson 20).
The refusal proves the *statement* works and that its wording is
attributable — but it came from the **project boundary**, while step 1 was written for the **six persona
sets'** copy of the same statement. One intent in two objects (Lesson 33's shape). A persona-submitted job
is still owed.

**One observation held back from being a finding**: `TriggerMode` is `manual_only`, the definition carries
`is_paused_upon_creation: false`, and the run id is `scheduled__2026-08-27T00:00:00+00:00`. Those are two
different switches and which one the portal's *Run* button uses is unmeasured — 4.2's to settle, not this
sitting's to guess.

## 2026-09-10 — the eighth sitting: the `compute` fix, and it changes nothing

*Continues the seventh sitting's last section. The discovery above is 2026-09-09; everything below is
2026-09-10, and all of it was authorized in chat before it ran.*

### [Claude⚡, authorized in chat] The `compute: {}` fix, three runs — and a mistake of mine in the middle

The user asked for `compute: {}` to be filled and the workflow re-run. **It was, and the result is that
the fix is correct, complete, and changes nothing**: the third run reaches `CreateTrainingJob` and is
refused by the same boundary, with the same wording, on the same role.

**Why the fix could never have been enough, read from the code rather than from the symptom.** `compute`
accepts `instance_type`, `volume_size_in_gb` and `image_details`. The decisive source is the operator:
`SageMakerNotebookOperator` delegates to `SageMakerNotebookHook.start_notebook_execution()`, whose whole
contract is `domain_id`, `project_id`, `domain_region`, `input_config`, `output_config`, `compute`,
`termination_condition`, `tags`, `execution_name`, `waiter_*`. **There is no parameter for `VpcConfig`,
`NetworkIsolation`, `VolumeKmsKey` or `InterContainerTrafficEncryption`** — four of the boundary's five
conditions have nowhere to come from. The fifth, the instance ceiling, is the one the YAML can satisfy,
and satisfying it moved nothing.

**With the ceiling satisfied, four denies now match the same call at once** and AWS names the **policy**,
never the statement (Lesson 20). The refusal is real and attributable to the boundary;
it is attributable to no single `Sid` without four contrast probes.

### [Claude] The mistake

**`update-workflow` is a full replace, not a merge.** The first update passed three fields —
`--workflow-arn`, `--definition-s3-location`, `--role-arn` — and **silently dropped everything else**:

- **`NetworkConfiguration` became `null`.** The two subnets and the security group that put the workers
  in this estate's private tier were **gone**, on a workflow that had been correctly VPC-attached since
  2026-08-27.
- **`LoggingConfiguration` was replaced by a service default**, creating an orphan log group
  `/aws/mwaa-serverless/<workflow-arn-suffix>/` — which is also why the run's logs could not be found in
  the group everything else pointed at.

**The tell was an absence, and it took a negative control to read it.** The task failed in 7 seconds and
CloudTrail had **no SageMaker event at all** — where the 2026-08-27 failure *is* in CloudTrail, twice.
Two lookups settled it: my own `StartWorkflowRun` and `UpdateWorkflow` **were** in the trail for the same
window, so the trail was current and the worker genuinely never made an AWS call. A failure that reaches
no API at all is a failure before the API — which is where the dropped network configuration lives.

**Restored by re-passing every field**, then verified against the values recorded before the change:
log group, both subnets, the security group, `CUSTOMER_MANAGED_KEY`, `manual_only`, the role. The orphan
log group was empty (`storedBytes` 0) and was deleted.

**One loss the API could not restore by itself.** With the network back, the next run failed with
`ValueError: Project ID not found in environment` — the portal injects the domain and project into the
worker's environment, and an API-side update loses that binding. The workflow's tag
(`AmazonDataZoneProject`) survived and carries the **project**, but nothing carries the **domain**. The
repair was to name them in the definition — `domain_id`, `project_id`, `domain_region`, which is the
operator's documented contract — and that is what got the third run to the boundary.

**So the rule this sitting bought**: a portal-authored object edited through its service API loses both
what you did not pass *and* what its creator injected, and the second kind has no field to restore it
(Lesson 60).

**State left behind, deliberately.** The definition carries the requested fix plus the three project keys;
everything else on the workflow matches what it was. The original definition is recoverable byte for byte
— the bucket is versioned and the pre-change `VersionId` is in the register below. **What is not repaired is
the thing the user asked about**, and it is a decision rather than an edit: amend the boundary, abandon
the portal's notebook operator in favour of Stage 10's own DAGs (recommended), or record the loss.

### [Claude] The register — the runs, their definition versions, and the duration as diagnosis

Read back from `list-workflow-runs` and `list-task-instances` on 2026-09-10 rather than transcribed from
the sitting, because a run id read out of prose is a claim (Lesson 38).

| run | authored by | definition version | task | verdict |
|---|---|---|---|---|
| `QdphFF89leYx6M6` | the portal, 2026-08-27 18:57 UTC | `b03fe2a0…d661` | 2 attempts | boundary refusal, `compute: {}` |
| `h2z2UmY6Kytf7iW` | me, 02:31 UTC | `5ef4fd72…b257` | 2 × **7 s** | **no AWS call at all** — the dropped `NetworkConfiguration` |
| `N56gnBolC6Ojy0I` | me, 02:56 UTC | `9b170a13…c8a6` | 2 × **8 s** | `ValueError: Project ID not found in environment` |
| `lwPdgAQpWTqPAo1` | me, 03:06 UTC | `fd88f170…c023` | **12 s** then **17 s** | reached `CreateTrainingJob`, refused by the boundary |

The definition object: `s3://awsds-sandbox-smus-projects/dzd-<domain>/<project>/dev/workflows/MyWorkflow-<epoch-ms>.yaml`,
**pre-change `VersionId` `d1WGuB6S7KXg98QkAQE9EofUXU2IXe.y`** (2026-08-27 18:57:25, 451 bytes) — the byte-for-byte
restore point. The portal wrote the object **twice** at creation, 18 s apart. And the same reading confirms
the repair held: `describe-log-groups --log-group-name-prefix /aws/mwaa-serverless` now returns **one**
group, the workflow's own — the orphan is gone.

**Three readings this table gives that the sitting did not.**

- **Every `update-workflow` mints a new `WorkflowVersion`**, and a run records the one it used. So a run is
  attributable to an exact definition without trusting anybody's memory of what was current — the second
  recovery handle after S3 versioning, and the one that survives an object overwrite.
- **Every run is two attempts** — try 1 `UP_FOR_RETRY`, try 2 `FAILED`, in all four, the 2026-08-27 one
  included. One retry is the default and nothing here set it. It is also why a **7-second task** sits
  inside a **6-minute run**: the gap is the retry delay, and reading the run's duration as the task's is
  the mistake waiting there.
- **The duration separates the three failure modes before a single log line is opened.** 7 s = died before
  the AWS SDK; 8 s = died in the operator's own validation; 12-17 s = reached the API and was answered.
  A cheap first cut on any future MWAA failure, and it agrees with the CloudTrail reading that cost real
  work above.

### [Claude] What this failure is, and what it is not

The symptom presents as *one workflow failing*, and every fact above is about one object.

**It is not one workflow.** The refusal is on `sagemaker:CreateTrainingJob` by the **project role** under
the **project boundary** — both of which every Sandbox project gets from the same blueprint. So it is
**every SMUS workflow whose task is a notebook execution, in every project in this estate**, and
re-authoring it in the portal reproduces it exactly. **Other task types are unmeasured** — a query book or
a visual ETL task may never call `CreateTrainingJob` at all, and nothing here licenses a claim about them.

**Almost everything else works**:

| | |
|---|---|
| the Workflows surface | **exists with no blueprint enabled** — 4.1 |
| authoring, versioning, triggering, logging | all fine; four runs, four versions, one log group carrying all of them |
| the workers' network | **this estate's private tier, two AZs**, CMK `alias/awsds-sandbox-project` — 4.6 |
| the identity | **the project role**, so inside D13's reach — which is *why* the boundary could refuse — 4.4 |

**One act fails: the notebook becoming a training job.** The worker is VPC-attached by the service; the
job the worker submits is not, and the operator has no parameter that could attach it. So the collision is
between a portal feature and a deliberate compute control, and it is settled by a decision rather than by
an edit — the three options are at the end of the section above.

## 2026-09-10/11 — the ninth sitting: step 2 end to end, and the first version bump

*Two days in one sitting: 2.1 and 2.2 on the evening of 2026-09-10, everything from the build session
onwards on 2026-09-11. Claude wrote this file at the user's request. Every write in AWS was authorized
in chat before it ran; the domain writes and the buildbox session are the user's own hands, and the
readings around them are Claude's. The project's SageMaker AI domain is named rather than quoted, as
`dzd-` ids are elsewhere in this file.*

### [Claude⚡, authorized in chat] 2.1 and 2.2 — the slice, and the environment the API refused

`terraform-live/sandbox/dev-env/` applied: the image `awsds-sandbox-dev-env`, one version against
`default-v0.1.1`, two app image configurations and the image role. **Two applies**, because the first
one failed: `CreateAppImageConfig` refused both configurations with

```
ValidationException: 1 validation error detected: Value '{http_proxy=..., NO_PROXY=...}' at
'jupyterLabAppImageConfig.containerConfig.containerEnvironmentVariables' failed to satisfy constraint:
Map value must satisfy constraint: [Member must have length less than or equal to 256, ...]
```

The `ContainerConfig` API reference gives the cap as 25 entries and 256 characters per key and per
value; the generated `NO_PROXY` is 50 entries and about 2,300 characters. The second apply added the two
configurations **without any environment**. The four proxy variables were deliberately not shipped
alone: `.amazonaws.com` is on the compute plane, so a proxy with no bypass list succeeds while losing
`aws:SourceVpce`.

Two readings came out of the same apply:

- **The version is pinned to bytes.** `ImageVersionStatus: CREATED`, `ContainerImage` ending
  `@sha256:6916fc13ab533eb9…6d13` — the digest step 9.5 pushed on 2026-09-08.
- **The image's `RoleArn` is load-bearing.** Production's CloudTrail carries `BatchGetImage` and
  `GetDownloadUrlForLayer` on `awsds-prod-ecr-dev-env` at 17:05:37Z, `userIdentity.type AWSAccount`,
  principal `<role-id>:SageMaker`, from an AWS-internal address. The role id resolves to
  `awsds-sandbox-sagemaker-image`, the slice's own. Four ECR read actions are enough; the vendor's
  `AmazonSageMakerFullAccess` hint is not needed.

### [user] Decision 8 — the proxy environment goes into the image

Taken the same evening: the six variables become `ENV` in `images/dev-env/Dockerfile`, with `NO_PROXY`
as a dated literal, `/etc/apt/apt.conf.d/01proxy`, a sudoers `env_keep`, and `/opt/awsds-proxy.txt`
carrying the entry count and the list's sha256 prefix. `./aws/devenv.py` (`DE-1`..`DE-4`) compares the
literal against the account's current output. The lifecycle configuration was refused because it has no
update API and cannot be deleted while a domain references it; a compressed `NO_PROXY` was refused
because it would change the perimeter.

### [user ran the domain writes, Claude read] The attach, 2.3 and 2.5

`update-domain` put version 1 into **both** app settings in one write. The before/after diff of the
whole `DefaultUserSettings` carried only the two added entries; the domain came back `InService` with
no `FailureReason`. `DefaultSpaceSettings` was read in the same minute and holds no `CustomImages` and
no `CodeEditorAppSettings` at all — the control for what 2.3 then answered.

**2.3**: the user created spaces from the portal and **both started on the image, JupyterLab and Code
Editor**. So a SMUS space reads the domain's `DefaultUserSettings`, and INT-17's per-space fallback is
not needed. The Code Editor half had been attached as unexercised — the Dockerfile is JupyterLab-shaped
by the vendor's rule — and it works.

**2.5**: the registry account's CloudTrail carries the two spaces' pulls at 18:37:43Z and 18:38:31Z —
`BatchGetImage` by `datazone_usr_role_<project>_<env>`, session `SageMaker`, **by digest**. Beside the
17:05:37Z registration, which the image role made **by tag**. The tag is resolved once and a space never
sees it. The D13 boundary did not stand in the way of the ECR read, and no KMS grant was needed.
**INT-01 closed; INT-17 answered.**

### [user] The image's Python: no conda, uv, and two kernels in the Launcher

The user's decision, 2026-09-11: the distribution's environment, its interpreter and its default kernel
are left exactly as they ship, and the image gains a **second** Python built by uv on a uv-managed
CPython, from `images/dev-env/python/pyproject.toml` and a committed `uv.lock`, with its own Launcher
kernel. R stays on conda. Four readings from `uv lock` on the laptop, before any build:

- **TensorFlow publishes no wheel past `cp313`**, which set the interpreter at 3.13 (the user kept the
  framework and moved the Python).
- **The default PyPI `torch` drags the CUDA runtime**: 17 `nvidia-*` packages, 3.03 GiB, into a CPU
  image. torch and torchvision now come from PyTorch's CPU index.
- **`xgboost` pulls `nvidia-nccl`** (241 MiB) for the same reason; the dependency is `xgboost-cpu` —
  the same choice the distribution makes (`py-xgboost-cpu` in its own list).
- The set is about 1.6 GiB of wheels, against 4.7 GiB before those two changes.

The list was then diffed against the distribution's own authored one (`cpu.env.in` for SMD 4.3.0,
fetched): 71 packages, 30 already covered, 6 tooling, 36 missing. Of those, 24 are the server-side half
a kernel has no use for; the user took the other twelve — the S3 Access Grants boto3 plugin, the SMUS
kernel-side integrations and the agent SDKs. **`python-gssapi` was left out**: it is `gssapi` on PyPI
and publishes no linux wheel at all, so it would compile and need `libkrb5-dev`. What that costs is
Kerberos'd Hive.

### [user at the buildbox, Claude read and fixed] The build session

**`buildbox.py sync` failed before anything was copied**, and it was a regression this branch
introduced: `MaxDocumentSizeExceeded`, the context at 585 KB of base64 against SSM's 97 KB cap for the
document and its parameters together, because `uv.lock` had joined `images/`. Two fixes, in order: the
lock now resolves for one platform (`tool.uv.environments`, linux x86_64 — 1373 KB → 517 KB), and the
transfer moved to **SSH inside the Session Manager tunnel**, on a key EC2 Instance Connect authorises
for sixty seconds. Nothing new is opened on the host: no listening port, no security group rule, and
nothing through the proxy. First run: 180 298 bytes, nine files, digest matched on the host,
`/opt/awsds/images` owned by `ec2-user`.

**The first build came out at 28.1 GB**, and `docker history` attributed it: the Python layer at
10.7 GB against a 5.2 GB environment, a 109 MB interpreter and **5.4 GB of `/root/.cache/uv`** — uv
unpacks every wheel into the cache and then materialises it into the venv, both in the same layer.
`UV_NO_CACHE=1` inside that `RUN` is the fix, and a later `rm -rf` is not one. The rebuild came out at
**22.7 GB**.

Pushed as `default-v0.2.0` — a **minor**, because the recipe changed. The user's paste:

```
default-v0.2.0: digest: sha256:48b93ba0b527bed792e361e2f284e8a76802df322e19e17e06e1cd63250e176a size: 6582

default-v0.2.0: digest: sha256:b8f461dae73c1b6bc93b084c7009956049ff27a7b1e2591b001fd9d5585f16f2 size: 8893
```

The first is `awsds-prod-ecr-base`, the second `awsds-prod-ecr-dev-env`.

### [user ran the domain writes, Claude applied] The first version bump, and two things it taught

The order the runbook now carries was learned by running it wrong twice.

1. **The apps must go first.** `./scripts/down-studio-apps.py sandbox` deleted a running app for the
   first time since it was written (step 5.2's first exercise): one `JupyterLab/default`, `InService`
   since the 3.1 session. The vendor gates both domain writes on it — *"Before you can update the
   custom images, you must delete all of the applications in your domain."*
2. **A detach is an empty list, not a removed key.** The first detach sent the block with
   `CustomImages` omitted; `update-domain` returned success and **both attachments were unchanged**.
   The vendor's detach page carries the form — *"you will need to leave `CustomImages` blank, such that
   `"CustomImages": []`"*. So an omitted field reads as *unchanged* here, which is the opposite of what
   a full-replace API does, and it is now in `lessons.md`.
3. **The apply**: `1 to add, 1 to destroy` on the image version, re-plan `No changes`. Version **2** is
   `CREATED` with `ContainerImage` at `@sha256:b8f461dae73c1b6b…f16f2` — the digest of the push above.
4. **The re-attach** on version 2, and the read-back is exact: the live block equals the one that was
   sent, and against the detached block the only fields that moved are the two `CustomImages`.

### [user] What a space does now

The user's report, after a space on `default-v0.2.0`:

> Tudo funcionando perfeitamente! Kernels funcionando. Conectividade com internet sem necesidade de
> configurar proxy. Testei instalação de pacotes com Julia, Cargo (Rust), uv, apt. Kernel do R
> funcionando, não cheguei a testar instalação de pacotes novos.

So: the four kernels start, the proxy environment arrives with the image — the by-hand export of
`sg-proxy.md` is no longer needed on this tag, and `apt` works without `-o Acquire::http::Proxy` — and
package installation is exercised in Julia, Rust, Python (uv) and apt. **R is unexercised for
installation**; the kernel starts, and whether `install.packages` reaches CRAN is untested — CRAN is on
no compute plane, so the expected answer is a refusal and the image is the delivery path (3.1's
`conda`/CRAN decision, still open).

---

## 2026-09-11 — the tenth sitting: the remote IDE opens, and it is outside the controls written for it

*One sitting closed three things — 8.4's delivery, 3.1's last ecosystem and decision 6 — and opened the
one the stage had left for a decision: step 7. The user drove every provocation from two machines; the
readings are mine.*

### [user] 8.4's delivery, with a negative control nobody asked for

The user's report, from a Code Editor space on `default-v0.2.0`:

> Abri o code editor com a imagem nova. Instalei extensões rust-analyser, julia, claude code. Todas
> instalaram com sucesso e estão funcionando. Abri uma outra instância com a imagem padrão do
> SageMaker, e as falhas de instalação acontecem (conforme esperado).

So the mechanism is decision 8's `ENV` reaching the `codeeditorserver` supervisord program, and the
stock-image space is the contrast that says so. **[Claude]** attribution from `/awsds/prod/proxy`, one
Sandbox address, 15:30-15:32Z: `open-vsx.org:443 200 TCP_TUNNEL` for the API and
`openvsx.eclipsecontent.org:443 200` for the bytes — **18 requests, 128.9 MiB**, the largest single
transfer 102,238,249 bytes. Step 8's owed delivery is closed.

### [user ran it, Claude read] 3.1 closes on R, and the tool names nothing

The recipe needed three corrections before it measured the network at all: R lives in its own conda
environment (`/opt/conda/envs/r/bin/R`), its library is root-owned so `install.packages` needs an
explicit writable `lib`, conda-forge's `r-base` sets no mirror so `repos=` must be given, and the test
package has to be **pure R** (`R6`) or a missing compiler answers instead of the perimeter. The run,
pasted verbatim:

```
> capabilities("libcurl"); getOption("download.file.method")
libcurl
   TRUE
NULL
> download.file("https://pypi.org/pypi/requests/json", tempfile(), quiet = TRUE)  # controle positivo
> install.packages("R6", lib = "~/R/library", repos = "https://cloud.r-project.org")
Warning: unable to access index for repository https://cloud.r-project.org/src/contrib:
  cannot open URL 'https://cloud.r-project.org/src/contrib/PACKAGES'
Warning message:
package 'R6' is not available for this version of R
```

```
$ curl -sS -o /dev/null -w '%{http_code}\n' https://repo.anaconda.com/pkgs/main/noarch/repodata.json
curl: (56) CONNECT tunnel failed, response 403
000
```

- **R needs no proxy configuration of its own**: `capabilities("libcurl")` is `TRUE` with
  `download.file.method` unset, so libcurl reads the image's variables. The positive control succeeded
  in the same process, which separates the name from R's plumbing.
- **[Claude] The proxy log names both refusals** where R does not:
  `CONNECT cloud.r-project.org:443 403 TCP_DENIED` **three times in one second** — R tries more than one
  index candidate — and `CONNECT repo.anaconda.com:443 403 TCP_DENIED` at 15:50:31Z, against
  `pypi.org:443 200` with a 200,226-byte body at 15:50:10Z, the control.
- **R's message points at the wrong thing.** *"package 'R6' is not available for this version of R"* is
  what a user sees for a perimeter refusal. The `curl` half says `403` outright. Same refusal, two
  legibilities, and the attribution came from the log either way.

### [user] Decision due 6, closed on its original two: CRAN in, conda out

> Podemos ir pela opção (b).

**[Claude]** `cloud.r-project.org` added to `proxy_allow_sandbox` in
[`hub-anchors.tf`](../../terraform-live/production/networking/hub-anchors.tf) — 24 entries to 25,
`terraform validate` clean, `./scripts/check-tf-conventions.py` OK, **not applied**, so `DN-3` is red
until it is. conda's two names stay refused: the image build reaches them through the `open` build
plane, and a solver run inside a space would move the SageMaker Distribution's own pins. What CRAN does
not buy is the compiled half — it serves source packages, so `images/dev-env/r/conda-packages.txt`
stays the delivery path for anything with C or Fortran in it.

### [user] The remote IDE, connected from a second machine

The user's account of the flow, which is the record of what was done:

> num outro computador (windows) com uma instalação do VSCode, instalei o suplemento AWS. O suplemento
> oferece um painel específico do sagemaker. Nesse painel, ele tem a opção de logar (similar ao que tem
> descrito no site da AWS sobre uso remoto do VSCode). Loguei passando o domínio sagemaker. Ele
> autenticou. Em seguida abriu uma nova janela de sessão remota SSH , e consigo ver exatamente a mesma
> tela que aparece no VSCode por dentro do SageMaker, com as pastas.

### [Claude] Who made the call — 7.2 answered, and the method table was wrong twice

CloudTrail in Sandbox, two `StartSession` calls 13 seconds apart:

| field | 16:02:15Z and 16:02:28Z |
|---|---|
| principal | `datazone_usr_role_<project>_<env>` — **the project role**, by role id |
| session name, `sourceIdentity` | `<idc-user-id>@<env-id>` — the Identity Center user id, inside the role session |
| `sourceIPAddress` | the laptop's own public address — not the proxy's Elastic IP, not an AWS-internal one |
| `userAgent` | `aws-sdk-js/1.0.0 … os/win32#10.0.26100 lang/js md/nodejs#24.15.0` |
| resource | `space/<domain-id>/remote-editor`; `streamUrl` to `wss://ssmmessages.us-west-2.amazonaws.com/…` |

Beside it, 2026-09-10 19:37:27Z: the **same role**, the same address, a Chrome user agent — the portal's
deep link, refused with `ValidationException … does not have remote access enabled` because that space
had the flag off. So both available methods call it **client-side as the project role**, and the stage's
table was wrong about the principal in row 1 (*server-side*) and row 2 (*the persona*). Consequences:
`DenyControlPlaneOffVpn` and 6a's tag pair never evaluate, the channel worked with the laptop off the
VPN, and decision 4's repair has to land on the project role. Two keys exist without Identity Center
*attributes for access control*: `aws:SourceIdentity`, and the space's `OwnershipSettings.OwnerUserProfileName`,
which carries the same user id.

### [Claude] 7.3 read back, and the size is not the one the step priced

`describe-space` on `remote-editor`: `RemoteAccess: ENABLED`, `AppType CodeEditor`, image
`awsds-sandbox-dev-env` **version 2**, `ml.t3.xlarge`, idle timeout 60 minutes, 64 GB EBS, the `shared`
S3 mount, `SharingType Private`. Priced the same day from the Pricing API:
`USW2-Studio:CodeEditor-ml.t3.xlarge` **0.200/h**, `SAE1` 0.323 — twice the `ml.t3.large` floor, and the
space path carries no ceiling to refuse it (`PRICING.md` §8).

### [Claude] Decision due 5, answered by measurement — and the first answer was wrong

The proxy log, same space, after the session came up:

```
16:02:19  CONNECT update.code.visualstudio.com:443  403 TCP_DENIED
16:02:55  CONNECT update.code.visualstudio.com:443  403 TCP_DENIED
16:02:56  CONNECT update.code.visualstudio.com:443  403 TCP_DENIED
16:08:10  CONNECT marketplace.visualstudio.com:443  403 TCP_DENIED   (x2)
16:09:30  CONNECT marketplace.visualstudio.com:443  403 TCP_DENIED   (x3)
16:09:40  CONNECT marketplace.visualstudio.com:443  403 TCP_DENIED   (x2)
```

The space tries the vendor's default for both the server and the `.vsix`, the plane refuses both, and the
session works: Remote - SSH *"will attempt to download on the remote host, and fail back to downloading
VS Code Server locally and transferring it remotely"*, which is the `Copying VS Code Server to host with
scp` line the user saw. **No Microsoft name joins the compute plane**, and the estate pays nothing.

**Two of my own readings were wrong before this one, and both were absences** (Lesson 62). `ls
~/.vscode-server/bin` returned nothing and I read it as *no Microsoft server in the space* — the layout
is `~/.vscode-server/cli/servers/Stable-<commit>/` and six node processes were running from it. And
eight hours of the proxy log carried no Microsoft name, read as *the server never crossed the proxy* —
the log lags by minutes, the window's last line was 16:00:20Z and the `403`s are stamped 16:02:19Z. The
conclusion that survived is the same one, but it was true by luck the first time.

### [Claude] The first session's egress by host, and two refusals nobody had named

From `/awsds/prod/proxy`, the half hour around the first connection (15:30-16:00Z), one Sandbox
container, ordered by bytes:

| host | reading | what it is |
|---|---|---|
| `openvsx.eclipsecontent.org` | 200 — **128.88 MiB** in 18 | 8.4's three extensions |
| `aws-language-servers.us-east-1.amazonaws.com` | 200 — **52.44 MiB** in 2 | the Toolkit's language servers, the host 8.8 had already measured at 52.4 MiB. Allowed by the plane's `.amazonaws.com` entry and holding no endpoint, so a **public** call |
| `files.pythonhosted.org`, `pypi.org` | 200 — 36.72 + 6.58 MiB | wheels the IDE's own components pull |
| `idetoolkits.amazonwebservices.com` | 200 — 15.69 MiB in 14 | named by decision 6 at 8.6 |
| `idetoolkits-hostedfiles.amazonaws.com` | 200 — 0.16 MiB in 22 | **a fourth IDE host no decision names.** It works only because `.amazonaws.com` is on the plane, and it has no endpoint, so it leaves publicly — the fail-open row of `NETWORK.md`'s own table, happening unremarked |
| `api.anthropic.com` | **403 × 17** | the Claude Code extension the user had just installed, reaching its own service. On no plane: the extension installs, and cannot work |
| `westus-0.in.applicationinsights.azure.com`, `eastus-4.in.…` | **403** | editor telemetry nobody asked for, refused. Logged as `POST https://…/v2.1/track`, not `CONNECT` |
| `dzd-<id>.sagemaker.us-west-2.on.aws` | **403** | the documented shape rather than a finding: `on.aws` is on the DNS Firewall list so the name resolves, and it has no endpoint, so the proxy refuses it — `NETWORK.md`, *resolving is not reaching* |

**Two rows are decisions waiting rather than defects.** `api.anthropic.com` is decision 6's class of
question — an extension is worth what the names it may reach are worth — and
`idetoolkits-hostedfiles.amazonaws.com` is the argument for naming the IDE's hosts one at a time: a
family entry hides both the dependency and the loss of `aws:SourceVpce`.

### [user ran the probes, Claude read] Two IDE servers in one container

```
221  /opt/conda/share/sagemaker-code-editor/node …/out/server-main.js --port 8888 --base-path /codeeditor/default
513  /home/sagemaker-user/.vscode-server/cli/servers/Stable-4fe60c8b…/server/node …
```

| | Code Editor, from the portal | the remote session |
|---|---|---|
| version | **1.119.1** (`product.json`) | **1.127.0** — the client's own |
| gallery | `https://open-vsx.org/vscode/gallery` | `https://marketplace.visualstudio.com/_apis/public/gallery` |
| extensions | `~/sagemaker-code-editor-server-data/extensions` — `rust-analyzer 0.4.3045`, `aws-toolkit 3.101.0`, Q, the Python and Jupyter set | `~/.vscode-server/extensions` — `aws-toolkit 4.15.0`, `language-julia 1.238.2` |

Both directories are on the space's EBS volume, so both survive a restart and neither is in the image.
The AWS Toolkit sits in both at **different versions**, which is the clearest statement of what the
split means. `~/.sagemaker_remoteAccess_do_not_delete/sagemaker-remote-access-server` is AWS's own
binary, 6.87 MB, `mtime` 2026-09-04, in a directory created at 15:57 — between the credential vend at
15:52:45Z and the `StartSession` at 16:02:15Z — and its bytes are in no proxy log, so the service
delivered it.

**That settles the extension question the sitting kept returning to.** `Install in SSH` installs in the
space, in the VS Code Server's directory; installing "from the remote environment" had been installing
into the *other* server's directory, through the *other* gallery. A version complaint naming the
client's version is the marketplace offering a build that wants a newer editor — not the remote runtime,
which is the client's own build.

### [user] The client pinned to the image's version

The user chose to pin the Windows client to `1.119.1` — the version AWS pins in the image — from the
archive build, which needs no administrator and does not update itself. **[Claude]** verified the
download service before handing it over: `https://update.code.visualstudio.com/1.119.1/win32-x64-archive/stable`
redirects to commit `974500e6…`, sha256 `6fd3396113d865571811497949a6c01784102e24f076e95a207d66918475894b`
(arm64 `6438dc885a…`), and stable that day was **1.137.0**. The `data` folder beside `Code.exe` is what
keeps the pinned install out of `%APPDATA%\Code` and `%USERPROFILE%\.vscode`, and
`remote.downloadExtensionsLocally` plus `remote.SSH.localServerDownload` are what move the download to
the laptop. A second session was being set up on the pinned client when this entry was written; the
extension install through it is the reading that is still owed.

### [Claude] What this sitting wrote down

[`remote-ide.md`](../plan/runbooks/remote-ide.md) (7.8, the runbook, with the Windows section from the
user's own draft), the stage file's corrected method table and its three closures, `PRICING.md` §8's
`ml.t3.xlarge` row, `NETWORK.md`'s plane count and the remote-IDE paragraph, two `REFERENCES.md` rows
for VS Code's own pages, Lesson 62, and the proxy log's ingestion lag as a trap in
[`log-debugging.md`](../plan/runbooks/log-debugging.md) §8.

### [user] The pinned client connects, and `rust-analyzer` works

> Consegui subir a sessão remota no VSCode. Consegui instalar o rust-analyser. Ele funcionou
> corretamente num projeto rust.

With the extension's own log carrying, four times between 18:29:19Z and 18:30:50Z:

```
ERROR can't load standard library, try installing `rust-src` sysroot_path=/opt/rust/rustup/toolchains/1.98.0-x86_64-unknown-linux-gnu
```

### [Claude] The proxy log for that session, and the one thing it cannot attribute

**The currency check first** (Lesson 62): the group's newest line was 18:30:49Z against a wall clock of
18:33:48Z — a three-minute lag, so the window does cover the install.

The new container is `10.20.116.89`, 39 requests. At **18:29:17Z, `marketplace.visualstudio.com` `403
TCP_DENIED` × 3**, and the extension installed and ran anyway. No host in the marketplace or
`vsassets` families answered `200` anywhere in the window, so **no `.vsix` crossed the proxy** and the
bytes came through the session — the perimeter reading is the same as yesterday's.

**What this log cannot separate**: whether `remote.downloadExtensionsLocally` stopped the remote
download (leaving those three as the extension host's own gallery queries) or whether the download was
refused and VS Code fell back to fetching locally. Both end with no marketplace bytes and a working
extension. The instrument that would settle it is the **client's** Extensions output channel, not
anything in the estate. Recorded as unattributed rather than as a setting proven.

### [Claude] What else the session asked for, and one name that is new

| name | reading | what it is |
|---|---|---|
| `github.com` × 4, `api.github.com` × 3, `raw.githubusercontent.com` × 3 | **403** at 18:25:24-18:25:30Z | the IDE's startup traffic, refused by decision 6's removal of source control from this plane |
| `mobile.events.data.microsoft.com` × 3 | **403** | VS Code telemetry, a name not seen before — the same class as the Application Insights pair, and refused the same way |
| `cognito-identity.us-east-1.amazonaws.com` × 4, `idetoolkits-hostedfiles.amazonaws.com` × 2 | 200 | the Toolkit's own, through the plane's `.amazonaws.com` entry, so public calls |
| `index.crates.io` **2.07 MiB**, `static.crates.io` **0.34 MiB** | 200, 18:30:48-49Z | `cargo` fetching the registry index and crate sources while `rust-analyzer` ran — the Rust ecosystem's first attributed reading in this estate, on plane entries that were already there |

The other container in the same window (`10.20.101.127`, 108 requests) ran an `apt` pass:
`archive.ubuntu.com` and `security.ubuntu.com`, about 30 MiB of package indexes, all `200`.

### [Claude] `rust-src` is missing from the image, and the reason is in the Dockerfile

The error names the mechanism: `images/dev-env/Dockerfile` §4 installs the toolchain with
`rustup-init … --profile minimal --component rustfmt --component clippy`, and **the `minimal` profile
does not carry `rust-src`**, which is what `rust-analyzer` reads to index the standard library. The loss
is completion, hover and go-to-definition for `std`; analysis of the user's own crate is unaffected,
which is why nothing looked broken. It announces itself only in the extension's log.

**Fixed in the image** (`--component rust-src` added, with the measurement in the comment beside it),
so it arrives on the next build — this is not repairable from a space: `RUSTUP_HOME` is `/opt/rust/rustup`,
root-owned and `a+rX`, so `rustup component add` needs `sudo` and whatever it writes dies with the
container. The stopgap for the session in hand is exactly that, and it works today because the v0.2.0
sudoers file keeps the proxy variables and `static.rust-lang.org` is on the plane:

```bash
sudo rustup component add rust-src
```

### [Claude⚡, authorized in chat] The parameter carries CRAN

Recipe A, and the plan applied was the file that was read: `0 to add, 1 to change, 0 to destroy` on
`aws_ssm_parameter.proxy_allowlist`, then a re-plan of **`No changes`**.
`/datascience/prod/proxy/allowlist` is **version 8** (from 7), `LastModifiedDate`
2026-09-11T16:05:43-03.

- **`DN-1`..`DN-4` all pass**, and `DN-3` is the one that moved: *5 planes, entry for entry — the first
  link of code → parameter → host*. `DN-1` resolves 24 exact hostnames (the suffix entries are not
  hostnames), CRAN among them.
- **`PX-1`, `PX-2`, `PX-5` pass; `PX-3` is unanswered by design.** The second link needs `--on-host`
  (`ssm:SendCommand`, a write API carrying only reads), and the host re-renders when its association
  runs, so the reading belongs minutes later — the parameter is the source of truth for what *should*
  be enforced, never for what is.
- **Owed, and it is one line in a space**: `install.packages("R6", …, repos = "https://cloud.r-project.org")`
  should now succeed, and the same name should read `200 TCP_TUNNEL` in `/awsds/prod/proxy` instead of
  `403 TCP_DENIED`. That is the only proof that the chain reached the running file.

### [user ran it, Claude read] The chain closes on CRAN, and it dates itself

The first retry, at 19:17:43Z, was still refused — the association had last run at 19:00:31Z, five
minutes **before** the parameter write, so the running `squid.conf` was still the 24-entry one. It also
cost a second reading first: `~/R/library` did not exist in that space (`'lib = …' is not writable`, and
`install.packages` checks the library before touching the network), because the `mkdir` of the earlier
sitting lives on another space's EBS volume — [Lesson 61](../plan/lessons.md) in the hand of whoever
shortened the command to one line. The fact underneath it is worth carrying: R's personal
library is created only when an interactive session prompts for it, so under `-e` it must exist first,
and it lives on the space's EBS volume — **one `mkdir` per space**, not per user. If R use grows, that
becomes an image concern, and not a `mkdir` in the Dockerfile: `/home/sagemaker-user` is mounted over,
so it would be an `R_LIBS_USER` created at start-up.

After the association ran at 19:30:57Z, the same line succeeded:

```
trying URL 'https://cloud.r-project.org/src/contrib/R6_2.6.1.tar.gz'
Content type 'application/x-gzip' length 64507 bytes (62 KB)
downloaded 62 KB
* installing *source* package 'R6' ...
* DONE (R6)
```

**The access log carries the pair on one container address**, which is the cleanest form this reading
takes — no restart in between, so nothing has to be matched across two addresses:

```
19:17:43  10.20.119.67  CONNECT cloud.r-project.org:443  403  3416     TCP_DENIED   (x3)
19:31:56  10.20.119.67  CONNECT cloud.r-project.org:443  200  1293832  TCP_TUNNEL   (the package index)
19:31:57  10.20.119.67  CONNECT cloud.r-project.org:443  200  70816    TCP_TUNNEL   (the tarball)
```

So the whole chain is measured end to end, with a timestamp at every link:

| when | what |
|---|---|
| 19:00:31Z | the association's previous run — the host renders version 7 |
| 19:05:43Z | the apply; `/datascience/prod/proxy/allowlist` becomes version 8; `DN-3` goes green |
| 19:17:43Z | a retry from a space: still `403`, because the parameter is not the running file |
| 19:30:57Z | the association runs again — `cron(0/30 * * * ? *)` |
| 19:31:56Z | the same name, the same container: `200`, and R builds the package |

**An allow-list edit costs an apply plus at most one half-hourly interval**, which is the trade
`reconfigure_schedule`'s own description names, now with numbers. It is also why `DN-3` and `PX-3` are
two checks: nothing about a green `DN-3` says the proxy is enforcing it yet. `PX-3` itself stays
unanswered — it needs `--on-host` — and this reading is its behavioural equivalent, taken from the
running file's own output rather than from the file.

### [Claude] The sitting's record, and what it leaves owed

Branch `claude/6d-remote-ide-and-cran`,
[PR #77](https://github.com/felipenoris/AWS-DataScience/pull/77), one subject per commit: `rust-src` in
the image; CRAN on the plane with `NETWORK.md`; the [`remote-ide.md`](../plan/runbooks/remote-ide.md)
runbook with `REFERENCES.md` and `PRICING.md`; the stage file's corrected method table and its three
closures; Lesson 62 with the access log's ingestion lag and `CLAUDE.md`; this log; the apply; and the
in-space proof that closed CRAN. `make check` OK at every step and `terraform validate` clean on
`production/networking`. The merge is the user's.

**Owed after this sitting**, so the next one does not re-derive it: **7.6** — the tag pair exercised on a
principal that carries it, which today is expected to *permit*, since it evaluates on nobody; **7.7** —
the 12-hour residual, whether a session outlives the tunnel and the portal logout; **7.9** —
`./aws/remote-ide.py`; and **decision due 4**, which now holds every reading it was waiting for. Outside
step 7: 2.4, step 1's persona half, 3.4, 3.5, 3.7, step 5 and step 6. `rust-src` is in the Dockerfile
and arrives with the next build; `PX-3` stays unanswered until someone runs `--on-host`.

### [Claude] The runbook review, and the one claim it had to weaken

Re-reading [`remote-ide.md`](../plan/runbooks/remote-ide.md) against the session produced one new
reading, taken by attributing the Microsoft calls **per container address** rather than per window:

| container | client | `update.code.visualstudio.com` | `marketplace.visualstudio.com` |
|---|---|---|---|
| `10.20.101.127` | current, no client settings | **3** (16:02:19-16:02:56Z) + 1 later | **15** across 17:00-17:03Z |
| `10.20.116.89` | pinned, both settings on | **1** at 18:21:53Z | **3** at 18:29:17Z |

So `remote.SSH.localServerDownload: always` and `remote.downloadExtensionsLocally: true` **reduce the
remote's calls to Microsoft and do not remove them**, and the runbook's first draft said the settings
"only remove the refusals from the path", which is wrong. Every one of those lines is a 3.4 KB Squid
error page, so the perimeter reading is unchanged — no Microsoft byte has ever crossed this plane — and
the operating rule is now written down: **a `403` on either name during a session that works is
expected; a `200` would be the finding.** What the log still cannot say is whether a given remote call
was a download attempt or a version probe; the CLI under `~/.vscode-server/cli` checks for updates on its
own, and the client's Extensions and Remote-SSH output channels are the instrument that separates them.

Three other facts the review moved out of this file and into the runbooks, because they are procedure
rather than record:

- **the settings files are split the way the extension directories are** — which is why 8.4's
  `http.proxy` repair, written on the Code Editor side, reaches nothing on the VS Code Server's side;
  and `~/.vscode-server/cli/servers/` keeps one tree per client version that has ever connected;
- **what pinning the client buys and costs**, now that the remote server is known to carry the client's
  own version: it aligns the two surfaces on one engine version, and it makes *"requires a newer VS
  Code"* more likely for other extensions, not less;
- **R in a space**, into [`sg-proxy.md`](../plan/runbooks/sg-proxy.md): CRAN reachable since the apply,
  the library that must exist first and is one `mkdir` per space, the mandatory `repos=` on a conda-forge
  `r-base`, and the message that blames the R version rather than the perimeter.

And one into [`terraform-changes.md`](../plan/runbooks/terraform-changes.md) Recipe A step 8: a
proxy-plane edit has a second link that lags, with this sitting's five timestamps as its measurement, so
an in-space check before the association's next tick reads a refusal that is not a defect.

**`CLAUDE.md` crossed its 40 KB gate** with this session's additions — 42,805 bytes — and was re-trimmed
to state: the step-7 bullet the CloudTrail reading superseded is deleted, and the MWAA, `NO_PROXY`, VPN,
hub and proxy-plane bullets are cut to what is live. 39,802 after, and the size check passes.

**`make check-docs` stays red, and it is red on `main` in exactly the same way** — counted on both refs
the same evening: 180 broken links under `.claude/worktrees/`, **694** under `.terraform/modules/`, one
account-count prose failure and one `INT-nn` prose failure, identical numbers on each side, so nothing
this sitting wrote enters them. **Two of those four are accepted by decision**:
[Stage 2](../plan/stages/stage-02-terraform-foundation.md) records that `make check` excludes
`check-plan-refs.py` because it is red on prose that predates it — three stage files carry dated
measurements phrased *"all six accounts with a profile"*, and the check cannot tell a historical
measurement from a count that goes stale. The **link** half is the part nobody decided: both directories
hold whole copies of this repository, whose relative links cannot resolve from where they sit. A
suggestion was left to scope the walk to the tracked tree; the size half of the same gate works and is
what caught the `CLAUDE.md` overflow.

## 2026-09-12 — the eleventh sitting: Amazon Q fails in a space, step 10 is planned, and every read the stage allows

*Two parts. The first answers why Amazon Q failed and plans its Free tier as step 10. The second is the
user's instruction to take every reading that needs no write, which closed or half-closed seven steps
and corrected two sentences an earlier sitting had left standing.*

### Amazon Q in a space: where it fails

- **[user] The report.** *"Existe um assistente de programação padrão da AWS no VSCode. Amazon Q. Tentei
  usqr pelo ambiente, mas falhou. Pode verificar nos logs? Quero verificar a diferença de preço dele em
  relqção aos modelos que habilitamos."*

- **[Claude] The proxy did not refuse it.** Three hours of `/awsds/prod/proxy`: every name the extension
  used was `200 TCP_TUNNEL` through the compute plane's `.amazonaws.com` entry —
  `codewhisperer.us-east-1.amazonaws.com` (one tunnel, logged at 22:06:06Z when it closed),
  `aws-language-servers.us-east-1.amazonaws.com`, `aws-toolkit-language-servers.amazonaws.com`, and
  `client-telemetry` and `cognito-identity` in `us-east-1`. One tunnel and then silence is the shape of an
  authorization refusal inside it.

- **[Claude] CloudTrail `us-east-1` carries the refusal**, readable from Sandbox because
  `cloudtrail:LookupEvents` is among the Region ceiling's exemptions: `q:SendMessage` at
  **22:03:08Z**, `AccessDenied`, as the **project role**, from `184.33.8.126` — the proxy's Elastic IP —
  with no `vpcEndpointId` and `userAgent` `api/qdeveloperstreaming`. *"explicit deny in a service control
  policy"*, **naming none**.

- **[Claude] Attributed by reading, not by attempt.** The six SCPs on Sandbox's path (`FullAWSAccess` on
  each level aside) were fetched and every `Deny` evaluated against the request — `q:SendMessage`,
  `us-east-1`, the project role. **Exactly one statement matches: `CTMULTISERVICEPV1` in `p-umksvu5a`**,
  the Control Tower Region ceiling on `Interactive`. No `q:` or `codewhisperer:` action is among its
  `NotAction` entries, and the service answers in `us-east-1`.

- **[Claude] Every other layer permits it.** `SageMakerStudioProjectUserRolePolicy` v75 grants
  `q:StartConversation`, `q:SendMessage` (`AmazonQChatPermissions`) and
  `codewhisperer:GenerateRecommendations` (`CodeWhisperer`), `Resource *`, no condition — **and not
  `q:PassRequest`**. The D13 boundary permits them: its one deny reads `sagemaker:InstanceTypes`, which a
  `q:` request does not carry, so the `ForAnyValue` condition is false. **Amazon Q is on by default in
  Unified Studio and off here by accident.**

- **[Claude] The price, from the price list.** `AmazonQ` offer, published `2026-09-11T12:45:01Z`: **Q
  Developer Pro USD 19.00 per user per month**, identical in `us-east-1`, `us-west-2` and `eu-central-1`;
  no Free-tier SKU, no overage row. Recorded in `docs/PRICING.md` (PR #80).

### Step 10 planned, and the questions it has to answer first

- **[user] The direction.** *"Vamos trabalhar na configuração do Amazon Q na versão free. Ajuste o plano do
  estágio 6d incluindo uma etapa de configuração do Amazon Q Free."* With two questions: whether the
  extension's model picker, which showed an Anthropic model, is the same extension; and *"se o uso do
  amazon Q possui mesmo controle que configuramos no caso do bedrock, sem retenção de dados."* And, during
  the sitting: *"gostaria de prever a possibilidade de migrar para o Amazon Q Pro."*

- **[Claude] The same extension, and Claude models on Bedrock.** The failing call's `userAgent` is Q
  Developer's streaming API, and the space downloaded Q's language servers. The vendor's *Selecting a model
  for Amazon Q chat in IDEs* listed Claude Sonnet 3.7 and Claude Sonnet 4, the second the default, on the
  day it was read, and *Cross-region processing* states Q is *"powered by Amazon Bedrock"*. The models are
  AWS's choice, not this estate's pinned set.

- **[Claude] Not the same control as Bedrock.** Read from the vendor's pages the same day: Q *"stores your
  questions, its responses, and additional context, such as console metadata and code"*, at the Free tier
  in `us-east-1`, under AWS owned keys, with no retention period stated. In SageMaker Studio its content is
  not used to improve the service *"regardless of whether you use the Free-tier or Pro-tier subscription"*;
  in a third-party IDE at the Free tier it may be, *"for model training"* among other uses, with an opt-out
  the administrator cannot enforce; the AI services opt-out policy does not reach the IDE. The `codewhisperer`
  endpoint exists in `us-east-1` alone. **As written, the Free tier does not meet the persistence clause
  Stage 6e was built on**, and Pro changes who may read the content, not where it is stored.

- **[Claude] Step 10 written** into the stage, with decision due 9 (open it at all) gating everything and
  decision due 10 (which surface) before the test. If opened: the three actions the managed policy grants
  as explicit `NotAction`s, never `q:*`; a Region deny and an outright `q:PassRequest` deny in the
  `Interactive` document, since the managed policy is AWS's and moves without this repository; no network
  change; and `docs/plan/runbooks/amazon-q.md` for both audiences, with a section for the move to Pro —
  whose Q Developer profile exists only in `us-east-1` and `eu-central-1`, so this estate's Pro data would
  live in `us-east-1`. Decision due 1 was struck: `codewhisperer` never needed to join the proxy list.

### Every read the stage allows

- **[user] The instruction.** *"Avance em todas as leituras que conseguir e registre todo o andamento no
  log. Abra branch e suba PR."*

- **[Claude] 10.1 — the domain's Amazon Q switch does not exist.** A direct `get-parameter` on
  `/amazon/datazone/q/<domain-id>` and `…/q-enabled` returned **`ParameterNotFound`** in `Data Governance`
  and in `Sandbox`. A named refusal distinguishes absence from a missing permission, so the default holds,
  and closing Amazon Q again is the deny rather than a switch nobody created.

- **[Claude] 10.8 — the Free tier's limits, from the vendor's pricing page** (undated): **50 agentic
  requests per month**, applied *"at the account level when logged in as an IAM user"*. The page says IAM
  user and a space is a role, so a shared allowance for all of `Sandbox` is likely and not yet seen. The
  Unified Studio user-guide pages that may carry the same sentence did not render for reading, twice.

- **[Claude] 3.4, the half the logs carry.** Twenty-four hours of the proxy log: the domain's own URL,
  `dzd-<id>.sagemaker.us-west-2.on.aws`, **refused six times from six source addresses**, one per space
  start — a Studio component that honours the proxy, still decision due 6's. Twenty-four hours of the
  Sandbox DNS Firewall log: **`time.aws.com` blocked 76 times from spaces as well as from the probes** an
  earlier sitting had attributed it to; time synchronisation is UDP, which no HTTP proxy carries. The
  DataZone agent and the S3 Access Grants plugin appear in neither log, since their services have
  endpoints.

- **[Claude] 3.7 — the AL2023 mirror path: two hosts missed it.** 2026-09-07: `10.30.34.210` (24) and
  `10.30.41.92` (53) in the build plane sent `al2023-repos-us-west-2-de612dc2` to the proxy and were refused,
  the day before that plane went `open`; since 2026-09-08 no build host has sent it through the proxy.
  2026-09-12: `probe-perimeter`, booted 14:17:30Z, asked for **`cdn.amazonlinux.com`** and was blocked
  at DNS, while `probe-peering`, booted the same second, resolved the repository bucket.

- **[Claude] 3.7 — `lakeformation`.** Seven days of Lake Formation events held only four operator reads,
  and no lake flow ran — not evidence. Widened to the 90-day window: **202 events between 2026-08-19 and
  2026-09-12, none with a `vpcEndpointId`**. Credential vending for real reads (`GetDataAccess`,
  2026-08-20, `DataScientistAccess`) came from `athena.amazonaws.com` and `glue.amazonaws.com`, provisioning
  from `datazone.amazonaws.com`, the rest from a laptop. Written as decision due 11, recommended to wait
  for Stage 10's engines.

- **[Claude] 5.3 — the layers, into `conventions.md` §5.1.** One table: owner, layer, cost at rest, what
  `make down` does. **A space is not `[E]`** — the step's own wording had it there — because it holds a
  home directory, the `RemoteAccess` flag and a project's S3 connection. Its volume was priced the same
  sitting through the Price List Query API (`pricing:*` is exempt from the ceiling):
  **`UnifiedStudio:VolumeUsage.gp3` USD 0.112 per GB-month in `us-west-2`, 0.2128 in `sa-east-1`**; the
  three spaces of the day, 56 GB, cost **USD 6.27 a month at rest**. Added to `docs/PRICING.md`.

- **[Claude] 6.2 — both halves negative.** `/awsds/sandbox/studio`, created on purpose with 30-day
  retention: **0 bytes, no stream**. `/aws/sagemaker/studio`, AWS's default: **13.6 MB, no retention**,
  holding every app's streams. No SageMaker metric namespace exists to alarm on. Recorded as `AWS_STATE.md`
  `EXC-10`; the repair is a decision.

- **[Claude] 2.4 — the before half.** `./aws/studio.py`: `US-1`..`US-10` pass; its one failed-call list is
  the persona profiles nobody had signed in. The domain names image version 4 on both app types.

- **[Claude] 7.9 — `./aws/remote-ide.py`, written and run.** `RI-1` the seven endpoints available; `RI-2`
  the one remote-access space, `code-v4`, `ml.t3.large`, 8,192 MiB, 0.100/h; **`RI-3` AWS's
  `AllowStartSessionForSpaceRemoteConnection`** (`SageMakerStudioProjectRoleMachineLearningPolicy` v43,
  created 2026-09-04) as the project role's only `StartSession` grant, conditioned on both tags; **`RI-4`
  all six persona sets carrying both deny Sids on the same two keys**; and `RI-5`, **14 `StartSession` calls
  in seven days, all from a laptop's own uplink**, none from the proxy's address or the VPN host's. The
  RI-3 and RI-4 rules were run against fabricated statements — an unconditioned Allow, a one-tag wildcard,
  a renamed tag — and each fails.

- **[Claude] A label of Claude's corrected before it was committed.** `RI-5` first called a laptop-uplink
  address *"a session opened off the VPN"*. The split-tunnel profile sends public AWS API calls out of the
  laptop's own uplink by design, so the same address appears with the tunnel up. The check now says what
  it can: no session came through the monitored profile.

- **[Claude] A stale sentence in step 7.2.** It still said a project-role session succeeds **unscoped**,
  where this log had recorded on 2026-09-07 that AWS's conditioned Allow scopes it. The stage now says
  the call is scoped by AWS and not by this estate, and that the VPN-only half is scoped by nobody.

- **[Claude] What still needs a write or a person.** 2.4's after half needs a reconciliation; 3.4's
  endpoint half is CloudTrail's `vpcEndpointId` for the two plugins; 5.2 and 5.4 are `make` runs; 6.1
  needs the user for four of its rows; 6.3 rewrites `SMUS.md`; 7.6 and 7.7 need a session provoked; step
  10 waits on decision due 9. The two Stage 3 probes were found running since 14:17:30Z, `[E]`.

## 2026-09-12 — the twelfth sitting: the plan revised against the eleventh sitting's readings

*The user asked for the plan to be revised against what the readings found. Most findings changed a
decision or created one, and two belonged to later stages, which is where they were written (Lesson 34).
One further reading was taken to make a new decision concrete.*

- **[user] The instruction.** *"Registre todo o andamento no log. Revise o plano considerando os achados
  desta sessão. Faça commit e suba as alterações no PR em aberto."*

- **[Claude] Decision due 13's control, read before it was proposed.** A space on the wrong image had left
  the DNS Firewall as the only barrier, so the preventive question is whether an app can be refused at
  `CreateApp` for its image. `accessanalyzer validate-policy`, three statements in one document:
  `sagemaker:ImageArns` on `CreateApp`, `CreateSpace` and `UpdateSpace` — **accepted**, with
  `STRING_LIKE_OPERATOR_WITH_ARN_CONDITION_KEYS` and `TYPE_MISMATCH`, which say the key is ARN-typed and
  wants `ArnNotLike`; `sagemaker:ImageVersionArns` on `CreateApp` — **accepted**, the same two warnings;
  `sagemaker:NoSuchImageKeyAtAll` — **`INVALID_SERVICE_CONDITION_KEY`**, the control. The keys exist in the
  catalogue. Whether `CreateApp` publishes them at request time, and whether an app that names AWS's image
  by alias carries one, is the canary's to answer — the gap 6e's `DataRetentionMode` had before its probe.

- **[Claude] What changed in this stage.**
  - **Decision due 4** gained the day's two readings. The *whose space* half is AWS's tag-scoped Allow
    (`RI-3`, `RI-4`). The *VPN-only* half is the whole remaining repair, and `RI-5` gives it a price: an
    `aws:SourceIp` condition keyed to the proxy's address would refuse all 14 sessions of the week, because
    only the monitored profile arrives from that address and the split-tunnel profile — the one used to
    implement the plan — sends public AWS API calls out of the laptop. The repair makes the remote IDE a
    monitored-profile feature; the choice is the user's.
  - **Decision due 12**, where the apps' logs live: adopt `/aws/sagemaker/studio` into `sandbox/sagemaker/`
    with a retention and stop creating the empty group (recommended), or set retention by hand.
  - **Decision due 13**, whether a space may start on any image but the house image, with the validation
    above, the canary probe recommended first, and its cost named: the SMUS default JupyterLab space runs
    AWS's distribution and would stop starting unless that image is exempted by ARN.
  - **6.2** now points its repair at decision due 12, and the verifications list decision 13's two
    questions and closes 10.1's.

- **[Claude] What was written into later stages.**
  - **Stage 11, step 3**: 3.3 records that AWS's Allow is attached and that the week's sessions all came
    from laptop uplinks, so its row reads *scoped by AWS, VPN-only by nobody*; **3.5** writes the wrong-image
    case down as the DNS Firewall being the last barrier, naming decision 13; **3.6** carries Amazon Q's
    residual if decision 9 opens it.
  - **Stage 10, step 0.5**: the `lakeformation` endpoint question, to be re-read when the first engine
    that vends its own Lake Formation credentials runs.
  - **`docs/plan/cost-model.md`**: a kept space's volume, USD 0.112 per GB-month, as the Studio's idle floor
    that `make down` does not reach.

- **[Claude] An inference corrected in four files.** The sitting's records had said *"the extension fell
  back"* to Anthropic's API on the wrong-image space. What was measured is 46 DNS queries for
  `api.anthropic.com` from that space's address; that the Claude Code client made them is by every sign
  true and was never said by the user. Stage 11's 3.5, this stage's decision 13, 6e's verification (v) and
  6e's log now say which part is the reading.

## 2026-09-12/13 — the thirteenth sitting: a query that returned rows, and the querybook's quota

*The user worked in the portal by hand and asked what each object was. Claude answered from read-only
readings and wrote this entry at the user's request. The catalog half of the sitting (the database, the
project path's Lake Formation registration, the table from an upload) moved to
[`log-stage-06f-data-governance.md`](log-stage-06f-data-governance.md) when Stage 6f was written. Times
are UTC; the sitting ran from 2026-09-13 01:45Z.*

### Two SQL surfaces

- **[user] A query and a 402.** Querying `house-price`, the table created by upload (6f log), the Query
  Editor showed:

  ```
  Status code: 402 - The account-level service limit 'SageMaker Unified Studio Querybooks running on sc.t3.medium instances' is 0 Querybooks, with current utilization of 0 Querybooks and a request delta of 1 Querybooks. Please use AWS Service Quotas to request an increase for this quota. If AWS Service Quotas is not available, contact AWS support to request an increase for this quota.
  ```

  and *"Ao disparar um SELECT a consulta executa sem erros, mas não exibe nenhum resultado."*

- **[Claude] The one query that reached Athena returned rows.**
  `select * from "AwsDataCatalog"."mydatabase"."house-price" limit 10` at 02:30:17Z:
  `sqlworkbench:ExecuteQuery`, then `athena:StartQueryExecution` from `sqlworkbench.amazonaws.com` as the
  project role, then `lakeformation:GetDataAccess` for `SELECT` on the table. `SUCCEEDED`, 7,994 bytes
  scanned, **10 output rows**, and `GetQueryResults` called three times.

- **[Claude] The 402 is the querybook's.** A DataZone notebook of type `SQL` was created at 02:30:43Z.
  Six `datazone:StartNotebookCompute` calls between 02:30:48Z and 02:39:14Z returned
  `ServiceQuotaExceededException`, and none of its cells reached Athena. The request named
  `networkAccessType: VPC_ONLY`, `awsds-sandbox-vpc`, both private subnets and the security group
  `datazone-avhvbqn37ty7m8-dev`. In the `datazone` service code, `L-F63F402C` (*Querybooks running on
  sc.t3.medium instances*) read 0 against a default of 5, `L-B3401D17` (*Querybook Runs*) 0 against 5,
  and `L-85C9EC5A` (*concurrent notebook runs per account*) 0 against 15. Of the 81 `sc.*` quotas with a
  default above zero, 79 read 0, and no increase had been requested. The price list carries
  `UnifiedStudio:Notebook-sc.t3.medium` at USD 0.050/h in `us-west-2` and no querybook usage type.

### The quota requests

- **[user] Three requests by hand**, as the infrastructure user (`InfrastructureAccess`, profile
  `awsds-infra-sandbox-1`). The first attempt used the desired value Claude proposed, which was below the
  defaults:

  ```
  for q in L-F63F402C L-B3401D17 L-85C9EC5A; do aws service-quotas request-service-quota-increase --service-code datazone --quota-code $q --desired-value 1 --profile awsds-infra-sandbox-1 --region us-west-2; done

  aws: [ERROR]: An error occurred (IllegalArgumentException) when calling the RequestServiceQuotaIncrease operation: You must provide a quota value greater than the default quota value of 5.0

  aws: [ERROR]: An error occurred (IllegalArgumentException) when calling the RequestServiceQuotaIncrease operation: You must provide a quota value greater than the default quota value of 5.0

  aws: [ERROR]: An error occurred (IllegalArgumentException) when calling the RequestServiceQuotaIncrease operation: You must provide a quota value greater than the default quota value of 15.0
  ```

  Then at the defaults:

  ```
  aws service-quotas request-service-quota-increase --service-code datazone --quota-code L-F63F402C --desired-value 5 --profile awsds-infra-sandbox-1 --region us-west-2

  aws service-quotas request-service-quota-increase --service-code datazone --quota-code L-B3401D17 --desired-value 5 --profile awsds-infra-sandbox-1 --region us-west-2

  aws service-quotas request-service-quota-increase --service-code datazone --quota-code L-85C9EC5A --desired-value 15 --profile awsds-infra-sandbox-1 --region us-west-2
  ```

  *"Os pedidos retornaram como `PENDING`."*

- **[Claude] Read back at 03:46Z.** `list-requested-service-quota-change-history`: `L-F63F402C` at 5,
  `PENDING`, created 03:43:22Z; `L-B3401D17` at 5, `PENDING`, 03:43:27Z; `L-85C9EC5A` at 15,
  **`CASE_OPENED`**, 03:43:30Z and updated seven seconds later. The three applied values still read 0. A
  request equal to the default was accepted, although the refusal asks for a value *"greater than the
  default"*.

- **[Claude] Recorded the same sitting.** `SMUS.md` §"Querybook compute" and `PRICING.md` §8. The catalog
  half's records are listed in the 6f log. `make check` OK.

- **[Claude] Owed once the requests are approved.** The querybook compute's first run: its calls, their
  path through the endpoints and the proxy, and the usage type it bills under.

---

## 2026-09-18 — the fourteenth sitting: which door the SMUS components take, and three of 6.1's rows

*Claude's sitting, read-only throughout, as `awsds-infra-sandbox-1` and `awsds-infra-data`. It closes
3.4's endpoint half and three of 6.1's seven rows. Times are UTC. `sandbox/egress` was **down** the
whole sitting — two gateway endpoints and nothing else — so every reading here is CloudTrail history,
never a live call from a space.*

### 3.4 — the two components the logs could not name, named from the door they took

- **[Claude] The DataZone agent uses the endpoint, and the public half is the laptop.** Fifty
  `datazone.amazonaws.com` events since 2026-09-09 split cleanly by source, and the split is the
  attribution 3.4 was missing:

  | source | calls | user agent | door |
  |---|---|---|---|
  | `10.20.21.239`, `10.20.74.222` (spaces) | 19 | Boto3, `aws-cli/2.35.21` | `vpce-0af6db1ab91108db6` |
  | a laptop's own uplink | 31 | Mozilla on Windows, `aws-sdk-js` on `win32` | public |

  `GetDomainExecutionRoleCredentials` (12), `ListConnections` (6) and `GetUserProfile` (1) went through
  the endpoint; `ListEnvironments`, `ListEnvironmentBlueprints`, `GetEnvironment`, `GetConnection`,
  `GetProject`, `GetDomain` and `GetProjectProfile` are the browser's. **`ListConnections` appears on
  both sides**, which is what makes the per-name reading useless and the per-source reading the answer:
  the same API is called by the agent in the space and by the portal in the browser, and only the
  second is public.

- **[Claude] The S3 Access Grants plugin uses the gateway endpoint, and the first reading of it was
  wrong.** Fifty `GetDataAccess` events since 2026-08-20 carry `vpce-0cc3e139c1167ca83` from six space
  addresses. That id was read as an Access Grants interface endpoint until `describe-vpc-endpoints`
  named it: it is the account's **S3 gateway endpoint**, `com.amazonaws.us-west-2.s3`, one of the two
  gateway endpoints that are all `sandbox/egress` leaves behind when it is down. So the vending call
  takes the private door, and the door is the one `[P]` endpoint the estate never tears down (INT-05).

- **[Claude] Two `GetDataAccess` shapes are not the plugin.** Four calls carry
  `sourceIPAddress: athena.amazonaws.com` — Athena vending service-side for a query, the shape 3.7
  already found for `lakeformation` — and eight arrive from laptops with no `vpcEndpointId`, as the
  project role, on the days the portal was used. Neither is a space, and neither is a finding; they are
  recorded so the next reader does not attribute them to the image.

### 6.1 — three rows answered by reading, four still needing a provocation

- **[Claude] (xiv) The blueprint's manage-access role is a Lake Formation administrator.** Sandbox's
  `DataLakeSettings` names **three** `DataLakeAdmins`: `InfrastructureAccess`, which
  `consumer-data-v0.5.0` declares and holds under `ignore_changes`, plus
  **`awsds-sandbox-smus-provisioning`** and **`awsds-sandbox-smus-manage-access`**, which this
  repository never wrote. That is open question 24's other half, answered: the seat is real, the
  service took it, and `DL-13` is what notices it moving.

- **[Claude] (xv) A blueprint-created database arrives without `IAMAllowedPrincipals`.**
  `CreateDatabaseDefaultPermissions` and `CreateTableDefaultPermissions` are both `[]` in Sandbox, and
  `list-permissions` for `IAM_ALLOWED_PRINCIPALS` returns nothing on `mydatabase`, on `default` or on
  `mydatabase.house-price`. Stage 5's clearing therefore holds for the objects the portal creates, not
  only for the ones Terraform does.

- **[Claude] (xix) An S3 call from a project subnet presents the account's gateway endpoint.**
  `vpce-0cc3e139c1167ca83`, on every `GetDataAccess` from a space — the only candidate, as the step
  predicted, and now measured rather than reasoned.

- **[Claude] Two settings were read in the same call and are recorded because nothing else names
  them**: `AllowExternalDataFiltering` is `false` with an empty allow-list, and `Parameters` carries
  `CROSS_ACCOUNT_VERSION: 4` (Stage 1d step 11's setting, read back here) and `SET_CONTEXT: TRUE`.

- **Still owed in 6.1**: (iii) the two-AZ blueprint acceptance, (viii) a VPC-only space starting on the
  endpoint set, (xvi) the grant the portal writes when it fulfils a subscription — which needs a
  subscription, so it belongs with [6f](log-stage-06f-data-governance.md) step 2.2 — and (xvii)
  whether `datazone:Get*` reaches `GetEnvironmentCredentials`, which is an attempt and not a read
  (open question 20).

### One sentence of step 10 changes

- **[Claude] `q:PassRequest` is granted today, on a role step 10.5 does not name.** Reading the domain
  execution role for [6f](log-stage-06f-data-governance.md) step 1.2 found
  `SageMakerStudioDomainExecutionRolePolicy` **v23** granting `q:PassRequest` to
  `awsds-data-studio-domain-execution`. Step 10.5 argues for denying that action on the grounds that
  *"the managed policy does not grant it today"* — which is true of the **project** role's policy, the
  one 10.1 read, and false of the domain execution role's. The statement stays worth writing; what the
  reading changes is that it is closing an open door rather than pre-empting a future one.

## 2026-09-19 — the fifteenth sitting: source control returns to the compute plane

**[user] "Peço voltar com as URLs do github no allow-list do sandbox."** This reverses step 8.6's
removal of 2026-09-09, taken by the same hand. The question that led here was a different one — whether
GitHub was still on the plane at all — and the answer was read from both sides before the request:
**no GitHub name appeared on any of the five planes**, in the code or in the deployed parameter, the
only non-comment match in `hub-anchors.tf` being a module `source` URL.

**[Claude] What the reading found, and is worth keeping when the entries change again.** GitHub was
reachable from two of the five planes the whole time, and by a different mechanism than a list.
`production-foundation` and `tunnel` are `open`, so their empty list is a **deny** list and permits
everything; `production-workloads` and `staging-foundation` are allow-lists that are empty and
therefore refuse everything. Only `sandbox-foundation` was refusing GitHub by name. So the buildbox
and a laptop on the tunnel never lost it, and the removal only ever bound a space.

**[Claude] The three names restored**, unchanged from what came off: `github.com`, `api.github.com`,
`raw.githubusercontent.com`. Twenty-nine entries to thirty-two.

- **The argument that removed them is not withdrawn by the restore**, and it now sits beside the
  entries rather than in git history, where an editor of this list would not find it: source control
  is the path by which code, and whatever a notebook has put beside it, leaves a governed environment,
  and `objectives.md` names data-leakage protection as a requirement of its own. What the restore buys
  back is a `git clone`, `fetch` and `push` from a space — measured working at step 3.1 on 2026-09-08,
  while the names still stood.
- **Three names and not a namespace.** `dstdomain` matches a bare entry exactly, so `github.com` covers
  neither of the other two and `.github.com` would authorise every host anyone publishes under it. The
  exactness has a cost worth writing down before someone reports it as a defect: **an HTTP redirect is
  a new request with a new name**, so a release tarball or anything else landing on
  `codeload.github.com` or `objects.githubusercontent.com` is still refused. Neither was ever on this
  plane, and adding one is this decision again rather than a repair of it.

**[Claude] Applied 2026-09-19, Recipe A, `awsds-infra-prod`.**

- `0 to add, 1 to change, 0 to destroy` — the SSM parameter alone — `Modifications complete after 2s`,
  and the re-plan reads `No changes`.
- **`/datascience/prod/proxy/allowlist` went version 9 to 10 at 20:13:23Z.** The deployed value carries
  thirty-two entries on this plane and the three GitHub names among them.
- **`DN-1`, `DN-2`, `DN-3` and `DN-4` pass**, `DN-3` against the parameter: 5 planes, entry for entry.
  `make check`, `make check-docs` and the commit hooks are green.
- **`PX-3` is unmeasured**, as at the sitting's other apply: both hub hosts are stopped, so there is no
  running `squid.conf` to compare the parameter against. The second link closes after `make hub-up`,
  read with the fenced `./aws/proxy.py --on-host`.

**[Claude] What this dates elsewhere.** [`remote-ide.md`](../plan/runbooks/remote-ide.md) carried the
removal twice — once in the paragraph on the session as a **file channel**, once as the reason its
file-copy procedure exists. The first was never a claim about the list and its point survives: a
tunnel that carries any file in either direction is not described by a list of names, whatever is on
it. The second is now a window with two dates, and the procedure stays written because a host that
cannot reach GitHub still needs it and because a redirect target is refused even today.

**[Claude] What this sitting did not do.** No decision file was opened. Step 8.6 and 6d decision 6 are
where the removal is argued, and a reader who finds the entries back on the plane needs both this entry
and those, which is why the code comment names the date it reverses rather than only the date it was
written.

### `PX-3` closed, and what the wait measured

**[user] Ran `make hub-up`, then `./aws/proxy.py --on-host`.** The first reading, 20:25Z, **failed
`PX-3`**: the parameter carried 32 entries on `sandbox-foundation` and the host's own `squid.conf`
carried 25, missing all seven names added that day — the four Anthropic ones and the three GitHub
ones.

**[Claude] The cause is the clock, not the configuration**, and four read-only calls settled it.

| Event | UTC |
|---|---|
| association last ran | 20:00:40 |
| `make hub-up` started the host | 20:04:55 |
| parameter to v10 | 20:13:23 |
| first `--on-host` reading, `PX-3` fail | ~20:25 |
| association ran again, `Success` | 20:30:53 |
| second `--on-host` reading, `PX-3` pass | ~20:32 |

The association is `cron(0/30 * * * ? *)`, so the host came up four minutes after a tick and waited
for the next one. **Starting the host renders nothing**: it served the `squid.conf` on its root volume
from its previous session throughout. Version 9 is the proof that the lag is not bounded by how recent
the edit is — it was written at 17:12Z, while the host was stopped, and no start ever rendered it.

**[Claude] The association's own report is useless for this, by construction.**
`get-command-invocation` on the execution returns `Status: Success` and **empty stdout**: the render
script says nothing about what it wrote. That is the sentence already in `proxy.py`'s section 4 —
*"its silence is indistinguishable from success, which is the whole reason this check exists"* — and
this sitting is the first time it was the difference between a right and a wrong answer.

**[Claude] Second reading, 20:32Z: `PX-3` passes**, *"5 planes, entry for entry - the render is
current"*, 32 against 32. The chain `code -> parameter -> host` is closed on both of the day's applies,
and every check in both instruments is green: `DN-1`..`DN-4` and `PX-1`, `PX-2`, `PX-3`, with `PX-4`
the standing note about the absent Log Archive export.

**[Claude] What this corrects, and where it is written.** `NETWORK.md` said an allow-list edit is
*"an apply plus at most one interval"*. That is true of a running host and false after `make hub-up`,
where the proxy enforces the **previous session's** allow-list for up to one interval, whatever the
edit's age — so a spoke raised inside that window is filtered by a policy nobody is looking at. The
paragraph now carries both halves, and the platform behaviour joins
[`lessons.md`](../plan/lessons.md)'s second list: a schedule-only State Manager association does not
fire when an instance starts.

### The restore exercised from a space

- **[user] "Testei o ambiente SageMaker e a conexão com github funcionou."** The first behavioural
  proof of the restore, and the only kind `PX-3` cannot give — its own report says *"What it cannot
  see: whether a request succeeds"*. Code, parameter, host and a real request now agree.

- **[Claude] What this entry does not say**, so a later reader does not take it for more than it is
  (Lesson 37). **Which operation ran is not recorded here** — `clone`, `fetch`, `push` and a plain
  `https` fetch are four different things and the report names none of them. Neither is the space's
  address, the repository, nor whether any of the three names carried the request or only
  `github.com`. The confirming reading is the proxy access log for the window, `/awsds/prod/proxy`,
  which carries the requested hostname and the byte counts; **it was not taken, because the SSO
  session expired before it could be**. It is owed, and it is cheap.

- **[Claude] What stays true regardless**, and is the thing to check first if a later fetch fails:
  a redirect is a new request with a new name, so anything landing on `codeload.github.com` or
  `objects.githubusercontent.com` is still refused. Neither was ever on this plane.

### The GitHub session read back

**[Claude] The proxy access log over the same window**, all from the one space address
`10.20.127.202`, 20:59:37 → 22:17:13Z, 122 requests across the family.

| host | reading | bytes |
|---|---|---|
| `github.com` | **200 `TCP_TUNNEL` × 54** | 9,682,214 |
| `api.github.com` | **200 `TCP_TUNNEL` × 29** | 217,601 |
| `raw.githubusercontent.com` | **200 `TCP_TUNNEL` × 7** | 66,164 |
| `release-assets.githubusercontent.com` | **403 `TCP_DENIED` × 18** | 62,020 |
| `cli.github.com` | 403 × 3 | 10,218 |
| `gist.github.com`, `ssh.github.com`, `objects.githubusercontent.com` | 403 × 2 each | ~6,850 each |
| `codeload.github.com`, `uploads.github.com`, `github-cloud.githubusercontent.com`, `pipelines.actions.githubusercontent.com`, `ghcr.io` | 403 × 1 each | ~3,430 each |

**[Claude] The restore does what it was asked for, and the refused names are a longer list than the
code comment guessed.** The three restored names carried 9.9 MB and every clone, fetch and API call in
the session. The entry written when they went back named `codeload.github.com` and
`objects.githubusercontent.com` as the redirect targets left out; the log names **ten**, and the
most-refused by a wide margin is `release-assets.githubusercontent.com` at eighteen, which neither of
the two guesses would have covered. The comment now carries the measured list instead of the guess.
**None of them is needed for what the restore was asked for**, which is why they stay off rather than
joining as a repair.

**[Claude] Two refusals in the same window are the perimeter working and are worth noting where
someone will find them.** `169.254.170.2` — the container credentials endpoint — was requested twice
through the proxy and refused twice by `deny to_private`, as was `10.32.0.10`. That is `PX-2`'s
ordering property doing its job on live traffic rather than in a configuration read. `example.com`,
`conda.anaconda.org`, `repo.anaconda.com` and `registry.npmjs.org` were each refused too, the standing
negative controls.

### The refused names joined the plane, less one

**[user] "Adicione as urls do github que foram negadas."** Then, while the first plan was being
saved: **"não precisa incluir na allow-list url que utiliza ssh."** So nine of the ten the reading
named, and `ssh.github.com` left off.

**[Claude] The nine, in the order the log ranked them**: `release-assets.githubusercontent.com` (403
× 18), `cli.github.com` (× 3), `gist.github.com` and `objects.githubusercontent.com` (× 2 each),
`codeload.github.com`, `uploads.github.com`, `github-cloud.githubusercontent.com`,
`pipelines.actions.githubusercontent.com` and `ghcr.io` (× 1 each). Thirty-two entries to forty-one.

**[Claude] Why `ssh.github.com` was worth naming before it was added, and why it is worth a sentence
now that it was not.** It serves SSH on 443. The proxy's global guard permits `CONNECT` to 443 and the
proxy does not inspect what the tunnel then carries, so that one entry would have made `git` over SSH
from a space work, with a key — a channel no other name here opens, and one the HTTPS entries do not
imply. Its two refusals in the reading stay refusals. A later `Connection refused` on that name is
this decision rather than a fault, which is the sentence the code comment now carries.

**[Claude] Two of the nine are not fetch paths either**, recorded where the entry is rather than
here alone: `ghcr.io` makes an arbitrary container image pullable into a space, and
`uploads.github.com` is the release-asset upload endpoint, a write path.

**[Claude] Applied 2026-09-19, Recipe A, `awsds-infra-prod`.** `0 to add, 1 to change, 0 to destroy`,
`Modifications complete after 1s`, the re-plan `No changes`. The parameter went **version 10 to 11 at
22:35:18Z** and carries forty-one entries with the twelve GitHub names among them and
`ssh.github.com` absent. `DN-1`, `DN-2`, `DN-3` and `DN-4` pass against it.

**[Claude] `PX-3` is owed, and this time the wait was predicted rather than discovered.** The
association had last run at **22:30:49Z** and the parameter was written at 22:35:18Z, four and a half
minutes past the tick, so the render lands at the next one and the host serves forty-one entries only
after it. That is the behaviour the previous section measured, used here as a forecast — the first
time this estate has read the association clock before rather than after being surprised by it.

**[Claude] The first plan was saved and discarded.** It carried ten names; the user's second message
arrived while it was being written, so it was deleted unapplied rather than edited, and the plan that
ran was built from the nine-name list. No apply ever held `ssh.github.com`.

**[Claude] `PX-3` closed at 23:02Z**, 41 against 41, *"the render is current"*; `PX-1` and `PX-2`
pass and `PX-4` is the standing note. The association ran at **23:00:59Z**, twenty-five minutes after
the parameter write and at the tick the previous section's reading predicted — so the forecast held to
the interval. Its report was `Success` with empty stdout again, which is why this line comes from
`--on-host` and not from the association.

### The nine exercised from a space

**[user] Ran a probe in a space on 2026-09-20, 01:58:21 → 01:58:25Z**, and pasted its output. Every
request was a `HEAD` or a range read; nothing was cloned and no credential was sent.

**[Claude] Both sides agree, and the log is read against the window rather than the address.** The
client saw a tunnel open for all nine and `000` for all three controls; `/awsds/prod/proxy` names
each request from **`10.20.126.1`**:

| name | client | proxy |
|---|---|---|
| `release-assets.githubusercontent.com` | 404 | **200 `TCP_TUNNEL`** |
| `cli.github.com` | 200 | **200 `TCP_TUNNEL`** |
| `gist.github.com` | 302 | **200 `TCP_TUNNEL`** |
| `objects.githubusercontent.com` | 404 | **200 `TCP_TUNNEL`** |
| `codeload.github.com` | 301 | **200 `TCP_TUNNEL`** |
| `uploads.github.com` | 302 | **200 `TCP_TUNNEL`** |
| `github-cloud.githubusercontent.com` | **403** | **200 `TCP_TUNNEL`** |
| `pipelines.actions.githubusercontent.com` | 404 | **200 `TCP_TUNNEL`** |
| `ghcr.io` | 405 | **200 `TCP_TUNNEL`** |
| `github.com` (positive control) | 200 | **200 `TCP_TUNNEL`** |
| `ssh.github.com` | 000 | **403 `TCP_DENIED`** |
| `example.com` | 000 | **403 `TCP_DENIED`** |
| `repo.anaconda.com` | 000 | **403 `TCP_DENIED`** |

**[Claude] `ssh.github.com` is refused, measured rather than assumed.** The decision to leave it off
holds at the proxy, so `git` over SSH from a space fails at the `CONNECT` and not at the key.

**[Claude] The two redirect chains work, which is the half a hostname list makes fragile.** The
release asset resolved through `api.github.com` to
`github.com/cli/cli/releases/download/v2.101.0/gh_2.101.0_checksums.txt` and came back **206**, so
`github.com` handed off to `release-assets.githubusercontent.com` and both names were on the plane.
The `codeload.github.com` tarball came back **200**.

**[Claude] Three things the client could not have told anyone**, all now in
[`log-debugging.md`](../plan/runbooks/log-debugging.md) §P:

- **`github-cloud.githubusercontent.com` read `403` at the client and `200 TCP_TUNNEL` here.** The
  refusal was the origin's, inside a tunnel Squid had already admitted and cannot see into. A code
  that is not `000` says the tunnel opened and nothing about what answered.
- **`hostname -I` in the container printed `169.255.255.2`** while every request appears here from
  `10.20.126.1`. A space is correlated to this log **by window**, never by the address it reports of
  itself. The probe script carried that defect and it is worth knowing before the next one.
- **A `Range` is a request, not a ceiling.** `codeload.github.com` answered `200` rather than `206`
  and streamed **15,367,270 bytes** for what was written as a one-kilobyte probe: the endpoint builds
  the archive on the fly and ignores `Range`.

**[Claude] One reading in the window is unattributed.** A third `release-assets.githubusercontent.com`
request at 01:58:23Z carried **63,494,630 bytes**, which nothing the probe did accounts for — its own
two lines are 5,272 and 6,702 bytes, the `HEAD` and the ranged asset. The space was running its IDE
throughout the window (toolkit and `schema.cloudformation` names appear in the same seconds), so the
likely author is something in that session rather than the probe, and **the log cannot attribute it**:
this group carries names and bytes and no principal. Recorded as a reading rather than explained.

## 2026-10-10 — the sixteenth sitting: step 4's workflows re-read for the Stage 10 instrument

**[Claude] Why this was read.** `./aws/orchestration.py` was rewritten for D7's amendment (Staging and
Production, design B gone), and the readers it gained had never met a real workflow, since Staging and
Production hold none. They were exercised against the two Sandbox workflows instead, read-only, as
`awsds-infra-sandbox-1` (`InfrastructureAccess`). Four readings change what step 4 recorded.

- **`list-workflow-runs` returns `RunType` null for every run; `get-workflow-run` carries it.** The
  service model declares the field in the summary. Read per run, all six runs are `ON_DEMAND`,
  including `QdphFF89leYx6M6`, the run whose Airflow id reads `scheduled__2026-08-27T00:00:00+00:00`:
  that id is Airflow's own label and says nothing about who started the run. Step 4's observation is
  half-settled; which switch the portal's *Run* button uses is still 4.2's.
- **A second portal workflow exists, and it ran.** `simple-s3-copy` was created 2026-09-10 03:55:15Z
  (CloudTrail `CreateWorkflow`: the project role, a browser session), with one
  `S3CopyObjectOperator` task copying a file inside the project's `shared/` prefix. Run
  `xCVytqfV5DACXUL`: `ON_DEMAND`, `SUCCESS`, 49 s, one task instance. This log never recorded it. It is
  the estate's first successful MWAA Serverless run, and it places the boundary refusal on the
  notebook operator rather than on the surface (decision due 14).
- **"Every run is two attempts" is a retry on failure.** The failed runs list two task instances
  (`_1`, `_2`); the successful one lists one (`S3-task_1`). Neither definition carries a `retries` key.
- **Both workflows sit on the private shape `OR-3` now reads**: subnets
  `awsds-sandbox-private-usw2-az1` and `-usw2-az2`, AZ ids `usw2-az1` and `usw2-az2`, no default route
  in either route table. `MyWorkflow`'s definition carries an S3 `VersionId` and `simple-s3-copy`'s
  does not, so a portal-authored definition is not pinned by itself.

## 2026-10-10 — the seventeenth sitting: the house image moves to SageMaker Distribution 4.5

*The user asked for a new build of the house image on the distribution's 4.5 line. The tag it takes
is `default-v0.5.0`, a minor: the recipe changes.*

### [Claude] The 4.5 line, read before anything was built

- **The pin.** The public registry publishes `4.5.0-cpu`, `4.5.1-cpu` and `4.5.2-cpu`, and no 4.6 or
  5.x tag. `4.5-cpu` and `4.5.2-cpu` are one manifest,
  `sha256:e4ca47c41a41a4eec2bfe4b21a35c16078f0f7ae767b42c4a25c6757f392476b`: `linux/amd64`, built
  2026-09-23, 24 layers, 3,744,397,840 bytes compressed. The registry sends no
  `Docker-Content-Digest` header, so the pin is the sha256 of the manifest as served; the same
  computation on `4.3.0-cpu` returns the 2026-08-21 pin exactly.
- **What `base` asserts still holds.** The config blob keeps `sagemaker-user`, ids 57439 and
  `_entrypoint.sh`. `cpu.env.out` carries `jupyter-activity-monitor-extension` 0.3.2, Python
  3.12.14, libgcc/libstdcxx **16.2.0** (from 15.2.0) and **uv 0.12.17**.
- **What the distribution changed that this image inherits**, from its own Dockerfile: `PATH` gains
  `/home/sagemaker-user/.local/bin` at the end; two GitHub repositories of agent skills are cloned
  into `/etc/sagemaker-ui/skills` at its build; the `jupyter-collaboration` extensions are no longer
  disabled, so real-time collaboration is on by default.

### [Claude] The pin bump alone would have moved uv backwards

`base` §3 asked for `uv==0.12.5`. Against a distribution shipping 0.12.17 that is a downgrade, and
the change-set guard admits it, because a downgrade is a uv-only change set like any upgrade; every
assertion in the layer would have passed. **The user's decision: keep the distribution's 0.12.17**, so
the install is a no-op the guards confirm. The layer now refuses a `UV_VERSION` older than the base's
before installing anything, exercised against a stub `uv` reporting 0.12.17: 0.12.17, 0.12.24 and
0.13.0 allowed, 0.12.5 and 0.11.28 refused. Read the same day: conda-forge published uv 0.13.0 at
04:22Z and 0.12.24 the day before, and uv's changelog has no breaking change from 0.12.6 to 0.12.24.

### [Claude] The slice's `no_proxy` is no longer the image's list

`./aws/devenv.py` on the 52-entry literal: `DE-3` and `DE-5` fail, with
`redshift-serverless.us-west-2.amazonaws.com` in the account and not in the image, and the Bedrock
pair the other way. The account's list is the state's output, 51 entries, sha256
`b071ccadc2dbd7c6`, and it names only the endpoints of the **last apply**, made with
`GROUPS=redshift`. Since 6e decision 12 (2026-10-09) the Bedrock pair is an optional group, so the
output now depends on `GROUPS=`, and copying it, as the runbooks said, would have taken Bedrock out of
the image.

Each service's `PrivateDnsNames` in `describe-vpc-endpoint-services` returns the names the module reads
from `dns_entry`, compared on seven services (`datazone` 2, `logs` 4, `ecr.dkr` 2, `sagemaker.studio`
2, `redshift-serverless`, `bedrock` and `bedrock-runtime` 1 each), so a group that is down can be read
without an apply. **The user's decision: the image carries every optional group.** The literal is the
51 plus 19 names of `bedrock-base`, `bedrock-agent` and `emr`: **70 entries, sha256
`aafa08da98a61f5c`**, 2,295 characters.

`devenv.py` now fails on the account-only half and notes the image-only half. Re-run against the new
literal: `DE-3` a note (all 51 baked, 19 more), `DE-5` still a failure, because the registered version
4 lacks `redshift-serverless`.

### [Claude] Which door the day's Redshift API calls took

CloudTrail `GetCredentials` in Sandbox, as the project role:

| time (Z) | source | `vpcEndpointId` | user agent | reading |
|---|---|---|---|---|
| 06:21:30 | `34.222.44.82` | none | `Boto3/1.43.92` | the image's own `awsds` environment (its `uv.lock` pins boto3 1.43.92), out through the proxy as a public call |
| 16:15:23, 16:55:03 | `10.20.22.89` | `vpce-01b97415541ae0c2d` | `Boto3/1.43.75` | the boto3 of the distribution's 4.5.1/4.5.2 base environment, not v0.4.0's (1.43.0): a space on AWS's image, which bakes no proxy |

The `redshift-serverless` endpoint was created at 15:52:48Z, so the first call had no endpoint to take;
it went to the proxy because the image's `NO_PROXY` does not name the service. `default-v0.5.0` names it.

### [Claude⚡, authorized in chat] The build session raised

- `production/egress`: the saved plan read `13 to add, 0 to change, 0 to destroy` and was applied.
- `production/buildbox`: the plan read `5 to add`; `./scripts/buildbox.py up --auto-approve` returned
  with the agent `Online` and docker active.
- `./scripts/buildbox.py sync`: 184,628 bytes of tar.gz, 10 files, sha256 `e68f4cae9ba23063`, over
  ssh with the key delivered to `us-west-2b`.

## 2026-10-10 — the eighteenth sitting: the image's list becomes a generated output

*The user asked for the seventeenth sitting's hand composition to be generated: a `vpc-egress` output
over every optional group, and `./aws/devenv.py` comparing the literal with it exactly. Planned and
tagged (`vpc-egress-v0.17.0`), not applied.*

### [Claude] The authoring plan of `vpc-egress-v0.17.0`, read-only

- `sandbox/egress` planned against the module's working tree (`terraform-changes.md` §3 step 1) as the
  infrastructure user, `InfrastructureAccess` on `awsds-infra-sandbox-1`, with `GROUPS=redshift` as the
  last apply and `-lock=false`, the plan saved outside the repository: 28 resources `no-op`;
  `no_proxy`, `no_proxy_entries` and `interface_endpoint_ids` `no-op`; `no_proxy_all_groups` `create`.
- `no_proxy_all_groups`: **70 entries, sha256 `aafa08da98a61f5c`**, byte for byte the Dockerfile's
  literal composed by hand in the seventeenth sitting. `no_proxy` stays 51 entries, `b071ccadc2dbd7c6`,
  equal to the state's.
- The catalog read at plan time: 30 instances of `aws_vpc_endpoint_service`, 11 of them for services
  the apply built no endpoint for. `private_dns_names` returned 50 names, 1 to 4 per service; ten are
  `*.` names on seven services, which the fork turns into 20 entries, and the 10 fixed entries make 70.
- `./aws/devenv.py`, edited, against the live state: `DE-2` fails, naming the missing
  `no_proxy_all_groups` (state last applied on `vpc-egress-v0.16.0`); `DE-5` fails, version 4 baking
  52 names against the Dockerfile's 70, 18 lacking.

### [user ran it, Claude read] `vpc-egress-v0.17.0` applied

- The user ran `git pull --ff-only` in the main checkout and `make up ENV=sandbox GROUPS=redshift`. Its
  output did not reach this session, so the readings below are the record.
- `./aws/devenv.py` at 20:08:40Z: `DE-2` reads `no_proxy_all_groups` 70 entries, sha256
  `aafa08da98a61f5c`, and `no_proxy` 51, `b071ccadc2dbd7c6`; `DE-3` passes, both sides
  `aafa08da98a61f5c`; `DE-6` passes, all 51 inside and 19 more, the names of `bedrock-base`,
  `bedrock-agent` and `emr`; `DE-5` fails as before, version 4 lacking 18 names.
- Re-plan of `sandbox/egress` with `GROUPS=redshift`, the module fetched from the tag: `No changes`.

## 2026-10-10 — the nineteenth sitting: decision due 14 taken

**[user] "Sobre a Decisão 14, registre que vamos pela opção (b). Iremos explorar o PythonOperator e
BashOperator na implementação."**

**[Claude] What the decision fixes, recorded in the stage file the same sitting.** The D13 boundary stays
as it is, and *Workflows → notebook task* is a portal feature this estate does not offer: the four job
denies that refuse `SageMakerNotebookOperator`'s `CreateTrainingJob` remain unscoped. Workflows
orchestrate with operators this repository controls. `PythonOperator` and `BashOperator`, which AWS added
to MWAA Serverless on 2026-08-17, are what the implementation explores, measured first in Sandbox (Stage
10 step 2.1, verification (xv)), with their code in the workflow's `Code` object (D28 class (2b)). Stage
8 5.6's lint gains one rule from it: `SageMakerNotebookOperator` is refused by name.

## 2026-10-10 — the twentieth sitting: `default-v0.5.0` built and pushed

*The build of the seventeenth sitting's recipe, on the buildbox that sitting raised.*

### [user at the buildbox, Claude read] The build

**[user]** Both builds completed in the session; the image's own receipts, pasted:

```
base image      : awsds/base:local
python (base)   : Python 3.12.14
python (awsds)  : Python 3.13.15 at /opt/awsds/venv
uv              : uv 0.12.17 (x86_64-unknown-linux-gnu)
julia           : julia version 1.12.7
R               : R version 4.5.3 (2026-03-11) -- "Reassured Reassurer"
rust            : rustc 1.98.0 (88d9e12ae 2026-08-18)
proxy           : http://proxy.awsds.internal:3128
no_proxy entries: 70
no_proxy sha256 : aafa08da98a61f5c
```

**[Claude]** The distribution's Python is 4.5.2's 3.12.14, uv is the distribution's 0.12.17 with the
downgrade guard passed, and the list is the 70-entry literal. Julia, R and Rust are the versions the
recipe pins.

### [user] The push

**[user]** The two push results, the registry host left out:

```
default-v0.5.0: digest: sha256:c7ad2c964335dcc7220faf7929b3d8be5e3bd8db2f13ef4e1d97ff2a8e562181 size: 6578

default-v0.5.0: digest: sha256:8ec04e357792e4cb1beaace2c1dcfde0f60ba6074195cc31091452e11db89dd6 size: 9303
```

The first is `awsds-prod-ecr-base`, the second `awsds-prod-ecr-dev-env`.

**[Claude] Read back from the laptop**, `describe-images`: both digests as pushed. `base` is
3,745,881,983 bytes against `v0.4.0`'s 3,959,751,921, and `dev-env` 6,969,138,672 against
7,182,170,437. Both are about 213 MB smaller, the two deltas within 0.9 MB of each other, so the change
is the ancestor's: `4.5.2-cpu` is 190 MB smaller compressed than `4.3.0-cpu`, and the layers `dev-env`
adds came out the size they were.

**[Claude] The door the push took**, Production's CloudTrail: `base`'s `PutImage` (20:29:05Z) and every
`InitiateLayerUpload` of both pushes (20:22:15Z to 20:31:34Z) carry the person's `InfrastructureAccess`
session, source `ecr.amazonaws.com`, and `vpce-0def0c29199cbefd4`, the `ecr.dkr` interface endpoint of
`awsds-prod-shared-vpc` that `production/egress` created at 18:04:43Z. This is the first push measured
since 6c moved the host: the bytes stayed inside the VPC and never reached the proxy, and the
identity is the token's, not the host role's. `dev-env`'s `PutImage` had not reached CloudTrail when
this was read.

**[Claude] The recipe moved after the build, and the image did not.** `37ae9e0` (16:11) changed only
comments in `images/dev-env/Dockerfile`, and `11a790e` (17:40) declared `redshift-connector` in the
Python project: two lines in `uv.lock`, the same 453 packages, `redshift-connector` 2.1.16 on both
sides. So the pushed image is HEAD's recipe in effect. `./aws/devenv.py`, now comparing against
`no_proxy_all_groups`: `DE-3` passes, 70 names on both sides at `aafa08da98a61f5c`, so the generated
output and the hand composition agree byte for byte; `DE-5` fails until the registered version 4 is
replaced, 18 names short.

### [Claude] A rebuild for the driver's declaration, weighed and not made

The user asked whether `11a790e`'s change to the Python project needed a new build, as `v0.5.1`. Read
from the lock the build used, unchanged since 2026-09-10: `redshift-connector` 2.1.16 is a regular
dependency, reached as `redshift-connector <- amazon-sagemaker-sql-execution <-
sagemaker-studio-dataengineering-sessions <- awsds-dev-env`, so every image since `v0.2.0` installs it,
and the project is virtual (`source = { virtual = "." }`), so a rebuild would change only the reference
copies under `/opt/awsds/python-project/`. A rebuild would also have been `default-v0.6.0`, not
`v0.5.1`: a commit under `images/` is a recipe change, which the tag rule makes a minor. **The user's
decision: keep `v0.5.0`**; the declaration reaches the image with the next recipe change.

### [Claude⚡, authorized in chat] `default-v0.5.0` registered and attached

`dev-env.md` §B, every step read back:

1. **No app running** in the project's domain, so there was nothing to delete; the live
   `DefaultUserSettings` saved as the diff's other half.
2. **Detach**: the live block with both `CustomImages` set to `[]`. The domain returned to `InService`
   with no `FailureReason`, and the block read back equals the one sent.
3. **Apply** of the saved plan: `1 added, 0 changed, 1 destroyed`, version 4 destroyed and **version 5**
   created; re-plan `No changes`.
4. **Version 5** reads `CREATED`, `ContainerImage` at
   `@sha256:8ec04e357792e4cb1beaace2c1dcfde0f60ba6074195cc31091452e11db89dd6`, the pushed digest.
5. **Re-attach** from the slice's `custom_images` output. The block read back equals the one sent, and
   against the block before the bump the only fields that moved are the two `ImageVersionNumber`
   values, 4 to 5: the third measurement in which the whole-block diff carried nothing else.
6. **No space to repair**: the one space in the domain names AWS's distribution by the alias `4.5`, not
   a version of this image.

`./aws/devenv.py` afterwards: every check passes, `DE-5` included — version 5 bakes 70 names at
`aafa08da98a61f5c`, the account's list.

### [Claude⚡, authorized in chat] The build session ended

The destroy plans read `5 to destroy` on `production/buildbox` and `13 to destroy` on
`production/egress`; `./scripts/buildbox.py down` and `./scripts/slices.py down --env production --only
egress` destroyed exactly those (`no SageMaker domain in production - nothing to delete` from its app
sweep). Production holds no interface endpoint, the buildbox reads `absent`, and the hub's proxy is left
running, as `[D]`.

---

## 2026-10-17 — the trail and the domains read with the environment down

*Written by Claude in a session with the environment down, at the user's request to advance what needs
no environment. Every reading is Claude's own, as `awsds-infra-sandbox-1` (account `<Sandbox Account 1>`,
permission set `InfrastructureAccess`) unless named: `sagemaker describe-domain` and `list-spaces`,
`service-quotas`, `iam` and `organizations` reads, and CloudTrail `lookup-events` from 2026-09-12. No
space ran; the hub was stopped.*

### 6.1 (iii) — the domains provision on two Availability Zones

Both SageMaker domains, `d-p6gthxc82ckg` (2026-08-23) and `d-lfgbdrjncmsu` (2026-10-15, the second
project's), are `InService`, `VpcOnly`, on two subnets each, one in `usw2-az1` and one in `usw2-az2`.
So the `Tooling` blueprint provisions on D9's two AZs, which closes (iii).

### 2.4's after half — one reconciliation, and it did not write the domain

The first project's environment stack, `DataZone-Env-5hkjdsy3umpi1c`, reads `UPDATE_COMPLETE`, last
updated 2026-10-11 22:05:48Z. CloudTrail names the act: an `UpdateStack` by
`awsds-sandbox-smus-provisioning`, `invokedBy: datazone.amazonaws.com`, re-sending the template's
parameters (`permissionsBoundaryArn`, `enableRolesWithoutBoundary`, `availabilityZones`,
`enableNetworkIsolation` among them). That is a blueprint reconciliation, and nothing in this
repository's logs names what caused it.

It issued no `UpdateDomain`: from 2026-10-11 to 2026-10-17 every `UpdateDomain` is the infrastructure
user's own through the CLI (two on 2026-10-12, eight from 2026-10-14), none `invokedBy` a service. So the
hand-written `CustomImages` were not touched by it, and the project role kept its boundary (INT-15,
`get-role` on 2026-10-17). Both domains' `CustomImages` now name `awsds-sandbox-dev-env` and its app
image configuration on JupyterLab and Code Editor with no `ImageVersionNumber`, as Stage 8 decision 7
left them, and each domain's `LastModifiedTime` is about a second after its last human call (2026-10-15
06:14:05 and 2026-10-16 00:31:25). One reconciliation of this kind is answered; one that rewrites the
domain has not been seen.

### Decision 13 — what `CreateApp` names

113 `CreateApp` events since 2026-09-12, none through an endpoint. Three request shapes:

| Who starts the app | `resourceSpec` | Calls |
|---|---|---|
| the portal, on AWS's image | `sageMakerImageArn` `image/sagemaker-distribution-cpu` plus an alias: `4.3` up to 2026-10-10 16:09:21, `4.5` after | 56 |
| the portal or the Toolkit, on a custom image | `sageMakerImageArn` plus a `sageMakerImageVersionArn` (house image versions 3, 4 and 5; the probe image version 1), 29 times; the Toolkit's start of 2026-09-14 adds an alias, `3.2.0`; twice the probe image by its alias `0.6.0` alone | 31 |
| the service, when a space is created (`invokedBy: sagemaker.amazonaws.com`) | `{}`: no image at all | 26 |

So a request names the image in every start a person makes, and AWS's image is never named by a version
ARN. The service's own start, on behalf of the project role's session, names nothing. A deny on
`sagemaker:ImageArns` at `CreateApp` therefore meets an absent key on one start in four and needs a
`Null` case, or that start runs on whatever image the space defaults to. Whether the key is published
at request time is still the canary probe the decision recommends.

### 5.2 — the teardown deletes apps first, where the trail can show it

Fifteen full teardowns since 2026-09-12, each 19 to 25 `DeleteVpcEndpoints` calls by Terraform as the
infrastructure user. Ten of them follow a `DeleteApp` by the same user through the CLI, 1 min 57 s to
9 min 28 s before the first endpoint delete, which is `make down`'s app sweep. In the other five no
`DeleteApp` by that user appears in the hour before: twice the project role had deleted its own apps
(2026-10-10 20:31:35 and 2026-10-11 23:45:09), and three times there is no `DeleteApp` at all
(2026-10-14 18:29, 2026-10-16 04:24, 2026-10-16 15:31). Whether an app was running and left behind
is not readable from the trail, so *every running app* is still `US-10`'s to read after a teardown.

### 5.1 — idle shutdown fires

`AWSServiceRoleForAmazonSageMakerNotebooks` deleted 23 apps since 2026-09-12, through
`global.workflows.looseleaf.im.amazonaws.com`. The mechanism fires routinely; its threshold is still
unread, because a deletion time is not the length of the idle interval.

### 1.3 — the refusal and the acceptance, both worded

Every `CreateTrainingJob` since 2026-08-20 is refused: two on 2026-08-27 and four on 2026-09-10, as the
project role's session `AmazonMWAAServerless`, through the SageMaker API endpoint, no `VpcConfig`:

> User: arn:aws:sts::<Sandbox Account 1>:assumed-role/datazone_usr_role_<project>_<env>/AmazonMWAAServerless
> is not authorized to perform: sagemaker:CreateTrainingJob on resource:
> arn:aws:sagemaker:us-west-2:<Sandbox Account 1>:training-job/Notebook-task-<uuid> with an explicit deny
> in a permissions boundary: arn:aws:iam::<Sandbox Account 1>:policy/awsds-sandbox-project-boundary

The accepted side is 6i's: four `CreateProcessingJob` on 2026-10-11 under the same session, network
isolation on and both private subnets, the house image by digest from Production's registry, three
through `vpce-0a72d9d2674245821` and one through `vpce-09d61c889aeb85d38`. The first attempt that day,
02:34:59, was refused on `sagemaker:AddTags` *"because no identity-based policy allows"* it, the gap
`sandbox/workflows/` closed. Both wordings name their document, so the contrast is recorded for the
project role. The persona's half is still 1.1's.

### Decision 2 — the Query editor needs no endpoint

239 `sqlworkbench` events since 2026-09-12 (2026-09-13, 2026-10-10 and 2026-10-16), none carrying a
`vpcEndpointId`, all from laptop addresses with a browser user agent, as the project role or the
warehouse access role. The editor's calls come from the browser, so this surface adds no endpoint.

### Step 10's premise, re-read

Nothing moved. `SageMakerStudioProjectUserRolePolicy` is still v75 (2026-08-27) with no `q:PassRequest`;
`SageMakerStudioDomainExecutionRolePolicy` is still v23 (2026-08-12) and still carries it;
`CTMULTISERVICEPV1` in `p-umksvu5a` still has 92 `NotAction` entries and none for `q:` or
`codewhisperer:`; and both SSM parameters 10.1 names still answer `ParameterNotFound`, in
`<Data Governance>` and in `<Sandbox Account 1>`.

### The Querybook quotas were closed without an increase

The three requests of 2026-09-13 (`L-F63F402C` and `L-B3401D17` at 5, `L-85C9EC5A` at 15) are
`CASE_CLOSED` since 2026-09-24 07:49Z, and the applied values still read 0 on all three. So the
portal's Querybook has no capacity in this account, and a new request is the user's if it is wanted.

## 2026-10-18 — the trail, the simulator and the lint, with the environment down

*Written by Claude, session "Stage 6d: readings, the lint of portal workflows, text", at the
orchestrating session's request. Every reading is Claude's own, as the infrastructure user with
`InfrastructureAccess`: `awsds-infra-sandbox-1` (account `<Sandbox Account 1>`) unless named, and
`awsds-infra-data`, `awsds-infra-identity`, `awsds-infra-prod` and `awsds-infra-staging` for
`<Data Governance Account>`, `<Identity Account>`, `<Production Account>` and `<Staging Account>`.
Account ids are replaced by those names and Identity Center user ids by `<idc-user-id>`. The hub was
stopped and every `[E]` slice destroyed; nothing was written to AWS.*

### 2.4 — the reconciliation of 2026-10-11, attributed

- `./aws/studio.py` at 19:50Z: `US-1`..`US-10` pass; the failed calls are the seven persona and
  Control Tower profiles with no session.
- Since 2026-10-16 one `UpdateDomain`, the infrastructure user's through the CLI (2026-10-16
  00:31:25Z, `d-lfgbdrjncmsu`), and no `UpdateStack`. In 90 days the first project's stack,
  `DataZone-Env-5hkjdsy3umpi1c`, was updated twice by `awsds-sandbox-smus-provisioning` with
  `invokedBy` DataZone: 2026-08-25 00:08:30Z and 2026-10-11 22:05:48Z.
- The cause, in `<Data Governance Account>`'s trail: `UpdateProject` at 22:05:20Z on
  `avhvbqn37ty7m8`, as `awsds-data-studio-domain-execution` with session `user-<idc-user-id>`, the
  project's creator, from a browser (Chrome on macOS), with `projectProfileVersion: latest` and the
  environment's ten user parameters as they stood (`idleTimeoutInMinutes` 60,
  `enableNetworkIsolation` true, `logGroupRetention` 731 among them); the response read
  `projectStatus: UPDATING`. `GetUpdateEligibility` came before it, nine times on the project from
  21:28:55Z and once on the environment blueprint at 22:05:08Z. No other DataZone write in either
  account between 21:00Z and 22:10Z.
- `describe-stack-events`: `CDKMetadata` created; 13 resources `UPDATE_COMPLETE`, and only
  `ToolingUserRole` passed through `UPDATE_IN_PROGRESS`. `SageMakerSpacesDefaultDomain` read
  `UPDATE_COMPLETE` at 22:06:16Z with no `UPDATE_IN_PROGRESS`.
- IAM, from `us-east-1`: on the project role, `UpdateAssumeRolePolicy` at 22:05:59Z and `TagRole` at
  22:06:31Z (`SageMakerSpacesDomainId`, the value it already carried); no boundary call. Against the
  document `CreateRole` sent on 2026-08-23, the trust policy's one difference is
  `elasticmapreduce.amazonaws.com` added to the service statement. `get-role` shows it on the role,
  and on the second project's role, created 2026-10-15; both carry `awsds-sandbox-project-boundary`.
- `get-template`: the domain resource's `DefaultUserSettings` holds no `CustomImages` key.

### 5.2 — the last teardown

- The sweep on 2026-10-16, 21:15:48-21:15:59Z, as the infrastructure user through the CLI:
  `ListDomains` ×2, `ListApps` ×5, `DeleteApp` ×2 (the two `JupyterLab` apps on the
  `default-<idc-user-id>` spaces) and no other SageMaker call. The first `DeleteVpcEndpoints`
  followed at 21:18:52Z, the last at 21:23:54Z.
- That day's ledger: 12 apps created, 12 deleted: 7 by `AWSServiceRoleForAmazonSageMakerNotebooks`,
  3 by the project roles from the portal, 2 by the sweep.
- `US-10` at 2026-10-18 19:50Z: zero running apps. No `CreateApp` after 2026-10-16 21:15:57Z; the
  SageMaker writes since are `CreateImageVersion` (2026-10-16 22:03:16Z, `awsds-deploy-devenv-sandbox`),
  and a `CreateSpace` refused `ValidationException` and a `CreateNotebookInstance` refused
  `AccessDenied`, both the infrastructure user's at 2026-10-17 23:21Z.

### 1.3 — the persona's half, by simulation

`iam simulate-custom-policy` over `DataScientistAccess`'s three documents as provisioned: the inline
policy read from `<Identity Account>`, `awsds-org-project-storage-vending` v1 and
`CloudWatchLogsReadOnlyAccess` v12, resource `*`:

| Case | Request | Decision | Statements matched |
|---|---|---|---|
| A | `CreateProcessingJob`; `NetworkIsolation` and `InterContainerTrafficEncryption` `true`, a `VolumeKmsKey`, `InstanceTypes` `ml.t3.medium`; no `VpcSubnets` | `explicitDeny` | `DenySageMakerJobsOffVpc` |
| B | A plus two `VpcSubnets` and a `VpcSecurityGroupIds` | `implicitDeny` | none |
| C | `CreateProcessingJob`, no context | `explicitDeny` | the four job denies |
| F | B at `ml.p4d.24xlarge` | `explicitDeny` | `DenySageMakerInstanceCeiling` |
| D | `iam:PassRole`, `iam:PassedToService` `sagemaker.amazonaws.com` | `implicitDeny` | none |
| E | `DescribeProcessingJob` | `allowed` | `ReadSageMakerStatus` |

The six persona sets' inline documents, read the same sitting, hold no Allow on a SageMaker create or
start, nor on `iam:PassRole`. With `ResourceArns` naming a `processing-job/…` or `training-job/…` ARN,
the simulator matched a `Deny` on `Null sagemaker:VolumeKmsKey` (and on `Null
sagemaker:OutputKmsKey`) with the key supplied, and did not with `*`; `sagemaker:VpcSubnets` was read
both ways.

### 4.3 — the portal's definitions through the D28 lint

- `mwaa-serverless list-workflows`: six, `READY`, `manual_only`: 6i's four and the two
  `houseprice_etl_*` the CI/CD CLI deployed on 2026-10-15/16. `get-workflow` on 6i's four:
  `DefinitionS3Location` carries no `VersionId`; `demo-python-operator` and `demo-bash-operator` carry
  a `Code` location with one.
- `s3api get-object` of each definition from `awsds-sandbox-smus-projects` (`aws:kms`, saved
  2026-10-11): each equals `get-workflow`'s `WorkflowDefinition` but for a trailing newline.
- `awsds-workflows lint` at `3c1708e`, through `uvx` with a uv cache of its own outside the
  repository; exit 1 on all four:

| Definition | Authoring mode | `--promoted --prefix s3://awsds-prod-releases/workflows/<name>/v0.0.0/` adds |
|---|---|---|
| `demo-devenv-job` | `projeto`: `datazone_usr_role_`; `dzd-d8yrvx1ko7im6o`; `smus-projects` | `projeto`: `AmazonDataZoneProject`; `codigo`: `a entrada de código s3://awsds-sandbox-smus-projects/…/shared/awsds-demo-job/ está fora de s3://awsds-prod-releases/workflows/demo-devenv-job/v0.0.0/` |
| `demo-devenv-deps` | the same three | the same two |
| `demo-python-operator` | `projeto`: `dzd-d8yrvx1ko7im6o`; `smus-projects` | nothing |
| `demo-bash-operator` | the same two | nothing |

- With `--image-repository awsds-prod-ecr-app-etl --instance-type ml.m5.large`, `demo-devenv-job`
  adds `imagem: task run_project: ImageUri do repositório awsds-prod-ecr-dev-env, e não de
  awsds-prod-ecr-app-etl` and `job: task run_project: InstanceType ml.t3.medium fora de ml.m5.large`;
  without the flags neither fires.
- The control, offline: the same lint over `examples/app-etl/` prints `ok: 6 arquivo(s)`, exit 0.

### 10.6 — no Amazon Q endpoint from `us-west-2`

`describe-vpc-endpoint-services` in `us-west-2`: no `codewhisperer` service, the one Amazon Q name
being `aws.api.us-west-2.qbusiness`. With `--service-regions us-east-1`: 92 `us-east-1` services
offered across Regions, `sagemaker.api` and `sagemaker.runtime` among them, and no Amazon Q one. The
same call in `us-east-1` is refused by `p-umksvu5a`, *"with an explicit deny in a service control
policy"*.

### Decision due 6's residual, and the image's list

- `/awsds/prod/proxy` as `awsds-infra-prod`, the last 30 days: 21 lines `CONNECT
  dzd-<id>.sagemaker.us-west-2.on.aws:443 403 … TCP_DENIED`, from 21 Sandbox addresses, 2026-09-19 to
  2026-10-16.
- Image version 9: `CREATED`, `STABLE`, alias `0.8.0`, `sha256:b788dbd9c7cf…`, tagged
  `default-v0.8.0-7c59998c` in `<Production Account>`'s `awsds-prod-ecr-dev-env`. Both domains' four
  `CustomImages` entries name `awsds-sandbox-dev-env` with no `ImageVersionNumber`.
- `./aws/devenv.py`: `DE-1` pass (70 entries, `aafa08da98a61f5c`), `DE-4` pass, `DE-5` pass (version 9,
  70 names at `aafa08da98a61f5c`); `DE-2` fails because `sandbox/egress` holds no outputs while it is
  down, so `DE-3` and `DE-6` compared nothing.
- `<Staging Account>`'s trail holds no `CreateVpcEndpoint` since 2026-09-09, so `staging/egress` has not
  been applied since `vpc-egress-v0.11.1`.

---

## 2026-10-24 — decision due 11 taken by the user, as recommended: the `lakeformation` endpoint stays

*The user's hand, in chat, in the session `stages-8-9-10-prep-f13bc2`; Claude recording.*

- **[user]** *"Aceito as duas recomendações: Stage 9 decisão 14 como (a), Data Governance registra e
  concede o datashare; e 6d decisão 11, manter o endpoint lakeformation do Sandbox. Registre as
  decisões."*
- **[Claude] The reading it rests on** (Stage 10 0.5, 2026-10-23): Stage 9's Glue proof job, inside
  `VPC-Workloads` with no default route, vended its Lake Formation credentials through Production's
  `lakeformation` endpoint, `GetDataAccess` carrying `vpcEndpointId`. A Glue job or session a Sandbox
  project runs on the lake share is the same flow, and removing the endpoint would cost a house-image
  release, the image's `NO_PROXY` naming the service. `sandbox/egress/` keeps it, USD 0.010 per AZ-hour
  while the slice is up; the waiting list's row leaves.

---

## 2026-10-30 — SageMaker Unified Studio's October releases read against the plan, with nothing up

*Claude's hand, in the session `smus-updates-76068a`, after the user saw RStudio, a way to delete every space and
an AI assistant in the portal; read-only calls as the infrastructure user in Sandbox and Data Governance.*

- **[user]** *"Notei que houve atualização de versão do SMUS. Agora é possível apagar todos os spaces no "Code
  Spaces". E apareceu também opção de criar space do tipo RStudio. Também apareceu um assistente de IA embutido
  no SMUS. Verifique as novidades do SMUS."*
- **[Claude] The sources**: the user guide's release notes to 2026-10-29, What's New to 2026-10-29, the admin
  guide's document history to 2026-10-29, botocore 1.43.122 and its `develop` model, the pages of
  `docs/REFERENCES.md`'s entry of this date. The rows are `upstream-releases.md`'s.
- **[Claude] The roster**: `list-environment-blueprints --managed` on `awsds-studio` answers 24 names, 23 on
  2026-10-18; the new one is `SageMakerAIDomain`, `createdAt` 2026-08-21 00:49 UTC, `updatedAt` 2026-10-22
  22:46 UTC, template `DataZone-SageMakerAIDomain-prod-20260905` (177 KiB, downloaded as the infrastructure user
  in Sandbox), 17 user parameters, all editable and optional. Nothing configures it, and `US-3` judges
  configurations.
- **[Claude] The spaces**: Sandbox holds one space, `test-experimentation`'s default JupyterLab, and no app. The
  trail: `DeleteSpace` of `default-<user profile id>` in `eighth-experimentation`'s domain (`d-p6gthxc82ckg`) at
  2026-10-30 03:49:33 UTC by the project role from a browser, no error, after `jup-dev-env` on 2026-10-26
  06:13 UTC and six named spaces on 2026-10-16. The user guide's code spaces page still says the default space
  cannot be deleted; the lessons' AWS list carries the measurement, and what *Code spaces* now starts in that
  project is unread.
- **[Claude] RStudio**: a `SageMakerAIDomain` with `enableRStudio` true, a Posit Workbench licence through
  License Manager, an inline policy on the project role by hand; `license-manager list-received-licenses` in
  Sandbox answers *"Service role not found"*, and the trail shows AWS Config's `ListLicenses` and
  `ListDistributedGrants` refused `AccessDenied` twice a day. The price list of 2026-10-29:
  `RStudio:RServer-ml.t3.medium` 0.00 USD/h, `RSession-ml.t3.medium` and `RSessionGateway-ml.t3.medium` 0.050 in
  `us-west-2` and 0.081 in `sa-east-1` (`PRICING.md` §8).
- **[Claude] The assistant**: no October source announces one. AWS documents two, Amazon Q Developer (`TM-11`,
  step 10) and the SageMaker Data Agent (`TM-23`), on the admin guide's generative AI page, unchanged.
- **[user]** *"SageMaker Data Agent, um assistente de IA integrado ao ambiente de Query Editor do Amazon SageMaker
  Unified Studio."* `TM-23`'s channel, so the domain's switch is on; `get-domain` carries no field for it.
- **[user]** *"Eu fiz algumas chamadas ao assistente SageMaker Data Agent."*
- **[Claude] The trail, Sandbox, `us-west-2`**: as the project role of `eighth-experimentation` from the browser,
  the person's Identity Center id as `sourceIdentity`, to `agent.datazone.us-west-2.api.aws`, no VPC endpoint:
  `StartConversation` at 03:41:27, 03:46:13, 06:15:53 and 06:16:28 UTC, `SendMessage` at 06:16:44 and 06:18:05
  (317 characters each, an event stream back), `GetConversation` eight and `ListConversations` seven times, no
  `GenerateCode`, no error; the `resourceContext` is a `QUERY_EDITOR` notebook of `sqlworkbench`, whose own
  calls (`ExecuteQuery`, `DriverExecute`, `GetQueryResult`) sit in the same window. Data Governance's trail
  holds none of the agent's calls, and neither account holds a `bedrock` or `bedrock-runtime` event of the
  agent's in `us-west-2`, `us-east-1` or `us-east-2` (Config's inventory lists apart). `TM-23`'s two readings
  are taken; the decision stays due, beside decision 9.
- **[Claude] Beside it, in the same window**: at 06:26:00 UTC DataZone's `AWSDataZone-Subscriptions` session
  created an application inference profile for `eighth-experimentation` from `us.anthropic.claude-opus-4-5`
  (Stage 17 decision 13's model road), and at 06:26:50 the playground's consumption role was refused
  `InvokeModelWithResponseStream` on `amazon.nova-lite-v1:0` by an explicit deny, Stage 17 7.3's reading again.
- **[Claude] Designations**: `ListDesignations` on `awsds-studio`, the laptop's CLI 2.37.12 running botocore's
  `develop` model from `AWS_DATA_PATH`: `PROJECT_OWNER` and `PROJECT_CONTRIBUTOR`, both `MANAGED`, `createdBy`
  `system`, `deletionProtection` true. The four projects' memberships are the ones of 2026-10-27. The release
  note's documentation link answers page-not-found.
- **[Claude] The managed policies**: `SageMakerStudioProjectUserRolePolicy` v76 (2026-10-29 22:37 UTC) and
  `SageMakerStudioProjectRoleMachineLearningPolicy` v47 (v46 2026-10-28, v47 2026-10-29 22:27 UTC), the diffs in
  `upstream-releases.md`; the provisioning, knowledge-base and domain execution policies at v84, v9 and v23.
  `TM-28` written for the AgentCore grants: Sandbox's trail holds no `bedrock-agentcore` call by a project role
  over fourteen days, only AWS Config's inventory lists. Open question 22 dated.
- **[Claude] Written**: `upstream-releases.md` (the SMUS section, the services table, each tool's latest version,
  the next reading), `docs/SMUS.md` (the roster, the blueprint's row, the attachment paragraph, designations, the
  profiles page), `docs/PRICING.md` §8, §10 and §11, `docs/REFERENCES.md`, `threat-model.md` (`TM-28`),
  `lessons.md`'s AWS list, `open-questions.md` 22, this stage's decision due 15 and 2.4, the waiting list,
  `CLAUDE.md`, `docs/log/INDEX.md`.

### Decision due 15 taken as (b), the pilot's code and its plans

*The user's hand, in chat; Claude recording and writing.*

- **[user]** *"Gostaria de habilitar este blueprint novo para testar suas funcionalidades"*, then *"Pode fazer
  habilitando o RStudio"*.
- **[Claude] The shape**: on `experimentation`, not a pilot profile. The code couples a profile's list to
  `category_one_blueprints` (profiles.tf's precondition and the blueprint lookup), so the name joins the
  category and lands in the profile as `ON_DEMAND` at order 13, where no project gets the domain until an
  owner enables it from *Code spaces*; `test-experimentation` is the pilot project. The parameters: the house
  image version 11 pinned on both app types (`imageName;appImageConfigName;11`, the default-image ARN the same
  version), idle 60/60/120 and the volume ceiling 100 locked as Tooling's, `enableRStudio` `true` locked;
  `hiddenInstanceTypes`, `hiddenSageMakerImageVersionAliases` and `domainName` left to the template. AWS's
  key-permissions page names nothing new, the domain using the Tooling key. No other session on this machine
  is running.
- **[Claude] The code**: `sagemaker-prereqs`' `blueprint_names` default (commit `b414aa1f`; the tag
  `sagemaker-prereqs-v0.9.0` on origin at that commit, `v0.8.0` the newest before it); `sandbox/sagemaker/main.tf`
  on the tag; `governance/locals.tf` (`category_one_blueprints`, `sagemaker_ai_domain_parameters`, the image
  locals) and `variables.tf` (`sandbox_dev_env_version`, 11); `aws/studio.py`'s `BLUEPRINT_ALLOWLIST`; the
  stage's 2.6, `docs/SMUS.md`'s row (category 1), the waiting list.
- **[Claude] The plans** (Recipe A, saved outside the repository): `sandbox/sagemaker` as `awsds-infra-sandbox-1`,
  `2 to add, 0 to change, 0 to destroy` (the configuration and its grant); `governance` as `awsds-infra-data`,
  `0 to add, 1 to change, 0 to destroy` (`experimentation` in place, thirteen elements unchanged, the new one
  at order 13 with fourteen overrides). The applies wait on the user's word.

### Kiro CLI from a space, and the default space recreated

*The user in a space and in chat; Claude reading the trails and the proxy's log.*

- **[user]** *"num space do smus, agora aparece opção para habilitar agente "Kiro". Ele orienta rodar um comando
  de login pelo terminal do space"*; the three login methods tried, then *"error: dispatch failure"*.
- **[Claude] The cause, measured**: `awsds-prod-proxy` and `awsds-prod-vpn` `stopped` since 2026-10-26 21:16
  UTC, the proxy log's last line 22:15 UTC that day, Sandbox with no interface endpoint: the space started at
  06:44 UTC has no path. The login's first call, `RegisterClient` on `oidc.us-west-2.amazonaws.com`, died in the
  space: no `sso-oidc` event in the Identity Center account's trail in `us-west-2` or `us-east-1` over three
  hours, no proxy line. AWS's page: Kiro CLI pre-installed in the SageMaker image, Builder ID or Identity
  Center, the device URL opened in a browser. With the hub up, the login meets the plane's `.amazonaws.com`
  entry and the chat meets the Region ceiling (10.1): step 10's door, decision 9.
- **[Claude] The default space**: at 06:44:45 UTC *Code spaces* of `eighth-experimentation` recreated the
  default space deleted at 03:49 (`CreateSpace`, the project role, a browser) and the service started its app
  (`CreateApp` 06:44:50, two `ResourceInUse` after); the lessons' AWS list and `upstream-releases.md` carry it.

### 2.6 item 1: the two applies

*The user's word in chat (*"Sim, aplique os dois"*); Claude applying the saved plans as the infrastructure user,
no other session on the machine running.*

- **`sandbox/sagemaker`** as `awsds-infra-sandbox-1`: `Apply complete! Resources: 2 added, 0 changed, 0
  destroyed.`, the re-plan `No changes`. Read back from DataZone: 14 blueprint configurations in Sandbox, the
  new one created 14:55:40 UTC on `awsds-sandbox-smus-provisioning`, `awsds-sandbox-smus-manage-access`, the
  `awsds-sandbox-project-boundary` and `us-west-2`; its `CREATE_ENVIRONMENT_FROM_BLUEPRINT` grant to every
  project of the root unit as `CONTRIBUTOR`.
- **`data-governance/governance`** as `awsds-infra-data`: `Apply complete! Resources: 0 added, 1 changed, 0
  destroyed.`, the re-plan `No changes`. `get-project-profile`: `experimentation` `ENABLED`, updated 14:56:50
  UTC, fourteen environment configurations, the first thirteen with their ids and orders unchanged,
  `SageMakerAIDomain` `ON_DEMAND` at order 13 (configuration `ffd41bb5-…`) with the fourteen overrides as
  written and the resolved parameters carrying them plus the template's empty `hiddenInstanceTypes`,
  `hiddenSageMakerImageVersionAliases` and `domainName`.
- **`./aws/studio.py`**: `US-3` `pass`, *"14 blueprint configuration(s) in awsds-infra-sandbox-1, all inside
  decision 5's category 1"*; `US-1`, `US-2`, `US-4`, `US-5` (both Tooling domains `VpcOnly`), `US-6` pass; the
  `(failed)` rows are the persona profiles with no session, as on every run under the `awsds` session alone.
- **What waits**: 2.6 items 2 and 3 are the user's (the console wizard read and cancelled; *Code spaces* in
  `test-experimentation` enabling the environment), then item 4's readings. A space on the new domain needs
  `sandbox/egress` up for its image pull; the hub is down since 2026-10-26.

### 2.6 items 2 and 3: the portal's entry, and a validation that fails with an empty message

*The user in the portal as the Data Scientist User; Claude reading DataZone and the trails as the infrastructure
user.*

- **[user]** *Manage → Govern → Blueprints* lists the blueprints, `SageMakerAIDomain` among them, with no action.
  In `test-experimentation`, *Code spaces → Create space* with *Application* = RStudio offers *Create SageMaker AI
  domain*; the form asked for a name (`lab-sagemaker-ai-domain`) and the four editable parameters,
  `hiddenInstanceTypes` and `hiddenSageMakerImageVersionAliases` (left empty) and the two
  `idleTimeoutInMinutes*` (60); *Create* answered *"SageMaker AI domain environment failed to deploy []"*.
- **[Claude] The record**: environment `4dio1qb4twlbm8`, name `SageMakerAIDomain`, configuration `ffd41bb5-…`,
  `createdAt` 16:28:21 UTC, status `VALIDATION_FAILED` at 16:28:34, `lastDeployment` `CREATE` `FAILED` with
  `failureReason` `{code: "1", message: "[]"}`, no provisioned resource. Data Governance's trail: the portal's
  `CreateEnvironment` as the domain execution role at 16:28:21 with five user parameters (`domainName`, the two
  empty lists, the two timeouts), answered `CREATING`; then `GetEnvironmentBlueprint` at 16:28:23 and eight
  `AssumeRole`s by `datazone.amazonaws.com` to 16:28:35, and no call to any other service. Sandbox's trail holds
  no event at all in the window: no `AssumeRole` into the provisioning role, no stack, no `CreateDomain`. The
  project's `Tooling` environment is `ACTIVE` with every value the template reads (`userRoleArn`,
  `s3BucketArn`, `kmsKeyArn`, `vpcId`, `privateSubnets`, `securityGroup`, `nonGitProjectRepositoryLocation`) and
  `SageMakerSpacesDomain` `d-lfgbdrjncmsu` from `enableSpaces` `true`; the domain quota is 500.
- **[Claude] What the pages say**: SageMaker's own `CreateDomain` with RStudio settings *"checks for a valid
  RStudio license in the account and fails Domain creation if the license is not found"*, a failure that would
  have reached Sandbox as a stack event; the DataZone API lists `VALIDATION_FAILED` among an environment's
  statuses and documents nothing of what it validates. The cause is unproven: a pre-check of RStudio's licence
  inside DataZone, a refusal of a second spaces domain beside `Tooling`'s, or the parameters the portal sent.
  The discriminators, in order of cost: a second attempt from the portal; `enableRStudio` `false` in the profile
  (one apply), the failed environment deleted and the entry pressed again; an API `create-environment` with no
  user parameter.

### 2.6 item 3's discriminator: `enableRStudio` off

*The user choosing the discriminator in chat (*"Desligar RStudio"*); Claude editing and planning as the
infrastructure user, in Data Governance.*

- **The change**: `enableRStudio` `false`, still locked, in `experimentation`'s `SageMakerAIDomain` element
  (`data-governance/governance/locals.tf`); the comment carries the reason and the return to `true` at 2.6
  item 5. The plan, saved outside the repository at 18:36 UTC: `0 to add, 1 to change, 0 to destroy`,
  `awscc_datazone_project_profile.this["experimentation"]` updated in place, the one attribute `value "true"
  -> "false"`, the other thirteen elements unchanged. The apply waits on the user's word.
- **What follows the apply**: the failed environment `4dio1qb4twlbm8` deleted by its owner from *Code spaces*,
  the entry pressed again. A domain born separates the licence pre-check from the other two hypotheses; a
  second `[]` sends the next press to `create-environment` with no user parameter.
- No other session on the machine was running at the plan (`list_sessions`: the newest activity 18:35 UTC, a
  read-only cost session on PR #278).
- **The apply** (the user's word in chat, *"Sim, aplique"*; the cost session on PR #278 running by then, and
  told): `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`, `Modifications complete after 7s`,
  started 18:40:02 UTC, the re-plan `No changes`. `get-project-profile`: `experimentation` `ENABLED`,
  `lastUpdatedAt` 18:40:13 UTC, fourteen configurations, `SageMakerAIDomain` still `ffd41bb5-…` `ON_DEMAND` at
  order 13 with fourteen overrides, `enableRStudio` `false` locked in the overrides and in the resolved
  parameters. The failed environment `4dio1qb4twlbm8` still reads `VALIDATION_FAILED`: its deletion from *Code
  spaces* and the second press are the user's next acts.
- **[user] The second press refused**: *Code spaces → Create space* does not create and points at *Create
  SageMaker AI domain*; the wizard's *Create* answers *"An environment named SageMakerAIDomain already exists
  within this project"*. The failed environment holds the name.
- **[Claude] Where the portal lists it: nowhere.** Claude in Chrome in the user's portal session, nothing
  submitted: the project menu's *Project details* panel has three tabs (details, the `Tooling` profile
  parameters, JDBC and ODBC) and no environment list; *Code spaces* reads *"You don't have any code spaces"*
  and its *SageMaker AI domain actions* menu holds one entry, *Create SageMaker AI domain*. A
  `VALIDATION_FAILED` environment is reachable only through the API. The identity for `delete-environment`
  is the one that has already called `create-environment` on this domain without a project membership: the
  infrastructure user in Sandbox (`awsds-infra-sandbox-1`, Stage 17 1.5, 2026-10-19). `test-experimentation`'s
  members are the Data Scientist User as owner, the project's own role and two groups as contributors.

### 2.6 item 3's second press: the deletion through the API, the wizard in the user's tab, a second `[]`

*The user's word for each write (*"Sim, apague"*, *"Sim, clique"*); Claude deleting as the infrastructure user in
Sandbox and pressing the wizard with Claude in Chrome in the user's portal session; the readings as the
infrastructure user in Data Governance and Sandbox. Times UTC; CloudTrail's `EventTime` prints in the laptop's
UTC−3 and is read from the event's own `eventTime`.*

- **The deletion**: `delete-environment 4dio1qb4twlbm8` at 21:22:45, answered at once; `DELETING` with a
  `DELETE` deployment `PENDING_DEPLOYMENT`, `Environment not found` at 21:23:31. The project listed `Tooling`
  and `test-experimentation-lakehouse` again. Between the first press and the deletion the portal had sent three
  more `CreateEnvironment`s (21:13:17, 21:16:00, 21:16:21, the names `lab-sagemaker-ai-domain` then
  `other-domain`), each `ConflictException`: the failed environment held the name `SageMakerAIDomain`.
- **The wizard**, from the *SageMaker AI domain actions* menu of *Code spaces*: five optional fields,
  `domainName` (blank generates one), `hiddenInstanceTypes` (placeholder `ml.t3.medium,ml.m5.large`),
  `hiddenSageMakerImageVersionAliases` (placeholder `2.14,3.9`), the two `idleTimeoutInMinutes` at 60; the name
  set to `lab-sagemaker-ai-domain` and *Create* pressed at 21:26:16. The page answered *"Setting up your
  SageMaker AI domain for this project. This can take up to 5 minutes"* and the panel *"A deployment is in
  progress on this domain"*.
- **The second record**: environment `6derpxg1abon4g`, `VALIDATION_FAILED` at 21:26:27, `failureReason`
  `{code: "1", message: "[]"}` again, the same `CreateEnvironment` body as the first (`enableRStudio` resolving
  to `false` this time), no stack in Sandbox. Data Governance's trail from 21:26:16: `CreateEnvironment`,
  `GetEnvironmentBlueprint` (`Tooling`'s id, the portal's), `GetEnvironment`, five `AssumeRole`s by
  `datazone.amazonaws.com` into `awsds-data-studio-domain-execution` to 21:26:21, no call to any other service;
  Sandbox's trail in the window holds only Claude's `ListStacks`. The licence hypothesis is refuted: the
  validation fails with RStudio off, and never reaches Sandbox.
- **What the pages say** (`adminguide/sagemaker-ai-domain.html`, read 2026-10-30): enable the blueprint in the
  account and Region of the profile, add it to the profile from the console with its parameters, the inline
  policy for RStudio; no other prerequisite, no validation rule, nothing on the Tooling domain. The blueprint's
  own definition: 17 parameters, every one `isUpdateSupported` but `domainName`, so `enableRStudio` can be
  raised on a living environment; `deploymentProperties` 5 and 180 minutes. The compatibility page: managed
  blueprints read the Tooling environment's exports; `test-experimentation`'s `Tooling` exports 33 names,
  `s3BucketArn`, `userRoleArn`, `kmsKeyArn`, `vpcId`, `privateSubnets`, `securityGroup`,
  `nonGitProjectRepositoryLocation`, `sageMakerDomainId` among them, the names the template's six required and
  seven optional `sageMakerUnifiedStudio*` parameters map to. The template's parameters against `DataLake`'s
  and `MLflowApp`'s (both born in this project or profile): the same `datazone*` set plus
  `datazoneEnvironmentDomainArn`, which `Tooling`'s template also requires.
- **Sandbox's configuration of the blueprint** (read with the Sandbox profile; the Data Governance profile
  answers *not present*, the configuration being the caller's account's): the provisioning and manage-access
  roles, the project boundary, `us-west-2`, regional parameters `AZs`, `Subnets`, `VpcId`; `Tooling`'s adds
  `KmsKeyArn` and `S3Location`. The images the overrides name exist: `awsds-sandbox-dev-env` versions 7 to 11
  `CREATED`, app image configurations `awsds-sandbox-dev-env-jupyterlab` and `-codeeditor`.
- **The portal otherwise**: *Create space* in `test-experimentation` opens with JupyterLab, `ml.t3.medium`,
  an image list of the five house versions and SageMaker Distribution 4.5, and an active *Create* (not pressed);
  the refusal the user met is the RStudio card's alone, which wants the new domain. `eighth-experimentation`'s
  page reads the same. Both Sandbox domains hold zero spaces (`list-spaces`), the user having deleted them.
- **What is left to separate**: the fourteen overrides (their values, the image triples, the ARNs) breaking a
  validator that reports nothing, against the blueprint refusing a project whose `Tooling` already holds a
  domain. The discriminator: `create-environment` by the API with the blueprint, Sandbox's account and the
  Region, no configuration id and no user parameter, so only the template's defaults apply; the failed
  environment deleted first so the name is free. A domain born points at the overrides, to bisect in the
  profile; a third `[]` points at the project.
- **The API form, run on the user's word** (*"Sim, rode os dois"*): `delete-environment 6derpxg1abon4g` at
  21:53:35 UTC, `DELETING` for 25 s, gone at 21:54:03. `create-environment` with the blueprint, Sandbox's
  account and `us-west-2`, no configuration id and no user parameter, as the infrastructure user in Sandbox at
  21:54:04: `AccessDeniedException`, *"User is not permitted to perform operation: CreateEnvironment
  DesignationPolicy does not allow access"*. The refusal is DataZone's own authorization, not IAM's: the
  infrastructure user holds no designation on `test-experimentation` (the owner is the Data Scientist User, the
  contributors the project's role and two groups), and Stage 17 1.5's precedent carried a configuration id of
  a profile. The discriminator did not run; the name `SageMakerAIDomain` is free. The remaining forms: the
  same call as the project's owner, from the `awsds-scientist` session the user signs into; or the profile's
  element with its fourteen overrides removed (one apply) and the portal's entry pressed again, which exercises
  the template's defaults through the path that already works.
- **The overrides emptied** (the user's choice, *"Zerar overrides"*, then *"Sim, aplique"*): the local
  `sagemaker_ai_domain_defaults_only` in `governance/locals.tf`, `true` for the reading, takes the
  `SageMakerAIDomain` key out of `blueprint_parameters`; the apply at 21:59:12 UTC, `0 added, 1 changed`,
  `Modifications complete after 8s`. `get-project-profile` at 21:59:27: the element with no override and
  seventeen resolved parameters at the template's defaults (`enableRStudio` `false`, the image strings
  empty, `maxEbsVolumeSize` 100, the maximum idle 525600), every one editable. The first form, an empty
  `parameter_overrides = []`, re-planned `1 to change` on every run: DataZone stores no `parameterOverrides`
  for an empty list, so the key leaves the map instead, and the re-plan reads `No changes`.
- **The third press, with the template's defaults, bore the domain** (the user's word, *"Sim, clique"*; the
  wizard now listing all seventeen parameters as editable, the name `lab-sagemaker-ai-domain` set, nothing
  else touched): environment `dawh5juuckvms0`, `CreateEnvironment` 22:05:26 UTC, the stack
  `DataZone-Env-dawh5juuckvms0` in Sandbox 22:05:38, its one resource `SageMakerDomain` complete 22:05:55, the
  stack 22:05:56, the environment `ACTIVE` 22:06:10 with the deployment `SUCCESSFUL` and two provisioned
  resources, `cloudFormationStackId` and `sageMakerDomainId` `d-tqvlxk2hftsv`. The cause of the two `[]`s is
  therefore inside the fourteen overrides, not the project or its `Tooling` domain.
- **The stack's parameters**, what DataZone passed: the seventeen at the template's defaults (`enableRStudio`
  `false`, the image strings empty, idle 60/60/525600, `maxEbsVolumeSize` 100, both hidden lists empty,
  lifecycle `ENABLED`), the four `datazone*` ids plus `datazoneEnvironmentDomainArn`, `datazoneScopeName`
  `dev` and `datazoneEnvironmentStage` `prod`, and the seven `sageMakerUnifiedStudio*` values resolved from
  `Tooling`'s outputs: the project role, the projects bucket's ARN, the Tooling key, the VPC, the two subnets,
  the security group and the `shared` location. The stack carries the four `AmazonDataZone*` tags.
- **The domain** `d-tqvlxk2hftsv` `lab-sagemaker-ai-domain`, `InService`: `AuthMode` `IAM`, `VpcOnly` on the
  project's VPC, subnets and group, no EFS (`HomeEfsFileSystemId` empty, `AutoMountHomeEFS` set), the project
  role as the default execution role, `CustomImages` empty on both app types, idle 60/60/525600 with lifecycle
  `ENABLED`, EBS 16 default and 100 maximum, the `StudioWebPortalSettings` lists empty with
  `ExecutionRoleSessionNameMode` `USER_IDENTITY`, the `shared` S3 mount as a custom file system, no RStudio
  settings, `UnifiedStudioSettings` naming the domain, project and environment with `ProjectS3Path`
  `s3://awsds-sandbox-smus-projects/shared/`, a path without the domain and project prefix that `Tooling`'s
  domain carries. *Code spaces* still reads *"You don't have any code spaces"* and names no domain.
- **The actions menu with a living domain** holds one entry, *Configure SageMaker AI domain*, whose panel
  (*"Domains from the Tooling blueprint aren't configurable here"*) edits every parameter but `domainName`
  and carries *Delete SageMaker AI domain*. Its placeholders name the formats the portal expects, and they are
  the suspect: `customImages*` as a JSON array,
  `[{"ImageName":"my-image","AppImageConfigName":"my-image-aic","ImageVersionNumber":1}]`, where the profile
  writes the template's own `imageName;appImageConfigName;versionNumber`; `defaultImageVersionArn*` as an
  image-version ARN, the profile's form; the hidden lists comma-separated. The template splits the parameter
  on `,` then `;`, so the JSON is the portal's and the service's form, translated to the triple before the
  stack, and a triple handed to the service is what a validator reporting nothing would refuse (Lesson 53).
  The probe: the panel saved with the two image lists in the JSON form and nothing else; an update that
  succeeds names the format as the cause, and the profile then writes the JSON.
- **The probe passed** (the user's word, *"Sim, salve"*): the two lists set to
  `[{"ImageName":"awsds-sandbox-dev-env","AppImageConfigName":"awsds-sandbox-dev-env-<app>","ImageVersionNumber":11}]`
  and *Save* pressed; the environment `UPDATING` from 22:10:44 UTC, the stack `UPDATE_IN_PROGRESS` 22:11:07,
  `SageMakerDomain` `UPDATE_COMPLETE` 22:11:19, the stack 22:11:22, the environment `ACTIVE` with the `UPDATE`
  deployment `SUCCESSFUL` at 22:11:38. The environment's resolved `customImages*` carry the JSON; the stack's
  parameters carry `awsds-sandbox-dev-env;awsds-sandbox-dev-env-jupyterlab;11` and the Code Editor twin: the
  service translates. `describe-domain`: `CustomImages` on both app types naming the house image at
  `ImageVersionNumber` 11, `DefaultResourceSpec` still unset. The cause of the two `[]`s is the profile's
  triple; the lessons' AWS list, `SMUS.md` and `upstream-releases.md` carry the format.
- **The profile rewritten**: the two lists as `jsonencode` of the same three fields in `governance/locals.tf`,
  `sagemaker_ai_domain_defaults_only` back to `false`; the plan, saved outside the repository: `0 to add, 1 to
  change, 0 to destroy`, the fourteen overrides returning to the element with the two lists in JSON. The apply
  waits on the user's word; the proof after it is the environment deleted and created again from the profile,
  which item 4 reads.
- **Applied** (the user's word, *"Sim, aplique"*) at 22:16:39 UTC: `0 added, 1 changed, 0 destroyed`,
  `Modifications complete after 7s`, the re-plan `No changes`. `get-project-profile` at 22:16:51: the element
  with its fourteen overrides, the two image lists as JSON (`ImageVersionNumber` 11), the default-image ARNs,
  the ceilings 60/60/120, `maxEbsVolumeSize` 100, lifecycle `ENABLED`, `enableRStudio` `false`, the two
  default timeouts the only editable rows. The proof that follows: the test domain deleted from the portal's
  *Configure* panel and the entry pressed again, the environment born from the profile.

### 2.6 item 3 closed, item 4's readings

*The user's word for the two writes (*"Sim, os dois"*); Claude in the user's portal session and the readings
as the infrastructure user.*

- **The test domain deleted** from *Configure → Delete SageMaker AI domain*, a dialog that names the domain,
  warns that the environment and its code spaces go with it, and takes the word `confirm`: the page's banner
  *"Deleting your SageMaker AI domain for this project. This can take up to 5 minutes"*; the environment
  `DELETING` at 22:19:18 UTC and gone at 22:19:29, the stack and the domain `d-tqvlxk2hftsv` gone with it.
- **The fourth press, from the profile with its fourteen overrides**: the wizard back to the five open fields,
  the name `lab-sagemaker-ai-domain`; `CreateEnvironment` 22:20:22, the stack `DataZone-Env-c9ge4welc308pc`
  22:20:34, `SageMakerDomain` complete 22:20:51, the environment `c9ge4welc308pc` `ACTIVE` at 22:21:06 with
  the `CREATE` deployment `SUCCESSFUL` and `sageMakerDomainId` `d-odhynkcev3yw`. The stack's parameters: the
  image lists as the translated triples, the default-image ARNs at version 11, idle 60/60/120, lifecycle
  `ENABLED`, `maxEbsVolumeSize` 100, `enableRStudio` `false`, the hidden lists empty. Item 3 is closed, and
  the cause was the image lists' form alone: the other twelve overrides deploy as written.
- **Item 4, the domain** `d-odhynkcev3yw` `lab-sagemaker-ai-domain`, `InService`: `AuthMode` `IAM`, `VpcOnly`
  on the project's VPC, two subnets and group, no EFS, the project role as the execution role of users and
  spaces, `CustomImages` naming the house image at `ImageVersionNumber` 11 on both app types,
  `DefaultResourceSpec` pinned to the version-11 ARN on both, idle 60/60/120 `ENABLED`, EBS 16 default and
  100 maximum, the portal lists empty, `ExecutionRoleSessionNameMode` `USER_IDENTITY`, no RStudio setting,
  `AppSecurityGroupManagement` unset (so no service-managed group, and `VP-3` has nothing new to read:
  `pass`, the VPN home's UDP/51820 the estate's one world-open rule).
- **Item 4, the portal**: *Create space* now carries a *SageMaker AI domain* selector (*"Choose which of your
  project's SageMaker AI domains this space is created in"*) naming `lab-sagemaker-ai-domain`, its other
  options unread; the image picker opens on *AWS-DataScience dev-env v11* as *Default* and lists it alone
  among the custom images, where `Tooling`'s domain listed five versions, with twenty SageMaker Distribution
  versions below it (the hidden list being empty). *Create RStudio space* answers *"RStudio is disabled for
  this project. To enable RStudio, please reach out to your project owner or Admin."*. `eighth-experimentation`
  holds no `SageMakerAIDomain` environment and its page is unchanged.
- **Item 4, the instruments**: `./aws/studio.py` reads three domains in Sandbox, `US-5` and `US-7` `pass` on
  `d-odhynkcev3yw` (`VpcOnly`, `ENABLED/60min ceiling=120min`), `US-3` at 14; `release/versions.py retire
  --keep 10 --dry-run --target awsds-infra-sandbox-1` keeps versions 7 to 11, nothing past the keep; 2.4's
  after half holds by construction, the attachment being the profile's. Left of item 4: a JupyterLab space on
  the pinned image, which needs `sandbox/egress` up for its pull (the hub is down since 2026-10-26).

### 2.6 item 4 closed: a JupyterLab space on the pinned image

*The user saying the hub was up, Claude measuring it; the user's word for the space (*"Sim, clique"*); Claude
in the user's portal session and reading as the infrastructure user in Sandbox. Times UTC.*

- **The environment up**: `awsds-prod-vpn` and `awsds-prod-proxy` `running` since 15:59, the GitLab host
  stopped; `slices.py status` reads `sandbox/egress` UP (27 resources, 20 endpoints available) and
  `sandbox/probes` UP, the estimated burn 0.2090 USD/h.
- **The dialog**, in the new domain: *Create space* with the *SageMaker AI domain* selector on
  `lab-sagemaker-ai-domain`, the image opening on *AWS-DataScience dev-env v11* as the default, `ml.t3.medium`
  (remote access refused below 8 GiB), *Advanced settings* reading *"Enter a value from 16 to 100GB"* and
  *"Your administrator allows an idle timeout between 1 hour and 2 hours"*, the profile's ceilings in the
  member's own form; no lifecycle configuration, no EFS. The name `pilot-jupyterlab`, *Create* pressed:
  *"pilot-jupyterlab created successfully"*.
- **The space and its app**: `CreateSpace` 22:36:24 by the project role from a browser, `CreateApp`
  22:36:28 by `sagemaker.amazonaws.com` (`resourceSpec` empty, the space's spec applying); `describe-space`
  `InService` at once with `SageMakerImageVersionArn` `…/awsds-sandbox-dev-env/11`, `SageMakerImageVersionAlias`
  `4.5`, EBS 16, idle 60, `Private`, remote access `DISABLED`, the Data Scientist User's profile as owner.
  The pull at 22:38:13: `GetAuthorizationToken` by the project role in a `SageMaker` session, then
  `BatchGetImage` on `awsds-prod-ecr-dev-env` by digest `sha256:658c05d1…` and the `GetDownloadUrlForLayer`s,
  the Production registry read cross-account as INT-01 says; the app `InService` at 22:46:21, ten minutes
  after its creation. The card reads *Running*, *Instance: ml.t3.medium*, the domain's name, and *Version:
  4.5*, the alias field rather than the image, a label to read past; its menu holds *Configure space*, *Start
  space* (greyed while running), *Stop space* and *Delete*. The space was left to the idle shutdown.

## 2026-10-30 — decision due 16 written: the blueprint as the standard, with nothing up

*Claude's hand, in the session `6d decision 16` (worktree `stages-8-9-10-prep-f13bc2`), started by the session
that closed 2.6 item 4, after PR #277 merged at 23:51 UTC; read-only calls as the infrastructure user in Data
Governance and Sandbox. Times UTC, from the events' own `eventTime`.*

- **The profiles** (`get-project-profile`): `experimentation`, `lastUpdatedAt` 22:16:51, fourteen elements,
  `Tooling` `ON_CREATE` at order 0 with six overrides and no `enableSpaces` row, twelve `ON_DEMAND` elements,
  `SageMakerAIDomain` `ON_DEMAND` at order 13 with the fourteen overrides as written (the two image lists as
  JSON at `ImageVersionNumber` 11, the default ARNs at 11, idle 60/60/120, EBS 100, `enableRStudio` `false`);
  `lake-publishing`, `Tooling` alone, seven overrides, `enableSpaces` `false` locked; the model governance
  profile with no element.
- **The blueprints' definitions** (`get-environment-blueprint`): `SageMakerAIDomain`'s seventeen parameters
  all editable and optional, `isUpdateSupported` on every one but `domainName`; `Tooling`'s twenty-six, with
  `enableSpaces` default `true`, not editable, `isUpdateSupported` `true`; both deploy in 5 to 180 minutes.
- **The domains** (`list-domains`, `describe-domain`): three in Sandbox, all `InService`, `IAM`, `VpcOnly` on
  one VPC and the same two subnets. `d-odhynkcev3yw` (`lab-sagemaker-ai-domain`, created 22:20): `CustomImages`
  naming `awsds-sandbox-dev-env` at `ImageVersionNumber` 11 on both app types, `DefaultResourceSpec` the
  version-11 ARN on both, idle 60/60/120 `ENABLED`, EBS 16 default and 100 maximum, `HiddenInstanceTypes` and
  `HiddenSageMakerImageVersionAliases` empty, `ExecutionRoleSessionNameMode` `USER_IDENTITY`, the project role
  as the execution role of users and spaces, `test-experimentation`'s `Tooling` security group, the `shared`
  mount at `s3://awsds-sandbox-smus-projects/<domain>/<project>/shared`, `AutoMountHomeEFS` `Enabled` with no
  `HomeEfsFileSystemId`, `AppSecurityGroupManagement` unset, Docker access `ENABLED`;
  `UnifiedStudioSettings.ProjectS3Path` `s3://awsds-sandbox-smus-projects/shared/`, where the two `Tooling`
  domains carry `<domain>/<project>/dev`. `d-lfgbdrjncmsu` and `d-p6gthxc82ckg`: `CustomImages` with no
  `ImageVersionNumber` on both app types, no `DefaultResourceSpec`, the same idle and EBS settings, a security
  group each, no hidden lists in their portal settings.
- **The spaces and apps**: one space in the account, `pilot-jupyterlab` on `d-odhynkcev3yw`, `InService`,
  JupyterLab, 16 GB, remote access `DISABLED`, its app `Deleted` (`DeleteApp` at 23:31:46 by the
  infrastructure user); `eighth-experimentation`'s default space deleted at 03:49:33, recreated at 06:44:45
  and deleted at 06:54:42 (its app at 06:54:37), `test-experimentation`'s default space deleted at 15:58:43,
  each by the project role from a browser. Both `Tooling` domains hold zero spaces. One user profile per
  domain, the person's. Image versions 7 to 11 `CREATED`.
- **The environments** (`list-environments`): `test-experimentation` holds `Tooling`, the lakehouse and
  `SageMakerAIDomain` (`c9ge4welc308pc`, configuration `ffd41bb5-…`); `eighth-experimentation` `Tooling`, the
  lakehouse, `ml-demo-mlflow`, a `DataLake` database environment `ACTIVE` and one `CREATE_FAILED`, no
  `SageMakerAIDomain`; `governed-lake` `Tooling` alone on `lake-publishing`'s configuration.
- **`UpdateProject`'s input** (the CLI's skeleton): name, description, tags, glossary terms, domain unit,
  deployment details and user parameters per environment configuration, and no profile id.
- **Written**: decision due 16 and step 2.7 in the stage file, its Status row and verifications, the waiting
  list, `docs/SMUS.md`'s blueprint row, `CLAUDE.md`, `docs/log/INDEX.md`. No `.tf` file changed, nothing
  applied.
- **After PR #279 opened**: the sitting that holds 2.6 reported, in two messages between sessions, first that
  the user decided the same day to take item 5 on the pilot's domain, then that the user gave it up, the Posit
  Workbench licence's price being unviable. Information, not authorization; the record is that sitting's.
  Decision 16 weighs the second: `enableRStudio` stays `false` locked under every option, no domain gets an
  EFS home or a service-managed group, RStudio's door leaves (a)'s reasons, and the pin and the ceilings
  under the profile are the whole of what the blueprint brings. Pushed to the same PR.

## 2026-10-31 — 2.6 item 5 before the user's acts: the licence, the policy, the network

*Claude's hand, in the session `stage-19-smus-native-data-product-9382ef`, started for item 5 by the session
`smus-updates-76068a`; read-only calls as the infrastructure user in Sandbox, Data Governance and Identity,
00:00-00:15 UTC; nothing applied. The hub down: `awsds-prod-vpn` and `awsds-prod-proxy` `stopped`, both launched
15:59 UTC on 2026-10-30. Neither of the user's two acts is done, so item 5's `enableRStudio` flip waits.*

- **The licence**: License Manager is unonboarded in Sandbox. `list-received-licenses` answers *"Service role not
  found. Consult setup procedures in License Manager User Guide and create the required role for the service"* in
  `us-west-2` and `us-east-1`, and none of the three `AWSServiceRoleForAWSLicenseManager*` roles exists; AWS
  Config's inventory has met the same refusal twice a day since 2026-10-28. Sandbox's trail: the Data Scientist
  User called `ListReceivedLicenses` four times in `us-east-1` between 00:02 and 00:07 UTC, each *"no
  identity-based policy allows"*, so `DataScientistAccess` holds no `license-manager:` action. The Region
  ceiling (`p-umksvu5a`, `CT.MULTISERVICE.PV.1`, 92 `NotAction` entries) exempts `license-manager:ListReceivedLicenses`
  alone of the service's actions: the infrastructure user's `ListReceivedGrants` in `us-east-1` read *"explicit
  deny in a service control policy"* while its `ListReceivedLicenses` reached the service, and an acceptance
  there would be refused. AWS's licence page: Posit grants the licence through License Manager in `us-east-1`
  within three business days of receiving the account id, the grant is consumed in any supported Region, and
  the acceptance is made *"in the same region as your Amazon SageMaker AI domain"*, after the console's
  first-time *Start using AWS License Manager* and *Grant Permissions*, which create the service-linked role
  (`iam:CreateServiceLinkedRole` reads `allowed` for `InfrastructureAccess` by simulation, SCPs included).
  Both paths are the user's purchase: AWS Marketplace `Posit Team` (a SaaS contract, then Posit's form for a
  company name and an e-mail) or Posit directly, with the account id.
- **The inline policy**: `list-role-policies` on `datazone_usr_role_4gqfau9xuo6e4w_bi356s1sacz0cw` answers `[]`.
  The role carries four managed policies (`SageMakerStudioProjectUserRolePolicy`,
  `SageMakerStudioProjectRoleMachineLearningPolicy`, `SageMakerStudioBedrockKnowledgeBaseServiceRolePolicy`,
  `awsds-sandbox-workflows`), the D13 boundary `awsds-sandbox-project-boundary` (an `Allow *` with denies, none
  naming `license-manager:` or `logs:`) and a trust policy admitting `sagemaker.amazonaws.com`, which the
  RStudioServerPro app needs of its `DomainExecutionRoleArn`. AWS's JSON, copied from the admin guide's
  `sagemaker-ai-domain-rstudio-policy` anchor and passed through `accessanalyzer validate-policy` with no
  finding, has four statements: `RStudioLicenseManagerAccess` (`CheckoutLicense`, `CheckInLicense`,
  `ExtendLicenseConsumption`, `GetLicense`, `ListReceivedLicenses` on `*`), `RStudioLogDelivery` (the five
  `logs:*LogDelivery` actions and `PutResourcePolicy` on `*`), `RStudioDirectLogging` (log group and stream
  creation, both describes, `GetLogEvents` and `PutLogEvents` on `*`) and `RStudioAppLifecycleAccess`
  (`CreateApp`, `DescribeApp`, `DeleteApp` on `arn:aws:sagemaker:*:*:app/*/*/RStudioServerPro/*` and the
  `RSessionGateway` twin). `iam:PutRolePolicy` on the role reads `allowed` for `InfrastructureAccess` by
  simulation, so Claude attaches it on the user's word, or the user does from IAM's console (*Add permissions →
  Create inline policy → JSON*).
- **The network, a prerequisite the stage did not carry** (Lesson 34's shape): AWS's *Network and Storage*
  page requires of RStudio in VPC-only mode a private subnet with internet access or interface endpoints for
  both `sagemaker.api` and License Manager, the endpoint's security group admitting the domain's, and no more
  than two security groups on the domain; the CLI page adds that the RStudioServerPro app makes the licence
  call and that SageMaker manages the groups (`AppSecurityGroupManagement` `Service`, one rule per user
  profile). The apps run Posit's image with none of decision 8's proxy environment, and the spoke has no
  default route (D38), so the proxy's list is never consulted and the call needs the endpoint.
  `com.amazonaws.us-west-2.license-manager` is in the Region's catalog (private DNS
  `license-manager.us-west-2.amazonaws.com`, three AZs); `vpc-egress`'s `optional_services` has no such group,
  and Sandbox's VPC holds the two gateway endpoints alone with `sandbox/egress` down. The endpoint is a module
  change (Recipe B), a group `sandbox/egress` raises with `GROUPS=` for an RStudio session, whose name joins
  `no_proxy_all_groups` and so the house image's dated list at the next rebuild (`DE-5`). The DNS Firewall's
  allow list covers `*.amazonaws.com`; `vpc`'s endpoint group admits 443 from the VPC's CIDR, which covers the
  service-managed groups; the project group `datazone-4gqfau9xuo6e4w-dev` allows all egress, as the page asks.
- **What the update will change**, read from the template `DataZone-SageMakerAIDomain-prod-20260905`
  (downloaded again through its access point with the Sandbox profile) and the registry's schema for
  `AWS::SageMaker::Domain`: `enableRStudio` `true` sets
  `DomainSettings.RStudioServerProDomainSettings.DomainExecutionRoleArn` to the Tooling user role (the project
  role), `AppSecurityGroupManagement` `Service` (VPC-only and RStudio together), `DefaultUserSettings.RStudioServerProAppSettings.AccessStatus`
  `DISABLED` and `HomeEfsFileSystemCreation` `Enabled`. The schema's create-only properties are `AuthMode`,
  `DomainName`, `KmsKeyId` and the RStudio `DefaultResourceSpec`, so none of the four replaces the domain, and
  the CLI's `update-domain` carries `--home-efs-file-system-creation` and `--app-security-group-management`.
  The pilot domain today: `AppSecurityGroupManagement` unset, `HomeEfsFileSystemId` null, no RStudio setting,
  one user profile (the Data Scientist User's, created 22:36 UTC on 2026-10-30), the space `pilot-jupyterlab`
  `InService` with its one app `Deleted` by a `delete-app` from the laptop's CLI as the infrastructure user at
  23:31:46 UTC on 2026-10-30, its last activity 23:31:11. AWS's *Add RStudio support to an existing domain*
  page: every app deleted before the update (done: the one app is `Deleted`), existing profiles marked `AccessStatus`
  `DISABLED` by the update and re-enabled one by one with `update-user-profile`
  (`RStudioServerProAppSettings.AccessStatus` `ENABLED`, 60 users by default), the RStudioServerPro app under
  the profile `domain-shared`, which `list-apps` shows only when asked for that profile. Whether the portal's
  *Create space → RStudio* flips the profile itself is item 5's reading.
- **What waits on the user**: the licence bought and its grant accepted in `us-west-2`; the inline policy
  (Claude's `put-role-policy` on their word, or the console); the decision on the `license-manager` endpoint;
  then item 5's sequence with the hub and `sandbox/egress` up. The waiting list's row carries the three.

### 2.6 item 5 closed as not taken: the user's decision

*The user's hand, in the chat of the session `smus-updates-76068a` on 2026-10-30 and in this session's on 2026-10-31
(*"Sim, feche"*); Claude recording, no AWS call.*

- **The decision**: RStudio is given up, the Posit Workbench licence's price being unviable for this estate. The
  session that ran items 1 to 4 relayed it (*"desistir do RStudio, porque o preço da licença Posit Workbench / Posit
  Team é inviável"*), its transcript holds the user's words (*"Então vou desistir de contratar o RStudio."*), and the
  user confirmed the closure here. No licence, inline policy, `license-manager` endpoint, EFS or service-managed
  group arrives; `enableRStudio` stays `false` and locked in `experimentation`'s `SageMakerAIDomain` element, and
  the pilot's domain `d-odhynkcev3yw` keeps its JupyterLab and Code Editor spaces on the pinned house image.
- **The record**: the stage's item 5 holds the prerequisites read above as what a return would take, and item 2's
  console wizard is superseded by the deploy's own measurement; the waiting list's licence row leaves;
  `governance/locals.tf`'s comment states the decision instead of promising the flip (a comment, no plan run);
  `upstream-releases.md`'s RStudio row, `docs/SMUS.md`'s row and `CLAUDE.md`'s 6d bullet carry the verdict in one
  clause each. 6d decision due 16 (PR #279, merged 00:32 UTC) keeps `enableRStudio` `false` under every option;
  its branch was merged into this one before these edits.

## 2026-11-17 — the plan read against SageMaker Unified Studio's standard path: step 4.7 and decision 17

*A subagent of a laptop session read the vendor pages, the CI/CD CLI's repository and the plan, read-only,
with no AWS call; Claude checked its claims in the repository and wrote the plan's changes. The question is
the user's request of 13:42 UTC, whether the plan should change to exercise the tool's intended path.*

- **[Claude, a subagent] The verdict**, 13:55 to about 14:18 UTC: the core already takes the intended path,
  one domain with associated accounts, projects from profiles with `Tooling` and `DataLake`, the CI/CD CLI
  deploying a bundle into one project per stage with the catalog's export and import, publish and subscribe
  for the data product, and MWAA Serverless workflows authored in Sandbox. The other deviations are forced by
  `objectives.md` or by D13, D38, D40 and the VPN-only GitLab, but for three: native notebook runs, never
  exercised; `EXC-11`'s RAM share, which AWS documents; and Stage 19 decision 15's order behind the domain
  share's version 12. Read 2026-11-17: the release notes, the page on scheduled notebook runs,
  `StartNotebookRun`'s API reference, the page on a SageMaker data source, the designations' examples, the
  Git connection pages and the `SageMakerAIDomain` blueprint's page; the CLI's `main` at `cdb8e3c18f`
  (2026-11-06), nothing new since the plan's reading of 2026-11-13.
- **[Claude] Checked**: `datazone:StartNotebookRun` appears in `staging/studio/person-session.tf` and
  `production/studio/person-session.tf` alone, inside `DenyAPersonWritingNotebooks`; no organization policy
  names it; the `Workloads` SCP's `DenyDataZoneEntirely` exempts `datazone_usr_role_*`, so a worker's session
  of a target's project role meets no statement that names it; `L-85C9EC5A` reads 0 against 15 in Sandbox,
  its request closed on 2026-09-24 ([`docs/SMUS.md`](../SMUS.md), the querybook compute).
- **[Claude] Written**, 14:21 to 14:23 UTC: step 4.7 and decision 17, recommended (a), measured and then
  offered in Sandbox under a control that pins `VPC_ONLY`, the quota requested after the control; the
  verification's sentence; `TM-34` with its channel row in `threat-model.md`, and a pending row for the
  Airflow UI's session, a surface of `TM-09`'s kind; the waiting list's decision row.
- **[Claude, a subagent] Kept as written, by the same reading**: the Git connection's option A, the chain
  layer, the Terraform role lists (open question 27), the subscription deny in `Workloads` beside Stage 17
  decision 22's inference profile, and decision 16 (a), recommended.

## 2026-11-17 — decisions 2, 3, 4, 6, 9, 12, 13, 16 and 17 taken on cards, with no AWS call

*Claude's sitting in a cloud session of the user's Claude project, no AWS call: the review of the plan's
open decisions the user asked for at 22:01 UTC, one card per decision under the user's default of
21:50 UTC (the path AWS suggests), recorded by pull request #317. Times are UTC.*

- **[user] Decision 2**, at 23:08, on the card *"Fechar a decisão 2 do 6d: nenhuma superfície opcional do
  portal precisa de endpoint?"*: *"Fechar: nenhum endpoint a mais"*.
- **[user] Decision 3**, at 23:11, on the card *"Ligar o acesso remoto (VS Code do laptop) por padrão nos
  espaços do Sandbox?"*: *"Por espaço, padrão desligado"*.
- **[user] Decision 4**, at 23:14, on the card *"Qual método de conexão do VS Code do laptop a um espaço o
  laboratório adota?"*: *"Os dois, como a AWS oferece"*. **[Claude]** `remote-ide.md` §W gained the
  portal's deep link beside the Toolkit.
- **[user] Decision 6**, at 23:17, on the card *"Liberar no proxy do Sandbox o endereço do próprio domínio
  do SMUS?"*: *"Liberar o nome exato"*. **[Claude]** The name joins `proxy_allow_sandbox` at the next
  `production/networking` apply, in a hub sitting (the waiting list's Hub row, `docs/NETWORK.md`).
- **[user] Decision 9**, at 23:21, on the card *"Abrir o Amazon Q Developer gratuito nos espaços do
  Sandbox?"*: *"Manter fechado"*. **[Claude]** Decision 10 is moot, and `TM-11` reads closed by the
  Region ceiling.
- **[user] Decision 12**, at 23:23, on the card *"Como dar prazo aos grupos de log do Sandbox que nunca
  expiram?"*: *"Política de retenção da conta"*. **[Claude]** `EXC-10` stands until the AWS provider
  accepts `RETENTION_POLICY` (`upstream-releases.md`).
- **[user] Decision 13**, at 23:24, on the card *"Permitir que um espaço suba na imagem da AWS, além da
  imagem da casa?"*: *"Casa e distribuição da AWS"*. **[Claude]** `TM-10` reads accepted.
- **[user] Decision 16**, at 23:28, on the card *"Tornar o blueprint SageMakerAIDomain o padrão de todo
  projeto do Sandbox?"*: *"Sim, o padrão"*, (a). **[Claude]** Step 2.7's acts join the waiting list;
  `docs/SMUS.md`, `upstream-releases.md`, `runbooks/promotion.md` §N.6 and Stage 17's 9.6 read the
  decision as taken.
- **[user] Decision 17**, at 23:34, on the card *"Oferecer no Sandbox as execuções nativas de notebook (em
  segundo plano, agendadas)?"*: *"Medir e oferecer em VPC_ONLY"*, (a). **[Claude]** The control comes
  first, then the quota requests (the waiting list's act), then step 4.7's runs in a Sandbox sitting.

## 2026-11-18 — decision 6 written and planned, 2.7 step 1's readings, and decision 17's control read

*Claude's sitting on the laptop with the environment down (`make status` read 0.0000 USD/h at 00:30),
the infrastructure user signed in, read-only AWS calls only, at the user's request of 2026-11-17 to
advance every stage but 11 to 15 with nothing up. Times are UTC.*

### Decision 6: the domain's own URL in `hub-anchors.tf`

- **[Claude]** `terraform-live/production/networking/hub-anchors.tf` gains
  `dzd-d8yrvx1ko7im6o.sagemaker.${var.region}.on.aws` beside the MCP entry, with the 21 refusals of
  2026-09-19 to 2026-10-16 as its comment. The id is `awsds-studio`'s as `datazone list-domains` prints it
  in Data Governance; the bare name, because the parent `.sagemaker.us-west-2.on.aws` would admit every
  customer's portal.
- **[Claude]** `production/networking` planned: `Plan: 0 to add, 1 to change, 0 to destroy.`, the
  parameter `/datascience/prod/proxy/allowlist` at version 11, `sandbox-foundation` from 41 entries to 42,
  the new name the only difference. Not applied: the apply is the next hub sitting's, so `PX-3` reads it
  on the host. `./scripts/check-network-doc.py` passes.
- **[Claude]** `./aws/dns-allowlist.py --from-api awsds-infra-prod` at 00:49:01: exit 2, `DN-3` fails on
  the name *only in code*, `DN-1`, `DN-2` and `DN-4` pass (the name resolves, 52.85.78.2). `docs/NETWORK.md`
  and `docs/AWS_STATE.md` §C carry the reading until the apply.

### 2.7 step 1: the readings every option needs

- **[Claude] The pilot is gone.** Sandbox holds three SageMaker AI domains, each a project's `Tooling`
  domain: `d-lfgbdrjncmsu` (`test-experimentation`), `d-p6gthxc82ckg` (`eighth-experimentation`) and
  `d-spi9kgo6x5b4` (`app-etl-dev`, a project created from `experimentation` on 2026-11-14 at 02:06). No
  space and no live app in any of them. The trails say where `d-odhynkcev3yw` went: in Data Governance,
  `DeleteEnvironment` on `c9ge4welc308pc` at 2026-10-31 00:29:20, from a browser, by a session of
  `awsds-data-studio-domain-execution` named after `test-experimentation`'s owner (the user id the project's
  `PROJECT_OWNER` membership lists); in Sandbox, `DeleteDomain` at 00:29:34, `DeleteSpace` of
  `pilot-jupyterlab` at 00:29:35 and `DeleteUserProfile` at 00:29:41, by
  `awsds-sandbox-smus-provisioning/AmazonDataZoneEnvironmentDeployer`. That is 2.6 item 6's rollback,
  pressed in the portal and recorded nowhere until now; the entry of 2026-10-31 above still describes the
  pilot's domain with its spaces.
- **[Claude] (i) `ProjectS3Path` against the projects bucket.** The bucket holds the prefix
  `dzd-d8yrvx1ko7im6o/` alone: no object and no version under the root `shared/` (versioning `Enabled`,
  noncurrent versions kept 90 days), and its policy is `DenyInsecureTransport` alone. The project role's
  object grant reaches `<bucket>/<domain>/<project>/*` only (`SageMakerStudioProjectUserRolePolicy` v77,
  `DomainS3BucketPermissions`), its whole-bucket list comes from `AirflowListDomainS3Permissions` (`TM-31`),
  and the ML policy v48's `S3AG` statements act through the access-grants instance `default` alone. A
  blueprint domain's `ProjectS3Path` therefore names a prefix its role lists and cannot read or write, and
  nothing has written there.
- **[Claude] (ii)** is moot while no project holds two domains; it moves to the first project step 2
  gives a second one.
- **[Claude] (iii)**, `update-project` as a contributor, is a write and waits on the user's word.
- **[Claude]** The stage file's 2.7: steps 2 and 4 follow, `test-experimentation` and `app-etl-dev` taking
  step 2's act like `eighth-experimentation`, and step 4's reading moves to the first project holding both
  domains. The waiting list's row follows.

### Decision 17: what can pin `VPC_ONLY`

- **[Claude]** DataZone's service reference, version 1.5, fetched the same night from
  `servicereference.us-east-1.amazonaws.com`: `StartNotebookRun` lists no resource type and no condition
  key, and no key of the service names a network, a VPC or a subnet. The CLI's `start-notebook-run` takes
  `networkConfiguration.networkAccessType` `PUBLIC_INTERNET_ONLY` or `VPC_ONLY`; `get-domain` prints no VPC
  field.
- **[Claude]** AWS's pages, read the same night: the API reference marks `networkConfiguration` optional,
  `networkAccessType` required inside it and `vpcId` required with `VPC_ONLY`, and lists no error for a
  network conflict; the announcement of 2026-04-23 says native kernels run in the VPC configured at the
  domain level, with no API or console page named; no page states the default network of a run or that the
  domain's VPC overrides a request for `PUBLIC_INTERNET_ONLY`.
- **[Claude]** The domain-level VPC in Sandbox: every one of the 14 blueprint configurations
  `list-environment-blueprint-configurations` returns carries `VpcId`, `Subnets` and `AZs` as regional
  parameters, `sandbox/sagemaker/`'s.
- **[Claude]** The consequence: decision 17's first branch, a policy condition, has no key to write, and
  the fallback, the domain's VPC, is a control only 4.7's negative can show, a project-role run asking for
  `PUBLIC_INTERNET_ONLY`. The negative needs `L-85C9EC5A` above 0, which the decision keeps at 0 until the
  control exists. The order is the user's, on the waiting list.

## 2026-11-18 — 2.7 step 1's reading (iii): `UpdateProject` refused to a contributor

*Claude, the orchestrating session, on the laptop with nothing up, at the user's word in the session's
chat: "autorizo o `update-project`do 6d, passo 2.7". The infrastructure user, permission set
`InfrastructureAccess`, through `awsds-infra-sandbox-1`, a `PROJECT_CONTRIBUTOR` of `test-experimentation`
through a group profile (`SUP-157`), and `awsds-infra-data` for the profile. No other Claude session ran on
the laptop. Times are UTC.*

- **[Claude] Before the call**: `test-experimentation` (`4gqfau9xuo6e4w`) `ACTIVE`,
  `overallDeploymentStatus` `SUCCESSFUL`, `lastUpdatedAt` 2026-11-14T03:18:53Z, its `userParameters` the
  seven `Tooling` values (`idleTimeoutInMinutes` 60, `enableNetworkIsolation` true,
  `enableS3AccessGrantsForTools` true, `isNewGitRepository` empty, `logGroupRetention` 731, `enableAthena`
  true, `enableProjectRepositoryAutoSync` false); its members one `PROJECT_OWNER` and two
  `PROJECT_CONTRIBUTOR`. The profile `experimentation` (`dh60xbal05q64w`), read from Data Governance since
  Sandbox's session is refused `GetProjectProfile` on the domain's resource policy: `lastUpdatedAt`
  2026-10-30T22:16:51Z, `Tooling` its one `ON_CREATE` configuration at order 0 and thirteen `ON_DEMAND`
  after it, `SageMakerAIDomain` last at 13. The project's `Tooling` environment `bi356s1sacz0cw` points at
  the profile's `Tooling` id, `b9f8af86-7392-42ce-a83c-13e0b92bf9a5`, its 26 parameters equal to the
  profile's, so an accepted update would create no environment and change no parameter.
- **[Claude] The call**, 10:47:07: `update-project` on `test-experimentation`, `--project-profile-version
  latest` and the project's own `userParameters`. Exit 254: *"An error occurred (AccessDeniedException)
  when calling the UpdateProject operation: User is not permitted to perform operation: UpdateProject
  DesignationPolicy does not allow access."*
- **[Claude] After**: the project `ACTIVE`, `lastUpdatedAt` unchanged. Sandbox's and Data Governance's
  trails each hold the call at 10:47:09, `errorCode` `AccessDenied` with no `errorMessage`, the request's
  `domainIdentifier`, `projectIdentifier`, `projectProfileVersion` `latest` and `userParameters`: the
  refusing layer is read from the response alone (`SUP-162`).
- **[Claude] The verdict for decision 16 (a)'s release**: a contributor's `UpdateProject` is refused, and
  the project's creator, its owner, was accepted the same update from the portal on 2026-10-11
  (`SUP-168`). Each *Update project* is pressed by the project's owner, or the operator is made owner of
  each project, a membership its owner grants; one call per project by the operator as a contributor is
  refused. `SUP-157` gains the reading; the stage file's 2.7 and the waiting list's row follow.

## 2026-11-18 — 2.7 step 3: decision 16 (a)'s code written and planned, not applied

*Claude, a subagent of the orchestrating session, in a worktree of its own, on the laptop with nothing up;
the orchestrating session reviewed the diff, pushed the branch and opened the pull request. The
infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-data`, Terraform 1.16.6.
Plans only, no AWS write. Times are UTC.*

- **[Claude] The baseline**, 16:23: `data-governance/governance/` planned from `main` at `df49898b`,
  unmodified: `No changes. Your infrastructure matches the configuration.`
- **[Claude] The code** (branch `claude/plano-estagios-execucao-5f64d8-6d-step3`, commit `e50e4246`):
  `enableSpaces` `"false"`, locked, the last row of `tooling_parameters`, so `tooling_with_spaces_off` and its
  concat go and `lake-publishing`, `deployment-staging` and `deployment-production` pass `tooling_parameters`
  alone; `profiles.tf`'s mode rule `ON_CREATE` for `Tooling` and `SageMakerAIDomain`; the order rule
  unchanged, `SageMakerAIDomain` at 13.
- **[Claude] The plan**, 16:33 (16:28 read the same): `Plan: 0 to add, 1 to change, 0 to destroy.`,
  `awscc_datazone_project_profile.this["experimentation"]` in place. `environment_configurations[0]`
  (`Tooling`, order 0, `ON_CREATE`) goes from six overrides to seven, `enableSpaces` `"false"` with
  `is_editable` false at index 6; `environment_configurations[13]` (`SageMakerAIDomain`) goes from
  `ON_DEMAND` to `ON_CREATE`, its fourteen overrides unchanged. Elements 1 to 12 and the fourteen
  `environment_configuration_id`s are unchanged, nothing is `after_unknown`, every other resource is a
  no-op. The plan's `resolved_parameters` for `Tooling` still reads `enableSpaces` `"true"`, a value the
  provider owns (Lesson 27).
- **[Claude] With Stage 21's switch on**, 16:30, `-var redshift_serverless_enabled=true`: `1 to change`,
  `experimentation` alone, the same two changes and element 14, `RedshiftServerless`, `ON_DEMAND`,
  `redshiftBaseCapacity` and `redshiftMaxCapacity` 4, both locked.
- **[Claude] The gates**: `make check` printed `check: OK`; `pre-commit run --files` on the two files, 15
  hooks passed and 14 skipped with no files.
- **[Claude] A reading the step did not name**: the portal refused Workflows in Stage 18's `deployment`
  project (2026-10-20), whose `Tooling` locks `enableSpaces` `false`, and it reads the live profile with no
  *Update project* (Stage 17 7.2). Step 3 gains the reading right after the apply: *Workflows* and *Code
  spaces* opened in one Sandbox project.
- **[Claude] The pull request**: [#322](https://github.com/felipenoris/AWS-DataScience/pull/322), a draft,
  merged with the apply after step 2's acts (Lesson 69), and before any other session plans `governance/`
  from `main` after it (Lesson 79).

## 2026-11-18 — the log review's records for this stage: `SUP-379` and `TM-34`

*Claude: a subagent of the orchestrating session wrote the records and read the page; the orchestrating
session wrote this entry and took the commit into pull request #320. On the laptop, no AWS call.*

- **[Claude] `SUP-379`**, written from 2.6's readings of 2026-10-30 (two entries) and 2.7 step 1's reading
  (i): a blueprint domain's `ProjectS3Path` is the projects bucket's root `shared/`, which the project role
  lists and can neither read nor write. The blueprint's admin guide page, read again on 2026-11-18, names no
  S3 path, prefix or `ProjectS3Path` (`REFERENCES.md`).
- **[Claude] `TM-34`**, brought to decision 17's control reading of 2026-11-18: no condition key exists for
  `StartNotebookRun`, so the domain-level VPC is the control left, and 4.7's negative, a project-role run
  asking for `PUBLIC_INTERNET_ONLY` once `L-85C9EC5A` is above 0, is what shows it binds.

## 2026-11-18 — the application projects ordered after 2.7's step 5

*The user, in the orchestrating session's chat, at about 17:02 UTC; recorded by Claude, the orchestrating
session. No AWS call.*

- **[user] The order**, on Claude's recommendation that the three application projects be created once
  step 3's apply and step 5's throwaway project have run, so that each is born with the blueprint's domain
  alone and takes none of steps 2, 4 and 6: *"Podemos criar os apps após os passos indicados, conforme sua
  recomendação."* `app-dbt-dev` (Stage 20 2.0), `app-ml-dev` (Stage 17 9.6) and `app-genai-dev` (Stage 17
  10.4) wait on step 5; the three stage files, the waiting list and `promotion.md` §N.6 item 2 follow.
- **[Claude] A count corrected in step 2**: its readings ran `US-5` and `US-7` "at four domains", the count
  of 2026-10-30, when `eighth-experimentation` alone was to take the act; with `app-etl-dev` created on
  2026-11-14 and the pilot deleted on 2026-10-31, step 2 leaves six, two per project.

## 2026-11-18 — 2.7 step 2: the blueprint's domain created in the three projects

*The user, from each project's portal page; Claude, the orchestrating session, read the result as the
infrastructure user, permission set `InfrastructureAccess`, through `awsds-infra-sandbox-1` (Sandbox) and
`awsds-infra-data` (Data Governance). Reads only. Times are UTC.*

- **[user] The three presses**, *Code spaces → SageMaker AI domain actions → Create SageMaker AI domain*,
  reported as *"Criei os domínios: eighth-experimentation-ai-domain, test-experimentation-ai-domain,
  app-etl-dev-ai-domain"*. Each environment is `ACTIVE`, its `CREATE` deployment `SUCCESSFUL`, its stack
  `DataZone-Env-<environment>` `CREATE_COMPLETE`:

  | Project | Environment | Created, `updatedAt` | Stack created | Domain | Domain created |
  |---|---|---|---|---|---|
  | `eighth-experimentation` | `51kcahjgij7ua8` | 18:16:05, 18:16:49 | 18:16:17 | `d-m8m0uefej9kb` `eighth-experimentation-ai-domain` | 18:16:23 |
  | `test-experimentation` | `61sozk11eycnm8` | 18:20:22, 18:21:07 | 18:20:35 | `d-jaid1tvg20jv` `test-experimentation-ai-domain` | 18:20:40 |
  | `app-etl-dev` | `3oog3xvtbf43dc` | 18:23:38, 18:24:22 | 18:23:50 | `d-kr8cbbohordz` `app-etl-dev-ai-domain` | 18:23:55 |

  The three environments' `environmentConfigurationId` is `ffd41bb5-2a39-4f0f-b895-32feeeeacd83`,
  `experimentation`'s `SageMakerAIDomain` element at order 13, the id step 3's plan keeps.
- **[Claude] The domains against the pilot's reading** (2026-10-30, `d-odhynkcev3yw`), equal on every field
  that entry names: `InService`, `AuthMode` `IAM`, `VpcOnly` on the project's two subnets and one group, no
  EFS, the project role as the execution role of users and spaces, `CustomImages` naming
  `awsds-sandbox-dev-env` at `ImageVersionNumber` 11 on JupyterLab and Code Editor, `DefaultResourceSpec` at
  version 11's ARN on both, idle `ENABLED` 60/60/120, EBS 16 and 100, the portal's four hidden lists empty,
  `ExecutionRoleSessionNameMode` `USER_IDENTITY`, no RStudio setting, `AppSecurityGroupManagement` unset.
  Not in that entry: `DockerSettings.EnableDockerAccess` `ENABLED`, read on all six domains.
- **[Claude] The stacks' parameters**, alike but for each project's ids, group, role and name: the image
  lists `awsds-sandbox-dev-env;awsds-sandbox-dev-env-jupyterlab;11` and `…-codeeditor;11`, the default-image
  ARNs at version 11, idle 60/60/120, lifecycle `ENABLED`, `maxEbsVolumeSize` 100, `enableRStudio` `false`,
  `hiddenInstanceTypes` empty.
- **[Claude] `SUP-379` on three more domains, and where its value is composed**: `ProjectS3Path`
  `s3://awsds-sandbox-smus-projects/shared/` on the three, where the projects' `Tooling` domains carry
  `<domain>/<project>/dev`. `get-template` on `DataZone-Env-61sozk11eycnm8`: one resource,
  `AWS::SageMaker::Domain`, with no `UnifiedStudioSettings`; its tag `ProjectS3Path` is `s3://`, the bucket's
  name split from `sageMakerUnifiedStudioToolingS3BucketArn`, and `/shared/`, the value `describe-domain`
  answers. The project's prefix arrives as `sageMakerUnifiedStudioProjectRepositoryLocation`
  (`s3://awsds-sandbox-smus-projects/<domain>/<project>/shared`) and becomes
  `DefaultUserSettings.CustomFileSystemConfigs`, an S3 mount at `shared`, the URI `test-experimentation`'s
  `Tooling` domain mounts. A space's `shared` mount is the project's own prefix; only the tag names the root.
  `SUP-379` gains the reading.
- **[Claude] The instruments**: `./aws/studio.py` at 18:30: six domains in Sandbox, two per project; `US-5`
  and `US-7` `pass` on the six (`VpcOnly`, `ENABLED/60min ceiling=120min`); `US-3` at 14; `0 check(s)
  FAILED`. The persona and Control Tower Admin profiles did not authenticate (*"Token for awsds-scientist does
  not exist"*), their sessions not signed in. `release/versions.py retire --keep 10 --dry-run --target
  awsds-infra-sandbox-1` keeps version 11, and `list-image-versions` reads 11 alone, `CREATED`: the image's
  only version since 2026-11-03 (Stage 8's log). No space and no app in Sandbox.
- **[Claude] Step 1's reading (ii) becomes readable**: each project holds two domains until its *Update
  project* (steps 4 and 6), so the domain the automatic default space and the Query editor's app land in is
  read from `CreateSpace` in Sandbox's trail at the user's next visit to a project, before that press.
- **[Claude] Step 3's lock check**, 18:30:19, from pull request #322's branch through `awsds-infra-data`:
  `Plan: 0 to add, 1 to change, 0 to destroy.`, the plan of 16:33. Saved to the scratchpad, not applied.
- **[Claude] A check id corrected in steps 7 and 8 and decision 16**: written 2026-10-30, they name `US-11`
  for each blueprint domain's image version against the profile's pin; `./aws/studio.py` has given `US-11`
  to the deployment targets' projects since Stage 19, so the image check takes `US-13`, the next free id.

## 2026-11-18 — 2.7 step 3 applied: `SageMakerAIDomain` `ON_CREATE` beside a `Tooling` with spaces off

*The user authorized the apply in this session's chat, *"Autorizo apply do #322"*; Claude, the orchestrating
session, ran it from pull request #322's worktree as the infrastructure user, permission set
`InfrastructureAccess`, through `awsds-infra-data`, Terraform 1.16.6. Times are UTC.*

- **[Claude] Other sessions**: none was running on the machine, read before the apply.
- **[Claude] The first attempt**, 18:43:07: the plan stopped on *"No valid credential sources found"*, *"failed
  to refresh cached credentials, refresh cached SSO token"*. The `awsds` session's token had expired at
  18:33:56 while `aws sts get-caller-identity` still answered from the cached role credentials. Nothing
  ran against AWS.
- **[user] The login**, `./aws/login.py`, as the infrastructure user.
- **[Claude] The lock check**, 18:44:31, saved: `Plan: 0 to add, 1 to change, 0 to destroy.`,
  `awscc_datazone_project_profile.this["experimentation"]` in place. `Tooling` (element 0) goes from six
  overrides to seven, the last `enableSpaces` `"false"` with `is_editable` false. `SageMakerAIDomain`
  (element 13) goes from `ON_DEMAND` to `ON_CREATE`. The fourteen configuration ids are unchanged and
  nothing is `after_unknown`: the plan of 16:33.
- **[Claude] The apply** of the saved plan, 18:45:21 to 18:45:40: *"Modifications complete after 7s
  [id=dzd-d8yrvx1ko7im6o|dh60xbal05q64w]"*, `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`
  `UpdateProjectProfile` accepted a second `ON_CREATE` element after twelve `ON_DEMAND` ones, the reading
  step 3 named.
- **[Claude] Read back**: the re-plan at 18:45:57 printed `No changes. Your infrastructure matches the
  configuration.` `get-project-profile` reads `lastUpdatedAt` 18:45:34.186 and `Tooling` and
  `SageMakerAIDomain` `ON_CREATE` at orders 0 and 13, every other element `ON_DEMAND`. `enableSpaces` is
  `false` with `isEditable` false in both `parameterOverrides` and `resolvedParameters`, where the plan's
  `resolved_parameters` still showed `"true"` (Lesson 27). The configuration ids match the plan's, the
  blueprint's `ffd41bb5-…` among them.
- **[Claude] Pull request #322**: its body gained the apply's readings, and it was marked ready for review.
  It merges after the user's reading of *Workflows* and *Code spaces*, so the revert stays one apply from
  `main` until then.
- **[Claude] The texts the apply made stale**, from step 7's list: `docs/SMUS.md`'s profile paragraph, its
  `Tooling` parameter table, its roster's `SageMakerAIDomain` and `Tooling` rows and the attachment
  paragraph, and `AWS_STATE.md`'s registry row. `terraform-live/README.md`'s `sandbox/dev-env/` paragraph
  waits on steps 4 to 6, and `sagemaker-prereqs`'s roster comment on the module's next tag.

## 2026-11-18 — 2.7 step 3's portal reading: *Workflows* opened after the apply

*The user, in `test-experimentation`'s portal page after 18:50 UTC; Claude, the orchestrating session,
read the stack, the domains and the trail through `awsds-infra-sandbox-1`. Reads only. Times are UTC.*

- **[user] The reading**, reported as *"Workflows abriu"*: the tool opened in `test-experimentation` after
  the apply, where Stage 18's `deployment` project had answered *"Spaces are not enabled in this project
  profile"*.
- **[Claude] What it settles**: `test-experimentation`'s `Tooling` stack `DataZone-Env-bi356s1sacz0cw` is
  `CREATE_COMPLETE` and was never updated, so its deployed `enableSpaces` is still `true` and its domain
  `d-lfgbdrjncmsu` stands. The profile's locked `false` alone did not close the tool, so the tool does not
  read the profile's override, unlike the Generative AI menu (Stage 17 7.2). Whether it counts the
  blueprint's domain is read after step 4's *Update project*, which deploys `enableSpaces` `false` into the
  environment, and on step 5's throwaway project, born under the new profile.
- **[Claude] What step 4 meets**: each `Tooling` domain holds one user profile, `28f1b390-…`, named by the
  identity that created the three blueprint environments, created 2026-08-23 (`d-p6gthxc82ckg`), 2026-10-15
  (`d-lfgbdrjncmsu`) and 2026-11-14 (`d-spi9kgo6x5b4`); the blueprint domains hold none; Sandbox holds no
  space and no app.
- **[Claude] The trail**, at 19:07: no `CreateSpace` and no SageMaker call in Sandbox since 18:46 but
  Claude's `ListSpaces` at 18:50. The visit's calls may still be inside CloudTrail's delivery delay, so
  step 1's reading (ii) is read again with step 4's.

## 2026-11-18 — 2.7 step 4: *Update project* on `test-experimentation` keeps its `Tooling` domain

*The user merged pull request #322 and pressed *Update project* in the portal; Claude, the orchestrating
session, read the merge with `gh` and the result through `awsds-infra-data` (Data Governance) and
`awsds-infra-sandbox-1` (Sandbox), permission set `InfrastructureAccess`. Reads only. Times are UTC.*

- **[Claude] The pre-read**: the `Tooling` stack `DataZone-Env-bi356s1sacz0cw` against the profile's 26
  resolved `Tooling` parameters: `enableSpaces` alone differed, `true` deployed and `false` resolved.
- **[user] The acts**, reported as *"Fiz o merge e rodei o update do projeto. Entrando em Spaces -> Create
  space, o formulário lista `test-experimentation-ai-domain` bem como `SageMakerUnifiedStudio...dev`."*
- **[Claude] The merge**: #322 `MERGED` at 19:13:49, squashed into `3dd3863e` on `main`.
- **[Claude] The calls**: `UpdateProject` at 19:14:47 in Data Governance, `projectProfileVersion` `latest`,
  carrying for the `Tooling` environment its ten editable parameters, `enableSpaces` not among them. The
  provisioning role's `UpdateStack` on the `Tooling` stack at 19:15:16, 57 parameters, whose values CloudTrail
  does not record. The stack's events: `UPDATE_IN_PROGRESS` *"User Initiated"* 19:15:16, *"Transformation
  succeeded"* 19:15:20, `UPDATE_COMPLETE_CLEANUP_IN_PROGRESS` 19:15:28, `UPDATE_COMPLETE` 19:15:29, and no
  resource event. Three more `UpdateStack` calls, at 19:16:15 twice and at 19:17:17, answered *"No updates
  are to be performed."* The environment's deployment `bed3kc57…` read `UPDATE` `SUCCESSFUL` at 19:15:48,
  the blueprint's environment `61sozk11eycnm8` the same at 19:17:28, and the project `lastUpdatedAt` 19:17:54.
- **[Claude] The result**: the stack still deploys `enableSpaces` `true`; the domain `d-lfgbdrjncmsu` and its
  user profile stand; *Create space* offers both domains. The environment stores `enableSpaces` in its own
  `userParameters` as `defaultValue` `"true"`, `isEditable` false, the value resolved at its creation on
  2026-10-15, before the profile overrode it, and the update re-deployed that copy. `SUP-380` records it,
  and Lesson 63 gains the reading.
- **[Claude] Step 1's reading (ii)**: at the user's two visits, 19:06:53 to 19:07:25 and 19:34:37 to
  19:34:53, the portal called `DescribeSpace` and `CreatePresignedDomainUrl` for `default-<user id>` in the
  `Tooling` domain alone, each `ResourceNotFound`, through the project role. It made no call on the
  blueprint's domain and no `CreateSpace`. With both domains, the portal's default space is the `Tooling`
  domain's.
- **[Claude] What follows**: step 4's two exits do not arise, and step 6 would retire nothing. The living
  projects' second domain is the user's decision. Step 5's throwaway project, born with `enableSpaces`
  `false`, reads what the application projects will meet: *Workflows* and the portal's default space with
  the blueprint's domain alone. The user offered a Chrome session for the portal; the readings needed none.

## 2026-11-18 — 2.7 step 5: `throwaway-6d`, a project born with the blueprint's domain alone

*The user, in the portal; Claude, the orchestrating session, read the result as the infrastructure user,
permission set `InfrastructureAccess`, through `awsds-infra-data` (Data Governance) and
`awsds-infra-sandbox-1` (Sandbox), from 21:52 UTC. Reads only. Times are UTC.*

- **[user] The acts**, reported as *"Notei que a tela de criação de projeto tem parâmetros opcionais para
  definir `SageMakerAIDomain`. Eu não preenchi. Criei o projeto `throwaway-6d`. Na aba `Code Spaces`, o
  formulário de criação do space deixou de oferecer um campo de `domain`. [...] Criei um space de teste
  para você tentar ver via AWS CLI em qual domain ela se encontra. [...] tento no `test-experimentation`
  quanto no projeto novo `throwaway-6d`, na tela de workflows eu não vejo nenhuma configuração para
  parametrizar o domain."* The user offered a Chrome session; the readings needed none.
- **[Claude] The project and its environments**: `throwaway-6d` (`b94v2p77d11oy8`), created at 21:43:54 from
  `experimentation` by the user's identity, overall deployment `SUCCESSFUL` at 21:46:29. `Tooling`
  (`cc1e2f06mdfcpc`) created at 21:43:57, its stack `DataZone-Env-cc1e2f06mdfcpc` at 21:44:09, `ACTIVE` at
  21:45:12. `SageMakerAIDomain` (`4un4zz4uj62nww`, configuration `ffd41bb5-…`) created at 21:45:29, its
  stack at 21:45:40, `CreateDomain` at 21:45:46 by `awsds-sandbox-smus-provisioning` through DataZone,
  `ACTIVE` at 21:46:12. The blueprint's environment starts once `Tooling`'s is `ACTIVE`.
- **[Claude] `Tooling` exports no domain**: its `userParameters` hold `enableSpaces` `false`, `isEditable`
  false, from birth; its stack's 65 parameters carry `enableSpaces` `false`; its 13 resources hold no
  `AWS::SageMaker::Domain`, Stage 18's Staging shape (`SUP-160`), and its provisioned resources no
  `sageMakerDomainId`.
- **[Claude] The blueprint deploys without it**: its stack's 30 parameters equal `test-experimentation`'s
  (`DataZone-Env-61sozk11eycnm8`, step 2) but for the project's ids, its security group, its role, its
  `shared` prefix and an empty `domainName`, so the blueprint takes the role, the group, the subnets, the
  key and the bucket from `Tooling`, never a domain. The domain `d-tzzj1mqagk9d`, `InService`, equals
  `d-jaid1tvg20jv` field by field once the ids are set aside: `IAM`, `VpcOnly`, the house image version 11,
  Docker `ENABLED`, no EFS, the `shared` mount at the project's prefix, the tag `ProjectS3Path` at the
  bucket's root (`SUP-379`).
- **[Claude] The creation form's parameters**: the `SageMakerAIDomain` element offers five editable ones,
  `domainName`, the two idle timeouts (60), `hiddenInstanceTypes` and `hiddenSageMakerImageVersionAliases`
  (empty), and the portal sent the two timeouts. With `domainName` empty the domain is named
  `SageMakerUnifiedStudio-b94v2p77d11oy8-4un4zz4uj62nww-dev`, the `Tooling` domains' pattern. The tag
  `AmazonDataZoneBlueprint` tells the two kinds apart: `SageMakerAIDomain` on this one, `Tooling` on
  `d-lfgbdrjncmsu`.
- **[Claude] The deployer's refused `ListTags`**: at 21:45:58, 12 s after `CreateDomain`,
  `awsds-sandbox-smus-provisioning` through DataZone was refused `sagemaker:ListTags` on the new domain,
  *"no identity-based policy allows the sagemaker:ListTags action"*. The same refusal stands at 18:16:36,
  18:20:53 and 18:24:08 on step 2's three domains. `SageMakerStudioProjectProvisioningRolePolicy` v86, the
  role's only policy, carries no `sagemaker:ListTags`, and each environment went `ACTIVE`. `SUP-381`
  records it.
- **[Claude] Code spaces**: the user's space `test` is in `d-tzzj1mqagk9d`, the project's only domain, so
  *Create space* shows no selector. The calls, by the project role from the browser: five
  `DescribeUserProfile` refused from 21:46:44 to 21:46:58 on the user's profile in that domain, which did
  not exist yet; `CreateSpace` at 21:47:31 (JupyterLab, the house image version 11, `ml.t3.medium`, EBS 16,
  idle 60, `spaceManagedResources` `ENABLED`, the `shared` mount at the project's prefix, remote access
  `DISABLED`, `Private`); in the same second `CreateUserProfile` for the user, invoked by
  `sagemaker.amazonaws.com`, and at 21:47:35 `CreateApp`, invoked the same way. Each carries the project's
  tags, `AmazonDataZoneBlueprint` `SageMakerAIDomain` and `ProjectS3Path` at the root. At 21:48:05 the same
  role's `DescribeUserProfile` on the same ARN answered: the ML policy v48 allows it only where the
  profile's `AmazonDataZoneProject` tag equals the role's, and an absent profile has no tag (Lesson 80 gains
  the reading). `test-experimentation`'s role met the same five refusals from 21:49:12 to 21:49:25 on
  `d-jaid1tvg20jv`, where the user holds no profile: *Create space* probing the blueprint's domain.
- **[Claude] The portal's default space**: `CreatePresignedDomainUrl` for `default-<user id>` in
  `d-tzzj1mqagk9d` at 21:48:13, 21:48:26 and 21:48:36, each `ResourceNotFound`, and no `CreateSpace` for
  it. With one domain, the portal looks for its default space in the blueprint's.
- **[Claude] Workflows opened**: `throwaway-6d`'s role called `ListWorkflows` and `ListWorkflowRuns` from
  21:48:11 to 21:48:58, each answered, and was refused `GetWorkflow` on nine other workflows in the account;
  `test-experimentation`'s role read its own `houseprice_etl` at 21:49:42 and was refused eight others, each
  role reading its own project's alone. Stage 18's *"Spaces are not enabled in this project profile"* did
  not recur: the tool opens on a `Tooling` that holds `enableSpaces` `false` when the blueprint's domain is
  beside it (`SUP-160` gains the reading). It has no domain field, since a workflow runs on MWAA Serverless
  with the project role and in no space.
- **[Claude] The app**: `CreateApp` at 21:47:35, `Pending` at 21:56:30, the container's first log line at
  21:56:50, `PostStartup` at 21:59:28 timing out on the domain's feature flags (*"Failed to fetch domain
  page: <urlopen error timed out>"* on `dzd-d8yrvx1ko7im6o.sagemaker.us-west-2.on.aws`) with the hub and
  `sandbox/egress` down, `InService` at 22:01:11. `make status`, ending at 21:58:36, read every slice down
  and 0.0000 USD/h; the app bills 0.050 USD/h outside it (`docs/PRICING.md`), which `US-10` sees.
- **[Claude] What it settles**: a project created under the profile works as the application projects will.
  It holds one domain, the blueprint's; its first space creates the user's profile; the portal's default
  space and *Workflows* find what they need. Step 5's portal half is done. Next the user deletes the space
  `test`, then the project, and Claude reads the deletion's residues (`EXC-10`'s groups, the projects
  bucket's prefix).

## 2026-11-18 — `make status` reads the Studio apps

*Claude, the orchestrating session, on the user's request in this session's chat: *"Altere o `make status`
para listar os apps, com uma estimativa do que é cobrado pelo app. (Me refiro ao code space que está em
execução no momento)"*. Reads only, through the five infrastructure profiles. Times are UTC.*

- **[Claude] The change**: `scripts/slices.py status` calls `list-apps` in every account it covers and
  prints each app whose status bills (`Pending`, `InService`, `Deleting`) with its instance type, its rate
  from `docs/PRICING.md` 3 and 8, and its spend since its creation, and adds the rate to the burn. A pair
  with no measured row prints *"rate unmeasured"* and makes the total a floor; an account it cannot read is
  `UNREADABLE`, as a slice is.
- **[Claude] The reading**, the run started at 22:26:06: *"studio/sandbox/test UP JupyterLab ml.t3.medium
  0.0500 USD/h, about 0.03 USD so far since 2026-11-18 21:47 UTC, domain d-tzzj1mqagk9d"*, *"no Studio app
  billing in data-governance, identity, production, staging"*, and *"estimated burn: USD 0.0500/h"*, where
  the run that ended at 21:58:36 read 0.0000.

## 2026-11-18 — 2.7 step 5 closed: `throwaway-6d` deleted, its residues read

*The user deleted the space and the project in the portal. Claude, the orchestrating session, read the
deletion and what it left, reads only, through `awsds-infra-sandbox-1` and `awsds-infra-data`. Times are
UTC.*

- **[user] The acts**: *"Apaguei o espaço test e o projeto throwaway-6d"*.
- **[Claude] The user's calls**: in Sandbox, `DeleteApp` on the space `test`'s JupyterLab app at 22:56:29
  and `DeleteSpace` at 22:56:34, by the project role from the browser; in Data Governance, `DeleteProject`
  at 22:57:05 with `skipDeletionCheck` `true`, by `awsds-data-studio-domain-execution` from the browser.
- **[Claude] The deletion's order**: the provisioning role, session `AmazonDataZoneEnvironmentDeployer-*`,
  its calls marked `datazone.amazonaws.com`, called `DeleteStack` on the blueprint's
  `DataZone-Env-4un4zz4uj62nww` at 22:58:34, then `DeleteUserProfile` (the profile the space's creation
  made) and `DeleteDomain` on `d-tzzj1mqagk9d`, both at 22:58:37; the stack deleted its one resource,
  `AWS::SageMaker::Domain`, from 22:58:36 to 22:58:48. The project role deleted its own Access Grants
  location at 22:59:30. `DeleteStack` on the `Tooling`'s `DataZone-Env-cc1e2f06mdfcpc` followed at
  22:59:45: twelve of its thirteen resources deleted by 23:00:12, `ToolingCloudWatchLogGroup`
  `DELETE_SKIPPED`. `get-project` answered *"Project not found"* at 23:05:07.
- **[Claude] What is gone**: the domain, its space and its user profile. No
  `security-group-for-*-nfs-` group of the domain is left, the six living domains keeping theirs, and the
  account holds no EFS file system, a Unified Studio domain having none (no `HomeEfsFileSystemId`). The
  project role and both Bedrock roles answer `NoSuchEntity`; the two Athena workgroups, the Glue
  connections, the schedule group and the Lake Formation registration of `dev/` are gone; `list-permissions`
  returns 42 permissions in the account, none naming the project.
- **[Claude] What stays** (`SUP-165` gains the reading): the log group `datazone-b94v2p77d11oy8-dev`, 731
  days and 0 bytes (`SUP-174`); the domain's three streams in `/aws/sagemaker/studio`, which never expires
  (`EXC-10`); the prefix `dzd-d8yrvx1ko7im6o/b94v2p77d11oy8/` in `awsds-sandbox-smus-projects`, five current
  objects and 87,233 bytes written at the project's creation (the `dev/` and `shared/` markers,
  `shared/.libs.json`, `README.md` and `getting_started.ipynb`), which the bucket's lifecycle, expiring
  noncurrent versions alone, never removes; and the domain's `IAM` user profile of the deleted project role,
  `ACTIVATED`.
- **[Claude] The creation's one refusal**, read in the same trail: the project role's first
  `CreateAccessGrantsLocation`, at 21:45:04, was refused `AccessDenied`, and its retry at 21:45:08 answered.
- **[Claude] The burn**: `./scripts/slices.py status --env sandbox`, ending at 23:07:30, read every slice
  down, *"no Studio app billing in sandbox"* and *"estimated burn: USD 0.0000/h"*.
- **[Claude] What it settles**: step 5 is done. The three application projects follow, `app-dbt-dev`,
  `app-ml-dev` and `app-genai-dev`, created by the user from `experimentation` with their contributors.

## 2026-11-18 — 2.7: the living projects keep both domains, and step 7's texts and `US-13`

*The user's decision in this session's chat. Claude, the orchestrating session, wrote the records and
step 7 with no AWS write, reading as `awsds-infra-data` and `awsds-infra-sandbox-1`. Times are UTC.*

- **[user] The decision**, on the waiting list's row for the living projects' second domain: *"(A)"*.
  Both domains stay in `eighth-experimentation`, `test-experimentation` and `app-etl-dev`; a member
  creates a space in the blueprint's domain by choice in *Create space*, and the portal's default space
  stays the `Tooling` domain's.
- **[Claude] The readings step 7 rests on**: `experimentation`'s `SageMakerAIDomain` configuration pins
  `awsds-sandbox-dev-env` version 11 in `customImagesJupyterLab`, `customImagesCodeEditor` and both
  `defaultImageVersionArn*`, all locked; the three blueprint domains name version 11 on both app types;
  the three `Tooling` domains carry the entry with no `ImageVersionNumber`; the image holds one version,
  11, `CREATED`. Every domain carries the tag `AmazonDataZoneBlueprint`, `SageMakerAIDomain` or
  `Tooling`, beside `AmazonDataZoneProject`, the project's id. `list-projects` returns no profile id;
  `get-project` does.
- **[Claude] The records**: `AWS_STATE.md`'s `INV-23`, a project born of `experimentation` holding the
  blueprint's domain at the profile's pin, alone since 2026-11-18, and `EXC-26`, the three living
  projects' `Tooling` domains; the waiting list's decision row removed.
- **[Claude] `US-13`** in `./aws/studio.py`: the profile's pin against the newest `CREATED` version, each
  `ACTIVE` project born of `experimentation` against the blueprint domains, and each blueprint domain's
  `ImageVersionNumber` against the pin, the domains selected by their tag; a `Tooling` domain is a note in
  `EXC-26`'s projects and a failure in any other. Fifteen synthetic cases gave the expected verdicts. The
  run of `awsds-infra-data` and `awsds-infra-sandbox-1` ending at 23:40:45 read 5 `pass` and 3 notes,
  among them *"3 ACTIVE, each holding a SageMakerAIDomain domain: app-etl-dev, eighth-experimentation,
  test-experimentation"*, and *"all checks passed"*.
- **[Claude] Step 7's texts**: `dev-env.md` §O, §B (steps 5 to 7: the pin, *Update project*, `US-13`),
  §C6 as the `Tooling` domains' route and §V; `docs/SMUS.md` §Custom images; `remote-ide.md` §V, the
  space's domain read from `list-spaces`; `terraform-live/README.md`'s `sandbox/dev-env/` paragraph; and
  `aws/INDEX.md`'s question row. `release/versions.py`'s header is a copy of GitLab's `awsds/dev-env`
  (`gitlab/README.md`), so its change waits on a merge request there, in a GitLab sitting (the waiting
  list).

## 2026-11-19 — Decision 6's apply re-planned for the combined Sandbox sitting

*Claude, the session preparing 6d's half of the combined Sandbox sitting for the orchestrating session, as
the infrastructure user with `InfrastructureAccess` (`awsds-infra-prod`). Reads and plans only, from the
branch `claude/stage-06d-sandbox-preflight-b17f66` on `origin/main` `0d5b573b`, with nothing up and no AWS
write. Times are UTC.*

- **[Claude] `production/networking/` planned**, 15:04:43 to 15:05:04: `Plan: 0 to add, 1 to change, 0 to
  destroy.`, the one change `aws_ssm_parameter.proxy_allowlist`, at version 11. Read from the plan's JSON,
  only `sandbox-foundation` changes, from 41 allowed names to 42, the addition
  `dzd-d8yrvx1ko7im6o.sagemaker.us-west-2.on.aws`; the document goes from 1,372 bytes to 1,420.
- **[Claude] How the name reaches Squid**: the apply writes the parameter and needs no host. The association
  `awsds-prod-proxy-reconfigure` runs `/usr/local/sbin/awsds-render-squid` at :00 and :30
  (`cron(0/30 * * * ? *)`, `apply_only_at_cron_interval`); the script rewrites the drop-in only when the
  rendering differs, checks it with `squid -k parse`, restores the old file on a failure and reloads with
  `squid -k reconfigure`. A host start renders nothing (`SUP-071`), so after `make hub-up` and the apply the
  name arrives at the next :00 or :30, or at once by `aws ssm start-associations-once`, a write.
- **[Claude] The association while the host is stopped**, read 15:49:57: the eight executions from 12:01:18
  to 15:30:41 each read `Success` with `ResourceCountByStatus` `{}`, association version 2, and
  `awsds-prod-proxy` reads `stopped`. A `Success` row says nothing about a render; `PX-3` on the host does
  (`SUP-071` gains the reading).
- **[Claude] `production/proxy/` planned, and kept out of this sitting**, 15:09:52 to 15:10:11: `Plan: 1 to
  add, 2 to change, 1 to destroy.` `aws_instance.this` is replaced, forced by `ami` (sensitive in the plan),
  by `associate_public_ip_address` `false -> true`, which any plan taken with the host stopped shows, and by
  `user_data`, whose one difference is the comment 6g decision 1 rewrote. In place: the `InstanceId`
  dimension of `awsds-prod-proxy-status-check` and the record `proxy.awsds.internal`, today
  `10.31.160.140`. Stage 12 2.2's alarm action is not in the code, so this plan does not carry it. A
  replaced host renders the parameter at its first boot, so this apply would deliver the name as well; the
  name does not need it, and it changes the proxy's address mid-sitting.
- **[Claude] The name in `/awsds/prod/proxy`**, the baseline the sitting's reading compares against, read
  15:06:33: 60 lines. 15 read `200 TCP_TUNNEL`, from the tunnel's `10.90.0.2` on 2026-09-07 and 2026-09-09;
  45 read `403 TCP_DENIED`, from 45 Sandbox addresses since 2026-09-11, one per app start, the last at
  22:15:55 on 2026-11-15 from `10.20.41.98`.
- **[Claude] `DN-3`**, `./aws/dns-allowlist.py --from-api awsds-infra-prod` at 15:33:03: `fail`,
  *"sandbox-foundation: only in code ['dzd-d8yrvx1ko7im6o.sagemaker.us-west-2.on.aws'], only deployed -"*,
  the reading expected until the apply; `DN-1` (41 names, each with an address), `DN-2` and `DN-4` pass.

## 2026-11-19 — The `datazone` notebook quotas raised without a request

*Claude, the same session and identity (`awsds-infra-sandbox-1`, `awsds-infra-staging`,
`awsds-infra-prod`). Reads only. Times are UTC.*

- **[Claude] The quotas 4.7 depends on**, read 15:37:10 to 15:37:21 and again at 15:45:24, the same in
  Sandbox, Staging and Production:

  | Quota | Applied | AWS default |
  |---|---|---|
  | `L-85C9EC5A`, *The maximum number of concurrent notebook runs per account.* | 15 | 15 |
  | `L-F63F402C`, *SageMaker Unified Studio Querybooks running on sc.t3.medium instances* | 10 | 5 |
  | `L-B3401D17`, *SageMaker Unified Studio Querybook Runs running on sc.t3.medium instances* | 5 | 5 |

  The last readings at 0: all three in Sandbox on 2026-10-17, the first two in Sandbox and Staging on
  2026-10-21 (`SUP-182`).
- **[Claude] No request raised them**: `list-requested-service-quota-change-history` for `datazone` holds
  the three requests of 2026-09-13 in Sandbox, each `CASE_CLOSED` on 2026-09-24, and nothing in Staging or
  Production.
- **[Claude] The family moved with them**, 15:46:32 to 15:47:12: of the 81 `sc.*` quotas of the `datazone`
  code with a default above zero, none reads 0 in any of the three accounts, against 79 at 0 in Sandbox on
  2026-09-12; 36 read above their default, `L-B890B049` (*Compute environments running on sc.t3.large
  instances*) at 20 against 5 among them.
- **[Claude] What it changes**: decision 17 (a) put the quota after the control, and the quota arrived
  first, by AWS's hand, so the order on the waiting list is no longer the user's to give, and 4.7's
  negative can run in any Sandbox sitting. Nothing measured stops a project role's run on
  `PUBLIC_INTERNET_ONLY` now: in Sandbox no statement names the action (read 2026-11-18), and in Staging and
  Production `datazone:StartNotebookRun` is named only by `DenyAPersonWritingNotebooks`, a person's session
  alone, the deny for every session of the project role that decision 17 took on 2026-11-17 being
  unwritten. `TM-34`'s revision trigger fired. The querybook has capacity in all three accounts, so its
  optional request is moot.

## 2026-11-19 — 5.1's threshold and 6.1 (viii)'s JupyterLab half, read from retained logs

*Claude, the same session and identity (`awsds-infra-sandbox-1`, `awsds-infra-identity`,
`awsds-infra-prod`, `awsds-infra-data`). Reads only. Times are UTC.*

- **[Claude] 5.1, the idle threshold.** `test-experimentation`'s and `eighth-experimentation`'s `Tooling`
  domains carry `IdleTimeoutInMinutes` 60, `MinIdleTimeoutInMinutes` 60 and `MaxIdleTimeoutInMinutes` 120
  for JupyterLab and the Code Editor, in the user and the space defaults (read 15:52:40). In each default
  space's JupyterLab stream of `/aws/sagemaker/studio`, read 15:51 to 15:52, against the
  `DeleteApp` of `AWSServiceRoleForAmazonSageMakerNotebooks`:
  - in `test-experimentation`'s, the last terminal opened at 22:58:13 on 2026-10-20 and the app was deleted
    at 23:58:21, 60 min 08 s later; the server logged nothing after 23:21:04;
  - in `eighth-experimentation`'s, the app started at 23:04:38 on 2026-10-25 and was deleted at 00:04:56,
    60 min 18 s later, with a portal tab open the whole hour: 29 rounds of
    `Saving file at /.aws/sso/idc_access_token.json` and three other `/.aws/` files, the server's last
    line at 00:03:10. Those saves are not activity to the idle monitor;
  - two other deletions came 64 min 56 s and 80 min 34 s after the last activity the pattern matched,
    consistent with activity it does not match.

  The threshold is 60 minutes, met within 8 to 18 seconds. 5.1 is answered.
- **[Claude] 6.1 (viii), JupyterLab's half**, from the 30 days `awsds-sandbox-vpc-flow-logs` retains, read
  15:14 to 15:15 and again at 15:51: ten app sessions from 2026-10-25 to 2026-11-15, each found by the
  domain URL's `CONNECT` in `/awsds/prod/proxy` and read for 8 hours from 5 minutes before it, the endpoint
  ENIs named by the 138 `CreateVpcEndpoint` responses since 2026-10-20, 21 services.
  - Nine reached the `datazone`, `sagemaker.api`, `sts`, `athena` and `glue` endpoints, S3 on 443 at
    addresses of `pl-68a54001` (the gateway), and the proxy on 3128. The tenth, `10.20.56.192` on
    2026-10-26, reached the proxy and S3 alone.
  - Four reached `airflow-serverless`; one, `10.20.47.191` on 2026-10-26, `ssm` and `ssmmessages`; three
    reached `VPC-SharedServices` on 443 (`10.30.39.111`, `10.30.6.245`), GitLab's VPC.
  - None reached `ec2`, `ec2messages`, `kms`, `logs`, `secretsmanager`, `sagemaker.runtime`, `studio`,
    `ecr.api`, `ecr.dkr`, `lakeformation` or `s3tables`, each created at every raise since 2026-10-20, nor
    an address of DynamoDB's prefix list. Every flow read `ACCEPT`.
  - Of the list AWS requires for `VpcOnly` ([`docs/SMUS.md`](../SMUS.md)), a JupyterLab space exercised
    `athena`, `datazone`, `glue`, `s3`, `sagemaker.api` and `sts`, and `ssm` and `ssmmessages` once; never
    `ec2`, `ec2messages`, `kms`, `sagemaker.runtime` or `secretsmanager`. `q` has no endpoint here
    (decision 2). The Code Editor's half is read in the sitting.
- **[Claude] The remote IDE's starting point**, `./aws/remote-ide.py` over `awsds-infra-sandbox-1`,
  `awsds-infra-identity` and `awsds-infra-prod`, ending 15:34: all checks passed. `RI-3` pass,
  `SageMakerStudioProjectRoleMachineLearningPolicy` v48 carrying `AllowStartSessionForSpaceRemoteConnection`
  tag-scoped; `RI-4` pass, the six persona sets carrying both Sids on
  `aws:resourcetag/amazondatazoneproject` and `aws:resourcetag/amazondatazoneuser`; `RI-1`, `RI-2` and
  `RI-5` notes: no endpoint, no remote-access space, no `StartSession` in seven days.
- **[Claude] The members 7.6 needs**, read 15:53 to 15:56 as `awsds-infra-data`: `eighth-experimentation`
  holds two Identity Center users, its owner and a contributor, beside its project role and a group;
  `test-experimentation` holds one, its owner, the same user as `eighth-experimentation`'s, beside its
  project role and a group. 7.6's space of another user is the contributor's.

## 2026-11-19 — Decision 17's deny in the targets, written and planned

*Claude, the same session, at the orchestrating session's request on the user's behalf, as the
infrastructure user with `InfrastructureAccess` (`awsds-infra-staging`, `awsds-infra-prod`,
`awsds-infra-data`, `awsds-infra-sandbox-1`). Code and plans only, no plan saved, no apply. Times are UTC.*

- **[Claude] Whether anything legitimate calls the action**: `lookup-events` for `StartNotebookRun` since
  2026-08-21 returned none in Sandbox, Staging, Production and Data Governance (read 16:15:38). No file of
  the repository calls it or names a notebook operator outside the plan's text and `person-session.tf`.
  Decision 17 records that no released workflow runs a notebook (Stage 8 5.6's lint).
- **[Claude] Where it lives**: a policy of its own, `awsds-<env>-notebook-run-deny`, with one statement,
  `DenyTheProjectRoleANotebookRun`, `datazone:StartNotebookRun` on `*` with no condition. It is attached to
  every `project_roles` entry under the D13 boundary's precondition, as `warehouse.tf` attaches its grant.
  `notebook-run.tf` is identical in both slices and joins `scripts/check-copies.py`'s list.
  `person-session.tf` is unchanged: its statement still refuses a person's session, and the new one binds
  the rest. The deployment project's role carried 5 managed policies in Staging and 6 in Production,
  against a quota of 20 (read 16:14:39).
- **[Claude] `staging/studio/` planned**, 16:17:58 to 16:18:25, from this branch on `origin/main`
  `0d5b573b`: `Plan: 2 to add, 0 to change, 0 to destroy.`, `aws_iam_policy.notebook_run`
  (`awsds-staging-notebook-run-deny`) and its attachment to `datazone_usr_role_5ido8bej1zoeq8_d6nu5aphq1e974`.
  No other change is pending in the slice.
- **[Claude] `production/studio/` planned**, 16:22:09 to 16:22:38, from the same tree: `Plan: 2 to add, 0 to change, 0 to
  destroy.`, `aws_iam_policy.notebook_run` (`awsds-prod-notebook-run-deny`) and its attachment to
  `datazone_usr_role_d7qcazihvr3s7k_59niwej9axztow`. No other change is pending in the slice.
- **[Claude] What follows each apply**, not before it (Lesson 50): `aws/orchestration.py`'s
  `PROJECT_ROLE_POLICIES`, which `OR-3` reads, gains the policy, and so does `docs/AWS_STATE.md`'s
  deployment-project row. Each apply is the user's word naming it, after PR #337 merges (Lesson 79),
  Production's in the chat of the session that runs it.

## 2026-11-19 — Decision 17's deny in the targets, applied

*Claude, the orchestrating session, on the user's words in its chat, "Autorizo os dois applies", answering
the question that named `staging/studio/` and `production/studio/`. As the infrastructure user with
`InfrastructureAccess`: `awsds-infra-staging` (account `Staging`) and `awsds-infra-prod` (account
`Production`). From the branch of pull request #338, whose `terraform-live/` and `scripts/` are `main`'s at
`c11a9829`, the merge of #337. The laptop's other sessions were told first. Times are UTC.*

- **[Claude] The plans**, saved, `-input=false`, after `gen-tfvars.py`, `gen-backend-hcl.py` and `init`:
  - `staging/studio/`, 16:55:42 to 16:56:03: `Plan: 2 to add, 0 to change, 0 to destroy.`,
    `aws_iam_policy.notebook_run` (`awsds-staging-notebook-run-deny`) and its attachment to
    `datazone_usr_role_5ido8bej1zoeq8_d6nu5aphq1e974`;
  - `production/studio/`, 16:56:03 to 16:56:28: the same shape, `awsds-prod-notebook-run-deny` and its
    attachment to `datazone_usr_role_d7qcazihvr3s7k_59niwej9axztow`.

  Each plan's document is one statement, `DenyTheProjectRoleANotebookRun`, `datazone:StartNotebookRun` on
  `*`. The resources, names and roles are those the stage's session planned at 16:17 and 16:22.
- **[Claude⚡] The applies** of the saved plans:
  - `staging/studio/`, 16:56:48 to 16:57:01: *"Apply complete! Resources: 2 added, 0 changed, 0
    destroyed."*;
  - `production/studio/`, 16:57:10 to 16:57:25: the same.
- **[Claude] The re-plans**: `staging/studio/` 16:57:44 to 16:58:04 and `production/studio/` 16:58:09 to
  16:58:29, each *"No changes. Your infrastructure matches the configuration."*. The deployment project's
  role now carries 6 managed policies in Staging and 7 in Production, against a quota of 20.
- **[Claude] The simulation** (`simulate-principal-policy` as each deployment project's role):
  - with no context, at 16:58:07 and 16:58:31: `explicitDeny`, `AllowedByOrganizations` `false` and no
    matched statement. That is the Control Tower Region ceiling (`SUP-008`), and the same result with
    `aws:PrincipalArn` alone in the context, at 16:59:11 and 16:59:13, rules out the `Workloads` SCP's
    `DenyDataZoneEntirely` carve-out as its source;
  - with `aws:RequestedRegion=us-west-2` in the context, at 16:59:47 in Staging and 16:59:49 in Production:
    `datazone:StartNotebookRun` `explicitDeny`, matched by `awsds-<env>-notebook-run-deny`, with
    `AllowedByOrganizations` and the boundary `true`; and `datazone:GetDomain`, the control, `allowed`,
    matched by `SageMakerStudioProjectRoleMachineLearningPolicy`.
- **[Claude] `./aws/orchestration.py`**, 17:01:48 to 17:04:12, its `PROJECT_ROLE_POLICIES` given the policy
  in both targets: `OR-3` 10 pass, 0 fail, each line naming the deny; `OR-2`'s 5 failures are `EXC-25`'s.
  The exit 1 is the persona profiles with no session.
- **[Claude] The verdict**: in Staging and Production every session of the deployment project's role,
  a workflow worker's included, is refused a native notebook run, whatever its network. `TM-34`'s targets
  half holds by an applied control; Sandbox's waits on 4.7, as decision 17 (a) stands or decision 17 (b)'s
  deny first, the user's.

## 2026-11-19 — 4.7's order: the negative on the combined sitting's day 1

*Claude, the orchestrating session, recording the user's answer in its chat at 17:08 UTC. No AWS call.*

- **[user] The answer**: *"Negativo no dia 1"*, to the question whether 4.7 runs with `L-85C9EC5A` already
  above zero, as decision 17 (a) stands, or decision 17 (b)'s Sandbox deny is written first.
- **[Claude] What it sets**: 4.7's runs, a background run, a schedule and a *Notebook Operator* workflow in
  `eighth-experimentation`, and the `PUBLIC_INTERNET_ONLY` negative run on
  [`promotion.md`](../plan/runbooks/promotion.md) §N.9's day 1, with no deny in Sandbox before them. A
  refusal, or a run inside the VPC whose cell fails, leaves the domain's VPC as the control; a cell that
  prints an address, with no interface in the VPC, brings decision 17 (b)'s deny to Sandbox.
- **[Claude] The records**: decision 17, step 4.7, the block's item 2 and the `Status` row in the stage
  file; `TM-34`; §N.9.1 and §N.9.3 step 7; the waiting list, whose row for 4.7's order is removed.

## 2026-11-20 — Decision 6's apply moved before the day, and 2.7 step 7's header proposed

*Claude, in the session that regrouped the Sandbox days (Stage 8's log, this day), with nothing up. A plan
as the infrastructure user with `InfrastructureAccess`, through `awsds-infra-prod` (account Production),
from `origin/main` `30855d92`'s tree; no AWS write. Times are UTC.*

- **[Claude] `production/networking/` planned**, 17:07:16 to 17:07:37: *"Plan: 0 to add, 1 to change, 0 to
  destroy."*, `aws_ssm_parameter.proxy_allowlist` updated in place, its version 11 to *(known after
  apply)*: 2026-11-19's re-plan unchanged.
- **[Claude] The apply moved out of day 1**: it writes a parameter and needs no host, so it runs with nothing
  up on the user's word naming it (`promotion.md` §N.6 item 3, §N.9.1). Day 1's step 2 becomes its re-plan,
  `No changes`, and `PX-3` on the host reads the render as before (`SUP-071`).
- **[Claude] 2.7 step 7's header proposed** in this repository's copy,
  `gitlab/awsds/dev-env/release/versions.py`: `register` says a blueprint domain offers the version its
  project profile pins, which reaches a project when the pin moves in `data-governance/governance/` and the
  owner presses *Update project*; `retire` that a blueprint domain names its pinned version. The copy is
  GitLab's, so the text is a proposal until a merge request on `awsds/dev-env` lands it and
  `./scripts/gitlab-mirror.py` reads the copy unchanged, in R1 (`promotion.md` §N.11.1 step 3).

## 2026-11-20 — Decision 6 applied with nothing up

*Claude, in the same session, on the user's "Autorizo o apply" answering a question that named the apply of
`production/networking/` in Production (decision 6). As the infrastructure user with
`InfrastructureAccess`, through `awsds-infra-prod` (account Production), from this session's worktree,
whose `production/networking/` equals `origin/main` `30855d92`'s (`git diff` empty). Times are UTC.*

- **[Claude] Before the write**: no other Claude session on the laptop; `make status` read 0.0000 USD/h, with
  `production/vpn`, `production/proxy` and `production/tooling` stopped.
- **[Claude] The plan**, saved as `$HOME/tmp/networking-6d.tfplan`: *"Plan: 0 to add, 1 to change, 0 to
  destroy."*, `aws_ssm_parameter.proxy_allowlist` alone, its value `(sensitive value)`. The planned value,
  read with `terraform show -json` against `ssm get-parameter` (version 11, `String`, equal to the plan's
  before): `sandbox-foundation.allow` 41 to 42, `dzd-d8yrvx1ko7im6o.sagemaker.us-west-2.on.aws` added,
  nothing removed, the other four planes unchanged.
- **[Claude⚡] The apply**, 19:21:14 to 19:21:26: *"aws_ssm_parameter.proxy_allowlist: Modifications
  complete after 2s"*, *"Apply complete! Resources: 0 added, 1 changed, 0 destroyed."*
- **[Claude] The readings after**: the re-plan *"No changes. Your infrastructure matches the
  configuration."* (`-detailed-exitcode` 0); the parameter at version 12, modified 19:21:23,
  `sandbox-foundation` at 42 entries with the name and the other four planes at 0;
  `./aws/dns-allowlist.py --from-api awsds-infra-prod` *"the committed planes equal the deployed parameter
  5 planes, entry for entry"* on `DN-3`, with `DN-1`, `DN-2` and `DN-4` passing.
- **[Claude] What is left of decision 6**: the host keeps its render of version 11, 41 entries, until the
  association's first run after `make hub-up`, because the user data renders at first boot only and the
  association runs at :00 and :30 (`apply_only_at_cron_interval`, `production/proxy/main.tf`). `PX-3` on
  the host and step 6's proxy-log reading stay on `promotion.md` §N.9's day 1, whose step 2 is now the
  re-plan.
- **[Claude] The records**: the block's items 2 and 4, step 2 and decision 6 in the stage file, and its
  `Status` row; `docs/NETWORK.md`'s table and paragraph; `docs/AWS_STATE.md` §C's row, from `DN-3` to
  `PX-3`; `promotion.md` §N.6 item 3, §N.9.1 and §N.9.3 step 2; the waiting list's Sandbox row; Current
  position.

## 2026-11-20 — Day 1's pre-flight with nothing up

*Claude, in the session that applied 6d decision 6 and Stage 17 decision 7 the same day, on the user's request to prepare every pending sitting before raising anything and to minimise the plan's running time (*"otimize o plano e faça todas as preparações necessárias para que o tempo necessário para executar o plano seja minimizado"*). As the infrastructure user with `InfrastructureAccess`, read-only, through `awsds-infra-sandbox-1` (account Sandbox Account 1) and the
other `awsds-infra-*` profiles the instruments name. Times are UTC.*

- **[Claude] 4.7's negative, simulated** as `eighth-experimentation`'s project role, `aws:RequestedRegion`
  in the context. At 20:12:03, with the domain's ARN in the Data Governance account as the resource,
  `datazone:StartNotebookRun`, `ListNotebooks` and `GetNotebook` read `implicitDeny` naming no statement and
  carrying no organization or boundary detail; the same with the ARN rewritten to Sandbox's account. At
  20:19:08, with no resource named, the three and `CreateNotebook` read `allowed`, the organization and the
  boundary `true`, through `SageMakerStudioProjectRoleMachineLearningPolicy` v48, whose
  `DataZoneUserPermissions` grants `datazone:*Notebook*`. The first shape is `SUP-008`'s for an action with
  no resource type, appended there. As the Data Scientist's permission-set role the four read
  `implicitDeny`, the organization `true`; as `InfrastructureAccess`, `allowed` through
  `AdministratorAccess`. The negative from the space runs as written, and a refusal of it is DataZone's.
- **[Claude] The laptop's client** for 7.5 to 7.7: VS Code 1.146.0 in `/Applications`, its
  `CFBundleExecutable` `Code`; no `$HOME/Applications/vscode-1.119.1`; neither Remote - SSH nor AWS Toolkit
  under `~/.vscode/extensions`; no `proxy-on` or `proxy-off` in `~/.zshrc`. The block's step 9 named
  `Contents/MacOS/Electron` and now reads the executable from the bundle; the client and `proxy-on` are the
  user's before the day (`promotion.md` §N.12.4).
- **[Claude] The instruments**, 20:00 to 20:14: `studio`, `remote-ide`, `warehouse`, `catalog`, `cicd`,
  `deploytargets`, `orchestration`, `devenv`, `egress`, `vpn`, `datalake` and `sandbox-orchestration`, every
  check as expected with everything down. `OR-2`'s five fails are `EXC-25`'s; `DE-2` fails while
  `sandbox/egress/` is down; each script's failed calls are the persona profiles', whose session holds no
  sign-in (*"Token for awsds-devenv does not exist"*).
- **[Claude] The commands**: the 134 distinct `aws <service> <command>` that `promotion.md` and the stage
  files of 5b, 6d, 6e, 6h, 17, 19, 20 and 21 name, each run with `--generate-cli-skeleton` under bash, none
  answering *"Found invalid choice"* in `aws-cli/2.37.12`; `aws datazone not-a-real-command`, the negative
  control, did. A first run under zsh read every command invalid, `aws $c` passing one word (Lesson 84).
- **[Claude] The records**: `promotion.md` §N.12 and §N.9.3; the block's steps 7 and 9; the `Status` row;
  the waiting list; `SUP-008`.
- **[Claude] The push** of this preparation's branch, `claude/plano-estagios-execucao-5f64d8-n9-day1`, was
  refused by the app's classifier, *Sensitive Information Leakage*, at its first `git push` to the public
  repository. Every identifier the diff adds is already on `main`, and no account id or e-mail address is
  in it (the pre-commit hook). The push waits on the user's word naming it.
- **[Claude] The push**, on the user's *"Autorizo push e PR"* in this chat, ran at 01:15 UTC on
  2026-11-21, and [pull request #345](https://github.com/felipenoris/AWS-DataScience/pull/345) opened
  against `main`.

## 2026-11-21 — Day 1: decision 6's render and reading, the spaces, and 4.7's runs

*Claude, in the session running `promotion.md` §N.9's day 1 on the user's *"Começar agora"*, and the two
writes on the user's *"Autorizo os dois"* answering a question that named `start-associations-once` and
`./aws/proxy.py --on-host`. As the infrastructure user with `InfrastructureAccess`, through
`awsds-infra-prod` (account Production) and `awsds-infra-sandbox-1` (account Sandbox Account 1), read-only
otherwise. The portal's acts are the user's, as the Data Scientist User and, in its own browser profile,
the Governance Manager User. Times are UTC.*

- **[Claude] Before the raise**: the laptop's other sessions told; `make status` 0.0000 USD/h.
- **[user] The raise**: `make hub-up`, the proxy and VPN hosts running from 03:10:54 and 03:10:57, both
  SSM agents `Online`; then `make up ENV=sandbox GROUPS=mwaa`, its interface endpoints created at 03:12,
  `airflow-serverless` among them. `make status` after: `sandbox/egress` 28 resources, `sandbox/probes` 4,
  0.2090 USD/h, no Studio app.
- **[Claude] Step 2**, the re-plan of `production/networking/` at 03:11 from this worktree, whose slice
  equals `main`'s: *"No changes. Your infrastructure matches the configuration."*, exit 0.
- **[Claude⚡] Step 3, the render**: `start-associations-once` at 03:15:36, the execution at 03:15:39
  `Success` with `{Success=1}`. `./aws/proxy.py --on-host`: `PX-3` *"5 planes, entry for entry - the render
  is current"*, `PX-1` and `PX-2` pass, `PX-4` its note. `./aws/dns-allowlist.py --from-api
  awsds-infra-prod`: `DN-1` to `DN-4` pass.
- **[user] Step 5, the spaces**, each on `awsds-sandbox-dev-env` version 11 in its project's blueprint
  domain, none in a `Tooling` domain (`EXC-26`): in `app-dbt-dev`, `jup`, JupyterLab on `ml.t3.medium`
  (03:28:04, Stage 20's); in `eighth-experimentation-ai-domain`, `jup-ai`, JupyterLab on `ml.t3.medium`
  (03:28:57), and `vscode`, Code Editor on `ml.t3.large` with remote access `ENABLED` (03:29:52); in
  `test-experimentation-ai-domain`, `vscode`, the same (03:30:48); and the Governance Manager's `code` in
  `eighth-experimentation-ai-domain`, the same (03:54:05), its user profile created with it. The first four
  apps read `Pending` at 03:37:19 and `InService` at 03:40:39. Each app's interface attached about 30
  seconds after its `CreateApp`, which maps the addresses: `jup` 10.20.28.126, `jup-ai` 10.20.96.127,
  `eighth-experimentation`'s `vscode` 10.20.127.219, `test-experimentation`'s `vscode` 10.20.64.132, `code`
  10.20.72.18. The two JupyterLab apps alone called `pypi.org`, which agrees with the mapping.
- **[Claude] Step 6, decision 6's reading**, `/awsds/prod/proxy` from the render: `CONNECT
  dzd-d8yrvx1ko7im6o.sagemaker.us-west-2.on.aws:443 200 114993 1936 TCP_TUNNEL` from 10.20.28.126 at
  03:37:47, 10.20.96.127 at 03:38:41, 10.20.64.132 at 03:40:25 and 10.20.127.219 at 03:40:38, and no `403`
  for the name. The window's other Sandbox lines: `pypi.org` `200` from the two JupyterLab apps, and
  `redshift.us-west-2.amazonaws.com` `200` from `jup-ai` and `eighth-experimentation`'s `vscode`. Decision 6
  closes: 3.4's refusals stop.
- **[user; Claude] 4.7, the cell run in the editor** before the three runs: the native notebook
  `d9o0gdrdgyla8g` in `eighth-experimentation`, the block's one cell.
  - `StartNotebookCompute` at 03:32:09 by the portal, a browser's user agent from the laptop's public
    address, as the project role, session `<Identity Center user id>@<Tooling environment id>`. Its request:
    `networkConfig` `VPC_ONLY` with `awsds-sandbox-vpc`, the project's two subnets and its security group,
    `computeConfig` `sc.t3.medium`, the project role as `executionRoleConfig`, the project's prefix and key
    as `storageConfig`; the response `computeId` `ce-91ce9508-…`, `networkAccessType` `VpcOnly`. The
    command is absent from `aws-cli/2.37.12`'s `datazone`.
  - The compute's interface `eni-04f9c150edde720b1`, *"[DO NOT DELETE] ENI managed by DataZone for
    ComputeEnvironment(ce-91ce9508-…)"*, created 03:32:11 (`invokedBy`
    `global.workflows.looseleaf.im.amazonaws.com`) at 10.20.13.163 in `awsds-sandbox-private-usw2-az1`, its
    security group `datazone-avhvbqn37ty7m8-dev`; owned by Sandbox, requested and attached by another
    account.
  - The kernel's calls, as the project role in a session named after the user's id, from 10.20.13.163
    through `vpce-03abb012f13500645` (`datazone`), `Boto3/1.40.61`: `CreateCellRun` 03:33:38, `UpdateCellRun`
    at 03:34:38, 03:35:39 and 03:36:19, `PutCellRunResult` twice at 03:36:20. The DNS Firewall answered
    `checkip.amazonaws.com` `NOERROR` with 7 IPv4 addresses at 03:33:38, and the cell printed
    *"URLError: <urlopen error timed out>"* 2 minutes 42 seconds after it started: 7 addresses at the cell's
    20 seconds each.
  - The flow log, read at 03:40 for 03:30 onward: the interface's flows to the `datazone` and `glue`
    endpoints alone, 443 `ACCEPT`, and none to a public address, read inside the log's aggregation interval.
- **[user; Claude] 4.7's three runs**, launched by the user from 03:45:
  - *Run in background*: `StartNotebookRun` at 03:45:31 by the portal as the project role, the user's
    session, its request `computeConfiguration` `sc.t3.medium` and no `networkConfiguration`; run
    `dcy58is3e94y6o`, trigger `MANUAL`. Its compute's interface `eni-045f5d1ad1f1cffa9` at 10.20.31.63
    (03:45:48), the kernel's `GetNotebookRun`, `BatchGetCell` and `CreateCellRun` from it at 03:49:49 to
    03:49:53 through the `datazone` endpoint, `checkip` resolved at 03:49:52 with 8 addresses; `FAILED` at
    03:53:07, its error *"URLError: <urlopen error timed out>"*, `runTimeoutInMinutes` 60, the default.
  - The schedule: `CreateSchedule` at 03:46:12, then `UpdateSchedule` at 03:46:13, by the portal as the
    project role: EventBridge Scheduler's `to-run-in-background-tytue9` in the group
    `SageMakerUnifiedStudio-avhvbqn37ty7m8-dev`, `at(2026-11-21T00:50:00)` in `America/Sao_Paulo`, a
    flexible window of 5 minutes, the universal target `arn:aws:scheduler:::aws-sdk:datazone:startNotebookRun`
    with the project role and the project's key, no `ActionAfterCompletion`. It fired at 03:54:24:
    `StartNotebookRun` as the project role in a 32-hex session, from an Amazon public address with no
    endpoint, its request `scheduleIdentifier` `63h6ij8qg3bx8w`, trigger `SCHEDULED`, and neither a compute
    nor a network; run `bqwg8hoby5a13k`, its compute at 10.20.15.221 (03:54:41), `checkip` resolved at
    03:58:26, `FAILED` at 04:01:49 with the same error.
  - The workflow: `CreateWorkflow` `wfk-notebook` at 03:47:06 by the portal as the project role, in the
    project's two subnets and its security group, under the project's key, `triggerMode` `manual_only`, its
    definition `dev/workflows/wfk-notebook.yaml` under the project's prefix; `StartWorkflowRun` at 03:47:07,
    run `H6HmKz4W8nwNCgd`. The task's operator is
    `airflow.providers.amazon.aws.operators.sagemaker_unified_studio_notebook.SageMakerUnifiedStudioNotebookOperator`,
    with `notebook_identifier`, `domain_identifier`, `owning_project_identifier`, `compute_configuration`
    `sc.t3.medium` and `timeout_configuration` 60 minutes, and no network parameter. The worker's interface
    at 10.20.47.178 (03:47:19, `invokedBy` `workflows.airflow-serverless.amazonaws.com`) called
    `StartNotebookRun` at 03:47:54 as the project role's session `AmazonMWAAServerless` through the
    `datazone` endpoint, with the compute, the timeout, trigger `WORKFLOW` and no network, then
    `GetNotebookRun` every 10 seconds; run `c00t2gxe7ot09c`, its compute at 10.20.16.194 (03:48:20),
    `checkip` resolved at 03:53:06, `FAILED` at 03:56:20 with the same error. The task retried: a second
    worker at 10.20.73.120 (04:01:47) started run `3idpl9cl62887k` at 04:02:24, its compute at 10.20.12.239
    (04:02:41), `FAILED` at 04:09:53 with the same error; the workflow run `FAILED` at 04:10:05 after the two
    attempts, the second task instance `FAILED` in 469 seconds.
  - The portal's refusals in the window, both as the project role: `datazone:GetCurrentEffectivePolicy`
    at 03:46:39, and `airflow-serverless:GetWorkflow` on workflows of other projects, beside the same call
    answered on its own.
- **[Claude] What the runs answer**: every compute put an interface in `awsds-sandbox-vpc`'s private
  subnets with the project's security group, resolved the name through the DNS Firewall and timed out on
  the connection. No `StartNotebookRun` request carried a network; the editor's compute carried `VPC_ONLY`,
  written by the portal. The native operator calls `StartNotebookRun`, never `CreateTrainingJob`, so
  decision 14's refusal does not reach it, and Stage 8 5.6's lint learns its name. Left of 4.7: the
  `PUBLIC_INTERNET_ONLY` negative after Stage 20's sitting A, and the schedule's delete at step 12.

## 2026-11-21 — Day 1: 4.7's negative, a run asking for `PUBLIC_INTERNET_ONLY`

*Claude, in the same session. The call is the user's, in `jup-ai`'s terminal as `eighth-experimentation`'s
project role; Claude's reads as the infrastructure user with `InfrastructureAccess`, through
`awsds-infra-sandbox-1` (account Sandbox Account 1). Times are UTC.*

- **[user] The call**, after Stage 20's sitting A, from `jup-ai`, whose app reads 10.20.97.84 (its
  interface attached 06:54:18; 03:40's 10.20.96.127 no longer exists). `aws sts get-caller-identity` read
  `datazone_usr_role_avhvbqn37ty7m8_…` with the session `SageMaker`. 4.7's command answered *"status":
  "QUEUED"*: run `60uo7lmz36vzm8` at 07:04:34, its `networkConfiguration` `PUBLIC_INTERNET_ONLY`, created
  by the Data Scientist User's DataZone id. `get-notebook-run` then read `STARTING` and
  `runTimeoutInMinutes` 60.
- **[Claude] The request**, in Sandbox's event history: `StartNotebookRun` at 07:04:34 as the project
  role's session `SageMaker`, `sourceIdentity` the user's id, from 10.20.97.84 through
  `vpce-03abb012f13500645` (`datazone`), `aws-cli/2.37.0`. Its `networkConfiguration` was
  `{"networkAccessType": "PUBLIC_INTERNET_ONLY"}`, with no compute; the response carried the same network
  and one cell, `do878hwqhbsh74`. DataZone refused nothing, with no deny in Sandbox before it.
- **[Claude] The compute**: `CreateNetworkInterface` at 07:04:51 by `AWSServiceRoleForAmazonSageMakerNotebooks`,
  session `AmazonSageMaker`, `invokedBy` `global.workflows.looseleaf.im.amazonaws.com`. It made
  `eni-0e140fe72af86a5b2` at 10.20.73.14 in `awsds-sandbox-private-usw2-az2`, its one group
  `datazone-avhvbqn37ty7m8-dev`, described *"[DO NOT DELETE] ENI managed by DataZone for
  ComputeEnvironment(ce-1dd26c50-…)"*, attached 07:04:52. The project role's image token was fetched on
  AWS's side: `GetAuthorizationToken` from Amazon public addresses with
  `global.compute-capacity.looseleaf.im.amazonaws.com` in the endpoint field, at 06:55:37 and 07:11:26,
  neither at the run's start.
- **[Claude] The kernel**, from 10.20.73.14 through `vpce-03abb012f13500645` as the project role in a
  session named after the user's id, `Boto3/1.40.61`:
  - `GetNotebookRun` at 07:08:28; `BatchGetCell` and `CreateCellRun` at 07:08:32;
  - `UpdateCellRun` at 07:09:33 and 07:10:33;
  - `PutCellRunResult` for cell run `4ufhijq2v10ivk`, `RUNNING` at 07:11:13 and `FAILED` at 07:11:14.

  The cell ran 2 minutes 42 seconds: the 20-second timeout on each of `checkip`'s 8 addresses. The
  CloudWatch agent's two `CreateLogStream` came from 50.20.227.50 at 07:08:36.
- **[Claude] The DNS Firewall**, `/awsds/sandbox/dns-firewall`, from 10.20.73.14: `checkip.amazonaws.com`
  `A` `NOERROR` with 8 addresses at 07:08:32. Before it, from 07:08:28 to 07:08:31, the kernel's own
  names: `datazone.us-west-2.api.aws`, `athena`, `glue`, `emr-serverless`, `s.emr-serverless-services`,
  `aws-analytics-downloads-us-east-1.s3.us-east-1.amazonaws.com`, and `sessions.glue.us-west-2.amazonaws.com`
  `NXDOMAIN`, its search-domain form `BLOCK`.
- **[Claude] The flow log**, `awsds-sandbox-vpc-flow-logs`, read to 07:11:29: the interface's flows go to
  10.20.41.89:443 alone, `vpce-03abb012f13500645`'s interface, `ACCEPT`, at 07:09:16, 07:10:22 and
  07:11:28, and none to a public address. The windows from 07:05:22 to 07:09:53 read `NODATA`, the one
  holding the kernel's calls of 07:08:28 and 07:08:32 among them, so the log is not complete for that
  minute; the cell's timeout is the reading that decides.
- **[Claude] The run**: `FAILED` at 07:11:42, *"URLError: <urlopen error timed out>"*. Its record still
  reads `networkAccessType` `PUBLIC_INTERNET_ONLY`.
- **[Claude] What the negative answers**: the project role passes `PUBLIC_INTERNET_ONLY`, and DataZone
  accepts and records it. The compute still takes an interface in `awsds-sandbox-vpc`'s private subnet with
  the project's group, as the three runs with no network did, and its cell cannot leave: the domain's VPC
  binds the request. 4.7 closes, and `TM-34` with it. Decision 17 (a) stands, and (b)'s deny does not
  follow in Sandbox. Left of 4.7: the schedule's delete at step 12.

## 2026-11-21 — Day 1: 7.6, the tag pair, and the two remote clients

*Claude, in the same session. The portal's, the laptop's and the space's acts are the user's, as the Data
Scientist User; the space's terminal runs as `eighth-experimentation`'s project role. Claude's reads as the
infrastructure user with `InfrastructureAccess`, through `awsds-infra-sandbox-1` (account Sandbox Account
1), and the laptop's own files. Times are UTC.*

- **[user] The Toolkit**: VS Code 1.147.0, AWS Toolkit 4.20.0 (the latest release, 2026-11-19),
  Remote-SSH 0.128.0. It signed in to the domain and opened `eighth-experimentation`, and listed no space,
  the `vscode` space `InService` with remote access `ENABLED`.
- **[Claude] Why it listed none**: the Toolkit's six `ListSpaces` and `ListApps` pairs from 07:23:08 to
  07:31:27, `aws-sdk-js` from the laptop's address, named `domainIdEquals` `d-p6gthxc82ckg` alone, the
  project's `Tooling` domain, which holds no space since 2.7. The portal's listings in the same minutes
  named `d-m8m0uefej9kb` as well, the blueprint's domain, where the space is. The Toolkit's bundle reads
  the domain from the project's `Tooling` environment, its provisioned resource `sageMakerDomainId`, and
  filters the spaces to the signed-in user's profile (`SUP-398`).
- **[user] The deep link**, the space's *Open in VS Code* in the portal:
  - `StartSession` at 07:33:11 as the project role, session `<user id>@<environment id>`, from the laptop's
    address with a browser's user agent and no endpoint, on `d-m8m0uefej9kb/vscode`: answered.
  - The Toolkit took the link at 07:33:15, downloaded its own `session-manager-plugin` from
    `s3.amazonaws.com` and installed it by 07:33:20, and opened the remote window at 07:33:24. The first
    SSH connection read the session from the Toolkit's local server, HTTP 200, at 07:33:26, and reached
    the space at 07:33:29.
  - The laptop's `remote.SSH.localServerDownload` `always` had the laptop fetch the VS Code Server from
    `update.code.visualstudio.com` (07:33:30 to 07:33:34) and copy it with `scp`, a second SSH
    connection. It asked a new session at 07:33:37 and read HTTP 202 once and HTTP 204 seven times, 5
    seconds apart, then *"Error: Timed out after 8 attempts waiting for session to be ready."* and
    *"scp: Connection closed"* at 07:34:18.
  - `~/.aws/.sagemaker-space-profiles` then held the link's first request `consumed` and the second
    `pending`, with no session. The trail holds no `StartSession` after 07:33:11, so the browser's refresh,
    which the local server opens at the portal's refresh URL with a callback to `localhost`, never reached
    the API (`SUP-399`). Its cause is unread: Chrome is the laptop's default browser, and a link opens in
    the last profile used.
- **[user] The calls from `jup-ai`'s terminal**, the project role's session `SageMaker`, from 10.20.97.84
  through `vpce-042889be2db64615e` (`sagemaker.api`), `aws-cli/2.37.0`, `sourceIdentity` the user's id:
  - 07:42:23, the owner's `d-m8m0uefej9kb/vscode`: `ValidationException`, *"StartSession for SageMaker
    Unified Studio Domain is supported only from Unified Studio clients - AWS Toolkit and SageMaker
    Unified Studio Web IDEs. Retry your request from a supported client."*;
  - 07:42:24, `test-experimentation`'s `d-jaid1tvg20jv/vscode`: `AccessDenied`, *"… is not authorized to
    perform: sagemaker:StartSession on resource: arn:aws:sagemaker:us-west-2:<Sandbox>:space/d-jaid1tvg20jv/vscode
    because no identity-based policy allows the sagemaker:StartSession action"*;
  - 07:42:25, the contributor's `d-m8m0uefej9kb/code`: `AccessDenied`, the same wording on that space.
- **[Claude] 7.6 closes**: both refusals name an identity-based policy, no boundary and no service control
  policy, so AWS's tag-conditioned Allow (`RI-3`) is what evaluated on another user's space and on another
  project's space. The positive control is the deep link's `StartSession`, answered on the owner's space.
  The owner's call from the terminal met a client check rather than IAM, and that check comes after
  authorization: the same client, from the same session, read the identity refusal on the other two
  spaces (`SUP-397`).
- **Left of the day, to the next sitting with the hub and `sandbox/egress/` up**: 7.5's monitored half,
  by the deep link alone, since the Toolkit lists no space; 7.7, which needs a connected session; 6.1
  (viii)'s Code Editor half; and 4.7's schedule, which fired at 03:54 and fires no more. The deep link's
  second session is watched in the browser: the Data Scientist User's Chrome profile in front, any prompt
  answered within the script's 40 seconds.

## 2026-11-21 — Day 1: the spaces deleted, the lowering and §R's readings

*Claude, in the same session. The portal's acts are the user's as the Data Scientist User, the downs the
user's as the infrastructure user with `InfrastructureAccess`. Claude's reads through
`awsds-infra-sandbox-1` (Sandbox Account 1) and `awsds-infra-prod` (Production), and `make status`. Times
are UTC.*

- **[user] A space in the `Tooling` domain**, by the portal as `eighth-experimentation`'s project role:
  `CreateSpace` `vscode` in `d-p6gthxc82ckg` at 07:34:29, its JupyterLab app at 07:34:34 (the portal's own
  `CreateApp` read `ResourceInUse` beside the service's), the app deleted at 07:35:04 and the space at
  07:35:09. The Toolkit's last listing was at 07:31:27, so none saw it.
- **[Claude] The idle shutdowns**, `AWSServiceRoleForAmazonSageMakerNotebooks` through
  `global.workflows.looseleaf.im.amazonaws.com`: `jup-ai`'s app at 04:39:06, `eighth-experimentation`'s
  `vscode` at 04:40:56, `test-experimentation`'s `vscode` at 04:40:41 and again at 06:43:09, the
  contributor's `code` at 05:04:31, each 70 to 76 minutes after its `CreateApp`, under 5.1's 60-minute
  threshold. The user started `test-experimentation`'s `vscode` again at 05:27:00, `jup-ai` at 06:53:49 and
  `eighth-experimentation`'s `vscode` at 07:09:41.
- **[user] The spaces deleted** through the portal: `app-dbt-dev`'s `jup` app at 07:09:24; from 07:46:33
  to 07:47:16 `eighth-experimentation`'s `vscode` and `jup-ai`, apps then spaces, `app-dbt-dev`'s `jup` and
  `test-experimentation`'s `vscode`. The contributor's `code` stays, with no app, billing its volume.
- **[user] The downs**: `make down ENV=sandbox`, the interface endpoints deleted from 07:50:30 to 07:53:47
  (one `Client.RequestLimitExceeded` at 07:50:48, retried at 07:50:50), then `make hub-down`, the two hosts
  stopped at 07:56:33 and 07:56:35.
- **[Claude] §R's readings**, from 08:00: `./aws/egress.py` on the three accounts, *"all checks passed"*,
  no interface endpoint, no NAT gateway, 0.000 USD/h; `make status` *"estimated burn: USD 0.0000/h"*, the
  proxy, VPN and GitLab hosts `stopped`, no EMR Serverless application and no OpenSearch Serverless
  collection; no Studio app in Sandbox's nine domains, and one space, the contributor's `code`.
- **[Claude] 4.7's schedule**, `to-run-in-background-tytue9` in the group
  `SageMakerUnifiedStudio-avhvbqn37ty7m8-dev`: `ENABLED`, `at(2026-11-21T00:50:00)` in
  `America/Sao_Paulo`, `ActionAfterCompletion` `NONE`, so it stays and fires no more. Step 12's delete
  waits.
- **[Claude] Left of day 1**: 7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half, on a new
  remote-access Code Editor space of the owner's in `eighth-experimentation`, the deep link the one method
  (`SUP-398`, `SUP-399`); then step 12's schedule delete and the contributor's `code` space.

## 2026-11-21 — Step 12's leftovers: 4.7's schedule deleted, the `code` space read standing

*Claude's hand on the user's word in chat, *"Autorizo vc apagar o Apagar o schedule
to-run-in-background-tytue9 pela CLI."*, through `awsds-infra-sandbox-1` (Sandbox Account 1, the
infrastructure user with `InfrastructureAccess`), with the estate down. The session the user opened in
`awsds-workflows` was told before the write. Times are UTC.*

- **[Claude] The schedule before**: `to-run-in-background-tytue9` in `SageMakerUnifiedStudio-avhvbqn37ty7m8-dev`,
  `ENABLED`, `at(2026-11-21T00:50:00)` in `America/Sao_Paulo`, `ActionAfterCompletion` `NONE`, created
  03:46:12, its target `aws-sdk:datazone:startNotebookRun`.
- **[Claude] The delete**, 17:57:30 to 17:57:31: `scheduler delete-schedule`, exit 0. Read after:
  `get-schedule` *"ResourceNotFoundException … Schedule to-run-in-background-tytue9 does not exist."*, and
  `list-schedules` on the group returns none.
- **[user] The space**, in chat: *"Vi que o space `code` do `eighth-experimentation` já está apagado."*
- **[Claude] The space read**: `describe-space` on `code` answers `InService`, created 03:54:05, owned by the
  Governance Manager's user profile, 7.6's contributor, `Private`, `CodeEditor`, remote access `ENABLED`,
  a 16 GB volume; its one app, `CodeEditor` `default`, `Deleted`. The space stands with no app and bills its
  volume. Either the app's `Deleted` or a portal that lists no other user's private space (inferred) reads
  as a deleted space. Its delete is the owner's in the portal, or Claude's on the user's word naming it.

## 2026-11-21 — Step 12's `code` space deleted

*Claude's hand on the user's word in chat, *"Sim, apague"*, answering the question that named the space and
its 16 GB volume and said the delete is irreversible; through `awsds-infra-sandbox-1` (Sandbox Account 1,
the infrastructure user with `InfrastructureAccess`), with the estate down. No other session was running
on the laptop. Times are UTC.*

- **[Claude] Before**: `code` `InService`, the contributor's, `Private`, `CodeEditor`, 16 GB; its one app
  `Deleted`; the domain's only space.
- **[Claude] The delete**, 18:34:04 to 18:34:05: `sagemaker delete-space`, exit 0; `describe-space` right
  after read `Deleting`.
- **[Claude] After**, 18:34:22: `describe-space` *"ResourceNotFound … Space [… space/<domain>/code] does
  not exist."*, and `list-spaces` on the domain returns none. Step 12's leftovers are gone.

## 2026-11-21 — The remainder's day: the end of §N.9's day 2

*Claude's hand, recording the user's answer in chat, *"End of day 2"*, to the question of which day 6d's
remainder goes on, day 2 or day 3 of `promotion.md` §N.9 (§N.9.3); no AWS call.*

- **[user] The day**: steps 9 to 12 ride the end of §N.9's day 2, 2026-11-23 in §N.12.1's calendar, after
  Stage 17's pass 7 and before its closing reads (§N.9.4 steps 3 and 4). Day 2's raise names four groups;
  the remainder calls none.
- **[Claude] Step 12's text** in the stage file no longer lists 4.7's schedule and the contributor's `code`
  space, both deleted earlier the same day (the two entries above).

## 2026-11-22 — Day 2: the remainder not run, and 2.7 step 8 read in `app-genai-dev`

*Claude's hand, recording the user's answer in chat and the readings the coordinating session (*"Ambiente no
ar: coordenação e applies do hub (Stage 12 2.2 [D])"*) relayed to this session at 05:17 and 05:19; Claude's
reads through `awsds-infra-sandbox-1` (Sandbox Account 1, the infrastructure user with
`InfrastructureAccess`). Times are UTC.*

- **[user] The remainder**: *"Não, fechar a sessão"* at 04:59, answering *"Fazemos agora o restante da
  6d?"*. Steps 9 to 12 of the combined sitting (7.5's monitored half, 7.7, 6.1 (viii)'s Code Editor half) did
  not run on day 2 and wait for a later Sandbox sitting with the hub and `sandbox/egress/` up.
- **[Claude] The owner's remote-access space**: `code`, Code Editor on `ml.t3.large` with remote access
  `ENABLED`, made by the user at 20:08 on 2026-11-21 in `eighth-experimentation`'s blueprint domain
  `d-m8m0uefej9kb` for 7.5 and 7.7 (Stage 17's log), read `InService` at 05:36 by `list-spaces`, every app of
  the domain `Deleted` by `list-apps`.
- **[The coordinating session, relayed at 05:17] The version a new space starts on**: in a blueprint domain,
  the version the domain pins; `studio.py` at 05:02 (`US-13`) read version 11 in all six Sandbox blueprint
  domains, `d-m8m0uefej9kb` among them. In the three `Tooling` domains (`EXC-26`), whose entry carries no
  number, the newest `CREATED` version, 12 (`default-v0.10.1`), registered by the dev-env release's
  `register` job (pipeline #139). A blueprint domain moves to 12 only on the owner's *Update project* after
  the pin's apply, which the coordinating session ran on `data-governance/governance` at 05:07
  (`experimentation`'s `ImageVersionNumber` 11 to 12, PR #366).
- **[The coordinating session, relayed at 05:19] 2.7 step 8 in `app-genai-dev`**: the owner pressed *Update
  project* about 05:14, and the locked pin moved. `UpdateProject` at 05:14:42 by
  `awsds-data-studio-domain-execution` in the owner's session, `projectProfileVersion` `latest`, with the
  editable parameters of both environments (10 and 5). Through the provisioning role: `Tooling`'s
  `UpdateStack` at 05:15:08 with 57 parameters, `UPDATE_COMPLETE` at 05:15:19 with no resource event, as on
  2026-11-18; `SageMakerAIDomain`'s `UpdateStack` at 05:16:08 with 29 parameters, the `SageMakerDomain`
  resource `UPDATE_IN_PROGRESS` at 05:16:13 and `UPDATE_COMPLETE` at 05:16:20, the stack at 05:16:22; and
  `UpdateDomain` on `d-q1bianbhckrd` at 05:16:14, rewriting the whole `DefaultUserSettings` (`codeEditor`,
  `jupyterLab`, `customFileSystemConfigs`, `executionRole`, `securityGroups`, `spaceStorageSettings`,
  `studioWebPortal`). After: the domain on JupyterLab and Code Editor version 12, in the custom images and
  the default, and the environment's stored value ending in `/12`. `Tooling`'s `enableSpaces` (`SUP-380`)
  did not move; its value came from the blueprint's default at creation, where the pin was already the
  profile's override when `app-genai-dev`'s environments were created on 2026-11-19.
- **[Claude] What follows**: `SUP-380` carries the reading above. The coordinating session reads 2.4's after
  half (`studio.py`), `US-13` and the other projects' presses, `eighth-experimentation` and
  `test-experimentation` among them, after this sitting's lowering.

## 2026-11-22 — 2.7 step 8 and 2.4's after half: the image pin through every Sandbox project

*The coordinating session's readings (*"Ambiente no ar: coordenação e applies do hub (Stage 12 2.2 [D])"*),
relayed to this session after the presses and written here by Claude. That session read through
`awsds-infra-data` (Data Governance) and `awsds-infra-sandbox-1` (Sandbox Account 1), the infrastructure user
with `InfrastructureAccess`, and ran the pin's apply on the user's word naming it. Claude read the six
environments' `createdAt` with `get-environment` and the spaces' image versions with `describe-space`, through
the same profiles. Times are UTC.*

- **[The coordinating session] The pin** (`dev-env.md` §B step 5): pull request #366's
  `var.sandbox_dev_env_version` 12, applied on `data-governance/governance/` from 05:07:29 to 05:07:48 from a
  plan of `main` `1ba78c45` (`main` had moved to `af7bf7bc`, #367, docs only), `0 added, 1 changed, 0
  destroyed`: the profile's two image lists and two default ARNs, 11 to 12. Re-planned `No changes` at
  05:08:28. `get-project-profile` on `experimentation` (`dh60xbal05q64w`, updated 05:07:41) reads `/12` in
  `parameterOverrides` and `resolvedParameters`, `isEditable` false.
- **[The coordinating session] 2.4's before half**: `./aws/studio.py` at 05:02, before the apply, and at
  05:14, after it. The six blueprint domains at JupyterLab and Code Editor 11; at 05:14 `US-13`'s pin passes
  and each domain fails *"v11 against v12"*. The six `SageMakerAIDomain` stacks `CREATE_COMPLETE`, never
  updated, parameters `/11`; each environment stores `/11` in its `userParameters`, `isEditable` false. The
  six environments were created from 2026-11-18 18:16:05 to 2026-11-19 00:19:40, after the image override
  entered the profile (#277, 2026-10-30); Claude read the same six `createdAt`, each `ACTIVE`.
- **[The coordinating session] The presses** (`dev-env.md` §B step 6), by the owner, the data scientist
  profile `28f1b390-…`, through `awsds-data-studio-domain-execution`, `projectProfileVersion` `latest`. Then,
  as the provisioning role's `AmazonDataZoneEnvironmentDeployer` session (`invokedBy`
  `datazone.amazonaws.com`), the `Tooling` stack's `UpdateStack` (57 parameters) with no resource event, and
  the `SageMakerAIDomain` stack's (29 parameters), passing its one resource `SageMakerDomain` through
  `UPDATE_IN_PROGRESS` to `UPDATE_COMPLETE` with an `UpdateDomain` in between. No call answered an error.

  | Project | `UpdateProject` | `Tooling` stack | `SageMakerAIDomain` environment | its stack | `UpdateDomain` | Domain |
  |---|---|---|---|---|---|---|
  | `app-genai-dev` | 05:14:42 | 05:15:08 to 05:15:19 | `5dg9rc3o9t070w` | 05:16:08 to 05:16:22 | 05:16:14 | `d-q1bianbhckrd` |
  | `eighth-experimentation` | 05:20:08 | 05:20:40 to 05:20:52 | `51kcahjgij7ua8` | 05:28:47 to 05:29:01 | 05:28:53 | `d-m8m0uefej9kb` |
  | `test-experimentation` | 05:20:19 | 05:20:45 to 05:20:57 | `61sozk11eycnm8` | 05:22:47 to 05:23:00 | 05:22:52 | `d-jaid1tvg20jv` |
  | `app-dbt-dev` | 05:20:31 | 05:20:58 to 05:21:08 | `4mxdm39fu4j05s` | 05:22:59 to 05:23:13 | 05:23:04 | `d-nt4ujzbdpeqm` |
  | `app-etl-dev` | 05:20:57 | 05:21:23 to 05:21:34 | `3oog3xvtbf43dc` | 05:23:24 to 05:23:38 | 05:23:29 | `d-kr8cbbohordz` |
  | `app-ml-dev` | 05:21:06 | 05:21:33 to 05:21:44 | `dpelnav9n8wyds` | 05:22:33 to 05:22:46 | 05:22:38 | `d-hxxfi3od0xhm` |

  After each: the environment's deployment `UPDATE` `SUCCESSFUL`, its `userParameters` storing `/12` (both
  default ARNs, `ImageVersionNumber` 12 in both image lists), the stack's parameters `/12`, and the domain
  `InService` at JupyterLab and Code Editor 12, custom images and default alike. Every project read `ACTIVE`
  by 05:29:51.
- **[The coordinating session] 2.4's after half**: `studio.py` at 05:20:40, after `app-genai-dev`'s press, and
  at 05:32:20, after the six. `US-5` (`VpcOnly`) and `US-7` (`ENABLED`, 60 minutes, ceiling 120) pass on all
  nine domains; `US-13` passes on the pin and the six blueprint domains; one check fails, `US-8` on
  `AmazonBedrockFlowServiceRole-5er1gtql9ewbgw`, created at 02:02:39 through DataZone's environment deployer
  (Stage 17's log, `SUP-447`). Each `UpdateDomain` rewrote the domain's whole `DefaultUserSettings`
  (`codeEditorAppSettings`, `customFileSystemConfigs`, `executionRole`, `jupyterLabAppSettings`,
  `securityGroups`, `spaceStorageSettings`, `studioWebPortalSettings`), and every setting `studio.py` judges
  read the same after it: the first reconciliation seen to rewrite a domain.
- **[The coordinating session] The other environments**: `eighth-experimentation`'s `UpdateProject` carried
  eleven environments' editable parameters. Its `ACTIVE` ones (the lakehouse, two database environments,
  `ml-demo-mlflow`, the Bedrock IDE's and the two evaluation environments) read `UPDATE` `SUCCESSFUL` from
  05:21:51 to 05:27:58. The `CREATE_FAILED` `4lrapnc3syxd74` (2026-09-13) and `b343orq3qka5n4` (03:08 the same
  day) and `test-experimentation`'s `VALIDATION_FAILED` `60j5234reuos9c` were left as they were.
  `./aws/sandbox-ml.py` at 05:34:11: one failure, `ML-8`, as at 05:03:58.
- **[The coordinating session] The lowering overlapped the first press**: `make down ENV=sandbox` ran from
  05:08:50 (`TerminateInstances`, two instances) to 05:15:28 (`DeleteFirewallRuleGroup`), with
  `DeleteSecurityGroup` at 05:09:10 and 05:09:21, `DisassociateFirewallRuleGroup` at 05:10:01, and 27
  `DeleteVpcEndpoints` from 05:10:49 to 05:15:18, three of them answered `Client.RequestLimitExceeded` and
  retried by Terraform. `app-genai-dev`'s stacks updated from 05:15:08 to 05:16:22 while the endpoints went,
  so a press needs nothing of `sandbox/egress/`. The other five began at 05:20:08, after the lowering.
- **[The coordinating session] What it settles**: *Update project* moves a living blueprint environment's
  locked image pin when the profile already overrode it at the environment's creation. DataZone re-resolved
  the override from the profile's latest version, stored it in the environment's `userParameters`, and the
  stack's `UpdateDomain` wrote it. `SUP-380`'s case, a value resolved from the blueprint's default at creation
  and locked by the profile afterwards, stays measured on `Tooling`'s `enableSpaces` alone, and no living
  blueprint environment holds the image pin that way.
- **[Claude] The records**: `SUP-380`'s later reading covers the six projects, the parameter and the creation
  condition left unseparated. `dev-env.md` §B step 6, 2.4 and 2.7 step 8 carry the reading. No domain names
  version 11 any more; `jup` and `code` in `d-m8m0uefej9kb` still do (`describe-space`, after the presses), so
  `retire` keeps it (`dev-env.md` §B, *The retirement*).

## 2026-11-22 — Day 3: the remainder not run, the user's choice

*Claude's hand, in the session the orchestrating session started for `promotion.md` §N.9.5, recording the
user's answer in chat; Claude's reads through `awsds-infra-sandbox-1` (Sandbox Account 1, the infrastructure
user with `InfrastructureAccess`). Times are UTC.*

- **[user] The remainder**: *"Vamos deixar o bloco 6d para outra sessão"* at about 23:22, answering whether
  7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half run at the end of §N.9's day 3 (§N.9.5 step 5).
  They wait for a later Sandbox sitting with the hub and `sandbox/egress/` up; the remainder calls no group.
  The session of §N.10's day 2, which shared the raise and had offered a pause for 7.5's window, was told
  at 23:22.
- **[Claude] The owner's remote-access space** `code` (Code Editor, remote access `ENABLED`) reads
  `InService` with no app in `d-m8m0uefej9kb` at 23:22:52 (`list-spaces`, `list-apps`), beside `jup`, whose
  app the idle shutdown deleted at 23:19:09 (`DeleteApp` by `AWSServiceRoleForAmazonSageMakerNotebooks`
  through `global.workflows.looseleaf.im.amazonaws.com`, `SUP-221`). No app stands in any of Stage 17's
  three domains.

## 2026-11-23 — The remainder's sitting and its 6.1 (viii) address, read with nothing up

*Claude's hand, a side session of the session coordinating 2026-11-22's batch, on the branch
`claude/prep-pending-sittings-369d94`, at the user's request in that session's chat to review the pending
plan. No AWS call.*

- **[Claude] The remainder's date**: *The remainder after day 1* still placed steps 9 to 12 at the end of
  `promotion.md` §N.9's day 3, which ran on 2026-11-22 without them (the entry above). It now names §N.6
  item 7's later Sandbox sitting, last in its day, dated 2026-11-25 in §N.12.1; §N.12.4's bullet points
  there too. The Status row already said a later Sandbox sitting.
- **[Claude] Item 4's address**: step 11 reads the Code Editor app's address from step 6's `200` line, and
  step 6 does not run in the remainder. The addresses step 6 mapped on 2026-11-21 (`code` 10.20.72.18 among
  them) belonged to apps the idle shutdown and the user deleted that day. Item 4 now takes the address from
  step 6's filter run from item 2's app start, the other spaces stopped.
- **[Claude] `SUP-168`, `SUP-380` and `SUP-456`**: their idle-range readings of 2026-11-22 named this log,
  which holds none of them; their `Where:` names pull request #380 (`df632a3b`), whose commit message
  carries them. `SUP-380`'s *"only the parameter differs"* now says the override's presence at the
  environment's creation differs with it, which reading 2 and the entry of 2026-11-22 also leave open.

## 2026-11-23 — The idle range's acts of 2026-11-22 and the spaces deleted after them, recorded with nothing up

*Claude's hand, the session orchestrating 2026-11-23, at the user's request in its chat to review the day's
logs. No AWS call. The idle range's acts are read from pull request #380 (`df632a3b`), its description and
commit message, and from `SUP-380` and `SUP-456`, which name no log. The `DeleteSpace` events are from the
CloudTrail read of the session that ran §N.10's day 2's rest, relayed on 2026-11-23. Times UTC.*

- **[Claude] The idle range applied**, by #380's session on 2026-11-22: `data-governance/governance/` from
  18:59:56 to 19:00:22, *"0 added, 4 changed, 0 destroyed."*, re-planned *"No changes"*; six values from 120
  to 525600 in the profiles `experimentation`, `lake-publishing`, `deployment-staging` and
  `deployment-production`. The pull request says *"The user authorized the apply in this session's chat."*
  without the words, and that session is no longer listed.
- **[user] Idle shutdown kept** `ENABLED` with its 60-minute default: the user declined to turn it off after
  reading what a forgotten space costs (#380's description).
- **[Claude] `app-etl-dev`'s *Update project***, as its owner: `UpdateProject` at 19:19:49, the project
  `ACTIVE` again at 19:23:40, every deployment `UPDATE` `SUCCESSFUL`, its `Tooling` environment storing
  `maxIdleTimeoutInMinutes` `"525600"` (`SUP-380`). The five other projects' *Update project* is a row of
  `waiting-on-the-user.md`.
- **[Claude] The space `jup8h`** in `app-etl-dev`, JupyterLab on `ml.t3.medium` and `awsds-sandbox-dev-env`
  version 12: created at 19:26:15 with 480 minutes; its owner's save of 1440 ran from 19:43:45 to 19:53:58,
  deleting its app and creating it again (`SUP-456`).
- **[Claude] Eight `DeleteSpace`** in the trail, each through a project's user role in the Data Scientist
  User's portal session: on 2026-11-22 `jup8h` at 20:42:36 and `jup-app-dbt-dev` at 21:45:01; on 2026-11-23
  `default-28f1b390-…` at 01:24:51, `code` at 01:24:59, `jup` at 01:25:06, `jup-test-experimentation` at
  01:25:42, `jup-app-genai-dev` at 01:26:14 and `jup-ml-dev` at 01:26:32. No log records the act, and the
  trail does not separate the user's hand from a Claude session in the user's browser.
- **[Claude] `code`**, read `InService` at 23:22:52 by the entry *Day 3: the remainder not run, the user's
  choice*, is among them: the remainder's sitting of 2026-11-25 creates the owner's remote-access space
  first.
- **[Claude] 6.1 (xvi)**, the grant the portal writes when it fulfils a subscription, answered from 6f's
  log of 2026-11-22 (2.2 inside Sandbox, 4.3 across accounts): the owning project's role grants `SELECT` on the table to the consumer account's `IAMPrincipals` under `context.datazone.projectId=="<consumer project>"`, no grant option, and the consumer project's role creates a resource link and grants `DESCRIBE` on it under the same condition; the manage-access role makes no call, and across accounts the grant carries `CROSS_ACCOUNT_VERSION` `5` with no RAM or Glue policy call.

## 2026-11-23 — The eight `DeleteSpace` of 2026-11-22 and 23: the user's hand

*Claude's hand, the session orchestrating 2026-11-23, recording the user's answer in its chat. No AWS call. It
names the hand the entry *The idle range's acts of 2026-11-22 and the spaces deleted after them, recorded with
nothing up* left unrecorded. Times UTC.*

- **[user]** *"Sim, fui eu"*, at 22:15:18, answering *"Os oito spaces apagados entre 22/11 20:42 e 23/11 01:26
  UTC foram apagados por você?"*: `jup8h` and `jup-app-dbt-dev` on 2026-11-22, and `default-28f1b390-…`,
  `code`, `jup`, `jup-test-experimentation`, `jup-app-genai-dev` and `jup-ml-dev` on 2026-11-23, each deleted in
  the portal as the Data Scientist User.

## 2026-11-24 — *Update project* in the five other Sandbox projects: the user's hand, read with nothing up

*The user's act, reported in their words in the chat of the session orchestrating 2026-11-24. Claude's hand, that
session, reads the projects as the infrastructure user, read-only: DataZone and CloudTrail in Data Governance,
SageMaker in Sandbox. Times UTC.*

- **[user]** *"Fiz o Update project nos cinco projetos"*, at about 01:50: the act the waiting list held for the
  spaces of `promotion.md` §N.12.1's SB1. The trail holds five `UpdateProject` through
  `awsds-data-studio-domain-execution`, the portal's role, none refused: `eighth-experimentation` at 01:47:47,
  `test-experimentation` at 01:48:00, `app-ml-dev` at 01:48:31, `app-genai-dev` at 01:48:45 and `app-dbt-dev` at
  01:49:03.
- **[Claude] The deployments**, `datazone get-project` and `list-environments` at 01:53:00: four projects `ACTIVE`,
  each deployment `SUCCESSFUL`, `lastUpdatedAt` from 01:50:50 to 01:52:09; their `Tooling` environments updated
  from 01:49:11 to 01:50:02 and their `SageMakerAIDomain` environments from 01:50:44 to 01:52:03.
  `eighth-experimentation` read `UPDATING`, its deployment `IN_PROGRESS`, its other environments updating first.
- **[Claude] The ceilings**, `sagemaker describe-domain` at 01:53:18, `MaxIdleTimeoutInMinutes` for JupyterLab and
  Code Editor: `525600` in the `SageMakerAIDomain` domains of `app-genai-dev` (`d-q1bianbhckrd`, modified
  01:50:19), `app-ml-dev` (`d-hxxfi3od0xhm`, 01:51:05), `test-experimentation` (`d-jaid1tvg20jv`, 01:51:06) and
  `app-dbt-dev` (`d-nt4ujzbdpeqm`, 01:51:38), and in the `Tooling` domains of `test-experimentation`
  (`d-lfgbdrjncmsu`, 01:48:39) and `eighth-experimentation` (`d-p6gthxc82ckg`, 01:48:32); `eighth-experimentation`'s
  `SageMakerAIDomain` domain `d-m8m0uefej9kb` still `120`, modified 2026-11-22 05:28:53. Each domain changed 25 to
  32 seconds before its environment's `updatedAt`. `./aws/studio.py` with Sandbox's profile alone, its report
  generated at 01:51:49, read `120` on the four domains modified after 01:50:19, its calls preceding their update;
  its three `US-13` failures are `EXC-26`'s `Tooling` domains, which it matches to no project name without the
  registry's profile.
- **[Claude] `eighth-experimentation`'s end**, the deployment polled every 30 seconds: `SUCCESSFUL` at 01:58:04,
  its `SageMakerAIDomain` environment updated at 01:57:37 after its other environments, and `d-m8m0uefej9kb` read
  `525600` at 01:58:29, modified 01:57:12.
- **[Claude] `./aws/studio.py awsds-infra-data awsds-infra-sandbox-1`**, generated at 02:00:47, exit 0: `US-7`
  passes on all nine Sandbox domains at `ceiling=525600min`, the six blueprint domains and `EXC-26`'s three
  `Tooling` domains, each `US-13` a note naming its project; 0 checks failed. The waiting list's row is removed.

## 2026-11-24 — The native notebook's image, read from a cell and the trail with nothing up

*Claude, in a session answering the user's question about the portal's Notebooks page. The cell is the user's,
in the native notebook `d9o0gdrdgyla8g` of `eighth-experimentation`, its output pasted in the chat and kept
below as pasted, the registry's account id written `<an AWS service account>`. Claude's reads are read-only, as
the infrastructure user with `InfrastructureAccess`: DataZone and CloudTrail through `awsds-infra-sandbox-1`
(account Sandbox Account 1), Organizations through `awsds-infra-identity` (account Identity Account), and the
user guide's pages. Times UTC.*

- **[Claude] The vendor pages**, the user guide's notebooks and compute environment pages: a *"managed compute
  environment"*, DuckDB 2.0 in the kernel, the instance type, the storage, the idle shutdown (1 hour by default)
  and a *Packages* panel; no image, no Python version, no custom image.
- **[Claude] DataZone's model**, `aws-cli/2.37.12`: a notebook and a run carry `environmentConfiguration`,
  holding `imageVersion` and `packageConfig` (`packageManager` `UV`, the default and only value); a run's
  `computeConfiguration` carries `instanceType` and `environmentVersion`; `start-notebook-run` takes the
  compute and no environment. `get-notebook` on `d9o0gdrdgyla8g` read `type` `DATA`, `computeId`
  `ce-91ce9508-…` and `environmentConfiguration` null; `get-notebook-run` on `60uo7lmz36vzm8` and
  `dcy58is3e94y6o` (2026-11-21) read it null too, the second with `instanceType` `sc.t3.medium`.
- **[Claude] The trail, 2026-11-21**: the project role's ECR calls (`GetAuthorizationToken`, `BatchGetImage`,
  `GetDownloadUrlForLayer` on `awsds-prod-ecr-dev-env`, digest `sha256:658c05d1…`, `invokedBy`
  `global.compute-capacity.looseleaf.im.amazonaws.com`) at 06:55:37 to 06:56:09 and 07:11:26 to 07:11:55,
  after the `CreateApp` of `jup-ai` (06:53:49) and `vscode` (07:09:41), both on `awsds-sandbox-dev-env`. None
  from 03:20 to 06:50, the window holding the computes of 03:32, 03:45, 03:48, 03:54 and 04:02, the `vscode`
  app of 05:27:00 on the house image, and another project role's pull at 06:47:21 to 06:48:06; none from
  06:56:09 to 07:11:26, around the compute of 07:04:51.
- **[Claude] The trail, 2026-11-24**: `StartNotebookCompute` on `d9o0gdrdgyla8g` at 06:09:58, 06:25:31,
  06:29:37 and 06:34:06 as the project role, `sc.t3.medium`, each answering `ce-91ce9508-…`; no ECR call from
  06:00 to 07:00 except AWS Config's `DescribePullThroughCacheRules` at 06:06:46. The kernel's `CreateCellRun` at
  06:34:17 from 10.20.49.139 through `vpce-03eb5bca920fd6ad0`, `Boto3/1.40.61 md/Botocore#1.40.61`.
- **[user] The cell**, pasted:

  ```
  3.11.18 (main, Nov 11 2026, 00:16:37) [Clang 23.1.3 ]
  PRETTY_NAME="Ubuntu 24.04.5 LTS"
  NAME="Ubuntu"
  VERSION_ID="24.04"
  VERSION="24.04.5 LTS (Noble Numbat)"
  VERSION_CODENAME=noble
  ID=ubuntu
  ID_LIKE=debian
  HOME_URL="https://www.ubuntu.com/"
  SUPPORT_URL="https://help.ubuntu.com/"
  BUG_REPORT_URL="https://bugs.launchpad.net/ubuntu/"
  PRIVACY_POLICY_URL="https://www.ubuntu.com/legal/terms-and-policies/privacy-policy"
  UBUNTU_CODENAME=noble
  LOGO=ubuntu-logo

  {'SAGEMAKER_LOG_FILE': '/var/log/studio', 'SAGEMAKER_UV_ENV': '/sagemaker_packages/.venv', 'SAGEMAKER_APP_PORT': '8888', 'SAGEMAKER_APP_TYPE': 'DataNotebook', 'SAGEMAKER_LOGGING_DIR': '/var/log/apps', 'SAGEMAKER_INTERNAL_IMAGE_URI': '<an AWS service account>.dkr.ecr.us-west-2.amazonaws.com/smus-data-notebook-image-prod@sha256:e09c5f320dae6e74fbe6121cd1d4682ebeec4775b38a5fed19bda546cf7b6fd8', 'IMAGE_VERSION': 'py311-0.5.1-cpu', 'IMAGE_TYPE': 'cpu'}
  boto3 1.41.5
  pandas 2.3.3
  numpy 1.26.4
  pyarrow 21.0.0
  duckdb 2.0.0
  polars 1.44.2
  sagemaker 2.254.1
  pyspark 3.5.9
  ```

  The cell printed `sys.version`, `/etc/os-release`, the environment variables whose names hold `IMAGE`,
  `DISTRIBUTION`, `SAGEMAKER` or `CONDA` and none of `TOKEN`, `SECRET` or `KEY`, and eight packages' versions.
- **[Claude] The registry's account**: `organizations list-accounts` read nine accounts, none of them the
  registry's.
- **[Claude] What the readings answer**: the native notebook runs AWS's `smus-data-notebook-image-prod`,
  `py311-0.5.1-cpu`, pulled from outside the organization; its cell runner is another Python environment than
  the one a cell imports (boto3 1.40.61 against 1.41.5); no record the API returns names the image, and the
  house image never reaches it (`SUP-490`). Unmeasured: whether the *Packages* panel reaches PyPI.

## 2026-12-04 — `SUP-519`'s cause: a space's domain and its `ProjectS3Path`, read-only

*Claude's hand, in a session the orchestrating session of 2026-12-04 started to find why Stage 21's 8.12 sessions
logged at the projects bucket's root, apart from Stage 21. Read-only, as the infrastructure user with
`InfrastructureAccess` through `awsds-infra-sandbox-1` (account Sandbox Account 1): CloudTrail's event history,
SageMaker, DataZone and S3 from 14:36 to 14:52; the repository's locks; three public pages (`REFERENCES.md`).
Nothing written in AWS. Times UTC.*

- **[Claude] The sessions' Python environment.** The six `CreateSession` in Sandbox since 2026-11-01,
  `test-experimentation`'s at 22:47:33 on 2026-11-14 and `eighth-experimentation`'s five from 01:23:27 to 01:56:30
  on 2026-12-04, carry `Boto3/1.43.75 md/Botocore#1.43.75 … lang/python#3.12.14`. The SageMaker Distribution
  4.5.2-cpu's lock names boto3 1.43.75, Python 3.12.14, `sagemaker-studio-dataengineering-sessions` 1.3.25 and
  `sagemaker-studio` 1.1.32, and the house image's `base` pins that distribution by digest since 2026-10-14. The
  house environment's lock reads boto3 1.43.92 beside `sagemaker-studio-dataengineering-sessions` 1.3.25 and
  `sagemaker-studio` 1.0.27, the same for versions 10 to 13 (`a1c755b5`, `a0aba76c`, `1798a305`). The cells ran in
  the distribution's kernel, the same code on both dates.
- **[Claude] The spaces**, from `CreateSpace` and `CreateApp`:
  - `jup-std`, created 22:34:43 on 2026-11-14 in `d-lfgbdrjncmsu`, `test-experimentation`'s `Tooling` domain, on
    `awsds-sandbox-dev-env` version 11. Its tags read `AmazonDataZoneBlueprint` `Tooling` and `ProjectS3Path`
    `s3://awsds-sandbox-smus-projects/dzd-d8yrvx1ko7im6o/4gqfau9xuo6e4w/dev`, and its app's `CreateApp` at
    22:34:48 the same.
  - `jup`, created 01:09:57 on 2026-12-04 in `d-m8m0uefej9kb`, `eighth-experimentation-ai-domain`, on version 13,
    `ml.t3.medium`, the `shared` mount at the project's `dzd-d8yrvx1ko7im6o/avhvbqn37ty7m8/shared`. Its tags read
    `AmazonDataZoneBlueprint` `SageMakerAIDomain` and `ProjectS3Path` `s3://awsds-sandbox-smus-projects/shared/`,
    its app's `CreateApp` at 01:10:01 the same, as did the apps of the earlier `jup` in that domain on 2026-11-21
    and 22.
- **[Claude] What the space called before its first session.**
  - 2026-11-14: `GetGlueIdentityCenterConfiguration` at 22:46:58 and 22:47:27, refused `AccessDenied`;
    `GetCatalogs` at 22:47:28; `GetCallerIdentity` at 22:47:29; `CreateSession` at 22:47:33.
  - 2026-12-04: `GetGlueIdentityCenterConfiguration` at 01:21:22, refused; `GetCatalogs` at 01:23:22;
    `GetCallerIdentity` at 01:23:23; `CreateSession` at 01:23:27; nothing else from the space since its creation.
  - The same windows hold the portal's `DescribeDomain`, `DescribeUserProfile`, `GetEnvironment` and `GetParameter`
    (`/aws/service/sagemaker-distribution/ecr-account-id`), in a browser's user agent, so the event history
    records those reads. No SageMaker, DataZone or SSM call came from the space: the library reads the value inside
    it.
- **[Claude] The composition.** Each session's `--spark-logs-s3-uri` and `--spark-event-logs-path` are its space's
  `ProjectS3Path` followed by `glue/glue-spark-system-logs/` and `glue/glue-spark-events-logs/`:
  `…/4gqfau9xuo6e4w/dev/glue/…` on 2026-11-14, `…/shared/glue/…` on 2026-12-04. The `Tooling` environments
  `bi356s1sacz0cw` and `5hkjdsy3umpi1c`, updated 2026-12-04 at 00:28:15 and 00:58:40, read `s3BucketPath`
  `<bucket>/<domain>/<project>/dev` and `nonGitProjectRepositoryLocation` `<bucket>/<domain>/<project>/shared`, so
  the root `shared/` of 2026-12-04 has one source, the blueprint domain's tag.
- **[Claude] The nine domains**, by `list-domains`, `list-tags` and `describe-domain`:
  - the six `SageMakerAIDomain` domains, `d-m8m0uefej9kb`, `d-jaid1tvg20jv`, `d-kr8cbbohordz`, `d-nt4ujzbdpeqm`,
    `d-hxxfi3od0xhm` and `d-q1bianbhckrd`, carry `ProjectS3Path` `s3://awsds-sandbox-smus-projects/shared/`,
    `UnifiedStudioSettings.ProjectS3Path` the same, and their `shared` mount at their project's prefix;
  - `EXC-26`'s three `Tooling` domains, `d-p6gthxc82ckg`, `d-lfgbdrjncmsu` and `d-spi9kgo6x5b4`, carry their
    project's `<domain>/<project>/dev`.
- **[Claude] The bucket**: `list-object-versions` on `awsds-sandbox-smus-projects` under `shared/` answers no version
  and no delete marker, and the bucket's root holds the prefix `dzd-d8yrvx1ko7im6o/` alone.
- **[Claude] The library's code** was not read. PyPI's metadata names no repository; its inspector answered a
  client challenge, and pypi-browser.org HTTP 403, to an automated read. The wheel,
  `sagemaker_studio_dataengineering_sessions-1.3.25-py3-none-any.whl`, 339,177 bytes, is a download that waits on
  the user's word.
- **[Claude] What the readings answer.** The space's domain decides the default. Since decision 16 (a) a project's
  spaces open in its `SageMakerAIDomain` domain, whose template writes `ProjectS3Path` as the bucket's root
  `shared/` (`SUP-379`), and the notebook's library composes a Glue session's log paths from it. Every space of the
  six blueprint domains is affected, and `app-dbt-dev`, `app-ml-dev` and `app-genai-dev` hold no other domain; a
  space of an `EXC-26` `Tooling` domain composes its project's `dev`. Neither the image nor a project parameter
  moved the default. Unmeasured: a plain `%%pyspark` cell in a blueprint domain's space, every session of
  2026-12-04 having passed through `%%configure`. The fix is the user's decision, its options in
  `waiting-on-the-user.md`; `SUP-519` and `SUP-379` carry the reading.

## 2026-12-04 — 2.8 and decision 18: SageMaker Unified Studio's standard Spark path, written

*Claude's hand, in the session of the entry above, with no AWS call: the user's request in that session's chat and
the repository's texts. Times UTC.*

- **[user]**, verbatim, in the session's chat: *"vc entende que o (a) é o caminho padrão de uso do SMUS?"*, on the
  `%%configure` cell the session's row in `waiting-on-the-user.md` recommended, then *"Peço replanejar para
  exercitar o caminho padrão do SMUS"*.
- **[Claude] The answer**: the cell is not the standard path. The standard path is a cell on the project's compute
  connection with no `%%configure`, which held on 2026-11-14 in `test-experimentation`'s `Tooling` domain; the cell
  is a deviation, each notebook carrying its project's ids.
- **[Claude] Written** at about 15:15: 2.8, the library's inputs read first, the standard path and the deviation
  side by side in `test-experimentation`'s two domains, the tag's repair on one domain read against an *Update
  project*, and the record; decision due 18, recommended: 2.8's readings, then (a), the blueprint domains repaired
  by the mechanism 2.8 names, if it survives an *Update project*, otherwise (b), spaces back in the `Tooling`
  domain, with (c), the cell, as the interim alone. The row in `waiting-on-the-user.md` points at decision 18, and
  the Sandbox sitting's row carries 2.8.

## 2026-12-04 — 2.8 step 1: the library's inputs, read in its code

*Claude's hand, in the same session: one download on the user's word and two read-only DataZone calls as the
infrastructure user with `InfrastructureAccess` through `awsds-infra-sandbox-1` (account Sandbox Account 1). Nothing
written in AWS; the downloaded code was read and never run. Times UTC.*

- **[user]**, verbatim: *"Sim, baixar"*, to the download of the wheel the session named with its source and size.
- **[Claude] The download**, at about 15:15: `sagemaker_studio_dataengineering_sessions-1.3.25-py3-none-any.whl` from
  files.pythonhosted.org, the URL PyPI's metadata for 1.3.25 gives; 339,177 bytes and SHA-256 `5694931b…56cf`, both
  equal to PyPI's. Extracted into an empty folder of the session's scratch space and read with `grep` and `sed`.
- **[Claude] The reading**:
  - `common/constants.py`, at import: `PROJECT_S3_PATH` is `/opt/ml/metadata/resource-metadata.json`'s
    `AdditionalMetadata.ProjectS3Path`, else the environment variable `ProjectS3Path`, a trailing `/` stripped.
    The project and domain ids follow the same rule with their own keys.
  - `glue_session.py`, `_create_default_arguments`: `--enable-spark-live-ui`, `--enable-spark-ui`,
    `--enable-glue-datacatalog` and `--enable-auto-scaling` `true`, `--datalake-formats` `iceberg`, and, with a
    value, `--spark-event-logs-path` and `--spark-logs-s3-uri` as the value followed by
    `/glue/glue-spark-events-logs/` and `/glue/glue-spark-system-logs/`; without one, a warning and neither path.
    The connection's arguments are laid over these (`default_arguments.update`), and `_configure_core` lays a
    `%%configure` cell's arguments over both.
  - `connection_transformer.py`: the connection's arguments are the `properties` of its configuration of
    classification `GlueDefaultArgument`; the same block reads `--enable-lakeformation-fine-grained-access` to set
    the compatibility mode.
  - `send_to_spark_command.py`: the kernel exports the value as `ProjectS3Path` into the Glue session's Python,
    beside the DataZone ids.
- **[Claude] The connections**, `get-connection` at about 15:16 and at 15:18 on `test-experimentation`'s
  `project.spark.fineGrained` and `project.spark.compatibility`, both of the `Tooling` environment
  `bi356s1sacz0cw`: each `configurations` holds one `GlueDefaultArgument`,
  `--enable-lakeformation-fine-grained-access` `true` and `false`, and no log path; Glue 5.0, `G.1X`, 10 workers,
  idle 60. The local CLI 2.37.12's `update-connection` skeleton takes `configurations`, and its `props` no
  `sparkGlueProperties`.
- **[Claude] What it answers**: the image is no lever while a space's metadata file carries the key; the domain's
  value and the connection's `GlueDefaultArgument` are the two mechanisms. 2.8 step 3 measures both in
  `test-experimentation`, the connection's on `project.spark.compatibility` first, and decision 18 (a) names them,
  the tag first. `SUP-519` carries the reading.

## 2026-12-04 — The session's entries read against its transcript, and 2.8's sitting deferred

*Claude's hand, in the same session, with no AWS call: the session's transcript and the repository's texts, at
the user's request. Amends the two entries above it, as the index's rule asks. Times UTC.*

- **[user]**, verbatim: *"Fica para depois"* at 15:22, to the session's question whether 2.8's sitting ran then,
  with Sandbox raised; then, at 15:23, *"Revise o PR em relação ao log da sessão e a lista dos itens que estamos
  deixando em aberto em relação ao que falta para completar as tarefas."*
- **[Claude] Amends "2.8 and decision 18 … written"**: the user's two messages it quotes came at 15:03 and 15:07,
  and the stage file and the waiting list were written from 15:12:22 to 15:12:50, `date -u` reading 15:12 after
  them, not at about 15:15.
- **[Claude] Amends "2.8 step 1 …"**: *"Sim, baixar"* came at 15:15 and the download ended at 15:15:29. The
  DataZone reads were three, not two: `list-connections` on `test-experimentation` at 15:17, which named the
  connections' ids, then `get-connection` on `project.spark.fineGrained` at 15:17 and on
  `project.spark.compatibility` at 15:18, not at about 15:16 and 15:18. `sts get-caller-identity` checked the
  session at 15:16. The times are the session's clock; the trail was not read for them.
- **[Claude] The review's other corrections**, in the files: decision 18 (a)'s tag reaches every reader of a
  space's value only if a new space's metadata file follows it, which 2.8 step 3 reads, and the verifications
  ask it; the report to AWS, which the session recommended in chat at 15:06 beside any option, joins decision
  18's recommendation and the user's acts in `waiting-on-the-user.md`; `SUP-519`'s two `get-connection` times;
  the 1.3.25 metadata page in `REFERENCES.md`; 2.8's sentence on a workflow's Glue job, which in every
  example carries `--custom-logGroup-prefix` and no Spark log path.
