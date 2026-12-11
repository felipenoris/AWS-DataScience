# Stage 6d — Unified Studio: what 6a left owed

| | |
|---|---|
| **Status** | **In progress** ([log](../../log/log-stage-06d-unified-studio-remainder.md)). **State on 2026-10-30.** 2.6 items 1 to 4 done: `sagemaker-prereqs-v0.9.0` and the profile applied, the pilot's domain `d-odhynkcev3yw` born from the profile once the image lists were JSON (two `VALIDATION_FAILED` with `[]` before it), `pilot-jupyterlab` on the pinned image; item 5, RStudio, given up by the user on 2026-10-30 on the Posit licence's price (the sitting that closes it). **Decision due 16 written, the user's**: the blueprint as the standard for every Sandbox project, (a) recommended, 2.7 its sitting; both `Tooling` domains hold zero spaces. **State on 2026-10-18.** Done: steps 3, 4 and 9; step 2 but 2.4's after half; step 8 but 8.8's tail; 1.3 for the project role (the trail) and for the persona (the simulator); 5.2, 5.3 and 5.4; 6.1's (iii), (xiv), (xv) and (xix), 6.2 and 6.3; 7.1-7.4, 7.5 but its monitored half, 7.8 and 7.9; 10.1 and 10.8's reading. Owed, by hand: **the user** — 1.1's and 1.2's real attempts from a persona session (1.2 reads an implicit deny), decisions due 2 (its close, the reading being in), 3, 4, 6 (one residual name), 9, 10, 12 and 13, 6.1 (xvii), and a new Querybook quota request if one is wanted; **a session with the environment up** — 5.1's threshold, 6.1 (viii)'s flow-log half, 7.5's monitored half, 7.6, 7.7 and 8.8's tail; **an event** — 2.4's after half, a reconciliation that rewrites the domain (the one of 2026-10-11 rewrote the project role's trust policy and left the domain alone); **another stage** — 6.1 (xvi) at [6f](stage-06f-data-governance.md) step 2.2 (decision due 11 taken 2026-10-24 on [Stage 10](stage-10-orchestration-promotion.md) step 0.5's reading: the endpoint stays); step 10 waits on decision due 9. **[D39](../decisions/D39-access-by-identity.md) dissolved decision due 4's VPN half**: what remains of it is the connection method and the file channel. **Step 10, Amazon Q Developer's Free tier, is planned and gated on decision due 9**; 10.1 is measured — the one refusal is the Control Tower Region ceiling, and the project role, the boundary and the proxy already permit it. **Read on 2026-09-12 without a write**: 2.4's before half, 3.4's half the logs carry, 3.7 both questions, 5.3, 6.2 (the apps log to a group that never expires, and nothing alarms on a running app), 7.9's instrument, and 10.1's switch and 10.8's limits. **Decisions due 11-13 came out of those readings**: the `lakeformation` endpoint, where the apps' logs live, and whether a space may start on any image but the house image — the last because a space on the wrong image left the DNS Firewall as the only barrier, and `sagemaker:ImageArns` exists to close it at `CreateApp`. **The first working session under the proxy (2026-09-08)**: a JupyterLab terminal on the stock image, the variables exported by hand (2.2 unapplied). `NO_PROXY` held on two channels that do not share a failure mode — CloudTrail's `vpcEndpointId`, and the access log's absence of every AWS name; the allow-list enforced (`pypi.org` 200, `example.com` 403); `conda` and CRAN refused by name (decision due 6's evidence); the `codeload.github.com` redirect refused on a third source plane. `uv`, Julia and R were read later in the house image (3.1, 2026-09-10/11). `--noproxy '*'` returning `000` measured a DNS refusal, not the absent route; the routing half stays 6c 6.3's probe (Lesson 42). `sudo apt update` proved the variables stop at `sudo` (`env_reset`), so 2.2 owes two image-side files beside its `ContainerEnvironmentVariables`; a Code Editor space failed to update AWS's own two extensions at startup with four `getaddrinfo ENOTFOUND open-vsx.org`, a resolution failure: the VS Code server never saw a proxy and the plane was never consulted. Step 8 carries the repair. **8.2 (2026-09-08)**: the DNS Firewall log settled the attribution — `open-vsx.org` BLOCK, 8 queries, from a Sandbox address — and named three more names the Code Editor needs: `idetoolkits.amazonwebservices.com` (`amazonwebservices.com` is not `amazonaws.com`), `api.github.com` and `raw.githubusercontent.com`, the last two uncovered because the plane's `github.com` is a bare name. **Step 9 (2026-09-08)**: D38 §6 amended by the user — `production-foundation` is `open`, `proxy_allow_shared` and its CloudFront entry deleted, a plane's mode decided by which of two maps holds it, `DN-4` rewritten to *"no plane is open except the ones a decision names"*. `terraform plan` `0 to add, 1 to change`, applied the same day, re-plan `No changes`, `DN-1`..`DN-4` pass. Read back from the host the same evening: the drop-in's `Rendered` timestamp is after the parameter write, `sandbox-foundation` matches name for name, and the build plane renders as a bare allow, the tunnel's shape. 9.5 and 9.6 closed the same day: one full build and push (`default-v0.1.1` in both repositories) put 196 requests and 4.67 GiB across the plane. The replaced design would have refused this build — `conda.anaconda.org`, 155 requests and 368 MiB, is on no allow-list, and the refusal would have landed one minute after the deleted CloudFront entry served 3.76 GiB. The deny list is empty. **8.4's setting route (2026-09-08)**: `http.proxy` in the space's own settings moved `idetoolkits.amazonwebservices.com`, `api.github.com` and `raw.githubusercontent.com` from a DNS `BLOCK` to a Squid `403` and `pypi.org` to `200`, read as a paired before/after because a restart gives the container a new address; `open-vsx.org` did not move — 36 `BLOCK`s across two restarts, never in the proxy log. 8.7 closed (`x86_64`/Noble; `alpine-arm64` retired as a fact about the space). 8.6 half-arrived (five allow-or-lose names, the asset host unread). 8.8 opened: the generated bypass list carried one name per endpoint where AWS answers for several (`datazone` two, `studio` four), which broke DataZone in the space until the user patched it by hand — a patch that removed exactly one refusal and left five. **Step 8 closed except its delivery (2026-09-09)**: the gallery client honours `http_proxy`/`https_proxy` and ignores the `http.proxy` setting; its `403` was Squid's, naming the last unread host — `open-vsx.org` serves the API, `openvsx.eclipsecontent.org` serves the bytes, so 8.1's single entry covered the question and not the answer. Decision due 6 taken in full and applied (parameter 6 → 7; `DN-1`..`DN-4` and `PX-3` green): five names in, `api.github.com` and `raw.githubusercontent.com` refused, `github.com` removed, so `clone`/`fetch`/`push` from a Sandbox space failed by design until the user restored the three names on 2026-09-19 (decision due 6). 8.5 closed on its own criterion (96.32 MiB of `.vsix` through the proxy, by the gallery client). The delivery belonged to step 2, since neither mechanism attaches to a space, only to the blueprint-provisioned domain, and it landed on 2026-09-11 with decision 8's `ENV` in the image (8.4). **8.8 done and applied (2026-09-09)**: `vpc-egress-v0.11.1` reads the endpoint's `dns_entry` rather than the service's one canonical name — 16 of 18 Sandbox endpoints answered for a name the list lacked, and the bypass list went 28 → 50 on a `0 to add, 1 to change` apply that re-plans `No changes`. The `403`s were loud only by luck of the domain family: `streaming-logs.us-west-2.amazonaws.com` was on the plane, so it was answered `200` and left as a public call with neither `aws:SourceVpc` nor `aws:SourceVpce`. The guard had the same blind spot: the new reading named two endpoints the estate pays for hourly that were NXDOMAIN, so `app.aws` and `on.aws` joined both compute allow-lists (14 domains live), which attributes 8.6's orphan — `dzd-<id>.…on.aws` was blocked by family. `v0.11.0` is tagged and was never deployed: on torn-down `staging/egress`, `dns_entry` is `(known after apply)`, so it had turned 5.7's plan-time guard into a mid-apply one (Lesson 39); v0.11.1 splits the precondition into `declared` and `served`, each with a negative control. The other three `egress/` slices took it later or not at all: `production/egress` runs `vpc-egress-v0.17.0` since Stage 7 step 1.7 (2026-10-12), `production/workloads-egress` pins it unapplied, and `staging/egress` pins `v0.11.1` and has created no endpoint since 2026-09-09 (read 2026-10-18), which is 8.8's tail. The in-space proof, the same night: the name absent for the post-restart container, against `403` × 11 from an earlier one, with eight DataZone calls carrying the endpoint id in CloudTrail. **3.6, 7.1 and 7.2 (2026-09-07)**: the two portal surfaces read, the remote-IDE endpoint set derived (nothing to add on either side), and the `StartSession` pair found attached to a principal that never makes the call. The connection method decides the perimeter (decision due 4). **Step 4 (read 2026-09-09, re-run 2026-09-10)**: a workflow authored 2026-08-27 had run, unread, and failed on `DenySageMakerJobsOffVpc`; filling `compute` changes nothing, so it is a decision, taken as (b) on 2026-10-10: the portal's notebook operator is not offered (decision due 14). **Steps 3, 7 and 8 advanced on 2026-09-11, and one of them corrected the plan.** The house image made the Code Editor's gallery work — `rust-analyzer`, Julia and Claude Code installed on `default-v0.2.0`, the same three refused on a space running the stock image, 128.9 MiB of `.vsix` across the proxy — which is 8.4's owed delivery, carried by decision 8's `ENV` and not by any setting. R was 3.1's last ecosystem and it is a refusal: `cloud.r-project.org` `403 TCP_DENIED` × 3 against a positive control that succeeded in the same R process, and R's own message blames the R version, so decision 6 closed — CRAN added to `proxy_allow_sandbox` in code, conda refused, applied the same day and proven from a space one association interval later. Step 7 was exercised by the user from a Windows laptop, off the VPN, through the Toolkit's domain sign-in, and **CloudTrail names the caller: the project role, from the client** (`aws-sdk-js` on `win32`), from the laptop's own public address, role session `<idc-user-id>@<env-id>`. Both rows of the method table that carried predictions were wrong about the principal; `DenyControlPlaneOffVpn` and the 6a pair are inert on this channel, and decision 4's repair has to land on the project role — `aws:SourceIdentity` and `OwnershipSettings.OwnerUserProfileName` for *whose space*. The *VPN-only* half, an `aws:SourceIp` on the same role, is not owed: D39 removed the requirement and Stage 6g deleted `DenyControlPlaneOffVpn` from the six persona sets (2026-09-17). Decision 5 answered at zero cost to the estate: the space's own fetch of the server and of every `.vsix` is refused (`update.code.visualstudio.com` `403` × 3, `marketplace.visualstudio.com` `403` × 7) and Remote - SSH copies both from the laptop, so no Microsoft name joins the plane — and the session is therefore a **file channel in both directions that no hostname list describes**. Two IDE servers run in one container with separate galleries, extension directories and settings (AWS's Code-OSS 1.119.1 on Open VSX; Microsoft's at the client's own version on the marketplace), which is what "installed remotely" means and why one extension can sit in both at different versions. 7.3's space is read back (`ml.t3.xlarge` at 0.200/h, `RemoteAccess ENABLED`, image version 2, idle 60 min) and [`remote-ide.md`](../runbooks/remote-ide.md) is written. A second session, from a client pinned to the image's `1.119.1`, installed `rust-analyzer` and ran it on a real crate: `cargo` reached `index.crates.io` through the proxy, `marketplace.visualstudio.com` was refused three more times with the extension working regardless — the log cannot say whether the setting stopped the download or the fallback did, and the client's own Extensions channel is what would — and the extension named an image defect, rustup's `minimal` profile carrying no `rust-src`, now fixed in the Dockerfile for the next build. Owed in step 7: 7.6 and 7.7; `./aws/remote-ide.py` followed on 2026-09-12 (7.9). **2026-09-18, read-only with `sandbox/egress` down**: 3.4 closes by **source rather than by name** — the DataZone agent takes its endpoint from a space while the browser makes the same APIs publicly from a laptop, and the S3 Access Grants plugin takes the account's **S3 gateway endpoint**, an id a first reading had taken for an Access Grants one. Three of 6.1's rows follow from the same sitting: the blueprint's manage-access role **is** a Lake Formation administrator (open question 24's other half), a blueprint-created database arrives with **no** `IAMAllowedPrincipals`, and (xix) is that same gateway endpoint. And **`q:PassRequest` is granted** on the domain execution role at policy v23 (re-read 2026-10-17); that role lives in `Data Governance`, in the `Data` OU, so 10.5's deny on the `Interactive` document does not reach it. **Open decisions taken on cards on 2026-11-17 from 23:08 UTC** (the open-decisions review, PR #317): 2, no endpoint of the optional table added; 3, remote access per space, off by default; 4, both connection methods AWS offers; 6, the domain's own URL allowed, by its exact name; 9, Amazon Q's Free tier kept closed, which makes 10 moot; 12, an account-level retention policy once the AWS provider accepts it; 13, the house image or AWS's distribution, no deny; 16, the `SageMakerAIDomain` blueprint as every Sandbox project's standard, in two moves (step 2.7); 17, native notebook runs measured, then offered in Sandbox under a control that pins `VPC_ONLY` (step 4.7). **On 2026-11-18, with nothing up** ([the log](../../log/log-stage-06d-unified-studio-remainder.md)): decision 6's name written in `hub-anchors.tf` and planned (`0 to add, 1 to change`), its apply the next hub sitting's; 2.7 step 1's readings (i) and (ii) taken, the pilot's domain found deleted by its owner on 2026-10-31 at 00:29 UTC (2.6 item 6's rollback, unrecorded until then), so `test-experimentation` and `app-etl-dev` take steps 2 and 6 as `eighth-experimentation` does; (iii) run the same day on the user's word, `UpdateProject` refused to the infrastructure user as a contributor by the `DesignationPolicy`, so each *Update project* is an owner's; decision 17's control read: no condition key exists for `StartNotebookRun`, so the domain-level VPC is the control and only 4.7's negative, which needs the quota, can show it binds. **8.8's tail closed, read 2026-11-18** in Stage 8's log: `production/workloads-egress` raised on `vpc-egress-v0.17.0` on 2026-10-26 (its seven interface endpoints created 00:03:25 to 00:03:38 UTC) and at every promotion since, and `staging/egress` on `v0.11.1` from 2026-10-19 and on `v0.17.0` since, each plan passing the `declared` and `served` precondition. **2.7 step 3 written and planned 2026-11-18** on [pull request #322](https://github.com/felipenoris/AWS-DataScience/pull/322), `1 to change` on `experimentation` alone, merged with its apply after step 2's acts; the portal's *Workflows* is read right after the apply (step 3), and the application projects are created after step 5 (the user, 2026-11-18). **2.7 step 2 done 2026-11-18**: the blueprint's domain created by the user in `eighth-experimentation`, `test-experimentation` and `app-etl-dev` from 18:16 to 18:24 UTC, each equal to the pilot's reading, `US-5` and `US-7` passing on six domains; step 3's lock check read `1 to change` at 18:30 UTC. **2.7 step 3 applied 2026-11-18** at 18:45 UTC on the user's word, re-planned `No changes`, `enableSpaces` resolved `false`; *Workflows* opened after it. **2.7 step 4 pressed 2026-11-18** on `test-experimentation` after #322's merge at 19:13 UTC: *Update project* re-deployed the environment's own `enableSpaces` `true` (`SUP-380`), so no `Tooling` domain retires and the portal's default space stays in the `Tooling` domain; the living projects' second domain is the user's decision, step 5 next. **2.7 step 5 done 2026-11-18** as `throwaway-6d`: a project born under the profile holds the blueprint's domain alone, its first space lands there with the user's profile, and *Workflows* opens (`SUP-160`); the user deleted the project the same day and its residues were read (`SUP-165`). The three application projects follow. **The living projects keep both domains**, the user's decision of 2026-11-18 (`EXC-26`), and step 7's texts and `US-13` were written the same day, `versions.py`'s header written in R1 on 2026-11-22 (merge request !15, merged as `9e64c6e2`). **On 2026-11-19, with nothing up** ([the log](../../log/log-stage-06d-unified-studio-remainder.md)): decision 6's apply re-planned unchanged (`0 to add, 1 to change`) for the combined Sandbox sitting, `production/proxy/`'s replacement kept out of it; 5.1 answered from retained logs, the threshold 60 minutes; 6.1 (viii)'s JupyterLab half answered from the flow log; the three `datazone` quotas found raised by AWS in all three accounts, `L-85C9EC5A` at 15, so 4.7 waits on no request and `TM-34`'s revision trigger fired; decision 17's deny in the targets written and planned, `awsds-<env>-notebook-run-deny` (`<env>/studio/notebook-run.tf`), and applied in both at 16:57 UTC on the user's word, the simulation reading `explicitDeny` matched by it; the user kept decision 17 (a) for Sandbox (*"Negativo no dia 1"*), 4.7's runs and negative first, on the sitting's day 1. The sitting's block follows step 10: decision 6's apply, 4.7, 7.6, 7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half. **On 2026-11-20, with nothing up** ([the log](../../log/log-stage-06d-unified-studio-remainder.md)): decision 6 applied from `main`'s tree on the user's word, the parameter at version 12 with `sandbox-foundation` at 42 entries, the re-plan `No changes` and `DN-3` passing; the host renders the name at the association's first run after `make hub-up`, so the sitting opens with decision 6's render and reading. **Day 1's pre-flight, 2026-11-20 with nothing up** ([the log](../../log/log-stage-06d-unified-studio-remainder.md)): the project role holds `datazone:StartNotebookRun`, simulated with no resource named, so 4.7's negative runs as written; the laptop's client is VS Code 1.146.0, its executable `Code`, with no Remote - SSH, AWS Toolkit, pinned client or `proxy-on`, which are the user's before the day (`promotion.md` §N.12.4), and the block's step 9 reads the executable from the bundle. **Day 1, 2026-11-21** ([the log](../../log/log-stage-06d-unified-studio-remainder.md)): decision 6 rendered and read, `200 TCP_TUNNEL` on the portal's name and no `403`; 4.7's three runs and its negative each put the compute in the project's private subnets, the negative recording `PUBLIC_INTERNET_ONLY` and its cell timing out (`SUP-396`), so 4.7 and `TM-34` close under decision 17 (a), and Stage 8 5.6's rule refusing the native operator by name merged in `awsds-workflows` `4401f91` on 2026-11-21; 7.6 closes, another user's space and another project's space refused *"no identity-based policy allows"* and the deep link on the owner's answered. Toolkit 4.20.0 lists no space of the blueprint's domain (`SUP-398`), a CLI `start-session` is refused as a client (`SUP-397`), and the deep link's server copy timed out waiting for the browser's second session (`SUP-399`), so 7.5's Toolkit halves cannot run and the deep link is the one method. The user deleted the day's spaces and lowered the estate, §R reading 0.0000 USD/h. Left, in a sitting with the hub and `sandbox/egress/` up: 7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half on a new remote-access space of the owner's. Step 12's schedule and the contributor's `code` space were deleted on 2026-11-21 with nothing up, on the user's word (the log). **On 2026-11-22** the remainder was not run, the user's choice at the end of day 2 (the log): 7.5's monitored half, 7.7 and 6.1 (viii)'s Code Editor half moved to the end of §N.9's day 3 (`promotion.md` §N.9.5), which left them too, the user's choice at about 23:22 UTC (the log). They wait for a later Sandbox sitting with the hub and `sandbox/egress/` up, on the owner's remote-access space `code`, made on day 2 and standing with no app. That sitting is `promotion.md` §N.6 item 7's, SB1 on 2026-12-13 in §N.12.1, the remainder last, its 6.1 (viii) address read in the sitting (2026-11-23, the log). The owner's *Update project* in the six projects, from 05:14 to 05:21 UTC, moved every blueprint domain's image pin from 11 to 12, read by the coordinating session: 2.7 step 8, for environments created with the pin already overridden (`SUP-380`), and 2.4's after half, the first reconciliation seen to rewrite a domain, `US-13` green at 05:32 (the log). **On 2026-11-23, read from the logs**: 6.1 (xvi) answered by [6f](stage-06f-data-governance.md)'s 2.2 and 4.3 of 2026-11-22 (step 6.1's text); the owner's `code` deleted by the user at 01:24:59 with seven other spaces, so the remainder's sitting makes a new one first (the log). **On 2026-12-04, with nothing up**: `SUP-519`'s cause read, a blueprint domain's `ProjectS3Path` composing a notebook's Glue log paths (the log); 2.8 and decision due 18 written at the user's request to exercise SageMaker Unified Studio's standard Spark path, and 2.8 step 1 read in the library's code, the wheel downloaded on the user's word; 2.8's steps 2 and 3 in SB1 on 2026-12-13 (`promotion.md` §N.12.1), step 3's writes on the user's word. **Origin**: split from the old Stage 6 on 2026-09-05; it holds only what had not run, re-cut to the estate the split produces — one Interactive account (Sandbox), no NAT anywhere, every internet call through the institutional proxy. Two items the old stage carried are gone rather than pending: the design A / design B comparison (6c settles it by construction) and the derived-zone decision (dissolved 2026-08-26) |
| **Prerequisites** | [6c](stage-06c-networking-hub.md) pass 5 — what a Studio app can reach changes there, so any measurement below taken earlier would have to be retaken. [6b](stage-06b-development-becomes-staging.md) only in that its instrument re-scoping removes the second Interactive account from the readings |
| **Consumes** | [D5](../decisions/D05-sagemaker-egress.md), [D11](../decisions/D11-lab-lifecycle.md), [D13](../decisions/D13-lake-formation-enforcement.md), [D17](../decisions/D17-interactive-vs-runtime.md), [D26](../decisions/D26-unified-studio.md), [D28](../decisions/D28-workflow-contract.md), [D38](../decisions/D38-single-egress-hub.md), [D39](../decisions/D39-access-by-identity.md), [D41](../decisions/D41-sagemaker-application.md) |
| **Proves** | [INT-01](../integrations.md) (the cross-account image pull, closed 2026-09-10 at 2.5) and [INT-17](../integrations.md) (the selector; its reconciliation half is 2.4's). [INT-02](../integrations.md)'s consumer half is not this stage's: no space consumes CodeArtifact, and [Stage 7](stage-07-gitlab-runners-ecr.md) decision 6 keeps it idle until a consumer exists |

*Read with [`docs/SMUS.md`](../../SMUS.md) (the object model, the blueprint roster, the custom-image tag
convention) and [`docs/plan/conventions.md`](../conventions.md).*

---

**Objective:** finish the working environment. A data scientist opens a project in Sandbox, picks the
house image, installs a package through the proxy, submits a job that is refused outside the VPC,
authors a workflow that can be promoted, and leaves nothing running when the session ends.

## Who executes each action

| Marker | Meaning |
|---|---|
| **[Claude]** | repository edits and read-only AWS calls — done without asking |
| **[Claude⚡]** | `terraform apply` or any AWS write — run only after the user authorizes that specific action in chat |
| **[user]** | the portal, the JupyterLab terminal, and the provoking half of every measurement — the parts no AWS API performs |
| **[Claude reads, user decides]** / **[Claude and user]** | a measurement Claude takes and a choice only the user can make, in the same sitting — the reading is written down whichever way the choice goes |

## Step numbers are identifiers, not an order

Steps 1, 2 and 5 are independent. Step 3 depends on step 2 (the friction reading is taken in the house
image, not the stock one) and step 4 depends on step 3 only for the session. Step 6 is the close; step
7's answers are read into it.

Step 7 needs a space to attach to, so it follows 2.3; its own space is a Code Editor at `ml.t3.large`,
not the JupyterLab one 2.3 creates. 7.1 (2026-09-07) needed no slice edit. Decision due 4, the
connection method, precedes 7.3 because it decides which principal the repair goes on.

Step 10 depends on nothing above it. Inside it, decision due 9 (10.2) gates everything after 10.1, 10.3
precedes 10.7 because the surface decides what is measured, and 10.5 is applied in the same sitting as
10.4, since the exemption without its denies opens three actions in every Region.

---

## To execute

### 1. Prove the deny pair

**Action:** submit one job that must be refused and one that must run, from a data-scientist session.
**Why:** 6a step 3 put `DenySageMakerJobsOffVpc` and its instance-type ceiling into all six persona sets and
measured nothing. **Explanation:** a statement that is attached but never exercised is one of several that
could be doing the work (Lesson 20). This one is D13's perimeter for compute, so the pair is read as a
contrast: the **wording** is the evidence, not the exit code.

- **1.1 is answered in substance, 2026-08-27, by a workflow rather than by a persona.** The refusal
  wording exists and names its document: `sagemaker:CreateTrainingJob … explicit deny in a permissions
  boundary: arn:aws:iam::<acct>:policy/awsds-sandbox-project-boundary`, statement
  `DenySageMakerJobsOffVpc` (`Null sagemaker:VpcSubnets = true`). That is the **boundary's** copy of the
  statement, not the six persona sets' copy, and this step was written for the second — one intent, two
  objects (Lesson 33). Proven: the *statement* refuses a real off-VPC job, and the wording is
  attributable. Unexercised: whether a **persona session** meets the same refusal. Read from step 4's
  discovery, 2026-09-09.
- **1.1 — [user] Submit the refused job**: a processing job with **no** `VpcConfig`, from a data-scientist
  session in the Sandbox project. Read the refusal wording — it must name the policy.
- **1.2 — [user] Submit the accepted job**: the same job with the project's subnets and an allowed instance
  type. **From a persona session it cannot run**: `DataScientistAccess` grants no SageMaker create and no
  `iam:PassRole` (its one SageMaker Allow is `ReadSageMakerStatus`), so the attempt reads an implicit
  deny, *"no identity-based policy allows"*. The accepted half of the contrast is the project role's
  (1.3).
- **1.3 — recorded 2026-10-17 for the project role, from the trail.** Every `CreateTrainingJob` since
  2026-08-20 (six, the portal's notebook task) is refused *"with an explicit deny in a permissions
  boundary"* naming `awsds-sandbox-project-boundary`; 6i's four accepted `CreateProcessingJob` of
  2026-10-11 carry network isolation and both private subnets. The wordings are in the log. The persona's
  real attempt is still 1.1's.
- **1.3 — the persona's half by simulation, 2026-10-18** (Lesson 22). `iam simulate-custom-policy` over
  the set's three documents as Identity Center provisions them, resource `*`: a `CreateProcessingJob`
  with network isolation, inter-container encryption, a volume key and `ml.t3.medium` but no
  `sagemaker:VpcSubnets` is an `explicitDeny` matched by **`DenySageMakerJobsOffVpc` alone**; the same
  request with two subnets and a security group is an `implicitDeny` matching nothing; with no setting
  at all the four job denies match together, and at `ml.p4d.24xlarge` the ceiling alone. So the
  persona's copy of the statement refuses the off-VPC job by itself, and the persona has no accepted job
  to contrast it with. The simulator ignores `sagemaker:VolumeKmsKey` when the resource is a job's ARN,
  which is why the cases run against `*` (`lessons.md`, SageMaker processing jobs).
- **1.3 — [Claude] Record the contrast**: both wordings into the log. If the refusal names a different
  document than expected, the attribution is a contrast probe, not a re-reading (Lesson 24).

### 2. Make the house image selectable, and pull it across the account boundary

**Action:** register **`default-v0.1.1`** as a SageMaker AI image, attach it to the domain and select it
from the portal. **Why:** the image has sat in `awsds-prod-ecr-dev-env` since 2026-08-22 — rebuilt as
`default-v0.1.1` on 2026-09-08 by step 9.5 — and nothing has ever selected either. **Register the newer
one**, not `v0.1.0`: a domain pinned to a tag nobody rebuilds outlives the image it was chosen for.
**Explanation:** this is INT-01 and INT-17's only proof, and verification (vi) — *which call
makes the image selectable, does it survive a blueprint reconciliation, and does the cross-account pull
work at all* — is still open.

- **The image as registered, read 2026-10-18.** Version **9** is `default-v0.8.0-7c59998c` (alias
  `0.8.0`, `sha256:b788dbd9…`), `CREATED` at 2026-10-16 22:03Z by the pipeline's `register` (Stage 8).
  Both domains name `awsds-sandbox-dev-env` on both app types with no `ImageVersionNumber`, as Stage 8
  decision 7 left them on 2026-10-15, so the picker offers every version and a release writes no domain
  ([`dev-env.md`](../runbooks/dev-env.md) §B).
- **2.1 and 2.2 applied 2026-09-10, and 2.2 came back with a constraint that changes the step.**
  `terraform-live/sandbox/dev-env/` exists — rank 49 in `layers.py`, `[P]`, reading
  `production/registry/`'s state so no ECR URI is a literal — and holds the image
  `awsds-sandbox-dev-env`, version **1** against `default-v0.1.1`, two app image configurations
  (`-jupyterlab`, `-codeeditor`) and the image role. Two applies: the first was `6 to add` and failed on
  the two configurations; the second added them without the environment. Re-plan `No changes`,
  `make check` OK.
  - **The image version resolved the tag across the account boundary, and the digest is 9.5's.**
    `ImageVersionStatus: CREATED`, `ContainerImage` = `…@sha256:6916fc13…6d13`, which is the digest the
    2026-09-08 push recorded. A registered version is therefore frozen to a digest at creation, not to
    a tag.
  - **The `RoleArn` on `CreateImage` is load-bearing, measured rather than assumed.** Production's
    CloudTrail shows `BatchGetImage` and `GetDownloadUrlForLayer` on `awsds-prod-ecr-dev-env` from
    `userIdentity.type AWSAccount`, principal `<role-id>:SageMaker` — the role id of
    `awsds-sandbox-sagemaker-image`, this slice's own — with an AWS-internal source address. So
    SageMaker assumes the image role to read the repository at registration, the four ECR actions in
    its inline policy are the ones exercised, and `AllowConsumerAccountsToPull` is the other half
    (Lesson 28). The vendor's `AmazonSageMakerFullAccess` instruction is unnecessary here.
  - **`ContainerEnvironmentVariables` cannot carry `NO_PROXY`.** `CreateAppImageConfig` refused both
    configurations with `ValidationException … Member must have length less than or equal to 256`; the
    API reference gives the cap as 25 entries, 256 characters per key and per value, and the generated
    `NO_PROXY` is 50 entries and 1,442 characters. **This is the mechanism 2.2 and 8.4(c) both
    name**, so the delivery stopped being a choice between (b) and (c): decision due 8 was opened and
    **taken the same day — the `ENV` in the Dockerfile**, the list a dated literal there, with the
    rebuild owed and `./aws/devenv.py` reading the drift
    ([`runbooks/dev-env.md`](../runbooks/dev-env.md) §E). The four proxy variables were **not** delivered
    without the bypass list: with `.amazonaws.com` on the compute plane a missing `NO_PROXY` succeeds
    while losing `aws:SourceVpce`, which is the failure that does not announce itself (8.8's own
    finding, from the other end).
  - **The first version bump, 2026-09-11.** `default-v0.2.0` built and pushed (the recipe changed:
    the proxy environment, the apt and sudoers files, the second Python environment and its kernel),
    `image_tag` bumped, and the apply replaced the version — `1 to add, 1 to destroy`, re-plan `No
    changes`. Version **2** is `CREATED` against `sha256:b8f461da…`, the digest of that push, so the
    registration points at the bytes that were built rather than at a name. The order the bump needed
    is the runbook's §B, and two of its steps were learned here: the domain's apps must be gone before
    either `update-domain`, and **clearing `CustomImages` means sending `[]`** — a block sent without
    the key left both attachments untouched, which is the opposite of what a full-replace API would do
    and is now in `lessons.md`. **Re-attached on version 2 the same day**, and the read-back is exact:
    the live block equals the one that was sent, and against the detached block the only fields that
    moved are the two `CustomImages` — the domain `InService`, no `FailureReason`. The six steps ran
    in order; the picker now offers `default-v0.2.0` and a space started on it carries the proxy
    environment in the image.
  - **The attach ran the same day, by hand, and the block survived it.** `CustomImages` lives on the
    domain's user settings, which the `Tooling` blueprint provisions, and `UpdateDomain` replaces
    `DefaultUserSettings` whole (Lesson 60). Version 1 went into **both** app settings in one write
    (the user ran it; the CLI is fenced here): the domain came back `InService` with no
    `FailureReason`, and the before/after diff of the whole block showed only the two added entries —
    the `shared` mount, the idle settings, the storage ceiling and `AutoMountHomeEFS` all still there.
    `DefaultSpaceSettings` was read in the same minute and carries **no** `CustomImages` and no
    `CodeEditorAppSettings`, which makes it the control for the question 2.3 answers: whether a SMUS
    space reads the user-settings block. The Code Editor entry rides along **unexercised** — the image
    is JupyterLab-shaped by its Dockerfile, and whether a Code Editor space starts on it is unread.
    The recipe and both routes are the runbook's §C6.
- **2.1 — [Claude⚡] Register the image**: the SageMaker AI image and image-version resources in a new
  `sandbox/dev-env/` slice, `[P]` (registration is metadata), with the ECR URI and the `<flavour>-v<semver>`
  tag convention `docs/SMUS.md` owns. Add the `dev-env` rank in `layers.py` first. A hand apply, once:
  conventions §6 lists this slice as **pipeline-written** (Stage 8 step 1, INT-18), which takes it over.
- **2.2 — [Claude⚡] Attach it to the domain**: the app image configuration, carrying 6c step 5.6's proxy
  variables as `ContainerEnvironmentVariables` rather than baked into the Dockerfile.
  Necessary and not sufficient, measured 2026-09-08 (3.1): `ContainerEnvironmentVariables` sets the
  *process* environment, and two things in a working session never see it — **`sudo`**, which resets the
  environment before `apt` ever runs, and **the VS Code server** in a Code Editor app, which is a
  different app type and not covered by a JupyterLab image configuration. The deliverable therefore also
  carries two image-side files — `/etc/apt/apt.conf.d/01proxy` and a sudoers `env_keep` for the six proxy
  variables — and the Code Editor half is **step 8**.
- **2.3 done 2026-09-10, and it answers more than it asked.** The user created spaces from the portal
  and **both started on the image — JupyterLab and Code Editor**. So the picker reads the domain's
  `DefaultUserSettings`, with `DefaultSpaceSettings` carrying no `CustomImages` as the control, and the
  Code Editor half — attached on the same write and marked unexercised because the Dockerfile is
  JupyterLab-shaped — works. INT-17's fallback (iii), *the image can only be chosen per space*, is not
  needed: the choice is per domain, and this estate's domain is per project.
- **2.3 — [user] Select it**: create a JupyterLab space on the house image from the portal, and record
  whether it appears in the list without any further act.
- **2.4 — the before half read 2026-09-12; the after half waits on a reconciliation.** `./aws/studio.py`:
  `US-1`..`US-10` pass, the domain's `DefaultUserSettings` naming image version 4 on both app types. Nothing
  here provokes a reconciliation, so the diff is taken the first time one happens. **Re-read 2026-10-17:
  one happened and did not write the domain.** DataZone updated the environment's stack on 2026-10-11
  22:05:48Z through the provisioning role, and no `UpdateDomain` by a service followed; both domains still
  name the image with no version number. A reconciliation that rewrites the domain is still unseen.
- **2.4 — the reconciliation of 2026-10-11 attributed, 2026-10-18; it never reached the domain.** A person
  caused it: `UpdateProject` at 22:05:20Z from the portal, in `Data Governance`'s trail, by the project's
  creator through the domain execution role, with `projectProfileVersion: latest` and the ten user
  parameters as they stood, 28 s before the `UpdateStack`. The stack update created `CDKMetadata` and
  passed one resource through `UPDATE_IN_PROGRESS`, `ToolingUserRole`, whose one change was
  `elasticmapreduce.amazonaws.com` added to its trust policy (the second project's role, created
  2026-10-15, already carries it); the domain resource read `UPDATE_COMPLETE` with no call, and its
  template's `DefaultUserSettings` holds no `CustomImages` key. So a reconciliation writes the domain
  only when the template changes the domain's own properties, and that case is still unseen: no
  `UpdateStack` and no service-issued `UpdateDomain` since. The first project's stack had one earlier
  update, 2026-08-25, before the first attachment. `US-1`..`US-10` pass the same day.
- **2.4 — the trigger is a user's act, read 2026-10-30.** The release notes of 2026-10-26 name *Update project*
  as what adds `elasticmapreduce.amazonaws.com` to a project role's trust policy, the one change the 2026-10-11
  reconciliation made: the after half can be provoked from the portal when a reading is wanted, and it rewrites
  the domain only when the template moves the domain's properties, which `Tooling`'s does not for `CustomImages`.
  The `SageMakerAIDomain` blueprint writes `CustomImages` from the profile's parameters (decision due 15).
- **2.4 — [Claude] Read reconciliation**: `./aws/studio.py` before and after a blueprint reconciliation. If
  the selector is a blueprint-authored object it may be reset — verification (vi)'s second half.
- **2.4 — the after half read 2026-11-22, by the coordinating session.** Each of the six *Update project*
  presses after the image pin's apply ran an `UpdateDomain` that rewrote the domain's whole
  `DefaultUserSettings`. `./aws/studio.py` at 05:20:40Z and 05:32:20Z read every setting it judges the same
  after it: `US-5` and `US-7` pass on all nine domains and `US-13` on the six blueprint domains (the log).
- **2.5 done 2026-09-10: INT-01 measured, and the two principals are not one.** The registry account's
  CloudTrail carries the two spaces' pulls at 18:37:43Z and 18:38:31Z — `BatchGetImage` on
  `awsds-prod-ecr-dev-env`, `userIdentity.type AWSAccount`, principal
  `datazone_usr_role_<project>_<env>` (resolved by role id, not by name in prose) with session name
  `SageMaker`, **by digest** `sha256:6916fc13…`. Beside it, 17:05:37Z is the **image role** reading the
  same repository **by tag** at `CreateImageVersion`. So the tag is resolved once, at registration, and
  a space never sees it; and the D13 boundary on the project role does not stand in the way of an ECR
  read, which was the risk 2.3 was watched for. No KMS grant was needed, as the ECR-encryption page
  says.
- **2.5 — [Claude] Read the cross-account pull**: the CloudTrail record showing the Sandbox project role
  reading `awsds-prod-ecr-dev-env` — INT-01 measured rather than assumed.
- **2.6 — the `SageMakerAIDomain` pilot (decision 15 (b), 2026-10-30)**, in this order:
  1. **[Claude⚡, the user authorizing each]** `sandbox/sagemaker/` on `sagemaker-prereqs-v0.9.0` (planned
     2026-10-30: 2 to add, the configuration and its grant), then `data-governance/governance/` (1 to change:
     `experimentation`'s element at order 13, fourteen overrides, `enableRStudio` `true` locked); each re-plans
     `No changes`; `US-3` reads 14 configurations.
  2. **[user]** The console's enable wizard for the blueprint in Sandbox's account, read and cancelled
     (Lesson 39): every field it asks for beyond the configuration's. **Superseded 2026-10-31**: items 3 and 4
     measured the deploy itself, every field the wizard asks for included.
  3. **[user]** In `test-experimentation`, *Code spaces*: the entry that enables the environment, read before
     it is pressed, then enabled. The fallback is `datazone create-environment` with the profile's
     configuration id, as a contributor (Stage 17 1.5's path). The first press, 2026-10-30, ended
     `VALIDATION_FAILED` with the message `[]`, thirteen seconds after `CreateEnvironment` and with no call
     into Sandbox (the log). The discriminator run first: `enableRStudio` `false` in the profile
     **[Claude⚡]**, the failed environment deleted and the entry pressed again **[user]**. The portal lists a
     `VALIDATION_FAILED` environment nowhere and refuses a second with its name, so the deletion is
     `datazone delete-environment` as the infrastructure user in Sandbox, the identity of Stage 17 1.5's
     `create-environment` **[Claude⚡]**. Run 2026-10-30: the second environment ended `VALIDATION_FAILED`
     with `[]` as well, RStudio off and no call into Sandbox, so the licence is not the cause. The next
     discriminator is the API form with no configuration id and no user parameter, the template's defaults
     alone **[Claude⚡]**: a domain born points at the profile's overrides, to bisect; a third `[]` at the
     project, whose `Tooling` already holds a domain. Run 2026-10-30: the domain was born, and the cause is
     the image lists' form, the template's `name;config;version` where the service takes a JSON list of
     `ImageName`, `AppImageConfigName` and `ImageVersionNumber` (measured by an update of the living
     environment); the profile writes the JSON since. **Done 2026-10-30**: the press from the profile with
     its fourteen overrides bore `lab-sagemaker-ai-domain` (`d-odhynkcev3yw`, environment `c9ge4welc308pc`).
  4. **[Claude]** The readings, **taken 2026-10-30** (the log; the space `pilot-jupyterlab` on the pinned
     image, its app `InService` ten minutes after the pull from the Production registry):
     the environment's stack and the new domain through `describe-domain`
     (`CustomImages` naming `ImageVersionNumber` 11 on both app types, `DefaultResourceSpec`, idle 60/60/120,
     the volume 16/100, `VpcOnly` on the project's subnets and group, `HomeEfsFileSystemId`,
     `AppSecurityGroupManagement` `Service`, `RStudioServerProDomainSettings`); `US-1`..`US-10`; `./aws/vpn.py`
     `VP-3` against the service-managed groups; `release/versions.py references` keeping version 11; which
     domain the *Code spaces* page lists beside `Tooling`'s; a JupyterLab space on the pinned image; 2.4's after
     half, by construction.
  5. **Not taken: the user gave RStudio up on 2026-10-30, on the Posit Workbench licence's price** (the sitting's
     chat, relayed; confirmed in the item-5 session on 2026-10-31, the log). `enableRStudio` stays `false` and
     locked in the profile, and no licence, inline policy, EFS or service-managed group arrives. What a return
     would take, read 2026-10-31 before the decision reached that session (the log): the licence from Posit or AWS
     Marketplace as `Posit Team`, granted through License Manager in `us-east-1` within three business days of
     Posit receiving the account id and consumed in any Region, accepted in **`us-west-2`**'s console after
     *Start using AWS License Manager* (the service is unonboarded in Sandbox) as the infrastructure user or `AWS
     Control Tower Admin`, since `DataScientistAccess` holds no `license-manager:` action (four refusals in
     `us-east-1`, 00:02-00:07 UTC) and the Region ceiling refuses `ListReceivedGrants` there; the inline policy on
     the pilot project's role, AWS's JSON from the blueprint's admin page (the log carries it, validated); **a
     `license-manager` interface endpoint beside `sagemaker.api`**, which AWS's network page requires of a VPC-only
     RStudio domain, the RStudio apps running Posit's image with no proxy environment on a spoke with no default
     route, a `vpc-egress` group the catalog lacks; then `enableRStudio` `true` in the profile and the living
     environment updated through the portal's *Configure SageMaker AI domain* panel, whose template sets
     `RStudioServerProDomainSettings` with the project role, `AppSecurityGroupManagement` `Service`,
     `RStudioServerProAppSettings` `DISABLED` as the users' default and `HomeEfsFileSystemCreation` `Enabled`,
     none create-only in the registry's schema, every app deleted first and every existing profile left
     `DISABLED` until `update-user-profile`; then an RStudio space, its `CreateApp`s on `RStudioServerPro` and
     `RSessionGateway` and the checkout at `license-manager` in the trail, the proxy's log for Posit's names,
     `PRICING.md` §8's rows against the first bill.
  6. **The rollback**: the environment deleted from *Code spaces* by the owner (the domain goes with its stack;
     SageMaker retains the EFS home by default, a hand delete), then the name out of the three roster copies in
     one commit. `enableRStudio` cannot be turned off on a living domain.
- **2.7 — decision 16's sitting**, written 2026-10-30 for (a), the option the user chose on 2026-11-17;
  (b) and (c) take the steps named at the end. Nothing metered is up except where a step says so; every
  write is authorized in chat, and the other sessions on the machine are told before each apply.
  1. **[Claude] The readings every option needs**, read-only: (i) `ProjectS3Path` on a blueprint domain,
     the bucket's `shared/` root against `Tooling`'s project prefix: the projects bucket's policy and the
     project role's S3 grant on that prefix (`docs/SMUS.md` §S3, the D13 boundary), and Sandbox's trail for
     any object the service or a space has put under it; (ii) which domain the portal's automatic default
     space and the Query editor's app land in for a project with two domains, read from `CreateSpace` in the
     trail at the user's next visit to `test-experimentation`, no act of ours; (iii) `update-project` by the
     API from a session that is not the owner's, the infrastructure user's as a contributor, with the
     project's own parameters: a `DesignationPolicy` refusal, as `CreateEnvironment`'s on 2026-10-30, or an
     accepted update, which decides whether (a)'s release needs an owner per project or one call per project
     by the operator.
     **Read 2026-11-18 with nothing up** (the log). (i) The projects bucket holds the prefix
     `dzd-d8yrvx1ko7im6o/` alone, no object or version under the root `shared/`, and its policy only
     `DenyInsecureTransport`; the project role's object grant reaches `<bucket>/<domain>/<project>/*` alone
     (`DomainS3BucketPermissions`) and its list the whole bucket (`AirflowListDomainS3Permissions`, `TM-31`),
     so a blueprint domain's `ProjectS3Path` names a prefix its role lists and cannot read or write. (ii) is
     moot while no project holds two domains: the pilot's environment `c9ge4welc308pc` was deleted by
     `test-experimentation`'s owner from the portal on 2026-10-31 at 00:29 UTC, 2.6 item 6's rollback, its
     domain `d-odhynkcev3yw` with it; the reading moves to the first project step 2 gives a second domain.
     (iii), run 2026-11-18 on the user's word: refused, *"User is not permitted to perform operation:
     UpdateProject DesignationPolicy does not allow access."*, the project unchanged; an update by the
     project's creator, its owner, from the portal was accepted on 2026-10-11 (`SUP-168`). (a)'s release
     therefore takes each project's owner pressing *Update project*, or the operator made owner of each
     project, a membership its owner grants; one call per project by a contributor is refused.
  2. **[user] `eighth-experimentation` on the blueprint**, (a) and (b): *Code spaces → SageMaker AI domain
     actions → Create SageMaker AI domain*, the name alone. **[Claude]** `describe-domain` against the pilot's
     reading, the stack's parameters, `US-5` and `US-7` at six domains, two per project, `release/versions.py retire
     --dry-run`. `test-experimentation` and `app-etl-dev` take the same act, each holding its `Tooling`
     domain alone (step 1; `app-etl-dev` was created from `experimentation` on 2026-11-14).
     **Done 2026-11-18** (the log): the user's three presses from 18:16 to 18:24 UTC,
     `eighth-experimentation-ai-domain`, `test-experimentation-ai-domain` and `app-etl-dev-ai-domain`, each
     equal to the pilot's reading, each environment on the profile's element 13 (`ffd41bb5-…`); `US-5` and
     `US-7` `pass` on six domains, version 11 kept; `ProjectS3Path` the root `shared/` on the three, composed
     by the template from the bucket's ARN while a space's `shared` mount is the project's prefix
     (`SUP-379`). Step 1's reading (ii) is readable in each project until its *Update project*.
  3. **[Claude] (a)'s code**, one plan on `data-governance/governance/`: `enableSpaces` `false` locked in
     `tooling_parameters`, so `lake-publishing`'s concat goes and its element re-plans unchanged; the idle
     and EBS rows stay, inert on a `Tooling` that creates no domain; `SageMakerAIDomain` `ON_CREATE` in
     `profiles.tf`'s mode rule; order 13 kept; Stage 21's `RedshiftServerless`, order 14 while its switch is on, stays last and `ON_DEMAND`; `enableRStudio` `false` locked as written. `1 to change`. The apply is a reading of its own:
     `UpdateProjectProfile` refused `ToolingLite` `ON_DEMAND`, and whether it accepts a second `ON_CREATE`
     element after twelve `ON_DEMAND` ones is unmeasured; a refusal naming the order turns the change into a
     reorder, read against every environment's configuration id first, since the ids are what the living
     environments point at. **[Claude⚡]** The apply on the user's word; re-plan `No changes`;
     `get-project-profile`.
     **Written and planned 2026-11-18** on [pull request #322](https://github.com/felipenoris/AWS-DataScience/pull/322) (the log), merged with
     the apply (Lesson 69): `Plan: 0 to add, 1 to change, 0 to destroy.`, `experimentation` alone, its `Tooling`
     element taking `enableSpaces` as a seventh row and its `SageMakerAIDomain` element `ON_CREATE`, the
     fourteen configuration ids unchanged; with Stage 21's switch on, the same change and `RedshiftServerless`
     at 14, `ON_DEMAND`. **[user]** Right after the apply, *Workflows* and *Code spaces* opened in one Sandbox
     project: the portal refused Workflows in a `deployment` project whose `Tooling` locks `enableSpaces`
     `false` (*"Spaces are not enabled in this project profile."*, Stage 18, 2026-10-20) and reads the live
     profile with no *Update project* (Stage 17 7.2), so the apply alone may close the editor
     (`serverless-workflows.md` §A) in the three projects, unless the portal counts the blueprint's
     environment. A refusal is the user's to weigh against the revert, one apply from `main`, `1 to change`.
     **Applied 2026-11-18** (the log), on the user's word: the lock check `1 to change` at 18:44:31 UTC, the
     saved plan applied from 18:45:21 to 18:45:40, `0 added, 1 changed, 0 destroyed.`, re-planned `No
     changes`; `get-project-profile` reads `Tooling` and `SageMakerAIDomain` `ON_CREATE` and `enableSpaces`
     `false`, locked, in the resolved parameters too. `UpdateProjectProfile` accepted the second `ON_CREATE`
     element. *Workflows* opened in `test-experimentation` after the apply (the user), its `Tooling` stack
     never updated and still deploying `enableSpaces` `true`: the profile alone does not close the tool, and
     whether it counts the blueprint's domain is read after step 4's press and in step 5's project.
  4. **[user] *Update project* on the first project holding both domains**, after its step 2 (the pilot
     project was `test-experimentation` until its rollback, step 1), no space in its `Tooling` domain and none
     running (none in any of the three on 2026-11-18). **[Claude]** The stack `DataZone-Env-bi356s1sacz0cw`'s events: the domain
     resource deleted, or the deletion refused naming the user profile; `list-domains`; the project's page
     and *Create space* with one domain and no selector. A refusal has two exits, the user's choice: the
     user profile deleted by hand as the infrastructure user (`delete-user-profile`, one write, then the
     press again), or both `Tooling` domains kept empty under an `EXC` row, the selector as the residue.
     Each `Tooling` domain holds one user profile, the user's (read 2026-11-18, the log), so the press meets
     the refusal's case. **[user]** *Workflows* opened again after the press: with `enableSpaces` `false`
     deployed and the blueprint's domain left, a refusal stops steps 5 and 6 for the user's choice, the
     revert being a pull request that reverts #322, its apply, and the press again. **[Claude]** Step 1's
     reading (ii) from the trail, the portal's default space being `default-<user id>`.
     **Pressed 2026-11-18** on `test-experimentation` (the log): the stack re-deployed `enableSpaces` `true`
     with no resource changed, since the environment keeps the value resolved at its creation (`SUP-380`).
     The `Tooling` domain and its user profile stand, *Create space* offers both domains, and the portal
     looks for its default space in the `Tooling` domain alone (reading (ii)). Neither exit arises, and the
     living projects' second domain was the user's decision: **taken 2026-11-18**, both domains kept
     (`EXC-26`), a member creating a space in the blueprint's domain by choice.
  5. **[user] A throwaway project from `experimentation`**, created and deleted in the sitting: the blueprint
     `ON_CREATE` on a `Tooling` that exports no domain, the reading `upstream-releases.md` named on 2026-10-30.
     **[Claude]** The two stacks' order and parameters, `describe-domain`, then the deletion's residues (the
     log groups, `EXC-10`; no key, the project key being the account's). **[user] Then the application
     projects** `app-dbt-dev`, `app-ml-dev` and `app-genai-dev` (Stage 20 2.0, Stage 17 9.6 and 10.4), each
     born with the blueprint's domain alone, so none takes steps 2, 4 or 6: the user's order of 2026-11-18
     (the log). **[user]** Before the throwaway project's deletion, *Workflows* and *Code spaces* opened in
     it. Its `Tooling` holds `enableSpaces` `false` from birth, so it shows whether the tool and the
     portal's default space work with the blueprint's domain alone, as the application projects will. A
     refusal is the user's to weigh before those projects are created.
     **Run 2026-11-18** as `throwaway-6d` (the log): `Tooling` deployed 13 resources and no domain, and the
     blueprint's domain followed with step 2's parameters but for the project's ids and an empty
     `domainName`, which names it `SageMakerUnifiedStudio-<project>-<environment>-dev`, the `Tooling`
     domains' pattern. The user's space landed in it with no selector, the first space creating the user's
     profile; the portal looks for its default space there; *Workflows* opened, Stage 18's refusal not
     recurring (`SUP-160`). Nothing the application projects need was refused; the deployer's `ListTags`
     is refused on every blueprint domain (`SUP-381`). **Deleted 2026-11-18** by the user, the space at
     22:56 UTC and the project at 22:57: both stacks, the domain, the roles and the Access Grants location
     went with it; the log group, the prefix's seed files, the domain's Studio streams and the `IAM` user
     profile of the deleted role stayed (`SUP-165`). Step 5 done.
  6. **[user] *Update project* on `eighth-experimentation`.** Moot while `SUP-380` holds, the press retiring
     no `Tooling` domain (step 4). **[Claude]** The same readings as step 4;
     Sandbox at two domains, one per project; `US-1`..`US-10`. From here on, 6d's items owed with the
     environment up (5.1, 7.5 to 7.7) run on a blueprint domain's space, and so does a deploy from a space
     (`sagemaker-application.md` §D).
  7. **[Claude] The texts and the instrument**: `dev-env.md` (§O's fourth row, §B's release with the pin's
     step between `register` and `retire`, §C6 as the `Tooling`-domain route, §V), `versions.py`'s header,
     `docs/SMUS.md` §Custom images, `remote-ide.md` §V, `AWS_STATE.md` (an invariant: one SageMaker AI
     domain per Interactive project, the blueprint's), `US-13` in `./aws/studio.py` (each blueprint domain's
     `ImageVersionNumber` against the profile's pin and the newest `CREATED` version, the domains selected
     by their tag `AmazonDataZoneBlueprint`, since an unnamed one takes the `Tooling` domains' name, step 5), `docs/NETWORK.md`
     untouched: with RStudio off, no EFS and no service-managed group arrives. The texts the apply makes
     stale, read 2026-11-18: `docs/SMUS.md`'s profile paragraph (two `ON_CREATE` elements), its `Tooling`
     parameter table (`enableSpaces` `false`, locked) and its roster's `SageMakerAIDomain` and `Tooling` rows;
     `AWS_STATE.md`'s `SageMakerAIDomain` mode; `terraform-live/README.md`'s `sandbox/dev-env/` paragraph, the
     attachment being the profile's; `sagemaker-prereqs`'s roster comment, at the module's next tag. The
     `docs/SMUS.md` and `AWS_STATE.md` texts were written after step 3's apply on 2026-11-18; the README's
     paragraph waits on steps 4 to 6.
     **Written 2026-11-18**, after the user kept both domains in the living projects: `dev-env.md` §O,
     §B (the pin, *Update project* and `US-13` after `register` and `retire`, `retire` keeping every
     version a domain names, so its place in the pipeline holds), §C6 as the `Tooling` domains' route
     and §V; `docs/SMUS.md` §Custom images; `remote-ide.md` §V; `AWS_STATE.md`'s `INV-23` and
     `EXC-26`; `terraform-live/README.md`'s paragraph; and `US-13`, which read 5 `pass` and 3 notes at
     23:40 UTC. `versions.py`'s header is GitLab's copy (`gitlab/README.md`), so its change waited on a
     GitLab sitting, R1 of 2026-11-22 (merge request !15, `9e64c6e2`, and the mirror); `sagemaker-prereqs`'s roster comment, on the module's next tag.
  8. **The next image release exercises the procedure**: `register`, the pin's PR, the governance apply after
     the merge, *Update project* per project, `US-13` green. The owner's *Update project* moved all six
     projects' pins from 11 to 12 on 2026-11-22, and from 12 to 13 on 2026-12-04 after Stage 12 decision
     due 7's release (Stage 12's log); each `SageMakerAIDomain` environment was created after the
     profile's override (2026-10-30). It did not carry `Tooling`'s locked `enableSpaces` into an environment
     created before that override (`SUP-380`).
  Under (b): steps 1 and 2, then step 7 with both routes written and the `Tooling` domains' open entries
  kept. Under (c): 2.6 item 6, then the roster's three copies, the module's next tag, `sandbox/sagemaker/`
  (`2 to destroy`) and `governance/` (`1 to change`), `US-3` at 13.
- **2.8 — SageMaker Unified Studio's standard Spark path from a project's space** (`SUP-519`), written
  2026-12-04 at the user's request that the plan exercise the tool's standard path; decision 18 is its
  choice. The standard path is a notebook cell on the project's compute connection, `project.spark.fineGrained`,
  with no `%%configure`: the library composes the Glue interactive session from the project, its two log paths
  under the project's prefix. It held on 2026-11-14 in `test-experimentation`'s `Tooling` domain. From a
  blueprint domain's space the library composes the paths from the domain's `ProjectS3Path`, the bucket's root
  `shared/`, where no project role writes (`SUP-379`, the value 2.7 step 1 (i) read), and the session fails at
  start: the deviation decision 16 (a) brought to a notebook. A workflow's Glue job carries the workflow's
  arguments, a CloudWatch log prefix and no Spark log path (`sagemaker-application.md` §G), and is outside the
  step. `test-experimentation`'s deletion ([6f](stage-06f-data-governance.md) 10.2, decided 2026-12-04)
  follows steps 2 and 3.
  1. **[Claude] Which inputs the library reads for the two paths, and in which order**: the connection's
     properties, the space's metadata file, an environment variable, a file the image could write. Read in
     `sagemaker-studio-dataengineering-sessions` 1.3.25, the package the distribution's kernel runs
     (`SUP-519`): its wheel from PyPI, 339,177 bytes, a download on the user's word whose code is read and never
     run; otherwise the installed package, read from a space's terminal at step 2. The answer names decision
     18 (a)'s mechanism: the domain's value, or an input the house image sets.
     **Read 2026-12-04** (the log), from the wheel on the user's word: the space's metadata file's
     `AdditionalMetadata.ProjectS3Path` first, the variable `ProjectS3Path` where the file lacks the key, then
     the connection's `GlueDefaultArgument` configuration over both, then a `%%configure` cell (`SUP-519`). The
     image is no lever while the file carries the key; the domain's value and the connection's configuration
     are the two mechanisms step 3 measures.
  2. **[user] The standard path and the deviation, side by side**, in a Sandbox sitting on the base endpoint
     set: SB1 in [`promotion.md`](../runbooks/promotion.md) §N.12.1, on its one raise; alone, `make hub-up`
     then `make up ENV=sandbox ONLY=egress` (Stage 19's Spark read of 2026-11-14 ran on it, with `GROUPS=mwaa`
     for its deploy): in `test-experimentation`, a JupyterLab space in its `Tooling` domain
     (`EXC-26`) and one in its blueprint domain, both on the profile's pinned version. In each, from a
     terminal, `cat /opt/ml/metadata/resource-metadata.json`; in a notebook, `sagemaker_studio.Project().s3.root`;
     then a cell on `project.spark.fineGrained` with no `%%configure` and one statement,
     `spark.sql("SELECT 1").show()`, the session stopped by hand once it answers or fails (Lesson 81).
     **[Claude]** Each `CreateSession`'s paths in the trail and the session's state; the objects under the
     project's `dev/glue/`; the `DPUSeconds` (`SUP-368`). Expected: the `Tooling` space's paths under the
     project's `dev/` and the statement answered; the blueprint space's under `shared/` and the session `FAILED`
     at start, which reads `SUP-519`'s plain cell. The metadata files and `Project().s3.root` show where else
     the root reaches.
  3. **[Claude⚡] (a)'s two repairs in `test-experimentation`**, each on the user's word, in step 2's sitting.
     The connection's first, since it leaves the domain's value alone: `update-connection` on
     `project.spark.compatibility` with `configurations` holding its `GlueDefaultArgument`,
     `--enable-lakeformation-fine-grained-access` `false`, plus the two paths under the project's `dev/glue/`,
     the whole list, which the field replaces (Lesson 60), as a project contributor (`SUP-157`); **[user]** in
     the blueprint space, a new kernel and a plain cell on `project.spark.compatibility`. The domain's then:
     `test-experimentation-ai-domain`'s tag `ProjectS3Path` written to the `Tooling` domain's value,
     `s3://<bucket>/<domain>/<project>/dev`, a hand write against an object the blueprint's stack owns;
     **[user]** a new space in that domain and step 2's readings on `project.spark.fineGrained`, the metadata
     file first. **[user]** Then the owner's *Update project*, and **[Claude]** the tag, a new app's metadata
     file and the connection read again: a value the update writes back is undone by every release, since a
     release's pin reaches a domain by that press (2.7 step 8). If step 2 reads a metadata file without the
     key, the variable is the input, and a house image release that sets it is a third mechanism (`dev-env.md`
     §B).
  4. **[Claude] The record**: `SUP-519` and `SUP-379` with the readings, and decision 18's row. Under (a), an
     `EXC` row for the hand-written values, the six domains' tags or each project's two Spark connections, a
     write in each new project's sitting, and a check of them in `./aws/studio.py`; under (b), 2.7's texts again
     (`INV-23`, `EXC-26`, `dev-env.md`); under any, `sagemaker-application.md` §D and `glue-dbt-lineage.md`'s
     other Spark surfaces name the path a notebook takes.

### 3. Run a working session under the proxy

**Action:** install packages in five ecosystems, then read which door each call took. **Why:** 4.3 ran on
2026-08-23 against design A with a NAT and a DNS firewall, and every conclusion it drew about what has a
path was superseded twice. **Explanation:** what breaks under an explicit proxy is a different list, and it
is the one the environment will have. A denied name is a decision to take, not a failure to work around.

- **3.1 half taken 2026-09-08, on the stock image.** From a JupyterLab terminal with the variables
  exported by hand (2.2 is not applied): `pypi.org` **200**, `pip download requests` fetching index
  **and** wheel, `example.com` **403** — the allow-list enforced, not merely configured. **`conda` and
  CRAN refused by name** in the proxy's access log (`repo.anaconda.com`, `cloud.r-project.org`, both
  `TCP_DENIED`), which is **decision due 6's evidence**, taken from the network rather than from the
  package manager. A third source plane met the redirect trap: `github.com` answered `200`, the release
  tarball redirected, and `codeload.github.com` — on no plane — was refused in the same second, the same
  shape as `public.ecr.aws` → CloudFront at 6c 5.8. `apt` found a boundary the variables do not cross:
  `sudo apt update` failed with `Could not resolve archive.ubuntu.com` — a name that **is** on the plane
  — and failed identically before and after the export, because `sudo`'s `env_reset` drops `http_proxy`,
  so `apt` ran with a clean environment and resolved the destination itself. `sudo apt -o
  Acquire::http::Proxy=… update` then fetched **10.6 MB in 3 s**. The house image therefore owes
  `/etc/apt/apt.conf.d/` and a sudoers `env_keep` beside 2.2's variables — see 2.2. Still owed: `uv`,
  `Pkg` (Julia) and R were **not run**, and the reading belongs in the **house** image, where Julia and R
  are image-delivered, so the step stands narrowed to those ecosystems. The sitting is
  [`log-stage-06d`](../../log/log-stage-06d-unified-studio-remainder.md), 2026-09-08.
- **3.1 closed for `uv` and Julia, 2026-09-10, in a space on the house image.** `uv` is
  `/opt/conda/bin/uv` 0.12.5 (the base's, `gitlab/awsds/dev-env/base` section 3): `uv init` + `uv add pandas`
  resolved and installed **5 packages in 1.56 s** once the six variables were exported — and failed
  before that, which is the same reading 3.1 took on the stock image in another form. Julia 1.12.7
  from the baked depot added `InterestRates` with its four dependencies and precompiled them in 4 s,
  so `julia/packages.txt`'s shared depot serves a user's own `Pkg.add` as designed (the home depot is
  first in the search path, the shared one second). **R was not run**, and the decision below moved
  the ground under it: `r/conda-packages.txt` stays as it is (the user keeps conda for R), while the
  Python half became an environment of its own.
- **The image's Python layer was rewritten the same day, on the user's decision.** No package of ours
  goes into the distribution's environment any more and its default kernel is untouched: uv builds a
  **second, independent** environment under `/opt/awsds` on a uv-managed CPython, from
  `gitlab/awsds/dev-env/dev-env/python/pyproject.toml` and its committed `uv.lock`, and registers a second Launcher
  kernel (`awsds-python`, *Python (awsds dev-env)*). The list is seeded to the distribution's own
  library surface, and then **diffed against it**: `cpu.env.in` for SMD 4.3.0 names 71 packages, of
  which 30 were already covered and 6 are tooling rather than libraries. Of the 36 missing, 24 are
  the server-side half a kernel does not carry; the other 12 were added on the user's decision the
  same day — the S3 Access Grants boto3 plugin (this estate's own vending path, so its absence would
  make a notebook here reach the lake by a different door than the default kernel), the SMUS
  kernel-side integrations (`%%sql`, the project connection magics, the kernel wrapper, the headless
  execution driver, the Glue session magics, the Studio CLI) and the agent SDKs. **`python-gssapi`
  is the one left out**: it is `gssapi` on PyPI and publishes **no linux wheel**, so it would compile
  and would need `libkrb5-dev` in the image — a loss that costs only Kerberos'd Hive.
  Adding the twelve pulled `jupyterlab`, `notebook` and `jupyter-server` in transitively
  (`aws-glue-sessions` → `notebook`; the SMUS sessions package → `sparkmagic` → `notebook`): files on
  disk that nothing starts, since the server a space runs is the base environment's. Three measurements came out of writing it, all from `uv lock` on the laptop rather
  than from a build: **TensorFlow has no wheel past `cp313`**, which is what set the interpreter —
  the user kept the framework and moved the Python to **3.13** rather than the newest (and to the
  distribution's **3.12** on 2026-10-14, Stage 8 decision 13, from `default-v0.7.0`); the default
  PyPI `torch` pulls **3.03 GiB of `nvidia-*`** into a CPU image, so torch and torchvision come from
  PyTorch's CPU index; and `xgboost` pulls `nvidia-nccl` (241 MiB), so the dependency is
  `xgboost-cpu` — which is the same choice the distribution makes (`py-xgboost-cpu` in its own
  list). The set is **about 1.5 GiB** of wheels, against 4.7 GiB before the two CPU changes. **Sharing the distribution's packages was raised and refused the same day**: a venv inherits
  site-packages from its own interpreter, and reaching across to `/opt/conda`'s by hand imports until
  two trees hold one package — the distribution's pandas compiled against its numpy, loading ours,
  failing as `numpy.dtype size changed` in a notebook. Pinning to the distribution's exact version
  makes the modules loadable and does not fix the overlap; it only gives up the independent version.
  The estate therefore carries **two Python kernels in the Launcher** — the distribution's
  conda-based default and `awsds-python` on uv — and pays the duplication in image size. Nothing here
  is built yet: the rebuild is still owed, and it is the same one decision 8 owes.
- **3.1 closes, 2026-09-11: R was the last ecosystem and it is a refusal.** From a terminal on
  `default-v0.2.0`, `install.packages("R6", lib = "~/R/library", repos = "https://cloud.r-project.org")`
  failed while `download.file("https://pypi.org/pypi/requests/json", …)` in the same R process
  succeeded — the positive control that separates the name from R's plumbing. R needs no proxy
  configuration of its own: `capabilities("libcurl")` is `TRUE` with `download.file.method` unset, and
  libcurl reads the image's variables. The proxy log names the refusal —
  `CONNECT cloud.r-project.org:443 403 TCP_DENIED`, three times in one second, because R tries more than
  one index candidate — and `repo.anaconda.com` `403` beside it, the conda half, where `curl` reports
  `CONNECT tunnel failed, response 403` and `000`.
  - **R's own message names nothing.** It warns `cannot open URL '…/src/contrib/PACKAGES'` and then says
    *"package 'R6' is not available for this version of R"*, which points a reader at the R version
    rather than at the perimeter. Same refusal, two legibilities: the attribution came from the access
    log, never from the tool (Lesson 24).
  - **Decision due 6 is taken in full (the user, 2026-09-11): CRAN in, conda out.**
    `cloud.r-project.org` is added to `proxy_allow_sandbox` in
    [`hub-anchors.tf`](../../../terraform-live/production/networking/hub-anchors.tf) — 24 entries to 25,
    applied the same day (`0 to add, 1 to change`, parameter version 7 → 8, re-plan `No changes`,
    `DN-1`..`DN-4` green) and **proven from a space**: `install.packages("R6")` downloaded and built
    after the association re-rendered the host, with `200 TCP_TUNNEL` × 2 where the same address had
    read `403` fourteen minutes earlier. conda's
    two names stay off: the build plane is `open` and reaches them, and a solver run inside a space would
    move the distribution's own pins. What CRAN does not buy is the compiled half — it serves source
    packages, so `gitlab/awsds/dev-env/dev-env/r/conda-packages.txt` stays the delivery path for anything with C or
    Fortran in it.
- **Rust is read in a remote session, 2026-09-11, and it names an image defect.** `cargo` fetched
  `index.crates.io` (2.07 MiB) and `static.crates.io` (0.34 MiB) through the proxy while
  `rust-analyzer` ran, on plane entries that were already there. The extension then logged
  `can't load standard library, try installing rust-src` four times against
  `sysroot_path=/opt/rust/rustup/toolchains/1.98.0-…`: the image installs the toolchain with rustup's
  **`minimal` profile**, which does not carry `rust-src`, so the standard library is not indexed —
  completion, hover and go-to-definition for `std` are lost, and nothing else is. Fixed in
  `gitlab/awsds/dev-env/dev-env/Dockerfile` (`--component rust-src`), which means the **next build**; it is not
  repairable from a space, since `RUSTUP_HOME` is root-owned under `/opt` and a `sudo rustup component
  add` dies with the container.
- **3.1 — [user] Install packages** from a JupyterLab terminal, one ecosystem per command, and paste each
  result: `pip`, `uv`, `conda`, `Pkg` (Julia) and R. Read against the compute plane's list
  (`hub-anchors.tf`, `proxy_allow_sandbox`) before running, so a refusal is expected rather than
  diagnosed: `pip`/`uv` (`pypi.org`, `files.pythonhosted.org`, `astral.sh`), Julia (five `julialang` names)
  and Rust (`crates.io`, `rust-lang.org`) **are on it**; **`conda` (`repo.anaconda.com`,
  `conda.anaconda.org`) and CRAN (`cloud.r-project.org`) are not** — each is a `403` naming the host in
  the proxy's log, and a decision (due 6): allow the name on the compute plane, or record the loss and
  keep the ecosystem image-delivered (`gitlab/awsds/dev-env/dev-env/`'s premise). CodeArtifact needs no endpoint in
  Sandbox, since `.amazonaws.com` is on the plane and a call to it would cross the proxy; no space has made
  one, and Stage 7 decision 6 keeps CodeArtifact idle with no consumer.
- **3.2 done 2026-09-08, on two channels.** The instrument was `sts:GetCallerIdentity` rather than
  `aws s3 ls` — the call the session made — and CloudTrail carries **`vpcEndpointId`
  `vpce-0f5adbfef0071b8e5`**, confirmed as `com.amazonaws.us-west-2.sts`, with `sourceIPAddress` the app
  ENI and the project role's `SageMaker` session. The proxy's access log is the second channel and it
  reads by **absence**: not one AWS name in the session's window. The absence is decisive because
  `.amazonaws.com` **is** on this plane, so a failed `NO_PROXY` would have been *permitted*, arriving
  with neither `aws:SourceVpc` nor `aws:SourceVpce` — the failure ruled out is the one that succeeds.
- **3.2 — [Claude] Check the door each AWS call takes**: in the same session, `aws s3 ls` on the projects
  bucket must still show `vpcEndpointId` in CloudTrail — the proof that `NO_PROXY` kept AWS traffic on the
  endpoints and that the 4d defect shape has not returned.
- **3.3 done 2026-09-08 for this session; the step names the wrong instrument for half of it.**
  `./aws/proxy.py --on-host` reads the rendered planes and the host's `squid.conf` — `PX-1`, `PX-2`,
  `PX-3`, `PX-5` `pass`, `PX-4` its standing note — and carries no access log. The log is a CloudWatch
  group and was read directly: `filter-log-events` on `/awsds/prod/proxy` as `awsds-infra-prod`, nine
  lines, every one sourced from the app ENI. Both readings are in the log entry; repeating 3.3 needs the
  second command as well as the first.
- **3.3 — [Claude] Read what the proxy saw**: `./aws/proxy.py --on-host` for the session's access log.
- **3.4 — one component answered 2026-09-08, and the step did not list it.** The Code Editor's
  **extension gallery** does not honour the proxy, because nothing puts one in the VS Code server's
  environment: four `getaddrinfo ENOTFOUND open-vsx.org`, a **resolution** failure, which an
  explicit-proxy client never performs. The failing component is **AWS's own two extensions updating
  themselves at startup**, so this step's list is short by at least one. Broken out as **step 8**: the
  fix is a plane entry *and* a delivery mechanism 2.2 does not cover.
- **3.4 — half answered 2026-09-12, from 24 hours of the proxy log and the DNS Firewall log.**
  **Amazon Q honours the proxy**: every name its extension used arrived at Squid (step 10.1). **A Studio
  component in each space asks for the domain's own URL through the proxy**: `dzd-<id>.sagemaker.us-west-2.on.aws`
  was refused six times from six source addresses, one per space start — the documented shape (`on.aws`
  resolves, and has no endpoint), still decision due 6's. **What ignores the proxy** is `time.aws.com`,
  76 DNS Firewall blocks from the spaces as well as from the two probes an earlier sitting attributed them
  to; it is time synchronisation over UDP, which no HTTP proxy carries. **Not identified in either log:**
  the DataZone agent and the S3 Access Grants plugin, whose services have endpoints and so would leave no
  proxy line; their door is CloudTrail's `vpcEndpointId`, not read here.
- **3.4 closes 2026-09-18, and the reading is by source, not by name.** The two components the logs
  could not name both take a private door, read from CloudTrail with `sandbox/egress` down.
  **The DataZone agent uses `vpce-0af6db1ab91108db6`** from a space (19 calls, Boto3 and `aws-cli`,
  from `10.20.21.239` and `10.20.74.222`) while the browser makes the same APIs publicly from a
  laptop (31 calls, Mozilla and `aws-sdk-js` on `win32`). **`ListConnections` appears on both sides**,
  which is why a per-name reading answers nothing and the per-source one answers everything.
  **The S3 Access Grants plugin uses the account's S3 gateway endpoint**, `vpce-0cc3e139c1167ca83` on
  50 `GetDataAccess` events from six space addresses — an id read as an Access Grants interface
  endpoint until `describe-vpc-endpoints` named it, which also answers 6.1's (xix). Two other
  `GetDataAccess` shapes are neither: four arrive from `athena.amazonaws.com` service-side, and eight
  from laptops as the project role with no endpoint. Nothing here is an accepted loss: both components
  had an endpoint and used it.
- **3.4 — [Claude] Measure the SMUS components**: whether the DataZone agent, the S3 Access Grants plugin
  and Amazon Q honour `HTTP_PROXY` is **undocumented**. The reading settles it; anything that does not is
  either given an endpoint or written down as an accepted loss.
- **3.5 — [Claude reads, user decides] Take the one compute-side name with no private path**: Amazon Q
  Developer's second endpoint is `com.amazonaws.us-east-1.codewhisperer`, and the network-isolation guide
  marks it *available only in `us-east-1`* — a `us-west-2` VPC cannot consume it, even though the same table
  lists it as **required**. So in-space Q features either cross the **proxy** (an AWS-owned destination on
  the Sandbox list, a small widening) or they do not work. **Recommended: leave it out** until somebody asks
  for the feature. Record whichever way it goes; do not let it be discovered as a breakage.
- **3.6 done 2026-09-07; the two surfaces are in opposite states.** Measured against the Region's own
  catalog, all four names exist. **`logs` is already covered** — it has been in `vpc-egress`'s
  `core_services` since Stage 3, for another reason, so CloudWatch has an endpoint in every VPC.
  **Portal Query Editors has none, in any VPC**, and under design B that is no path at all: a feature
  that exists in the portal and fails on first use. Both spellings exist (`sqlworkbench`,
  `sqlworkbench-v2`) and which one the portal calls needs the feature opened, so it is recorded as a
  **named gap** rather than closed by adding both at 0.020/h for something nobody has used.
  `codeconnections.api` and `codestar-connections.api` both exist and are confirmed as **Stage 7's**
  input. **The gap does not exist for the Query editor** (decision due 2, read 2026-10-17): its 239
  `sqlworkbench` calls since 2026-09-12 came from the browser, none through an endpoint, and the editor
  answers with no endpoint in any VPC (6h, 2026-10-10).
- **3.6 — [Claude] Read the two portal surfaces the optional table names, before they are needed**: the
  **Portal Query Editors** (`sqlworkbench`, `sqlworkbench-v2`) and **CloudWatch** (`logs`). Under design B a
  portal feature whose endpoint is absent has no path at all; measuring which of the two the estate actually
  uses is cheaper here than discovering it in Stage 9. The `codeconnections.api` /
  `codestar-connections.api` pair from the same table is **Stage 7's** input, not this stage's — it is what
  open question 26's `gitConnectionArn` would need.
- **3.7 — answered 2026-09-12, both questions, each against a positive control.**
  - **The AL2023 mirror path: two hosts missed it.** On 2026-09-07 two build-plane hosts, `10.30.34.210`
    and `10.30.41.92`, sent the repository bucket `al2023-repos-us-west-2-de612dc2` to the proxy rather
    than to the S3 gateway endpoint — 77 `403`s, the day before the build plane went `open`. Since
    2026-09-08 no build host has sent it through the proxy, the 2026-09-12 builds included. And on
    2026-09-12 the Sandbox probe `probe-perimeter`, booted at 14:17:30Z, asked for **`cdn.amazonlinux.com`**
    and was blocked by the DNS Firewall, where `probe-peering`, booted the same second, resolved the
    repository bucket and took the mirror path. The boots are the controls that `dnf` ran.
  - **`lakeformation`'s endpoint serves no flow this estate has run.** Of 202
    Lake Formation events in Sandbox between 2026-08-19 and 2026-09-12, **none carries a
    `vpcEndpointId`**: credential vending for real lake reads (`GetDataAccess`, 2026-08-20) arrived
    service-side from `athena.amazonaws.com` and `glue.amazonaws.com`, SMUS provisioning from
    `datazone.amazonaws.com`, and the rest from an operator's laptop. A flow that would call it from a
    space — an engine vending its own credentials — has never run. Removing the endpoint is a slice edit
    and saves USD 0.010/h per AZ; **decision due 11**.
- **3.7 — [Claude] Answer the two Stage 3 questions**: whether anything misses the AL2023 mirror path, and
  whether `lakeformation` leaves the core endpoint list (verification (ix)).

### 4. Measure the workflow surface

**Action:** author a two-task workflow in the Sandbox project and read what it produced. **Why:** with
Development gone, **all** authoring happens in Sandbox and every workflow that reaches Production is
promoted from there. **Explanation:** nothing has confirmed that a Studio-authored workflow produces a
definition a pipeline can carry — no Workflows blueprint is enabled here, the synchronisation between
Unified Studio and MWAA Serverless is documented as a fact with no mechanism, and `start_date` *must be in
the future* at `CreateWorkflow`, so a YAML exported earlier fails at deploy. This was Stage 10's
verification (i), pulled forward because Stage 10's design now depends on it.

- **Step 4 was already exercised on 2026-08-27, and read on 2026-09-09.** Writing the log-debugging
  runbook required an inventory of log groups, and Sandbox holds
  `/aws/mwaa-serverless/dzd-<domain>-<project>/MyWorkflow-<epoch-ms>` — retention **`None`**, never
  expires. `aws mwaa-serverless list-workflows` returns **one workflow, `READY`**, created 2026-08-27,
  `TriggerMode: manual_only`. It **ran** twice and **failed both times**. Everything below is read from
  that run; nothing was submitted to produce it.
  - **4.1 is answered: nothing enables the surface.** It exists with 6a's **eleven blueprint
    configurations unchanged** — no `Workflows` blueprint, no capability prompt, no connection. A
    workflow was authored in the portal and the service created it. 6a's decision 5 does **not** re-open.
  - **4.4 is answered; the vendor's sentence is false for its role half.** The guide says every
    serverless workflow *"runs with its own execution role and worker"*. `RoleArn` is
    **`datazone_usr_role_<project>_<domain>`** — the **project user role**, with the session name
    `AmazonMWAAServerless`. There is no per-workflow role. A blueprint-authored role is inside the D13
    boundary's reach, and the run below proves that reach is real. D28 item 3's shape is *the project
    role*, not a service-created one.
  - **The run failed on this estate's own control, and the wording names it.** Both attempts:
    `AccessDeniedException … not authorized to perform: sagemaker:CreateTrainingJob … with an explicit
    deny in a permissions boundary: arn:aws:iam::<acct>:policy/awsds-sandbox-project-boundary`. The
    statement is **`DenySageMakerJobsOffVpc`** (`Null sagemaker:VpcSubnets = true`).
  - **A "notebook task" is a SageMaker training job.** `SageMakerNotebookOperator` executes the notebook
    by calling `CreateTrainingJob`, which is how a *compute* control reaches the *orchestration* surface.
  - **The portal emits `compute: {}`.** The definition's compute block is empty, so the operator supplies
    no `VpcConfig`, `sagemaker:VpcSubnets` is null, and the boundary denies. **Every default notebook
    workflow in this estate is dead on arrival**: 4.5's sharpest lint rule, and a Stage 10 input.
    `compute` has no subnet key, so the lint rule stands but no remedy inside the definition does — the
    block below is the measurement.
  - **4.6's network shape is measured, and it holds.** The workflow's own `NetworkConfiguration` carries
    **two subnets in two AZs** — `awsds-sandbox-private-usw2-az1` and `-usw2-az2`, this estate's own
    private tier — and one security group. The distinction to carry into Stage 10: the *worker* is
    VPC-attached by the service; the *job the worker submits* is not, and nothing sets it. Encryption is
    `CUSTOMER_MANAGED_KEY` on **`alias/awsds-sandbox-project`**, the blueprint-provisioned project CMK,
    not an AWS-managed key.
  - **One observation, not yet a finding**: `TriggerMode` is `manual_only`, the definition carries
    `is_paused_upon_creation: false`, and the run id is `scheduled__2026-08-27T00:00:00+00:00`. The
    workflow-level trigger mode and the DAG's own pause state are two different switches; which one the
    portal's *Run* button uses is unmeasured, and 4.2 is where to settle it. **Read 2026-10-10**:
    `get-workflow-run` reports that run as `ON_DEMAND`, so the `scheduled__…` id is Airflow's own label
    and not the service's run type (`list-workflow-runs` returns the type null). **Settled by 6i**: a run
    the user started with the portal's *Run* button reads `ON_DEMAND` (`Pzs3TlvfHhqOK6M`, 2026-10-11),
    under `TriggerMode` `manual_only`, and the DAG's pause key is ignored (the warning below).
  - **What step 4 owed is closed**: 4.2 by Stage 6i's four workflows of two and three tasks (2026-10-10/11);
    4.5 by D28's amendment of 2026-10-13 (class 2b) and Stage 8 step 5.6's rules, which `awsds-workflows
    lint` implements, the empty-`compute` rule becoming the refusal of `SageMakerNotebookOperator` by name
    (decision due 14); 4.6 by Stage 10 step 1.2; and 4.3 on 2026-10-18 (below).
- **The `compute: {}` fix was applied and the workflow re-run three times, 2026-09-10 (authorized in
  chat); the workflow still cannot run.** With `instance_type: ml.m5.large` and `volume_size_in_gb: 30`,
  the third run reached `CreateTrainingJob` and was refused by the same boundary, with the same wording,
  on the same role. The fix satisfies the only one of the boundary's five conditions the definition can
  express.
  - **Four of the five are not expressible in a workflow definition.** `compute` accepts
    `instance_type`, `volume_size_in_gb` and `image_details` — nothing else. Two independent sources, the
    decisive one being the code: `SageMakerNotebookOperator` delegates to
    `SageMakerNotebookHook.start_notebook_execution()`, whose whole contract is `domain_id`,
    `project_id`, `domain_region`, `input_config`, `output_config`, `compute`, `termination_condition`,
    `tags`, `execution_name`, `waiter_*`. **No `VpcConfig`, no `NetworkIsolation`, no `VolumeKmsKey`, no
    `InterContainerTrafficEncryption`.** `VpcSubnets` stays null and the other three stay unset whatever
    the YAML says.
  - **The refusal is attributable to no single statement** (Lesson 20). With the ceiling satisfied,
    **four** denies match the same call at once — `DenySageMakerJobsOffVpc`, `…WithoutNetworkIsolation`,
    `…WithoutInterContainerEncryption`, `…WithoutVolumeEncryption` — and AWS names the **policy**, never
    the statement. Separating them would need four contrast probes against a boundary nobody wants to
    amend four times.
  - **This is a decision, not a defect**, and it is the user's (decision due 14): (a) amend the
    boundary for this path — scope the four denies so the `AmazonMWAAServerless` session is out of them,
    a real widening of D13's compute perimeter; (b) **do not use the portal's notebook operator** —
    orchestrate from Stage 10's own DAGs with an operator this repository controls, which can pass a
    full `VpcConfig`, and treat *Workflows → notebook task* as a portal feature this estate does not
    offer; or (c) record the loss.
    **Recommended: (b)** — it keeps the boundary intact, and Stage 10 was already going to author its own
    DAGs. **Taken as (b) by the user, 2026-10-10**, with `PythonOperator` and `BashOperator` to be
    explored in the implementation (decision due 14).
  - **The service warns on every update**: `Warnings: ["ignored attributes: is_paused_upon_creation"]`.
    That half-settles the observation above: the definition's pause key is **ignored**, so it is not what
    produced the `scheduled__…` run id.
  - **The scope is the whole estate, not this object.** The refusal is on the **project role** under the
    **project boundary**, and every Sandbox project gets both from the same blueprint: this is **every
    SMUS workflow whose task is a notebook execution, in every project here**, reproducible by
    re-authoring in the portal. **Other task types**: a query book or a visual ETL task is unmeasured,
    and the documentation read 2026-10-13 schedules both as a training job ([`docs/SMUS.md`](../../SMUS.md),
    the workflow surface); a portal-authored `S3CopyObjectOperator` task finished
    `SUCCESS` as the project role (`simple-s3-copy`, 2026-09-10, read 2026-10-10 in the log's sixteenth
    sitting). Everything else on the surface works: authoring, versioning,
    triggering, logging, the workers' network and the identity (4.1, 4.4, 4.6). One act fails, the
    notebook becoming a training job. The worker is VPC-attached by the service; the job it submits is
    not, and no operator parameter could attach it.
  - **Provenance**: four runs, four definition versions, the pre-change S3 `VersionId` and the reading
    that every run is two attempts are in the
    [log](../../log/log-stage-06d-unified-studio-remainder.md)'s eighth sitting, read back from the API.
    The sixteenth sitting narrows the last: a failed task is retried once, and the successful run has
    one attempt.
- **4.1 — [user reads, Claude records] Find what enables the surface** — the vendor pages narrow it
  (read 2026-09-07): the **`Workflows` blueprint creates a provisioned MWAA environment**, the shape D7
  amended away, so enabling it is the *wrong* act; the user guide says SMUS *"supports serverless
  workflows powered by MWAA Serverless"* as a project capability and names no blueprint for it. **[user]**
  Open *Workflows* in the Sandbox `experimentation` project and read whether a **serverless** workflow can
  be created with 6a's eleven configurations unchanged; if the portal asks for a capability, blueprint or
  connection first, record its exact name. **[Claude]** Record the answer in `docs/SMUS.md`'s roster — it
  decides whether 6a's decision 5 re-opens.
- **4.2 — [user] Author a two-task workflow** in the Sandbox `experimentation` project. **Run by
  [Stage 6i](stage-06i-sandbox-orchestration.md) (2026-10-10/11)**: four workflows of two and three tasks
  in the Sandbox project, kept at its close.
- **4.3 done 2026-10-18: the lint refuses every portal-saved definition, for the project's own values.**
  6i's four workflows, read with `get-workflow` and fetched from `DefinitionS3Location` (the object equals
  `WorkflowDefinition`; no `VersionId` on any of the four), through `awsds-workflows lint` at `3c1708e`,
  the commit `app-etl`'s pipeline pins. In authoring mode all four fail the `projeto` rule on the domain
  id and `smus-projects`, and the two processing workflows on `datazone_usr_role_` too; `--promoted`
  adds the `AmazonDataZoneProject` tag and, for those two, the code input under the project's `shared/`.
  No other rule fires: no `start_date`, `retries` on every task, and the processing job carries the five
  settings. The portal saves a definition with its values filled in, so the definition a pipeline can
  carry is the application repository's, in the CLI's notation (D41), and the portal's copy is never
  promoted; the same lint passes `examples/app-etl/` (`ok: 6 arquivo(s)`). The `imagem` rule accepts `awsds-prod-ecr-dev-env` by digest unless `--image-repository`
  names the application's repository. The readings are in the log.
- **4.3 — [Claude] Read the definition**: `aws mwaa-serverless list-workflows` / `get-workflow` as
  `awsds-infra-sandbox-1`; fetch `DefinitionS3Location` and run the YAML through D28's promotion lint.
- **4.4 — [Claude] Read the run's identity** from CloudTrail: the vendor says every serverless workflow
  *"runs with its own execution role and worker"*, so the expected reading is a **per-workflow role SMUS
  creates** — D28 item 3's shape arriving from the vendor's side. Record the role's name and who authored
  it: a blueprint-authored role is inside the D13 boundary's reach, a service-created one is not.
- **4.5 — [Claude] Extend the lint, into Stage 8**: reject project-scoped references (connection names,
  notebook ids, `datazone_usr_role_*`), rewrite `start_date` at deploy time, enforce the operator
  allow-list, cap `execution_timeout` at 3600 s, and pin `DefinitionS3Location.VersionId`. Add artifact
  class **(2b) operator code package** to D28 — Python and Bash operators carry a code archive the six
  classes do not name. The vendor page confirms both operators and the archive (added 2026-08-17, read
  2026-10-10): the workflow's `Code` object, versioned with the definition.
- **4.6 — [Claude] Carry the network shape forward to Stage 10**: the workers' documented private-routing
  shape (two private subnets in **two AZs**, no NAT and no IGW route, interface endpoints for `logs`,
  `monitoring` and `kms`, a self-referencing security group) is what Stage 10 builds in `VPC-Workloads`.
  Note the two-AZ requirement as a **named D9 exception with a price**, and treat the guide's
  "outbound deny-all NACL" line as a claim to verify at build time rather than to copy — a stateless ACL
  denying all egress would break the endpoints it sits in front of.
- **4.7 — [user; Claude] Measure the native notebook run** (decision 17, `TM-34`). The run is another
  API than the operator decision 14 refused: `datazone:StartNotebookRun`, with a compute, a network and a
  timeout (the API reference, read 2026-11-17), behind the portal's *Run in background*, a notebook's
  schedule, one Scheduler schedule each, and the Workflows *Notebook Operator* and *Notebook Sensor* (the
  user guide's page on scheduled runs, read 2026-11-17). Its `networkAccessType` takes
  `PUBLIC_INTERNET_ONLY` or `VPC_ONLY`; in Sandbox no statement names the action, and the quota
  `L-85C9EC5A` at 0 is what holds it ([`docs/SMUS.md`](../../SMUS.md), the querybook compute). **First,
  with nothing up**: decision 17 taken and the control it names applied; then [user] `L-85C9EC5A`
  requested at 15 and the querybook pair `L-F63F402C` and `L-B3401D17` at 5, which brings the querybook
  back. **In a Sandbox sitting** after the increase: [user] in `eighth-experimentation`, one run of a small
  notebook in the background, one schedule and one workflow with the *Notebook Operator*; [Claude] reads
  in the trail what each calls (`StartNotebookRun` or `CreateTrainingJob`), as which role and session,
  with the `networkConfiguration` the portal sends, then a run the project role starts from a space with
  `PUBLIC_INTERNET_ONLY`, expected refused by decision 17's control. If the runs land in the VPC, Stage 8
  5.6's lint learns the native operator's name and Visual ETL's schedule is read again on the same path.
  What a background run bills is read in the bill (`UnifiedStudio:Notebook-sc.t3.medium`, 0.050 USD/h,
  [`PRICING.md`](../../PRICING.md) §8).
  **Read 2026-11-18 with nothing up** (the log): DataZone's service reference (v1.5) gives `StartNotebookRun`
  no condition key and no resource type, and no key of the service names a network, a VPC or a subnet, so no
  policy condition can pin `VPC_ONLY`. The API takes `networkConfiguration` as optional, `networkAccessType`
  `PUBLIC_INTERNET_ONLY` or `VPC_ONLY` inside it (`vpcId` required with the latter), and no AWS page states the
  default or that the domain's VPC overrides a request. The domain-level VPC the user guide names is, in
  Sandbox, the `VpcId`, `Subnets` and `AZs` every blueprint configuration carries (`sandbox/sagemaker/`), read
  the same day. Whether it binds a run that asks for `PUBLIC_INTERNET_ONLY` is the negative's answer alone,
  and the negative needs the quota: the order of the two is the user's (decision 17).
  **Read 2026-11-19 with nothing up** (the log): AWS raised the quota with no request. `L-85C9EC5A` reads
  15, its default, in Sandbox, Staging and Production, and the querybook pair `L-F63F402C` 10 and
  `L-B3401D17` 5; the only requests on record are Sandbox's of 2026-09-13, closed 2026-09-24, and none of
  the code's 81 `sc.*` quotas reads 0 any more. The targets' deny on every session of the project role,
  decision 17's, is written the same day in `<env>/studio/notebook-run.tf` and applied in both targets at
  16:57 UTC. In Sandbox the runs and the negative come first, in the combined Sandbox sitting (the block
  after step 10), before any deny there: decision 17 (a) as it stands, the user's choice the same day.

### 5. Prove the lifecycle

**Action:** observe idle shutdown and run the teardown. **Why:** idle shutdown and `make down`'s app sweep
(`scripts/down-studio-apps.py`) are D11's promise for the most expensive thing in the estate. **Explanation:**
both fire, read from the trail (5.1, 5.2); what no reading has given is the idle threshold, since a
deletion time is not the length of the idle interval.

- **5.1 half observed 2026-09-09, unasked, on both spaces.** While reading 8.8's in-space proof:
  `AWSServiceRoleForAmazonSageMakerNotebooks` deleted the JupyterLab space's app at 20:40:30 −03 and the
  `editor` Code Editor app at 20:47:20 −03, `FailureReason` null on both; the Code Editor app had run 63
  minutes. The **threshold** stays unanswered: neither app was watched against its configured value, and
  one deletion time is not the measurement of an interval. The step stands for that half. By 2026-10-17
  the same role had deleted 23 apps since 2026-09-12, so the mechanism fires routinely; the threshold is
  still unread.
- **5.1 — [user] Observe idle shutdown**: leave a space idle past its threshold and read the app's
  disappearance (verification (x)'s second half).
- **5.1 answered 2026-11-19 from retained logs** (the log). The domains' `IdleTimeoutInMinutes` is 60,
  60 to 120 allowed per space. The service-linked role's `DeleteApp` followed a space's last terminal by
  60 min 08 s, and another app's start by 60 min 18 s while a portal tab saved `/.aws/` files 29 times in
  the hour, which the idle monitor does not count as activity. The threshold is 60 minutes, and the step
  needs no sitting.
- **5.2 — read from the trail 2026-10-17, half of it.** Ten of the fifteen endpoint teardowns since
  2026-09-12 follow the infrastructure user's `DeleteApp`, 1 min 57 s to 9 min 28 s before the first
  `DeleteVpcEndpoints`; in the other five no such call appears, twice because the project role had
  deleted its own apps. Whether an app was left running is not readable from the trail, so `US-10`
  after a teardown is still the reading.
- **5.2 done 2026-10-18, on the last teardown, by two channels** (verification (xi)). On 2026-10-16 the
  sweep at 21:15:48-21:15:59Z made `ListDomains`, `ListApps` and two `DeleteApp` calls, the two apps
  still running, and no other SageMaker write; the first `DeleteVpcEndpoints` followed at 21:18:52Z. That
  day 12 apps were created and 12 deleted: 7 by idle shutdown, 3 by the project roles from the portal, 2
  by the sweep. `US-10` read zero running apps on 2026-10-18 at 19:50Z, and the trail holds no
  `CreateApp` after 21:15:57Z on 2026-10-16, so the zero is the teardown's. The readings are in the log.
- **5.2 — [user] Run the teardown**: `make down ENV=sandbox` deletes every running app and touches nothing
  else; `US-10` reads zero running apps (verification (xi)).
- **5.3 — done 2026-09-12**, into [`conventions.md`](../conventions.md) §5.1 as a table of owner, layer,
  cost at rest and what `make down` does. **A space is not `[E]`**, against this step's own wording
  below: it holds a home directory, the `RemoteAccess` flag and a project's S3 connection, and it bills
  **USD 0.112 per GB-month** of its volume at rest, app stopped (`UnifiedStudio:VolumeUsage.gp3`,
  measured the same day) — 56 GB and USD 6.27 a month across that day's three spaces.
- **5.3 — [Claude] State the layers**: which Studio objects are `[P]` (the domain, the profiles, the
  configurations, the registered image), which are `[E]` (spaces, apps, jobs) and what `make down` may
  never touch — into `conventions.md` §5.1.
- **5.4 answered 2026-10-09, in [6h](stage-06h-redshift-connection.md)'s sitting.** A Sandbox `up` through
  `scripts/slices.py`, the path `make up ENV=sandbox` takes, ran with both hub hosts stopped and refused,
  printing `awsds-prod-proxy stopped i-…  <-- this one` ([`log-stage-06h`](../../log/log-stage-06h-redshift-connection.md),
  2026-10-09). Since [6g](stage-06g-access-by-identity.md) decision 2 the guard refuses on the proxy
  alone: a stopped VPN host is printed and refuses nothing (D39), so the step's *naming the stopped
  host* holds for the proxy, and the hub's other host never blocks a spoke.
- **5.4 — [user] Exercise the hub precondition**: `make up ENV=sandbox` must refuse while 6c's hub hosts are
  stopped, naming the stopped host. This is the first exercise of 6c step 7.2 from a Studio session, and the
  first time INT-21's availability cost is felt deliberately rather than discovered.

### 6. Close the open verifications and the log-group residue

**Action:** answer the seven rows the old stage left open and restate the SMUS document. **Why:** each names a
claim nobody has measured. **Explanation:** closing them makes the environment's description true rather
than intended.

- **6.1 — three of the seven answered by reading, 2026-09-18.** **(xiv) the blueprint's manage-access
  role is a Lake Formation administrator**: Sandbox's `DataLakeSettings` names three admins, the
  declared `InfrastructureAccess` plus `awsds-sandbox-smus-provisioning` and
  `awsds-sandbox-smus-manage-access`, neither written here — open question 24's other half, and
  `DL-13` is what notices it moving. **(xv) a blueprint-created database arrives without
  `IAMAllowedPrincipals`**: both default-permission lists are empty and `IAM_ALLOWED_PRINCIPALS` holds
  nothing on `mydatabase`, `default` or the project table, so Stage 5a's clearing holds for what the
  portal creates. **(xix) an S3 call from a project subnet presents `vpce-0cc3e139c1167ca83`**, the
  account's S3 gateway endpoint, measured on every `GetDataAccess` from a space. Read in the same
  call and recorded because nothing else names them: `AllowExternalDataFiltering` false, and
  `Parameters` carrying `CROSS_ACCOUNT_VERSION: 4` and `SET_CONTEXT: TRUE`. **(iii) answered 2026-10-17
  by reading**: both SageMaker domains, the second project's included, are `VpcOnly` on one subnet in
  `usw2-az1` and one in `usw2-az2`. **Still owed: (viii)'s flow-log half, which entries of AWS's list a
  running space exercises (its first half, a `VpcOnly` space starting on the endpoint set, is every start
  since 2.3); (xvi), which needs a
  subscription and belongs with [6f](stage-06f-data-governance.md) step 2.2; and (xvii), which is an
  attempt rather than a read.** (xvi)'s cross-account shape was read by Stage 18 7.2 on 2026-10-22, a
  Staging project's table subscribed from `test-experimentation`: [`docs/SMUS.md`](../../SMUS.md), "A
  deployment project in a `Workloads` account".
- **6.1 (xvi) answered 2026-11-22 by [6f](stage-06f-data-governance.md)'s 2.2 and 4.3**, read on 2026-11-23
  from [6f's log](../../log/log-stage-06f-data-governance.md): the owning project's role grants `SELECT` on the table to the consumer account's `IAMPrincipals` under `context.datazone.projectId=="<consumer project>"`, no grant option, and the consumer project's role creates a resource link and grants `DESCRIBE` on it under the same condition; the manage-access role makes no call, and across accounts the grant carries `CROSS_ACCOUNT_VERSION` `5` with no RAM or Glue policy call.
- **6.1 (viii)'s JupyterLab half answered 2026-11-19 from the flow log's 30 days** (the log). Of ten app
  sessions from 2026-10-25 to 2026-11-15, nine reached the `datazone`, `sagemaker.api`, `sts`, `athena`
  and `glue` endpoints, the S3 gateway and the proxy, the tenth the proxy and S3 alone; four reached
  `airflow-serverless`, one `ssm` and `ssmmessages`. None reached `ec2`, `ec2messages`, `kms`, `logs`,
  `secretsmanager`, `sagemaker.runtime`, `studio`, `ecr.api`, `ecr.dkr`, `lakeformation` or `s3tables`,
  each created at every raise. The Code Editor's half is read in the combined Sandbox sitting.
- **6.1 — [Claude and user] Answer iii, viii, xiv, xv, xvi, xvii and xix**: the two-AZ blueprint acceptance;
  a VPC-only space starting on the endpoint set under design B; whether the blueprint's manage-access role
  must be a Lake Formation administrator (open question 24's other half); whether a blueprint-created
  database arrives without `IAMAllowedPrincipals`; the shape of the grant the portal writes when it fulfils
  a subscription; whether `datazone:Get*` reaches `GetEnvironmentCredentials` (open question 20, with the
  vend attempt 2.5 never made); and which `aws:SourceVpce` an S3 call from a project subnet presents now
  that the account's gateway endpoint is the only candidate.
- **6.2 — answered 2026-09-12, and both halves are negative.** The group 6a created on purpose,
  `/awsds/sandbox/studio` with 30-day retention, holds **0 bytes and no stream**. The apps write to AWS's
  default group, **`/aws/sagemaker/studio`, 13.6 MB with no retention at all** — the never-expiring group
  6a's step exists to avoid — with streams named `<domain>/<space>/<app type>/default` and `PostStartup`
  and `ServerExtension` children. And **no running-app metric exists to alarm on**: CloudWatch lists no
  SageMaker namespace in Sandbox. That reading looked at the `AWS/SageMaker` namespace alone:
  `AWS/Usage` `ResourceCount` (`Service=SageMaker`) counts running apps per type (Stage 12 1.1, read
  2026-10-18), and since that day `sandbox/observability/` alarms at 80 % of the quotas for JupyterLab on
  `ml.t3.medium` and `ml.t3.large`, Code Editor on `ml.t3.large` and processing on `ml.t3.medium`. The
  log-group repair is a decision rather than a reading — **decision due 12** — and it is `AWS_STATE.md`
  `EXC-10` until then.
- **6.2 — [Claude] Finish the log groups**: confirm the named group receives the apps' output and that a
  running-app metric exists to alarm on; `9.1` created the groups and never read one.
- **6.3 done 2026-09-18.** [`docs/SMUS.md`](../../SMUS.md)'s preamble block of corrections is
  dissolved into the body, and three sections replace it: **the workflow surface** as step 4 measured
  it (nothing enables it — the eleven category-1 configurations already provide it, which makes the
  roster's "separate surface" claim false; MWAA Serverless; two attempts per run; a Notebook task is a
  `CreateTrainingJob` that meets the boundary's copy of the deny; `update-workflow` is a full
  replace), **the CI/CD tool as an exporter** with the pipeline as the deployer, and **the catalog
  surface** carrying what 6f's first readings found about the SMUS objects themselves. The
  `Workflows` blueprint row was corrected where it still said the serverless surface waits on
  Stage 10. [D41](../decisions/D41-sagemaker-application.md) (2026-10-15) changed the CI/CD tool's
  section: the CLI deploys an application between the Sandbox projects and makes the bundle, the pipeline
  creates the workflow from the bundle in Staging and Production (D41 item 2, which
  [Stage 18](stage-18-staging-deployment-project.md) measured against its alternative and the user kept on 2026-10-22), and the section
  is `docs/SMUS.md`'s *The CI/CD tool deploys between projects*.
- **6.3 — [Claude] Restate the SMUS document**: `docs/SMUS.md` for one associated account, one project
  profile, the workflow surface as measured in step 4, and the CI/CD tool as what D41 makes it — the
  deployer between the Sandbox projects and the bundle's maker, never a deployer into a Workload account
  while D41 item 2 stands.

### 7. Open the remote-IDE channel

**Action:** connect a VS Code on the laptop to a Sandbox space and read both perimeters the connection
crossed. **Why:** [`objectives.md`](../objectives.md) asks for it in one clause and every artefact built for it
is a **deny** ([1c](stage-01c-preventive-policies.md) withholds `StartSession` from the `Interactive` document
alone; [6a](stage-06a-unified-studio.md) step 3.2 put two tag-scoped denies into the persona sets) — nobody
has ever made the call. **Explanation:** the endpoints are already there (7.1 and 7.2, 2026-09-07). What
decides everything else is **which connection method the estate adopts**, because the method decides which
principal calls `sagemaker:StartSession`, and so which perimeter applies:

| method | who calls `StartSession` | the 6a pair |
|---|---|---|
| **1 — deep link** from the portal | the **project role**, from the **browser** — measured 2026-09-10 19:37:27Z: a Chrome user agent and the laptop's own public address, refused only by `ValidationException … does not have remote access enabled` | never evaluates |
| **2 — AWS Toolkit** | the **project role**, from the client — measured 2026-09-11 16:02:15Z and 16:02:28Z: `aws-sdk-js` on `win32`, the laptop's own public address, role session `<idc-user-id>@<env-id>` with `sourceIdentity` the same id. The Toolkit signs in to the **domain**, so it never holds persona credentials | never evaluates |
| **3 — SSH `ProxyCommand`** with a persona profile | the laptop's credentials (the persona) — **unmeasured**. The sets hold no `Allow`, so the expected outcome is an access-denied that is *not* the deny pair | evaluates, and denies every space |

**Methods 1 and 2 carry readings; method 3 is the only prediction left.** Both measured methods put the
**project role** in front of the call, from the user's own address, which is the answer 7.2 was written
to get — and the reason neither of the estate's two controls is exercised by this channel.

**The tunnel is required by neither method that was tried** (measured 2026-09-11). The call is the
project role's, made by the client from its own public address; the data channel is a
`wss://ssmmessages.<region>.amazonaws.com/v1/data-channel/…` URL the client dials itself, so no proxy
variable has to reach any process tree and Lesson 55's timeout never arises. **The space side is
indifferent**: it needs 7.1's endpoints, which exist, and nothing else; five since `vpc-egress-v0.20.0`
(2026-12-03) left `sagemaker.runtime` and `sagemaker.studio` out, neither having carried a connection. D39 removed the requirement
that the channel carry a VPN term, so what is left to decide is the connection method and whether the
file channel is acceptable (decision due 4). The *whose space* instrument needs no Identity Center
*attributes for access control*: a condition on the **D13 boundary** keyed on `aws:SourceIdentity`, since
the role session carries the Identity Center user id and the space carries the same id in
`OwnershipSettings.OwnerUserProfileName`.

- **7.1 done 2026-09-07: nothing to add on either side.** **Space side** (the SMUS admin guide's
  isolated-VPC table, eight rows): `sts`, `ssm`, `ssmmessages`, `sagemaker.studio`, `sagemaker.runtime`,
  `sagemaker.api`, `datazone` — **all seven already in `sandbox/egress/`** (`sts` in the core list, the
  rest in `extra_services`); `datazone-fips` is a compliance variant nobody needs. The SageMaker AI
  guide's private-subnet page adds only `ssm` + `ssmmessages` *"to the standard set"*; **`ec2messages` is
  on neither page**, so 6c step 5.5's trio was two-thirds this channel's answer and the third serves the
  probe hosts. The module's endpoint policy already carries the vendor's recommended
  `aws:PrincipalIsAWSService` branch (`AllowAWSServicePrincipals`), so the space's SSM registration —
  an AWS service principal with no org id — passes statement 2 instead of dying at statement 1. No slice
  edit, no lead time. **Laptop side** (the SageMaker AI guide's local prerequisites): `ssm`,
  `ssm…api.aws`, `ssmmessages`, `ec2messages`, plus `api.sagemaker` for the `StartSession` call Methods 2
  and 3 make locally — all on the tunnel plane, which is **`open`** since 2026-09-07, so nothing to add
  there either. What remains is whether each program **honours the proxy**. `aws` does (botocore).
  `session-manager-plugin` — read from its source, not measured — dials with gorilla's
  `websocket.DefaultDialer`, whose `Proxy` is `http.ProxyFromEnvironment`: it honours `HTTPS_PROXY`
  **when the variable reaches its process**, which is the catch 7.5 must expect. Method 1's deep link
  launches VS Code from the browser, which on macOS inherits no shell environment (issue #67's
  neighbour), so the plugin dials `ssmmessages` directly, the FORWARD chain rejects it and the symptom is
  a **timeout** (Lesson 55). Method 3 from a terminal that exported the variables is the only method
  whose process tree the user controls. **Three answers the step did not ask for:** (a) **the space needs
  ≥ 8 GB** — `ml.t3.medium`, the estate's default and its only measured price, is named unsupported;
  `ml.t3.large` and `ml.m5.large` are priced the same day — 0.100/h and 0.115/h — and the space path
  carries **no ceiling** at all (`sagemaker-denies-v0.2.0`, the user's decision); (b) the image and the
  profile already qualify — base is SMD **4.3.0** (≥ 2.7) with `curl` and `unzip` installed, and TIP is
  `false` non-editable (6a decision 2, which named this feature as its reason); (c) **the VS Code server
  is downloaded by the space**, from `update.code.visualstudio.com` and
  `vscode.download.prss.microsoft.com` (extensions: `marketplace.visualstudio.com`,
  `*.gallerycdn.vsassets.io`) — a **compute-plane widening** if done the vendor's "HTTP proxy" way
  (`remote.SSH.httpProxy` on the client). Two shapes keep the compute plane unchanged: VS Code's own
  `remote.SSH.localServerDownload = always` + `remote.downloadExtensionsLocally = true` (the **laptop**
  downloads, on the open plane, and pushes through the SSH tunnel), or AWS's pre-packaged tarball
  installed by a lifecycle configuration from S3. **Recommended: the client settings** — zero estate
  change, reversible per laptop; the four Microsoft names on `sandbox-foundation` as the fallback; the
  LCC as the shape for many users. Decision due 5.
- **7.1 — [Claude] Derive the required set from AWS's pages, not from the estate's list**: two
  [`docs/REFERENCES.md`](../../REFERENCES.md) rows already carry them — *configuring remote access* and
  *network configuration for remote access* — and **no step has ever consumed either**. Write down which
  names the **space** side needs and which the **laptop** side does. Under design B this is not a latency
  question: an absent endpoint is no path at all. The `ssm` / `ssmmessages` / `ec2messages` trio that
  [6c](stage-06c-networking-hub.md) step 5.5 puts in every instance-bearing spoke is a **candidate** answer
  and not a measured one — it was added for Session Manager on EC2, and whether a space's remote agent uses
  the same three is exactly what this reading settles. Take it **first**: a name the Sandbox list lacks is a
  slice edit with a lead time, not a portal click.
- **7.2's static half is done 2026-09-07, and it is decisive without CloudTrail.** Read back from
  Identity Center: `DataScientistAccess` carries **both denies** on `sagemaker:StartSession` and **no
  `Allow` for it at all** — its only SageMaker Allow is `ReadSageMakerStatus` (`Search`, `List*`,
  `Describe*`). `policies-sagemaker.tf` says in its own comment where the grant lives: *"the project role
  is"*. The pair is attached to a principal that cannot make the call and absent from the principal that
  can, and the conclusion holds whichever way 7.5 resolves the caller: with persona credentials the call
  fails for want of an Allow (an access-denied that is **not** the deny pair, and reads like a broken
  feature); with the project role it succeeds **scoped by AWS, not by us** — the managed
  `SageMakerStudioProjectRoleMachineLearningPolicy` conditions its `StartSession` Allow on the project and
  user tags, as the log recorded the same day and `./aws/remote-ide.py` `RI-3` reads (v43). The scoping
  this estate wrote constrains
  nothing (Lesson 18, with Lesson 28 underneath, since the grant and the constraint are in two different
  slices). The repair the step already names is the **D13 permissions boundary**, not a new SCP: the one
  instrument this estate has that reaches a blueprint-authored role. Not applied here — the boundary
  field is write-only and 7.5's CloudTrail is what names the role.
- **7.2 — [Claude] Find out which principal makes the call, because the scoping rests on the answer**: 6a
  step 3.2's two denies live in the **six persona sets**, and `policies-sagemaker.tf` says in its own
  comment that `sagemaker:StartSession` is granted by the **project role**, not by those sets. A deny is a
  control only over the principal that carries it (Lesson 18, Lesson 28): if the caller is a
  blueprint-authored project role, the pair never evaluates and the objective was granted with no scoping
  at all. Read the caller from CloudTrail in 7.5's own record. **If it is not a persona, the repair is the
  D13 permissions boundary of 6a step 2.1** — the only thing this estate attaches to a role the blueprint
  writes — and not a new SCP, which would deny the feature rather than scope it.
- **7.3's space exists and is read back, 2026-09-11.** `remote-editor`, created by the user from the
  portal: `RemoteAccess: ENABLED`, `AppType CodeEditor`, the house image
  `awsds-sandbox-dev-env` **version 2**, `ml.t3.xlarge`, idle timeout 60 minutes, 64 GB EBS, the
  `shared` S3 mount, `SharingType Private`, `OwnerUserProfileName` the Identity Center user id. The
  instance is **not** the `ml.t3.large` this step priced: `ml.t3.xlarge` is **USD 0.200/h** in
  `us-west-2` (measured the same day, `PRICING.md` §8), twice the 8 GB floor, and the space path carries
  no ceiling to refuse it. No tag was needed, because the method chosen in practice does not read one.
- **7.1 (c) and decision due 5 are answered by measurement, and the estate pays nothing.** The space
  **does** try to fetch the server itself — `update.code.visualstudio.com` `403 TCP_DENIED` × 3 at
  16:02:19-16:02:56 — and the session works anyway, because Remote - SSH *"will attempt to download on
  the remote host, and fail back to downloading VS Code Server locally and transferring it remotely once
  a connection is established"*; the client's own status line says `Copying VS Code Server to host with
  scp`. The same holds one level down: `marketplace.visualstudio.com` `403 TCP_DENIED` × 7 at
  16:08-16:09, and the extensions are installed regardless, so the `.vsix` bytes crossed the session.
  **So no Microsoft name joins the compute plane**, and the two client settings that make it
  deterministic are `remote.SSH.localServerDownload: always` and `remote.downloadExtensionsLocally:
  true`. The runbook is [`remote-ide.md`](../runbooks/remote-ide.md).
- **What the channel is, stated once so no list is read as covering it.** The session carries files in
  both directions and the compute plane is a list of **names**, so it describes none of that traffic: the
  `.vsix` of 2026-09-11 entered the governed environment without appearing in the proxy log, and the same
  tunnel takes a file out. The 2026-09-09 removal of `github.com` from that plane does not reach this
  path. Input to decision due 4 and to [Stage 11](stage-11-dlp.md)'s threat model; not a defect in the
  allow-list.
- **7.3 — Decide the method and prepare one space** (decision due 4; the residual is a 12-hour credential,
  so the feature earns its default *after* 7.7, not before):
  - **[user decides] The method** — the Toolkit recommended, measured working as the project role and
    written into [`remote-ide.md`](../runbooks/remote-ide.md); the deep link is the alternative. Method 3
    existed to make the channel VPN-bound, a requirement D39 removed.
  - **[Claude] Price `ml.t3.large` and `ml.m5.large`** — done 2026-09-07: 0.100/h and 0.115/h in
    `PRICING.md` §8 (Lesson 6). The remote server needs **≥ 8 GB** and `ml.t3.medium` is named
    unsupported; the space path carries no instance ceiling since the same day (`sagemaker-denies-v0.2.0`
    — `CreateApp`/`CreateSpace`/`UpdateSpace` exempt; jobs keep the list), so the size is a cost choice.
  - **[Claude] If Method 3, write the three policy changes in one branch**: a tag-scoped
    `Allow sagemaker:StartSession` on the persona sets keyed on `aws:PrincipalTag/IDC_UserName` (the
    vendor's own ABAC example); the 6a pair rewritten to the same key in `sagemaker-denies`; and
    `sagemaker:StartSession` **denied on the D13 boundary** (`sagemaker-prereqs`), which closes the deep
    link's project-role path. **[user]** Enable Identity Center *attributes for access control* with
    `IDC_UserName` mapped to the user name (Identity account, the delegated administrator's console).
    **[Claude⚡]** Apply `identity/sso/` and `sandbox/sagemaker/` — two-commit tag order for both modules;
    `US-*` green after.
  - **[user] Create a Code Editor space** at **`ml.t3.large`** on the house image from the portal, toggle
    **Remote Access** on in the space's details (per space; settable after creation with the space
    stopped), and — if Method 3 — tag it `IDC_UserName=<your user name>`.
  - **[Claude] Read it back**: `describe-space` — `RemoteAccess`, the instance type, the tags — into the log.
- **7.4 — Connect, and record which of the three methods worked** (one working method satisfies the
  objective; the other two are recorded as *worked*, *refused* or *not tried*, never left blank):
  - **[user] Prepare the laptop**: Remote-SSH ≥ 0.74 and AWS Toolkit ≥ 3.87 in VS Code, the Session Manager
    plugin, the vendor's `sagemaker_connect.sh` as `ProxyCommand` with the persona's SSO profile, a
    `~/.ssh/config` entry whose `HostName` is the **space ARN**, and two settings —
    `remote.SSH.localServerDownload = always`, `remote.downloadExtensionsLocally = true` — so the space
    downloads nothing (decision due 5).
  - **[user] Connect from a terminal that exported the proxy variables**, tunnel up: `ssh <space>` first
    (the `ProxyCommand`'s own errors are readable there), then `code --remote ssh-remote+<space>`. Record
    the first symptom verbatim — a timeout is the environment before it is anything else.
  - **[user] Try the deep link and the Toolkit** the same way, and record each outcome.
- **7.5 — Read the two perimeters the connection crossed, one instrument each, per method**:
  - **[Claude] CloudTrail** on `StartSession`: the caller and the `sourceIPAddress` of each method, under
    both profiles. Since D39 an address outside the hub is expected, not a finding.
  - **[Claude] `./aws/proxy.py --on-host`**, under the monitored profile, for the CONNECTs the client
    opened — `api.sagemaker`, `ssmmessages` — on the tunnel plane's log, each carrying the device's
    `10.90.0.x` source.
  - **The tunnel-down negative control is retired by D39**: no method is meant to depend on the tunnel, and
    7.4's readings found none that does.
- **7.6 — [user provokes, Claude records] Exercise the tag pair on the principal that carries it** — after
  7.3's choice, or it evaluates on nobody: attach to a space carrying **another user's** tag, and to one in
  **another project**. Both refused, and the wording must name an **identity-based policy** (a boundary says
  *permissions boundary*, an SCP *service control policy* — the wording is the attribution, Lesson 24).
  With the Toolkit or the deep link the caller is the project role, so the pair that evaluates is AWS's
  tag-conditioned Allow (`RI-3`) and a refusal reads *"no identity-based policy allows"*; 6a's pair on the
  persona sets evaluates only under Method 3.
- **7.7 — [Claude] Measure the residual instead of restating it** (open question 14,
  [Stage 11](stage-11-dlp.md) step 3.3): does the session survive portal logout — AWS documents up to
  **12 h**. The tunnel half is retired by D39: no method depends on the tunnel, so a session outliving it
  says nothing about a control.
- **7.8 — [Claude] Write the client half down** in a new `docs/plan/runbooks/remote-ide.md`: what a laptop
  needs (versions, the two VS Code settings, the proxy variables and **where** they must be exported, the
  tunnel, the identity), which failures are silent, and the one symptom that is not a client problem — an
  endpoint the space lacks. Its row in `CLAUDE.md`'s routing table lands in the same sitting.
- **7.9 — done 2026-09-12.** [`./aws/remote-ide.py`](../../../aws/remote-ide.py), reading Sandbox, Identity
  and Production. First run: `RI-1` the seven endpoints available; `RI-2` the one remote-access space
  (`code-v4`, `ml.t3.large`, 8,192 MiB, 0.100/h); **`RI-3` the project role's only `StartSession` Allow is
  AWS's `AllowStartSessionForSpaceRemoteConnection` (v43, created 2026-09-04), conditioned on both tags**;
  **`RI-4` all six persona sets carry both deny Sids on the same two resource-tag keys**; and `RI-5`,
  reported rather than asserted, **14 `StartSession` calls in seven days, every one from a laptop's own
  uplink** — neither the proxy's address nor the VPN host's. That reads the same off the VPN and on the
  split-tunnel profile, so it measures that no session came through the monitored profile, not that one
  came off the VPN. The RI-3 and RI-4 rules were exercised against fabricated statements: an
  unconditioned Allow, a wildcard with one tag, and a renamed tag each fail.
- **7.9 — [Claude] Write the instrument**, `./aws/remote-ide.py`, read-only, as `awsds-infra-sandbox-1`:
  `RI-1` the seven endpoints of 7.1 exist while `egress/` is up; `RI-2` every space with `RemoteAccess`
  enabled is ≥ 8 GB, its type and hourly rate **reported** (no ceiling on spaces since 2026-09-07); `RI-3` the project role's `StartSession` statements and its
  boundary (`get-role`, never `list-roles`); `RI-4` the persona sets' Allow and pair agree on one condition
  key; `RI-5` the latest `StartSession` events — caller and `sourceIPAddress` — so 7.5 is repeatable.

---

### 8. Make the Code Editor usable

**Action:** allow the gallery on the compute plane, put the proxy in the VS Code server's own process tree,
and install one extension. **Why:** on 2026-09-08 a Code Editor space failed to update **AWS's own two
extensions** at its own startup, with nothing configured and no error a user could act on.
**Explanation:** the repair has two halves in different places — a name on `sandbox-foundation`, authored
here, and a delivery mechanism **2.2 does not cover**, because a Code Editor app is a different app type
from the JupyterLab image configuration. A gallery is a code-download path onto the compute plane, the same
class as `pypi.org`: the question is which names, not whether code may be fetched.

- **8.1 done 2026-09-08: allow the gallery.** `open-vsx.org` added to `proxy_allow_sandbox` in
  [`hub-anchors.tf`](../../../terraform-live/production/networking/hub-anchors.tf); `terraform validate`
  clean and the four preconditions unaffected — there is no `.open-vsx.org` sibling, so no `dstdomain`
  collision. Applied the same day, in one apply with 9.3 (8.3). By the derivation it lands on `production-foundation` as well; the comment
  names why that is right today and what would make it wrong (Lesson 51).
- **8.2 done 2026-09-08; the log answered more than it was asked.** `open-vsx.org.`,
  **`firewall_rule_action: BLOCK`**, `rcode NXDOMAIN`, **8 queries from `10.20.65.56`** — a Sandbox
  address, so **the space asked**. The same source, in the same minutes, was also refused three names
  nobody had listed: **`idetoolkits.amazonwebservices.com`** (20 queries — the AWS Toolkit's own asset
  host; **`amazonwebservices.com` is not `amazonaws.com`**, so `.amazonaws.com` does not cover it, while
  `idetoolkits-hostedfiles.amazonaws.com` beside it **was** allowed), **`api.github.com`** and
  **`raw.githubusercontent.com`** (12 each). All three are the IDE working normally. Two independent
  confirmations came from the same window: `pypi.org` BLOCK from a second Sandbox address — the `curl`
  before the export in 3.1 — and `archive.ubuntu.com`/`security.ubuntu.com` BLOCK from that same address,
  which is `sudo apt update`. **Every name is queried twice**, bare and with
  `.us-west-2.compute.internal` appended by the VPC search domain, and both forms are blocked.
- **8.2 — [Claude] Attribute the refusal from the estate's own log**: `/awsds/sandbox/dns-firewall`,
  30-day retention, records the rule action beside the name, which settles **which side asked**. The hub
  carries no DNS Firewall (`production/egress` leaves `dns_firewall` at its default `false`: *"the hub
  must resolve everything the proxy is asked to fetch"*), so a laptop resolving through the tunnel would
  have **succeeded** and failed later at the connection, with a refusal rather than `ENOTFOUND`.
- **8.3 done 2026-09-08, in one apply with 9.3.** `0 to add, 1 to change, 0 to destroy`; the re-plan reads
  `No changes`. See 9.4 for the readings.
- **8.3 — [Claude⚡] Apply, then wait the half hour.** A list edit reaches the running host on the State
  Manager schedule with **no host replacement** — the parameter is data, the renderer is code. `PX-3` is
  red between the apply and the association, which is expected, and is why it is read twice rather than
  once.
- **8.4's delivery closed 2026-09-11, on the image rather than on a setting, and with a negative
  control.** On a Code Editor space running `default-v0.2.0` the user installed `rust-analyzer`, the
  Julia extension and Claude Code from the gallery — all three succeeded and run — and a second space on
  the **stock** SageMaker image failed the same installs, which is the paired reading this step was
  owed. The proxy log attributes it: `open-vsx.org` `200 TCP_TUNNEL` for the API and
  `openvsx.eclipsecontent.org` **18 requests, 128.9 MiB** of `.vsix`, the largest single transfer
  102,238,249 bytes. So the mechanism is decision 8's `ENV` in the Dockerfile reaching the
  `codeeditorserver` supervisord program, and nothing attaches to a space.
- **8.4 — [Claude⚡ / user] Put the proxy in the server's process tree**, and the mechanism is the open
  question. Three candidates, in the order to try them, each narrower and cheaper than the next is
  general: **(a)** the space's own `http.proxy` setting, which targets the gallery alone and needs no
  apply; **(b)** a lifecycle configuration writing the six variables where the app's entrypoint reads
  them; **(c)** `ContainerEnvironmentVariables` on a Code Editor-capable image configuration — 2.2's
  mechanism, reaching this app only once the house image is selectable there. Record **which one the
  gallery actually honours**: VS Code's request stack and its extension host do not read the environment
  the same way, and *"the variables are set"* is not the same claim as *"the gallery used them"*
  (Lesson 5).
  **(a) is the one to try, and it is a probe before it is a fix** (designed 2026-09-08). It is per space
  and dies with the space, so it can never be the delivery mechanism; that is why it goes first, isolating
  *does this server honour a proxy at all* from *how does every space get one*. The procedure is
  [`sg-proxy.md`](../runbooks/sg-proxy.md), and these are decisions rather than detail:
  - **`http.noProxy` is not optional, and it is the same `aws:SourceVpce` hazard the buildbox carries.**
    `http.proxySupport` defaults to `override`, which patches the **extension host's** HTTP stack, so an
    extension's AWS SDK calls would leave by the proxy instead of the VPC endpoint: bytes paid for that
    the gateway endpoint carries free, and arrival **without `aws:SourceVpce`**, which is a *deny* wherever
    a policy conditions on it.
  - **The exception list is the same generated value in a different syntax** — `terraform output -raw
    no_proxy` on `sandbox/egress`, never transcribed. The env-var form suffix-matches on a **leading
    dot** (`.awsds.internal`); VS Code's `http.noProxy` is documented with a **glob** (`*.awsds.internal`).
    The two agree on all 26 exact names and differ only on the two wildcards (Lesson 53). Carry **both
    spellings** for those two, as the S3 names already are in the env-var list: correct under either
    matcher, and it costs two array entries.
  - **`http.proxyStrictSSL` stays `true`.** Turning it off would buy nothing: Squid `CONNECT`-tunnels, it
    does not terminate TLS, so the certificate the client validates is the origin's. A failure that
    `proxyStrictSSL: false` fixes would mean the proxy started intercepting, which is a finding, not a
    setting.
  - **Do not add 8.2's three names to the plane first.** Ahead of the measurement they would convert an
    informative `403` into an uninformative `200` and destroy 8.6's signal. If the extension host ignores
    the proxy the names fail with `ENOTFOUND` whether listed or not; if it honours it, the `403` is the
    reading. The list is edited **after** 8.6, never before it.

  **What the two instruments say.** Restart the space —
  the failure was at startup, on the auto-update path, so only a restart reproduces it — then read
  `/awsds/prod/proxy` and `/awsds/sandbox/dns-firewall` for the same minutes:

  | `/awsds/prod/proxy` | `/awsds/sandbox/dns-firewall` | reading |
  |---|---|---|
  | `open-vsx.org` **200** | no `open-vsx.org` BLOCK | **(a) answers 8.4.** Gallery and extension host both honour it |
  | `open-vsx.org` 200, **403 on another name** | that name absent | (a) works; **8.6 has arrived** — the asset host |
  | **nothing** | `open-vsx.org` BLOCK persists | (a) is not honoured by this server. Go to **(b)** |
  | `open-vsx.org` 200 | **`idetoolkits.amazonwebservices.com` BLOCK** | **the split, and the likeliest result**: VS Code's own request service proxied, the extension host's not. `http.proxySupport` is then the knob, and if it does not close it, (a) is a **gallery** fix and the toolkit still needs (b) or (c) |

  **Measured 2026-09-08: the split is real but inverted, against the prediction above.** The setting is
  honoured by **everything except the gallery**. The restart gave the space a
  new address, so the reading is a **paired before/after on one space**, 74 seconds apart and with no
  overlap: `10.20.102.237` (before, 02:15:00-02:18:48Z) and `10.20.79.130` (after, 02:20:02-02:27:08Z).
  Three names moved **from a DNS `BLOCK` to a Squid `403`** across that restart —
  `idetoolkits.amazonwebservices.com`, `api.github.com`, `raw.githubusercontent.com` — and `pypi.org`
  moved from `BLOCK` to `200`. After the restart the space made **98 proxied requests, 96 MiB**, including
  52 MiB of AWS language servers. **`open-vsx.org` alone did not move**: 24 `BLOCK`s from the new address,
  and it never appears in the proxy log at all.
  - **The earlier diagnosis no longer covers this component.** *"No proxy in the process"* is false here:
    the process has one, the extension host uses it, and the gallery does not. That is a **more
    expensive** class of failure, and it moves the burden of proof — (b) and (c) deliver the same fact by
    another route, so neither is expected to reach a client that ignores `http.proxy`. **Decision due 6's
    fallback (a pre-packaged `.vsix`) is now the live option**, and 8.4's remaining work is to test that
    inference cheaply before paying for a lifecycle configuration: the `remote-cli` on the space's `PATH`
    and the server binary under `/opt/conda/share/sagemaker-code-editor/` are a `--install-extension` run
    whose environment a shell controls. Confirmed a second time 2026-09-08 across a second restart and a
    third container address: 12 more `open-vsx.org` `BLOCK`s, still nothing in the proxy log. The
    environment reading names the shape (b) must have: the terminal carries no proxy variable, and
    `SUPERVISOR_PROCESS_NAME=codeeditorserver` says the terminal is a child of a **supervisord program**,
    so the terminal's environment *is* the server's, and whatever delivers variables has to reach a
    supervisord program rather than a login shell.
  - **The probes to run next, in this order; the second doubles as 8.6's unread asset host.**
    **(i)** export the six variables in the space's terminal and run the server binary's
    `--install-extension` directly — `unset VSCODE_IPC_HOOK_CLI` first, or the `remote-cli` forwards the
    call into the **running** server and measures nothing — with `--extensions-dir
    "$PERSISTENT_VOLUME_EXTENSIONS_DIR"` so a success survives. A fresh Node process with the variables
    separates *"ignores `http.proxy`"* from *"ignores every proxy"*, which is the whole question (b) and
    (c) turn on. **Answered 2026-09-09: the variables reach the gallery client.**
    `code-editor-server --install-extension`, run with the six variables exported and
    `VSCODE_IPC_HOOK_CLI` unset, printed its gallery configuration (`serviceUrl:
    https://open-vsx.org/vscode/gallery`), reached `Installing extensions...`, and failed with **`Server
    returned 403`** — an **HTTP answer**, not `getaddrinfo`. Every previous gallery attempt died at
    resolution; this one connected. **The client honours `http_proxy`/`https_proxy` and ignores
    `http.proxy`**, which puts (b) and (c) back as the repair rather than ruling them out. What has to
    reach the **supervisord program** `codeeditorserver` is the environment, not a setting.
    **The `403` is Squid's, and it names the asset host — 8.6's last unread name, 2026-09-09.** The proxy
    log carries the whole install in sequence, from the space's own address:

    | 03:32:00Z | `CONNECT open-vsx.org:443` | **200** `TCP_TUNNEL` — the gallery API, on the plane |
    |---|---|---|
    | 03:32:00Z | `CONNECT openvsx.eclipsecontent.org:443` | **403** `TCP_DENIED` — the download, **not** on the plane |
    | 03:32:09-10Z | `open-vsx.org` ×4 **200**, `openvsx.eclipsecontent.org` ×2 **403** | the retries |

    **`open-vsx.org` serves the API and `openvsx.eclipsecontent.org` serves the bytes** — the redirect
    shape 8.6 predicted (`public.ecr.aws` → CloudFront, `github.com` → `codeload`), and the reason 8.1's
    single name was not enough. The negative control came from the same minutes: the **tunnel** plane,
    which is `open`, reached that same host with **200**, so the name is refused by this plane's list and
    by nothing else.
    **Step 8's repair is two acts**: deliver the environment to the `codeeditorserver` supervisord program
    (b or c), and add **one name** to `proxy_allow_sandbox`. Decision due 6's `.vsix` route goes back to
    being a contingency, except for target-platform-specific extensions, where 8.7's second defect still
    makes it the only correct route.
  - **The delivery mechanism, read from the service model 2026-09-09: (b) and (c) are one question, and
    it is step 2's.** Both exist:

    | mechanism | the API says | needs |
    |---|---|---|
    | **(b)** lifecycle configuration | `StudioLifecycleConfigAppType` includes **`CodeEditor`** | nothing — works on the stock image |
    | **(c)** image configuration | **`CodeEditorAppImageConfig`** exists, with `ContainerConfig.ContainerEnvironmentVariables`, **symmetric to `JupyterLabAppImageConfig`** | the house image — step 2 |

    **Neither can be attached to a space.** `SpaceSettings.CodeEditorAppSettings` is a *different
    shape* — `SpaceCodeEditorAppSettings`, carrying only `DefaultResourceSpec` and
    `AppLifecycleManagement`. `LifecycleConfigArns` and `CustomImages` live **only** on
    `UserSettings.CodeEditorAppSettings`, which is the **domain default or a user profile**. In this
    estate that object is provisioned by the **`Tooling` blueprint**.
    - **The delivery question and INT-17 are the same question**, so 8.4 is blocked behind **2.4's**
      reading — *does an attachment we make to a blueprint-provisioned domain survive reconciliation*.
      Two mechanisms, one risk; paying for (b) as a bridge buys no risk reduction over (c).
    - **(c) was the recommendation, and 2.2's apply refused it on 2026-09-10.** It is declarative and
      lands beside 2.2's JupyterLab config, and it sets the **container** environment, which supervisord
      and the server inherit. What it cannot do is carry the value: `ContainerEnvironmentVariables` caps
      each value at 256 characters against a `NO_PROXY` of 1,442, so (b) and (c) are no longer the
      question — decision due 8 is, and its candidates are a lifecycle configuration, a Dockerfile `ENV`
      and a compressed `NO_PROXY` ([`runbooks/dev-env.md`](../runbooks/dev-env.md) §E). **`sudo` still
      strips them** whichever wins: 2.2's two image-side files remain necessary.
    - **What (b) buys and (c) does not** is working **today**, on the stock image, without step 2. If step
      2 slips, that is the only argument for it — and it should then be written as a **dated exception**,
      not as the design (Lesson 50).
  **(ii)** `curl` the `.vsix` through the proxy. `open-vsx.org` is on the plane, so this
    either downloads — and the fallback is proven — or it is refused **on the redirect target**, whose
    name the proxy log then hands over. Either outcome is a result; the second is the asset host 8.6 has
    been unable to read because the gallery never got far enough to be redirected.
  - **The setting also caused a regression, in the exception list rather than the proxy** — see 8.8.
- **8.5 done 2026-09-09.** `Extension 'anthropic.claude-code' v2.1.266 was successfully installed`,
  `rc=0`, and the access log carries the criterion this step was written to require — a `200` naming the
  gallery, produced by the **gallery client** rather than by a `curl`: `openvsx.eclipsecontent.org`
  **200 ×3, 96.32 MiB** beside `open-vsx.org` **200 ×5**. Three names that were `403` an hour earlier are
  `200` (`idetoolkits.amazonwebservices.com`, `sagemaker-unified-studio-mcp.<region>.api.aws`,
  `ide-toolkits.app-composer.aws.dev`) and the two the user refused are still `403` — the decision
  measured on both sides in one window. **The thing that works is not the thing a user does**: this is
  `code-editor-server` invoked by hand with exported variables. Opening the space and clicking Install
  still fails, because the server supervisord starts has none of them. A proof, not yet a fix (Lesson 5).
  **The platform build is `linux-x64`** — `anthropic.claude-code-2.1.266-linux-x64` — so **8.7's second
  defect belongs to the web path alone**: `code-editor-server` negotiates the platform correctly, and the
  `alpine-arm64` the browser workbench asked for is the registry's default reaching a client that named
  none. That narrows the defect from *the gallery* to *the browser workbench*, so the `.vsix` contingency
  is needed only where that path is in use.
  **A third face of the same defect, 2026-09-09.** Installed
  through the CLI into the server's own directory, the extension appears — the `Install` button goes — and
  then **clicking it raises an error**. The log shows why, and it is not an update: `claude-code` is
  **absent** from the `Auto updating outdated extensions` list, yet the workbench fetches
  `…/claude-code/2.1.266/Microsoft.VisualStudio.Code.Manifest?targetPlatform=alpine-arm64` for the version
  **already installed**, fails, and prints `An unknown error occurred`. That is the extension's **detail
  page** rendering, which is a gallery read. So the missing proxy costs three things, not one: the
  startup auto-update, installing from the UI, and **viewing an extension that is already installed and
  working**. `alpine-arm64` appears again, from the workbench and never from the CLI — 8.7's narrowing,
  confirmed a second time.
  - **It runs, confirmed 2026-09-09 from the command palette.** The extension activates and works, so the
    two are cleanly separated: **the extension is fine and the IDE's marketplace surface is not**, and the
    only broken thing left in this space is the one action that reads the gallery. Nothing here says
    `claude-code` failed to activate; the `isCn` errors belong to the AWS Toolkit. **The test is to use
    it, never to click its marketplace entry** — the one action guaranteed to fail.
  **The extension was invisible in the IDE before that, by this step's own doing**: the probe installed
  into a scratch `--extensions-dir` so it would not modify the thing being measured, and the running
  server reads `$PERSISTENT_VOLUME_EXTENSIONS_DIR`. Re-running against that directory, then reloading the
  window, is what makes it appear — **per extension and per space, until the delivery lands**.
- **8.5 — [user] Install one extension**, and paste the log. The success criterion is a **`200` in
  `/awsds/prod/proxy` naming `open-vsx.org`** — not merely an extension that appears, which a cached
  `.vsix` also produces.
  **The plane is proven and the step is not (2026-09-09).** `open-vsx.org` appears in the proxy log for
  the first time — `CONNECT open-vsx.org:443 200 TCP_TUNNEL`, 03:16:19Z, from the space's own address —
  because a `curl` in the terminal, with the variables exported, reached it. **The literal criterion is
  met by the wrong client**, so the step stays open: what it was written to prove is that the *gallery*
  used the proxy, and the gallery still has not.
  **What that `curl` settles.** It returned **`404`, not
  `403`** — a refusal from Open VSX, not from Squid — which means the tunnel was established, TLS
  validated end to end (`proxyStrictSSL` is not implicated), and the origin answered. **The network path
  from the space to the gallery is therefore fine, and every remaining fault is client-side.** The `404`
  is this reading's own bug: the URL guessed a file name, and a **target-platform-specific** extension
  stores one per platform (`…@linux-x64.vsix`), so the download URL is read from the API's
  `files.download` rather than composed — and the platform to ask for is **`linux-x64`**, which 8.7
  measured, never the `alpine-arm64` the gallery asks for.
- **8.6 — [Claude] Read the asset host, and the three names 8.2 already found.** Once 8.4 lands, every
  refusal **moves from a DNS `BLOCK` to a Squid `403`** — the space stops resolving and starts asking —
  and that is when the plane's list becomes the thing being measured. Expect at least three: the
  `.vsix` asset host if `open-vsx.org` redirects the download (a second name, exactly as `public.ecr.aws`
  → CloudFront was at 6c 5.8), plus **`idetoolkits.amazonwebservices.com`**, **`api.github.com`** and
  **`raw.githubusercontent.com`** from 8.2. **The last two are not covered by the plane's `github.com`**:
  that entry is a bare name, and Squid's `dstdomain` matches a bare name **exactly** — which is also why
  `codeload.github.com` was refused at 3.1. Each is a name to allow or a loss to record (decision due 6);
  add names, never namespaces.
  **Half-arrived 2026-09-08; the list is longer and of two kinds.** 8.4's setting turned the refusals
  into `403`s, so the plane is now the thing being measured — for every component except the gallery,
  which never reached the proxy and therefore contributes **no** `403`. Six names, and the first question
  about each is **whether the name has an endpoint**:

  | name | `403`s | has a VPC endpoint? | so |
  |---|---:|---|---|
  | ~~`datazone.us-west-2.api.aws`~~ | ~~11~~ | **yes** | **fixed in code 2026-09-09** — `vpc-egress-v0.11.1` generates it; the 2026-09-08 hand-patch is retired (8.8) |
  | `idetoolkits.amazonwebservices.com` | 6 | no | allow, or record the loss |
  | `raw.githubusercontent.com` | 6 | no | allow, or record the loss |
  | `api.github.com` | 2 | no | allow, or record the loss |
  | `sagemaker-unified-studio-mcp.us-west-2.api.aws` | 1 | no | allow, or record the loss — `.api.aws` **without** an endpoint |
  | `ide-toolkits.app-composer.aws.dev` | 1 | no | allow, or record the loss — a fourth AWS domain family, `.aws.dev` |

  **A name with an endpoint belongs in the bypass list**, where the call keeps `aws:SourceVpce`; putting
  it on the allow-list instead makes it *work* while sending it out through the hub as a public call. The
  two repairs are indistinguishable from the symptom, and only one is correct.
  **The asset host is `openvsx.eclipsecontent.org`, read 2026-09-09** (8.4): `open-vsx.org` serves the
  API with a `200` and the `.vsix` bytes come from that second name, refused `403` because 8.1 listed only
  the first. It is the same redirect shape as `public.ecr.aws` → CloudFront. **Five other names remain,
  and a sixth fits no column yet**: `dzd-<id>.sagemaker.us-west-2.on.aws`, the SMUS domain's own URL, is
  **DNS-blocked** from every space address in every window read on 2026-09-08 — not in the bypass list,
  not on the plane, not resolvable. It has been failing throughout and nothing has attributed it.
- **8.8 done and applied 2026-09-09.**
  `vpc-egress-v0.11.1` reads `aws_vpc_endpoint.dns_entry` — the names the **endpoint** answers for —
  instead of `data.aws_vpc_endpoint_service.private_dns_name`, the **service's** one canonical name.
  Measured before a line was written: **16 of 18** Sandbox interface endpoints answer for at least one
  name the list did not carry, not two. Applied to `sandbox/egress`, the only egress slice up:
  `0 to add, 1 to change, 0 to destroy`, re-plan **`No changes`**, and the list **28 → 50 entries,
  nothing removed**.
  - **The silent case is real: `streaming-logs.us-west-2.amazonaws.com`.** The 11 × `403` that started
    this were `.api.aws`, a family on **no** compute plane, so they were loud. `.amazonaws.com` **is** on
    the plane, so that name was answered **200**, left through the hub's IGW as a **public** call, and
    arrived carrying neither `aws:SourceVpc` nor `aws:SourceVpce`. Nothing would have reported it. **The
    loud outcome was luck of the domain family.**
  - **`dns_entry` carries two kinds of name, and the filter is measured.** Beside the
    service names it carries the endpoint's own (`vpce-<id>-<hash>.…`, regional and zonal), which
    nothing dials — `private_dns_enabled` is true everywhere — and which embed an `[E]` id, so
    including them would make `NO_PROXY` churn on every up/down cycle. Filtered on the **`vpce-`
    prefix**: `sagemaker.studio`'s end in `.vpce.sagemaker.aws`, so a `.vpce.amazonaws.com` **suffix**
    filter would have let four through.
  - **A wildcard name is emitted in both spellings** — bare and dot-prefixed — the user's decision,
    because requests/botocore do a plain `endswith` (bare covers the subtree *and* the apex,
    dot-prefixed the subtree only) and a strict suffix matcher is the mirror image. Four extra entries.
  - **The other half was in the guard**: pointing the same reading at it found two endpoints the
    estate pays for hourly that were NXDOMAIN. The DNS Firewall coverage precondition read the
    service's canonical name too, so widening the output alone would have left the blind spot in the
    check (Lesson 51) — and worse, would have converted a legible `403` into an unattributable
    NXDOMAIN for exactly those names, since a bypassed name stops asking Squid and starts asking the
    resolver. `dkr-ecr.<region>.on.aws` (`ecr.dkr`) and `studio.sagemaker.<region>.app.aws`
    (`sagemaker.studio`): **`app.aws` and `on.aws` added to both compute slices** by the user's
    decision, on the argument that put `sagemaker.aws` there. Read back from the service, not from
    state: **14 domains live**.
  - **That attributes 8.6's orphan.** `dzd-<id>.sagemaker.us-west-2.on.aws`, DNS-blocked from every
    space address in every window read on 2026-09-08 and attributed to nothing, is `.on.aws` — a family
    the firewall did not carry. It is resolvable now. **Resolving is not reaching**: it has no endpoint,
    so it leaves as a proxy request and comes back a `403` naming the host, which is the diagnosable
    failure rather than the silent one. Whether to allow it on the plane is decision due 6's, unchanged.
  - **`vpc-egress-v0.11.0` is tagged and was never deployed, and its own measurement is why.**
    `dns_entry` is a **resource attribute**, so on a VPC whose endpoints do not exist yet it is
    `(known after apply)`, and v0.11.0's single precondition could not be evaluated at plan time.
    Measured on `staging/egress`, torn down: `terraform plan` printed `20 to add`,
    `no_proxy = (known after apply)` and **raised nothing**. 6c step 5.7 wrote that guard to turn a
    silent NXDOMAIN into *a plan-time failure naming the endpoint*, and the repair had moved it to
    mid-apply (Lesson 39). v0.11.1 restores the service data source **for the guard alone** and splits
    the precondition in two, `declared` (plan-time, narrow) and `served` (complete, sometimes late), one
    matcher over both lists. The tag stays where it is; never retag (Lesson 46).
  - **Both halves have a negative control** (Lesson 13). With the two families removed for one plan,
    `sandbox/egress` fails naming all four uncovered names. With `sagemaker.aws` removed for one plan,
    **torn-down** `staging/egress` fails **in the plan**, naming `*.studio.us-west-2.sagemaker.aws` and
    its own reading, which is the proof that the plan-time bite came back.
  - **What is not closed.** The fix is applied in **Sandbox only**: the other three `egress/` slices are
    `[E]` and down, so they take `v0.11.1` on their next `make up` and are unverified until then.
    `staging/egress` is the one that matters, since it carries the firewall and the two new families.
    **Read 2026-10-18**: `production/egress` runs `vpc-egress-v0.17.0` since 2026-10-12 (Stage 7 step 1.7) and
    `production/workloads-egress` pins it unapplied, while `staging/egress` pins `v0.11.1` and Staging's
    trail holds no `CreateVpcEndpoint` since 2026-09-09, so it has never run on the fix. Stage 18 raised
    it on `v0.11.1` on 2026-10-19 (`make up ENV=staging ONLY=egress`, *"20 added"*, eleven interface
    endpoints `available`), its plan passing the precondition; `production/workloads-egress` is the slice
    left. **Read 2026-11-18**: it was raised on `vpc-egress-v0.17.0` on 2026-10-26 (Stage 8's log, seven
    interface endpoints created 00:03:25 to 00:03:38 UTC) and at every promotion since, so 8.8's tail is
    closed.
  - **The in-space proof was taken the same night, on two channels.** The user pasted the 52-entry
    array into the `editor` Code Editor space and restarted it; CloudTrail dates the restart to the second
    (`DeleteApp` 19:43:50, `CreateApp` 19:44:02 −03), and the container address changes with it, so the
    proxy log cuts into two non-overlapping windows — 8.4's method. **`datazone.us-west-2.api.aws` is
    absent for the post-restart container** (`10.20.104.252`, which made **76** other proxied requests in
    the same four minutes), where an earlier space container the same day produced **`403` × 11**. **The
    absence is a door rather than a silence**, which a proxy log alone cannot say: CloudTrail shows
    **eight** DataZone calls from that container in that window — `GetDomainExecutionRoleCredentials` × 4,
    `ListConnections` × 3, `GetUserProfile` × 1 — **every one carrying the Sandbox `datazone` endpoint's
    `vpcEndpointId`**. The calls happened; they took the endpoint.
  - **`streaming-logs.<region>.amazonaws.com` has never appeared in the proxy log** — zero hits across
    the group's whole life (retention 365 days, created 2026-09-06). That entry is **preventive and
    unexercised**: the fail-open it closes is real, since the name is covered by the plane's
    `.amazonaws.com` and would have been permitted without `aws:SourceVpce`, but nothing has been
    measured taking it.
- **8.8 — [Claude⚡] The generated bypass list carries one name per endpoint, and an endpoint answers for
  several** (2026-09-08). 8.4's setting made an existing gap observable by sending the space's
  proxy-aware clients at it: `datazone.us-west-2.api.aws` refused **11 times**, on a service that has an
  interface endpoint **in this VPC**. Read from the endpoints themselves:

  | endpoint | names it actually answers for | in the generated list |
  |---|---|---|
  | `com.amazonaws.us-west-2.datazone` | `datazone.us-west-2.amazonaws.com`, **`datazone.us-west-2.api.aws`** | the first only |
  | `aws.sagemaker.us-west-2.studio` | `studio.us-west-2.sagemaker.aws`, **`*.studio.us-west-2.sagemaker.aws`**, **`studio.sagemaker.us-west-2.app.aws`**, **`*.studio.sagemaker.us-west-2.app.aws`** | the first only |

  **The cause is in the module, and it is a data-source choice.** `no-proxy.tf` reads
  `data.aws_vpc_endpoint_service.private_dns_name` — a **string**, the service's canonical name — while
  the names AWS answers for live on the **endpoint**, in `dns_entry`, as a list. The file's own comments
  already carry two hand-patches of exactly this shape (the gateway pair, then the `dualstack` spellings
  added after a build host failed its first boot), so this is the third instance of one cause: **the
  roster yields fewer names than the resolver serves** (Lesson 40's neighbour). `.api.aws` and `.app.aws`
  make it a *family* problem rather than a spelling one, the same way `amazonwebservices.com` did at 8.2.
  - **The wildcard entry is the one to consider first.**
    `*.studio.us-west-2.sagemaker.aws` is the shape the space's **own** URL takes
    (`<id>.studio.us-west-2.sagemaker.aws`), and the module has a **precondition forbidding `*` in the
    output** — deliberately, because `NO_PROXY` wildcards work only as suffixes. `trimprefix` already
    converts it to the bare name, which then covers the subtree in CPython/botocore/curl but **not** in
    Go's `httpproxy`. Whether VS Code's `http.noProxy` reads a bare entry as a suffix is **unmeasured**,
    and is why 8.4's list carries both spellings for the two internal zones.
  - **Confirmed by hand 2026-09-08.** The user added `datazone.us-west-2.api.aws` and
    `studio.sagemaker.us-west-2.app.aws` to `http.noProxy` and restarted: that name **left the proxy log
    entirely** and appears only in the resolver's, answered normally, while **the other five refusals are
    unchanged in name and count**. A patch that removes exactly one row and leaves the rest is the cause
    reproduced, not a symptom relieved.
  - **Cost**: `terraform-modules/vpc-egress/` changes → a new tag → the three `egress/` slices re-apply,
    so it wants its own apply authorization. It is a **`[P]`-layer output** consumed by hand-set
    variables, so nothing breaks until the value is read again — and nothing fixes itself either.
- **8.7 done 2026-09-08: `alpine-arm64` is not the space, and the string is retired.** `uname -m` reads
  **`x86_64`** and `/etc/os-release` reads **Ubuntu 24.04.4 LTS (Noble)** — glibc, not musl; `amd64`, not
  `arm64`. So `targetPlatform=alpine-arm64` describes nothing in that container. It is **not** the cause of
  anything either: the failure is `getaddrinfo`, and a platform string sits in the URL path, downstream of
  resolution. Retired as a fact about the space (Lesson 38).
  **The author was found 2026-09-09: it is neither client's platform detection.** The earlier hypothesis
  that `arm64` was **the laptop's** is falsified by the Open VSX API, queried from the space with the
  variables exported:

  | query | version | `targetPlatform` |
  |---|---|---|
  | `/api/Anthropic/claude-code` | 2.1.266 | **`alpine-arm64`** |
  | `/api/Anthropic/claude-code/latest` | 2.1.266 | **`alpine-arm64`** |
  | `/api/Anthropic/claude-code/linux-x64/latest` | 2.1.266 | `linux-x64` |

  **`alpine-arm64` is what the registry returns when no platform is named.** VS Code queried the gallery,
  got that variant back as *the* version, and echoed its platform into the asset URL; it was not
  detecting anything, and the laptop coincidence was a coincidence (Lesson 38).
  - **This is a second defect, independent of the proxy, with a different blast radius.** The resolution
    failure stops **every** extension; this one stops only **target-platform-specific** ones, and it would
    survive a perfectly working proxy — the gallery would fetch an `alpine-arm64` build for an
    `x86_64`/glibc container. `Anthropic/claude-code` ships per-platform; the AWS pair that fails at every
    startup almost certainly does not, so the two failures overlap in this log without sharing a cause.
  - **For a platform-specific extension the `.vsix` is the only correct route**, which changes what
    decision due 6 is choosing between.
  The step as written: the failing requests asked for `targetPlatform=alpine-arm64` while a JupyterLab
  space fetched `amd64` packages an hour earlier; `uname -m` and `/etc/os-release` settle it.

### 9. Take the build plane out of the allow-list business

**Action:** apply `production/networking/` with `production-foundation` in `open` mode and
`proxy_allow_shared` deleted. **Why:** the user, reading `hub-anchors.tf` after the day's measurements,
asked why a build host is restricted at all. **Explanation:** `objectives.md` restricts the
SageMaker-**managed compute**, not a build host, and the buildbox stands in for the CI/CD pipeline whose
control is the **reviewed Dockerfile in git**. The list was also a treadmill: its one hand-added entry,
`d5l0dvt14r5h8.cloudfront.net`, carried a comment calling its own next revision *"a WHEN rather than an
IF"*. [D38](../decisions/D38-single-egress-hub.md) §6 is amended in place; this step is the apply and the
readings that prove it landed. **The slice is 6c's**; the step lives here because 6d is the open stage.

- **9.1 done 2026-09-08: the code.** `proxy_allow_shared` deleted with its CloudFront name;
  `proxy_deny_shared = []` in its place; a second map, `proxy_deny_by_plane`, whose membership **is** the
  plane's mode — so the merge no longer hard-codes `"allowlist"` and cannot contradict the lists. Two new
  preconditions: a plane in **both** maps fails at plan time, and the "plane no peering generates" check
  reads both key sets. `terraform plan`: **`0 to add, 1 to change, 0 to destroy`** — the SSM parameter,
  every precondition passing.
- **9.2 done 2026-09-08: the instrument, which the change would otherwise have made red.**
  `./aws/dns-allowlist.py` parses the `.tf` by an explicit grammar; it knew one plane map and hard-coded
  every plane as `allowlist`. It now reads both maps (both **required** — a missing deny map would make an
  `open` plane read as an allow-list with nothing on it, the exact inversion the parser exists to
  prevent). **`DN-4` was rewritten rather than relaxed**: from *"only the client plane is `open`"* to
  *"no plane is `open` except the ones a decision names"*, against an `OPEN_BY_DECISION` map whose values
  are the reasons, printed in the pass line. A **new** plane going open still fails (Lesson 50).
- **9.3 done 2026-09-08, authorized in chat.** One apply for both steps: `aws_ssm_parameter
  .proxy_allowlist` **updated in place**, `Apply complete! Resources: 0 added, 1 changed, 0 destroyed`,
  and the re-plan `No changes`.
- **9.3 — [Claude⚡] One apply for steps 8 and 9.** Both edits are the same parameter in the same slice;
  applying twice is the mistake to avoid, and reading `PX-3` between them is the other. The plan is
  already taken.
- **9.4 both links done 2026-09-08.** The user read the host; the rendered
  `/etc/squid/conf.d/awsds-planes.conf` carries **`Rendered 2026-09-09T00:01:22Z`**, after the
  parameter's `20:58:42 -03:00` write, and its `dst_sandbox_foundation` matches the parameter **name for
  name, in order** (21, `open-vsx.org` last). `dst_production_foundation` is gone, replaced by a **bare**
  `http_access allow` — the same shape as `tunnel`, both sitting after `deny to_private` and the port
  guards and before the backstop. `d5l0dvt14r5h8.cloudfront.net` appears in neither file. **Two readings
  the file makes possible and a grep would get wrong**: an `open` plane emits **no `dstdeny_` ACL** (the
  renderer emits nothing for an empty list of either kind), and an `allowlist` plane with an empty list
  renders as **nothing at all** — so on the host, *refuses everything* and *does not exist* are
  indistinguishable, which is why `PX-3` compares parameter to file rather than reading the file alone.
- **9.4's first link done 2026-09-08; the second was owed.** `DN-3` went from the failure that
  *was* the diff to **`pass — 5 planes, entry for entry`**, with `DN-1`, `DN-2` and `DN-4` beside it —
  `DN-4` naming both open planes and their reasons. **Code and parameter agree.** `PX-3` is
  **`note — not answered`**: it needs `--on-host`, an `ssm:SendCommand`, so it is taken deliberately and
  is worth taking only after the State Manager half-hour has passed. `PX-1`, `PX-2` and `PX-5` pass on
  the committed file; `PX-4` its standing note.
- **9.4 — [Claude] Read that it landed, in two links.** `DN-3` (code → parameter) is **red today and
  names exactly these two changes** — `sandbox-foundation: only in code [open-vsx.org]`,
  `production-foundation: only deployed [the 20 names]`; it must be green after the apply. `PX-3`
  (parameter → the running `squid.conf`) goes green up to a **half hour later**, on the State Manager
  schedule, with **no host replacement**. A green `DN-3` and a red `PX-3` is the expected middle state,
  not a failure.
- **9.5 done 2026-09-08 (the user built and pushed; Claude read).** `default-v0.1.1` in both
  repositories, `base` `sha256:a4b763a3…1ea6` and `dev-env` `sha256:6916fc13…6d13`. The access log carries
  **196 requests from `10.30.47.211`** — a `VPC-SharedServices` address, so the plane matched **by CIDR** —
  4.67 GiB in 27 minutes, and the deleted CloudFront entry served **3.76 GiB in 71 seconds** with no list
  naming it. **The finding is a different name: `conda.anaconda.org`, 155 requests and 368 MiB, is on no
  allow-list of either plane** — 3.1 had already measured it refused on the compute plane, and nothing
  carried that across. Under the design this step replaced the build **fails one minute after** the 3.76
  GiB pull completes. The old list's CloudFront entry came from a failed `docker pull`, so that list had
  only ever been exercised to its first step. Also read: the corrected boot probe now measures
  `deny to_private` (`pypi.org` 200, `10.31.0.1` **403**); `apt` is the only plain-HTTP traffic and the
  only thing Squid caches (one `304`); and **the rebuild is the same recipe** — no commit in `images/`
  between the two tags, the whole delta upstream drift (`base` +942 B, `dev-env` **-11.8 MB**), so the
  recipe is **not reproducible byte-for-byte** and a pipeline assuming it is will push a digest per run.
- **9.6 taken 2026-09-08: the deny list stays empty.** It is empty by the same decision the tunnel's is:
  everything permitted, everything logged, and a list filled when there is a written policy to fill it
  from. An entry here would be a name a **build** may not fetch. Deriving one from 9.5's traffic would be
  the allow-list treadmill in mirror image. Stage 11 owns the policy; the list was looked at on the day
  the plane was first exercised and left empty.

### 10. Amazon Q Developer, Free tier, in a Sandbox space

**Action:** decide whether the Free tier meets the data-protection requirement; if it does, give it the
one exemption it lacks, compensate for that exemption, exercise it from a space, and write the runbook
for both audiences, including the move to Pro. **Why:** the user asked for it on 2026-09-12 after trying
Amazon Q in a space and watching it fail. Decision due 1 had recommended leaving it out *"until somebody
asks for the feature"* and warned against it *"being discovered as a breakage"*, which is how it was
found. **Explanation:** measured the same day, the feature is **on by default and off by accident**.
SageMaker Unified Studio gives every domain user the Free tier, the project role already holds the
actions, the proxy already passes every name, and the one refusal is the Control Tower Region ceiling — a
control written about Regions, not about Amazon Q. So this step is a decision first and a configuration
second. Opening the ceiling before 10.2 is answered would turn an accident into a policy nobody chose.

- **10.1 — Done 2026-09-12: where it fails, read on every layer.**

  | Layer | Reading |
  |---|---|
  | the proxy | every name the extension used was `200 TCP_TUNNEL` through the compute plane's `.amazonaws.com` entry — `codewhisperer.us-east-1.amazonaws.com` (one tunnel), `aws-language-servers.us-east-1.amazonaws.com`, `aws-toolkit-language-servers.amazonaws.com`, `client-telemetry` and `cognito-identity` in `us-east-1`. No name was refused |
  | CloudTrail, `us-east-1` | `q:SendMessage` at 22:03:08Z, `AccessDenied`, as the **project role**, from `184.33.8.126` (the proxy's Elastic IP), no `vpcEndpointId`, `userAgent` `api/qdeveloperstreaming`. *"explicit deny in a service control policy"*, **naming none** |
  | the SCPs | read and evaluated against that request on all six documents on the account's path: exactly one statement matches, `CTMULTISERVICEPV1` in `p-umksvu5a`. `q:` and `codewhisperer:` are not among its 92 `NotAction` entries, and the service answers in `us-east-1` |
  | the identity policy | `SageMakerStudioProjectUserRolePolicy` v75 allows `q:StartConversation`, `q:SendMessage` (`AmazonQChatPermissions`) and `codewhisperer:GenerateRecommendations` (`CodeWhisperer`), `Resource *`, no condition — **and not `q:PassRequest`** |
  | the D13 boundary | allows: its one deny keys on `sagemaker:InstanceTypes`, absent from a `q:` request, so the `ForAnyValue` condition is false |
  | SMUS | *"by default, all users of an Amazon SageMaker unified domain have access to the Free Tier release of Amazon Q"*. The vendor names two SSM parameters, `/amazon/datazone/q/<domain-id>` and `…/q-enabled`, as the domain's switch. **Neither exists**: a direct `get-parameter` on both returned `ParameterNotFound` in `Data Governance`, where the domain lives, and in `Sandbox` — a named refusal rather than an empty listing, so the absence is read, not inferred (`AccessDenied` would have been the other answer). The switch was never created, so the default holds |

  **Re-read 2026-10-17, unchanged:** v75 without `q:PassRequest`, v23 with it, 92 `NotAction` entries
  with no `q:` or `codewhisperer:`, and both SSM parameters `ParameterNotFound`.

  **What this does not establish (Lesson 20):** the refusal names the SCP. Whether the service accepts
  the call past it is unknown until the ceiling opens, and 10.7 is the reading.

  **What it means for closing Amazon Q again.** The vendor's off-switch is the SSM pair plus a deny on the
  project role, and the pair does not exist here, so creating it would be an unexercised write against
  a domain Terraform manages. The runbook's way to close Amazon Q is the deny, in this estate's own SCP.

- **10.2 — [Claude reads, user decides] Whether the Free tier meets the requirement Stage 6e was built
  to meet.** The requirement is 6e step 7's — *"nothing that transits the model may be persisted outside
  the private cloud, nor be readable by anyone outside the institution"* — and `objectives.md`'s egress
  control. The vendor's statements, read 2026-09-12, beside what 6e built:

  | | Bedrock, as Stage 6e built it | Amazon Q Developer Free, from a SageMaker space |
  |---|---|---|
  | Content persisted | no: `mode: none` in every enabled Region, frozen by `DenyBedrockRetentionModeOtherThanNone` | **yes**: Q *"stores your questions, its responses, and additional context, such as console metadata and code"*, at the Free tier in `us-east-1`; the page gives no retention period |
  | Used to improve the service | no | **not in SageMaker Studio**, *"regardless of whether you use the Free-tier or Pro-tier subscription"*. At the Free tier in a third-party IDE AWS **may** use it, *"for model training"* among other uses, and the opt-out is a per-user IDE setting *"your administrator will not be able to change"* |
  | Keys | — | AWS owned keys; customer managed keys are Pro and IAM Identity Center only |
  | Where processed | the `us.` profile's three US Regions | stored in `us-east-1`; *"powered by Amazon Bedrock"*, with cross-region inference inside the US |
  | Network path | a VPC endpoint in `us-west-2`, the proxy log silent | **the public internet through the proxy**: `com.amazonaws.us-east-1.codewhisperer` exists in `us-east-1` alone |
  | Models | pinned by the image and by the SCP's `NotResource` | chosen by AWS; the IDE picker lists Claude Sonnet models |
  | What this estate controls at the organization | the SCP pair of 6e 7.5 and decision 15 | allow or deny `q:` and `codewhisperer:` actions. The AI services opt-out policy does **not** reach the IDE |

  **As written, the Free tier does not meet the persistence clause**: the content is stored in AWS's
  `us-east-1`, outside the estate, with no setting this estate can declare. The alternatives are to leave
  Amazon Q closed, or to accept it for `Sandbox` as a named residual with its own row in
  [Stage 11](stage-11-dlp.md)'s threat model — and, if accepted, to state what may not be pasted into it.
  **Decision due 9.** This is the gate for everything below.

- **10.3 — [Claude and user] Which surface the estate supports.** Two surfaces reach the same space, and
  the vendor does not treat them as one product:
  - **the browser Code Editor or JupyterLab**, where SageMaker ships Amazon Q and signs it in with the
    space's IAM credentials. The SageMaker guide's statements govern it, including the one that content
    is not used to improve the service;
  - **a laptop's VS Code over Remote-SSH** (step 7), with the marketplace extension installed into the
    space's second IDE server. For a third-party IDE, the Q Developer guide's tier table allows the Free
    tier **only with a Builder ID** — a personal account outside the organization — yet the 2026-09-12
    call went out as the project role. **Which rule governs that surface, and whether its *Amazon Q: Share
    Content* setting is live there, is not documented.** The reading: the extension's identifier and
    version, the sign-in state its panel shows, that setting's state, and the CloudTrail principal of one
    successful call. **Decision due 10.** Recommended: the browser surface only, until the other is
    measured, since it is the surface the vendor's service-improvement sentence covers.

- **10.4 — [user] The Control Tower exemption.** The path 6e's runbook M5 carries: Control Tower →
  Enabled controls → `CT.MULTISERVICE.PV.1` → the `Interactive` row → *Update enabled control* → *Adding
  NotActions*. Add **exactly the actions the managed policy grants**: `q:StartConversation`,
  `q:SendMessage`, `codewhisperer:GenerateRecommendations`. **Never `q:*`**: the service's other actions
  include `q:PassRequest`, which lets Amazon Q call AWS with the caller's credentials, and agentic,
  artifact and transformation actions this step does not want. **`q:PassRequest` is already granted**,
  on a role this step does not name: `SageMakerStudioDomainExecutionRolePolicy` v23 carries it on
  `awsds-data-studio-domain-execution` (read 2026-09-18). That role lives in `Data Governance`, in the
  `Data` OU, so 10.5's deny on the `Interactive` document does not reach it: closing that door takes a
  statement on a document attached above `Data Governance`. Verified by reading the policy rather
  than by calling: `describe-policy --policy-id p-umksvu5a` from `Identity`, **92 → 95** entries. A
  further refusal in 10.7 names the next action to add, one at a time.

- **10.5 — [Claude⚡] The compensating denies.** The exemption opens three actions for every principal in
  the OU, in every Region — the shape 6e decision 15 answered for Bedrock, and it is answered the same way,
  in [`awsds-org-scp-ou-interactive.json`](../../../terraform-live/identity/org-policies/policies/awsds-org-scp-ou-interactive.json):
  - **the Region**: deny the three where `aws:RequestedRegion` is not `us-east-1`, the Region the Free tier
    stores and answers in;
  - **`q:PassRequest`, denied outright.** The **project role's** managed policy does not grant it
    today; the **domain execution role's** does, at v23 (read 2026-09-18, re-read 2026-10-17), and that
    role is in `Data Governance`, outside this document's OU. So this statement pre-empts a future
    version of the project role's policy and leaves the domain execution role's grant open (10.4). Both
    are AWS's documents, the project role's at version 75, and they move without this repository's say
    (Lesson 11). The vendor's own
    *"Deny Amazon Q permission to perform actions on your behalf"* is this one statement. Without it a
    future managed-policy version would let Amazon Q read the lake with a scientist's grants.

  `POLICIES.md` gains the rows in the sitting that attaches them, and the battery's phase 4b re-probes
  both statements where they live ([`scp-battery.md`](../runbooks/scp-battery.md)).

- **10.6 — [Claude] The network, which needs no change and a sentence saying so.** Every name passed on
  2026-09-12 through `.amazonaws.com`, which predates this step, so D38 needs no amendment and the plane
  no entry. [`docs/NETWORK.md`](../../NETWORK.md) gains the fact that Amazon Q is an AWS service the
  compute plane reaches **over the internet**, by name in the proxy log, with no endpoint possible from
  `us-west-2` — the one AWS dependency of a space that `NO_PROXY` cannot keep private.

- **10.7 — [user provokes, Claude records] Use it, and read the channels.** After 10.4 and 10.5, from the
  surface 10.3 chose: one chat prompt, and one inline completion in a Python file. Claude reads CloudTrail
  `us-east-1` for `q:SendMessage`, `q:StartConversation` and `codewhisperer:GenerateRecommendations`
  succeeding as the project role from the proxy's address; any new `AccessDenied` names an action 10.4
  did not list; the proxy log's names for the window; and the picker's model entries, dated. **10.1's
  refusal is the negative control**: the same principal, the same call, before the exemption.

- **10.8 — [Claude] The Free tier's limits, and who shares them. Read 2026-09-12** from the vendor's
  pricing page, which carries no date: **50 agentic requests per month**, and the Free tier's limits
  apply *"at the account level when logged in as an IAM user, or at the user level for AWS Builder ID
  users"*. The page says **IAM user**, and a space signs in as a **role**; that every scientist in
  `Sandbox` shares one allowance of 50 is likely, and is confirmed only by the first quota refusal. Two
  search summaries attributed the same sentence to SageMaker Unified Studio's user guide, whose pages did
  not render for reading. Pro, on the same page: USD 19 per user per month, transformation pooled at 4,000
  lines per user per month at account level, USD 0.003 per line beyond it. None of it is in the price list
  (`docs/PRICING.md`, *Amazon Q Developer*), so all of it is a dated reading. A refusal for quota reads differently from 10.1's, and the runbook names
  both wordings once 10.7 has seen them.

- **10.9 — [Claude] The runbook, `docs/plan/runbooks/amazon-q.md`**, written for two audiences as
  [`claude-code-sagemaker.md`](../runbooks/claude-code-sagemaker.md) is:

  | Section | Audience | What it holds |
  |---|---|---|
  | **§M — Deciding** | both | 10.2's table as measured, the surface 10.3 chose, and what the Free tier stores, where, under which keys |
  | **§I — What the infrastructure configures** | infrastructure | the managed policy's statements as they stand, the Control Tower exemption and its verification by reading, both compensating statements **verbatim**, the SMUS switch (the SSM parameters and the deny pair the vendor gives for turning Amazon Q off), the network reading, and how to close it again |
  | **§U — What the user does in the space** | data scientist | opening Amazon Q in the supported surface; what the sign-in looks like and what it must not be, a personal Builder ID; the *Share Content* setting and why it is off; the model picker; what may not be pasted; the failures and their causes |
  | **§P — Moving from Free to Pro** | infrastructure | below |
  | **§V — Reading it back** | both | CloudTrail `us-east-1` by event source, the proxy log by name, `describe-policy` for the ceiling, the SSM parameters |

  **§P — Free to Pro, each item a reading before it is an act:**
  1. **The Q Developer profile.** The console and the profile exist only in `us-east-1` and `eu-central-1`.
     With IAM Identity Center in `us-west-2`, the subscription is stored in `us-west-2` and **the data in
     the profile's Region**, `us-east-1` here. The account: SageMaker Unified Studio's guidance points at
     the account the domain lives in, `Data Governance`; a Region clause beside it contradicts the
     profile list above, and is read against the console before anything is created.
  2. **The domain prerequisite.** Pro requires IAM Identity Center users. This domain is IdC-based
     (`single_sign_on`, `user_assignment = AUTOMATIC`, `data-governance/governance/domain.tf`), so the
     prerequisite holds; a SageMaker AI domain would also need `AmazonQSettings={Status=ENABLED,
     QProfileArn=…}`, and how a V2 Unified Studio domain takes the profile is read at the time.
  3. **Subscribing users.** USD 19.00 per user per month (`docs/PRICING.md`) — a standing cost D12 sees,
     unlike the Free tier's, so 6e step 8.3's budget notification applies — and a per-user allowance
     where the Free tier's is shared.
  4. **Permissions the Pro path adds.** The vendor's policy for a Pro subscription names
     `q:GetIdentityMetaData` and `sts:SetContext`. Each is an identity grant, a Control Tower exemption
     and a compensating-deny entry, added by a refusal's name rather than in advance. `sts:SetContext` is
     already in the RCP's scope, and CLAUDE.md's standing rule about the RCP and `CT.STS.PV.1` applies.
  5. **What changes in the controls.** Content is no longer used to improve the service on any surface.
     Customer managed keys become available for agents in the IDE, which the estate's per-account key
     rule ([`docs/GOVERNANCE.md`](../../GOVERNANCE.md) §Encryption) then asks about. A profile in
     `eu-central-1` would need 10.5's Region list changed.
  6. **What does not change.** The content is still stored outside the estate, there is still no private
     path from `us-west-2`, and the models are still chosen by AWS. Pro does not satisfy 10.2's
     persistence clause either; it changes who may read the content, not where it lives.

- **10.10 — [Claude] Upkeep.** [`docs/REFERENCES.md`](../../REFERENCES.md) for the vendor pages;
  `docs/PRICING.md`'s section, written 2026-09-12; `POLICIES.md` with 10.5; `CLAUDE.md`'s routing table
  once the runbook exists; and an `AWS_STATE.md` exception for Amazon Q calls leaving the compute plane
  for `us-east-1` over the internet, if 10.2 accepts it — the second residency exception after 6e's
  `EXC-07`, and a different one, since that one is processing in transit and this one is storage.

### The combined Sandbox sitting: 6d's items in order

Written 2026-11-19 with nothing up, for day 1 of the combined Sandbox sitting the orchestrating session
runs ([`promotion.md`](../runbooks/promotion.md) §N.9): `make hub-up`, then `make up ENV=sandbox
GROUPS=mwaa`, with no GitLab and no Staging or Production egress. §N.9 holds the day's whole order, Stage
20's sitting A included. 6d's items need the hub and `sandbox/egress/` with the `mwaa` group, for 4.7's
workflow. Its values, read that day (the log): the domain `dzd-d8yrvx1ko7im6o`;
`eighth-experimentation` `avhvbqn37ty7m8`, with two Identity Center members, its owner and a contributor;
`test-experimentation` `4gqfau9xuo6e4w`, owned by the same user; the association
`awsds-prod-proxy-reconfigure`, `b9c438be-8de2-430a-9ed9-fb2cea9ff136`. Every space runs the house image,
version 13 since 2026-12-04 (2.7 step 8), in the blueprint's domain by choice in *Create space* (`EXC-26`); a remote-access space is
`ml.t3.large` or larger (`RI-2`), and a native run bills 0.050 USD/h on `sc.t3.medium`. 2.7 step 7 needed
GitLab and ran in R1 on 2026-11-22 ([`promotion.md`](../runbooks/promotion.md) §N.11.1 step 3).

**Before it, with nothing up**:

1. **[Claude] The readings**, done 2026-11-19 (the log): decision 6 re-planned unchanged;
   `production/proxy/` planned and kept out; 5.1 answered; 6.1 (viii)'s JupyterLab half answered; the
   three `datazone` quotas found raised by AWS in all three accounts, so 4.7 waits on no request.
2. **[user] What only the user gives**: the word naming decision 6's apply (step 2), given 2026-11-20; the
   contributor's sign-in for 7.6, in a browser profile of its own; the window for 7.5's monitored profile
   (step 9). 4.7's order is taken: its runs and negative before any Sandbox deny, decision 17 (a) as it
   stands (the user, 2026-11-19).
3. **[Claude⚡] Decision 17's deny in the targets**, `notebook-run.tf` in `staging/studio/` and
   `production/studio/`, written and planned 2026-11-19 and applied in both from `main` the same day, on
   the user's word (the log). It needed nothing up and is not part of the sitting.
4. **[Claude⚡] Decision 6's apply**, the sitting's step 2 below, on the user's word naming it, with nothing
   up before the day (`promotion.md` §N.6 item 3); the day's step 2 is then its re-plan, `No changes`.
   **Applied 2026-11-20** at 19:21 UTC from a tree equal to `main`'s (`30855d92`): `0 added, 1 changed, 0
   destroyed`, the parameter at version 12 with `sandbox-foundation` at 42 entries, the re-plan `No
   changes`, `DN-3` passing against the deployed parameter (the log).

**In the sitting**:

1. **[Claude] Tell the other sessions; [user] `make hub-up`.**
2. **[Claude] Decision 6's re-plan**, as `awsds-infra-prod`, from a tree on `main` (Lesson 79): the
   apply ran 2026-11-20 with nothing up (item 4 above), so the day runs the commands below without the
   last:

   ```bash
   ./scripts/gen-backend-hcl.py production networking && ./scripts/gen-tfvars.py production networking
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/networking init -backend-config=backend.hcl -input=false
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/networking plan -input=false -out="$HOME/tmp/networking-6d.tfplan"
   ```

   ```bash
   AWS_PROFILE=awsds-infra-prod terraform -chdir=terraform-live/production/networking apply -input=false "$HOME/tmp/networking-6d.tfplan"
   ```

   The plan read `0 to add, 1 to change, 0 to destroy` on `aws_ssm_parameter.proxy_allowlist` alone before
   the apply; the day's plan reads `No changes`, and any change stops the step. `production/proxy/`'s
   apply, which replaces the host with 6g decision 1's comment and would carry Stage 12 2.2's alarm action
   once written, stays out of this sitting.
3. **The render.** The association renders at the next :00 or :30 with the host running; at once instead,
   **[Claude⚡]** on the same word:

   ```bash
   aws ssm start-associations-once --association-ids b9c438be-8de2-430a-9ed9-fb2cea9ff136 --profile awsds-infra-prod --region us-west-2
   ```

   **[Claude]** The execution's `ResourceCountByStatus` reads `Success` 1. Its `Status` alone proves
   nothing: a stopped host's executions read `Success` with `{}` (`SUP-071`).

   ```bash
   aws ssm describe-association-executions --association-id b9c438be-8de2-430a-9ed9-fb2cea9ff136 --max-results 2 --profile awsds-infra-prod --region us-west-2 --query 'AssociationExecutions[].[CreatedTime,Status,ResourceCountByStatus]' --output text
   ```

   **[Claude⚡] `./aws/proxy.py --on-host`** (`ssm:SendCommand`): `PX-3` green, `sandbox-foundation` at 42
   entries. **[Claude] `./aws/dns-allowlist.py --from-api awsds-infra-prod`**: `DN-3` passes. The render's
   minute is step 6's start time.
4. **[user or the orchestrating session] `make up ENV=sandbox GROUPS=mwaa`** (§N.9's day 1);
   **[Claude]** `make status`.
5. **[user] The spaces**, in the portal:
   - in `eighth-experimentation`, a JupyterLab space on `ml.t3.medium` (4.7) and a Code Editor space on
     `ml.t3.large` with remote access on (7.5, 7.6's positive control, 7.7, 6.1 (viii));
   - the contributor, signed in on its own browser profile, a Code Editor space with remote access on in
     the same project (7.6's other user's space);
   - in `test-experimentation`, a Code Editor space with remote access on (7.6's other project).

   **[Claude]** Each space's domain, status and flag, by [`remote-ide.md`](../runbooks/remote-ide.md) §V's
   `list-spaces` and `describe-space`.
6. **[Claude] Decision 6's reading**, from the first app start after the render:

   ```bash
   aws logs filter-log-events --log-group-name /awsds/prod/proxy --start-time <the render, epoch ms> --filter-pattern '"dzd-d8yrvx1ko7im6o"' --profile awsds-infra-prod --region us-west-2 --query 'events[].message' --output text
   ```

   It closes decision 6 when the new app's `10.20.x` address reads `200 TCP_TUNNEL` on the name and no
   `403` for it follows the render: 3.4's refusals, 45 since 2026-09-11, stop. The log lags its events by
   minutes, so an absence is read after the lag ([`log-debugging.md`](../runbooks/log-debugging.md)).
7. **[user; Claude] 4.7, the native notebook run.** [user] In `eighth-experimentation`, a notebook whose
   one cell calls out with no proxy:

   ```python
   import urllib.request as u
   print(u.build_opener(u.ProxyHandler({})).open("https://checkip.amazonaws.com", timeout=20).read())
   ```

   run once with *Run in background*, once from a schedule set a few minutes ahead, and once as a
   workflow's *Notebook Operator* task. [Claude] In Sandbox's trail, and in Data Governance's if the call
   lands there, what each called (`StartNotebookRun` or `CreateTrainingJob`), as which role and session,
   with the `networkConfiguration` sent; during each run, any network interface it puts in
   `awsds-sandbox-vpc`. Then the negative, [user] from the JupyterLab space's terminal, as the project role,
   the notebook's id from `aws datazone list-notebooks`, by boto3 if the image's CLI lacks the command:

   ```bash
   aws datazone start-notebook-run --domain-identifier dzd-d8yrvx1ko7im6o --owning-project-identifier avhvbqn37ty7m8 --notebook-identifier <the notebook's id> --network-configuration networkAccessType=PUBLIC_INTERNET_ONLY --region us-west-2
   ```

   It closes 4.7 and `TM-34` either way. A refusal, or a run inside the VPC whose cell fails, shows the
   domain's VPC binding the request; a cell that prints an address, with no interface in the VPC, shows it
   does not, and decision 17 (b)'s deny follows. If the runs land in the VPC, Stage 8 5.6's lint learns the
   native operator's name. The schedule is deleted after. The project role holds
   `datazone:StartNotebookRun`, `ListNotebooks`, `GetNotebook` and `CreateNotebook` through
   `SageMakerStudioProjectRoleMachineLearningPolicy`'s `datazone:*Notebook*`, simulated 2026-11-20 with no
   resource named, and the Data Scientist's permission set holds none (the log), so a refusal is DataZone's
   answer, never IAM's. `promotion.md` §N.9.3 launches the three runs before Stage 20's sitting A and takes
   the negative after it.
8. **[user provokes, Claude records] 7.6**, on the split-tunnel profile or off the VPN:
   - the positive control: the owner's Toolkit, signed in to the domain, attaches to the owner's
     remote-access space;
   - another user's space: the owner attaches to the contributor's space the same way;
   - another project: from a terminal of the owner's `eighth-experimentation` space, as that project's role,
     the call below on the owner's own space first, which must answer, then on the `test-experimentation`
     space; the same call covers the contributor's space if the Toolkit does not list it.

   ```bash
   aws sagemaker start-session --resource-identifier <the space's ARN> --region us-west-2
   ```

   [Claude] Each refusal's `errorCode` and `errorMessage` in Sandbox's trail. It closes 7.6 when both read
   *no identity-based policy allows*; a refusal naming a permissions boundary or a service control policy
   is another control answering (Lesson 24).
9. **[user; Claude] 7.5's monitored half**, in a window the orchestrating session announces: every
   session's shell runs `proxy-on` first, since `NO_PROXY='*'` hangs every AWS call under this profile,
   and the window ends with the split-tunnel profile back. [user] The monitored profile up, then the pinned
   client from a terminal that ran `proxy-on`:

   ```bash
   A="$HOME/Applications/vscode-1.119.1/Visual Studio Code.app"; "$A/Contents/MacOS/$(defaults read "$A/Contents/Info" CFBundleExecutable)" &
   ```

   then the Toolkit, then the deep link, each attaching to the owner's remote-access space. [Claude]
   `StartSession`'s `sourceIPAddress` for each, expected the proxy's public address (`RI-5`, or
   `remote-ide.md` §V's `lookup-events`), and `/awsds/prod/proxy`'s `CONNECT`s to
   `api.sagemaker.us-west-2.amazonaws.com` and `ssmmessages.us-west-2.amazonaws.com` from `10.90.0.x`.
   It closes 7.5. The client's executable is read from its bundle, `Code` in the laptop's current client
   (1.146.0, read 2026-11-20); with no pinned client, `A` is `/Applications/Visual Studio Code.app`, which
   serves this reading, the pin being a choice ([`remote-ide.md`](../runbooks/remote-ide.md) §W).
10. **[user; Claude] 7.7, a session after the portal's logout**, back on the split-tunnel profile: with a
    remote session open on the owner's Code Editor space, the user signs out of the portal and runs `date`
    in the remote terminal at +5 and +30 minutes. [Claude] No `StartSession` follows the sign-out, so one
    session carried both commands. It closes 7.7 as *survives at least 30 minutes*; the 12-hour bound stays
    AWS's word.
11. **[Claude] 6.1 (viii)'s Code Editor half**, in 7.7's wait, about 10 minutes after the Code Editor
    session began, the app's address from step 6's `200` line:

    ```bash
    aws logs start-query --log-group-name awsds-sandbox-vpc-flow-logs --start-time <epoch s> --end-time <epoch s> --query-string 'filter srcAddr = "<the app address>" | stats count(*) as flows, sum(bytes) as totalBytes by interfaceId, dstAddr, dstPort, action' --profile awsds-infra-sandbox-1 --region us-west-2
    ```

    ```bash
    aws logs get-query-results --query-id <the query id> --profile awsds-infra-sandbox-1 --region us-west-2
    ```

    Each interface is named by `describe-vpc-endpoints` while `sandbox/egress/` is up. It closes 6.1
    (viii) with JupyterLab's half of 2026-11-19.
12. **[user] Before the downs**: 4.7's schedule deleted, every space stopped, every portal tab closed. The
    downs are the orchestrating session's.

**The remainder after day 1.** On 2026-11-21 steps 1 to 8 ran and 7.6 closed; the user deleted the spaces
and lowered the estate before step 9 ([the log](../../log/log-stage-06d-unified-studio-remainder.md)).
Steps 9 to 12 need the hub and `sandbox/egress/` on the base endpoint set, about 75 minutes, last in
[`promotion.md`](../runbooks/promotion.md) §N.6 item 7's later Sandbox sitting, SB1 on 2026-12-13 in §N.12.1,
whose one raise carries them, since the user left them out of §N.9's day 2 and day 3 on 2026-11-22 (the log):

1. **[user] The owner's remote-access Code Editor space** in `eighth-experimentation`, `ml.t3.large`,
   remote access on, in the blueprint's domain. **[Claude]** Its domain, status and flag by
   [`remote-ide.md`](../runbooks/remote-ide.md) §V; a space in the `Tooling` domain, as the portal made one
   at 07:34 on 2026-11-21, is deleted and made again. `code`, made by the user at 20:08 on 2026-11-21 with remote
   access on in the blueprint's domain, stood with its app deleted on 2026-11-22 and was deleted by the user at
   01:24:59 on 2026-11-23 (the log), so this item makes the space.
2. **[user; Claude] 7.5's monitored half**, step 9, by the deep link alone: Toolkit 4.20.0 lists no space
   of the blueprint's domain (`SUP-398`). With the monitored profile up, Chrome quit and relaunched with
   the proxy flag ([`client-vpn-proxy-configuration.md`](../runbooks/client-vpn-proxy-configuration.md)
   §4.1 [c]), whose bypass list keeps the Toolkit's `localhost` callback direct, and with
   `--profile-directory="<directory>"` naming the Data Scientist User's profile, the *Profile Path*'s last
   component in that profile's `chrome://version`, so its window opens in front; VS Code started from a
   terminal that ran `proxy-on`. The link is pressed from that profile. The server's copy opens a portal tab
   in the front Chrome window and waits 40 seconds for it (`SUP-399`), so that profile stays in front and
   Remote-SSH's *Retry* asks again. If *Retry* times out again, the client stops there: the timeout is
   `SUP-399`'s second reading, 7.5's monitored half reads the first connection's `StartSession` and
   `CONNECT`s, 7.7 waits on a client that holds a session, and item 4 runs on the app the portal's *Open*
   starts. **[Claude]** The `CONNECT`s from `/awsds/prod/proxy`, with no `--on-host` read.
3. **[user; Claude] 7.7**, step 10, on step 2's session, back on the split-tunnel profile with Chrome
   relaunched without the proxy flag and with the same `--profile-directory`. A reconnection after the
   sign-out needs a portal refresh the browser can no longer give (`SUP-399`), so the step reads whether one
   SSH connection carried both commands. The switch of profile may drop the connection: a command in the
   remote terminal before the sign-out shows it alive, and a reconnection then takes its refresh from the
   owner's profile in front, its `StartSession` before the sign-out, which the reading allows.
4. **[Claude] 6.1 (viii)'s Code Editor half**, step 11, in 7.7's wait. The app's address is this sitting's:
   step 6's filter run from item 2's app start, the other spaces stopped, gives its `10.20.x` on the
   `200 TCP_TUNNEL` line. The address step 6 read on 2026-11-21 belonged to an app deleted since.
5. **[user] Step 12**: the space stopped or deleted and every portal tab closed; then the lowering. 4.7's
   schedule and the contributor's `code` space were deleted on 2026-11-21 (the log).

About 2.5 to 3 hours of 6d's rows, part of them beside other stages' rows: steps 1 to 4 about 30 minutes,
less with `start-associations-once`; 5 and 6 about 20; 7 about 60, each run's compute start and the
trail's delay included; 8 about 20; 9 about 20; 10 and 11 about 35 together.

## Deliverables

- The house image registered, selectable and pulled across the account boundary.
- A working session's friction list under the proxy, and the `NO_PROXY` contract proven by a CloudTrail
  reading.
- A Studio-authored workflow's definition run through the promotion lint and its refusal recorded (4.3),
  with its run identity recorded and the workers' network shape handed to Stage 10. The definition that
  passes the lint is the application repository's (D41), since the portal saves the project's values.
- Idle shutdown and `make down` both observed; the Studio layer table written; the hub precondition
  exercised.
- Seven verification rows answered, or explicitly re-homed with an owner.
- **The Code Editor's extension gallery working through the proxy, or the loss recorded** — with the
  mechanism that delivers the variables to a VS Code server **named**, not assumed.
- **The build plane `open` on the running host**, D38 §6's amendment carried through code, parameter and
  `squid.conf`, with one full build and push exercised across it.
- **The remote-IDE channel opened once from the laptop** — the endpoint set it needs under design B, the
  principal that calls `StartSession`, 6a step 3.2's two denies exercised, the 12-hour residual measured
  rather than restated, and the client half in a runbook the routing table points at.
- **Amazon Q Developer's Free tier either closed by a recorded decision or opened on purpose** (step 10):
  10.2's answer against the persistence clause, the surface named, the Control Tower exemption and its two
  compensating denies exercised, and `docs/plan/runbooks/amazon-q.md` carrying the infrastructure half,
  the user half and the move to Pro.

## Validation

`./aws/studio.py` all-pass with one Interactive account; `US-10` zero running apps after `make down`;
`./aws/egress.py` showing no NAT and no default route while a session runs; `./aws/dns-allowlist.py`
`DN-3` **and** `DN-4` green and `./aws/proxy.py` `PX-3` green after the step 8 / step 9 apply, and after any
ACL entry step 3 or step 7 adds; the deny pair's two wordings in the log, and the remote-IDE
pair's two alongside them; one `sagemaker:StartSession` in CloudTrail **for the chosen method**, its caller
and `sourceIPAddress` recorded, and `./aws/remote-ide.py` `RI-1`..`RI-5` green.
If step 10 opens Amazon Q: `describe-policy` on `p-umksvu5a` reading 95 `NotAction` entries, a
`q:SendMessage` succeeding in CloudTrail `us-east-1` as the project role beside 10.1's refusal of the same
call, and `q:PassRequest` refused naming the `Interactive` document.

## Cost

No standing cost of its own. A session costs the Sandbox `[E]` endpoint set plus the space's instance; the
workflow measurement costs MWAA Serverless task-hours with a one-minute minimum. Both rates come from
`docs/PRICING.md` as 6c step 7.4 leaves them. **Step 7 can add a line rather than an hour:** each endpoint
7.1 turns out to require is USD 0.010/h per AZ in this Region ([`docs/PRICING.md`](../../PRICING.md) §3) —
`[E]`, so it is up only while `egress/` is, and it is a *recurring* cost decided by a *one-off*
measurement. **Step 10's Free tier costs nothing**, and there is no endpoint to buy, since none exists
from `us-west-2`. Pro is USD 19.00 per subscribed user per month (`docs/PRICING.md`), a standing cost.

## Decisions due while executing

1. ~~**Whether `codewhisperer` joins the Sandbox proxy list** (3.5). Recommended: no, until asked for.~~
   **Overtaken 2026-09-12, by measurement.** It never needed to join: the plane's `.amazonaws.com` entry
   already passes every name Amazon Q uses, and what refused it was the Control Tower Region ceiling. The
   question that remains is decision 9's.
2. **Which portal surfaces of the optional endpoint table this estate actually uses** (3.6) — each one used
   is an endpoint to add, each one unused is a line not to pay for. Read 2026-10-17: the Query editor's
   239 `sqlworkbench` calls since 2026-09-12 all came from the browser, none through an endpoint, so that
   surface needs none.
   **Taken 2026-11-17 by the user** (a card at 23:08 UTC, *"Fechar: nenhum endpoint a mais"*): no
   endpoint of the optional table is added. `logs` already has one in every VPC (`core_services`), and
   the Query editor calls from the browser; 3.6's named gap is closed.
3. **Whether a space is created with remote access enabled, and whether that becomes the default** (7.3).
   Recommended: one space by hand, default off until 7.7 reads the 12-hour residual.
   **Taken 2026-11-17 by the user** (a card at 23:11 UTC, *"Por espaço, padrão desligado"*): remote
   access stays the per-space toggle AWS offers, off by default; a member turns it on in their own space,
   and the default is read again once 7.7 has measured the residual.
4. **Which connection method is the estate's, and where the tag-scoped `StartSession` pair belongs** —
   the method decides the perimeter.
   The SMUS guide names the **project role** as the principal that must hold `StartSession`, and says
   AWS's managed policy already grants it *"for the spaces they own"* — conditioned on the same two tags
   the estate's denies use, in **Allow** form, on the principal that makes the call. With the **deep
   link** the portal makes that call server-side as the project role: `DenyControlPlaneOffVpn` never sees
   it, the portal is reachable off-VPN (INT-16) and the data channel is a token-bearing WebSocket, so
   **that method is usable entirely off the VPN** — and on the VPN it is the one most likely to time out
   (7.1's environment catch). **Under the split-tunnel profile (6c pass 8) that timeout disappears**: the
   browser-launched process dials `ssmmessages` on the laptop's own uplink, and the `StartSession` is the
   project role's, server-side, so Method 1 is expected to work with nothing configured; 7.5 reads it
   under both profiles before the method is chosen. With **SSH or the Toolkit** the laptop's own
   credentials call it, so the VPN statement applies — but the persona sets hold no Allow, and a persona
   session carries **no** `AmazonDataZoneProject` / `datazone:userId` principal tag, so `StringNotEquals`
   against an unresolvable variable is true for every space: **the pair would deny everything, not
   scope**. The guard `policies-sagemaker.tf`'s comment describes (*"a deny is what survives someone else
   granting it"*) is a kill-switch wearing a scoping's name. **No method is both VPN-bound and scoped
   today.** Recommended, if
   the objective's VPN-only is to be true of this channel: **Method 3** (the SSH `ProxyCommand` script)
   as the estate's method; a tag-scoped Allow on the persona sets keyed on something a persona session
   carries — the vendor's own ABAC example uses `IDC_UserName` via Identity Center *attributes for access
   control*, with the space tagged by hand at 7.3 — and the pair rewritten to the same key; and
   `sagemaker:StartSession` **denied on the D13 boundary**, which closes the deep link's project-role path.
   If the deep link is chosen instead, AWS's Allow conditions are the scoping, the estate's copy goes to
   the boundary as conditions, and Stage 11 records that the VPN-only sentence is **not true of this
   channel**. Choose after 7.4/7.5 have read each method's caller and address, not before.
   **7.4 and 7.5 have now read them (2026-09-11), and the premise is confirmed and sharpened.** Both
   methods that work — the deep link and the Toolkit — call `StartSession` as the **project role** from
   the client's own public address, off the VPN, so `DenyControlPlaneOffVpn` and the 6a pair are inert
   and the Toolkit is not the persona path this table assumed. The repair therefore has to land on the
   **project role**, and two keys exist without enabling attributes for access control:
   `aws:SourceIdentity` (the role session carries the Identity Center user id, and the space carries the
   same id in `OwnershipSettings.OwnerUserProfileName`) for the *whose space* half, and `aws:SourceIp`
   against the proxy's Elastic IP for the *VPN-only* half. The decision also has a second object now:
   the channel moves **files** in both directions and no hostname list describes it, so choosing a method
   is also choosing whether that path is acceptable or belongs to Stage 11.
   **Two readings of 2026-09-12 narrow it** (`./aws/remote-ide.py`). **The *whose space* half is already
   AWS's**: `RI-3` reads the project role's only `StartSession` Allow as
   `SageMakerStudioProjectRoleMachineLearningPolicy` v43, conditioned on the project and user tags, and
   `RI-4` reads the persona pair on the same two keys. What is left of that half is that the scoping is a
   managed policy this repository does not version — `RI-3` and `RI-4` are what notice it moving. **The
   *VPN-only* half is dissolved by [D39](../decisions/D39-access-by-identity.md)**: a person reaches AWS by
   identity from any network, so the `aws:SourceIp` repair that would have refused all 14 of that week's
   sessions (`RI-5`, every one from a laptop's own uplink) is not owed, and the remote IDE stays usable
   under both profiles. What is left to decide is the method, with the Toolkit and the deep link both
   measured working as the project role, and whether the file channel in both directions is acceptable,
   which [Stage 11](stage-11-dlp.md) step 3.3 records. Recommended: the Toolkit, as
   [`remote-ide.md`](../runbooks/remote-ide.md) describes it.
   **Taken 2026-11-17 by the user** (a card at 23:14 UTC, *"Os dois, como a AWS oferece"*): both methods
   AWS offers are the estate's, the Toolkit and the portal's deep link, each the project role from the
   laptop's own address; the file channel in both directions stays Stage 11 step 3.3's, and
   `remote-ide.md` §W carries both.
5. **How the VS Code server reaches the space** (7.1 (c)): the client settings (recommended), the four
   Microsoft names on the compute plane, or the pre-packaged tarball by lifecycle configuration.
   **Answered by measurement 2026-09-11, and none of the three had to be chosen.** The space tries the
   vendor's default — `update.code.visualstudio.com`, `403 TCP_DENIED` × 3 — and Remote - SSH falls back
   to copying the server from the laptop on its own (`Copying VS Code Server to host with scp`). The
   extension half behaves identically: `marketplace.visualstudio.com` `403` × 7, and the `.vsix` arrives
   through the session. **No Microsoft name joins the compute plane**; the two client settings
   (`remote.SSH.localServerDownload: always`, `remote.downloadExtensionsLocally: true`) only remove the
   refusals from the path. The cost to the estate is zero, and [`remote-ide.md`](../runbooks/remote-ide.md)
   §N carries the readings.
6. **Which compute-plane names step 3 adds** (3.1): every `403` the proxy logs is a name to allow or a loss
   to record — `conda` and CRAN are the two expected, and Julia/R are image-delivered by design.
   **Partly taken 2026-09-08 (the user): `open-vsx.org` is allowed**, authored at 8.1 after a Code Editor
   space failed on its own startup — a gallery is the same class of path as `pypi.org`, which this plane
   already carries, so refusing it would leave the same perimeter with an ecosystem arbitrarily missing.
   **Its evidence was a DNS refusal, not a `403`**, which qualifies this decision's own instrument: a name
   missing from this plane can fail **without ever reaching the proxy's log**, so "every `403` the proxy
   logs" is a floor on the list of names to decide, never the whole of it. **`conda` and CRAN stay open**,
   and 8.2 added **three more candidates**: `idetoolkits.amazonwebservices.com`, `api.github.com`,
   `raw.githubusercontent.com`.
   **Taken in full 2026-09-09 (the user) and applied the same day; it subtracts as well as adds.**
   Allowed as one block, on the reasoning that each is the IDE working normally: the gallery's **two**
   names (`open-vsx.org` + `openvsx.eclipsecontent.org`, 8.6) and the IDE's own three
   (`idetoolkits.amazonwebservices.com`, `ide-toolkits.app-composer.aws.dev`,
   `sagemaker-unified-studio-mcp.us-west-2.api.aws`) — none of which has a VPC endpoint, the test that
   keeps an allow-list entry from being a bypass-list one.
   **Refused: `api.github.com` and `raw.githubusercontent.com`. Removed: `github.com`, which was already
   on the plane and worked** (3.1 clones a repository from a space, 2026-09-08).
   A name is judged by whether an *interactive compute* plane should reach it, not by whether it works,
   and source control is the path by which code — and whatever a notebook has put beside it — leaves a
   governed environment. `objectives.md` carries data-leakage protection as a requirement of its own.
   **What it cost**: `clone`, `fetch` and `push` from a Sandbox space failed until 2026-09-19. **The build plane is
   unaffected** — `production-foundation` is `open`, so the buildbox and the future pipeline still reach
   GitHub, which is where a build belongs.
   **Closed 2026-09-11 on its original two (the user): CRAN in, conda out.** `install.packages` was
   measured as `403 TCP_DENIED` on `cloud.r-project.org` against a working positive control in the same R
   process, and the name is added to `proxy_allow_sandbox` on the reasoning that already put `pypi.org`
   and `index.crates.io` there — the plane carries code download for three of the four languages and R
   was the one arbitrarily without it. `repo.anaconda.com`, read `403` the same day, is the negative
   control and stays refused: the image build reaches conda through the `open` build plane, and a solver
   run inside a space would move the SageMaker Distribution's own pins. **Applied the same day**, and
   the in-space proof followed one association interval later: `install.packages("R6")` succeeded at
   19:31:56Z against three refusals at 19:17:43Z from the same container, which is also this estate's
   measurement of what a plane edit costs in time — an apply plus at most one half-hourly interval.
   **Read back on the host 2026-09-09, `PX-3` green**: `sandbox_foundation allowlist 24`, *entry for
   entry*, the association having run at 01:31:18 after the 01:24:39 write. **That verdict is what says
   `github.com` is gone** — the drop-in lists what a plane allows and never what it stopped allowing, so
   a removal leaves no trace a reader could grep for, and only the parameter-against-host comparison can
   see one. It also resolves the interpolation end to end: the host carries the region expanded, which no
   reading of the `.tf` alone could confirm.
   **The running file shows three planes against the parameter's five**, as 9.4 recorded: an empty
   `allowlist` plane renders as nothing, so `production-workloads` and `staging-foundation` are absent
   from the file entirely. `PX-3` still reads *5 planes* because it compares against the parameter, which
   is the source of truth for which planes exist.
   **GitHub came back on 2026-09-19 (the user)**: the three names restored (parameter v10, 32 entries)
   and nine more of the family the same evening (v11, 41 entries, twelve GitHub names), `ssh.github.com`
   left off; the argument above stays beside the entries in `hub-anchors.tf` (the log's fifteenth
   sitting).
   **One name is still undecided**: `dzd-<id>.sagemaker.us-west-2.on.aws`, the domain's own URL, which
   a Studio component asks for at every app start (3.4) and which has no endpoint. `/awsds/prod/proxy`
   holds 21 refusals of it, `403 TCP_DENIED`, from 21 Sandbox addresses between 2026-09-19 and
   2026-10-16 (read 2026-10-18): a name to allow or a loss to record.
   **Taken 2026-11-17 by the user** (a card at 23:17 UTC, *"Liberar o nome exato"*): the exact name
   joins `proxy_allow_sandbox` at the next `production/networking` apply, made in a hub sitting so `PX-3`
   reads it on the host one association interval later. Decision 6 is closed.
   **Written 2026-11-18** in `hub-anchors.tf` as `dzd-d8yrvx1ko7im6o.sagemaker.${var.region}.on.aws` and
   planned the same day: `0 to add, 1 to change`, the parameter at version 11 and `sandbox-foundation` from
   41 entries to 42. Until the apply `./aws/dns-allowlist.py` reads the name `DN-3` *only in code*.
   **Applied 2026-11-20** at 19:21 UTC with the hub down, on the user's word: the parameter at version 12,
   `DN-3` passing. The host carries the name from the association's first run after `make hub-up`, since
   the user data renders at first boot only, so `PX-3` and step 6's reading belong to `promotion.md`
   §N.9's day 1.
7. **Whether the build plane's deny list stays empty** (9.6). Empty by decision today; Stage 11 owns the
   policy that would fill it.
8. **How the six proxy variables reach a space** (2.2, 8.4), opened by the measurement of 2026-09-10:
   the app image configuration cannot carry `NO_PROXY` — 256 characters per value against 1,442 —
   so the mechanism this stage assumed does not exist. **Taken the same day by the user: the `ENV` in
   the Dockerfile.** The two it was chosen over: a **lifecycle configuration** (fits in 16 KB, but has
   no update API and cannot be deleted while a domain references it, so every list change is a
   detach/replace/re-attach in a console the CLI cannot stand in for), and a **`NO_PROXY` compressed to
   suffix form** (fits, and `UpdateAppImageConfig` would make a change an in-place apply — at the price
   of a perimeter change, since every AWS name in the Region would then bypass the proxy and a service
   with no endpoint would become a silent timeout rather than a public call).
   **Delivered in code the same day**: [`gitlab/awsds/dev-env/dev-env/Dockerfile`](../../../gitlab/awsds/dev-env/dev-env/Dockerfile)
   §7 sets the six variables plus `/etc/apt/apt.conf.d/01proxy` and a sudoers `env_keep`, with
   **`NO_PROXY` as a dated literal** — Sandbox's, 50 entries and sha256 `856bc57bb…` when first written,
   70 entries and `aafa08da98a61f5c` from 2026-10-10 through version 9 (`default-v0.8.0`), the output
   `no_proxy_all_groups` verbatim, and 72 entries and `6faf2e4761622508` in the copy under `gitlab/`
   since PR #172 (2026-10-18), a proposal for the next release — and
   the command that refreshes it in the comment beside it; the `ARG` stays as its default, so another account
   overrides it at build time without editing the file, and an empty override still **fails** the
   build, because an image carrying a proxy and no bypass list works while losing the perimeter.
   **What it costs is a standing obligation rather than a one-off**: the image is shaped by one VPC's
   endpoint list, so a change there is a Dockerfile edit, a rebuild, a new tag, a version replace and a
   re-attach, and no gate sees it. Two readings make it visible instead — `./aws/devenv.py`
   (`DE-1`..`DE-6`) compares the literal and the registered version's baked list with
   `no_proxy_all_groups` and names each side's extra entries, and `/opt/awsds-proxy.txt` inside a space
   carries the digest of what was actually baked;
   [`runbooks/dev-env.md`](../runbooks/dev-env.md) §E carries the chain and both comparisons. **Rebuilt**: `default-v0.2.0` (2026-09-11) was the first image to carry the literal, and every release
   since has ([`gitlab/awsds/dev-env/README.md`](../../../gitlab/awsds/dev-env/README.md) §*The releases*).
9. **Whether Amazon Q Developer's Free tier is opened at all** (10.2). As written, it does not meet the
   persistence clause Stage 6e was built to satisfy: the content is stored in AWS's `us-east-1`, outside
   the estate, under no setting this estate can declare. Open it as a `Sandbox` residual with its own row in
   Stage 11's threat model, or leave it closed. Everything else in step 10 waits on this.
   **Taken 2026-11-17 by the user** (a card at 23:21 UTC, *"Manter fechado"*): the Free tier stays closed,
   refused by the Control Tower Region ceiling, and the lab's assistant stays Claude Code on Bedrock (6e).
   Steps 10.3 to 10.10 and decision 10 do not run. The ceiling is what holds it (`TM-11`), so a change that
   puts `us-east-1` in the ceiling reads this decision first.
10. **Which surface is supported** (10.3): the browser Code Editor or JupyterLab, which the SageMaker
    guide covers, or also a laptop's VS Code over Remote-SSH, whose rules the vendor does not state for
    this setting. Recommended: the browser surface only, until the other is measured.
    **Moot since 2026-11-17**: decision 9 keeps the Free tier closed.
11. **Whether `lakeformation` leaves the Sandbox endpoint list** (3.7). Every Lake Formation call in the
    90-day CloudTrail window arrived service-side or from a laptop, none through the endpoint, so the
    endpoint serves no flow this estate has run and costs USD 0.010/h per AZ while `sandbox/egress` is up.
    The counter-argument is a flow not yet built — an engine in a space vending its own credentials — for
    which the endpoint would be the only door under design B. Recommended: keep it until Stage 10 names
    the engines, then read again. **Carried by [Stage 10](stage-10-orchestration-promotion.md) step 0.5**,
    which reads Stage 9 step 2.4's Glue job for `vpcEndpointId` and removes or keeps the endpoint on it;
    removal is a recipe change too, since the image's `NO_PROXY` names `lakeformation.<region>.amazonaws.com`.
    **Taken by the user 2026-10-24, as recommended: keep it** (the log). Stage 10 0.5 read Stage 9's Glue
    job vending through Production's `lakeformation` endpoint on 2026-10-23, which is the flow a Glue job or
    session of a Sandbox project on the lake share would be.
12. **What the Studio apps' logs live in** (6.2). The apps write to `/aws/sagemaker/studio`, a group no
    slice declares and that never expires, while the group Stage 6a created for them stays empty. **(a)**
    Adopt the default group into `sandbox/sagemaker/` with the retention the empty group carries, and stop
    creating the empty one — an import and a plan, reversible. **(b)** Set retention on it by hand — one
    write, which the next reader cannot see from any slice (Lesson 35). **Recommended: (a).** Neither gives
    an alarm on running apps, and neither is needed for one: `AWS/Usage` `ResourceCount` counts them per
    type, and Stage 12's `sandbox/observability/` alarms on it since 2026-10-18 (step 6.2); the cost half
    of that alarm is 6e step 8.3's budget notification. **The
    subject is a family, not one group**: `AWS_STATE.md` `EXC-10` counts 14 never-expiring groups in
    Sandbox on 2026-10-17 (this one, `/aws/sagemaker/ProcessingJobs`, eight `/aws/mwaa-serverless/`
    groups and each project's `datazone-<project>-dev/error` and `/output`) and asks for one decision
    over all of them, which is this one. A project's deletion removes none of them: in Staging it left the
    same family and the stack's `datazone-<project>-dev`, at 731 days, until they were deleted by hand
    (Stage 18 8.1, 2026-10-22).
    **Taken 2026-11-17 by the user** (a card at 23:23 UTC, *"Política de retenção da conta"*): an
    account-level retention policy, [Stage 19](stage-19-smus-native-data-product.md) decision 27 (d)'s
    mechanism with the prefixes of `EXC-10`'s family, each project's stopping at its `-dev/` so the
    parent keeps its 731 days, declared in a Sandbox `[P]` slice once the AWS provider accepts
    `RETENTION_POLICY` (`upstream-releases.md`). `EXC-10` stands until then; the days are set when the
    slice is written.
13. **Whether a space may start on any image but the house image.** Measured 2026-09-12, the case it
    answers: a space created on AWS's SageMaker Distribution by mistake had no proxy variables and no
    Claude Code settings, a client in it — the Claude Code extension, by every sign — asked for
    `api.anthropic.com`, and **the DNS Firewall was the
    only barrier left** — it held, 46 blocks. The control exists in the catalogue: `accessanalyzer
    validate-policy` accepted `sagemaker:ImageArns` on `CreateApp`, `CreateSpace` and `UpdateSpace` and
    `sagemaker:ImageVersionArns` on `CreateApp`, both typed as ARNs (so `ArnNotLike`, not a string
    operator), and rejected a bogus key beside them as the control. **What the catalogue does not
    establish is that `CreateApp` publishes the key at request time** — 6e's `DataRetentionMode` had the
    same gap and a canary probe closed it — nor that it populates for an app that names AWS's image by
    alias, which is how the distribution is referenced. The deny would sit on the D13 boundary, which
    reaches the project role that creates apps. **Its cost is the SMUS default JupyterLab space**, which
    runs `sagemaker-distribution-cpu` and would stop starting unless AWS's image is exempted by ARN.
    **Read from the trail 2026-10-17** (113 `CreateApp` since 2026-09-12): a start a person makes always
    names `sageMakerImageArn`, AWS's image by an alias and never by a version ARN; the service's own
    start when a space is created, `invokedBy` SageMaker on the project role's session, sends
    `resourceSpec: {}`, 26 times. So the deny meets an absent key on one start in four and needs a `Null`
    case, or that start runs on the space's default image.
    Recommended: probe it in `Policy Canary` first, then choose between house-image-only and
    house-image-plus-AWS's-distribution.
    **Taken 2026-11-17 by the user** (a card at 23:24 UTC, *"Casa e distribuição da AWS"*): a space starts
    on the house image or on AWS's SageMaker Distribution, as SMUS creates its default space, and no deny
    is written. The barrier against the internet stays the missing route and the DNS Firewall (`TM-10`).
14. **Whether the portal's notebook operator runs in this estate** (step 4, the 2026-09-10 re-runs). A
    *Notebook task* is a `CreateTrainingJob` the D13 boundary refuses, and four of the five conditions
    the call meets are not expressible in a workflow definition, so no edit to the YAML repairs it.
    **(a)** Scope the boundary's four job denies (`DenySageMakerJobsOffVpc` and its network-isolation,
    inter-container-encryption and volume-encryption siblings) so the `AmazonMWAAServerless` session is
    out of them, a real widening of D13's compute perimeter. **(b)** Do not use the portal's notebook
    operator: orchestrate from Stage 10's own DAGs with an operator this repository controls, which can
    pass a full `VpcConfig`, and treat *Workflows → notebook task* as a portal feature this estate does
    not offer. **(c)** Record the loss. **Recommended: (b)**: the boundary stays intact, and Stage 10
    authors its own DAGs anyway. The refusal belongs to this operator, not to the surface: a
    portal-authored `S3CopyObjectOperator` task finished `SUCCESS` as the same role (`simple-s3-copy`,
    2026-09-10). Query-book and Visual ETL tasks are unmeasured; the documentation read 2026-10-13
    schedules both as a training job ([`docs/SMUS.md`](../../SMUS.md), the workflow surface).
    **Taken 2026-10-10 (the user): (b).** The boundary stays as it is, and *Workflows → notebook task* is
    a portal feature this estate does not offer. Workflows orchestrate with operators this repository
    controls, and the implementation explores `PythonOperator` and `BashOperator`, whose code travels as
    the workflow's `Code` object (D28 class (2b), Stage 10 step 2). Stage 8 5.6's lint refuses
    `SageMakerNotebookOperator` by name, so the refusal reads as this decision rather than as a generic
    project-scoped reference.

15. **Whether a Sandbox profile moves its spaces to the `SageMakerAIDomain` blueprint, and whether RStudio
    comes with it** (step 2; [`upstream-releases.md`](../upstream-releases.md), read 2026-10-30). The blueprint
    of 2026-10-20 carries the image attachment, the default image, the idle settings, the hidden instance types
    and the volume ceiling as profile parameters, Terraform's in `governance/profiles.tf`, where today
    `CustomImages` is a hand `UpdateDomain` on `Tooling`'s domain (2.1, Lesson 60) and a reconciliation may reset
    it (2.4). Its pin is a version number per profile, so a house-image release becomes a profile change and an
    *Update project* per project, where Stage 8 decision 7's open entry lets the portal offer every version.
    RStudio needs the same blueprint with `enableRStudio` `true`, which no later edit turns off, a Posit
    Workbench licence (no AWS rate; License Manager at no charge) accepted in Sandbox, an inline policy written
    by hand on each project role, an EFS home and service-managed security groups in the project's VPC, and
    runs Posit's image with none of decision 8's proxy environment. **(a)** A pilot profile beside
    `experimentation`: `Tooling` with `enableSpaces` false and this blueprint with the house image pinned, one
    project, the readings of 2.4 and `US-1`..`US-10` before and after, RStudio off. **(b)** The same with
    `enableRStudio` `true` and a licence, once the pilot reads clean. **(c)** Stay on `Tooling`'s domain.
    **Recommended: (a), after the console wizard's fields are read (Lesson 39) and the portal's *Blueprints* tab
    seen**: the attachment leaves the hand step and the reconciliation question closes by construction; (b) is a
    licence and a second runtime the proxy does not reach, weighed when R work asks for it. The user's; the
    waiting list carries it. **Taken 2026-10-30 by the user as (b)**, on `experimentation` rather than a
    pilot profile: the code couples a profile's list to `category_one_blueprints`, so the name joins the
    category and lands in the profile as `ON_DEMAND` at order 13, where no project gets the domain until
    an owner enables it from *Code spaces*; `test-experimentation` is the pilot project, and step 2.6 the
    sequence. The licence and the inline policy stay the user's acts (the waiting list).
16. **Whether the `SageMakerAIDomain` blueprint becomes the standard for every Sandbox project** (2.6, 2.7).
    Written 2026-10-30 from the pilot's readings; the user's. **The state it starts from, read 2026-10-30 with
    nothing up**: Sandbox holds three SageMaker AI domains in one VPC, on the same two subnets. The pilot's
    `d-odhynkcev3yw` (`test-experimentation`, environment `c9ge4welc308pc`) carries `CustomImages` naming
    version 11 on both app types, `DefaultResourceSpec` the version-11 ARN, idle 60/60/120, EBS 16/100, both
    hidden lists empty, the `shared` mount at the project's prefix, the project role as the execution role of
    users and spaces, the project's `Tooling` security group, no EFS and no service-managed group. The two
    `Tooling` domains, `d-lfgbdrjncmsu` (`test-experimentation`) and `d-p6gthxc82ckg` (`eighth-experimentation`),
    carry Stage 8 decision 7's open entry (no `ImageVersionNumber`, five versions offered) and a security
    group each. **Both `Tooling` domains hold zero spaces**: their default spaces were deleted from the portal
    at 03:49, 06:54 (after a recreation at 06:44) and 15:58 UTC, so a migration today moves no space and
    strands none (Lesson 63). The account's one space is `pilot-jupyterlab`, 16 GB on the pilot's domain,
    its app deleted at 23:31 UTC by the infrastructure user. Each domain holds one user profile, the person's,
    which the service creates at the first portal visit. `experimentation` carries the blueprint `ON_DEMAND` at
    order 13 with fourteen locked overrides and `Tooling` with no `enableSpaces` row; `lake-publishing`
    carries `Tooling` alone with `enableSpaces` `false` locked, and `data-governance/publishing/` configures
    no other blueprint in that account, so it is outside this decision under every option. The blueprint's
    definition marks every parameter but `domainName` `isUpdateSupported`; `Tooling`'s marks `enableSpaces`
    the same, not editable, default `true`. One value differs between the two kinds of domain:
    `UnifiedStudioSettings.ProjectS3Path` is `s3://awsds-sandbox-smus-projects/shared/`, the bucket's root, on
    the pilot's, and the project's `<domain>/<project>/dev` prefix on `Tooling`'s; what the service writes there
    and whether the project role's grant reaches it is 2.7's first reading, under every option.
    **(a) The blueprint as the standard.** `experimentation`'s `Tooling` element passes `enableSpaces` `false`
    locked, the row `lake-publishing` carries (one copy, in `tooling_parameters`, Lesson 33), and its
    `SageMakerAIDomain` element is `ON_CREATE`, order 13 kept so the thirteen configuration ids stay: a new
    project is born with one domain, the blueprint's. The two existing projects take the measured path: the
    owner of `eighth-experimentation` presses *Create SageMaker AI domain* from *Code spaces*, the pilot's
    entry, and the profile change reaches each living project at its owner's *Update project*, which
    reconciles the `Tooling` stack with `enableSpaces` `false`. The template creates the domain under that
    condition (Stage 18 decision 1), so the update removes `d-lfgbdrjncmsu` and `d-p6gthxc82ckg` with their
    open entries and their user profiles, or is refused by the user profile still inside, which nothing has
    measured; `test-experimentation` goes first, and a refusal has two exits (2.7 step 4). No profile is
    added and no project changes profile: `UpdateProject` carries a profile version and no profile id.
    **The release changes.** A version `register` creates reaches a blueprint domain only when
    `var.sandbox_dev_env_version` (`data-governance/governance/variables.tf`) moves, in a PR applied after its
    merge (Lesson 79) as the infrastructure user in Data Governance (`1 to change`: the two image lists and
    the two default ARNs), and each project's owner presses *Update project*. Stage 8 decision 7's rule, a
    release is the pipeline's `create-image-version` alone, then holds for no domain, and the tracked default
    decision 18 took out of `sandbox/dev-env/` is back, in the profile. `retire` keeps the version each domain's
    `CustomImages` names (measured 2026-10-15; the dry run of 2026-10-30 keeps 7 to 11), so a project whose
    owner never presses keeps its pin and its spaces start; nothing reports the lag until an instrument
    compares each blueprint domain's version with the profile's pin and the newest registered version (2.7
    step 7). `versions.py`'s header, `dev-env.md` §O, §B, §C6 and §V, `docs/SMUS.md` §Custom images and
    `remote-ide.md` §V carry the change. **The cost**: a domain and a user profile are free at rest
    ([`PRICING.md`](../../PRICING.md) §10); a space's volume bills 0.112 USD per GB-month with its app stopped
    (§8; `pilot-jupyterlab` 1.79 per month) and an app on `ml.t3.medium` 0.050 per hour, the same under every
    option; the profile change and the stack updates cost nothing; the throwaway project 2.7 step 5 creates
    leaves never-expiring log groups (`EXC-10`'s family) and no key.
    **RStudio is out.** The user gave up decision 15's item 5 on 2026-10-30, the Posit Workbench licence's
    price being unviable (the sitting that closes it, whose log carries it), so `enableRStudio` stays `false`
    locked under every option, no domain gets an EFS home, a service-managed group or Posit's image, and the
    blueprint's one reason to exist here is the pin and the ceilings under the profile.
    **(b) The blueprint as an option beside the `Tooling` domain**: the estate as it stands. A project may hold
    two domains and *Create space* carries a domain selector; on `Tooling`'s the member picks any of five
    versions and the space pins the pick, on the blueprint's the pinned version is the default and the only
    custom image offered. Step 2's pin is then a convention per space, INT-17's fallback (iii) in a new
    form, and D17's identical runtime holds only on the domain the member chose; two release procedures,
    Stage 8 decision 7's and (a)'s, live side by side (Lesson 33); `remote-ide.md` §V's `describe-space` takes
    the domain the selector chose, which `list-spaces` names (`./aws/remote-ide.py` reads every domain
    already); `US-5` and `US-7` pass on three domains and say nothing about which one a project's spaces use.
    **(c) The rollback**, 2.6 item 6: the owner deletes the environment from *Code spaces* (`pilot-jupyterlab`
    and its volume go with the domain; there is no EFS, RStudio being off), then one commit takes the name out
    of the three roster copies, moves `sagemaker-prereqs` to its next tag and drops the profile's element,
    the image locals and `var.sandbox_dev_env_version`; `sandbox/sagemaker/` applies `2 to destroy`,
    `governance/` `1 to change`, `US-3` reads 13. The hand attach (§C6, Lesson 60) is the only attachment
    again.
    **Recommended: (a), in two moves, the second after 2.7's readings.** The attachment, the pin and the
    ceilings become the profile's, locked (Lesson 5), which is what step 2 set out to get and what closes
    INT-17's open half by construction; a project has one domain, so no space lands on the wrong attachment;
    the pin is the domain's default rather than a member's pick, and `hiddenSageMakerImageVersionAliases`
    hides the distribution from the picker (a hide, not a deny: decision 13 stays); and both `Tooling` domains are
    empty today, so the move costs no space and no stranded version. With RStudio out, the pin and the ceilings
    under the profile are the whole of what the blueprint brings, and (a) is the option that collects it.
    Its price is the release's hand half, a `[P]` apply in Data Governance and an *Update project* per
    project, made visible by `US-13` rather than trusted. (b) is the interim while 2.7's readings run, and
    acceptable only as that: two pickers and two procedures per project. (c) spends the pilot's readings and
    returns to a hand write against an object a reconciliation may reset. The waiting list carries it.
    **Taken 2026-11-17 by the user** (a card at 23:28 UTC, *"Sim, o padrão"*): (a), in the two moves
    recommended. Step 2.7 runs as written for (a): its readings and `eighth-experimentation`'s domain first
    (steps 1 and 2), with (b) as the interim, then the profile's apply in Data Governance and each project's
    *Update project* (steps 3 to 6). A project created from `experimentation` before step 3's apply is born
    with a `Tooling` domain and takes the path of steps 2 and 6, as `eighth-experimentation` does.
    Step 1's readings of 2026-11-18 found the pilot gone, deleted by its owner on 2026-10-31: `test-experimentation`
    and `app-etl-dev` take that path too, and step 4's reading runs on the first project holding both domains.
17. **Whether native notebook runs are offered, and what holds their network** (4.7, `TM-34`). Written
    2026-11-17 from the review of the plan against SageMaker Unified Studio's standard path; the user's.
    Decision 14 (b) refused the portal's training-job operator, and the native run is the path the user
    guide gives an unattended notebook: in the background, on a schedule, and as a workflow's task. It is
    a different API, never measured here, and a run on `PUBLIC_INTERNET_ONLY` would carry the project role
    outside D38's single egress. In Staging and Production `DenyAPersonWritingNotebooks`
    (`<env>/studio/person-session.tf`) refuses it to a person's session alone, and the `Workloads` SCP's
    `DenyDataZoneEntirely` exempts `datazone_usr_role_*`, so a worker's session there meets no statement
    that names it (read 2026-11-17). **(a) Measure, then offer it in Sandbox under a control that pins
    `VPC_ONLY`**: a policy condition if DataZone publishes a key for the run's network, otherwise the
    domain's VPC setting read as the control, `TM-34` then measured; the quota requested after the
    control. **(b) Deny it**: `datazone:StartNotebookRun` in Sandbox's project boundary, the loss recorded
    beside decision 14's. Under either, the targets' deny covers every session of the project role, since
    no released workflow runs a notebook (Stage 8 5.6's lint refuses `SageMakerNotebookOperator`).
    **Recommended: (a)**: it is the intended path for a notebook that
    runs unattended, and the quota at 0 keeps the channel shut until the control exists. The waiting list
    carries it.
    **Taken 2026-11-17 by the user** (a card at 23:34 UTC, *"Medir e oferecer em VPC_ONLY"*): (a). The
    control comes first, a policy condition if DataZone publishes a key for the run's network, otherwise
    the domain's VPC setting read as the control; the quota stays at 0 until it exists, and step 4.7 then
    measures the runs and `TM-34`. In the targets the deny covers every session of the project role.
    **Read 2026-11-18**: DataZone publishes no key for the run's network (step 4.7), so the control is the
    fallback, the domain-level VPC, and no AWS page says it refuses a request for `PUBLIC_INTERNET_ONLY`.
    Only 4.7's negative can show it, and the negative needs the quota this decision keeps at 0 until the
    control exists; the order is the user's.
    **Read 2026-11-19**: AWS raised the quota with no request, `L-85C9EC5A` at 15 in Sandbox, Staging and
    Production (step 4.7), so the quota no longer orders the control before the runs, and nothing measured
    holds the channel shut.
    **The targets' deny written 2026-11-19** (the log): `awsds-<env>-notebook-run-deny` in
    `<env>/studio/notebook-run.tf` denies `datazone:StartNotebookRun`, with no condition, to every session
    of the deployment project's role, a workflow worker's included; `person-session.tf` still refuses a
    person's. No trail of Sandbox, Staging, Production or Data Governance holds a `StartNotebookRun` since
    2026-08-21. Planned with nothing saved: `staging/studio/` `2 to add, 0 to change, 0 to destroy`,
    `production/studio/` the same, the policy and its attachment alone in each.
    **Applied 2026-11-19** (the log), from `main` at `c11a9829` on the user's *"Autorizo os dois applies"*:
    `staging/studio/` at 16:56:48 and `production/studio/` at 16:57:10 UTC, `2 added` each, each re-planned
    *"No changes."*. Simulated as each deployment project's role with `aws:RequestedRegion` in the context
    (`SUP-008`), `datazone:StartNotebookRun` reads `explicitDeny` matched by `awsds-<env>-notebook-run-deny`,
    and `datazone:GetDomain` reads `allowed` beside it.
    **Confirmed 2026-11-19 by the user** at 17:08 UTC (*"Negativo no dia 1"*, the orchestrating session's
    chat): (a) as it stands. 4.7's runs and its negative go first, on [`promotion.md`](../runbooks/promotion.md)
    §N.9's day 1, and (b)'s Sandbox deny follows only if the negative shows the domain's VPC not binding the
    request.
18. **How a notebook in a blueprint domain's space takes SageMaker Unified Studio's standard Spark path**
    (2.8, `SUP-519`). Written 2026-12-04 at the user's request that the plan exercise the tool's standard
    path; the user's. The standard path is a cell on `project.spark.fineGrained` with no `%%configure`. From a
    blueprint domain's space it opens a Glue session whose log paths sit under the domain's `ProjectS3Path`,
    the bucket's root `shared/` (`SUP-379`), and the session fails at start. The six blueprint domains carry
    that root, and `app-dbt-dev`, `app-ml-dev` and `app-genai-dev` hold no other domain. **(a) Repair by hand
    what the library reads** (2.8 step 1, read 2026-12-04): the domain's tag `ProjectS3Path`, written to the
    project's `dev` in each blueprint domain, which reaches every reader of the space's value if a new space's
    metadata file follows the tag (2.8 step 3); or each project's two Spark connections' `GlueDefaultArgument`,
    carrying the two paths, which reaches Spark sessions alone. Either is a write in each new project's
    sitting, kept only if an *Update project* leaves it (2.8 step 3). The image is no lever while the space's
    metadata file carries the key. Decision 16 (a) stands. **(b) Back to the tool's default domain**: spaces
    in each project's `Tooling` domain, where the standard path held on 2026-11-14 and where the portal looks for its default
    space (2.7 step 4). Decision 16 reopens: the image pin returns to a space's pick from the open entry
    (`EXC-26`), and the application projects, born without a `Tooling` domain, gain one only if an *Update
    project* carries `enableSpaces` `true`, which it did not carry the other way (`SUP-380`), or as new
    projects. **(c) A `%%configure` cell in every notebook**, both paths under the project's `dev/` (Stage
    21's 8.12 opened a session so): a deviation, each notebook carrying its project's ids and a forgotten cell
    failing at start, 60 `DPUSeconds` (0.007 USD) a time. Beside any of them, the template's root reported to
    AWS by the console's feedback, Sandbox holding no Premium Support. Write on the root `shared/` is
    excluded: every project's sessions would share one prefix ([`threat-model.md`](../threat-model.md)).
    **Recommended: 2.8's readings, then (a) by the first mechanism that survives an *Update project*, the tag
    before the connections where a new space's metadata file follows it; otherwise (b); and the report to AWS
    beside either.**
    The standard path is the requirement; (c) misses it by construction and serves only as the interim while
    2.8 runs, written into no runbook as the path. (a) keeps what decision 16 (a) bought, the pin under the
    profile; (b) gives it up and reaches the application projects only through a press nobody has measured or
    through new projects. The waiting list carries it.

## Verifications to answer while executing

The seven rows of 6.1, plus: does the registered image survive a blueprint reconciliation (2.4); does the
workflow surface exist without a blueprint change (4.1); **which principal calls `sagemaker:StartSession`
(7.2 — the method decides it, 7.5 reads it); which endpoints the remote channel needs under design B
(7.1 — answered 2026-09-07: none to add); and whether a remote session outlives the portal logout
(7.7)**. From step 10: does the service accept a project-role call once the ceiling opens, and which
further actions it names (10.7); and does a laptop's VS Code over Remote-SSH sign Amazon Q in with the
project role and honour the *Share Content* setting (10.3). 10.1's parameter question is answered: they
exist in no account. From decision 13: does `CreateApp` publish `sagemaker:ImageArns` at request time,
and does it for an app that names an image by alias. From decision 16: does `UpdateProjectProfile` accept the
blueprint `ON_CREATE` at order 13 (2.7 step 3); what the `Tooling` stack does when `enableSpaces` turns `false` on
a living project whose domain holds a user profile (2.7 step 4); whether the blueprint deploys on a `Tooling` that
exports no domain (2.7 step 5). From decision 17: what *Run in background*, a schedule and the *Notebook Operator*
call, as which role and with which network, and whether a project role's run on `PUBLIC_INTERNET_ONLY` is
refused (4.7). From decision 18: does a cell on `project.spark.fineGrained` with no `%%configure` open a Glue
session with the project's log paths from a `Tooling` domain's space and from a blueprint domain's; does a new
space's metadata file follow a hand-written domain tag `ProjectS3Path`; and does that tag, or a path in a Spark
connection's `GlueDefaultArgument`, survive an *Update project* (2.8).

## Risks

- **The workflow surface is not enabled by anything we control**, which moves 4.1's answer into a blueprint
  change and re-opens 6a's decision 5. Recorded as that step's own alternative. **It did not materialize**
  (4.1, read 2026-09-09): the eleven category-1 configurations already provide the surface, so decision 5
  does not re-open.
- **A component with no proxy support inside the image** (3.4). The fallback is an endpoint, then D38's
  per-VPC NAT contingency — in that order, and never a default route. **Measured once, 2026-09-08**: the
  Code Editor's extension gallery, whose cause was **no proxy in the process** rather than no proxy
  support — a cheaper repair, step 8. The risk stands for the components 3.4 still lists, and the
  diagnosis now begins with *does that process have the variables at all*.
- **The VS Code client or its toolkit may not honour the proxy** (7.5) — 3.4's risk on the laptop. Read
  from source 2026-09-07: the Session Manager plugin honours `HTTPS_PROXY` **when it reaches its process**,
  so the risk is now *where the variable is set* (a browser-launched VS Code has none), not whether it is
  read; and there is no endpoint to fall back to on that side of the tunnel.
- **The scoping may never have applied** (7.2). If the project role is the caller, 6a step 3.2 has been
  attached to the wrong principal since the day it was applied — a control believed to exist, which is
  why this step reads the caller before anything else about the refusals.

---

*Stage index: [stages/INDEX.md](INDEX.md) · Plan core: [GENERAL_PLAN.md](../../GENERAL_PLAN.md)*
